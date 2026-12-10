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
    applications: tuple[str | None, ...] = ()
    premise_sources: tuple[str | None, ...] = ()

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
        if (self.applications and (len(self.applications) != len(self.premises)
                or any(item is not None and (not isinstance(item, str)
                       or len(item) > 1024 or item.count("{lemma}") != 1)
                       for item in self.applications))):
            raise AMKLError("invalid AMKL premise application templates")
        if self.premise_sources and (len(self.premise_sources) != len(self.premises)
                or any(item is not None and (not isinstance(item, str) or len(item) > 16_384)
                       for item in self.premise_sources)):
            raise AMKLError("invalid AMKL premise retrieval hints")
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

    def document(self):
        document = asdict(self)
        for key in ("applications", "premise_sources"):
            if not document["reduction"][key]:
                del document["reduction"][key]
        return document

    @property
    def route_id(self) -> str:
        return identity(self.document())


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
        return library._put("reductions", {"checked": checked.document(), "origin": dict(origin)})


def read_reduction(library: Library, reduction_id: str) -> CheckedReduction:
    value = library._get("reductions", reduction_id)["checked"]
    raw = value["reduction"]
    reduction = Reduction(**{**raw, "premises": tuple(raw["premises"]),
                             "applications": tuple(raw.get("applications", ())),
                             "premise_sources": tuple(raw.get("premise_sources", ()))})
    return CheckedReduction(reduction, value["environment"], value["type_sha256"],
                            tuple(value["premise_keys"]))


def record_investigation(library: Library, *, goal: str, strategy: str, root: str | None,
                         outcome: str, wall_seconds: int, origin: Mapping[str, Any],
                         guard: Callable[[], None]) -> str:
    """Store an open investigation without changing the certified library."""
    Proof("AMKL.Investigation", goal, "unused")
    if (not isinstance(strategy, str) or not 1 <= len(strategy) <= 4096
            or outcome not in {"open", "blocked", "failed", "verified", "refuted"}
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
             seed: int | None = None, source_hint: str | None = None) -> tuple[str, ...]:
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
        return (record["type_sha256"] != type_sha256,
                source_hint is not None and record["core"]["statement"] != source_hint, -overlap, lemma)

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
             routes: Sequence[CheckedReduction], coverage: bool = False,
             probe: Callable[[str, str, str, str], bool] | None = None) -> list[dict[str, Any]]:
    """Project immutable publications with optional Lean-checked premise applications."""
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
    view = View(root, records)
    for route in sorted(routes, key=lambda item: (-item.reduction.score(), item.route_id)):
        reduction = route.reduction
        touched_route = route.route_id in touched
        chosen = [min(matching[key], key=lambda lemma: (probe is not None and lemma not in added, lemma))
                  if matching[key] else None for key in route.premise_keys]
        terms = [None] * len(chosen)
        if probe is not None:
            for i, template in enumerate(reduction.applications):
                if chosen[i] is not None or template is None:
                    continue
                premise, type_key = reduction.premises[i], route.premise_keys[i]
                hint = reduction.premise_sources[i] if reduction.premise_sources else None
                for lemma in retrieve(view, statement=premise, type_sha256=type_key,
                                      source_hint=hint, limit=3):
                    if lemma not in added and not (coverage or touched_route):
                        continue
                    term = template.replace("{lemma}", records[lemma]["core"]["name"])
                    if probe(premise, term, lemma, type_key):
                        chosen[i], terms[i] = lemma, term
                        touched_route |= lemma in added
                        break
        if not touched_route and not coverage:
            continue
        event = {
            "route": route.route_id, "root": root, "worker": reduction.worker,
            "claim": reduction.claim, "family": reduction.family,
            "pending": [index for index, lemma in enumerate(chosen) if lemma is None],
            "matching": chosen, "estimate_seconds": reduction.estimate_seconds,
            "priority": str(reduction.score()),
        }
        if probe is not None:
            event.update(applications=terms, periodic=not touched_route)
        result.append(event)
    return result


def composition(library: Library, view: View, route: CheckedReduction, event: Mapping[str, Any],
                output_name: str) -> tuple[Proof, tuple[str, ...]]:
    """Construct a candidate proof. It remains subject to the normal admission checks."""
    if (view.root != event.get("root") or route.route_id != event.get("route")
            or route.environment != library.environment
            or event.get("pending") or len(event.get("matching", ())) != len(route.premise_keys)):
        raise AMKLError("reduction is not eligible for composition in this view")
    lemmas = event["matching"]
    terms = event.get("applications", [None] * len(lemmas))
    arguments = []
    for index, (statement_key, lemma, term) in enumerate(zip(route.premise_keys, lemmas, terms, strict=True)):
        if lemma not in view.lemmas:
            raise ProofRejected("composition premise differs from the checked reduction")
        record = view.lemmas[lemma]
        name = record["core"]["name"]
        if term is None:
            if record["type_sha256"] != statement_key:
                raise ProofRejected("composition premise differs from the checked reduction")
            arguments.append(name)
        else:
            template = route.reduction.applications[index] if route.reduction.applications else None
            if template is None or term != template.replace("{lemma}", name):
                raise ProofRejected("composition application differs from the configured template")
            # This constructs an untrusted candidate. Admission rechecks the
            # complete term, including its applications, with the kernel.
            arguments.append(f"({term})")
    premises = " ".join(arguments)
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
    families, assigned = set(), set()
    periodic_used = False
    ordered = sorted(events, key=lambda event: event.get("periodic", False))
    for event in ordered:
        role, family = event["worker"], event["family"]
        periodic = event.get("periodic", False)
        if (event["pending"] or role in assigned or family in families or periodic and periodic_used
                or charged + event["estimate_seconds"] > available_seconds):
            continue
        was_active = any(entry.role_id == role and entry.mode != "FREEZE" for entry in plan.entries)
        proposed = impact
        candidate = plan
        if not was_active:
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
        assigned.add(role)
        periodic_used |= periodic
        decisions.append({**event, "reserved_estimate_seconds": charge,
                          "reason": "periodic_coverage" if periodic else "all_checked_premises_available"})
    return plan, decisions
