"""M3 provenance for a standalone LaTeX manuscript."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import stat
import tempfile

from .ingestion import (
    IngestionError, _assert_tree, _directory_hash, _fault, _freeze, _inbox_file,
    _latex_structurally_valid, _managed_child, _persisted_source_identity, _publish,
    _read_json, _sha256, _validate_managed_directories,
    _write_json,
)
from .store import DurableStore
from .state_machine import State


TEX_INPUT = Path("input/inbox/paper.tex")
MODE = "LATEX"
MAX_TEX_BYTES = 10_485_760
ASSET = "config/latex/leanify.sty"
_INPUTS = ("artigo.pdf", "source.zip")


def copies(digest: str, size: int, *, edited: tuple[str, int] | None = None) -> dict:
    """Commit the original separately from the context and editable derivatives."""
    context_digest, context_size = edited if edited is not None else (digest, size)
    for checksum, length in ((digest, size), (context_digest, context_size)):
        if (re.fullmatch(r"[a-f0-9]{64}", checksum) is None or type(length) is not int
                or not 0 < length <= MAX_TEX_BYTES):
            raise IngestionError("invalid LaTeX source identity")
    return {
        name: {"relative_path": relative, "sha256": checksum, "size_bytes": length}
        for name, relative, checksum, length in (
            ("original", f"artifacts/original/{digest}/document.tex", digest, size),
            ("context", f"artifacts/extracted/{context_digest}/context.tex", context_digest, context_size),
            ("editable", "versions/champion/v0000/latex-source/paper.tex", context_digest, context_size),
        )
    }


def _working_source(root: Path, original: Path, digest: str, size: int) -> tuple[Path, dict]:
    from .amkl.timing import plan_digest

    path = _managed_child(root, "run-plan.json")
    plan = _read_json(path) if path.is_file() else {}
    translation = None
    working = original
    if "translation" in plan:
        from . import latex_translation

        if plan["translation"] != latex_translation.policy():
            raise IngestionError("unrecognized frozen LaTeX translation policy")
        working, translation = latex_translation.verify(root, original.read_bytes(), plan_digest(root))
    edited = (translation["sha256"], translation["size_bytes"]) if translation else None
    identity = {"input_sha256": digest, "source_mode": MODE,
                "source_copies": copies(digest, size, edited=edited)}
    if translation:
        identity["translation"] = translation
    return working, identity


def require_single_input(directory: Path) -> None:
    for name in _INPUTS:
        path = directory / name
        if path.exists() or path.is_symlink():
            raise IngestionError("LaTeX input accepts only paper.tex")


def checked_text(data: bytes) -> str:
    if not 0 < len(data) <= MAX_TEX_BYTES:
        raise IngestionError("LaTeX source is empty or exceeds its bound")
    try:
        text = data.decode("utf-8")
    except UnicodeError as error:
        raise IngestionError("LaTeX source must be UTF-8") from error
    if "\x00" in text or not _latex_structurally_valid(text):
        raise IngestionError("LaTeX source must contain a complete document")
    return text


def _index(text: str) -> dict:
    lines = [{"line": number, "text": line} for number, line in enumerate(text.splitlines(), 1) if line.strip()]
    markers = {
        "sections": r"\\(?:part|chapter|section|subsection|subsubsection|paragraph)\*?\s*\{",
        "equations": r"(?<!\\)\$|\\[\[(]|\\begin\{(?:equation|align|gather|multline|displaymath|math)[*]?\}",
        "references": r"\\(?:cite\w*|ref|eqref|pageref|label|bibitem)\b",
        "figures": r"\\(?:includegraphics|begin\{figure\*?\})",
        "tables": r"\\begin\{(?:table|tabular)\*?\}",
    }
    return {"schema_version": "2.0.0", "source_mode": MODE, "lines": lines, **{
        kind: [item["line"] for item in lines
               if re.search(pattern, re.split(r"(?<!\\)%", item["text"], maxsplit=1)[0])]
        for kind, pattern in markers.items()
    }}


def _verified_copy(root: Path, descriptor: dict) -> Path:
    path = _managed_child(root, descriptor["relative_path"])
    try:
        info = path.lstat()
    except FileNotFoundError as error:
        raise IngestionError("frozen LaTeX copy is missing") from error
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o222
            or info.st_size != descriptor["size_bytes"] or _sha256(path) != descriptor["sha256"]):
        raise IngestionError("frozen LaTeX copy differs from its recorded identity")
    return path


def _artifact_hash(path: Path) -> str:
    _assert_tree(path)
    digest = _directory_hash(path, exclude={"manifest.json"})
    if _read_json(path / "manifest.json").get("directory_hash") != digest:
        raise IngestionError("LaTeX artifact tree differs from its manifest")
    return digest


def verify(root: Path, run: str, events: list[dict]) -> dict:
    """Verify the input, three copies and baseline without touching recorded state."""
    signed = [event for event in events if event["state_to"] in {"INGESTED", "SOURCE_READY"}]
    if [event["state_to"] for event in signed] != ["INGESTED", "SOURCE_READY"]:
        raise IngestionError("incomplete LaTeX source ledger")
    ingested, ready = (event["payload"] for event in signed)
    source = _inbox_file(root, TEX_INPUT.name)
    if source is None or source.stat().st_size > MAX_TEX_BYTES:
        raise IngestionError("canonical LaTeX input is missing or too large")
    require_single_input(source.parent)
    digest, size = _sha256(source), source.stat().st_size
    _, identity = _working_source(root, source, digest, size)
    descriptors = identity["source_copies"]
    if (run != f"ingest-{digest}" or any(event.get("source_identity") != identity for event in (ingested, ready))
            or ingested.get("original_locator") != descriptors["original"]["relative_path"]
            or ingested.get("input_size_bytes") != size):
        raise IngestionError("LaTeX source identity differs from its ledger")
    paths = {name: _verified_copy(root, descriptor) for name, descriptor in descriptors.items()}
    if len({(path.stat().st_dev, path.stat().st_ino) for path in paths.values()}) != len(paths):
        raise IngestionError("LaTeX copy paths alias one another")
    extracted = paths["context"].parent
    hashes = {"original": _artifact_hash(paths["original"].parent), "extracted": _artifact_hash(extracted)}
    gate = _read_json(extracted / "source_ready.json")
    if (ready.get("artifacts") != hashes or ready.get("gate") != gate
            or signed[0]["artifact_hashes"] != [hashes["original"]]
            or signed[1]["artifact_hashes"] != sorted(hashes.values())
            or gate != {"id": "SOURCE_READY", "status": "passed", "unit": "tex_line"}):
        raise IngestionError("LaTeX SOURCE_READY evidence differs")
    champion = paths["editable"].parents[1]
    _assert_tree(champion)
    base = _read_json(champion / "manifest.json")
    provenance = _read_json(champion / "ingestion-manifest.json")
    if (base.get("run_id") != run or base.get("candidate_id") != "v0000"
            or base.get("content_hash") != _directory_hash(champion, exclude={"manifest.json"})
            or base.get("workspace_hash") != base["content_hash"]
            or provenance != _provenance(identity, size, hashes, gate)):
        raise IngestionError("LaTeX baseline provenance differs")
    return {"run_id": run, "source_path": str(source), "source_sha256": digest,
            "source_identity": identity, "artifact_hashes": hashes, "base_hash": base["content_hash"],
            "m3_root": str(root), "schema_version": "2.0.0",
            "extracted_path": str(extracted), "champion_path": str(champion)}


def _provenance(identity, size, hashes, gate):
    return {"schema_version": "1.1.0", "input_sha256": identity["input_sha256"],
            "input_size_bytes": size, "original_locator": identity["source_copies"]["original"]["relative_path"],
            "source_mode": MODE, "source_identity": identity, "source_ready_gate": gate, "artifact_hashes": hashes}


def _readonly_copy(source: Path, destination: Path) -> None:
    shutil.copyfile(source, destination)
    destination.chmod(0o444)


def ingest_tex(root: Path, *, fault=None) -> dict:
    _validate_managed_directories(root)
    source = _inbox_file(root, TEX_INPUT.name)
    if source is None or source.stat().st_size > MAX_TEX_BYTES:
        raise IngestionError("input/inbox/paper.tex is required")
    require_single_input(source.parent)
    workspace = _managed_child(root, "workspaces")
    workspace.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="m3-tex-", dir=workspace) as temporary:
        stage = Path(temporary)
        frozen = stage / "paper.tex"
        digest, size = _freeze(source, frozen, fault=fault, label="input")
        checked_text(frozen.read_bytes())
        working, identity = _working_source(root, frozen, digest, size)
        descriptors = identity["source_copies"]
        text = checked_text(working.read_bytes())
        run = f"ingest-{digest}"
        store = DurableStore(root)
        store.create_run(run, actor_id="m3", event_id=f"{run}:new")
        persisted = _persisted_source_identity(store, run)
        if persisted is not None and persisted != identity:
            raise IngestionError("LaTeX source differs from the persisted execution")
        destination = {name: _managed_child(root, entry["relative_path"]) for name, entry in descriptors.items()}
        champion = destination["editable"].parents[1]
        result = {"champion": "versions/champion/v0000", "sha256": digest, "run_id": run, "source_copies": descriptors}
        if champion.exists():
            verify(root, run, store.read_events(run))
            return {"status": "idempotent", **result}

        gate = {"id": "SOURCE_READY", "status": "passed", "unit": "tex_line"}
        hashes = {}
        for key, role in (("original", "original"), ("extracted", "context")):
            current = stage / key
            current.mkdir()
            target = destination[role]
            _readonly_copy(frozen if role == "original" else working, current / target.name)
            if role == "context":
                _write_json(current / "normalized.json", _index(text))
                _write_json(current / "source_ready.json", gate)
            hashes[key] = _directory_hash(current)
            _write_json(current / "manifest.json", {"directory_hash": hashes[key], "input_sha256": digest,
                                                       "size_bytes": size})
            _publish(current, target.parent, verify=lambda path: _require_artifact(path, hashes[key]),
                     fault=fault, label=key)
        store.record(run, State.INGESTED, event_id=f"{run}:ingested", idempotency_key=f"{run}:ingested",
                     actor_id="m3", event_type="M3_INGESTED", payload={
                         **identity, "source_identity": identity, "input_size_bytes": size,
                         "original_locator": descriptors["original"]["relative_path"],
                     }, artifact_hashes=[hashes["original"]])
        store.record(run, State.SOURCE_READY, event_id=f"{run}:source-ready", idempotency_key=f"{run}:source-ready",
                     actor_id="m3", event_type="M3_SOURCE_READY",
                     payload={**identity, "source_identity": identity, "gate": gate, "artifacts": hashes},
                     artifact_hashes=sorted(hashes.values()))
        candidate = stage / "candidate"
        (candidate / "latex-source").mkdir(parents=True)
        _readonly_copy(working, candidate / "latex-source/paper.tex")
        local_style = _managed_child(root, ASSET)
        if local_style.exists():
            _readonly_copy(local_style, candidate / "latex-source/leanify.sty")
        _write_json(candidate / "ingestion-manifest.json", _provenance(identity, size, hashes, gate))
        content = _directory_hash(candidate)
        _write_json(candidate / "manifest.json", {
            "schema_version": "1.1.0", "candidate_id": "v0000", "candidate_kind": "baseline",
            "run_id": run, "cycle_id": 0, "base_candidate_id": None, "built_at": "1970-01-01T00:00:00Z",
            "content_hash": content, "workspace_hash": content, "source_proposal_ids": [],
            "merge_receipt_locator": None, "immutable": True,
        })
        _publish(candidate, champion, verify=lambda _: verify(root, run, store.read_events(run)),
                 fault=fault, label="champion")
    return {"status": "created", **result}


def _require_artifact(path, expected):
    if _artifact_hash(path) != expected:
        raise IngestionError("published LaTeX artifact differs")
