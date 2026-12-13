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


def _produce(source: bytes, policy: dict, *, certify: bool, timeout: float) -> tuple[dict[str, bytes], str]:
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
        # ALBERT's exact input entry here uses its existing check/init functions
        # on the frozen bytes. The default Opus/normalization path is bypassed.
        convert = (
            "import json, pathlib, runpy, sys\n"
            "engine = runpy.run_path(sys.argv[1])\n"
            "paper = pathlib.Path('paper.tex')\n"
            "cmd = [sys.argv[2]]\n"
            "vocab = sys.argv[3] or None\n"
            "report = engine['_run_leanify_check'](cmd, paper, vocab)\n"
            "pathlib.Path('reading.json').write_text(json.dumps(report), encoding='utf-8')\n"
            "engine['_run_leanify_init'](cmd, paper, 'AlbertPaper', vocab, overwrite=False)\n"
        )
        try:
            _run([sys.executable, "-I", "-B", "-c", convert, paths["converter"], paths["engine"], vocab or ""],
                 work, env, deadline)
        except _ResourceLimit as error:
            raise AlbertError(f"ALBERT conversion stopped ({error})") from error
        lean_project = work / "lean"
        lean_files = lean_project / NAMESPACE
        names = ["reading.json", *(f"lean/{NAMESPACE}/{name}" for name in LEAN_FILES)]
        artifacts = {name: _read(_contained(work, name, True)) for name in names}
        artifacts["paper.tex"] = source
        if _read(work / "paper.tex", MAX_TEX) != source:
            raise AlbertError("ALBERT modified the manuscript copy")
        if not _ready_reading(json.loads(artifacts["reading.json"])):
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


def convert(source: bytes, policy: dict, *, certify: bool = False, timeout: float = TIMEOUT):
    if installation(Path(policy["root"]), certify=certify) != policy:
        raise AlbertError("the local ALBERT installation changed")
    result = _produce(source, policy, certify=certify, timeout=timeout)
    if installation(Path(policy["root"]), certify=certify) != policy:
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
    if "is not defined" in lowered:
        return "símbolo não definido"
    if "no form reads" in lowered or "is only partly checked" in lowered:
        return "forma não reconhecida"
    if "is not read completely" in lowered:
        return "prova incompleta"
    if "proof sentence not read" in lowered:
        return "sentença de prova não lida"
    return "diagnóstico de leitura"


def reading_feedback(root: Path, candidate: str) -> str:
    """Project the failed reader's coverage without copying the candidate's prose."""
    if re.fullmatch(r"c-[0-9a-f]{32}", candidate) is None:
        raise AlbertError("invalid ALBERT feedback candidate")
    directory = _contained(root, f"state/albert/{candidate}", True)
    receipt = json.loads(_read(directory / "receipt.json"))
    outcome = receipt.get("outcome")
    if receipt["candidate_id"] != candidate or outcome not in {"incomplete_reading", "open_or_rejected_proof"}:
        return ""
    source_path = _contained(root, f"versions/challengers/{candidate}/latex-source/paper.tex", True)
    if receipt["source_sha256"] != _digest(_read(source_path, MAX_TEX)):
        raise AlbertError("ALBERT feedback differs from the manuscript")
    raw = _read(directory / "reading.json")
    if receipt["artifacts"].get("reading.json") != _digest(raw):
        raise AlbertError("ALBERT feedback differs from the recorded reading")
    report = json.loads(raw)
    report = report if isinstance(report, dict) else {}
    coverage = report.get("coverage")
    coverage = coverage if isinstance(coverage, dict) else {}
    results, proofs = coverage.get("results"), coverage.get("proofs")
    results = results if isinstance(results, dict) else {}
    proofs = proofs if isinstance(proofs, dict) else {}
    findings = report.get("findings")
    findings = findings if isinstance(findings, list) else []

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

    items: list[str] = []
    seen: set[tuple[int, str]] = set()
    for row in findings:
        if not isinstance(row, dict) or type(row.get("line")) is not int or row["line"] <= 0:
            continue
        category = _finding_category(str(row.get("message", "")))
        key = (row["line"], category)
        if key not in seen:
            seen.add(key)
            items.append(f"L{row['line']} ({category})")
        if len(items) >= 12:
            break
    guides = ", ".join(items) or "sem linhas reportadas"
    return (
        "Diagnóstico da candidata anterior, cujos números de linha podem diferir da base atual. "
        f"Resultados lidos: {count(results.get('compiled', 0))} "
        f"(falhas: {count(results.get('failed', 0))}, prosa: {count(results.get('prose', 0))}). "
        f"Provas completas: {count(coverage.get('proofsComplete'))} "
        f"de {count(coverage.get('proofsTotal'))}. "
        f"Passos de prova lidos como prosa: {count(proofs.get('prose'))}, "
        f"falhas em prova: {count(proofs.get('failed', 0))}. "
        f"Primeiros diagnósticos: {guides}."
    )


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
