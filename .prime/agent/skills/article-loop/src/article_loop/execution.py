"""M12.5.1 dual execution wiring, offline and fail-closed by default.

The module does not start Prime or a model.  It selects the already-authorized
execution layer per department, gives routed departments a durable local
control actor, materializes only M6-authorized context, and returns scientific
output through the existing M6 receipt boundary.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from typing import Any, Callable, Mapping

import jsonschema

from .activation import ALL_DEPARTMENTS, EXTENSION_CHILDREN, EXTENSION_ROLES, WORKER_ROLES
from .schema_validation import validator
from .schema_contract import size_limits
from .scientific_brief import compile_brief
from .adapters import ChildHandle, M6OperationalAdapter, PrimeRLMAdapter
from .budget import load_budget_config
from .inference import (
    InferenceContextExceeded, InferenceRequest, InferenceRuntime, InferenceSchemaRejected, ModelRegistry, PRIVACY_MODES,
    agent_proposal_model_schema, canonical_bytes, load_requested_output_schema, sha256, visible_json,
)
from .orchestrator import Orchestrator, SCHEMA_VERSION as M6_SCHEMA_VERSION
from .prejury_feedback import INPUT_CONTRACT, PreJuryFeedback
from .prompts import PromptRegistry, embedded_schema


DEPARTMENTS = frozenset(ALL_DEPARTMENTS)
WORKERS = frozenset({*WORKER_ROLES, *EXTENSION_ROLES})
TEXT_SUFFIXES = frozenset({".txt", ".tex", ".bib", ".md", ".json", ".yaml", ".yml"})
_ROLE_SUFFIX = re.compile(r"-(s[1-7]0|w[1-7][1-3])\Z")


class ExecutionError(RuntimeError):
    """Execution configuration, context, or dual-layer integration failed."""


class WorkerPrerequisiteDiscarded(ExecutionError):
    """An input worker was discarded, so this dependent work cannot start."""


class ContextMaterializationExceeded(ExecutionError):
    """The authorized source material does not fit the declared context."""


@dataclass(frozen=True)
class ExecutionPolicy:
    enabled: bool
    mode: str
    departments: Mapping[str, str]
    remote_content_mode: str
    config_hash: str

    @classmethod
    def from_mapping(cls, config: Mapping[str, Any]) -> "ExecutionPolicy":
        execution = config.get("execution")
        privacy = config.get("privacy")
        if not isinstance(execution, Mapping) or set(execution) != {
            "schema_version", "enabled", "mode", "departments",
        }:
            raise ExecutionError("execution configuration fields are invalid")
        if execution.get("schema_version") != "1.0.0" or execution.get("mode") != "dual":
            raise ExecutionError("execution configuration version/mode is invalid")
        if type(execution.get("enabled")) is not bool:
            raise ExecutionError("execution.enabled must be boolean")
        departments = execution.get("departments")
        if not isinstance(departments, Mapping) or any(
            role not in DEPARTMENTS or layer not in {"prime", "routed"}
            for role, layer in departments.items()
        ):
            raise ExecutionError("execution department map is invalid")
        if not isinstance(privacy, Mapping) or set(privacy) != {
            "schema_version", "remote_content_mode",
        }:
            raise ExecutionError("privacy configuration fields are invalid")
        privacy_mode = privacy.get("remote_content_mode")
        if privacy.get("schema_version") != "1.0.0" or privacy_mode not in PRIVACY_MODES:
            raise ExecutionError("privacy configuration is invalid")
        return cls(
            execution["enabled"], execution["mode"], dict(departments),
            privacy_mode, sha256(canonical_bytes(config)),
        )

    @classmethod
    def from_project(cls, root: str | Path) -> "ExecutionPolicy":
        return cls.from_mapping(load_budget_config(root))

    def layer(self, department: str) -> str:
        if department not in DEPARTMENTS:
            raise ExecutionError("unknown department")
        if not self.enabled:
            raise ExecutionError("execution is disabled")
        try:
            return self.departments[department]
        except KeyError as error:
            raise ExecutionError("department has no execution layer") from error


@dataclass(frozen=True)
class ContextItem:
    locator: str
    source: str
    sha256: str
    text: str

    def public(self) -> dict[str, Any]:
        return {"locator": self.locator, "source": self.source, "sha256": self.sha256, "text": self.text}


@dataclass(frozen=True)
class MaterializedContext:
    task_id: str
    privacy_mode: str
    items: tuple[ContextItem, ...]
    omitted_binary_locators: tuple[str, ...]
    context_hash: str
    estimated_tokens: int

    def prompt_fragment(self, *, technical_role: str | None = None, literal: bool = False) -> str:
        items = [item.public() for item in self.items]
        if technical_role is not None:
            items = _review_prompt_items(items, technical_role)
        value = {
            "task_id": self.task_id,
            "privacy_mode": self.privacy_mode,
            "items": items,
            "omitted_binary_locators": list(self.omitted_binary_locators),
            "context_hash": self.context_hash,
        }
        if technical_role is not None:
            return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return visible_json(value) if literal else canonical_bytes(value).decode("ascii")


def _review_prompt_items(items: list[dict], role: str) -> list[dict]:
    from .technical_review import prompt_evidence

    projected = []
    for item in items:
        source = item["source"]
        locator = item["locator"]
        if source == "closed-view" and locator.startswith("blackboard:"):
            if json.loads(item["text"]) == [{"locator": locator}]:
                continue
        if source.startswith("state/formal/") and locator.startswith("readonly:history:sha256:"):
            if source.endswith(f"/history-{role}.json") and json.loads(item["text"])["receipts"] == []:
                continue
        if (source.startswith("state/formal/") and locator.startswith("readonly:amkl:")
                and source.rsplit("/", 1)[-1] in {f"{role}.json", "technical-requests.json"}):
            data = json.loads(item["text"])
            if source.endswith("/technical-requests.json"):
                data = prompt_evidence(data)
            projected.append({**{key: value for key, value in item.items() if key != "text"}, "data": data})
        else:
            projected.append(item)
    return projected


class ContextMaterializer:
    """Resolve only locators present in an AgentTask and its closed M5 view."""

    def __init__(self, root: str | Path, *, schema_root: str | Path | None = None):
        raw = Path(root)
        if raw.is_symlink() or not raw.is_dir():
            raise ExecutionError("context root must be a regular directory")
        self.root = raw.resolve()
        contract = raw if schema_root is None else Path(schema_root)
        if contract.is_symlink() or not contract.is_dir():
            raise ExecutionError("context schema root must be a regular directory")
        self.schema_root = contract.resolve()

    def _contained(self, raw: str) -> Path:
        path = Path(raw)
        if not path.is_absolute():
            path = self.root / path
        current = Path(path.anchor)
        for component in path.parts[1:]:
            current = current / component
            if current.is_symlink():
                raise ExecutionError("context locator crosses a symlink")
        try:
            resolved = path.resolve(strict=True)
        except OSError as error:
            raise ExecutionError("context locator does not exist") from error
        if resolved != self.root and self.root not in resolved.parents:
            raise ExecutionError("context locator escapes the project root")
        current = resolved
        while current != self.root:
            if current.is_symlink():
                raise ExecutionError("context locator crosses a symlink")
            current = current.parent
        return resolved

    @staticmethod
    def _read_text(path: Path, *, maximum_bytes: int) -> str:
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            raise ExecutionError("context source is not an authorized text file")
        if type(maximum_bytes) is not int or maximum_bytes < 0:
            raise ExecutionError("context source byte bound is invalid")
        try:
            if path.stat().st_size > maximum_bytes:
                raise ContextMaterializationExceeded("context source exceeds the materialization byte bound")
            data = path.read_bytes()
            text = data.decode("utf-8")
        except (OSError, UnicodeError) as error:
            raise ExecutionError("context text is unreadable") from error
        if len(data) > maximum_bytes:
            raise ContextMaterializationExceeded("context source exceeds the materialization byte bound")
        if "\x00" in text:
            raise ExecutionError("context text contains a NUL byte")
        return text

    def _path_items(
        self, locator: str, raw_path: str, *, maximum_bytes: int,
    ) -> tuple[list[ContextItem], bool]:
        path = self._contained(raw_path)
        if path.is_file() and path.suffix.lower() == ".pdf":
            # Deliberately do not open or hash the immutable binary PDF.  M3's
            # extracted text locator is a separate required task input.
            return [], True
        if path.is_dir():
            # M6 already uses M3 artifact-package locators.  Their only
            # text-bearing members admitted here are a fixed manifest and the
            # extracted aggregate text; recursive discovery would make prompt
            # size and scope depend on the full artifact tree.
            package_roots = (
                self.root / "artifacts" / "extracted",
                self.root / "artifacts" / "rendered",
            )
            if not any(path.parent == package_root for package_root in package_roots):
                raise ExecutionError("context directory is not a canonical M3 package")
            result: list[ContextItem] = []
            for name in ("manifest.json", "text.txt"):
                candidate = path / name
                if not candidate.exists():
                    continue
                if candidate.is_symlink() or not candidate.is_file():
                    raise ExecutionError("context package member is unsafe")
                text = self._read_text(candidate, maximum_bytes=maximum_bytes)
                source = str(candidate.relative_to(self.root))
                result.append(ContextItem(locator, source, sha256(text.encode("utf-8")), text))
                maximum_bytes -= len(text.encode("utf-8"))
            if not result:
                raise ExecutionError("context package has no authorized text member")
            return result, False
        text = self._read_text(path, maximum_bytes=maximum_bytes)
        source = str(path.relative_to(self.root))
        digest = sha256(text.encode("utf-8"))
        if path.name == "context.tex" and path.parent.parent == self.root / "artifacts/extracted":
            if digest != path.parent.name or path.stat().st_mode & 0o222:
                raise ExecutionError("LaTeX context copy differs from its frozen SHA-256")
        return [ContextItem(locator, source, digest, text)], False

    def _blackboard_item(
        self, run_id: str, locator: str, view: Mapping[str, Any], *, maximum_bytes: int,
    ) -> ContextItem:
        token = locator.split(":", 1)[1]
        matching = []
        source = "closed-view"
        for key in ("dependent_claims", "local_history"):
            matching.extend(
                dict(value) for value in view.get(key, [])
                if isinstance(value, Mapping) and value.get("locator") == locator
            )
        directory = self.root / "state" / "blackboard" / run_id
        remaining_bytes = maximum_bytes
        if directory.exists():
            directory = self._contained(str(directory))
            for path in sorted(directory.glob("*.jsonl")):
                if path.is_symlink() or not path.is_file():
                    raise ExecutionError("blackboard ledger is unsafe")
                try:
                    data = path.read_bytes()
                    if len(data) > remaining_bytes:
                        raise ContextMaterializationExceeded("blackboard source exceeds the materialization byte bound")
                    remaining_bytes -= len(data)
                    for line in data.decode("utf-8").splitlines():
                        value = json.loads(line)
                        if isinstance(value, Mapping) and (
                            value.get("record_id") == token or value.get("claim_id") == token
                        ):
                            matching.append(dict(value))
                            source = str(path.relative_to(self.root))
                except (OSError, UnicodeError, json.JSONDecodeError) as error:
                    raise ExecutionError("blackboard ledger is unreadable") from error
        text = canonical_bytes(matching).decode("ascii")
        if len(text.encode("ascii")) > maximum_bytes:
            raise ContextMaterializationExceeded("blackboard context exceeds the materialization byte bound")
        return ContextItem(locator, source, sha256(text.encode("ascii")), text)

    def _editorial_excerpt(self, locator: str, cycle: int) -> ContextItem:
        from .latex_source import MAX_TEX_BYTES

        items, binary = self._path_items(
            locator, locator.removeprefix("readonly:"), maximum_bytes=MAX_TEX_BYTES,
        )
        if binary or len(items) != 1:
            raise ExecutionError("editorial excerpt must come from one frozen LaTeX source")
        source = items[0]
        data = source.text.encode("utf-8")
        width = 3_200
        sections = max(1, (len(data) + width - 1) // width)
        offset = (cycle % sections) * width

        def boundary(position: int) -> int:
            if position in {0, len(data)}:
                return position
            newline = data.rfind(b"\n", max(0, position - 256), position)
            if newline >= 0:
                return newline + 1
            while data[position] & 0xC0 == 0x80:
                position -= 1
            return position

        start = boundary(offset)
        end = boundary(min(offset + width, len(data)))
        first = data.count(b"\n", 0, start) + 1
        last = first + data[start:end].rstrip(b"\r\n").count(b"\n")
        text = f"Linhas {first}–{last} da fonte congelada.\n\n" + data[start:end].decode("utf-8")
        return ContextItem(source.locator, source.source, sha256(text.encode("utf-8")), text)

    def materialize(
        self, task: Mapping[str, Any], view: Mapping[str, Any], *,
        privacy_mode: str, context_limit: int, max_output_tokens: int,
        overhead_tokens: int = 512, editorial_source: str | None = None,
    ) -> MaterializedContext:
        if privacy_mode not in PRIVACY_MODES:
            raise ExecutionError("privacy mode is invalid")
        schema_path = self.schema_root / "config/schemas/agent-task.schema.json"
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            validator(schema).validate(task)
        except (OSError, json.JSONDecodeError, jsonschema.ValidationError) as error:
            raise ExecutionError("AgentTask is invalid") from error
        if not isinstance(view, Mapping) or view.get("task") != task:
            raise ExecutionError("closed view is not bound to AgentTask")
        if any(type(value) is not int or value < 0 for value in (context_limit, max_output_tokens, overhead_tokens)):
            raise ExecutionError("context limits must be non-negative integers")
        remaining_context_tokens = context_limit - max_output_tokens - overhead_tokens
        if remaining_context_tokens < 0:
            raise ExecutionError("context output and overhead exceed the target context limit")
        remaining_source_bytes = remaining_context_tokens * 4
        authorized = set(task["input_locators"])
        view_locators: set[str] = set()
        for key in ("excerpts",):
            values = view.get(key, [])
            if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
                raise ExecutionError("closed view locators are invalid")
            view_locators.update(values)
        for key in ("dependent_claims", "local_history"):
            values = view.get(key, [])
            if not isinstance(values, list):
                raise ExecutionError("closed view items are invalid")
            for value in values:
                if not isinstance(value, Mapping) or not isinstance(value.get("locator"), str):
                    raise ExecutionError("closed view item lacks a locator")
                view_locators.add(value["locator"])
        rubric = view.get("rubric")
        if rubric is not None:
            if not isinstance(rubric, Mapping) or not isinstance(rubric.get("locator"), str):
                raise ExecutionError("closed rubric locator is invalid")
            view_locators.add(rubric["locator"])
        if not view_locators.issubset(authorized):
            raise ExecutionError("closed view widens AgentTask locators")
        items: list[ContextItem] = []
        omitted: list[str] = []
        if editorial_source is not None:
            if editorial_source not in view_locators or not editorial_source.startswith("readonly:"):
                raise ExecutionError("editorial source is outside the authorized view")
            excerpt = self._editorial_excerpt(editorial_source, task["cycle_id"])
            items.append(excerpt)
        for locator in sorted(view_locators) if editorial_source is None else ():
            if locator.startswith("readonly:history:sha256:"):
                _, _, _, digest, path = locator.split(":", 4)
                resolved, binary = self._path_items(locator, path, maximum_bytes=remaining_source_bytes)
                if binary or len(resolved) != 1 or resolved[0].sha256 != digest:
                    raise ExecutionError("historical task view differs from its admitted hash")
            elif locator.startswith("readonly:history:"):
                resolved, binary = self._path_items(
                    locator, locator[len("readonly:history:"):],
                    maximum_bytes=remaining_source_bytes,
                )
            elif locator.startswith("readonly:amkl:"):
                _, _, digest, path = locator.split(":", 3)
                resolved, binary = self._path_items(
                    locator, path, maximum_bytes=remaining_source_bytes,
                )
                if binary or len(resolved) != 1 or resolved[0].sha256 != digest:
                    raise ExecutionError("AMKL task view differs from its admitted hash")
            elif locator.startswith("readonly:"):
                resolved, binary = self._path_items(
                    locator, locator[len("readonly:"):],
                    maximum_bytes=remaining_source_bytes,
                )
            elif locator.startswith("blackboard:"):
                resolved = [self._blackboard_item(
                    task["run_id"], locator, view,
                    maximum_bytes=remaining_source_bytes,
                )]
                binary = False
            else:
                raise ExecutionError("unsupported context locator")
            items.extend(resolved)
            remaining_source_bytes -= sum(len(item.text.encode("utf-8")) for item in resolved)
            if binary:
                omitted.append(locator)
        if task["role_id"] in {"W21", "W22"}:
            source = next((item for item in items if (
                (item.source.startswith("artifacts/extracted/") and item.source.endswith("/context.tex"))
                or (item.source.startswith("versions/champion/") and item.source.endswith("/latex-source/paper.tex"))
            )), None)
            review = next((item for item in items if item.locator.startswith("readonly:amkl:")
                           and item.source.startswith("state/formal/")
                           and item.source.endswith("/technical-requests.json")), None)
            if source is not None and review is not None:
                requests = json.loads(review.text)["requests"]
                if requests and all(row["before"].get("latex-source/paper.tex") == source.text for row in requests):
                    items.remove(source)
        if omitted and not items:
            raise ExecutionError("binary PDF locator has no authorized extracted text companion")
        identity = {
            "task_id": task["task_id"], "privacy_mode": privacy_mode,
            "items": [item.public() for item in items],
            "omitted_binary_locators": omitted,
        }
        context_hash = sha256(canonical_bytes(identity))
        estimated = (len(canonical_bytes(identity)) + 3) // 4
        if estimated + max_output_tokens + overhead_tokens > context_limit:
            raise ContextMaterializationExceeded("materialized context exceeds the target context limit")
        return MaterializedContext(
            task["task_id"], privacy_mode, tuple(items), tuple(omitted),
            context_hash, estimated,
        )

    @staticmethod
    def enforce_remote_policy(context: MaterializedContext, *, target_local: bool) -> None:
        if type(target_local) is not bool:
            raise ExecutionError("target locality must be boolean")
        if not target_local and context.privacy_mode == "deny_remote":
            raise ExecutionError("privacy policy denies remote content")


class RoutedControlAdapter:
    """Operational, local control actor; it persists handles, never model text."""

    is_prime = False
    is_test_double = False

    def __init__(self, root: str | Path, run_id: str, *, actor_role: str, actor_id: str, depth: int):
        self.root = Path(root).resolve()
        self.run_id = run_id
        self.actor_role = actor_role
        self.actor_id = actor_id
        self.depth = depth
        self.directory = self.root / "state" / "execution" / run_id / "handles"
        self.actors_directory = self.root / "state" / "execution" / run_id / "actors"
        self.lock_path = self.root / "state" / "locks" / f"{run_id}.execution.lock"
        for path in (self.root / "state/execution", self.root / "state/execution" / run_id, self.directory, self.actors_directory, self.root / "state/locks"):
            if path.exists() and (path.is_symlink() or not path.is_dir()):
                raise ExecutionError("unsafe execution state directory")
            path.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def _lock(self):
        if self.lock_path.is_symlink():
            raise ExecutionError("execution lock is symlinked")
        with self.lock_path.open("a+", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)

    @staticmethod
    def _role(name: str) -> str:
        match = _ROLE_SUFFIX.search(name)
        if match is None:
            raise ExecutionError("deterministic child name lacks a role")
        return match.group(1).upper()

    def _expected(self, role: str) -> bool:
        if self.actor_role == "M00":
            return self.depth == 0 and role in DEPARTMENTS
        return self.actor_role in DEPARTMENTS and self.depth == 1 and role in WORKERS and role[1] == self.actor_role[1]

    def _read(self, path: Path) -> ChildHandle:
        if path.is_symlink() or not path.is_file():
            raise ExecutionError("routed handle is unsafe")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise ExecutionError("routed handle is invalid") from error
        fields = {"child_id", "name", "session_dir", "model", "parent_id", "actor_role", "depth", "prompt_hash"}
        if not isinstance(value, dict) or set(value) != fields:
            raise ExecutionError("routed handle fields are invalid")
        handle = ChildHandle(**{key: value[key] for key in fields - {"prompt_hash"}})
        if handle.parent_id != self.actor_id or handle.actor_role != self.actor_role or handle.depth != self.depth + 1:
            raise ExecutionError("routed handle parent/depth differs")
        return handle

    async def spawn(self, prompt: str, *, name: str) -> ChildHandle:
        if not isinstance(prompt, str) or not prompt or not isinstance(name, str):
            raise ExecutionError("routed admission input is invalid")
        role = self._role(name)
        if not self._expected(role):
            raise ExecutionError("routed control actor cannot admit this role")
        child_id = "routed-" + hashlib.sha256(f"{self.run_id}\0{self.actor_id}\0{name}".encode()).hexdigest()[:40]
        path = self.directory / f"{child_id}.json"
        value = {
            "child_id": child_id, "name": name,
            "session_dir": str(self.actors_directory / child_id),
            "model": None, "parent_id": self.actor_id,
            "actor_role": self.actor_role, "depth": self.depth + 1,
            "prompt_hash": sha256(prompt.encode("utf-8")),
        }
        encoded = canonical_bytes(value) + b"\n"
        with self._lock():
            actor_directory = self.actors_directory / child_id
            if actor_directory.exists() and (actor_directory.is_symlink() or not actor_directory.is_dir()):
                raise ExecutionError("routed actor directory is unsafe")
            actor_directory.mkdir(exist_ok=True)
            actors_fd = os.open(self.actors_directory, os.O_RDONLY)
            try: os.fsync(actors_fd)
            finally: os.close(actors_fd)
            if path.exists():
                if path.read_bytes() != encoded:
                    raise ExecutionError("conflicting routed admission")
            else:
                descriptor, temporary_name = tempfile.mkstemp(prefix=".tmp-handle-", dir=self.directory)
                temporary = Path(temporary_name)
                try:
                    with os.fdopen(descriptor, "wb") as stream:
                        stream.write(encoded); stream.flush(); os.fsync(stream.fileno())
                    os.replace(temporary, path)
                    directory_fd = os.open(self.directory, os.O_RDONLY)
                    try: os.fsync(directory_fd)
                    finally: os.close(directory_fd)
                finally:
                    if temporary.exists(): temporary.unlink()
        return self._read(path)

    async def list_subagents(self) -> list[ChildHandle]:
        result = []
        for path in sorted(self.directory.glob("routed-*.json")):
            try:
                handle = self._read(path)
            except ExecutionError:
                value = json.loads(path.read_text(encoding="utf-8"))
                if value.get("parent_id") != self.actor_id:
                    continue
                raise
            if handle.parent_id == self.actor_id:
                result.append(handle)
        return result

    async def send_parent(self, message: str) -> None:
        # M6 already persists the receipt.  The control actor deliberately
        # retains no copy of the message or scientific content.
        if not isinstance(message, str) or not message:
            raise ExecutionError("receipt envelope is invalid")

    async def delete_subagent(self, child_id: str) -> None:
        # Cancellation remains journaled by M6.  Durable handles are evidence
        # and therefore are not deleted by this adapter.
        if child_id not in {item.child_id for item in await self.list_subagents()}:
            raise ExecutionError("routed child is not owned by this actor")

    async def preflight(self) -> dict[str, Any]:
        return {"adapter": "routed_control", "actor_role": self.actor_role, "depth": self.depth, "persistent": True, "network": False}

    def for_child(self, child: ChildHandle, *, actor_role: str) -> "RoutedControlAdapter":
        if child.parent_id != self.actor_id or child.depth != self.depth + 1:
            raise ExecutionError("child does not belong to routed actor")
        return RoutedControlAdapter(
            self.root, self.run_id, actor_role=actor_role,
            actor_id=child.child_id, depth=child.depth,
        )


class DualExecutionAdapter(M6OperationalAdapter):
    """Root M6 adapter choosing Prime or routed control per department."""

    actor_role = "M00"
    actor_id = "root"
    depth = 0
    # This is a project-owned control adapter selected by ExecutionPolicy, not
    # a test double.  Its M6OperationalAdapter base is the non-Prime boundary.

    def __init__(self, root: str | Path, run_id: str, policy: ExecutionPolicy, *, prime_adapter: Any | None = None):
        # The outer adapter is operational, but an injected adapter can still
        # service a ``prime`` department.  Do not let that nested boundary hide
        # a test double from Orchestrator.run_cycle().
        self._prime_adapter_is_test_double = (
            getattr(prime_adapter, "is_test_double", False) is True
        )
        if (
            prime_adapter is not None
            and not self._prime_adapter_is_test_double
            and not isinstance(prime_adapter, PrimeRLMAdapter)
        ):
            raise ExecutionError(
                "Prime layer adapter must be PrimeRLMAdapter or a marked test double"
            )
        self.root = Path(root).resolve()
        self.run_id = run_id
        self.policy = policy
        self.prime_adapter = prime_adapter
        self.routed = RoutedControlAdapter(self.root, run_id, actor_role="M00", actor_id="root", depth=0)

    @property
    def is_test_double(self) -> bool:
        """Expose a nested Prime test double to the M6 root authorization."""
        return self._prime_adapter_is_test_double

    async def spawn(self, prompt: str, *, name: str) -> ChildHandle:
        department = RoutedControlAdapter._role(name)
        layer = self.policy.layer(department)
        if layer == "routed":
            return await self.routed.spawn(prompt, name=name)
        if self.prime_adapter is None:
            raise ExecutionError("Prime department requires an injected Prime session adapter")
        return await self.prime_adapter.spawn(prompt, name=name)

    async def list_subagents(self) -> list[ChildHandle]:
        values = await self.routed.list_subagents()
        if self.prime_adapter is not None:
            values.extend(await self.prime_adapter.list_subagents())
        return values

    async def delete_subagent(self, child_id: str) -> None:
        if child_id.startswith("routed-"):
            await self.routed.delete_subagent(child_id)
        elif self.prime_adapter is None:
            raise ExecutionError("Prime adapter is unavailable")
        else:
            await self.prime_adapter.delete_subagent(child_id)

    async def preflight(self) -> dict[str, Any]:
        return {
            "adapter": "dual", "execution_enabled": self.policy.enabled,
            "department_layers": dict(sorted(self.policy.departments.items())),
            "privacy_mode": self.policy.remote_content_mode,
            "prime_injected": self.prime_adapter is not None,
        }

    def department_adapter(self, child: Mapping[str, Any], *, prime_child_adapter: Any | None = None) -> Any:
        department = child.get("role_id")
        layer = self.policy.layer(str(department))
        if layer == "routed":
            handle = ChildHandle(**{key: child[key] for key in ChildHandle.__dataclass_fields__})
            return self.routed.for_child(handle, actor_role=str(department))
        if prime_child_adapter is None:
            raise ExecutionError("Prime child session adapter must be supplied by that session")
        return prime_child_adapter


class DualExecutionController:
    """Bridge routed Wxx output back into the unchanged M6 receipt flow."""

    def __init__(self, root: str | Path, policy: ExecutionPolicy, registry: ModelRegistry,
                 *, feedback: PreJuryFeedback | None = None, maintenance_handoff=None):
        self.root = Path(root).resolve()
        self.policy = policy
        self.registry = registry
        self.materializer = ContextMaterializer(self.root)
        self.feedback = feedback
        self.maintenance_handoff = maintenance_handoff
        self.prior_rejected_gates: tuple[str, ...] = ()

    def _workspace_inputs(
        self, run_id: str, role: str, child: Mapping[str, Any],
    ) -> tuple[dict[str, Any], dict[str, Any], str]:
        """Read the three M6 workspace inputs once and rebind their hashes.

        The child HANDLE is the existing M6 hash contract.  Rechecking it here
        closes the interval between M6 admission and routed inference without
        creating a second workspace-hash protocol.
        """
        cycle_id = child.get("cycle_id")
        if not isinstance(cycle_id, int) or cycle_id < 0:
            raise ExecutionError("M6 child cycle is invalid")
        expected_workspace = self.root / "workspaces" / run_id / f"cycle-{cycle_id:04d}" / role
        if child.get("workspace") != str(expected_workspace):
            raise ExecutionError("M6 workspace differs from its authorized path")
        current = self.root
        for component in ("workspaces", run_id, f"cycle-{cycle_id:04d}", role):
            current = current / component
            try:
                info = current.lstat()
            except OSError as error:
                raise ExecutionError("M6 workspace is unreadable") from error
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
                raise ExecutionError("M6 workspace contains a symlink or non-directory")

        contents: dict[str, bytes] = {}
        for name, hash_name in (
            ("task.json", "task_hash"),
            ("view.json", "view_hash"),
            ("prompt.txt", "prompt_hash"),
        ):
            expected_hash = child.get(hash_name)
            path = expected_workspace / name
            try:
                info = path.lstat()
            except OSError as error:
                raise ExecutionError("M6 workspace input is unreadable") from error
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
                raise ExecutionError("M6 workspace input is not a regular file")
            try:
                data = path.read_bytes()
            except OSError as error:
                raise ExecutionError("M6 workspace input is unreadable") from error
            if not isinstance(expected_hash, str) or sha256(data) != expected_hash:
                raise ExecutionError("M6 workspace input hash differs from admission")
            contents[name] = data
        try:
            task = json.loads(contents["task.json"])
            view = json.loads(contents["view.json"])
            compiled_prompt = contents["prompt.txt"].decode("utf-8")
        except (UnicodeError, json.JSONDecodeError) as error:
            raise ExecutionError("M6 task workspace is invalid") from error
        if not isinstance(task, dict) or not isinstance(view, dict):
            raise ExecutionError("M6 task workspace documents must be objects")
        return task, view, compiled_prompt

    _SCHEMA_MARKER = "\n# Schema de saída\n"
    _SCHEMA_NOTE = ("O schema do payload é aplicado pelo transporte (response_format estrito); "
                    "os campos de protocolo são derivados pelo LOOP.\n")

    def _without_embedded_schema(self, prompt: str) -> str:
        """ADR-071: managed generation sends the strict schema as `response_format`.

        The compiled prompt also embeds the full AgentProposal envelope schema as its last
        block. When that block is exactly the canonical envelope it is replaced by a note;
        nothing the model can emit or is checked against changes. Any other tail is kept.
        """
        head, marker, tail = prompt.rpartition(self._SCHEMA_MARKER)
        if not marker:
            return prompt
        canonical = json.dumps(embedded_schema(self.root, "agent-proposal.schema.json"),
                               ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if tail != canonical + "\n":
            return prompt
        return head + marker + self._SCHEMA_NOTE

    def _without_local_paths(self, prompt: str) -> str:
        """Alias the operator's project path; item and context hashes stay those of the local bytes."""
        for path in (str(self.root), json.dumps(str(self.root))[1:-1], visible_json(str(self.root))[1:-1]):
            prompt = prompt.replace(path, "project:")
        return prompt

    async def execute_routed_department(
        self, orchestrator: Orchestrator, run_id: str, department: str,
        adapter: RoutedControlAdapter, runtime: InferenceRuntime, *,
        allow_test_doubles: bool = False, live: bool = False, consolidate: bool = True,
        local_output: Callable[[str, Mapping[str, Any]], Mapping[str, Any] | None] | None = None,
        refine_output: Callable[..., Mapping[str, Any]] | None = None,
        worker_order: tuple[str, ...] | None = None,
        extra_context: Callable[[Mapping[str, Any], str], str] | None = None,
    ) -> dict[str, Any]:
        if any(type(flag) is not bool for flag in (allow_test_doubles, live, consolidate)):
            raise ExecutionError("execution flags must be strictly boolean")
        if self.policy.layer(department) != "routed":
            raise ExecutionError("department is not configured for routed execution")
        workers = (f"W{department[1]}1", f"W{department[1]}2", f"W{department[1]}3")
        if worker_order is not None and (not worker_order or len(worker_order) != len(set(worker_order))
                                         or not set(worker_order) <= set(workers)):
            raise ExecutionError("worker order does not match the department")
        state = await orchestrator.advance_department(run_id, department, adapter=adapter, workers=worker_order)
        for role in worker_order or workers:
            if (state["activation"].get(role) == "FREEZE" or role in state["receipts"]
                    or state["children"][role]["status"] == "FAILED"):
                continue
            child = state["children"][role]
            workspace = Path(child["workspace"])
            task, view, compiled_prompt = self._workspace_inputs(run_id, role, child)
            if (self.registry.generation is not None
                    and task["requested_output_schema"] == "agent-proposal.schema.json"):
                compiled_prompt = self._without_embedded_schema(compiled_prompt)
            document = local_output(role, task) if local_output is not None else None
            if document is not None:
                # A deterministic harness outcome: no route, reservation or inference.
                data = canonical_bytes(document) + b"\n"
                path = workspace / "local-output.json"
                orchestrator._atomic_bytes(path, data)
                state = await orchestrator.receipt(
                    run_id, sender_role=role, parent_role=department, path=path,
                    sha256=sha256(data), schema_version=M6_SCHEMA_VERSION,
                )
                continue
            route = self.registry.role_routes.get(role)
            if route is None:
                raise ExecutionError("routed worker has no model route")
            targets = [self.registry.target(target_id) for target_id in route["targets"] if self.registry.target(target_id).enabled]
            if not targets:
                raise ExecutionError("routed worker has no enabled target")
            context_limit = min(target.context_limit for target in targets)
            max_output = min(target.max_output_tokens for target in targets)
            managed_generation = self.registry.generation is not None
            from .gates import manuscript_review_enabled

            manuscript_review = manuscript_review_enabled(self.root)
            reviews_statements = manuscript_review and role == "W31"
            editorial_source = None
            if role == "W41" and self.registry.uses_luna_messages and (
                state.get("source_copies") or manuscript_review
            ):
                sources = [locator for locator in task["input_locators"]
                           if locator.endswith(("/context.tex", "/latex-source/paper.tex"))]
                if len(sources) == 1:
                    editorial_source = sources[0]
            try:
                context = self.materializer.materialize(
                    task, view, privacy_mode=self.policy.remote_content_mode,
                    context_limit=context_limit, max_output_tokens=0 if managed_generation else max_output,
                    editorial_source=editorial_source,
                )
            except ContextMaterializationExceeded:
                if not self.registry.context_only:
                    raise
                runtime.ledger.logger.emit("inference_context_blocked", {
                    "role_id": role, "cycle_id": task["cycle_id"], "reason_code": "materialize_context",
                    "limit": context_limit,
                })
                state = await orchestrator.mark_failed(run_id, role, "context_overflow_before_dispatch")
                continue
            system_prompt = None
            if self.registry.uses_luna_messages:
                prompts = PromptRegistry(self.root)
                system_prompt = "\n\n".join(prompts.immutable(name)[0].rstrip() for name in ("global", role))
                prefix = system_prompt + "\n\n"
                if not compiled_prompt.startswith(prefix):
                    raise ExecutionError("compiled worker prompt differs from its immutable instructions")
                compiled_prompt = compiled_prompt[len(prefix):]
            if editorial_source is None:
                technical_role = role if self.registry.uses_luna_messages and role in {"W21", "W22"} else None
                prompt = (compiled_prompt + "\n\n# Materialized authorized context\n"
                          + context.prompt_fragment(technical_role=technical_role,
                                                    literal=self.registry.uses_luna_messages))
                if technical_role is not None:
                    prompt += (
                        "\nIn the technical evidence, source_lines are the original lines of each literal match. "
                        "A before entry with base_ref points to the exact file in shared_bases. "
                        "The evidence SHA-256 identifies the original frozen view.\n"
                    )
                if ((state.get("source_copies") or manuscript_review) and not reviews_statements
                        and any(item.source.endswith(("/context.tex", "/latex-source/paper.tex")) for item in context.items)):
                    label = ("The frozen context.tex"
                             if any(item.source.endswith("/context.tex") for item in context.items)
                             else "The read-only champion latex-source/paper.tex")
                    prompt += (
                        "\n\n# LaTeX source\n"
                        f"{label} supplies the manuscript context. Cite its physical lines "
                        "with line:<number>. Propose manuscript edits against latex-source/paper.tex "
                        "in the current base. The context copy is read-only.\n"
                    )
            else:
                item = context.items[0]
                prompt = (
                    "Revise somente ortografia e gramática neste trecho. Para uma correção, "
                    "use uma operação `replace_text` com o caminho `latex-source/paper.tex`, "
                    "o trecho literal e único em `match` e a correção em `value`. Cite o locator e as "
                    "linhas em `evidence_locators`. Use `no_op` com justificativa se não houver "
                    "correção objetiva ou se o schema da fase só permitir `no_op`.\n\n"
                    f"Fonte: {item.locator}\n{item.text}"
                )
            if task["requested_output_schema"] == "agent-proposal.schema.json":
                output_instruction = (
                    "\n\n# Routed model output contract\n"
                    "Return the scientific proposal payload as one JSON object. Do not emit protocol "
                    "metadata: schema_version, proposal_id, role_id, cycle_id, "
                    "base_hash, or prompt_version. LOOP derives those fields from "
                    "the validated AgentTask after payload validation. When you have "
                    "no change to the article, set patch_or_operations to kind no_op "
                    "with a justification; never invent an edit.\n"
                )
                if self.feedback is not None:
                    output_instruction += "\n" + INPUT_CONTRACT + "\n"
                if self.registry.uses_luna_messages:
                    payload = agent_proposal_model_schema(self.root, role, run_id, task["cycle_id"])
                    output_instruction += (
                        "\nCampos obrigatórios, mesmo em uma resposta curta: "
                        + ", ".join(payload["required"]) + ". "
                        "Em `no_op`, informe `kind` e uma `justification` com pelo menos 10 caracteres. "
                        "Inclua ao menos um item em `scope` e um locator em `evidence_locators`. "
                        "Em `requested_validations`, informe [] ou apenas IDs curtos de gate "
                        "(máx. 128 caracteres cada), nunca frases explicativas.\n"
                        "Limites que o transporte não informa: " + "; ".join(size_limits(payload)) + ".\n"
                    )
                if manuscript_review:
                    output_instruction += (
                        "Trabalhe no idioma do manuscrito. Para editar um trecho de LaTeX, "
                        "use replace_text com um match literal e único na base atual.\n"
                    )
                if reviews_statements:
                    output_instruction += (
                        "Justifique cada reparo ou fortalecimento pelos enunciados e hipóteses "
                        "do texto. Preserve os passos válidos da prova e explicite mudanças de "
                        "escopo. Marque edições matemáticas com technical_effect_possible: true "
                        "para revisão do S20.\n"
                    )
                if system_prompt is None:
                    prompt += output_instruction
                else:
                    system_prompt += output_instruction
                if editorial_source is None:
                    prompt += compile_brief(
                        self.root, task, schema_in_transport=self.registry.uses_luna_messages,
                    )

            if self.prior_rejected_gates:
                prompt += (
                    "\n\nA candidata anterior foi rejeitada. Trabalhe a partir do champion preservado. "
                    "Gates a corrigir dentro do seu papel: "
                    + ", ".join(self.prior_rejected_gates) + "."
                )
                if role in {"W31", "W32", "W33"} and "correctness_math" in self.prior_rejected_gates:
                    prompt += (
                        " Em uma edição matemática, preserve hipóteses e conclusões. "
                        "Justifique os passos da prova para revisão do S20."
                    )
                if role == "W51" and "references_labels" in self.prior_rejected_gates:
                    prompt += " Confira chaves de citações e rótulos referenciados no documento."

            context_hash = context.context_hash
            if self.maintenance_handoff is not None:
                from .maintenance_harness import worker_context

                handoff = worker_context(self.root, self.maintenance_handoff, task)
                if handoff:
                    prompt += "\n\n" + handoff
                    context_hash = sha256(canonical_bytes([context_hash, handoff]))
            try:
                supplement = extra_context(state, role) if extra_context is not None else ""
            except WorkerPrerequisiteDiscarded as error:
                state = await orchestrator.mark_failed(run_id, role, str(error))
                continue
            if supplement:
                prompt += "\n\n" + supplement
                context_hash = sha256(canonical_bytes([context_hash, supplement]))
            if any(not target.local for target in targets):
                prompt = self._without_local_paths(prompt)
                if system_prompt is not None:
                    system_prompt = self._without_local_paths(system_prompt)
            estimate_tokens = (len(prompt.encode("utf-8")) + len((system_prompt or "").encode("utf-8")) + 3) // 4
            if not managed_generation and estimate_tokens + max_output > context_limit:
                raise ExecutionError("compiled prompt and context exceed target context limit")
            request = InferenceRequest.from_agent_task(
                self.root, task, prompt=prompt,
                required_capabilities=route["required_capabilities"],
                estimate_tokens=max(1, estimate_tokens),
                max_output_tokens=max_output, context_hash=context_hash,
                privacy_mode=self.policy.remote_content_mode, system_prompt=system_prompt,
            )
            runtime.ledger.assert_new_inference_permitted()
            if managed_generation:
                target = targets[0]  # Generation policies require a fixed, single target.
            else:
                decision = runtime.router.route(request, runtime.ledger.status(current_cycle=request.cycle_id))
                target = self.registry.target(str(decision.target_id))
            self.materializer.enforce_remote_policy(context, target_local=target.local)
            try:
                options = {"live": live, "allow_test_doubles": allow_test_doubles}
                outcome = runtime.execute(request, **options)
                if self.feedback is not None:
                    request, outcome = await self.feedback.clarify_input(runtime, request, outcome, options)
                if outcome is not None and refine_output is not None:
                    refined = refine_output(state, request, outcome)
                    if self.feedback is not None and refined is not outcome:
                        request, refined = await self.feedback.clarify_input(runtime, request, refined, options)
                    outcome = refined
                if outcome is not None and self.feedback is not None:
                    request, outcome = await self.feedback.clarify_reviews(runtime, state, request, outcome, options)
                if outcome is None:
                    state = await orchestrator.mark_failed(run_id, role, "operator_declined_input_clarification")
                    continue
            except InferenceContextExceeded as error:
                runtime.ledger.logger.emit("inference_context_blocked", {
                    "role_id": role, "cycle_id": task["cycle_id"], "reason_code": "compile_request",
                    "estimate_tokens": error.estimated_input, "limit": error.context_limit,
                })
                state = await orchestrator.mark_failed(run_id, role, "context_overflow_before_dispatch")
                continue
            except InferenceSchemaRejected as rejected:
                # ADR-069: an individually invalid answer is a failure of this role only.
                # Its receipt is reconciled (consumption counted) and its bytes are kept;
                # nothing is repaired, retried or promoted to a proposal.
                reason = "discarded" if self.registry.context_only else "schema_invalid"
                state = await orchestrator.mark_failed(
                    run_id, role, f"{reason} receipt={rejected.receipt_id} call={rejected.call_id} "
                    f"response_sha256={rejected.response_hash}")
                continue
            receipt = outcome["receipt"]
            if receipt is None or receipt.get("finish_reason") == "schema_invalid":
                raise ExecutionError("routed worker did not produce a valid scientific output")
            published = runtime.store.materialize_output(receipt["call_id"], workspace, request=request)
            state = await orchestrator.receipt(
                run_id, sender_role=role, parent_role=department,
                path=published["path"], sha256=published["sha256"],
                schema_version=M6_SCHEMA_VERSION,
            )
            if self.feedback is not None:
                self.feedback.remember_delivery(request, outcome)
        if consolidate:
            return await orchestrator.consolidate_department(run_id, department, adapter=adapter)
        return state

    async def close_routed_departments(self, orchestrator, run_id, champion, *, guard):
        guard()
        state = orchestrator.settle_worker_phase(run_id, champion)
        for department in ("S20", "S30", "S10", "S40", "S50",
                           *(item for item in EXTENSION_CHILDREN if item in state["activation"])):
            guard()
            if state["activation"][department] == "FREEZE":
                state = await orchestrator.publish_frozen_department(run_id, department)
            else:
                manager = orchestrator.adapter.department_adapter(state["children"][department])
                state = await orchestrator.consolidate_department(run_id, department, adapter=manager)
        return state


def execution_readiness(root: str | Path) -> dict[str, Any]:
    config = load_budget_config(root)
    policy = ExecutionPolicy.from_mapping(config)
    registry = ModelRegistry(config["inference"])
    missing = []
    model_execution = config.get("model_execution")
    if not isinstance(model_execution, Mapping) or model_execution.get("enabled") is not True:
        missing.append("model_execution")
    budget = config.get("budget")
    profiles = budget.get("profiles") if isinstance(budget, Mapping) else None
    if not isinstance(profiles, Mapping) or not any(
        isinstance(profile, Mapping) and profile.get("enabled") is True
        for profile in profiles.values()
    ):
        missing.append("budget_profile")
    if not policy.departments: missing.append("department_execution_map")
    enabled_targets = tuple(target for target in registry.targets.values() if target.enabled)
    if registry.allow_local and not any(target.local for target in enabled_targets):
        missing.append("local_target")
    if registry.allow_remote and not any(not target.local for target in enabled_targets):
        missing.append("remote_target")
    if any(target.paid for target in enabled_targets) and not all(
        target.pricing is not None for target in enabled_targets if target.paid
    ):
        missing.append("target_pricing")
    if not registry.role_routes: missing.append("role_routes")
    configured = not missing and policy.enabled and registry.enabled
    return {
        "schema_version": "1.0.0",
        "implementation_ready": True,
        "configuration_ready": configured,
        "live_ready": False,
        "execution_enabled": policy.enabled,
        "mode": policy.mode,
        "department_layers": dict(sorted(policy.departments.items())),
        "privacy_mode": policy.remote_content_mode,
        "max_run_cost_microunits": config["budget"].get("max_run_cost_microunits"),
        "currency": config["budget"].get("currency"),
        "missing_configuration": missing,
        "authorization_required": config.get("authorization", {}).get("required_for_model_calls", True),
    }


__all__ = [
    "ContextItem", "ContextMaterializer", "DualExecutionAdapter",
    "DualExecutionController", "ExecutionError", "ExecutionPolicy",
    "MaterializedContext", "RoutedControlAdapter", "execution_readiness",
]
