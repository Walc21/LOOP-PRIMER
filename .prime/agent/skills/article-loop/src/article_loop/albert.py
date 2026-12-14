"""Compile the candidate's exact LaTeX with ALBERT and check Leanify's certificate."""
from __future__ import annotations

from contextlib import suppress
from functools import lru_cache
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
import time

from .synthesis import IntegrityError, _atomic, _contained, _fsync, _fsync_tree_dirs, _json, _regular, _walk

CONFIG = "config/albert.json"
DEFAULT_ROOT = Path("/home/victor/Projetos/ALBERT")
NAMESPACE = "AlbertPaper"
SOURCE_CLAIM = "Manuscript theorems and proofs submitted to ALBERT for verification."
LEAN_FILES = ("Compiled.lean", "Article.lean", "Proofs.lean", "Certified.lean")
MAX_TEX = 131_072
MAX_OUTPUT = 4 * 1024 * 1024
TIMEOUT = 180
_PRLIMIT = "/usr/bin/prlimit"
_LEAN_COMPILER_MEMORY_MB = 3072
_LEAN_PROOF_MEMORY_MB = 8192
_MAX_WORKING_RESIDENT_BYTES = 3 * 1024**3
_STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
_VERSION = re.compile(r"leanprover/lean4:v[0-9]+\.[0-9]+\.[0-9]+\Z")
_INCLUDES = re.compile(rb"\\(?:input|include|subfile|import|InputIfFileExists)\b")
_PACKAGE = re.compile(r"(?m)^[ \t]*\\usepackage[ \t]*(?:\[([^\]\r\n]*)\])?[ \t]*\{leanify\}")
_VOCABULARY = re.compile(r"(?:^|,)\s*vocab\s*=\s*(?:\{([A-Za-z0-9, \t]+)\}|([A-Za-z0-9]+))")
_SAFE_ENVIRONMENTS = frozenset({
    "definition", "theorem", "lemma", "proposition", "corollary", "example", "remark", "proof", "text",
})
_UNKNOWN_NOUN_RE = re.compile(r"unknown noun:\s*([A-Za-z][A-Za-z0-9 _-]{0,35})(?::|\Z)", re.IGNORECASE)
_SAFE_NOUNS = frozenset({"accumulation point", "an accumulation point", "the domain of a function", "limits"})
_UNKNOWN_NOTATION_RE = re.compile(r"unknown notation\s+(\\[A-Za-z@]{1,24})\b", re.IGNORECASE)
_UNDEFINED_SYMBOL_RE = re.compile(r"^(\\[A-Za-z]{1,20}|[A-Za-z][A-Za-z0-9_']{0,15})\s+is not defined\b")
_MAX_FEEDBACK_FINDINGS = 20
_MAX_INCOMPLETE_PROOFS = 10
_MAX_REPAIR_LOCATIONS = 128

LEANIFY_GRAMMAR_GUIDE = (
    "# Leanify controlled grammar guide\n"
    "- Whole-article coverage: ALBERT requires every sentence in theorem, lemma, proposition, "
    "corollary, definition, example, and proof environments to compile (prose=0, failed=0, "
    "proofsComplete=proofsTotal), and running text to have failed=0.\n"
    "- Binders first: bind every symbol before use (`Let $D\\subseteq\\R$.`, `Let $a\\in\\R$.`, "
    "`Let $f\\colon D\\to\\R$.`, `Fix $c>0$.`). Avoid unknown nouns such as `the domain of a function` "
    "or plural `limits`.\n"
    "- Local definitions: use `Set $\\varepsilon\\coloneqq\\abs{L_1-L_2}/3$.` or "
    "`Let $\\delta\\coloneqq\\min\\{\\delta_1,\\delta_2\\}$.` (never `Take ...` or `Given ..., choose ...`).\n"
    "- Hypotheses and cases: use `Assume that $...$.` or `Suppose that $...$.`. "
    "For a second case use `Assume now that $...$.` (not a second `Assume that ...`).\n"
    "- Proof by contradiction: start with `Suppose, for contradiction, that $...$.` and close with "
    "`This is a contradiction.` or `Then $...$, a contradiction.`.\n"
    "- Explicit steps: write one assertion per sentence (`We have $...$.`, `Then $...$.`, `Hence $...$.`, "
    "`Therefore, $...$.`, `If $...$, then $...$.`). Avoid informal prose (`We prove that...`, "
    "`By the definition, there are ... associated with ...`) and proof sketches.\n"
    "- Notation and displays: remove `\\boxed{...}` and replace informal predicates (`accumulation point`, "
    "`has a limit`) with explicit quantified formulas (`\\forall\\varepsilon>0,\\ \\exists\\delta>0,\\ "
    "\\forall x\\in D:\\ 0<\\abs{x-a}<\\delta\\Longrightarrow\\abs{f(x)-L}<\\varepsilon`).\n"
)
LEANIFY_GRAMMAR_GUIDE_SHA256 = sha256(LEANIFY_GRAMMAR_GUIDE.encode("utf-8")).hexdigest()


class AlbertError(IntegrityError):
    pass


class AlbertUncertified(AlbertError):
    """The verifier produced evidence without certifying the candidate."""


class _ResourceLimit(AlbertError):
    pass


def _absolute(path: Path) -> Path:
    path = Path(path).absolute()
    if path.resolve(strict=True) != path:
        raise AlbertError("ALBERT paths must be absolute and free of symbolic links")
    return path


@lru_cache(maxsize=45_000)
def _file_hash(path: Path, version: tuple[int, ...]) -> str:
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        result = file_digest(stream, "sha256").hexdigest()
        end = os.fstat(stream.fileno())
    if (end.st_dev, end.st_ino, end.st_size, end.st_mtime_ns, end.st_ctime_ns) != version:
        raise AlbertError("an ALBERT input changed while being hashed")
    return result


def _fingerprint(path: Path) -> str:
    info = _regular(_absolute(path))
    return _file_hash(path, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns))


def _digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def installation(root: Path, *, certify: bool) -> dict:
    """Resolve and bind the local executable, converter, and cached compiler inputs."""
    try:
        counters = Path("/proc/self/smaps_rollup")
        if not os.access(_PRLIMIT, os.X_OK) or not counters.is_file():
            raise AlbertError("ALBERT requires local prlimit and Linux process memory counters")
        if "\nPss_Anon:" not in counters.read_text():
            raise AlbertError("ALBERT requires separate anonymous memory counters")
        root = _absolute(root)
        converter = root / "tex_to_lean.py"
        project = root / "leanify"
        engine = project / ".lake/build/bin/leanify"
        toolchain_file = project / "lean-toolchain"
        _regular(_absolute(toolchain_file))
        version = toolchain_file.read_text(encoding="utf-8").strip()
        if not _VERSION.fullmatch(version):
            raise AlbertError("the Leanify toolchain declaration is unsupported")
        toolchain = _absolute(Path.home() / ".elan/toolchains" / version.replace("/", "--").replace(":", "---"))
        paths = {"converter": converter, "engine": engine, "lean": toolchain / "bin/lean"}
        hashes = {key: _fingerprint(path) for key, path in paths.items()}
        if not all(os.access(paths[key], os.X_OK) for key in ("engine", "lean")):
            raise AlbertError("ALBERT or Lean executable is unavailable")
        libraries = []
        if certify:
            library = project / ".lake/build/lib/lean"
            packages = project / ".lake/packages"
            if (not (library / "Leanify/Certify.olean").is_file()
                    or not (packages / "mathlib/.lake/build/lib/lean/Mathlib/Tactic/NormNum.olean").is_file()):
                raise AlbertError("ALBERT needs locally built Leanify.Certify and Mathlib artifacts")
            libraries = [library, *sorted(packages.glob("*/.lake/build/lib/lean")), toolchain / "lib/lean"]
            for folder in libraries:
                _absolute(folder)
                entries = [(p.relative_to(folder).as_posix(), _fingerprint(p))
                           for p in sorted(folder.rglob("*.olean*")) if p.is_file() or p.is_symlink()]
                hashes[str(folder)] = _digest(_json(entries))
        return {"version": 1, "root": str(root), "toolchain": str(toolchain),
                "paths": {name: str(path) for name, path in paths.items()},
                "libraries": [str(path) for path in libraries], "sha256": hashes}
    except (OSError, ValueError) as error:
        raise AlbertError("the local ALBERT installation or its Lean toolchain is unavailable") from error


def configured(root: Path) -> dict | None:
    path = _contained(root, CONFIG)
    plan_path = _contained(root, "run-plan.json")
    if not path.exists() and not path.is_symlink():
        if (plan_path.exists() and "albert_sha256" in
                json.loads(_read(plan_path, limit=1_048_576))):
            raise AlbertError("the frozen ALBERT policy is missing")
        return None
    raw = _read(path, limit=16_384)
    policy = json.loads(raw)
    plan = json.loads(_read(plan_path, limit=1_048_576))
    if (not isinstance(policy, dict) or not isinstance(policy.get("root"), str)
            or raw != _json(policy) or plan.get("albert_sha256") != _digest(raw)
            or plan.get("albert_gates_sha256") != _digest(_read(_contained(root, "config/gates.yaml", True)))):
        raise AlbertError("the ALBERT installation differs from the frozen plan")
    return policy


def _read(path: Path, limit: int = MAX_OUTPUT) -> bytes:
    _regular(path)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise AlbertError("ALBERT input or result exceeds its bound")
    return data


def _working_resident_bytes(pid: int) -> int:
    """Count anonymous and shared-memory pages proportionally across the process tree."""
    kibibytes = 0
    pending = [pid]
    while pending:
        child = pending.pop()
        proc = Path("/proc") / str(child)
        try:
            counters = (proc / "smaps_rollup").read_text().splitlines()
            children = (proc / "task" / str(child) / "children").read_text()
        except (FileNotFoundError, ProcessLookupError):
            continue
        kibibytes += sum(int(line.split()[1]) for line in counters if line.startswith(("Pss_Anon:", "Pss_Shmem:")))
        pending.extend(map(int, children.split()))
    return kibibytes * 1024


def _run(command: list[str], work: Path, env: dict, deadline: float) -> None:
    if deadline <= time.monotonic():
        raise _ResourceLimit("verification_timeout")
    with TemporaryFile() as output:
        bounded = [_PRLIMIT, "--core=0", "--fsize=67108864", "--", *command]
        process = subprocess.Popen(bounded, cwd=work, env=env, stdin=subprocess.DEVNULL,
                                   stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while (remaining := deadline - time.monotonic()) > 0:
                try:
                    process.wait(timeout=min(remaining, 0.15))
                except subprocess.TimeoutExpired:
                    if _working_resident_bytes(process.pid) >= _MAX_WORKING_RESIDENT_BYTES:
                        raise _ResourceLimit("memory_limit")
                else:
                    break
            else:
                raise _ResourceLimit("verification_timeout")
        finally:
            if process.poll() is None:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        if process.returncode != 0:
            output.seek(max(0, output.seek(0, os.SEEK_END) - 8192))
            if b"excessive memory consumption detected" in output.read(8192):
                raise _ResourceLimit("memory_limit")
            raise AlbertError(f"{Path(command[0]).name} declined the ALBERT step")


def _ready_reading(report: dict) -> bool:
    coverage = report.get("coverage") if isinstance(report, dict) else None
    if not isinstance(coverage, dict):
        return False
    results, proofs = coverage.get("results"), coverage.get("proofs")
    for row in (results, proofs):
        if not isinstance(row, dict) or any(
            type(row.get(key)) is not int or row[key] < 0 for key in ("compiled", "prose", "failed")
        ):
            return False
    totals = [coverage.get(key) for key in ("proofsComplete", "proofsTotal")]
    lists = [report.get(key) for key in ("notDefined", "takenAsGiven", "inputs", "sentences")]
    if any(type(value) is not int or value < 0 for value in totals) or any(
        not isinstance(value, list) for value in lists
    ):
        return False
    return (results["compiled"] > 0 and results["prose"] == results["failed"] == 0
            and proofs["prose"] == proofs["failed"] == 0 and totals[0] == totals[1]
            and not any(lists[:3]) and all(
                isinstance(row, dict) and row.get("outcome") in {"compiled", "prose"}
                for row in lists[3]
            ))


def _source_pin(source: bytes) -> str:
    state = 0xcbf29ce484222325
    for octet in source.replace(b"\r\n", b"\n"):
        state = ((state ^ octet) * 0x100000001b3) & (2**64 - 1)
    return f"fnv1a64:{state:016x}"


def _certified(report: dict, source: bytes) -> bool:
    claims = report["claims"]
    indices = list(range(len(claims)))
    return (report["namespace"] == NAMESPACE and report["sourceHash"] == _source_pin(source)
            and set(report["axioms"]) <= _STANDARD_AXIOMS and not report["notDefined"]
            and report["verified"] == indices and [claim["index"] for claim in claims] == indices
            and any(claim["role"] == "statement" for claim in claims)
            and all(claim["status"] == "text" and not claim["rests"] and not claim["after"]
                    and claim["hypotheses"] != "open" for claim in claims)
            and all(not definition["undefined"] and definition["justification"]
                    == f"{NAMESPACE}.Proofs.defined{definition['index']}" for definition in report["definitions"]))


_SATISFIABLE_TACTICS = (
    "first | decide"
    " | leanify_values 1 | leanify_values 0 | leanify_values 2"
    " | leanify_values (1 / 2) | leanify_values (-1)"
    " | leanify_values 1 2 | leanify_values 2 1 | leanify_values 0 1"
    " | leanify_values 1 6 | leanify_values 3 6 | leanify_values (5 / 2) 2"
    " | leanify_values 1 2 3 | leanify_values 3 2 1 | leanify_values (-1) 0 1"
)


def _fill_standard_tactics(path: Path) -> None:
    original = _read(path).decode("utf-8")
    compiled = re.sub(
        r"(theorem proof(\d+) : obligation\2 := by\n)"
        r"  intro_premises\n  refine ⟨by unfold meaningful\2; definedness \[\], \?_⟩\n  sorry\b",
        r"\1  leanify_step", original,
    )
    compiled = re.sub(
        r"(theorem satisfied(\d+) : satisfiable\2 := by\n)  unfold satisfiable\2\n  sorry\b",
        rf"\1  {_SATISFIABLE_TACTICS}", compiled,
    )
    path.write_text(compiled, encoding="utf-8")


def _vocabulary(source: str) -> str | None:
    packages = _PACKAGE.findall(source.partition(r"\begin{document}")[0])
    if len(packages) > 1:
        raise AlbertError("multiple Leanify vocabularies were declared")
    if not packages:
        return None
    match = _VOCABULARY.search(packages[0])
    if not match and re.search(r"(?:^|,)\s*vocab\s*=", packages[0]):
        raise AlbertError("use a literal Leanify vocabulary name in the preamble")
    return (match[1] or match[2]).replace(" ", "").replace("\t", "") if match else None


def _produce(source: bytes, policy: dict, *, certify: bool, timeout: float,
             check_only: bool = False) -> tuple[dict[str, bytes], str]:
    if not 0 < len(source) <= MAX_TEX or _INCLUDES.search(source):
        raise AlbertError("ALBERT requires one bounded standalone .tex file without external includes")
    vocab = _vocabulary(source.decode("utf-8", errors="strict"))
    paths = policy["paths"]
    deadline = time.monotonic() + min(timeout, TIMEOUT)
    with TemporaryDirectory(prefix="loop-albert-") as directory:
        work = Path(directory)
        (work / "paper.tex").write_bytes(source)
        env = {"HOME": directory, "TMPDIR": directory, "PATH": str(Path(paths["lean"]).parent) + ":/usr/bin",
               "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
        # The runner owns translation. Only Leanify check/init operate on this
        # exact candidate, followed by local kernel verification.
        setup = (
            "import json, pathlib, runpy, sys\n"
            "engine = runpy.run_path(sys.argv[1])\n"
            "paper = pathlib.Path('paper.tex')\n"
            "cmd = [sys.argv[2]]\n"
            "vocab = sys.argv[3] or None\n"
        )
        check = (
            "report = engine['_run_leanify_check'](cmd, paper, vocab)\n"
            "pathlib.Path('reading.json').write_text(json.dumps(report), encoding='utf-8')\n"
        )
        arguments = [paths["converter"], paths["engine"], vocab or ""]
        try:
            _run([sys.executable, "-I", "-B", "-c", setup + check, *arguments], work, env, deadline)
            reading = _read(_contained(work, "reading.json", True))
            ready = _ready_reading(json.loads(reading))
            artifacts = {"reading.json": reading, "paper.tex": source}
            # Certification needs full reading. Capture the reader's failure
            # before Leanify init can time out or fail generating a Lean draft.
            if not check_only and (ready or not certify):
                initialize = "engine['_run_leanify_init'](cmd, paper, 'AlbertPaper', vocab, overwrite=False)\n"
                _run([sys.executable, "-I", "-B", "-c", setup + initialize, *arguments], work, env, deadline)
                for name in LEAN_FILES:
                    locator = f"lean/{NAMESPACE}/{name}"
                    artifacts[locator] = _read(_contained(work, locator, True))
        except _ResourceLimit as error:
            raise AlbertError(f"ALBERT conversion stopped ({error})") from error
        lean_project = work / "lean"
        lean_files = lean_project / NAMESPACE
        if _read(work / "paper.tex", MAX_TEX) != source:
            raise AlbertError("ALBERT modified the manuscript copy")
        if not ready:
            return artifacts, "incomplete_reading"
        if not certify:
            return artifacts, "compiled"
        _fill_standard_tactics(lean_files / "Proofs.lean")
        artifacts[f"lean/{NAMESPACE}/Proofs.lean"] = _read(lean_files / "Proofs.lean")
        env["LEAN_PATH"] = os.pathsep.join([str(lean_project), *policy["libraries"]])
        try:
            for name in LEAN_FILES:
                source_path = lean_files / name
                compiler = name == "Compiled.lean"
                flags = ["-Dleanify.kernel=true"] if compiler else []
                memory = _LEAN_COMPILER_MEMORY_MB if compiler else _LEAN_PROOF_MEMORY_MB
                _run([paths["lean"], "--threads=1", f"--memory={memory}", f"--root={lean_project}", *flags,
                      "-o", str(source_path.with_suffix(".olean")), str(source_path)],
                     lean_project, env, deadline)
        except _ResourceLimit as error:
            return artifacts, str(error)
        except AlbertError:
            return artifacts, "open_or_rejected_proof"
        artifacts["certificate.json"] = _read(work / "paper.leanify.json")
        if _read(work / "paper.tex", MAX_TEX) != source:
            raise AlbertError("Lean changed the manuscript copy")
        outcome = "verified" if _certified(json.loads(artifacts["certificate.json"]), source) else "open_or_rejected_proof"
        return artifacts, outcome


def convert(source: bytes, policy: dict, *, certify: bool = False, timeout: float = TIMEOUT,
            check_only: bool = False):
    if certify and check_only:
        raise ValueError("ALBERT check-only mode cannot certify proofs")
    verify_libs = certify or bool(policy.get("libraries"))
    if installation(Path(policy["root"]), certify=verify_libs) != policy:
        raise AlbertError("the local ALBERT installation changed")
    result = _produce(source, policy, certify=certify, timeout=timeout, check_only=check_only)
    if installation(Path(policy["root"]), certify=verify_libs) != policy:
        raise AlbertError("the local ALBERT installation changed during verification")
    return result


@lru_cache(maxsize=4)
def _verify_source(source: bytes, policy_json: bytes):
    # Cached only in this process. A separate M13 auditor re-runs Lean.
    return convert(source, json.loads(policy_json), certify=True)


def _finding_category(message: str) -> str:
    lowered = message.lower()
    if "unknown noun:" in lowered:
        return "substantivo não reconhecido"
    if "unknown notation" in lowered:
        return "notação não reconhecida"
    if "is not defined" in lowered:
        return "símbolo não definido"
    if "a contradiction without a hypothesis" in lowered:
        return "contradição sem hipótese"
    if "no form reads" in lowered or "is only partly checked" in lowered:
        return "forma não reconhecida"
    if "is not read completely" in lowered:
        return "prova incompleta"
    if "proof sentence not read" in lowered:
        return "sentença de prova não lida"
    if "example sentence not read" in lowered:
        return "sentença de exemplo não lida"
    return "diagnóstico de leitura"


def _finding_detail(message: str) -> str:
    """Extract only strict allowlisted technical tokens, never raw manuscript prose."""
    match = _UNKNOWN_NOUN_RE.search(message)
    if match:
        noun = " ".join(match.group(1).lower().split())
        if noun in _SAFE_NOUNS:
            return f"noun: {noun}"
    match = _UNKNOWN_NOTATION_RE.search(message)
    if match:
        return f"notation: {match.group(1)}"
    match = _UNDEFINED_SYMBOL_RE.search(message.strip())
    if match:
        return f"symbol: {match.group(1)}"
    if "a contradiction without a hypothesis" in message.lower():
        return 'use "Suppose, for contradiction, that ..."'
    return ""


def _format_reading_feedback(report: dict, *, outcome: str, header: str) -> str:
    report = report if isinstance(report, dict) else {}
    coverage = report.get("coverage")
    coverage = coverage if isinstance(coverage, dict) else {}
    results, proofs = coverage.get("results"), coverage.get("proofs")
    results = results if isinstance(results, dict) else {}
    proofs = proofs if isinstance(proofs, dict) else {}
    text_cov = coverage.get("text")
    text_cov = text_cov if isinstance(text_cov, dict) else {}
    findings = report.get("findings")
    findings = findings if isinstance(findings, list) else []
    sentences = report.get("sentences")
    sentences = sentences if isinstance(sentences, list) else []
    proof_rows = report.get("proofs")
    proof_rows = proof_rows if isinstance(proof_rows, list) else []

    def count(value):
        return str(value) if type(value) is int and value >= 0 else "sem contagem"

    if outcome == "open_or_rejected_proof":
        return (
            "Diagnóstico da candidata anterior: o Leanify leu os enunciados e provas "
            f"(resultados lidos: {count(results.get('compiled', 0))}; "
            f"provas completas: {count(coverage.get('proofsComplete'))} "
            f"de {count(coverage.get('proofsTotal'))}), mas o kernel Lean deixou "
            "uma ou mais obrigações abertas ou rejeitadas. Divida as provas em passos "
            "algébricos e desigualdades mais explícitos e evite hipóteses sem testemunho simples."
        )

    env_by_line: dict[int, str] = {}
    env_issues: dict[str, int] = {}
    env_lines: dict[int, list[int]] = {}
    for row in sentences:
        if not isinstance(row, dict):
            continue
        env_name = str(row.get("environment", "")).lower()
        line = row.get("line")
        end_line = row.get("endLine")
        env_id = row.get("env")
        row_outcome = row.get("outcome")
        if env_name in _SAFE_ENVIRONMENTS and type(line) is int and line > 0:
            env_by_line.setdefault(line, env_name)
            if (env_name == "text" and row_outcome == "failed") or (
                env_name != "text" and row_outcome in {"failed", "prose"}
            ):
                env_issues[env_name] = env_issues.get(env_name, 0) + 1
        if type(env_id) is int and type(line) is int and line > 0:
            bounds = env_lines.setdefault(env_id, [line, line])
            bounds[0] = min(bounds[0], line)
            end = end_line if type(end_line) is int and end_line >= line else line
            bounds[1] = max(bounds[1], end)

    incomplete_ranges: list[str] = []
    for proof in proof_rows:
        if not isinstance(proof, dict) or proof.get("complete") is True:
            continue
        env_id = proof.get("env")
        if type(env_id) is int and env_id in env_lines:
            lo, hi = env_lines[env_id]
            incomplete_ranges.append(f"L{lo}-L{hi}" if hi > lo else f"L{lo}")
        if len(incomplete_ranges) >= _MAX_INCOMPLETE_PROOFS:
            break

    items: list[str] = []
    seen: set[tuple[int, str]] = set()
    for row in findings:
        if not isinstance(row, dict) or type(row.get("line")) is not int or row["line"] <= 0:
            continue
        message = str(row.get("message", ""))
        category = _finding_category(message)
        key = (row["line"], category)
        if key not in seen:
            seen.add(key)
            env_name = env_by_line.get(row["line"], "")
            detail = _finding_detail(message)
            meta = "; ".join(part for part in (env_name, detail) if part)
            suffix = f" [{meta}]" if meta else ""
            items.append(f"L{row['line']} ({category}){suffix}")
        if len(items) >= _MAX_FEEDBACK_FINDINGS:
            break

    guides = ", ".join(items) or "sem linhas reportadas"
    parts = [
        header,
        f"Resultados lidos: {count(results.get('compiled', 0))} "
        f"(falhas: {count(results.get('failed', 0))}, prosa: {count(results.get('prose', 0))}).",
        f"Provas completas: {count(coverage.get('proofsComplete'))} "
        f"de {count(coverage.get('proofsTotal'))}.",
        f"Passos de prova lidos como prosa: {count(proofs.get('prose'))}, "
        f"falhas em prova: {count(proofs.get('failed', 0))}.",
    ]
    if type(text_cov.get("failed")) is int and text_cov["failed"] > 0:
        parts.append(f"Falhas no texto corrido: {text_cov['failed']}.")
    if env_issues:
        by_env = ", ".join(f"{name}={env_issues[name]}" for name in sorted(env_issues))
        parts.append(f"Pendências por ambiente: {by_env}.")
    if incomplete_ranges:
        parts.append(f"Provas incompletas nas linhas: {', '.join(incomplete_ranges)}.")
    parts.append(f"Primeiros diagnósticos: {guides}.")
    return " ".join(parts)


def _repair_diagnostic(report: dict, source: bytes, summary: str) -> dict:
    """Identify unread sentence spans without forwarding parser prose."""
    line_count = len(source.splitlines())
    spans = set()
    sentences = report.get("sentences") if isinstance(report, dict) else None
    for row in sentences if isinstance(sentences, list) else ():
        if not isinstance(row, dict):
            continue
        category = str(row.get("environment", "")).lower()
        start, end = row.get("line"), row.get("endLine")
        if (category not in _SAFE_ENVIRONMENTS or type(start) is not int
                or not 1 <= start <= line_count):
            continue
        outcome = row.get("outcome")
        if outcome == "failed" or (outcome == "prose" and category != "text"):
            end = end if type(end) is int and start <= end <= line_count else start
            spans.add((start, end, category, outcome))
    return {
        "outcome": "incomplete_reading",
        "summary": summary,
        "unread_sentences": [
            {"lines": [start, end], "environment": category, "outcome": outcome}
            for start, end, category, outcome in sorted(spans)[:_MAX_REPAIR_LOCATIONS]
        ],
        "unread_spans_total": len(spans),
    }


def candidate_reading(root: Path, candidate: str) -> tuple[str, tuple[bytes, dict] | None]:
    """Project feedback and bind any translation repair to the exact TeX read."""
    if re.fullmatch(r"c-[0-9a-f]{32}", candidate) is None:
        raise AlbertError("invalid ALBERT feedback candidate")
    directory = _contained(root, f"state/albert/{candidate}", True)
    receipt = json.loads(_read(directory / "receipt.json"))
    outcome = receipt.get("outcome")
    if receipt["candidate_id"] != candidate or outcome not in {"incomplete_reading", "open_or_rejected_proof"}:
        return "", None
    source_path = _contained(root, f"versions/challengers/{candidate}/latex-source/paper.tex", True)
    source = _read(source_path, MAX_TEX)
    if receipt["source_sha256"] != _digest(source):
        raise AlbertError("ALBERT feedback differs from the manuscript")
    raw = _read(directory / "reading.json")
    if receipt["artifacts"].get("reading.json") != _digest(raw):
        raise AlbertError("ALBERT feedback differs from the recorded reading")
    report = json.loads(raw)
    summary = _format_reading_feedback(report, outcome=outcome,
                                       header="Diagnóstico da candidata submetida ao ALBERT.")
    repair = (source, _repair_diagnostic(report, source, summary)) if outcome == "incomplete_reading" else None
    return summary, repair


def reading_feedback(root: Path, candidate: str) -> str:
    return candidate_reading(root, candidate)[0]


def baseline_reading(
    root: Path, champion_id: str = "v0000", *, timeout: float = 30.0,
) -> tuple[str, tuple[bytes, dict] | None]:
    """Run deterministic Leanify check on the champion TeX to seed cycle 1 without copying prose."""
    if re.fullmatch(r"v[0-9]{4}", champion_id) is None:
        raise AlbertError("invalid ALBERT baseline champion")
    policy = configured(root)
    if policy is None:
        return "", None
    source_path = _contained(root, f"versions/champion/{champion_id}/latex-source/paper.tex", True)
    if not source_path.is_file():
        return "", None
    source = _read(source_path, MAX_TEX)
    try:
        artifacts, outcome = convert(source, policy, certify=False, timeout=timeout, check_only=True)
    except AlbertError as error:
        if not isinstance(error.__cause__, _ResourceLimit):
            raise
        return f"Diagnóstico inicial indisponível por limite de recursos ({error.__cause__}).", None
    if outcome != "incomplete_reading":
        return "", None
    report = json.loads(artifacts["reading.json"])
    summary = _format_reading_feedback(
        report,
        outcome=outcome,
        header="Diagnóstico inicial da base atual (números de linha correspondem exatamente ao paper.tex atual).",
    )
    return summary, (source, _repair_diagnostic(report, source, summary))


def baseline_reading_feedback(root: Path, champion_id: str = "v0000", *, timeout: float = 30.0) -> str:
    return baseline_reading(root, champion_id, timeout=timeout)[0]


def verify_candidate(root: Path, candidate: Path, manifest: dict, *, publish: bool, timeout: float = TIMEOUT) -> list[str]:
    policy = configured(root)
    if policy is None:
        raise AlbertError("an ALBERT attempt policy is required")
    tex_files = [rel for rel, path, _ in _walk(candidate)
                 if rel.startswith("latex-source/") and rel.endswith(".tex") and path.is_file()]
    if len(tex_files) != 1:
        raise AlbertError("ALBERT requires one standalone .tex in the canonical candidate")
    rel = tex_files[0]
    source = _read(_contained(candidate, rel, True), MAX_TEX)
    if publish and timeout < TIMEOUT:
        artifacts, outcome = convert(source, policy, certify=True, timeout=timeout)
    else:
        artifacts, outcome = _verify_source(source, _json(policy))
    locator = f"state/albert/{manifest['candidate_id']}"
    receipt = {"version": 1, "candidate_id": manifest["candidate_id"], "candidate_hash": manifest["content_hash"],
               "source": rel, "source_sha256": _digest(source), "policy_sha256": _digest(_json(policy)),
               "outcome": outcome, "artifacts": {name: _digest(data) for name, data in artifacts.items()}}
    files = {**artifacts, "receipt.json": _json(receipt)}
    for name, data in files.items():
        path = _contained(root, f"{locator}/{name}")
        if path.exists() or path.is_symlink():
            if _read(path) != data:
                raise AlbertError("ALBERT evidence differs from the candidate or its verification")
        elif publish:
            path.parent.mkdir(parents=True, exist_ok=True)
            _atomic(path, data)
        else:
            raise AlbertError("ALBERT evidence is missing")
    if publish:
        dossier = _contained(root, locator, True)
        _fsync_tree_dirs(dossier)
        _fsync(dossier.parent)
        _fsync(dossier.parent.parent)
    if outcome != "verified":
        raise AlbertUncertified(f"ALBERT {outcome}; see {locator}/receipt.json")
    return [f"{locator}/receipt.json"]
