"""Bounded Lean kernel verification of closed propositions and proof terms."""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from copy import copy
from dataclasses import dataclass
from functools import lru_cache
from hashlib import file_digest, sha256
import json
import math
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
import time
from typing import Any, Callable, Mapping, Sequence


DIAGNOSTIC_CATEGORIES = frozenset({
    "unsupported_syntax",
    "parse_error",
    "resource_limit",
    "unknown_identifier",
    "rewrite_failed",
    "unsolved_goals",
    "type_mismatch",
    "tactic_failed",
    "incomplete_term",
    "not_a_proposition",
    "kernel_rejected",
    "auxiliary_disallowed",
    "warning_as_error",
    "axiom_policy",
    "dependency_mismatch",
    "elaboration_error",
})
_MAX_DIAGNOSTICS = 8
_SAFE_DETAIL = re.compile(r"^[A-Za-z0-9_.«» -]{1,128}$")
_SAFE_KIND = re.compile(r"^[A-Za-z0-9_.]{1,96}$")
_UNSUPPORTED_SYNTAX = re.compile(r"unsupported Lean syntax:\s*([A-Za-z0-9_.«» -]{1,96})")
_UNSUPPORTED_FORM = re.compile(
    r"(unsupported (?:decision tactic syntax|decide option|rewrite direction syntax|"
    r"existential syntax|existential binders|bracketed existential binder|"
    r"existential binder names|existential binder annotation|arithmetic operator syntax)|"
    r"missing (?:syntax|existential binders))"
)
_UNKNOWN_IDENT = re.compile(r"unknown (?:identifier|constant) ['`]([A-Za-z0-9_.]{1,96})['`]", re.IGNORECASE)
_TACTIC_FAILED = re.compile(r"tactic ['`]([A-Za-z0-9_]{1,40})['`] failed", re.IGNORECASE)


def normalize_diagnostics(diagnostics: Sequence[Mapping[str, Any]]) -> tuple[dict[str, str], ...]:
    """Validate and deduplicate bounded structured Lean rejection diagnostics."""
    normalized: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for item in diagnostics:
        if not isinstance(item, Mapping):
            continue
        category = item.get("category")
        detail = item.get("detail")
        if (not isinstance(category, str) or category not in DIAGNOSTIC_CATEGORIES
                or not isinstance(detail, str) or not _SAFE_DETAIL.fullmatch(detail)):
            continue
        key = (category, detail)
        if key in seen:
            continue
        seen.add(key)
        normalized.append({"category": category, "detail": detail})
        if len(normalized) >= _MAX_DIAGNOSTICS:
            break
    return tuple(normalized)


def _classify_lean_message(message: Mapping[str, Any], allowed_warnings: Sequence[str]
                           ) -> dict[str, str] | None:
    if not isinstance(message, Mapping):
        return None
    severity = message.get("severity")
    kind = message.get("kind")
    if severity == "information":
        return None
    if severity == "warning" and kind in allowed_warnings:
        return None
    data = message.get("data") if isinstance(message.get("data"), str) else ""
    lower = data.lower()
    if "possibly looping simp theorem" in lower:
        return {"category": "resource_limit", "detail": "looping_simp_theorem"}
    if isinstance(kind, str) and kind.startswith("linter.") and _SAFE_KIND.fullmatch(kind):
        return {"category": "warning_as_error", "detail": kind}
    if severity == "warning":
        detail = kind if isinstance(kind, str) and _SAFE_KIND.fullmatch(kind) else "warning"
        return {"category": "warning_as_error", "detail": detail}
    if match := _UNSUPPORTED_SYNTAX.search(data):
        detail = match.group(1).strip()
        if _SAFE_DETAIL.fullmatch(detail):
            return {"category": "unsupported_syntax", "detail": detail}
    if match := _UNSUPPORTED_FORM.search(data):
        detail = match.group(1).strip()
        if _SAFE_DETAIL.fullmatch(detail):
            return {"category": "unsupported_syntax", "detail": detail}
    if "invalid proof or statement syntax" in lower:
        return {"category": "parse_error", "detail": "invalid_syntax"}
    if "maximum number of heartbeats" in lower:
        return {"category": "resource_limit", "detail": "max_heartbeats"}
    if "maximum recursion depth" in lower:
        return {"category": "resource_limit", "detail": "max_recursion_depth"}
    if match := _UNKNOWN_IDENT.search(data):
        return {"category": "unknown_identifier", "detail": match.group(1)}
    if "tactic 'rewrite' failed" in lower or "tactic `rewrite` failed" in lower:
        return {"category": "rewrite_failed", "detail": "pattern_not_found"}
    if "simp made no progress" in lower:
        return {"category": "tactic_failed", "detail": "simp_no_progress"}
    if "unsolved goals" in lower:
        return {"category": "unsolved_goals", "detail": "unsolved_goals"}
    if "type mismatch" in lower:
        return {"category": "type_mismatch", "detail": "type_mismatch"}
    if ("term is incomplete" in lower or "declaration uses 'sorry'" in lower
            or "don't know how to synthesize placeholder" in lower):
        return {"category": "incomplete_term", "detail": "incomplete_or_sorry"}
    if "the declaration must have a propositional type" in lower:
        return {"category": "not_a_proposition", "detail": "not_a_proposition"}
    if "the lean kernel rejected the declaration" in lower:
        return {"category": "kernel_rejected", "detail": "kernel_rejected"}
    if any(phrase in lower for phrase in (
            "a helper from another proof must be used",
            "an auxiliary theorem cannot occupy",
            "elaboration introduced a reference",
    )):
        return {"category": "auxiliary_disallowed", "detail": "auxiliary_reference"}
    if match := _TACTIC_FAILED.search(data):
        return {"category": "tactic_failed", "detail": match.group(1)}
    detail = kind if isinstance(kind, str) and _SAFE_KIND.fullmatch(kind) else "elaboration_error"
    return {"category": "elaboration_error", "detail": detail}


def _extract_lean_diagnostics(messages: Sequence[Mapping[str, Any]],
                              allowed_warnings: Sequence[str]) -> tuple[dict[str, str], ...]:
    extracted = []
    for message in messages:
        item = _classify_lean_message(message, allowed_warnings)
        if item is not None:
            extracted.append(item)
    normalized = normalize_diagnostics(extracted)
    if any(item["category"] not in {"incomplete_term", "warning_as_error"} for item in normalized):
        normalized = tuple(item for item in normalized if item["category"] != "incomplete_term")
    return normalized


class AMKLError(ValueError):
    """Invalid AMKL input or inconsistent evidence."""


class ProofRejected(AMKLError):
    """Lean rejected the certifying input."""

    def __init__(self, message: str, *, diagnostics: Sequence[Mapping[str, Any]] = ()) -> None:
        super().__init__(message)
        self.diagnostics: tuple[dict[str, str], ...] = normalize_diagnostics(diagnostics)


class VerificationUnavailable(AMKLError):
    """The host could not establish a result from Lean."""


STANDARD_AXIOMS = frozenset({"Classical.choice", "Quot.sound", "propext"})
# This linter reports redundant proof syntax after successful checking.
_ALLOWED_LEAN_WARNINGS = ("linter.unusedSimpArgs",)
_HASH = re.compile(r"[a-f0-9]{64}")
_MODULE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*")
_LEMMA = re.compile(r"AMKL\.[A-Za-z][A-Za-z0-9_]{0,63}")
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]")
_HARNESS = Path(__file__).with_name("Verify.lean")
_PR81_HARNESS = _HARNESS.with_name("VerifyPR81.lean")
_MAX_TERM_BYTES = 16_384
_MAX_DECLARATIONS = 32
_MAX_OUTPUT = 2_097_152
_SANDBOX = Path("/usr/bin/bwrap")
_PRLIMIT = Path("/usr/bin/prlimit")
# Producer-facing spelling of Verify.lean's grammar. A test keeps both in step.
# None marks parser plumbing that has no source spelling of its own.
TERM_FORMS = {
    "null": None, "num": "numerals", "hygieneInfo": None, "fieldIdx": None,
    "patternIgnore": None, "token.«· »": None, "Lean.Parser.Term.forall": "∀",
    "Lean.Parser.Term.explicitBinder": "(x : T)", "Lean.Parser.Term.implicitBinder": "{x : T}",
    "Lean.Parser.Term.fun": "fun x => e", "Lean.Parser.Term.basicFun": None,
    "Lean.Parser.Term.app": "application", "Lean.Parser.Term.prop": "Prop",
    "Lean.Parser.Term.type": "Type", "Lean.Parser.Term.sort": "Sort",
    "Lean.Parser.Term.arrow": "→", "Lean.Parser.Term.paren": "(e)",
    "Lean.Parser.Term.hygienicLParen": None, "Lean.Parser.Term.typeAscription": "(e : T)",
    "Lean.Parser.Term.show": "show T from e", "Lean.Parser.Term.fromTerm": None,
    "Lean.Parser.Term.byTactic": "by <tactics>", "Lean.Parser.Term.proj": "e.field",
    "Lean.Parser.Term.anonymousCtor": "⟨a, b⟩", "Lean.Parser.Term.syntheticHole": None,
    "Lean.Parser.Term.hole": "_", "Lean.Parser.Term.letConfig": None,
    "Lean.Parser.Term.letDecl": None, "Lean.Parser.Term.letIdDecl": None,
    "Lean.Parser.Term.letId": None, "Lean.Parser.Term.typeSpec": None,
    "Lean.Parser.Term.let": "let x := e; body",
    "«term_=_»": "=", "«term_≠_»": "≠", "«term_+_»": "+", "«term_-_»": "-",
    "«term_*_»": "*", "«term_/_»": "/", "«term_^_»": "^", "«term-_»": "unary -",
    "«term_≤_»": "≤", "«term_<_»": "<", "«term_≥_»": "≥", "«term_>_»": ">",
    "«term_∧_»": "∧", "«term_∨_»": "∨", "«term_↔_»": "↔", "«term¬_»": "¬",
    "«term[_]»": "[a, b]",
}
# Forms Verify.lean checks structurally instead of listing in termKinds.
EXTRA_TERM_FORMS = ("∃ x : T, p", "%", "∣")
TACTIC_FORMS = {
    "Lean.Parser.Tactic.tacticSeq": None, "Lean.Parser.Tactic.tacticSeq1Indented": None,
    "Lean.Parser.Tactic.tacticSeqBracketed": None, "Lean.Parser.Tactic.intro": "intro",
    "Lean.Parser.Tactic.exact": "exact", "Lean.Parser.Tactic.apply": "apply",
    "Lean.Parser.Tactic.refine": "refine", "Lean.Parser.Tactic.assumption": "assumption",
    "Lean.Parser.Tactic.constructor": "constructor", "Lean.Parser.Tactic.tacticRfl": "rfl",
    "Lean.Parser.Tactic.tacticTrivial": "trivial", "Lean.Parser.Tactic.tacticHave__": "have",
    "Lean.Parser.Tactic.«tactic_<;>_»": "<;>", "Lean.Parser.Tactic.decide": "decide",
    "Lean.Parser.Tactic.omega": "omega", "Lean.Parser.Tactic.simp": "simp",
    "Lean.Parser.Tactic.optConfig": None, "Lean.Parser.Tactic.simpLemma": None,
    "Lean.Parser.Tactic.rwSeq": "rw", "Lean.Parser.Tactic.rwRuleSeq": None,
    "Lean.cdot": "· (focus bullet)", "Lean.cdotTk": None,
}


def verifier_rules(toolchain: Path, imports: Sequence[str] = (), *,
                   allows_kernel_decide: bool = True) -> dict[str, Any]:
    """Describe what the pinned verifier accepts, without lemmas or proof strategy."""
    return {
        "lean": toolchain.name.rpartition("---")[2],
        "imports": list(imports),
        "libraries": ("Only the listed imports and the Lean core prelude are available."
                      if imports else
                      "Only the Lean core prelude is available: no Mathlib, Std or other imports."),
        "term_forms": [form for form in TERM_FORMS.values() if form] + list(EXTRA_TERM_FORMS),
        "tactics": [form for form in TACTIC_FORMS.values() if form],
        "axioms": sorted(STANDARD_AXIOMS),
        "rules": [
            "Any other syntax or tactic is rejected before elaboration.",
            "rw rewrites the goal only (including backward rewrites ←); rw ... at ... (hypothesis locations) is rejected.",
            "Unlisted forms such as calc, simpa, induction, cases, rcases, obtain, and match are rejected; use explicit theorem or eliminator applications (for example Eq.trans, Exists.elim, And.elim, Or.elim, List.rec) instead.",
            "Elaboration runs with bounded heartbeats (100000) and recursion depth (256); avoid looping rewrites in simp only, and avoid unused-variable warnings (only linter.unusedSimpArgs is tolerated).",
            ("decide +kernel is permitted for closed subproofs; native evaluation is forbidden."
             if allows_kernel_decide
             else "Use plain decide for closed subproofs; native evaluation is forbidden."),
            "sorry, metavariables and free variables are rejected.",
            "The statement must be a closed proposition; the proof must have exactly that type.",
        ],
    }


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def identity(value: Any) -> str:
    return sha256(canonical(value)).hexdigest()


def require_hash(value: str) -> None:
    if not isinstance(value, str) or not _HASH.fullmatch(value):
        raise AMKLError("invalid SHA-256 identity")


@dataclass(frozen=True)
class Proof:
    name: str
    statement: str
    term: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not _LEMMA.fullmatch(self.name):
            raise AMKLError("expected a simple name in the AMKL namespace")
        for fragment in (self.statement, self.term):
            if (not isinstance(fragment, str) or not fragment.strip()
                    or _CONTROL.search(fragment)
                    or len(fragment.encode("utf-8")) > _MAX_TERM_BYTES):
                raise AMKLError("invalid or oversized Lean term")

    def core(self, environment: str, dependencies: Sequence[str]) -> dict[str, Any]:
        require_hash(environment)
        for item in dependencies:
            require_hash(item)
        if len(set(dependencies)) != len(dependencies):
            raise AMKLError("duplicate library dependency")
        return {
            "version": 1,
            "environment": environment,
            "name": self.name,
            "statement": self.statement,
            "proof_sha256": identity({"term": self.term}),
            "dependencies": sorted(dependencies),
        }


@dataclass(frozen=True)
class FormalResult:
    name: str
    type_sha256: str
    axioms: tuple[str, ...]
    dependencies: tuple[str, ...]
    receipt_sha256: str | None = None

    def __post_init__(self) -> None:
        require_hash(self.type_sha256)
        if self.receipt_sha256 is not None:
            require_hash(self.receipt_sha256)
        if not _LEMMA.fullmatch(self.name) or any(
                not isinstance(name, str) or not _LEMMA.fullmatch(name)
                for name in self.dependencies):
            raise ProofRejected("invalid name in Lean evidence")


def _directory(path: Path) -> Path:
    if not path.is_absolute() or path != path.resolve() or not path.is_dir():
        raise VerificationUnavailable("Lean environment requires canonical local directories")
    return path


def _module_paths(directory: Path) -> list[Path]:
    files = []
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise VerificationUnavailable("Lean import tree contains a symbolic link")
        if path.name.endswith((".olean", ".olean.private", ".olean.server", ".ir", ".so")):
            files.append(path)
    if not files:
        raise VerificationUnavailable("Lean import tree contains no compiled modules")
    return files


def _file_version(path: Path) -> tuple[int, ...]:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise VerificationUnavailable("Lean input is not a regular file")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@lru_cache(maxsize=16_384)
def _digest(path: Path, version: tuple[int, ...]) -> str:
    if _file_version(path) != version:
        raise VerificationUnavailable("Lean input changed before hashing")
    with path.open("rb") as stream:
        result = file_digest(stream, "sha256").hexdigest()
    if _file_version(path) != version:
        raise VerificationUnavailable("Lean input changed while hashing")
    return result


_audit_verifiers = ContextVar("amkl_audit_verifiers", default=None)


@contextmanager
def verifier_audit_scope():
    """Pin each Lean inventory for one read-only audit and recheck at exit."""
    if _audit_verifiers.get() is not None:
        yield
        return
    verifiers = {}
    token = _audit_verifiers.set(verifiers)
    try:
        yield
        for (_, imports, _, _), verifier in verifiers.items():
            verifier._check_inputs()
            prefix = "".join(f"import {module}\n" for module in imports)
            if (verifier._source != prefix + _HARNESS.read_text()
                    or (isinstance(verifier._pr81_source, str)
                        and verifier._pr81_source != prefix + _PR81_HARNESS.read_text())):
                raise VerificationUnavailable("Lean harness changed during the audit")
    finally:
        _audit_verifiers.reset(token)


def audit_verifier(toolchain: Path, imports: tuple[str, ...], roots: tuple[Path, ...], timeout: int):
    options = {"imports": imports, "import_roots": roots, "timeout": timeout}
    verifiers = _audit_verifiers.get()
    if verifiers is None:
        return LeanVerifier(toolchain, **options)
    key = (toolchain, imports, roots, timeout)
    if key not in verifiers:
        verifiers[key] = LeanVerifier(toolchain, **options)
    return verifiers[key]


class LeanVerifier:
    """One operator-configured logical environment, with no fallback outside its sandbox."""

    def __init__(self, toolchain: Path, *, imports: Sequence[str] = (),
                 import_roots: Sequence[Path] = (),
                 allowed_axioms: frozenset[str] = STANDARD_AXIOMS, timeout: int = 30):
        if type(timeout) is not int or not 1 <= timeout <= 120:
            raise AMKLError("Lean timeout must be between 1 and 120 seconds")
        if (len(imports) != len(set(imports))
                or any(not _MODULE.fullmatch(name) or name == "Lean" for name in imports)):
            raise AMKLError("invalid configured Lean imports")
        if not allowed_axioms <= STANDARD_AXIOMS:
            raise AMKLError("axiom policy exceeds the standard Lean allowlist")
        self.toolchain = _directory(toolchain)
        self.binary = self.toolchain / "bin/lean"
        self.core = _directory(self.toolchain / "lib/lean")
        self.import_roots = tuple(_directory(path) for path in import_roots)
        self.allowed_axioms = frozenset(allowed_axioms)
        self.timeout = timeout
        self.allowed_warnings = _ALLOWED_LEAN_WARNINGS
        self.allows_kernel_decide = True
        self._source = "".join(f"import {module}\n" for module in imports) + _HARNESS.read_text()
        self._pr81_source: str | None = None
        roots = (self.core, *self.import_roots)
        modules = [_module_paths(root) for root in roots]
        self._input_versions = {self.binary: _file_version(self.binary)}
        self._input_versions.update({path: _file_version(path) for tree in modules for path in tree})
        inventories = [
            identity([[path.relative_to(root).as_posix(), _digest(path, self._input_versions[path])]
                      for path in tree])
            for root, tree in zip(roots, modules, strict=True)
        ]
        self.environment = {
            "version": 1,
            "compiler": _digest(self.binary, self._input_versions[self.binary]),
            "core": inventories[0],
            "imports": list(imports),
            "import_trees": inventories[1:],
            "verifier": sha256(self._source.encode("utf-8")).hexdigest(),
            "allowed_axioms": sorted(self.allowed_axioms),
            "allowed_warnings": list(self.allowed_warnings),
            "policy": "kernel-checked-closed-propositions-v1",
        }
        self.context_id = identity(self.environment)
        self._dispatch = None
        self._check_inputs()

    def for_environment(self, fingerprint: str) -> LeanVerifier:
        if self.context_id == fingerprint:
            return self
        legacy = {key: value for key, value in self.environment.items() if key != "allowed_warnings"}
        source = self._source
        allows_kernel_decide = self.allows_kernel_decide
        if identity(legacy) != fingerprint:
            if self._pr81_source is None:
                prefix = "".join(f"import {module}\n" for module in self.environment["imports"])
                self._pr81_source = prefix + _PR81_HARNESS.read_text()
            source = self._pr81_source
            legacy["verifier"] = sha256(source.encode("utf-8")).hexdigest()
            if identity(legacy) != fingerprint:
                raise AMKLError("configured Lean environment differs from its verified fingerprint")
            allows_kernel_decide = False
        bound = copy(self)
        bound.environment = legacy
        bound.context_id = fingerprint
        bound.allowed_warnings = ()
        bound.allows_kernel_decide = allows_kernel_decide
        bound._source = source
        return bound

    def budgeted(self, dispatcher: Callable) -> LeanVerifier:
        """Reuse the pinned environment with a run-specific dispatch boundary."""
        bound = copy(self)
        bound._dispatch = dispatcher
        return bound

    def _input_state(self) -> dict[Path, tuple[int, ...]]:
        paths = [self.binary]
        for root in (self.core, *self.import_roots):
            paths.extend(_module_paths(root))
        return {path: _file_version(path) for path in paths}

    def _check_inputs(self) -> None:
        if self._input_versions != self._input_state():
            raise VerificationUnavailable("local Lean inputs changed after pinning the environment")

    def _sandbox(self, source: Path, timeout: float) -> list[str]:
        command = [
            str(_PRLIMIT), f"--cpu={math.ceil(timeout) + 1}", "--as=8589934592",
            f"--fsize={_MAX_OUTPUT}", "--", str(_SANDBOX),
            "--unshare-all", "--unshare-user", "--disable-userns",
            "--die-with-parent", "--new-session", "--cap-drop", "ALL", "--clearenv",
            "--ro-bind", "/usr/lib", "/usr/lib", "--ro-bind", "/usr/lib64", "/usr/lib64",
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--ro-bind", str(self.binary), "/toolchain/bin/lean",
            "--ro-bind", str(self.core), "/toolchain/lib/lean",
            "--ro-bind", str(source), "/input/Verify.lean", "--chdir", "/input",
        ]
        paths = []
        for index, root in enumerate(self.import_roots):
            target = f"/imports/{index}"
            paths.append(target)
            command.extend(("--ro-bind", str(root), target))
        if paths:
            command.extend(("--setenv", "LEAN_PATH", ":".join(paths)))
        return command + [
            "--", "/toolchain/bin/lean", "--json", "-t", "0", "-j1",
            "-M3072", "/input/Verify.lean",
        ]

    def verify(self, declarations: Sequence[Proof], *, deadline_seconds: float | None = None
               ) -> list[FormalResult]:
        if not declarations or len(declarations) > _MAX_DECLARATIONS:
            raise AMKLError("Lean declaration count out of bounds")
        names = [proof.name for proof in declarations]
        if len(set(names)) != len(names):
            raise AMKLError("duplicate declaration name in certification input")
        lines = [self._command("amkl_verify", p.name, p.statement, p.term) for p in declarations]
        return self._run("verify", lines, names, deadline_seconds)

    def type_keys(self, statements: Sequence[str], *, deadline_seconds: float | None = None
                  ) -> tuple[str, ...]:
        """Elaborate closed propositions for indexing, without certifying any of them."""
        if not 1 <= len(statements) <= _MAX_DECLARATIONS:
            raise AMKLError("Lean inspection count out of bounds")
        declarations = [Proof(f"AMKL.Inspect{i}", statement, "unused")
                        for i, statement in enumerate(statements)]
        lines = [self._command("amkl_inspect", p.name, p.statement) for p in declarations]
        records = self._run("inspect", lines, [p.name for p in declarations], deadline_seconds)
        return tuple(result.type_sha256 for result in records)

    @staticmethod
    def _command(command: str, *arguments: str) -> str:
        return command + " " + " ".join(json.dumps(part, ensure_ascii=False) for part in arguments)

    def _run(self, purpose: str, lines: list[str], names: list[str],
             deadline_seconds: float | None) -> list[FormalResult]:
        timeout = self.timeout if deadline_seconds is None else min(self.timeout, deadline_seconds)
        if self._dispatch is None:
            return self._execute(lines, names, timeout)
        return self._dispatch(self.context_id, self.allowed_axioms, purpose, lines, names, timeout,
                              self)

    def _execute(self, lines: list[str], names: list[str],
                 deadline_seconds: float | None) -> list[FormalResult]:
        timeout = self.timeout if deadline_seconds is None else min(self.timeout, deadline_seconds)
        if not math.isfinite(timeout) or timeout <= 0:
            raise VerificationUnavailable("verification time budget exhausted")
        deadline = time.monotonic() + timeout
        self._check_inputs()
        with TemporaryDirectory(prefix="loop-primer-lean-") as directory:
            source = Path(directory) / "Verify.lean"
            source.write_text(self._source + "\namkl_ready\n" + "\n".join(lines) + "\n",
                              encoding="utf-8")
            with (source.parent / "stdout").open("w+b") as stdout:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise VerificationUnavailable("verification time budget exhausted")
                try:
                    process = subprocess.run(
                        self._sandbox(source, remaining), env={}, stdin=subprocess.DEVNULL,
                        stdout=stdout, stderr=subprocess.DEVNULL, timeout=remaining, check=False,
                    )
                except (subprocess.TimeoutExpired, OSError) as error:
                    raise VerificationUnavailable("Lean verification did not complete") from error
                stdout.seek(0)
                response = stdout.read(_MAX_OUTPUT + 1)
        self._check_inputs()
        return self._results(response, process.returncode, names)

    def _results(self, response: bytes, returncode: int, names: list[str]) -> list[FormalResult]:
        if not response or len(response) >= _MAX_OUTPUT or returncode not in (0, 1):
            raise VerificationUnavailable("Lean sandbox returned no bounded evidence")
        messages = []
        try:
            for line in response.splitlines():
                messages.append(json.loads(line))
        except (ValueError, UnicodeError) as error:
            raise VerificationUnavailable("Lean returned malformed diagnostics") from error

        first = messages.pop(0)
        if (not isinstance(first, dict) or first.get("severity") != "information"
                or first.get("data") != "amkl-verifier-ready-v1"):
            raise VerificationUnavailable("Lean rejected the verification environment")
        if returncode != 0:
            raise ProofRejected(
                "Lean rejected the statement or proof term",
                diagnostics=_extract_lean_diagnostics(messages, self.allowed_warnings),
            )
        results = []
        try:
            for message in messages:
                if message["severity"] == "warning" and message.get("kind") in self.allowed_warnings:
                    continue
                if message["severity"] != "information":
                    raise ProofRejected(
                        "Lean raised a diagnostic during certification",
                        diagnostics=_extract_lean_diagnostics([message], self.allowed_warnings),
                    )
                payload = json.loads(message["data"])
                axioms = tuple(sorted(set(payload["axioms"])))
                if "sorryAx" in axioms or not set(axioms) <= self.allowed_axioms:
                    raise ProofRejected(
                        "proof reaches axioms outside the authorized policy",
                        diagnostics=({"category": "axiom_policy", "detail": "unauthorized_axiom"},),
                    )
                results.append(FormalResult(
                    payload["name"], identity(payload["type"]), axioms,
                    tuple(sorted(set(payload["dependencies"]))),
                ))
        except (KeyError, TypeError, json.JSONDecodeError) as error:
            raise VerificationUnavailable("Lean returned incomplete certification evidence") from error
        if [result.name for result in results] != names:
            raise VerificationUnavailable("Lean evidence does not cover the requested declarations")
        return results
