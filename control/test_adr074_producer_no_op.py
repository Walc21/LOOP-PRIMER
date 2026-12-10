"""ADR-074: W31/W32/W33 answer `no_op` for files; proofs and mathematics travel in their other fields."""
from pathlib import Path
import shutil
import tempfile
import unittest

import jsonschema

from article_loop.amkl.evidence import producer_extracts
from article_loop.inference import _NO_OP_ONLY_ROLES, agent_proposal_model_schema
from article_loop.scientific_brief import _no_op_contract, _no_op_only

REPOSITORY = Path(__file__).resolve().parents[1]
PRODUCERS = ("W31", "W32", "W33")
OPERATIONS = {"kind": "operations", "operations": [{"op": "add", "target": "evidence/g.md", "value": "x"}]}
NO_OP = {"kind": "no_op", "justification": "No change to the manuscript is proposed."}
PROOF = {"claim": "clm-1", "locator": "blackboard:clm-1", "name": "AMKL.Bound",
         "statement": "∀ a b : Nat, a + b = 5 → a ≤ 5", "proof": "by intro a b h; omega", "dependencies": []}


def payload(patch, proofs=()):
    return {"scope": ["s"], "evidence_locators": ["blackboard:clm-1"], "patch_or_operations": patch,
            "affected_claims": ["clm-1"],
            "risk": {"level": "low", "factors": ["conjectural generalization, unproved"], "technical_effect_possible": False},
            "confidence": 0.5, "lean_proofs": list(proofs)}


class ProducerRestrictionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="adr074-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(REPOSITORY / "config", self.root / "config")
        (self.root / "config/amkl.json").write_text("{}", encoding="utf-8")
        (self.root / "config/math-evidence-policy.json").write_text("{}", encoding="utf-8")

    def validator(self, role):
        return jsonschema.Draft202012Validator(agent_proposal_model_schema(self.root, role))

    def test_producers_still_submit_lean_proofs_and_nothing_else_is_removed(self):
        for role in PRODUCERS:
            self.validator(role).validate(payload(NO_OP, [PROOF]))
            self.validator(role).validate(payload(NO_OP))  # a proofless investigation or generalization
            self.assertIn("lean_proofs", agent_proposal_model_schema(self.root, role)["properties"])

    def test_producers_receive_only_no_op_for_files(self):
        for role in PRODUCERS:
            self.assertIn(role, _NO_OP_ONLY_ROLES)
            self.assertTrue(_no_op_only(self.root, role))
            with self.assertRaises(jsonschema.ValidationError, msg=role):
                self.validator(role).validate(payload(OPERATIONS, [PROOF]))

    def test_an_unproved_generalization_yields_no_extract(self):
        proposal = {"role_id": "W32", **payload(NO_OP)}
        state = {"run_id": "r", "cycle_id": 0, "base_hash": "b", "children": {"W32": {"task_hash": "t"}}}
        self.assertEqual(producer_extracts(proposal, state, None, "env"), [])

    def test_brief_directs_the_mathematics_to_the_proof_fields(self):
        text = "\n".join(_no_op_contract(True))
        self.assertIn("`lean_proofs`", text)
        self.assertIn("never in a file operation", text)

    def test_no_operation_means_the_source_tree_is_untouched(self):
        self.assertEqual(NO_OP.get("operations"), None)
        self.assertNotIn("operations", NO_OP)


if __name__ == "__main__":
    unittest.main()
