"""M12/Lean receipt contracts with deterministic dispatch failures."""

from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))

from article_loop.amkl.formal_execution import FormalExecution
from article_loop.amkl.formal_receipts import read_receipt, receipt_dir, validate_receipt
from article_loop.amkl.verification import AMKLError, FormalResult, ProofRejected, canonical, identity
from article_loop.budget import (
    BudgetAuthorizationError, BudgetExceeded, BudgetLedger, BudgetLimits, BudgetStateError,
    ManualClock, RunAuthorization,
)


class SharedFormalBudget(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / "config", self.root / "config")
        self.clock = ManualClock(current=datetime(2026, 12, 8, tzinfo=timezone.utc))
        self.policy = "1" * 64
        self.ledger = BudgetLedger(self.root, "fixture", clock=self.clock,
                                   limits=BudgetLimits(max_wall_time_seconds=12, max_calls=1),
                                   deadline_at="2026-12-08T00:05:00Z")
        self.ledger.authorize(RunAuthorization("fixture", None, self.ledger.config_hash, None,
                                               None, 10, "2026-12-08T00:00:00Z", "test fixture",
                                               formal_policy_sha256=self.policy))
        self.formal = FormalExecution(self.ledger, cycle_id=0, policy_sha256=self.policy,
                                      guard=lambda: None, allow_test_doubles=True)

    def run_formal(self, work, *, term="True.intro"):
        class FakeVerifier:
            is_test_double = True

            def _execute(self, lines, names, timeout):
                return work(timeout)

        return self.formal("2" * 64, frozenset(), "verify", [term], ["AMKL.Probe"], 4,
                           FakeVerifier())

    def test_test_double_requires_explicit_boolean_authorization(self):
        class FakeVerifier:
            is_test_double = True

        closed = FormalExecution(self.ledger, cycle_id=0, policy_sha256=self.policy, guard=lambda: None)
        with self.assertRaises(AMKLError):
            closed("2" * 64, frozenset(), "verify", ["True"], ["AMKL.Probe"], 4, FakeVerifier())
        self.assertEqual(self.ledger.status(read_only=True)["reservations"], [])

    @staticmethod
    def valid(_):
        return [FormalResult("AMKL.Probe", "3" * 64, (), ())]

    def test_shared_wall_and_separate_inference_count(self):
        first, = self.run_formal(self.valid)
        again, = self.run_formal(lambda _: self.fail("unexpected redispatch"))
        self.assertEqual(first, again)
        usage = self.ledger.status(read_only=True)
        self.assertEqual(usage["calls"], 0)
        self.assertEqual(usage["formal_checks"], 1)
        self.assertEqual(usage["usage"]["confirmed_tokens"], 0)
        self.assertEqual(usage["balance"]["max_wall_time_seconds"], 11)
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve("inference-too-long", 1, estimated_wall_time_seconds=12)
        reservation = self.ledger.reserve("inference-1", 1, estimated_wall_time_seconds=7)
        with self.assertRaises(BudgetStateError):
            self.run_formal(self.valid, term="another proof")
        self.ledger.release_unadmitted(reservation["reservation_id"], "test before admission")
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve("inference-2", 1)
        self.assertEqual(self.ledger.status(read_only=True)["calls"], 1)

    def test_requires_exact_authorization_and_respects_stop(self):
        with self.assertRaises(BudgetAuthorizationError):
            self.ledger.reserve_formal("0" * 64, "9" * 64, wall_time_seconds=3, cycle_id=0)
        stop = self.root / "control/STOP"
        stop.parent.mkdir()
        stop.touch()
        with self.assertRaises(BudgetStateError):
            self.run_formal(self.valid)
        self.assertEqual(self.ledger.status(read_only=True)["reservations"], [])

    def test_recovers_receipt_without_reexecuting_and_detects_tampering(self):
        with patch.object(self.ledger, "reconcile_formal", side_effect=OSError("crash after receipt")):
            with self.assertRaises(OSError):
                self.run_formal(self.valid)
        item, = self.ledger.status(read_only=True)["reservations"]
        self.assertEqual(item["status"], "ADMITTED")
        with self.assertRaises(BudgetStateError):
            self.ledger.reserve("inference-blocked", 1)
        recovered, = self.run_formal(lambda _: self.fail("unexpected redispatch"))
        path, = receipt_dir(self.root, "fixture").iterdir()
        receipt = read_receipt(self.root, "fixture", path.stem)
        self.assertEqual(recovered.receipt_sha256, receipt["sha256"])
        receipt["results"][0]["type_sha256"] = "9" * 64
        receipt["sha256"] = identity({k: v for k, v in receipt.items() if k != "sha256"})
        path.write_bytes(canonical(receipt))
        with self.assertRaises(BudgetStateError):
            self.run_formal(lambda _: self.fail("unexpected redispatch"))

    @unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN"), "needs real Lean")
    def test_reconciles_real_lean_once_across_formal_and_library_stages(self):
        from article_loop.amkl.library import Candidate, Library
        from article_loop.amkl.verification import LeanVerifier, Proof

        verifier = LeanVerifier(Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"]), timeout=8)
        library = Library(self.root, "phase-two", verifier.budgeted(self.formal))
        candidate = Candidate(Proof("AMKL.Recover", "True", "True.intro"), (),
                              {"run": "fixture"}, {"approved": True})
        options = {"base": None, "candidates": [candidate], "authority": {"run": "fixture"},
                   "wall_seconds": 10, "guard": lambda: None}
        with patch.object(self.ledger, "reconcile_formal", side_effect=OSError("after Lean receipt")):
            with self.assertRaisesRegex(OSError, "after Lean"):
                library.admit(**options)
        first, = self.ledger.status(read_only=True)["reservations"]
        self.assertEqual(first["status"], "ADMITTED")
        self.assertIsNone(library.active_root())
        with patch.object(LeanVerifier, "_execute", side_effect=AssertionError("second Lean execution")), \
                patch.object(library, "_publish", side_effect=OSError("after library stage")):
            with self.assertRaisesRegex(OSError, "after library"):
                library.admit(**options)
        self.assertIsNone(library.active_root())
        with patch.object(LeanVerifier, "_execute", side_effect=AssertionError("second Lean execution")):
            root = library.admit(**options)
        self.assertEqual(list(library.active_view().lemmas), root["accepted"])
        state = self.ledger.status(read_only=True)
        settled, = state["reservations"]
        self.assertEqual(first["reservation_id"], settled["reservation_id"])
        self.assertEqual(settled["status"], "RECONCILED")
        self.assertEqual(state["open_reservations"], 0)
        self.assertEqual(state["formal_checks"], 1)
        self.assertEqual(state["calls"], 0)

    def test_admitted_unavailable_result_fails_closed(self):
        def fail(_):
            raise RuntimeError("interrupted before evidence")

        with self.assertRaises(RuntimeError):
            self.run_formal(fail)
        item, = self.ledger.status(read_only=True)["reservations"]
        self.assertEqual(item["status"], "UNCERTAIN")
        with self.assertRaises(BudgetStateError):
            self.run_formal(lambda _: self.fail("unexpected redispatch"))
        with self.assertRaises(BudgetStateError):
            self.ledger.reserve("inference-blocked", 1)

    def test_wall_overrun_is_reconciled_and_blocks_further_work(self):
        with patch("article_loop.amkl.formal_execution.time.monotonic_ns",
                   side_effect=[0, 7_000_000_000]):
            with self.assertRaises(BudgetExceeded):
                self.run_formal(self.valid)
        item, = self.ledger.status(read_only=True)["reservations"]
        self.assertEqual(item["status"], "RECONCILED")
        self.assertEqual(item["wall_time_seconds"], 7)
        self.assertTrue(item["over_wall_reserve"])
        with self.assertRaises(BudgetExceeded):
            self.ledger.reserve("inference-blocked", 1)

    def test_rejected_diagnostics_persist_recover_and_preserve_legacy_receipts(self):
        expected = (
            {"category": "unsupported_syntax", "detail": "Lean.Parser.Tactic.location"},
            {"category": "resource_limit", "detail": "max_recursion_depth"},
        )

        def reject(_):
            raise ProofRejected("Lean rejected", diagnostics=expected)

        with self.assertRaises(ProofRejected) as first_ctx:
            self.run_formal(reject)
        self.assertEqual(first_ctx.exception.diagnostics, expected)
        path, = receipt_dir(self.root, "fixture").iterdir()
        receipt = read_receipt(self.root, "fixture", path.stem)
        self.assertEqual(receipt["outcome"], "rejected")
        self.assertEqual(tuple(receipt["diagnostics"]), expected)

        # Replay/recovery propagates the persisted diagnostics without re-executing Lean.
        with self.assertRaises(ProofRejected) as replay_ctx:
            self.run_formal(lambda _: self.fail("unexpected redispatch"))
        self.assertEqual(replay_ctx.exception.diagnostics, expected)

        # Legacy rejected receipts without a diagnostics field remain valid.
        legacy = {k: v for k, v in receipt.items() if k not in {"diagnostics", "sha256"}}
        legacy["sha256"] = identity(legacy)
        validate_receipt(self.root, legacy)

        # Verified receipts cannot carry rejection diagnostics.
        bad_verified = dict(receipt)
        bad_verified["outcome"] = "verified"
        bad_verified["results"] = [{"name": "AMKL.Probe", "type_sha256": "3" * 64,
                                    "axioms": [], "dependencies": []}]
        bad_verified["sha256"] = identity({k: v for k, v in bad_verified.items() if k != "sha256"})
        with self.assertRaises(AMKLError):
            validate_receipt(self.root, bad_verified)
