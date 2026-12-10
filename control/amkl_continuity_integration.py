"""AMKL continuity across a legitimate M10 promotion. Requires AMKL_TEST_LEAN_TOOLCHAIN.

Sequence: challenger built and evaluated, M10 promotion, claim revalidation,
planning of the next cycle, reuse of a certified lemma by formal dependency
and the M13 audit of both cycles.
"""

import asyncio
import json
import unittest

from control.amkl_operational_integration import OperationalAMKLIntegration as _Operational
from control.test_claim_revalidation import review, review_policy
from article_loop.activation import ActivationPlanner
from article_loop.amkl.operational import OperationalAMKL
from article_loop.amkl.search import Mode
from article_loop.blackboard import Blackboard, Impact
from article_loop.claim_revalidation import record_path, require_claims, revalidate_claims
from article_loop.delivery import verify_delivery
from article_loop.diagnosis import diagnose_cycle
from article_loop.evaluation import FakeMetaReviewerAdapter, evaluate_candidate
from article_loop.finalization import finalize_decision
from article_loop.gates import run_gates
from article_loop.policy import decide
from article_loop.store import IntegrityError


class PromotionContinuityIntegration(unittest.TestCase):
    setUpClass = classmethod(_Operational.setUpClass.__func__)
    setup_mode = _Operational.setup_mode
    complete_first = _Operational.complete_first

    def test_promotion_revalidation_reuse_and_audit_continuity(self):
        fixture, settings, runtime, controller, backend = self.setup_mode(Mode.COMPLETE)
        review_policy(fixture.root)
        first, first_audit = self.complete_first(fixture, settings, runtime, controller, backend,
                                                 promote_first=True, approve=review)
        old_claim = fixture.claim_id
        # Without revalidation the stale claim cannot be planned on the new champion.
        stale = OperationalAMKL(runtime.ledger, settings, 1, guard=lambda: None)
        with self.assertRaises(Exception):
            stale.prepare(fixture.orchestrator, impact=Impact((old_claim,), ("proof",), (), (), ("W41",), 50),
                          planner=ActivationPlanner())
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertEqual(record["claims"][old_claim]["status"], "revalidated")
        board = Blackboard(fixture.root)
        copied = {key: item for key, item in board.claims(fixture.run_id)[old_claim].items() if key != "claim_id"}
        forged_claim = board.append(fixture.run_id, "claims", {
            **copied, "text": "An unreviewed addition", "source_hash": record["champion"]["content_hash"],
        })["claim_id"]
        with self.assertRaisesRegex(IntegrityError, "verified claim lineage"):
            stale.prepare(fixture.orchestrator, impact=Impact((forged_claim,), ("proof",), (), (), ("W41",), 50),
                          planner=ActivationPlanner())
        (new_claim,) = require_claims(record, [old_claim]).values()
        self.assertNotEqual(new_claim, old_claim)
        fixture.claim_id = new_claim

        second = OperationalAMKL(runtime.ledger, settings, 1, guard=lambda: None)
        plan = second.prepare(fixture.orchestrator, impact=Impact((new_claim,), ("proof",), (), (), ("W41",), 50),
                              planner=ActivationPlanner())
        self.assertEqual(plan["champion"], "v0001")
        self.assertEqual(plan["base_hash"], record["champion"]["content_hash"])
        self.assertEqual({target["claim"] for target in plan["targets"]}, {new_claim})
        self.assertEqual([item["worker"] for item in plan["adaptive"]], ["W32"])
        state, published = asyncio.run(second.dispatch(
            fixture.orchestrator, controller, runtime, live=False, allow_test_doubles=True))
        lemmas = second.library.active_view().lemmas
        follow, = [item for item in lemmas.values() if item["core"]["name"] == "AMKL.Follow"]
        self.assertEqual(follow["core"]["dependencies"], first["admitted"])

        champion = fixture.root / "versions/champion/v0001"
        synthesis = fixture.pipe.synthesize(state["receipts"], run_id=fixture.run_id,
                                            rejections=fixture.pipe.screen_proposals(
                                                state["receipts"], run_id=fixture.run_id, champion=champion))
        fixture.pipe.record_synthesis(fixture.store, synthesis)
        manifest = fixture.pipe.build(synthesis, champion)
        fixture.pipe.record_candidate(fixture.store, manifest)
        candidate = fixture.root / "versions/challengers" / manifest["candidate_id"]
        review(fixture, candidate, manifest)
        gates = run_gates(candidate)
        self.assertEqual([item for item in gates["gates"] if not item["passed"]], [])
        fixture.pipe.record_gates(fixture.store, gates["report_locator"])
        evaluate_candidate(fixture.root, fixture.run_id, cycle_id=1, candidate_id=manifest["candidate_id"],
                           gate_report_locator=gates["report_locator"], juror_adapters=fixture.jurors,
                           meta_adapter=FakeMetaReviewerAdapter(), allow_test_doubles=True)
        diagnose_cycle(fixture.root, fixture.run_id, cycle_id=1, candidate_id=manifest["candidate_id"],
                       window_size=1)
        decide(fixture.root, fixture.run_id, cycle_id=1)
        finalize_decision(fixture.root, fixture.run_id, cycle_id=1)
        audit = verify_delivery(fixture.root, fixture.run_id, cycle_id=1)
        routed = audit["routed_inference"]
        self.assertEqual(routed["amkl_cycle"], published)
        self.assertEqual([item["cycle_id"] for item in routed["amkl_target_cycles"]], [0, 1])
        second_target = routed["amkl_target_cycles"][1]["targets"][0]
        self.assertEqual(second_target["claim"], new_claim)
        self.assertEqual(second_target["certificates"][0]["dependencies"], first["admitted"])
        self.assertEqual(routed["calls"], len(backend.calls))
        # The cycle-1 audit re-verifies the cycle-0 publication it builds on.
        self.assertEqual(first_audit["routed_inference"]["amkl_cycle"], first)
        self.assertEqual(revalidate_claims(fixture.root, fixture.run_id, 1), record)

        # A modified revalidation record or claim lineage blocks a later reader.
        path = record_path(fixture.root, fixture.run_id, 1)
        forged = json.loads(path.read_bytes())
        forged["claims"][old_claim]["status"] = "carried"
        path.chmod(0o600)
        path.write_text(json.dumps(forged, sort_keys=True, separators=(",", ":")))
        with self.assertRaises(IntegrityError):
            revalidate_claims(fixture.root, fixture.run_id, 1)
        claims = Blackboard(fixture.root).claims(fixture.run_id)
        self.assertEqual(claims[new_claim]["supersedes"], old_claim)


del _Operational


if __name__ == "__main__":
    unittest.main()
