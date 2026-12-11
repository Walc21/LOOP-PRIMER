"""Create-only official M6 smoke for exactly one routed AgentTask.

This module is inert unless both execution and fresh human authorization are
strictly true.  It never resumes an attempt and never calls M7 or a later
scientific stage.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
from typing import Any, Mapping
from urllib.parse import urlsplit

import jsonschema

from .schema_validation import validator
from .budget import BudgetError, BudgetLedger, BudgetLimits, RunAuthorization
from .execution import ContextItem, MaterializedContext
from .inference import (
    InferenceBackendError, InferenceError, InferenceOutputError, InferenceRequest,
    InferenceRuntime, ModelRegistry, canonical_bytes, model_output_schema, sha256,
)
from .inference_backends import (
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, LocalOpenAICompatibleBackend,
    build_openai_structured_request,
)
from .ingestion import IngestionError, validate_source_ready
from .prompts import (
    PromptContractError, PromptIntegrityError, compile_prompt,
    expected_prompt_version,
)


SMOKE_ROLES = frozenset({"S10", "W11"})
_ATTEMPT = re.compile(r"attempt-[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\Z")
_SELECTION = re.compile(r"selection-[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\Z")
_MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
_RUN = re.compile(r"ingest-[a-f0-9]{64}\Z")
_UNIT_LOCATOR = re.compile(
    r"m3-normalized:block:page-([0-9]{4}):lines-([0-9]{6})-([0-9]{6})\Z"
)
_SEGMENT_LOCATOR = re.compile(
    r"m3-normalized:segment:page-([0-9]{4}):lines-([0-9]{6})-([0-9]{6})\Z"
)
CONTEXT_OVERHEAD_TOKENS = 512
W11_MIN_OUTPUT_TOKENS = 2048
REQUEST_BYTES_PER_TOKEN = 4
REQUEST_TOKEN_SAFETY_MULTIPLIER = 2
AUDITED_OLLAMA_VERSION = "0.33.2"
AUDITED_OLLAMA_SHA256 = "20cca6e293efd5bbed05b26abba891df7dec75ac3edc640caa5f60eed95c6292"
ADDITIONAL_OLLAMA_PROFILES = {
    "8ff456e3f8c08b7fb211857c634d4df8e1a84cacaaf5b9e7b6bbf89e0f9ae8e0": "0.40.2",
}
MAX_OLLAMA_EXECUTABLE_BYTES = 128 * 1024 * 1024
_OLLAMA_COMPATIBILITY_MARKERS = (
    b"/v1/chat/completions",
    b"github.com/ollama/ollama/openai.ToChatCompletion",
    b'json:"response_format"',
    b'json:"json_schema,omitempty"',
    b'json:"strict,omitempty"',
    b'json:"schema,omitempty"',
)
MAX_SELECTION_MANIFEST_BYTES = 4 * 1024 * 1024
MAX_NORMALIZED_BYTES = 64 * 1024 * 1024
_CONFIG_FIELDS = {
    "schema_version", "enabled", "m3_root", "m3_run_id", "attempt_root",
    "selection_manifest",
    "role_id", "model", "endpoint", "structured_output_dialect",
    "deadline_utc", "timeout_seconds",
    "context_limit", "max_output_tokens", "max_calls", "max_concurrency",
    "max_retries", "max_cycles", "max_cost_microunits", "deny_remote",
}


class M6SmokeError(RuntimeError):
    """The official single-task smoke contract was not satisfied."""

    def __init__(self, message: str, *, inspection: Mapping[str, Any] | None = None):
        super().__init__(message)
        self.inspection = dict(inspection) if inspection is not None else None


def audit_local_ollama_compatibility(
    endpoint: str, dialect: str, *, executable: str | Path | None = None,
) -> dict[str, Any]:
    """Prove the pinned Ollama OpenAI schema surface without server I/O."""
    if dialect != OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA:
        raise M6SmokeError("structured output dialect is not approved")
    try:
        parsed = urlsplit(endpoint)
    except ValueError as error:
        raise M6SmokeError("structured output endpoint is invalid") from error
    if parsed.path != "/v1/chat/completions" or parsed.query or parsed.fragment:
        raise M6SmokeError(
            "OpenAI-compatible structured output requires exact /v1/chat/completions endpoint",
        )
    selected = str(executable) if executable is not None else shutil.which("ollama")
    if not selected:
        raise M6SmokeError("offline Ollama compatibility proof is unavailable")
    path = Path(selected)
    try:
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
            raise M6SmokeError("audited Ollama executable is unsafe")
        if info.st_size < 1 or info.st_size > MAX_OLLAMA_EXECUTABLE_BYTES:
            raise M6SmokeError("audited Ollama executable size is invalid")
        binary = path.read_bytes()
    except OSError as error:
        raise M6SmokeError("audited Ollama executable is unreadable") from error
    executable_sha = sha256(binary)
    version = (AUDITED_OLLAMA_VERSION if executable_sha == AUDITED_OLLAMA_SHA256
               else ADDITIONAL_OLLAMA_PROFILES.get(executable_sha))
    if version is None:
        raise M6SmokeError("installed Ollama binary differs from the offline audited profile")
    missing = [marker.decode("ascii") for marker in _OLLAMA_COMPATIBILITY_MARKERS if marker not in binary]
    if missing:
        raise M6SmokeError("installed Ollama lacks the audited OpenAI JSON Schema surface")
    marker_names = [marker.decode("ascii") for marker in _OLLAMA_COMPATIBILITY_MARKERS]
    proof: dict[str, Any] = {
        "schema_version": "1.0.0",
        "status": "supported_verified_offline",
        "implementation": "ollama",
        "version_binding": "pinned_by_executable_sha256",
        "implementation_version": version,
        "executable_sha256": executable_sha,
        "executable_size_bytes": len(binary),
        "dialect": dialect,
        "endpoint_path": parsed.path,
        "evidence_markers_sha256": sha256(canonical_bytes(marker_names)),
        "server_contacted": False,
    }
    proof["compatibility_proof_sha256"] = sha256(canonical_bytes(proof))
    return proof


def _utc(value: Any, *, label: str) -> str:
    if not isinstance(value, str):
        raise M6SmokeError(f"{label} is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise M6SmokeError(f"{label} is invalid") from error
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise M6SmokeError(f"{label} must be absolute UTC")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _integer(value: Any, *, label: str, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum or value > 2**63 - 1:
        raise M6SmokeError(f"{label} is invalid")
    return value


def _endpoint(value: Any) -> str:
    if not isinstance(value, str) or len(value) > 2048 or any(ord(ch) < 32 for ch in value):
        raise M6SmokeError("endpoint is invalid")
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as error:
        raise M6SmokeError("endpoint is invalid") from error
    if (
        parsed.scheme != "http" or parsed.hostname != "127.0.0.1"
        or parsed.username is not None or parsed.password is not None
        or port is None or not (1 <= port <= 65535)
        or parsed.query or parsed.fragment or not parsed.path.startswith("/")
        or "\\" in parsed.path or ".." in Path(parsed.path).parts
    ):
        raise M6SmokeError("endpoint must be explicit HTTP on literal 127.0.0.1 with a port")
    return value


def _no_symlink_components(path: Path, *, allow_missing_leaf: bool = False) -> None:
    absolute = path.absolute()
    current = Path(absolute.anchor)
    for index, component in enumerate(absolute.parts[1:], 1):
        current = current / component
        try:
            info = current.lstat()
        except FileNotFoundError:
            if allow_missing_leaf and index == len(absolute.parts) - 1:
                return
            raise M6SmokeError("path component is missing")
        except OSError as error:
            raise M6SmokeError("path component is unreadable") from error
        if stat.S_ISLNK(info.st_mode):
            raise M6SmokeError("path crosses a symlink")


def _direct_child(path: Path, parent: Path, *, must_exist: bool) -> Path:
    raw_parent = parent.absolute()
    raw_path = path.absolute()
    _no_symlink_components(raw_parent, allow_missing_leaf=not must_exist)
    if raw_path.parent != raw_parent:
        raise M6SmokeError("path must be a direct child of its allowed runtime root")
    if must_exist or raw_parent.exists():
        _no_symlink_components(raw_path, allow_missing_leaf=not must_exist)
    if must_exist and (not raw_path.is_dir() or raw_path.is_symlink()):
        raise M6SmokeError("runtime root is missing or unsafe")
    if not must_exist and raw_path.exists():
        raise M6SmokeError("attempt root already exists; resume and overwrite are forbidden")
    return raw_path.resolve(strict=must_exist)


@dataclass(frozen=True)
class SmokeConfig:
    schema_version: str
    enabled: bool
    m3_root: Path
    m3_run_id: str
    attempt_root: Path
    selection_manifest: Path
    role_id: str
    model: str
    endpoint: str
    structured_output_dialect: str
    deadline_utc: str
    timeout_seconds: int
    context_limit: int
    max_output_tokens: int
    max_calls: int
    max_concurrency: int
    max_retries: int
    max_cycles: int
    max_cost_microunits: int | None
    deny_remote: bool

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "SmokeConfig":
        if not isinstance(value, Mapping) or set(value) != _CONFIG_FIELDS:
            raise M6SmokeError("smoke configuration fields are invalid")
        if value.get("schema_version") != "1.1.0":
            raise M6SmokeError("smoke configuration version is invalid")
        if type(value.get("enabled")) is not bool:
            raise M6SmokeError("enabled must be boolean")
        role = value.get("role_id")
        if role not in SMOKE_ROLES:
            raise M6SmokeError("role_id must be S10 or W11")
        model = value.get("model")
        if not isinstance(model, str) or _MODEL.fullmatch(model) is None:
            raise M6SmokeError("model is invalid")
        run = value.get("m3_run_id")
        if not isinstance(run, str) or _RUN.fullmatch(run) is None:
            raise M6SmokeError("m3_run_id is invalid")
        if (
            not isinstance(value.get("m3_root"), str)
            or not isinstance(value.get("attempt_root"), str)
            or not isinstance(value.get("selection_manifest"), str)
        ):
            raise M6SmokeError("M3, attempt, and selection paths must be explicit strings")
        if type(value.get("deny_remote")) is not bool or value["deny_remote"] is not True:
            raise M6SmokeError("deny_remote must be strictly true")
        fixed = {
            "max_calls": 1, "max_concurrency": 1, "max_retries": 0,
            "max_cycles": 1,
        }
        for name, expected in fixed.items():
            if type(value.get(name)) is not int or value[name] != expected:
                raise M6SmokeError(f"{name} must equal {expected}")
        cost_limit = value["max_cost_microunits"]
        if cost_limit is not None and (type(cost_limit) is not int or cost_limit != 0):
            raise M6SmokeError("max_cost_microunits must be absent or zero")
        timeout = _integer(value.get("timeout_seconds"), label="timeout_seconds", minimum=1)
        context = _integer(value.get("context_limit"), label="context_limit", minimum=1)
        output = _integer(value.get("max_output_tokens"), label="max_output_tokens", minimum=1)
        if output >= context:
            raise M6SmokeError("max_output_tokens must be smaller than context_limit")
        if role == "W11" and output < W11_MIN_OUTPUT_TOKENS:
            raise M6SmokeError("W11 max_output_tokens must be at least 2048")
        dialect = value.get("structured_output_dialect")
        if dialect != OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA:
            raise M6SmokeError("structured_output_dialect is not approved")
        return cls(
            "1.1.0", value["enabled"], Path(value["m3_root"]), run,
            Path(value["attempt_root"]), Path(value["selection_manifest"]),
            role, model, _endpoint(value["endpoint"]), dialect,
            _utc(value["deadline_utc"], label="deadline_utc"), timeout, context,
            output, 1, 1, 0, 1, cost_limit, True,
        )

    def public(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version, "enabled": self.enabled,
            "m3_root": str(self.m3_root), "m3_run_id": self.m3_run_id,
            "attempt_root": str(self.attempt_root), "role_id": self.role_id,
            "selection_manifest": str(self.selection_manifest),
            "model": self.model, "endpoint": self.endpoint,
            "structured_output_dialect": self.structured_output_dialect,
            "deadline_utc": self.deadline_utc,
            "timeout_seconds": self.timeout_seconds,
            "context_limit": self.context_limit,
            "max_output_tokens": self.max_output_tokens,
            "max_calls": self.max_calls,
            "max_concurrency": self.max_concurrency,
            "max_retries": self.max_retries, "max_cycles": self.max_cycles,
            "max_cost_microunits": self.max_cost_microunits,
            "deny_remote": self.deny_remote,
        }


def _now(clock: Any | None) -> str:
    return _utc(
        clock.now_utc() if clock is not None else datetime.now(timezone.utc).isoformat(),
        label="current time",
    )


def _deadline_allows(config: SmokeConfig, clock: Any | None) -> None:
    now = datetime.fromisoformat(_now(clock).replace("Z", "+00:00"))
    deadline = datetime.fromisoformat(config.deadline_utc.replace("Z", "+00:00"))
    if now >= deadline:
        raise M6SmokeError("deadline has expired")
    if config.timeout_seconds > (deadline - now).total_seconds():
        raise M6SmokeError("deadline cannot admit the configured timeout")


def _fsync_directory(directory: Path) -> None:
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_once(path: Path, value: Mapping[str, Any]) -> None:
    if path.exists() or path.is_symlink():
        raise M6SmokeError(f"refusing to overwrite {path.name}")
    data = canonical_bytes(value) + b"\n"
    descriptor, name = tempfile.mkstemp(prefix=".tmp-m6-smoke-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        if temporary.exists():
            temporary.unlink()


def _write_once_bytes(path: Path, data: bytes) -> None:
    if path.exists() or path.is_symlink():
        raise M6SmokeError(f"refusing to overwrite {path.name}")
    descriptor, name = tempfile.mkstemp(prefix=".tmp-m6-smoke-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        if temporary.exists():
            temporary.unlink()


def _direct_selection_file(path: Path, parent: Path, *, must_exist: bool) -> Path:
    raw_parent = parent.absolute()
    raw_path = path.absolute()
    _no_symlink_components(raw_parent, allow_missing_leaf=not must_exist)
    if raw_path.parent != raw_parent or _SELECTION.fullmatch(raw_path.stem) is None or raw_path.suffix != ".json":
        raise M6SmokeError("selection manifest must be a direct selection-UUID.json child")
    if must_exist or raw_parent.exists():
        _no_symlink_components(raw_path, allow_missing_leaf=not must_exist)
    if must_exist:
        try:
            info = raw_path.lstat()
        except OSError as error:
            raise M6SmokeError("selection manifest is missing or unsafe") from error
        if not stat.S_ISREG(info.st_mode):
            raise M6SmokeError("selection manifest is missing or unsafe")
    elif raw_path.exists() or raw_path.is_symlink():
        raise M6SmokeError("selection manifest already exists; overwrite is forbidden")
    return raw_path.resolve(strict=must_exist)


def _read_regular_once(path: Path, *, maximum_bytes: int, label: str) -> bytes:
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > maximum_bytes:
            raise M6SmokeError(f"{label} is missing, unsafe, or too large")
        data = path.read_bytes()
    except OSError as error:
        raise M6SmokeError(f"{label} is unreadable") from error
    if len(data) > maximum_bytes:
        raise M6SmokeError(f"{label} is too large")
    return data


def _source_binding(m3_root: Path, run_id: str) -> dict[str, Any]:
    try:
        return validate_source_ready(m3_root, run_id)
    except IngestionError as error:
        raise M6SmokeError(f"M3 validation failed: {error}") from error


def _normalized_source(
    m3_root: Path, binding: Mapping[str, Any],
) -> tuple[dict[str, Any], bytes, str]:
    digest = binding.get("pdf_sha256")
    expected = m3_root / "artifacts" / "extracted" / str(digest) / "normalized.json"
    extracted = Path(str(binding.get("extracted_path")))
    try:
        extracted_resolved = extracted.resolve(strict=True)
        expected_parent = expected.parent.resolve(strict=True)
    except OSError as error:
        raise M6SmokeError("M3 normalized source binding is unreadable") from error
    if (
        not isinstance(digest, str) or _RUN.fullmatch(f"ingest-{digest}") is None
        or extracted_resolved != expected_parent
    ):
        raise M6SmokeError("M3 normalized source binding is invalid")
    _no_symlink_components(expected)
    raw = _read_regular_once(
        expected, maximum_bytes=MAX_NORMALIZED_BYTES, label="M3 normalized source",
    )
    try:
        value = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise M6SmokeError("M3 normalized source is invalid") from error
    expected_keys = {
        "schema_version", "source_mode", "pages", "blocks", "lines",
        "equations", "equation_candidates", "references",
        "reference_candidates", "issues",
    }
    if (
        not isinstance(value, dict) or set(value) != expected_keys
        or value.get("schema_version") != "1.1.0"
        or type(value.get("pages")) is not int or value["pages"] < 1
        or not isinstance(value.get("blocks"), list)
        or not isinstance(value.get("lines"), list)
    ):
        raise M6SmokeError("M3 normalized source structure is invalid")
    blocks = value["blocks"]
    lines = value["lines"]
    if len(blocks) != value["pages"]:
        raise M6SmokeError("M3 normalized blocks are incomplete")
    seen_lines: set[tuple[int, int]] = set()
    by_page: dict[int, list[dict[str, Any]]] = {
        page: [] for page in range(1, value["pages"] + 1)
    }
    for line in lines:
        if (
            not isinstance(line, dict) or set(line) != {"page", "line", "text"}
            or type(line.get("page")) is not int
            or type(line.get("line")) is not int
            or not isinstance(line.get("text"), str) or "\x00" in line["text"]
            or line["page"] not in by_page or line["line"] < 0
            or (line["page"], line["line"]) in seen_lines
        ):
            raise M6SmokeError("M3 normalized lines are invalid")
        seen_lines.add((line["page"], line["line"]))
        by_page[line["page"]].append(line)
    for page, block in enumerate(blocks, 1):
        page_lines = by_page[page]
        if (
            not isinstance(block, dict)
            or set(block) != {"page", "line_start", "line_end"}
            or block.get("page") != page
            or type(block.get("line_start")) is not int
            or type(block.get("line_end")) is not int
            or block["line_start"] < 0 or block["line_end"] < block["line_start"]
            or page_lines != sorted(page_lines, key=lambda item: item["line"])
            or (page_lines and (
                page_lines[0]["line"] != block["line_start"]
                or page_lines[-1]["line"] != block["line_end"]
            ))
            or (not page_lines and (block["line_start"] != 0 or block["line_end"] != 0))
        ):
            raise M6SmokeError("M3 normalized page blocks are invalid")
    locator = expected.relative_to(m3_root).as_posix()
    return value, raw, locator


def _page_fragment(
    normalized: Mapping[str, Any], page: int,
) -> tuple[dict[str, Any], bytes]:
    block = normalized["blocks"][page - 1]
    locator = (
        f"m3-normalized:block:page-{page:04d}:"
        f"lines-{block['line_start']:06d}-{block['line_end']:06d}"
    )
    fragment = {
        "schema_version": "1.0.0", "locator": locator, "page": page,
        "line_start": block["line_start"], "line_end": block["line_end"],
        "lines": [line for line in normalized["lines"] if line["page"] == page],
    }
    raw = canonical_bytes(fragment)
    unit = {
        "unit_id": f"page-{page:04d}", "locator": locator, "page": page,
        "line_start": block["line_start"], "line_end": block["line_end"],
        "content_bytes": len(raw), "content_sha256": sha256(raw),
    }
    return unit, raw


def _segment_fragment(
    normalized: Mapping[str, Any], page: int, line_start: int, line_end: int,
) -> tuple[dict[str, Any], bytes]:
    if page < 1 or page > normalized["pages"]:
        raise M6SmokeError("selected M3 segment page does not exist")
    if line_start < 0 or line_end < line_start or line_end > 999999:
        raise M6SmokeError("selected M3 segment bounds are invalid")
    lines = [
        line for line in normalized["lines"]
        if line["page"] == page and line_start <= line["line"] <= line_end
    ]
    if [line["line"] for line in lines] != list(range(line_start, line_end + 1)):
        raise M6SmokeError(
            "selected M3 segment is empty, non-contiguous, or outside its page bounds",
        )
    locator = (
        f"m3-normalized:segment:page-{page:04d}:"
        f"lines-{line_start:06d}-{line_end:06d}"
    )
    fragment = {
        "schema_version": "2.0.0", "locator": locator, "page": page,
        "line_start": line_start, "line_end": line_end, "lines": lines,
    }
    raw = canonical_bytes(fragment)
    unit = {
        "unit_id": f"segment-{page:04d}-{line_start:06d}-{line_end:06d}",
        "locator": locator, "page": page,
        "line_start": line_start, "line_end": line_end,
        "content_bytes": len(raw), "content_sha256": sha256(raw),
    }
    return unit, raw


def _aggregate_fragment_bytes(fragments: list[bytes] | tuple[bytes, ...]) -> bytes:
    """Frame the exact ordered fragments as one canonical aggregate."""
    return canonical_bytes([json.loads(fragment) for fragment in fragments])


def _validated_segments(
    segments: list[tuple[int, int, int]] | tuple[tuple[int, int, int], ...],
) -> list[tuple[int, int, int]]:
    if not isinstance(segments, (list, tuple)) or not segments:
        raise M6SmokeError("at least one explicit numeric M3 line segment is required")
    checked: list[tuple[int, int, int]] = []
    for segment in segments:
        if (
            not isinstance(segment, (list, tuple)) or len(segment) != 3
            or any(type(number) is not int for number in segment)
        ):
            raise M6SmokeError("M3 segments must be numeric page:start:end triples")
        page, line_start, line_end = segment
        if page < 1 or page > 9999 or line_start < 0 or line_end < line_start or line_end > 999999:
            raise M6SmokeError("selected M3 segment bounds are invalid")
        checked.append((page, line_start, line_end))
    ordered = sorted(checked)
    if len(set(ordered)) != len(ordered):
        raise M6SmokeError("M3 line segments must be unique")
    previous_by_page: dict[int, tuple[int, int]] = {}
    for page, line_start, line_end in ordered:
        previous = previous_by_page.get(page)
        if previous is not None and line_start <= previous[1]:
            raise M6SmokeError("M3 line segments must not overlap")
        previous_by_page[page] = (line_start, line_end)
    return ordered


def _selection_hash(value: Mapping[str, Any]) -> str:
    return sha256(canonical_bytes({key: item for key, item in value.items() if key != "selection_hash"}))


def _validate_selection_schema(contracts: Path, value: Any) -> None:
    try:
        schema = json.loads(
            (contracts / "config/schemas/m6-context-selection.schema.json").read_text(
                encoding="utf-8",
            )
        )
        validator(schema).validate(value)
    except (OSError, UnicodeError, json.JSONDecodeError, jsonschema.ValidationError) as error:
        raise M6SmokeError("selection manifest is invalid") from error


def create_context_selection(
    contract_root: str | Path, m3_root: str | Path, m3_run_id: str,
    output: str | Path, pages: list[int] | tuple[int, ...] = (), *,
    segments: list[tuple[int, int, int]] | tuple[tuple[int, int, int], ...] = (),
    allowed_m3_parent: str | Path, allowed_selection_parent: str | Path,
) -> dict[str, Any]:
    """Create one canonical selection manifest without changing M3."""
    contracts = Path(contract_root)
    if contracts.is_symlink() or not contracts.is_dir():
        raise M6SmokeError("contract root is missing or unsafe")
    m3 = _direct_child(Path(m3_root), Path(allowed_m3_parent), must_exist=True)
    if pages and segments:
        raise M6SmokeError("page blocks and line segments cannot be mixed")
    if segments:
        selected_segments = _validated_segments(segments)
        selected_pages: list[int] = []
    else:
        if not isinstance(pages, (list, tuple)) or not pages or any(type(page) is not int for page in pages):
            raise M6SmokeError("at least one explicit integer M3 page block is required")
        if len(set(pages)) != len(pages):
            raise M6SmokeError("M3 page blocks must be unique")
        selected_pages = sorted(pages)
        selected_segments = []
    binding = _source_binding(m3, m3_run_id)
    normalized, normalized_raw, normalized_locator = _normalized_source(m3, binding)
    if selected_pages and (selected_pages[0] < 1 or selected_pages[-1] > normalized["pages"]):
        raise M6SmokeError("selected M3 page block does not exist")
    parent = Path(allowed_selection_parent).absolute()
    if not parent.exists():
        _no_symlink_components(parent, allow_missing_leaf=True)
        parent.mkdir(parents=False)
        _fsync_directory(parent.parent)
    if parent.is_symlink() or not parent.is_dir():
        raise M6SmokeError("selection runtime root is unsafe")
    target = _direct_selection_file(Path(output), parent, must_exist=False)
    if selected_segments:
        materialized = [
            _segment_fragment(normalized, page, line_start, line_end)
            for page, line_start, line_end in selected_segments
        ]
        units = [unit for unit, _ in materialized]
        fragments = [raw for _, raw in materialized]
        aggregate = _aggregate_fragment_bytes(fragments)
        schema_version = "2.0.0"
    else:
        units = [_page_fragment(normalized, page)[0] for page in selected_pages]
        aggregate = b""
        schema_version = "1.0.0"
    manifest: dict[str, Any] = {
        "schema_version": schema_version, "selection_id": target.stem,
        "m3_run_id": m3_run_id,
        "m3_binding_sha256": sha256(canonical_bytes(binding)),
        "extracted_artifact_sha256": binding["artifact_hashes"]["extracted"],
        "normalized_locator": normalized_locator,
        "normalized_sha256": sha256(normalized_raw), "units": units,
    }
    if selected_segments:
        manifest.update({
            "selection_kind": "line_segments",
            "selected_content_bytes": len(aggregate),
            "selected_content_sha256": sha256(aggregate),
        })
    manifest["selection_hash"] = _selection_hash(manifest)
    _validate_selection_schema(contracts.resolve(), manifest)
    _write_once(target, manifest)
    return {
        "status": "CREATED", "selection_manifest": str(target),
        "selection_id": target.stem, "selection_hash": manifest["selection_hash"],
        "selection_version": schema_version,
        "selected_pages": selected_pages,
        "selected_segments": [
            {"page": page, "line_start": line_start, "line_end": line_end}
            for page, line_start, line_end in selected_segments
        ],
        "m3_modified": False,
    }


def _load_selection(
    contracts: Path, m3_root: Path, binding: Mapping[str, Any],
    manifest_path: Path, allowed_selection_parent: Path,
) -> tuple[dict[str, Any], bytes, tuple[ContextItem, ...]]:
    path = _direct_selection_file(manifest_path, allowed_selection_parent, must_exist=True)
    raw = _read_regular_once(
        path, maximum_bytes=MAX_SELECTION_MANIFEST_BYTES, label="selection manifest",
    )
    try:
        value = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise M6SmokeError("selection manifest is invalid") from error
    _validate_selection_schema(contracts, value)
    if raw != canonical_bytes(value) + b"\n" or value["selection_id"] != path.stem:
        raise M6SmokeError("selection manifest is not canonical or has the wrong identity")
    if _selection_hash(value) != value["selection_hash"]:
        raise M6SmokeError("selection manifest hash diverges")
    normalized, normalized_raw, normalized_locator = _normalized_source(m3_root, binding)
    if (
        value["m3_run_id"] != binding["run_id"]
        or value["m3_binding_sha256"] != sha256(canonical_bytes(binding))
        or value["extracted_artifact_sha256"] != binding["artifact_hashes"]["extracted"]
        or value["normalized_locator"] != normalized_locator
        or value["normalized_sha256"] != sha256(normalized_raw)
    ):
        raise M6SmokeError("selection manifest M3 binding diverges")
    version = value["schema_version"]
    items: list[ContextItem] = []
    fragments: list[bytes] = []
    if version == "1.0.0":
        pages = [unit["page"] for unit in value["units"]]
        if pages != sorted(set(pages)):
            raise M6SmokeError("selection units must be unique and canonically ordered")
    else:
        triples = [
            (unit["page"], unit["line_start"], unit["line_end"])
            for unit in value["units"]
        ]
        if triples != _validated_segments(triples):
            raise M6SmokeError("selection segments are not canonically ordered")
    for recorded in value["units"]:
        if recorded["page"] > normalized["pages"]:
            raise M6SmokeError("selection unit references a missing M3 block")
        if version == "1.0.0":
            expected, fragment_raw = _page_fragment(normalized, recorded["page"])
            locator_valid = _UNIT_LOCATOR.fullmatch(recorded["locator"]) is not None
            label = "canonical M3 block"
        else:
            expected, fragment_raw = _segment_fragment(
                normalized, recorded["page"], recorded["line_start"], recorded["line_end"],
            )
            locator_valid = _SEGMENT_LOCATOR.fullmatch(recorded["locator"]) is not None
            label = "canonical M3 segment"
        if recorded != expected or not locator_valid:
            raise M6SmokeError(f"selection unit differs from its {label}")
        fragments.append(fragment_raw)
        items.append(ContextItem(
            recorded["locator"], normalized_locator,
            recorded["content_sha256"], fragment_raw.decode("ascii"),
        ))
    if version == "2.0.0":
        aggregate = _aggregate_fragment_bytes(fragments)
        if (
            value["selected_content_bytes"] != len(aggregate)
            or value["selected_content_sha256"] != sha256(aggregate)
        ):
            raise M6SmokeError("selection aggregate differs from canonical M3 segments")
    return value, raw, tuple(items)


def _selection_inspection(
    selection: Mapping[str, Any], items: tuple[ContextItem, ...],
) -> dict[str, Any]:
    fragments = [item.text.encode("ascii") for item in items]
    aggregate = _aggregate_fragment_bytes(fragments)
    return {
        "schema_version": selection["schema_version"],
        "selection_kind": (
            "whole_pages" if selection["schema_version"] == "1.0.0"
            else selection["selection_kind"]
        ),
        "unit_count": len(selection["units"]),
        "units": [dict(unit) for unit in selection["units"]],
        "fragment_content_bytes": sum(len(fragment) for fragment in fragments),
        "selected_content_bytes": len(aggregate),
        "selected_content_sha256": sha256(aggregate),
    }


@dataclass(frozen=True)
class _PreparedSmoke:
    binding: dict[str, Any]
    task: dict[str, Any]
    view: dict[str, Any]
    context: MaterializedContext
    prompt: str
    request: InferenceRequest
    selection: dict[str, Any]
    selection_bytes: bytes
    selection_manifest_sha256: str
    selection_inspection: dict[str, Any]
    admission: dict[str, Any]
    request_manifest: dict[str, Any]
    compatibility_proof: dict[str, Any]


def _policy(config: SmokeConfig, *, test_double: bool) -> dict[str, Any]:
    target_id = "official-local-single-task"
    return {
        "schema_version": "1.0.0", "enabled": True,
        "allow_local": True, "allow_remote": False, "allow_paid": False,
        "routing_mode": "deterministic",
        "targets": {
            target_id: {
                "target_id": target_id, "provider": "local-loopback",
                "model": config.model,
                "backend_type": "fake" if test_double else "local_openai_compatible",
                "enabled": True, "local": True, "paid": False, "tier": "low",
                "capabilities": ["language", "structured_output"],
                "context_limit": config.context_limit,
                "max_output_tokens": config.max_output_tokens,
                "independence_group": "official-smoke-local",
                "endpoint": config.endpoint, "api_key_env": None,
                "timeout_seconds": config.timeout_seconds,
                "fallback_target": None,
                "pricing": {
                    "currency": "USD", "input_microunits_per_million": 0,
                    "output_microunits_per_million": 0,
                    "cached_input_microunits_per_million": 0,
                },
            }
        },
        "role_routes": {
            config.role_id: {
                "targets": [target_id],
                "required_capabilities": ["language", "structured_output"],
            }
        },
        "escalation": {"enabled": False, "max_route_attempts": 1},
        "independence": {
            "jury_must_differ_from_producer_group": True, "mode": "model",
        },
    }


def _task(
    contract_root: Path, config: SmokeConfig, binding: Mapping[str, Any],
    run_id: str, clock: Any | None, locators: list[str],
) -> dict[str, Any]:
    schema = "department-packet.schema.json" if config.role_id == "S10" else "agent-proposal.schema.json"
    return {
        "schema_version": "1.1.0",
        "task_id": f"{run_id}-{config.role_id}-c0000",
        "run_id": run_id, "cycle_id": 0, "role_id": config.role_id,
        "activation_mode": "RUN", "created_at": _now(clock),
        "base_hash": binding["base_hash"],
        "scope": ["official-m6-single-task-smoke", f"role:{config.role_id}"],
        "input_locators": locators,
        "requested_output_schema": schema,
        "prompt_version": expected_prompt_version(contract_root, config.role_id, schema),
        "constraints": [
            "one_task_only", "no_m7", "no_continuation", "inputs_read_only",
            "explicit_m3_context_selection", "receipt_required",
            "reconciliation_required",
        ],
    }


def _prepare_smoke(
    contracts: Path, config: SmokeConfig, m3_root: Path, attempt: Path,
    *, allowed_selection_parent: Path, clock: Any | None,
) -> _PreparedSmoke:
    binding = _source_binding(m3_root, config.m3_run_id)
    selection, selection_raw, items = _load_selection(
        contracts, m3_root, binding, config.selection_manifest,
        allowed_selection_parent,
    )
    selection_inspection = _selection_inspection(selection, items)
    suffix = attempt.name.removeprefix("attempt-")
    run_id = f"m6-smoke-{suffix}"
    locators = [item.locator for item in items]
    task = _task(contracts, config, binding, run_id, clock, locators)
    view = {
        "task": task, "excerpts": locators, "dependent_claims": [],
        "rubric": {"locator": locators[0], "role_id": config.role_id},
        "local_history": [],
    }
    identity = {
        "task_id": task["task_id"], "privacy_mode": "deny_remote",
        "items": [item.public() for item in items],
        "omitted_binary_locators": [],
    }
    context_hash = sha256(canonical_bytes(identity))
    context_tokens = (len(canonical_bytes(identity)) + 3) // 4
    context = MaterializedContext(
        task["task_id"], "deny_remote", items, (), context_hash, context_tokens,
    )
    selection_inspection["materialized_context_bytes"] = len(
        context.prompt_fragment().encode("ascii")
    )
    try:
        compiled = compile_prompt(
            contracts, task,
            {key: task[key] for key in (
                "run_id", "cycle_id", "base_hash", "activation_mode", "scope",
                "input_locators",
            )},
        )
    except (PromptContractError, PromptIntegrityError) as error:
        raise M6SmokeError("compiled prompt validation failed") from error
    provisional = InferenceRequest.from_agent_task(
        contracts, task, prompt=compiled.text,
        required_capabilities=("language", "structured_output"),
        estimate_tokens=0, max_output_tokens=config.max_output_tokens,
        context_hash=context.context_hash, privacy_mode="deny_remote",
        single_task_department=config.role_id == "S10",
    )
    schema = model_output_schema(contracts, provisional)
    before_schema, marker, _ = compiled.text.rpartition("\n# Schema de saída\n")
    if not marker:
        raise M6SmokeError("compiled prompt lacks its output schema boundary")
    guidance = (
        "Retorne exatamente um objeto JSON e nenhum texto, Markdown ou bloco "
        "fora dele. Inclua todos e somente os campos científicos exigidos "
        "pelo schema acima. Não inclua campos de identidade ou protocolo; "
        "LOOP os deriva da AgentTask validada.\n"
    )
    if config.role_id == "S10":
        guidance += (
            "Este smoke admite somente esta tarefa. Use no_change com uma justificativa "
            "de 10 a 500 caracteres e ao menos um locator da seleção autorizada. "
            "Se não puder concluir a inspeção, use blocked e no_change_justification null. "
            "O LOOP produz o DepartmentPacket com as listas de especialistas e propostas vazias.\n"
        )
    prompt = (
        before_schema + marker + json.dumps(schema, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n\n# Contrato routed de saída\n" + guidance
        + "\n# Materialized authorized M3 selection\n" + context.prompt_fragment()
    )
    provisional = replace(provisional, prompt=prompt, prompt_hash=sha256(prompt.encode("utf-8")))
    registry = ModelRegistry(_policy(config, test_double=False), privacy_mode="deny_remote")
    target = registry.target("official-local-single-task")
    suffix_schema = ".schema.json"
    raw_schema_name = task["requested_output_schema"]
    schema_name = (
        raw_schema_name[:-len(suffix_schema)]
        if raw_schema_name.endswith(suffix_schema)
        else Path(raw_schema_name).stem
    ).replace("-", "_")
    try:
        structured = build_openai_structured_request(
            dialect=config.structured_output_dialect,
            endpoint=config.endpoint, model=config.model, prompt=prompt,
            max_output_tokens=config.max_output_tokens,
            target_max_output_tokens=target.max_output_tokens,
            schema_name=schema_name, schema=schema,
        )
    except InferenceError as error:
        raise M6SmokeError("structured request construction failed") from error
    compatibility = audit_local_ollama_compatibility(
        config.endpoint, config.structured_output_dialect,
    )
    request_body_bytes = len(structured.body_bytes)
    safe_input_tokens = max(1, (
        request_body_bytes * REQUEST_TOKEN_SAFETY_MULTIPLIER
        + REQUEST_BYTES_PER_TOKEN - 1
    ) // REQUEST_BYTES_PER_TOKEN)
    total_admission_tokens = (
        safe_input_tokens + config.max_output_tokens + CONTEXT_OVERHEAD_TOKENS
    )
    admission = {
        "compiled_prompt_and_context_bytes": len(prompt.encode("utf-8")),
        "request_body_bytes": request_body_bytes,
        "request_body_sha256": sha256(structured.body_bytes),
        "bytes_per_token_assumption": REQUEST_BYTES_PER_TOKEN,
        "token_safety_multiplier": REQUEST_TOKEN_SAFETY_MULTIPLIER,
        "estimated_input_tokens": safe_input_tokens,
        "safe_input_token_upper_bound": safe_input_tokens,
        "reserved_output_tokens": config.max_output_tokens,
        "overhead_tokens": CONTEXT_OVERHEAD_TOKENS,
        "context_margin_tokens": CONTEXT_OVERHEAD_TOKENS,
        "total_admission_tokens": total_admission_tokens,
        "context_limit": config.context_limit,
        "headroom_tokens": config.context_limit - total_admission_tokens,
        "status": "READY" if total_admission_tokens <= config.context_limit else "BLOCKED",
    }
    if admission["total_admission_tokens"] > config.context_limit:
        raise M6SmokeError(
            "structured request exceeds context_limit before attempt creation "
            f"(safe_input={safe_input_tokens}, "
            f"reserved_output={config.max_output_tokens}, "
            f"margin={CONTEXT_OVERHEAD_TOKENS}, "
            f"total={admission['total_admission_tokens']}, "
            f"limit={config.context_limit})",
            inspection={
                "selection": selection_inspection,
                "context_hash": context.context_hash,
                "request": structured.manifest(),
                "admission": admission,
            },
        )
    request = replace(provisional, estimate_tokens=safe_input_tokens)
    request_manifest: dict[str, Any] = {
        "schema_version": "1.0.0",
        "request": structured.manifest(),
        "compatibility": compatibility,
        "admission": admission,
    }
    request_manifest["request_manifest_sha256"] = sha256(canonical_bytes(request_manifest))
    return _PreparedSmoke(
        binding, task, view, context, prompt, request, selection, selection_raw,
        sha256(selection_raw), selection_inspection, admission, request_manifest,
        compatibility,
    )


def preflight_official_smoke(
    contract_root: str | Path, config: SmokeConfig, *,
    allowed_m3_parent: str | Path, allowed_attempt_parent: str | Path,
    allowed_selection_parent: str | Path, clock: Any | None = None,
) -> dict[str, Any]:
    """Validate the exact future prompt without creating an M6 attempt."""
    if not isinstance(config, SmokeConfig):
        raise M6SmokeError("validated SmokeConfig is required")
    contracts = Path(contract_root)
    if contracts.is_symlink() or not contracts.is_dir():
        raise M6SmokeError("contract root is missing or unsafe")
    contracts = contracts.resolve()
    m3_root = _direct_child(config.m3_root, Path(allowed_m3_parent), must_exist=True)
    attempt = _direct_child(config.attempt_root, Path(allowed_attempt_parent), must_exist=False)
    if _ATTEMPT.fullmatch(attempt.name) is None:
        raise M6SmokeError("attempt root must end in a new attempt UUID")
    _deadline_allows(config, clock)
    prepared = _prepare_smoke(
        contracts, config, m3_root, attempt,
        allowed_selection_parent=Path(allowed_selection_parent), clock=clock,
    )
    return {
        "status": "READY", "attempt_created": False, "calls": 0,
        "selection_id": prepared.selection["selection_id"],
        "selection_hash": prepared.selection["selection_hash"],
        "selection_manifest_sha256": prepared.selection_manifest_sha256,
        "selection": prepared.selection_inspection,
        "m3_binding_sha256": sha256(canonical_bytes(prepared.binding)),
        "context_hash": prepared.context.context_hash,
        "admission": prepared.admission,
        "request_manifest": prepared.request_manifest,
    }


def run_official_smoke(
    contract_root: str | Path, config: SmokeConfig, *,
    allowed_m3_parent: str | Path, allowed_attempt_parent: str | Path,
    allowed_selection_parent: str | Path,
    human_authorized: bool = False, allow_test_doubles: bool = False,
    backend: Any | None = None, clock: Any | None = None,
) -> dict[str, Any]:
    """Execute at most one routed call; the attempt can never be resumed."""
    if not isinstance(config, SmokeConfig):
        raise M6SmokeError("validated SmokeConfig is required")
    if type(human_authorized) is not bool or type(allow_test_doubles) is not bool:
        raise M6SmokeError("execution authorizations must be strictly boolean")
    if not config.enabled:
        return {"status": "DISABLED", "executed": False, "calls": 0}
    if not human_authorized:
        raise M6SmokeError("fresh human authorization is required")

    contracts = Path(contract_root)
    if contracts.is_symlink() or not contracts.is_dir():
        raise M6SmokeError("contract root is missing or unsafe")
    contracts = contracts.resolve()
    m3_root = _direct_child(config.m3_root, Path(allowed_m3_parent), must_exist=True)
    attempt = _direct_child(config.attempt_root, Path(allowed_attempt_parent), must_exist=False)
    if _ATTEMPT.fullmatch(attempt.name) is None:
        raise M6SmokeError("attempt root must end in a new attempt UUID")
    is_double = getattr(backend, "is_test_double", False) is True
    if is_double and not allow_test_doubles:
        raise M6SmokeError("test double requires API-only authorization")
    if allow_test_doubles and not is_double:
        raise M6SmokeError("test-double authorization requires an explicit test double")
    if backend is not None and not is_double and not isinstance(backend, LocalOpenAICompatibleBackend):
        raise M6SmokeError("production backend injection is not permitted")
    _deadline_allows(config, clock)
    prepared = _prepare_smoke(
        contracts, config, m3_root, attempt,
        allowed_selection_parent=Path(allowed_selection_parent), clock=clock,
    )

    attempt.parent.mkdir(parents=False, exist_ok=True)
    if attempt.parent.is_symlink():
        raise M6SmokeError("attempt parent is unsafe")
    attempt.mkdir(exist_ok=False)
    _fsync_directory(attempt.parent)
    for relative in ("state", "state/locks", "state/budgets", "logs", "inputs"):
        directory = attempt / relative
        directory.mkdir()
        _fsync_directory(directory.parent)

    suffix = attempt.name.removeprefix("attempt-")
    run_id = f"m6-smoke-{suffix}"
    _write_once(attempt / "smoke-config.json", config.public())
    _write_once(attempt / "source-binding.json", prepared.binding)
    _write_once(attempt / "authorization.json", {
        "schema_version": "1.0.0", "run_id": run_id,
        "human_authorized": True, "authorized_at": _now(clock),
        "scope": "one-local-routed-M6-task",
    })

    task = prepared.task
    view = prepared.view
    context = prepared.context
    prompt = prepared.prompt
    estimate = prepared.admission["estimated_input_tokens"]
    _write_once_bytes(
        attempt / "inputs" / "context-selection.json", prepared.selection_bytes,
    )
    _write_once(attempt / "inputs" / "task.json", task)
    _write_once(attempt / "inputs" / "view.json", view)
    _write_once_bytes(attempt / "inputs" / "prompt.txt", prompt.encode("utf-8"))
    _write_once(attempt / "inputs" / "prompt-manifest.json", {
        "prompt_sha256": sha256(prompt.encode("utf-8")),
        "context_hash": context.context_hash,
        "estimated_tokens": estimate,
        "selection_hash": prepared.selection["selection_hash"],
        "selection_manifest_sha256": prepared.selection_manifest_sha256,
        "admission": prepared.admission,
        "request_manifest_sha256": prepared.request_manifest["request_manifest_sha256"],
        "compatibility_proof_sha256": prepared.compatibility_proof["compatibility_proof_sha256"],
    })
    _write_once(attempt / "inputs" / "request-manifest.json", prepared.request_manifest)

    policy = _policy(config, test_double=is_double)
    registry = ModelRegistry(policy, privacy_mode="deny_remote")
    limits = BudgetLimits(
        total_tokens=config.context_limit,
        per_cycle_tokens=config.context_limit,
        per_department_tokens=config.context_limit,
        per_role_tokens=config.context_limit,
        per_model_tokens=config.context_limit,
        max_calls=1, max_concurrent_children=1, max_retries=0,
        max_wall_time_seconds=config.timeout_seconds, max_cycles=1,
        max_cycles_without_improvement=0, max_extra_judgments=0,
    )
    config_hash = sha256(canonical_bytes(config.public()))
    ledger = BudgetLedger(
        attempt, run_id, limits=limits, config_hash=config_hash,
        currency="USD", max_run_cost_microunits=config.max_cost_microunits, live_enabled=True,
        deadline_at=config.deadline_utc, clock=clock,
        inference_policy=policy, routing_policy_hash=registry.policy_hash,
    )
    ledger.authorize(RunAuthorization(
        run_id, None, config_hash, None, None, config.context_limit,
        _now(ledger.clock),
        "run-command" if config.max_cost_microunits is None else "fresh-human-authorization-current-invocation",
        registry.policy_hash, config.max_cost_microunits,
        "USD" if config.max_cost_microunits is not None else None,
    ))
    selected_backend = backend or LocalOpenAICompatibleBackend(
        project_root=contracts,
        structured_output_dialect=config.structured_output_dialect,
    )
    runtime = InferenceRuntime(
        attempt, ledger, registry,
        {"fake" if is_double else "local_openai_compatible": selected_backend},
        clock=clock, contract_root=contracts,
    )
    request = prepared.request

    try:
        # The second full M3 check is deliberately adjacent to route/reserve/send.
        _deadline_allows(config, clock)
        second_binding = _source_binding(m3_root, config.m3_run_id)
        if canonical_bytes(second_binding) != canonical_bytes(prepared.binding):
            raise M6SmokeError("M3 binding changed while the smoke was prepared")
        second_selection, second_raw, second_items = _load_selection(
            contracts, m3_root, second_binding, config.selection_manifest,
            Path(allowed_selection_parent),
        )
        if (
            canonical_bytes(second_selection) != canonical_bytes(prepared.selection)
            or sha256(second_raw) != prepared.selection_manifest_sha256
            or tuple(item.public() for item in second_items)
            != tuple(item.public() for item in prepared.context.items)
        ):
            raise M6SmokeError("M3 selection changed while the smoke was prepared")
        _deadline_allows(config, clock)
        result = runtime.execute(
            request, live=not is_double, allow_test_doubles=is_double,
        )
    except InferenceBackendError as error:
        ledger.stop("single_task_smoke_terminal_failure")
        status = "UNCERTAIN" if error.sent else "FAILED_PRE_SEND"
        outcome = {
            "schema_version": "1.0.0", "status": status,
            "run_id": run_id, "role_id": config.role_id, "calls": 1,
            "receipt_created": False, "retry_performed": False,
            "refund_performed": False, "m7_started": False,
            "reason_code": error.reason_code,
        }
        _write_once(attempt / "outcome.json", outcome)
        return outcome
    except (M6SmokeError, InferenceError, BudgetError) as error:
        ledger.stop("single_task_smoke_terminal_failure")
        status_view = ledger.status()
        reservations = status_view["reservations"]
        receipts = runtime.store.receipts()
        if any(item.get("status") == "UNCERTAIN" for item in reservations):
            status = "UNCERTAIN"
        elif isinstance(error, InferenceOutputError):
            status = "FAILED_OUTPUT"
        else:
            status = "FAILED_CLOSED"
        outcome = {
            "schema_version": "1.0.0", "status": status,
            "run_id": run_id, "role_id": config.role_id,
            "calls": len(reservations), "receipt_created": bool(receipts),
            "retry_performed": False, "refund_performed": False,
            "m7_started": False, "reason_code": type(error).__name__,
        }
        _write_once(attempt / "outcome.json", outcome)
        return outcome

    ledger.stop("single_task_smoke_complete")
    outcome = {
        "schema_version": "1.0.0", "status": "STOPPED_AFTER_ONE_TASK",
        "run_id": run_id, "role_id": config.role_id, "calls": 1,
        "receipt_created": result.get("receipt") is not None,
        "reconciled": result.get("reconciled", {}).get("status") == "RECONCILED",
        "retry_performed": False, "refund_performed": False,
        "m7_started": False,
        "call_id": result.get("receipt", {}).get("call_id"),
    }
    _write_once(attempt / "outcome.json", outcome)
    return outcome


__all__ = [
    "M6SmokeError", "SMOKE_ROLES", "SmokeConfig", "W11_MIN_OUTPUT_TOKENS",
    "audit_local_ollama_compatibility", "create_context_selection",
    "preflight_official_smoke", "run_official_smoke",
]
