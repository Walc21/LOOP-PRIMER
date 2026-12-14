"""Exclusive wall-clock measurements for local AMKL attempts."""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time
from typing import Callable, Iterator

from ..store import DurableStore, IntegrityError
from ..synthesis import SynthesisError, _contained
from .verification import identity


PHASES = ("planning", "retrieval", "generation", "review", "verification")
MATERIAL_PHASES = (*PHASES, "reactivation")
_TERMINAL = {"complete", "stopped", "gates_failed", "blocked", "reading_repair_pending"}


class PhaseClock:
    """Attribute each interval to the innermost active phase."""

    def __init__(self, clock: Callable[[], int] = time.monotonic_ns, *, reactivation: bool = False):
        self._clock = clock
        self._mark = clock()
        self._phase = "planning"
        self._counts = dict.fromkeys(MATERIAL_PHASES if reactivation else PHASES, 0)

    def switch(self, name: str) -> None:
        if name not in self._counts:
            raise ValueError("unknown AMKL phase")
        now = self._clock()
        if now < self._mark:
            raise ValueError("AMKL monotonic clock moved backwards")
        self._counts[self._phase] += now - self._mark
        self._mark = now
        self._phase = name

    @contextmanager
    def phase(self, name: str) -> Iterator[None]:
        prior = self._phase
        self.switch(name)
        try:
            yield
        finally:
            self.switch(prior)

    def finish_cycle(self) -> dict[str, int]:
        self.switch("planning")
        result = self._counts
        self._counts = dict.fromkeys(result, 0)
        return result

    def sample(self) -> dict[str, int]:
        self.switch(self._phase)
        return dict(self._counts)


def _read(root: Path, name: str) -> bytes:
    try:
        path = _contained(root, name)
    except SynthesisError as error:
        raise IntegrityError("unsafe AMKL measurement input") from error
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    limit = 4 * 1024 * 1024
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise IntegrityError("AMKL measurement input is not a regular file")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise IntegrityError("AMKL measurement input exceeds its bound")
    return data


def plan_digest(root: Path) -> str:
    return hashlib.sha256(_read(root, "run-plan.json")).hexdigest()


def read_timing(root: Path, run_id: str) -> dict:
    """Check recorded measurements against the plan and canonical event chain."""
    timing, _ = _read_attempt_measurement(root, run_id)
    return timing


def _valid_phases(values, phases) -> bool:
    return (isinstance(values, dict) and set(values) == set(phases)
            and all(type(value) is int and value >= 0 for value in values.values()))


def _check_publication_timing(row: dict, events: dict, tip: dict | None) -> None:
    publication = row["formal_publication"]
    if publication is None:
        if row["status"] in {"complete", "gates_failed", "reading_repair_pending"}:
            raise IntegrityError("AMKL cycle measurement omits its formal publication")
        return
    if not isinstance(publication, dict) or set(publication) != {
        "event_sha256", "publication_sha256", "phase_ns",
    } or not _valid_phases(publication["phase_ns"], row["phase_ns"]):
        raise IntegrityError("invalid AMKL publication measurement")
    event_hash, digest = publication["event_sha256"], publication["publication_sha256"]
    event = events.get(event_hash) if isinstance(event_hash, str) else None
    if (tip is None or event is None or event["sequence"] > tip["sequence"]
            or event["cycle_id"] != row["cycle_id"] or event["state_to"] != "SYNTHESIS_READY"
            or event["event_type"] != "M7_ARTIFACT"
            or not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)
            or event["payload"].get("amkl_publication_sha256") != digest):
        raise IntegrityError("AMKL publication measurement lost its canonical event binding")
    if any(value > row["phase_ns"][phase] for phase, value in publication["phase_ns"].items()):
        raise IntegrityError("AMKL publication measurement exceeds the cycle duration")


def _read_attempt_measurement(root: Path, run_id: str) -> tuple[dict, dict | None]:
    from .operational import RunSettings

    attempt = root.absolute()
    if attempt != attempt.resolve():
        raise IntegrityError("AMKL measurement requires a canonical attempt root")
    outcome = json.loads(_read(attempt, "outcome.json"))
    if not isinstance(outcome, dict):
        raise IntegrityError("AMKL attempt outcome is malformed")
    measurement = outcome.get("amkl_timing")
    if not isinstance(measurement, dict) or set(measurement) != {
        "version", "run_id", "policy_sha256", "plan_sha256", "cycles", "sha256",
    }:
        raise IntegrityError("AMKL outcome has no phase measurement")
    settings = RunSettings.from_project(attempt)
    rows = measurement["cycles"]
    version = measurement["version"]
    if (settings is None or measurement["policy_sha256"] != settings.fingerprint
            or measurement["run_id"] != run_id or outcome.get("run_id") != run_id
            or measurement["plan_sha256"] != plan_digest(attempt) or type(version) is not int or version not in (1, 2, 3)
            or not isinstance(rows, list) or not 1 <= len(rows) <= 10
            or identity({k: v for k, v in measurement.items() if k != "sha256"}) != measurement["sha256"]):
        raise IntegrityError("AMKL phase measurement identity differs")
    store = DurableStore(attempt, read_only=True)
    history = store.read_events(run_id)
    events = {item["event_hash"]: item for item in history}
    previous_sequence = -1
    fields = {"cycle_id", "status", "event_tip_sha256", "phase_ns"}
    if version >= 2:
        fields.add("formal_publication")
    reading_repairs = {}
    for cycle, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) != fields:
            raise IntegrityError("invalid AMKL phase row")
        values = row["phase_ns"]
        status = row["status"]
        if (type(row["cycle_id"]) is not int or row["cycle_id"] != cycle
                or not isinstance(status, str) or status not in _TERMINAL
                or not _valid_phases(values, MATERIAL_PHASES if version == 3 else PHASES)
                or (cycle < len(rows) - 1 and status not in {"complete", "reading_repair_pending"})):
            raise IntegrityError("invalid AMKL phase duration or disposition")
        tip = row["event_tip_sha256"]
        event = events.get(tip) if isinstance(tip, str) else None
        if version >= 2:
            _check_publication_timing(row, events, event)
        if not history and tip is None and cycle == 0 and status == "blocked":
            continue
        if (event is None or event["cycle_id"] not in {cycle - 1, cycle}
                or event["sequence"] < previous_sequence
                or (status == "complete" and (event["cycle_id"] != cycle
                    or event["event_type"] != "FINALIZATION_APPLIED" or event["state_to"] != "CYCLE_COMPLETE"))):
            raise IntegrityError("AMKL phase measurement lost its canonical event binding")
        if status == "reading_repair_pending":
            from ..gates import verify_cycle_rejection

            pending = verify_cycle_rejection(attempt, event)
            failed = [gate for gate in pending["gates"] if not gate["passed"]]
            if (event["cycle_id"] != cycle or len(failed) != 1 or failed[0]["gate_id"] != "correctness_math"
                    or not failed[0]["output"].startswith("ALBERT incomplete_reading;")):
                raise IntegrityError("AMKL reading repair is not backed by an incomplete reading")
            reading_repairs[cycle] = pending
        previous_sequence = event["sequence"]
    if rows[-1]["status"] != outcome.get("status") or previous_sequence != len(history) - 1:
        raise IntegrityError("AMKL measurement differs from the terminal attempt")
    report = reading_repairs.get(len(rows) - 1)
    if report is not None and (report["report_hash"] != outcome.get("gate_report_hash")
                               or report["report_locator"] != outcome.get("gate_report_locator")):
        raise IntegrityError("AMKL reading repair differs from its report")
    if rows[-1]["status"] == "gates_failed":
        from ..gates import verify_gate_report

        try:
            report = verify_gate_report(attempt, outcome["gate_report_locator"], store=store,
                                        require_candidate_built=True)
        except (KeyError, TypeError, SynthesisError) as error:
            raise IntegrityError("AMKL gate failure is not backed by a valid report") from error
        if (report["run_id"] != run_id or report["cycle_id"] != rows[-1]["cycle_id"]
                or report["report_hash"] != outcome.get("gate_report_hash") or report["overall_pass"]):
            raise IntegrityError("AMKL gate failure differs from its report")
    return measurement, report
