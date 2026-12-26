"""ADR-138: frozen switches of the extension departments and the fields each role may fill."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any, Mapping

from .roles import EXTENSION_ROLES, WORKER_ROLES
from .store import IntegrityError

POLICY_PATH = Path("config/extensions.json")
# Read-only reviewers answer S20 requests and nothing else; W41 reads a bare editorial prompt.
REVIEWERS = ("W21", "W22")
TASK_TARGETS = tuple(role for role in WORKER_ROLES if role not in REVIEWERS)
TASK_AUTHORS = ("W71", "W72", *(role for role in TASK_TARGETS if role != "W41"))
CORE_ROLES = ("W11", "W21", "W22", "W31", "W41", "W51")
NO_FILE_OPERATIONS = frozenset(EXTENSION_ROLES) - {"W63"}
SEARCH_PROVIDERS = ("keenable-search", "duckduckgo-free")
FIELDS = ("task_requests", "task_closures", "research_queries", "related_topics")


@dataclass(frozen=True)
class ExtensionPolicy:
    dynamic_tasks: bool = False
    related_research: bool = False
    saturation_cycles: int = 2
    max_expansions: int = 2
    max_topics: int = 2

    def __post_init__(self):
        if type(self.dynamic_tasks) is not bool or type(self.related_research) is not bool:
            raise ValueError("extension switches must be boolean")
        for name, ceiling in (("saturation_cycles", 20), ("max_expansions", 20), ("max_topics", 4)):
            value = getattr(self, name)
            if type(value) is not int or not 1 <= value <= ceiling:
                raise ValueError(f"{name} must be an integer from 1 to {ceiling}")

    @property
    def enabled(self) -> bool:
        return self.dynamic_tasks or self.related_research

    def document(self) -> dict[str, Any]:
        return {"version": 1, **asdict(self)}

    @classmethod
    def from_document(cls, value: Any) -> "ExtensionPolicy":
        if not isinstance(value, Mapping) or value.get("version") != 1 or set(value) != set(cls().document()):
            raise ValueError("invalid extension policy")
        policy = cls(**{key: item for key, item in value.items() if key != "version"})
        if not policy.enabled:
            raise ValueError("an extension policy must enable something")
        return policy


def load(root: str | Path) -> ExtensionPolicy | None:
    """The frozen policy of an attempt; None is every project and plan without the extensions."""
    path = Path(root) / POLICY_PATH
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
        raise IntegrityError("extension policy is unsafe")
    try:
        return ExtensionPolicy.from_document(json.loads(path.read_bytes()))
    except ValueError as error:
        raise IntegrityError(str(error)) from error


def model_fields(policy: ExtensionPolicy | None, role: str) -> tuple[str, ...]:
    """Extension fields the model of this role must return."""
    if policy is None:
        return ()
    if role in EXTENSION_ROLES:
        return {"W61": ("research_queries",), "W62": ("related_topics",), "W71": ("task_requests",),
                "W72": ("task_requests",), "W73": ("task_closures",)}.get(role, ())
    return ("task_requests",) if policy.dynamic_tasks and role in TASK_AUTHORS else ()


def idle_proposal(role: str, task: Mapping[str, Any], reason: str) -> dict[str, Any]:
    """A deterministic ``no_op`` for an active role that has nothing to do; no model is called."""
    from .amkl.operational import identity

    proposal = {
        "schema_version": "1.1.0", "role_id": role, "cycle_id": task["cycle_id"], "base_hash": task["base_hash"],
        "prompt_version": task["prompt_version"], "scope": [f"role:{role}"],
        "evidence_locators": ["loop:no-assigned-work"], "affected_claims": [], "dependencies": [],
        "requested_validations": [], "confidence": 0,
        "patch_or_operations": {"kind": "no_op", "justification": reason},
        "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
    }
    return {**proposal, "proposal_id": "noop-" + identity(proposal)[:48]}
