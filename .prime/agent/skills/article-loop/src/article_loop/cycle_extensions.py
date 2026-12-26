"""ADR-138: what S60 and S70 add to one cycle of a manuscript review.

The runner calls this object at fixed points of the cycle. It chooses the active roles, turns
S70's answers into work orders, searches for S60 and decides whether the text is saturated.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from . import related_research as research
from .dynamic_tasks import REGISTER, TaskRegister, plain
from .extensions import CORE_ROLES, REVIEWERS, ExtensionPolicy, idle_proposal, load
from .role_harness import _verdicts
from .roles import WORKER_ROLES
from .saturation import STOP_REASON, Saturation, unfinished, word_change

NOTHING_ASSIGNED = "Sem tarefa para este papel neste ciclo."
NOTHING_FOUND = "A pesquisa não trouxe assunto próximo com fonte utilizável."


def locally_idle(root: Path, run_id: str, cycle: int, proposal: Mapping[str, Any]) -> bool:
    """Whether the LOOP, and not a model, answered for this role: the frozen records show it had no work."""
    if load(root) is None:
        return False
    role = proposal["role_id"]
    reason = proposal["patch_or_operations"].get("justification")
    if reason == NOTHING_ASSIGNED:
        register = research.published(root, run_id, cycle, REGISTER)
        idle = register is not None and all(task["role_id"] != role for task in register["open"])
    elif reason == NOTHING_FOUND and role in ("W62", "W63"):
        name, field = (research.EVIDENCE, "sources") if role == "W62" else (research.SELECTION, "topics")
        record = research.published(root, run_id, cycle, name)
        idle = record is not None and not record[field]
    else:
        return False
    return idle and dict(proposal) == idle_proposal(role, proposal, reason)


class CycleExtensions:
    def __init__(self, root: str | Path, run_id: str, policy: ExtensionPolicy, *, search=None):
        self.root, self.run_id, self.policy = Path(root), run_id, policy
        self.tasks = TaskRegister(root, run_id) if policy.dynamic_tasks else None
        self.saturation = Saturation(root, run_id, policy) if policy.related_research else None
        self._search = search or research.gateway_search
        self.expanding = False
        self._core: set[str] = set()
        self._topics: list[dict[str, Any]] = []
        self._sources: list[dict[str, Any]] = []

    @classmethod
    def from_project(cls, root: str | Path, run_id: str, **options) -> "CycleExtensions | None":
        policy = load(root)
        return None if policy is None else cls(root, run_id, policy, **options)

    def _source(self, champion: str) -> str:
        from .synthesis import _contained, _regular

        path = _contained(self.root, f"versions/champion/{champion}/{research.PAPER}", True)
        _regular(path)
        return path.read_bytes().decode("utf-8")

    def plan(self, base_hash: str, roles: Iterable[str]) -> tuple[tuple[str, ...], dict[str, tuple[str, ...]]]:
        """Base roles and extension roles of the next cycle."""
        self.expanding = self.saturation is not None and self.saturation.next_cycle == "expansion"
        self._core, self._topics, self._sources = set(roles), [], []
        if self.expanding:
            return REVIEWERS, {"S60": ("W61", "W62", "W63")}
        if self.tasks is None:
            return tuple(sorted(self._core)), {}
        # The activation map is frozen before S70 answers, so every possible recipient is in it.
        analysts = self.tasks.analysts(base_hash)
        return WORKER_ROLES, {"S70": analysts} if analysts else {}

    def _proposals(self, orchestrator, state: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
        return {role: json.loads(orchestrator._frozen_receipt(self.run_id, receipt))
                for role, receipt in state["receipts"].items() if role.startswith("W")}

    def assign(self, orchestrator, state: Mapping[str, Any], champion: str) -> None:
        """Turn S70's answers into the work orders of this cycle."""
        if self.tasks is not None and not self.expanding:
            self.tasks.begin(state["cycle_id"], state["base_hash"], self._source(champion),
                             self._proposals(orchestrator, state))

    def idle(self, role: str, task: Mapping[str, Any]) -> dict[str, Any] | None:
        """The deterministic answer of a recipient without work, or None to call its model."""
        if self.tasks is None or role in self._core or role in self.tasks.engaged():
            return None
        return idle_proposal(role, task, NOTHING_ASSIGNED)

    def expand(self, orchestrator, status: Callable[[], Mapping[str, Any]], champion: str,
               run_worker: Callable[..., None]) -> None:
        """W61 proposes queries, the LOOP searches, W62 chooses, the LOOP selects, W63 inserts."""
        source = self._source(champion)

        def answer(role: str, field: str) -> list[dict[str, Any]]:
            return self._proposals(orchestrator, status()).get(role, {}).get(field, [])

        def skip(role: str, task: Mapping[str, Any]) -> dict[str, Any]:
            return idle_proposal(role, task, NOTHING_FOUND)

        run_worker("W61", None)
        cycle = status()["cycle_id"]
        evidence = research.collect(answer("W61", "research_queries"), source, search=self._search,
                                    exclude=self.saturation.tried_sources)
        research.publish(self.root, self.run_id, cycle, research.EVIDENCE, evidence)
        run_worker("W62", None if evidence["sources"] else skip)
        self._topics, dropped = research.select(answer("W62", "related_topics"), evidence, source,
                                                limit=self.policy.max_topics, known=self.saturation.tried)
        self._sources = research.selected_sources(evidence, self._topics)
        research.publish(self.root, self.run_id, cycle, research.SELECTION,
                         {"topics": self._topics, "dropped": dropped})
        run_worker("W63", None if self._topics else skip)

    def finish(self, orchestrator, state: Mapping[str, Any], action: str, champion: str) -> list[str]:
        """Record a finished cycle; return the reasons to end the run."""
        cycle, base_hash = state["cycle_id"], state["base_hash"]
        if self.tasks is not None and not self.expanding:
            self.tasks.finish(cycle, base_hash, action, self._proposals(orchestrator, state))
        if self.saturation is None:
            return []
        change = None
        if action == "PROMOTE":
            from .amkl.operational import _champion

            promoted, _ = _champion(self.root, run=self.run_id)
            change = word_change(self._source(champion), self._source(promoted))
        self.saturation.finish(
            cycle, action, change=change,
            jury=unfinished(_verdicts(self.root, self.run_id), cycle, base_hash, action == "PROMOTE"),
            outstanding=self.tasks is not None and self.tasks.outstanding,
            expansion={"topics": [plain(topic["title"]) for topic in self._topics],
                       "sources": [item["url"] for item in self._sources]} if self.expanding else None)
        return [STOP_REASON] if self.saturation.next_cycle == "stop" else []
