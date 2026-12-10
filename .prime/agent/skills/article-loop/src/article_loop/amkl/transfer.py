"""Reopen a pinned same-host transfer chain through its canonical M13 audits."""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
import re
from uuid import NAMESPACE_URL, uuid5

from ..store import IntegrityError
from ..synthesis import _contained
from .library import Library
from .verification import AMKLError, require_hash, verifier_audit_scope

_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_audit_chain = ContextVar("amkl_transfer_audit", default=None)


@contextmanager
def transfer_audit_scope():
    """Share ancestor audits only within one read-only validation."""
    current = _audit_chain.get()
    if current is not None:
        yield current
        return
    current = {}
    token = _audit_chain.set(current)
    try:
        with verifier_audit_scope():
            yield current
    finally:
        _audit_chain.reset(token)


@dataclass(frozen=True)
class ExperimentCell:
    protocol: str
    protocol_sha256: str
    condition: str
    seed: int
    problem: str
    order: tuple[str, ...]
    cycles: int

    @classmethod
    def from_document(cls, value):
        if (not isinstance(value, dict) or set(value) != set(cls.__dataclass_fields__)
                or value["condition"] not in ("A", "B", "C")
                or type(value["seed"]) is not int
                or type(value["cycles"]) is not int or not 1 <= value["cycles"] <= 10
                or not isinstance(value["protocol"], str) or not _TOKEN.fullmatch(value["protocol"])
                or not isinstance(value["order"], list) or not 1 <= len(value["order"]) <= 32
                or any(not isinstance(item, str) or not _TOKEN.fullmatch(item) for item in value["order"])
                or len(set(value["order"])) != len(value["order"])
                or value["problem"] not in value["order"]):
            raise AMKLError("invalid AMKL experiment cell")
        require_hash(value["protocol_sha256"])
        return cls(**{**value, "order": tuple(value["order"])})

    def attempt_id(self, problem: str) -> str:
        label = f"{self.protocol}/{self.condition}/{problem}/s{self.seed}"
        return "attempt-" + str(uuid5(NAMESPACE_URL, "loop-primer:" + label))

    def predecessors(self) -> set[str]:
        return {self.attempt_id(problem) for problem in self.order[:self.order.index(self.problem)]}

    def accepts(self, source: ExperimentCell) -> bool:
        return (source.attempt_id(source.problem) in self.predecessors()
                and (self.protocol, self.protocol_sha256, self.condition, self.seed, self.order, self.cycles)
                == (source.protocol, source.protocol_sha256, source.condition, source.seed,
                    source.order, source.cycles))


@dataclass(frozen=True)
class TransferSeed:
    attempt: str
    run: str
    cycle: int
    event_tip_sha256: str
    root: str | None

    @classmethod
    def from_document(cls, value):
        if (not isinstance(value, dict)
                or set(value) != {"attempt", "run", "cycle", "event_tip_sha256", "root"}
                or any(not isinstance(value[key], str) or not _TOKEN.fullmatch(value[key])
                       for key in ("attempt", "run"))
                or type(value["cycle"]) is not int or not 0 <= value["cycle"] < 10):
            raise AMKLError("invalid AMKL transfer source")
        require_hash(value["event_tip_sha256"])
        if value["root"] is not None:
            require_hash(value["root"])
        return cls(**value)

    def verified_library(self, project: Path, destination) -> Library:
        from ..delivery import verify_delivery
        from .operational import RunSettings, library_id

        source = _contained(project.parent, self.attempt, exists=True)
        if source == project or source.is_symlink() or not source.is_dir():
            raise IntegrityError("AMKL transfer source must be an independent sibling attempt")
        settings = RunSettings.from_project(source)
        if (settings is None or not settings.mode.library or settings.mode != destination.mode
                or settings.environment != destination.environment):
            raise IntegrityError("AMKL transfer source uses an incompatible construction policy")
        cell, origin = destination.experiment, settings.experiment
        if cell is None and origin is None:
            if settings.transfer is not None or self.root is None:
                raise IntegrityError("unscoped AMKL transfer requires a construction source")
        elif (cell is None or origin is None or not cell.accepts(origin)
              or project.name != cell.attempt_id(cell.problem)
              or source.name != origin.attempt_id(origin.problem)
              or self.cycle != origin.cycles - 1):
            raise IntegrityError("AMKL transfer crosses an experiment cell boundary")

        with transfer_audit_scope() as chain:
            if source not in chain:
                # Scoped edges strictly decrease position, so a repeated source
                # here can only be a completed audit under a different pin.
                audit = verify_delivery(source, self.run, cycle_id=self.cycle)
                cycle = audit["routed_inference"]["amkl_cycle"]
                chain[source] = (self.run, self.cycle, audit["event_tip_sha256"],
                                 cycle["publication_root"] or cycle["input_root"])
            if chain[source] != (self.run, self.cycle, self.event_tip_sha256, self.root):
                raise IntegrityError("AMKL transfer root or original finalization differs")
            library = Library(source, library_id(self.run, settings), settings.verifier())
            if not library.view(self.root).lemmas and cell is None:
                raise IntegrityError("AMKL transfer source contains no retained lemmas")
            return library
