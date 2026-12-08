"""M7 Lean-kernel attestation through routed AMKL cycles. Requires AMKL_TEST_LEAN_TOOLCHAIN."""

import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from control.amkl_operational_integration import STATEMENT, OperationalAMKLIntegration as _Operational
from article_loop.activation import ActivationPlanner
from article_loop.amkl.operational import OperationalAMKL
from article_loop.amkl.search import Mode
from article_loop.blackboard import Impact
from article_loop.claim_revalidation import revalidate_claims, require_claims
from article_loop.delivery import verify_delivery
from article_loop.gates import record_math_verification, run_gates
from article_loop.math_attestation import attest_formal_claims, write_policy
from article_loop.store import IntegrityError
from article_loop.synthesis import SynthesisError, tree_hash
from scripts.synthetic_article import CLAIM_ANCHOR

CLAIM_TEXT = "If x=1, then x+x=2"


class FormalAttestationIntegration(unittest.TestCase):
    setUpClass = classmethod(_Operational.setUpClass.__func__)
    setup_mode = _Operational.setup_mode

    def build(self, registered_statement, *, unexpected_hypothesis=False):
        fixture, settings, runtime, controller, backend = self.setup_mode(Mode.PARTIAL)
        impact = Impact((fixture.claim_id,), ("proof",), (), (), ("W41",), 50)
        cycle = OperationalAMKL(runtime.ledger, settings, 0, guard=lambda: None)
        plan = cycle.prepare(fixture.orchestrator, impact=impact, planner=ActivationPlanner())
        proposal = fixture.proposal

        def reviewed_proposal(role):
            result = proposal(role)
            operation = result["patch_or_operations"]["operations"][0]
            if operation["target"].startswith("evidence/"):
                operation["target"] = "latex-source/" + Path(operation["target"]).name
            return result

        with TemporaryDirectory() as directory:
            reviewed = Path(directory)
            for item in plan["activation_map"]["roles"]:
                if item["role_id"].startswith("W") and item["mode"] != "FREEZE":
                    operation = reviewed_proposal(item["role_id"])["patch_or_operations"]["operations"][0]
                    (reviewed / Path(operation["target"]).name).write_text(operation["value"])
            revised_source_hash = tree_hash(reviewed)
        write_policy(fixture.root, {
            "version": 1, "mode": "attested", "environment_sha256": self.context,
            "formalizations": [{"claim_text": CLAIM_TEXT, "claim_type": "theorem",
                                "statement": registered_statement, "fidelity_reviewer": "human:revisor-a",
                                "source_anchor": CLAIM_ANCHOR, "source_sha256": [
                                    tree_hash(fixture.root / "versions/champion/v0000/latex-source"),
                                    revised_source_hash]}],
            "human_reviewers": [], "programs": []})

        def actual_proposal(role):
            result = reviewed_proposal(role)
            if role == "W41" and unexpected_hypothesis:
                operation = result["patch_or_operations"]["operations"][0]
                operation["value"] = operation["value"].replace(
                    "\\begin{document}", "\\begin{document} Assume $x$ is real.")
            return result

        fixture.proposal = actual_proposal
        state, publication = asyncio.run(cycle.dispatch(
            fixture.orchestrator, controller, runtime, live=False, allow_test_doubles=True))
        fixture.synthesis = fixture.pipe.synthesize(state["receipts"], run_id=fixture.run_id)
        fixture.pipe.record_synthesis(fixture.store, fixture.synthesis)
        fixture.manifest = fixture.pipe.build(fixture.synthesis, fixture.root / "versions/champion/v0000")
        fixture.pipe.record_candidate(fixture.store, fixture.manifest)
        fixture.candidate_dir = fixture.root / "versions/challengers" / fixture.manifest["candidate_id"]
        return fixture, publication, cycle

    @staticmethod
    def correctness(candidate):
        report = run_gates(candidate)
        return report, {gate["gate_id"]: gate for gate in report["gates"]}

    def test_registered_certified_target_approves_and_survives_the_m13_audit(self):
        fixture, publication, _ = self.build(STATEMENT)
        evidence = attest_formal_claims(fixture.candidate_dir)
        self.assertEqual(len(evidence), 1)
        report, gates = self.correctness(fixture.candidate_dir)
        self.assertEqual([gate for gate in gates.values() if not gate["passed"]], [])
        self.assertIn("config/math-evidence-policy.json", gates["correctness_math"]["evidence_locators"])
        stored = json.loads((fixture.root / evidence[0]["evidence_locator"]).read_bytes())
        self.assertEqual(stored["schema_version"], "1.1.0")
        self.assertEqual(stored["attestation"]["kind"], "lean_kernel")
        fixture.pipe.record_gates(fixture.store, report["report_locator"])
        fixture.gate_report = report
        fixture.evaluate(math_pass=True)
        fixture.diagnose()
        fixture.decide()
        fixture.finalize()
        audit = verify_delivery(fixture.root, fixture.run_id)
        self.assertEqual(audit["routed_inference"]["amkl_cycle"], publication)
        certificates = audit["routed_inference"]["amkl_target_cycles"][0]["targets"][0]["certificates"]
        self.assertEqual(certificates[0]["lean"], stored["attestation"]["proof_receipt_id"])
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertEqual(record["claims"][fixture.claim_id]["status"], "revalidated")
        self.assertIn(fixture.claim_id, require_claims(record, [fixture.claim_id]))
        # The experiment metrics read the same audited fields (ADR-052).
        import hashlib, sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        import amkl_experiment
        row = amkl_experiment.row_from_audit({
            "attempt_id": "attempt-fixture", "condition": "C", "problem": "P00", "position": 0,
            "seed": 101, "statement_sha256": hashlib.sha256(STATEMENT.encode("utf-8")).hexdigest(),
        }, "promoted", audit)
        self.assertTrue(row["certified"])
        costs = audit["routed_inference"]["amkl_operation_costs"]
        self.assertEqual(row["usage"]["inference_calls"], sum(item["inference_calls"] for item in costs))
        self.assertEqual(row["usage"]["lean_verification_ms"], sum(item["lean_verification_ms"] for item in costs))
        self.assertGreater(row["usage"]["lean_verification_ms"] + row["usage"]["lean_inspection_ms"], 0)

    def test_isolated_lemma_does_not_approve_and_global_rejection_keeps_it(self):
        fixture, publication, cycle = self.build("True")
        self.assertEqual(attest_formal_claims(fixture.candidate_dir), [])
        report, gates = self.correctness(fixture.candidate_dir)
        self.assertFalse(gates["correctness_math"]["passed"])
        with self.assertRaises(SynthesisError):
            fixture.pipe.record_gates(fixture.store, report["report_locator"])
        self.assertEqual(fixture.store.snapshot(fixture.run_id)["state"], "CANDIDATE_BUILT")
        retained = cycle.library.active_view().lemmas
        self.assertEqual(sorted(retained), publication["admitted"])
        self.assertEqual([item["core"]["statement"] for item in retained.values()], [STATEMENT])

    def test_source_context_change_blocks_reuse_of_the_same_lean_type(self):
        fixture, publication, _ = self.build(STATEMENT, unexpected_hypothesis=True)
        self.assertEqual(len(publication["receipts"]), 1)
        self.assertEqual(attest_formal_claims(fixture.candidate_dir), [])
        _, gates = self.correctness(fixture.candidate_dir)
        self.assertFalse(gates["correctness_math"]["passed"])

    def test_altered_or_mismatched_lean_receipts_are_refused(self):
        fixture, _, _ = self.build(STATEMENT)
        stored = attest_formal_claims(fixture.candidate_dir)[0]
        evidence = json.loads((fixture.root / stored["evidence_locator"]).read_bytes())
        swapped = dict(evidence["attestation"], proof_receipt_id=evidence["attestation"]["inspection_receipt_id"])
        with self.assertRaises(IntegrityError):
            record_math_verification(fixture.candidate_dir, claim_id=stored["claim_id"], proposal_id=stored["proposal_id"],
                                     verifier_id="amkl-lean-kernel", verifier_version=self.context,
                                     method="formal", summary="swap", attestation=swapped)
        receipt = (fixture.root / "state/formal" / fixture.run_id / "receipts"
                   / (evidence["attestation"]["proof_receipt_id"] + ".json"))
        receipt.chmod(0o600)
        receipt.write_bytes(receipt.read_bytes().replace(b'"verified"', b'"rejected"', 1))
        _, gates = self.correctness(fixture.candidate_dir)
        self.assertFalse(gates["correctness_math"]["passed"])
        self.assertIn("absent or altered", gates["correctness_math"]["output"])


del _Operational


if __name__ == "__main__":
    unittest.main()
