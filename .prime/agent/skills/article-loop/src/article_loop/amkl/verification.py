"""Bounded Lean kernel verification of closed propositions and proof terms."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from typing import Any, Sequence


class AMKLError(ValueError):
    """Invalid AMKL input or inconsistent evidence."""


class ProofRejected(AMKLError):
    """Lean rejected the certifying input."""


class VerificationUnavailable(AMKLError):
    """The host could not establish a result from Lean."""


STANDARD_AXIOMS = frozenset({"Classical.choice", "Quot.sound", "propext"})
_HASH = re.compile(r"[a-f0-9]{64}")
_MODULE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*")
_LEMMA = re.compile(r"AMKL\.[A-Za-z][A-Za-z0-9_]{0,63}")
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]")
_HARNESS = Path(__file__).with_name("Verify.lean")
_MAX_TERM_BYTES = 16_384
_MAX_DECLARATIONS = 32
_MAX_OUTPUT = 2_097_152
_SANDBOX = Path("/usr/bin/bwrap")
_PRLIMIT = Path("/usr/bin/prlimit")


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

    def __post_init__(self) -> None:
        require_hash(self.type_sha256)
        if not _LEMMA.fullmatch(self.name) or any(
                not isinstance(name, str) or not _LEMMA.fullmatch(name)
                for name in self.dependencies):
            raise ProofRejected("invalid name in Lean evidence")


def _directory(path: Path) -> Path:
    if not path.is_absolute() or path != path.resolve() or not path.is_dir():
        raise VerificationUnavailable("Lean environment requires canonical local directories")
    return path


def _digest(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise VerificationUnavailable("Lean input is missing or is not a regular file")
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _inventory(directory: Path) -> str:
    entries = []
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise VerificationUnavailable("Lean import tree contains a symbolic link")
        if path.is_dir():
            continue
        if path.name.endswith((".olean", ".olean.private", ".olean.server", ".ir", ".so")):
            entries.append([path.relative_to(directory).as_posix(), _digest(path)])
    if not entries:
        raise VerificationUnavailable("Lean import tree contains no compiled modules")
    return identity(entries)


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
        self._source = "".join(f"import {module}\n" for module in imports) + _HARNESS.read_text()
        self.environment = {
            "version": 1,
            "compiler": _digest(self.binary),
            "core": _inventory(self.core),
            "imports": list(imports),
            "import_trees": [_inventory(path) for path in self.import_roots],
            "verifier": sha256(self._source.encode("utf-8")).hexdigest(),
            "allowed_axioms": sorted(self.allowed_axioms),
            "policy": "kernel-checked-closed-propositions-v1",
        }
        self.context_id = identity(self.environment)

    def _sandbox(self, source: Path, timeout: int) -> list[str]:
        command = [
            str(_PRLIMIT), f"--cpu={timeout + 1}", "--as=8589934592",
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

    def verify(self, declarations: Sequence[Proof], *, deadline_seconds: int | None = None
               ) -> list[FormalResult]:
        if not declarations or len(declarations) > _MAX_DECLARATIONS:
            raise AMKLError("Lean declaration count out of bounds")
        names = [proof.name for proof in declarations]
        if len(set(names)) != len(names):
            raise AMKLError("duplicate declaration name in certification input")
        timeout = self.timeout if deadline_seconds is None else min(self.timeout, deadline_seconds)
        if timeout < 1:
            raise VerificationUnavailable("verification time budget exhausted")
        lines = ["amkl_verify " + " ".join(
            json.dumps(part, ensure_ascii=False) for part in (p.name, p.statement, p.term))
            for p in declarations]
        with TemporaryDirectory(prefix="loop-primer-lean-") as directory:
            source = Path(directory) / "Verify.lean"
            source.write_text(self._source + "\namkl_ready\n" + "\n".join(lines) + "\n",
                              encoding="utf-8")
            with (source.parent / "stdout").open("w+b") as stdout:
                try:
                    process = subprocess.run(
                        self._sandbox(source, timeout), env={}, stdin=subprocess.DEVNULL,
                        stdout=stdout, stderr=subprocess.DEVNULL, timeout=timeout, check=False,
                    )
                except (subprocess.TimeoutExpired, OSError) as error:
                    raise VerificationUnavailable("Lean verification did not complete") from error
                stdout.seek(0)
                response = stdout.read(_MAX_OUTPUT + 1)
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
            raise ProofRejected("Lean rejected the statement or proof term")
        results = []
        try:
            for message in messages:
                if message["severity"] != "information":
                    raise ProofRejected("Lean raised a diagnostic during certification")
                payload = json.loads(message["data"])
                axioms = tuple(sorted(set(payload["axioms"])))
                if "sorryAx" in axioms or not set(axioms) <= self.allowed_axioms:
                    raise ProofRejected("proof reaches axioms outside the authorized policy")
                results.append(FormalResult(
                    payload["name"], identity(payload["type"]), axioms,
                    tuple(sorted(set(payload["dependencies"]))),
                ))
        except (KeyError, TypeError, json.JSONDecodeError) as error:
            raise VerificationUnavailable("Lean returned incomplete certification evidence") from error
        if [result.name for result in results] != names:
            raise VerificationUnavailable("Lean evidence does not cover the requested declarations")
        return results
