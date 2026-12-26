"""ADR-138: decide, from the evidence of finished cycles, that a text stopped improving.

"Saturated" describes this jury and these models on this text. It is not a claim of correctness.
"""
from __future__ import annotations

from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Iterable, Mapping

from .extensions import ExtensionPolicy

SMALL_CHANGE = 0.03
COMPLETE_PROOF = 3  # of 5: below this the jury says that the text still owes a proof
RECORD = "saturation.json"
STOP_REASON = "document_saturated"


def word_change(before: str, after: str) -> float:
    """Share of words that differ between two versions, from 0 to 1."""
    return 1 - SequenceMatcher(None, before.split(), after.split(), autojunk=False).ratio()


def unfinished(verdicts: Iterable[tuple[str, Mapping[str, Any]]], cycle: int, base_hash: str,
               promoted: bool) -> list[str]:
    """Why most of this cycle's verdicts say that the text it left behind can still improve."""
    found = {"jury_reproved_text": 0, "jury_found_text_incomplete": 0, "jury_preferred_candidate": 0}
    judged = 0
    for name, verdict in verdicts:
        if name != f"c{cycle:04d}" or verdict["content_hashes"][0] != base_hash:
            continue
        judged += 1
        text = int(promoted)  # The candidate is the second text and becomes the champion.
        found["jury_reproved_text"] += verdict["correctness_math_pass"][text] is False
        found["jury_found_text_incomplete"] += (
            verdict["dimension_scores"][text]["proof_completeness"] < COMPLETE_PROOF)
        found["jury_preferred_candidate"] += not promoted and verdict["winner_neutral_id"] == "B"
    return [label for label, votes in found.items() if 2 * votes > judged]


class Saturation:
    """Count quiet cycles and choose between improving, expanding and stopping."""

    def __init__(self, root: str | Path, run_id: str, policy: ExtensionPolicy):
        self.root, self.run_id, self.policy = Path(root), run_id, policy
        self.quiet = 0
        self.expansions: list[dict[str, Any]] = []

    @property
    def saturated(self) -> bool:
        return self.quiet >= self.policy.saturation_cycles

    @property
    def next_cycle(self) -> str:
        if not self.policy.related_research or not self.saturated:
            return "improvement"
        return "expansion" if len(self.expansions) < self.policy.max_expansions else "stop"

    @property
    def tried(self) -> list[str]:
        return [title for item in self.expansions for title in item["topics"]]

    @property
    def tried_sources(self) -> set[str]:
        return {url for item in self.expansions for url in item["sources"]}

    def finish(self, cycle: int, action: str, *, change: float | None, jury: Iterable[str],
               outstanding: bool, expansion: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Record one finished cycle and freeze the decision about the next one."""
        promoted = action == "PROMOTE"
        reasons = [label for label, present in (
            ("candidate_rejected", action == "CANDIDATE_REJECTED"),
            ("material_change_promoted", promoted and (expansion is not None or change is None or change >= SMALL_CHANGE)),
            ("open_tasks", outstanding)) if present]
        reasons += jury
        if expansion is not None:
            self.expansions.append({"cycle_id": cycle, "promoted": promoted, **expansion})
            # The base text did not change without a promotion, so it is still saturated.
            self.quiet = 0 if promoted else self.quiet
        else:
            self.quiet = 0 if reasons else self.quiet + 1
        record = {
            "version": 1, "run_id": self.run_id, "cycle_id": cycle, "action": action,
            "mode": "improvement" if expansion is None else "expansion",
            "word_change_ppm": None if change is None else round(change * 1_000_000),
            "not_quiet_because": reasons, "quiet_cycles": self.quiet, "expansions": self.expansions,
            "next": self.next_cycle,
        }
        from .amkl.operational import _freeze, _location

        _freeze(self.root, _location(self.root, self.run_id, cycle, RECORD), record)
        return record
