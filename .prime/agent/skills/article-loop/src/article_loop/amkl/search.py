"""Typed retrieval, conjunctive reductions and bounded M5 activation."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass
from enum import StrEnum
from fractions import Fraction
import re
import time
from typing import Any, Callable, Mapping, Sequence

from ..activation import ActivationPlan, ActivationPlanner
from ..blackboard import Impact
from .library import Library, View
from .verification import AMKLError, Proof, ProofRejected, identity, require_hash


class Mode(StrEnum):
    BASELINE = "baseline"
    PARTIAL = "partial"
    COMPLETE = "complete"

    @property
    def library(self) -> bool:
        return self is not Mode.BASELINE

    @property
    def adaptive(self) -> bool:
        return self is Mode.COMPLETE


@dataclass(frozen=True)
class Reduction:
    goal: str
    premises: tuple[str, ...]
    conditional_proof: str
    claim: str
    worker: str
    family: str
    probability_percent: int = 50
    gain: int = 1
    exploration: int = 0
    estimate_seconds: int = 120

    def __post_init__(self):
        if (not isinstance(self.worker, str) or not re.fullmatch(r"W3[1-3]", self.worker)
                or not isinstance(self.premises, tuple) or len(self.premises) > 12
                or len(set(self.premises)) != len(self.premises)
                or not isinstance(self.claim, str) or not self.claim or len(self.claim) > 128
                or not isinstance(self.family, str) or not self.family or len(self.family) > 128):
            raise AMKLError("invalid AMKL reduction")
        for value, minimum, maximum in (
            (self.probability_percent, 0, 100), (self.gain, 0, 1000),
            (self.exploration, 0, 1000), (self.estimate_seconds, 120, 3600),
        ):
            if type(value) is not int or not minimum <= value <= maximum:
                raise AMKLError("reduction priority inputs are outside policy limits")
        Proof("AMKL.Conditional", self.conditional_type(), self.conditional_proof)

    def conditional_type(self) -> str:
        return " → ".join(f"({part})" for part in (*self.premises, self.goal))

    def score(self, *, exploration_weight: int = 1) -> Fraction:
        benefit = Fraction(self.probability_percent * self.gain, 100)
        return (benefit + exploration_weight * self.exploration) / (1 + self.estimate_seconds)


@dataclass(frozen=True)
class CheckedReduction:
    reduction: Reduction
    environment: str
    type_sha256: str
    premise_keys: tuple[str, ...]

    @property
    def route_id(self) -> str:
        return identity(asdict(self))


def check_reduction(library: Library, reduction: Reduction, *, wall_seconds: int
                    ) -> CheckedReduction:
    if type(wall_seconds) is not int or not 2 <= wall_seconds <= 3600:
        raise AMKLError("reduction check requires a bounded time allowance")
    deadline = time.monotonic() + wall_seconds
    formal, = library.verifier.verify([
        Proof("AMKL.Conditional", reduction.conditional_type(), reduction.conditional_proof)
    ], deadline_seconds=wall_seconds)
    keys = library.verifier.type_keys(
        [*reduction.premises, reduction.goal], deadline_seconds=deadline - time.monotonic()
    )
    return CheckedReduction(reduction, library.environment, formal.type_sha256, keys[:-1])


def record_reduction(library: Library, reduction: Reduction, *, wall_seconds: int,
                     origin: Mapping[str, Any], guard: Callable[[], None]) -> str:
    library.require_running()
    guard()
    checked = check_reduction(library, reduction, wall_seconds=wall_seconds)
    with library._lock():
        library.require_running()
        guard()
        return library._put("reductions", {"checked": asdict(checked), "origin": dict(origin)})


def read_reduction(library: Library, reduction_id: str) -> CheckedReduction:
    value = library._get("reductions", reduction_id)["checked"]
    raw = value["reduction"]
    reduction = Reduction(**{**raw, "premises": tuple(raw["premises"])})
    return CheckedReduction(reduction, value["environment"], value["type_sha256"],
                            tuple(value["premise_keys"]))


def record_investigation(library: Library, *, goal: str, strategy: str, root: str | None,
                         outcome: str, wall_seconds: int, origin: Mapping[str, Any],
                         guard: Callable[[], None]) -> str:
    """Store an open investigation without changing the certified library."""
    Proof("AMKL.Investigation", goal, "unused")
    if (not isinstance(strategy, str) or not 1 <= len(strategy) <= 4096
            or outcome not in {"open", "blocked", "failed"}
            or type(wall_seconds) is not int or not 0 <= wall_seconds <= 3600):
        raise AMKLError("invalid open investigation evidence")
    library.view(root)
    with library._lock():
        library.require_running()
        guard()
        return library._put("investigations", {
            "version": 1, "environment": library.environment, "root": root, "goal": goal,
            "strategy": strategy, "outcome": outcome, "wall_seconds": wall_seconds,
            "origin": dict(origin),
        })


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+|[^\w\s]", text.casefold()))


def retrieve(view: View, *, statement: str, type_sha256: str, limit: int,
             seed: int | None = None) -> tuple[str, ...]:
    """Select a bounded context in the pinned view. An optional seed ignores relevance."""
    require_hash(type_sha256)
    if type(limit) is not int or not 1 <= limit <= 16:
        raise AMKLError("retrieval limit must be 1–16")
    if seed is not None and type(seed) is not int:
        raise AMKLError("invalid retrieval control seed")
    target = _tokens(statement)

    def rank(lemma: str):
        if seed is not None:
            return identity([seed, lemma]), lemma
        record = view.lemmas[lemma]
        overlap = len(target & _tokens(record["core"]["statement"]))
        return record["type_sha256"] != type_sha256, -overlap, lemma

    return tuple(sorted(view.lemmas, key=rank)[:limit])


def check_application(library: Library, view: View, goal: str, application: str,
                      dependencies: Sequence[str], *, wall_seconds: int):
    """Check a proposed application, including explicit instantiations, in Lean."""
    document = {
        "core": Proof("AMKL.Application", goal, application).core(library.environment, dependencies),
        "proof": application,
    }
    if type(wall_seconds) is not int or not 2 <= wall_seconds <= 3600:
        raise AMKLError("application check requires a bounded time allowance")
    if library.view(view.root) != view:
        raise AMKLError("application refers to an inconsistent library view")
    return library._certify(document, view.lemmas, time.monotonic() + wall_seconds)


def impacted(library: Library, root: str | None, *, since: str | None,
             routes: Sequence[CheckedReduction], coverage: bool = False) -> list[dict[str, Any]]:
    """Project immutable root publications through a reverse premise index."""
    if (type(coverage) is not bool or len(routes) > 128
            or len({route.route_id for route in routes}) != len(routes)):
        raise AMKLError("invalid set of reduction routes")
    history = library.history(root)
    roots = [item for item, _ in history]
    if since is not None and since not in roots:
        raise AMKLError("impact cursor is outside the pinned library ancestry")
    start = roots.index(since) + 1 if since is not None else 0
    records = library.view(root).lemmas
    added = {lemma for _, entry in history[start:] for lemma in entry["accepted"]} & records.keys()
    index = defaultdict(set)
    matching = defaultdict(list)
    for route in routes:
        if route.environment != library.environment:
            raise AMKLError("reduction was checked in a different logical environment")
        for key in route.premise_keys:
            index[key].add(route.route_id)
    for lemma, record in records.items():
        matching[record["type_sha256"]].append(lemma)
    touched = {route for lemma in added for route in index[records[lemma]["type_sha256"]]}
    result = []
    for route in sorted(routes, key=lambda item: (-item.reduction.score(), item.route_id)):
        if route.route_id not in touched and not coverage:
            continue
        chosen = [min(matching[key]) if matching[key] else None for key in route.premise_keys]
        result.append({
            "route": route.route_id, "root": root, "worker": route.reduction.worker,
            "claim": route.reduction.claim, "family": route.reduction.family,
            "pending": [index for index, lemma in enumerate(chosen) if lemma is None],
            "matching": chosen, "estimate_seconds": route.reduction.estimate_seconds,
            "priority": str(route.reduction.score()),
        })
    return result


def composition(library: Library, view: View, route: CheckedReduction, event: Mapping[str, Any],
                output_name: str) -> tuple[Proof, tuple[str, ...]]:
    """Construct a candidate proof. It remains subject to the normal admission checks."""
    if (view.root != event.get("root") or route.route_id != event.get("route")
            or route.environment != library.environment
            or event.get("pending") or len(event.get("matching", ())) != len(route.premise_keys)):
        raise AMKLError("reduction is not eligible for composition in this view")
    lemmas = event["matching"]
    for statement_key, lemma in zip(route.premise_keys, lemmas, strict=True):
        if lemma not in view.lemmas or view.lemmas[lemma]["type_sha256"] != statement_key:
            raise ProofRejected("composition premise differs from the checked reduction")
    premises = " ".join(view.lemmas[lemma]["core"]["name"] for lemma in lemmas)
    reduction = route.reduction
    composed = (f"(show {reduction.conditional_type()} from {reduction.conditional_proof})"
                f" {premises}").strip()
    return Proof(output_name, reduction.goal, composed), tuple(sorted(set(lemmas)))


def plan_cycle(mode: Mode, planner: ActivationPlanner, *, cycle_id: int, impact: Impact,
               events: Sequence[Mapping[str, Any]], available_seconds: int,
               history: Mapping[str, Mapping[str, Any]] | None = None
               ) -> tuple[ActivationPlan, list[dict[str, Any]]]:
    """Try prioritized additions through M5, preserving its normal modes and limits."""
    if type(mode) is not Mode or type(available_seconds) is not int or available_seconds < 0:
        raise AMKLError("invalid AMKL mode or scheduling balance")
    plan = planner.plan(cycle_id=cycle_id, impact=impact, history=history)
    decisions = []
    if not mode.adaptive or plan.paused:
        return plan, decisions
    charged = 0
    families = set()
    for event in events:
        role, family = event["worker"], event["family"]
        if (event["pending"] or role in impact.roles or family in families
                or charged + event["estimate_seconds"] > available_seconds):
            continue
        proposed = Impact(
            claims=tuple(sorted({*impact.claims, event["claim"]})), sections=impact.sections,
            equations=impact.equations, references=impact.references,
            roles=tuple(sorted({*impact.roles, role})), severity=max(50, impact.severity),
        )
        candidate = planner.plan(cycle_id=cycle_id, impact=proposed, history=history)
        if candidate.paused:
            continue
        old_wall = plan.activation_map()["budget"]["wall_time_seconds"]
        new_wall = candidate.activation_map()["budget"]["wall_time_seconds"]
        charge = max(event["estimate_seconds"], new_wall - old_wall)
        if charged + charge > available_seconds:
            continue
        plan, impact = candidate, proposed
        charged += charge
        families.add(family)
        decisions.append({**event, "reserved_estimate_seconds": charge,
                          "reason": "all_checked_premises_available"})
    return plan, decisions
