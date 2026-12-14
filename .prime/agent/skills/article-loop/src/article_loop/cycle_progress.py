"""Stop a terminal-driven attempt at a verified cycle boundary."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class CyclePolicy:
    max_completed_cycles: int | None = None
    max_cycles_without_champion: int | None = None

    def __post_init__(self):
        for limit in (self.max_completed_cycles, self.max_cycles_without_champion):
            if limit is not None and (type(limit) is not int or not 1 <= limit <= 2**31 - 1):
                raise ValueError("cycle thresholds must be positive integers or null")

    @classmethod
    def from_document(cls, value):
        if not isinstance(value, dict) or set(value) != {
            "max_completed_cycles", "max_cycles_without_champion",
        }:
            raise ValueError("invalid frozen cycle policy")
        return cls(**value)


@dataclass
class CycleProgress:
    policy: CyclePolicy
    completed: int = 0
    promotions: int = 0
    rejected: int = 0
    without_champion: int = 0

    def finish(self, cycle_id, outcome):
        audit = outcome.get("audit", {})
        action, event_hash = outcome.get("action"), audit.get("event_tip_sha256")
        if (cycle_id != self.completed + self.rejected or outcome.get("status") != "complete"
                or outcome.get("state") != "CYCLE_COMPLETE" or audit.get("action") != action
                or action not in {"PROMOTE", "ARCHIVE_PARETO", "REJECT", "CONTINUE_UNCHANGED", "REFOCUS_AND_CONTINUE"}
                or not isinstance(event_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", event_hash)):
            raise ValueError("cycle progress requires the next audited finalization")
        self.completed += 1
        if action == "PROMOTE":
            self.promotions += 1
            self.without_champion = 0
        else:
            self.without_champion += 1

        return self._summary(cycle_id, action, event_hash)

    def reject(self, cycle_id, event):
        event_hash = event.get("event_hash")
        if (cycle_id != self.completed + self.rejected or event.get("cycle_id") != cycle_id
                or event.get("state_to") != "CYCLE_REJECTED"
                or not isinstance(event_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", event_hash)):
            raise ValueError("cycle progress requires the next audited rejection")
        self.rejected += 1
        self.without_champion += 1
        return self._summary(cycle_id, "CANDIDATE_REJECTED", event_hash)

    def _summary(self, cycle_id, action, event_hash):
        reasons = []
        if self.policy.max_completed_cycles == self.completed:
            reasons.append("max_completed_cycles")
        elif self.policy.max_completed_cycles == self.completed + self.rejected:
            reasons.append("max_started_cycles")
        if self.policy.max_cycles_without_champion == self.without_champion:
            reasons.append("max_cycles_without_champion")
        result = {"completed_cycles": self.completed, "champion_promotions": self.promotions,
                  "cycles_without_champion": self.without_champion, "last_cycle_id": cycle_id,
                  "last_action": action, "event_tip_sha256": event_hash, "stop_reasons": reasons}
        if self.rejected:
            result["rejected_cycles"] = self.rejected
        return result
