"""ADR-073: under AMKL the editorial workers can only answer `no_op`; proof authors keep their fields."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import jsonschema

from article_loop.inference import _NO_OP_ONLY_ROLES, agent_proposal_model_schema
from article_loop.scientific_brief import _no_op_only, _no_op_contract

REPOSITORY = Path(__file__).resolve().parents[1]
EDITORIAL = ("W11", "W21", "W22", "W41", "W51")
OPERATIONS = {"kind": "operations", "operations": [{"op": "annotate", "target": "latex-source/paper.tex", "value": "x"}]}
NO_OP = {"kind": "no_op", "justification": "No change to the manuscript is proposed."}


def _payload(schema, patch):
    value = {"scope": ["s"], "evidence_locators": ["e"], "patch_or_operations": patch, "affected_claims": [], "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
             "confidence": 1}
    if "lean_proofs" in schema["properties"]:
        value["lean_proofs"] = []
    return value


class RestrictionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="adr073-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(REPOSITORY / "config", self.root / "config")
        (self.root / "config/amkl.json").write_text("{}", encoding="utf-8")
        (self.root / "config/math-evidence-policy.json").write_text("{}", encoding="utf-8")

    def schema(self, role):
        return agent_proposal_model_schema(self.root, role)

    def test_editorial_roles_accept_only_no_op(self):
        for role in EDITORIAL:
            schema = self.schema(role)
            jsonschema.Draft202012Validator(schema).validate(_payload(schema, NO_OP))
            with self.assertRaises(jsonschema.ValidationError, msg=role):
                jsonschema.Draft202012Validator(schema).validate(_payload(schema, OPERATIONS))
            self.assertTrue(_no_op_only(self.root, role))

    def test_proof_authors_keep_lean_proofs(self):
        for role in ("W31", "W32", "W33"):
            self.assertIn("lean_proofs", self.schema(role)["properties"])

    def test_outside_amkl_nothing_changes(self):
        (self.root / "config/amkl.json").unlink()
        for role in EDITORIAL:
            self.assertIn("oneOf", self.schema(role)["properties"]["patch_or_operations"])

    def test_synthetic_rehearsal_without_math_policy_is_unchanged(self):
        (self.root / "config/math-evidence-policy.json").unlink()
        self.assertIn("oneOf", self.schema("W41")["properties"]["patch_or_operations"])

    def test_limits_and_other_fields_are_untouched(self):
        restricted, free = self.schema("W41"), self.schema("W32")
        for field in ("evidence_locators", "scope", "risk", "affected_claims"):
            self.assertEqual(restricted["properties"][field], free["properties"][field])

    def test_brief_tells_editorial_roles_their_only_answer(self):
        text = "\n".join(_no_op_contract())
        self.assertIn("`no_op`", text)
        from article_loop.claim_source import CERTIFICATION_BINDING
        self.assertIn(" ".join(CERTIFICATION_BINDING), text)


if __name__ == "__main__":
    unittest.main()
