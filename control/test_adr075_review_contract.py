"""ADR-075: relational rules are structural; sanitized answers of real attempts are regressions."""
import json
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import jsonschema

from article_loop import inference as I
from article_loop.amkl.evidence import SCOPE_PREFIX, scope_decisions
from article_loop.schema_contract import describe_schema

REPOSITORY = Path(__file__).resolve().parents[1]
EXTRACTS = ["a" * 64, "b" * 64]
CLAIMS = ["clm-0123456789abcdef01234567"]
VIEW = {"claims": CLAIMS, "extracts": [{"id": item} for item in EXTRACTS]}
# Shapes observed in the real attempts (identifiers replaced).
W11_D3A6 = {"dependencies": ["S20"]}                         # a department is not a proposal id
W21_D3A6 = {"evidence_locators": ["blackboard:clm-x", "readonly:amkl:digest:view"]}  # prose, no decision
W22_28C7 = {"evidence_locators": ["readonly:amkl:digest:view#extract=" + "a" * 64 + ":approved"]}


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="adr075-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        shutil.copytree(REPOSITORY / "config", self.root / "config")
        (self.root / "config/amkl.json").write_text("{}", encoding="utf-8")
        (self.root / "config/math-evidence-policy.json").write_text("{}", encoding="utf-8")
        for name, value in (("_review_view", lambda root, role, run, cycle:
                             VIEW if role in {"W21", "W22"} and run else None),
                            ("_run_claims", lambda root, run: CLAIMS if run else [])):
            patcher = patch.object(I, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def schema(self, role):
        return I.agent_proposal_model_schema(self.root, role, "run", 0)

    def sent(self, role):
        return I.project_schema(self.schema(role), "json_schema_subset_v1")

    def test_dependencies_are_not_offered_and_are_filled_empty(self):
        for role in ("W11", "W21", "W22", "W31", "W32", "W33", "W41", "W51"):
            self.assertNotIn("dependencies", self.sent(role)["properties"], role)
            self.assertEqual(I.protocol_owned(self.root, role, "run", 0)["dependencies"], [])
        self.assertNotEqual(W11_D3A6["dependencies"], I.protocol_owned(self.root, "W11")["dependencies"])

    def test_only_w22_raises_the_verification_request(self):
        for role in ("W11", "W21", "W31", "W33", "W51"):
            self.assertEqual(I.protocol_owned(self.root, role, "run", 0)["requested_validations"], [])
        owned = I.protocol_owned(self.root, "W22", "run", 0)
        self.assertEqual(owned["requested_validations"], ["correctness_math"])
        self.assertEqual(owned["affected_claims"], CLAIMS)

    def test_protocol_owned_claims_reject_noncanonical_values(self):
        request = SimpleNamespace(requested_output_schema="agent-proposal.schema.json",
                                  role_id="W21", run_id="run", cycle_id=0)
        invalid = (None, 1, CLAIMS[0], {CLAIMS[0]: True}, [CLAIMS], [{"claim": CLAIMS[0]}],
                   [""], CLAIMS * 2, ["clm-unregistered"])
        for claims in invalid:
            with self.subTest(claims=claims), self.assertRaisesRegex(I.InferenceOutputError, "affected_claims|unknown claim"):
                I.compose_agent_proposal(self.root, request, {"affected_claims": claims})

    def test_each_eligible_extract_requires_an_explicit_verdict_in_the_sent_schema(self):
        for role in ("W21", "W22"):
            field = self.sent(role)["properties"]["scope_reviews"]
            self.assertEqual(field["required"], EXTRACTS)
            self.assertFalse(field["additionalProperties"])
            self.assertEqual(field["properties"][EXTRACTS[0]]["properties"]["verdict"]["enum"],
                             ["approve", "reject", "abstain"])
            self.assertIn("scope_reviews", self.sent(role)["required"])
            self.assertTrue(describe_schema(self.schema(role)))
        self.assertNotIn("scope_reviews", self.sent("W31")["properties"])

    def test_missing_or_unknown_extract_is_refused_and_nothing_forces_approval(self):
        validator = jsonschema.Draft202012Validator(self.schema("W21")["properties"]["scope_reviews"])
        answer = {item: {"verdict": "abstain", "reason": "cannot judge"} for item in EXTRACTS}
        validator.validate(answer)
        for bad in ({EXTRACTS[0]: answer[EXTRACTS[0]]}, {**answer, "c" * 64: answer[EXTRACTS[0]]}, {}):
            with self.assertRaises(jsonschema.ValidationError):
                validator.validate(bad)

    def test_producer_claims_are_limited_to_the_run_claims(self):
        self.assertEqual(self.sent("W31")["properties"]["affected_claims"]["items"]["enum"], CLAIMS)
        self.assertIn("lean_proofs", self.sent("W31")["properties"])

    def test_verdicts_map_to_decisions_and_abstention_or_prose_decide_nothing(self):
        typed = {"evidence_locators": [], "scope_reviews": {
            EXTRACTS[0]: {"verdict": "reject", "reason": "x"}, EXTRACTS[1]: {"verdict": "abstain", "reason": "y"}}}
        self.assertEqual(scope_decisions(typed), {EXTRACTS[0]: False})
        self.assertEqual(scope_decisions(W21_D3A6), {})
        self.assertEqual(scope_decisions(W22_28C7), {})
        # the typed field overrides an inline approval of the same answer
        inline = SCOPE_PREFIX + json.dumps({"extract": EXTRACTS[0], "approved": True})
        self.assertEqual(scope_decisions({**typed, "evidence_locators": [inline]}), {EXTRACTS[0]: False})

    def test_outside_the_scientific_profile_nothing_changes(self):
        (self.root / "config/math-evidence-policy.json").unlink()
        schema = self.schema("W22")
        self.assertEqual(I.protocol_owned(self.root, "W22", "run", 0), {})
        self.assertIn("dependencies", schema["properties"])
        self.assertNotIn("scope_reviews", schema["properties"])


if __name__ == "__main__":
    unittest.main()
