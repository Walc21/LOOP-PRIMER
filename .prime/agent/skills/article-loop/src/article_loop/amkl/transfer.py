"""Reopen a pinned same-host transfer source through its canonical M13 audit."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from ..store import IntegrityError
from ..synthesis import _contained
from .library import Library
from .verification import AMKLError, require_hash


@dataclass(frozen=True)
class TransferSeed:
    attempt: str
    run: str
    cycle: int
    event_tip_sha256: str
    root: str

    @classmethod
    def from_document(cls, value):
        if (not isinstance(value, dict)
                or set(value) != {"attempt", "run", "cycle", "event_tip_sha256", "root"}
                or any(not isinstance(value[key], str)
                       or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", value[key])
                       for key in ("attempt", "run"))
                or type(value["cycle"]) is not int or value["cycle"] < 0):
            raise AMKLError("invalid AMKL transfer source")
        require_hash(value["event_tip_sha256"])
        require_hash(value["root"])
        return cls(**value)

    def verified_library(self, project: Path, environment: str) -> Library:
        from ..delivery import verify_delivery
        from .operational import RunSettings, library_id

        source = _contained(project.parent, self.attempt, exists=True)
        if source == project or source.is_symlink() or not source.is_dir():
            raise IntegrityError("AMKL transfer source must be an independent sibling attempt")
        settings = RunSettings.from_project(source)
        if (settings is None or not settings.mode.library or settings.transfer is not None
                or settings.environment != environment):
            raise IntegrityError("AMKL transfer source uses an incompatible construction policy")
        audit = verify_delivery(source, self.run, cycle_id=self.cycle)
        cycle = audit["routed_inference"]["amkl_cycle"]
        if (audit["event_tip_sha256"] != self.event_tip_sha256
                or self.root != (cycle["publication_root"] or cycle["input_root"])):
            raise IntegrityError("AMKL transfer root or original finalization differs")
        library = Library(source, library_id(self.run, settings), settings.verifier())
        if not library.view(self.root).lemmas:
            raise IntegrityError("AMKL transfer source contains no retained lemmas")
        return library
