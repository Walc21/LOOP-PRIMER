"""Authorize, dispatch and reconcile Lean in the shared M12 budget."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict
import fcntl
import math
import os
import stat
import time
from typing import Callable

from ..budget import BudgetExceeded, BudgetLedger, BudgetStateError
from ..synthesis import _contained
from .formal_receipts import read_receipt, write_receipt
from .verification import (
    AMKLError, FormalResult, LeanVerifier, ProofRejected, VerificationUnavailable, identity, require_hash,
)


class FormalExecution:
    """Only a persisted result may recover an admitted operation."""

    def __init__(self, ledger: BudgetLedger, *, cycle_id: int, policy_sha256: str,
                 guard: Callable[[], None], allow_test_doubles: bool = False):
        if type(ledger) is not BudgetLedger or type(cycle_id) is not int or cycle_id < 0:
            raise AMKLError("invalid formal execution context")
        require_hash(policy_sha256)
        if type(allow_test_doubles) is not bool:
            raise AMKLError("test-double authorization must be boolean")
        self.ledger = ledger
        self.cycle_id = cycle_id
        self.policy = policy_sha256
        self.guard = guard
        self.allow_test_doubles = allow_test_doubles

    @contextmanager
    def _lock(self):
        path = _contained(self.ledger.root, f"state/budgets/formal-{self.ledger.run_id}.lock")
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise AMKLError("unsafe formal dispatch lock")
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def __call__(self, environment: str, allowed_axioms: frozenset[str], purpose: str,
                 lines: list[str], names: list[str], timeout: float, verifier):
        real = type(verifier) is LeanVerifier and verifier._dispatch is self
        fake = getattr(verifier, "is_test_double", False) is True
        if not real and not (fake and self.allow_test_doubles):
            raise AMKLError("formal dispatch requires the pinned Lean verifier")
        if real and (verifier.context_id != environment or verifier.allowed_axioms != allowed_axioms):
            raise AMKLError("formal dispatch environment identity differs")
        if not math.isfinite(timeout) or timeout <= 0:
            raise VerificationUnavailable("verification time budget exhausted")
        request = {"environment": environment, "policy": self.policy, "purpose": purpose,
                   "input_sha256": identity(lines), "declarations": names}
        ledger, cycle = self.ledger, self.cycle_id
        digest = identity([ledger.run_id, cycle, request])
        receipt_id = "lean-r-" + digest
        call_id = "lean-" + digest
        self.guard()
        with self._lock():
            self.guard()
            state = ledger.status(read_only=True)
            prior = next((item for item in state["reservations"] if item["call_id"] == call_id), None)
            if prior is not None and prior["status"] != "RESERVED":
                return self._recover(prior, receipt_id, allowed_axioms)
            estimate = prior["estimated_wall_time_seconds"] if prior else math.ceil(timeout) + 2
            reservation = ledger.reserve_formal(digest, self.policy, cycle_id=cycle,
                                                wall_time_seconds=estimate)
            reservation_id = reservation["reservation_id"]
            self.guard()
            ledger.admit(reservation_id, receipt_id)
            started_ns = time.monotonic_ns()
            try:
                result = self._perform(request, min(estimate - 1, timeout),
                                       lambda limit: verifier._execute(lines, names, limit),
                                       started_ns, reservation_id, receipt_id, digest)
            except BaseException:
                ledger.mark_uncertain(reservation_id, "formal_result_unavailable", receipt_id=receipt_id)
                raise
            reconciled = ledger.reconcile_formal(reservation_id, receipt_id)
            return self._terminal(result, reconciled, allowed_axioms)

    def _perform(self, request, timeout, work, started_ns, reservation_id, receipt_id, digest):
        outcome, records, diagnostics = "verified", [], []
        try:
            records = [asdict(record) for record in work(timeout)]
            for record in records:
                record.pop("receipt_sha256")
                record["axioms"] = list(record["axioms"])
                record["dependencies"] = list(record["dependencies"])
        except ProofRejected as error:
            outcome = "rejected"
            diagnostics = list(error.diagnostics)
        except VerificationUnavailable:
            outcome = "unavailable"
        elapsed_ms = max(1, (time.monotonic_ns() - started_ns + 999_999) // 1_000_000)
        result = {
            "version": 1, "run_id": self.ledger.run_id, "cycle_id": self.cycle_id,
            "receipt_id": receipt_id, "reservation_id": reservation_id,
            "request": request, "request_sha256": digest, "outcome": outcome, "results": records,
            "elapsed_ms": elapsed_ms, "wall_time_seconds": (elapsed_ms + 999) // 1000,
        }
        if outcome == "rejected" and diagnostics:
            result["diagnostics"] = diagnostics
        result["sha256"] = identity(result)
        write_receipt(self.ledger.root, result)
        return result

    def _recover(self, prior, receipt_id, allowed_axioms):
        if prior["status"] not in {"ADMITTED", "UNCERTAIN", "RECONCILED"}:
            raise BudgetStateError("formal reservation is terminal without a result")
        try:
            result = read_receipt(self.ledger.root, self.ledger.run_id, receipt_id)
        except FileNotFoundError as error:
            if prior["status"] == "ADMITTED":
                self.ledger.mark_uncertain(prior["reservation_id"], "formal_result_unavailable",
                                           receipt_id=receipt_id)
            raise BudgetStateError("admitted Lean work has no recoverable receipt") from error
        write_receipt(self.ledger.root, result)
        settled = self.ledger.reconcile_formal(prior["reservation_id"], receipt_id)
        return self._terminal(result, settled, allowed_axioms)

    @staticmethod
    def _terminal(receipt, settled, allowed_axioms):
        if (settled["formal_receipt_sha256"] != receipt["sha256"]
                or settled["wall_time_seconds"] != receipt["wall_time_seconds"]):
            raise AMKLError("recovered Lean usage differs from the formal receipt")
        if settled["over_wall_reserve"]:
            raise BudgetExceeded("Lean result exceeded the shared wall reservation")
        if receipt["outcome"] == "rejected":
            raise ProofRejected(
                "Lean rejected formal verification; see durable receipt",
                diagnostics=receipt.get("diagnostics", ()),
            )
        if receipt["outcome"] == "unavailable":
            raise VerificationUnavailable("Lean verification unavailable; see durable receipt")
        records = receipt["results"]
        if any(not set(item["axioms"]) <= allowed_axioms for item in records):
            raise AMKLError("formal receipt exceeds the pinned axioms")
        return [FormalResult(item["name"], item["type_sha256"], tuple(item["axioms"]),
                             tuple(item["dependencies"]), receipt["sha256"]) for item in records]
