"""Receipt-based observations for the planned AMKL ablation."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from ..store import DurableStore
from .library import Library
from .search import Mode
from .verification import AMKLError, identity, require_hash


_PHASES = {"planning", "retrieval", "generation", "review", "verification"}


def audited_usage(cycles: int, inference: Sequence[Mapping[str, Any]],
                  formal: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Project reconciled operations once, retaining their native time units."""
    result = []
    for cycle in range(cycles):
        calls = [item for item in inference if item["cycle_id"] == cycle]
        lean = [item for item in formal if item["cycle_id"] == cycle]
        reviews = [item for item in calls if item.get("actor_kind") == "evaluator"
                   or item["role_id"] in {"W21", "W22"}]
        scopes = Counter(item["request"]["purpose"] for item in lean)
        known_costs = Counter()
        for item in calls:
            if item["cost_microunits"] is not None:
                known_costs[item["currency"]] += item["cost_microunits"]
        review_seconds = sum(item["wall_time_seconds"] for item in reviews)
        result.append({
            "cycle_id": cycle, "inference_calls": len(calls), "lean_operations": dict(scopes),
            "inference_generation_seconds": sum(item["wall_time_seconds"] for item in calls) - review_seconds,
            "inference_review_seconds": review_seconds,
            "lean_inspection_ms": sum(item["elapsed_ms"] for item in lean if item["request"]["purpose"] == "inspect"),
            "lean_verification_ms": sum(item["elapsed_ms"] for item in lean if item["request"]["purpose"] == "verify"),
            "lean_budget_seconds": sum(item["wall_time_seconds"] for item in lean),
            "tokens": {field: {"reported": sum(item[field] for item in calls if item[field] is not None),
                                "unreported_calls": sum(item[field] is None for item in calls)}
                       for field in ("input_tokens", "output_tokens", "cache_tokens")},
            "cost_microunits_by_currency": dict(known_costs),
            "calls_without_reported_cost": sum(item["cost_microunits"] is None for item in calls),
        })
    return result


@dataclass(frozen=True)
class Observation:
    task: str
    family: str
    seed: int
    mode: Mode
    budget_ms: int
    costs_ms: Mapping[str, int]
    goal_type: str
    read_root: str | None
    result_root: str | None
    receipt: str | None
    gaps_total: int = 0
    gaps_closed: int = 0

    def __post_init__(self):
        require_hash(self.goal_type)
        if (not isinstance(self.task, str) or not self.task
                or not isinstance(self.family, str) or not self.family
                or type(self.seed) is not int or type(self.mode) is not Mode
                or type(self.budget_ms) is not int or self.budget_ms <= 0
                or set(self.costs_ms) != _PHASES
                or any(type(value) is not int or value < 0 for value in self.costs_ms.values())
                or type(self.gaps_total) is not int or type(self.gaps_closed) is not int
                or not 0 <= self.gaps_closed <= self.gaps_total):
            raise AMKLError("invalid ablation observation")
        for value in (self.read_root, self.result_root, self.receipt):
            if value is not None:
                require_hash(value)
        if (self.receipt is not None and self.result_root is None
                or self.mode is Mode.BASELINE and self.read_root is not None):
            raise AMKLError("observation references an unavailable library view")


def _observed_proof(library: Library, observation: Observation,
                    initial: set[str]) -> tuple[bool, bool]:
    if observation.receipt is None:
        return False, False
    active = library.active_root()
    historical = {root for root, _ in library.history(active)}
    if observation.result_root not in historical:
        raise AMKLError("observation references an unpublished result")
    ancestry = library.history(observation.result_root)
    manifest = ancestry[-1][1]
    if manifest["base"] != observation.read_root:
        raise AMKLError("observation does not record the certified task's input view")
    if observation.receipt not in manifest["receipts"]:
        raise AMKLError("goal receipt does not belong to the observed root")
    receipt = library._get("receipts", observation.receipt)
    if receipt["status"] != "certified":
        return False, False
    if receipt["formal"]["type_sha256"] != observation.goal_type:
        raise AMKLError("goal receipt certifies a different proposition")
    submission = library._get("submissions", receipt["submission"])
    available = library.view(observation.result_root).lemmas
    chain = set(library.ancestors(available, submission["core"]["dependencies"]))
    reused = chain.intersection(library.view(observation.read_root).lemmas).difference(initial)
    return True, bool(reused)


def _ratio(numerator: int, denominator: int) -> dict[str, Any]:
    return {"numerator": numerator, "denominator": denominator,
            "value": numerator / denominator if denominator else None}


def record_observation(library: Library, item: Observation, *, initial_root: str | None,
                       guard: Callable[[], None]) -> str:
    """Freeze one observation under its paired task, condition and seed."""
    library.require_running()
    guard()
    _observed_proof(library, item, set(library.view(initial_root).lemmas))
    key = identity([item.task, item.family, item.seed, item.mode.value])
    payload = {**asdict(item), "mode": item.mode.value, "initial_root": initial_root}
    with library._lock():
        library.require_running()
        guard()
        digest = library._put("observations", payload)
        library._write(Path("observation-index", key + ".json"), {"observation": digest})
    return digest


def summarize(library: Library, observations: Sequence[Observation], *,
              initial_root: str | None) -> dict[str, Any]:
    """Return raw rows and denominators without assuming independent attempts."""
    initial = set(library.view(initial_root).lemmas)
    seen = set()
    groups: dict[str, list] = {mode.value: [] for mode in Mode}
    for item in observations:
        key = (item.task, item.family, item.seed, item.mode)
        if key in seen:
            raise AMKLError("duplicate observation for task, seed and mode")
        seen.add(key)
        certified, reused = _observed_proof(library, item, initial)
        cost = sum(item.costs_ms.values())
        groups[item.mode.value].append({
            **asdict(item), "mode": item.mode.value, "cost_ms": cost,
            "certified": certified, "certified_within_budget": certified and cost <= item.budget_ms,
            "reused": reused,
        })

    modes = {}
    for mode, rows in groups.items():
        solved = sum(row["certified_within_budget"] for row in rows)
        certified = sum(row["certified"] for row in rows)
        modes[mode] = {
            "rows": rows, "success_within_budget": _ratio(solved, len(rows)),
            "certified_reuse": _ratio(sum(row["reused"] for row in rows), certified),
            "gaps_closed": _ratio(sum(row["gaps_closed"] for row in rows),
                                  sum(row["gaps_total"] for row in rows)),
            "total_cost_ms": sum(row["cost_ms"] for row in rows),
            "retrieval_cost_ms": sum(row["costs_ms"]["retrieval"] for row in rows),
        }
    return {"environment": library.environment, "initial_root": initial_root, "modes": modes}


def library_counts(library: Library, root: str | None) -> dict[str, Any]:
    """Reconstruct admission quality metrics from the publication chain."""
    counts = Counter()
    types = set()
    library.view(root)
    for _, publication in library.history(root):
        fingerprints = {}
        for receipt_id in publication["receipts"]:
            receipt = library._get("receipts", receipt_id)
            counts[receipt["status"]] += 1
            if receipt["status"] == "certified":
                fingerprints[receipt["lemma"]] = receipt["formal"]["type_sha256"]
            if receipt["reason"] == "scope_mismatch":
                counts["scope_mismatch"] += 1
        for lemma in publication["accepted"]:
            key = fingerprints[lemma]
            counts["admitted"] += 1
            counts["duplicates_by_elaborated_type"] += key in types
            types.add(key)
    return {
        "statuses": dict(counts),
        "duplicate_rate": _ratio(counts["duplicates_by_elaborated_type"], counts["admitted"]),
        "scope_mismatch": _ratio(counts["scope_mismatch"],
                                 sum(counts[key] for key in ("certified", "rejected", "pending", "blocked"))),
    }


def rejected_cycle_yield(library: Library, *, root: str | None,
                         eligible_cycles: Sequence[tuple[str, int]]) -> dict[str, Any]:
    """Count new lemmas from eligible cycles with a durable REJECT disposition."""
    store = DurableStore(library.project, read_only=True)
    rejected = set()
    for run, cycle in eligible_cycles:
        if any(event["cycle_id"] == cycle and event["event_type"] == "FINALIZATION_APPLIED"
               and event["payload"]["action"] == "REJECT" for event in store.read_events(run)):
            rejected.add((run, cycle))
    contributions = set()
    first_seen = set()
    library.view(root)
    for _, publication in library.history(root):
        newly_admitted = set(publication["accepted"]).difference(first_seen)
        first_seen.update(newly_admitted)
        for receipt_id in publication["receipts"]:
            receipt = library._get("receipts", receipt_id)
            if receipt["status"] == "certified" and receipt["lemma"] in newly_admitted:
                origin = library._get("submissions", receipt["submission"])["origin"]
                if (origin.get("run"), origin.get("cycle")) in rejected:
                    contributions.add(receipt["lemma"])
    return _ratio(len(contributions), len(rejected))
