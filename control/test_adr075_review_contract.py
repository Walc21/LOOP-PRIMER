"""ADR-075: relational rules are structural; sanitized answers of real attempts are regressions."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import jsonschema

from article_loop import inference as I
from article_loop.amkl.evidence import (
    SCOPE_PREFIX, bind_extract, make_review, producer_extracts, scope_decisions,
)
from article_loop.amkl.operational import cycle_reviews
from article_loop.amkl.verification import AMKLError, canonical, identity
from article_loop.schema_contract import describe_schema

from control.test_m1251_dual_execution import proposal

REPOSITORY = Path(__file__).resolve().parents[1]
EXTRACTS = ["a" * 64, "b" * 64]
CLAIMS = ["clm-0123456789abcdef01234567"]
VIEW = {"claims": CLAIMS, "extracts": [{"id": item} for item in EXTRACTS]}
WORKERS = tuple(f"W{department}{worker}" for department in range(1, 6) for worker in range(1, 4))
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
        for role in WORKERS:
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

    def test_model_content_composes_amkl_proofs_and_scope_reviews(self):
        proof = {"name": "AMKL.Fixture", "statement": "True", "proof": "True.intro",
                 "claim": CLAIMS[0], "locator": "page:1", "dependencies": []}
        reviews = {extract: {"verdict": "abstain", "reason": "fixture"} for extract in EXTRACTS}
        for role, extra in (
            ("W31", {"affected_claims": CLAIMS, "lean_proofs": [proof]}),
            ("W21", {"scope_reviews": reviews}),
            ("W22", {"scope_reviews": reviews}),
        ):
            with self.subTest(role=role):
                request = I.InferenceRequest(
                    "run", 0, f"run-{role}-c0000", role, f"S{role[1]}0", "RUN",
                    I.sha256(b"fixture"), "test", "c" * 64, "agent-proposal.schema.json",
                    ("language", "structured_output"), 20, 100, 0, False, False,
                    None, None, "fixture",
                )
                fields = self.schema(role)["properties"]
                payload = {key: value for key, value in proposal(role).items() if key in fields}
                payload["patch_or_operations"] = {"kind": "no_op", "justification": "No manuscript changes."}
                payload.update(extra)
                text = f"```json\n{json.dumps(payload)}\n```"
                document, reason = I.InferenceRuntime._validated_document(
                    SimpleNamespace(root=self.root), request, text,
                )
                self.assertIsNone(reason)
                self.assertEqual(document["role_id"], role)
                self.assertEqual(document["dependencies"], [])
                self.assertEqual(document["requested_validations"], ["correctness_math"] if role == "W22" else [])
                for key, value in extra.items():
                    self.assertEqual(document[key], value)

    def test_verdicts_map_to_decisions_and_abstention_or_prose_decide_nothing(self):
        typed = {"evidence_locators": [], "scope_reviews": {
            EXTRACTS[0]: {"verdict": "reject", "reason": "x"}, EXTRACTS[1]: {"verdict": "abstain", "reason": "y"}}}
        self.assertEqual(scope_decisions(typed, root=self.root), {EXTRACTS[0]: False})
        self.assertEqual(scope_decisions(W21_D3A6, root=self.root), {})
        self.assertEqual(scope_decisions(W22_28C7, root=self.root), {})
        inline = SCOPE_PREFIX + json.dumps({"extract": EXTRACTS[0], "approved": True})
        self.assertEqual(scope_decisions({"evidence_locators": [inline]}, root=self.root),
                         {EXTRACTS[0]: True})
        self.assertEqual(scope_decisions({**typed, "evidence_locators": [inline]}, root=self.root),
                         {EXTRACTS[0]: False})
        empty = {"evidence_locators": [inline], "scope_reviews": {}}
        self.assertEqual(scope_decisions(empty, root=self.root), {})

    def test_invalid_scope_reviews_cannot_fall_back_to_legacy_approval(self):
        extract = EXTRACTS[0]
        inline = SCOPE_PREFIX + json.dumps({"extract": extract, "approved": True})
        invalid_reviews = (
            None, [], {extract: {}}, {extract: {"verdict": "unknown", "reason": "fixture"}},
            {extract: {"verdict": "approve", "reason": ""}},
            {"invalid-id": {"verdict": "approve", "reason": "fixture"}},
        )
        for reviews in invalid_reviews:
            with self.subTest(reviews=reviews), self.assertRaisesRegex(AMKLError, "invalid structured scope"):
                scope_decisions({"evidence_locators": [inline], "scope_reviews": reviews}, root=self.root)

    def test_structured_review_ignores_invalid_inline_locator_and_binds_frozen_receipts(self):
        run, cycle, base_hash, environment = "run", 0, "c" * 64, "d" * 64
        claim = CLAIMS[0]
        reviewers = ("W21", "W22")
        tasks = {"W21": "1" * 64, "W22": "2" * 64, "W31": "3" * 64}
        state = {
            "run_id": run, "cycle_id": cycle, "base_hash": base_hash,
            "children": {role: {"task_hash": task} for role, task in tasks.items()},
            "receipts": {role: {"sender_role": role} for role in (*tasks, "S20")},
        }
        producer = {
            **proposal("W31", base_hash=base_hash), "affected_claims": [claim],
            "lean_proofs": [{
                "name": "AMKL.Fixture", "statement": "True", "proof": "True.intro",
                "claim": claim, "locator": "page:1", "dependencies": [],
            }],
        }
        (extract,) = producer_extracts(producer, state, None, environment)
        review = make_review(extract, True)
        extract_id = identity(extract)
        review_locator = "amkl:review:" + identity(review)
        documents = {"W31": producer, "S20": {
            "schema_version": "1.1.0", "packet_id": "s20", "department_id": "S20",
            "run_id": run, "cycle_id": cycle, "base_hash": base_hash, "status": "complete",
            "proposal_ids": ["p-W21", "p-W22"], "specialist_task_ids": [tasks[r] for r in reviewers],
            "dependency_reviews": [], "evidence_locators": [review_locator],
            "no_change_justification": None, "created_at": "2026-01-01T00:00:00Z",
        }}
        for role in reviewers:
            documents[role] = {
                **proposal(role, base_hash=base_hash), "affected_claims": [claim],
                "evidence_locators": [SCOPE_PREFIX + "invalid JSON"],
                "scope_reviews": {extract_id: {"verdict": "approve", "reason": "fixture"}},
            }
        orchestrator = Mock(root=self.root, **{"_run.return_value": run, "_state.return_value": state})
        orchestrator._frozen_receipt.side_effect = lambda _, receipt: canonical(documents[receipt["sender_role"]])
        binding = dict(run_id=run, cycle_id=cycle, base_root=None, environment=environment,
                       extract=extract, review=review)

        plan = {"input_root": None, "environment": environment}
        self.assertEqual(cycle_reviews(orchestrator, state, plan), [(extract, review)])
        candidate = bind_extract(orchestrator, **binding)
        self.assertEqual(candidate.origin["extract"], extract_id)
        self.assertEqual(candidate.origin["proposal_receipt"], sha256(canonical(producer)).hexdigest())
        self.assertEqual(candidate.review["reviewers"], {
            role: sha256(canonical(documents[role])).hexdigest() for role in (*reviewers, "S20")
        })

        documents["W21"]["evidence_locators"] = [review_locator]
        documents["W21"]["scope_reviews"][extract_id]["verdict"] = "reject"
        self.assertEqual(cycle_reviews(orchestrator, state, plan), [])
        with self.assertRaisesRegex(AMKLError, "scope review does not cover"):
            bind_extract(orchestrator, **binding)
        del documents["W21"]["scope_reviews"]
        self.assertTrue(bind_extract(orchestrator, **binding).review["approved"])

    def test_routed_workers_cannot_put_s20_in_dependencies_outside_scientific_profile(self):
        (self.root / "config/math-evidence-policy.json").unlink()
        for role in WORKERS:
            with self.subTest(role=role):
                schema = self.schema(role)
                self.assertEqual(I.protocol_owned(self.root, role, "run", 0), {"dependencies": []})
                self.assertNotIn("dependencies", self.sent(role)["properties"])
                self.assertNotIn("dependencies", schema["required"])
                self.assertNotIn("scope_reviews", schema["properties"])

        request = I.InferenceRequest(
            "run", 0, "run-W11-c0000", "W11", "S10", "RUN",
            I.sha256(b"fixture"), "test", "c" * 64, "agent-proposal.schema.json",
            ("language", "structured_output"), 20, 100, 0, False, False,
            None, None, "fixture",
        )
        payload = {key: proposal("W11")[key] for key in self.schema("W11")["properties"]}
        payload["risk"]["technical_effect_possible"] = True
        document = I.compose_agent_proposal(self.root, request, payload)
        self.assertEqual(document["dependencies"], [])
        self.assertTrue(document["risk"]["technical_effect_possible"])
        with self.assertRaisesRegex(I.InferenceOutputError, "protocol-owned field"):
            I.compose_agent_proposal(self.root, request, {**payload, **W11_D3A6})


if __name__ == "__main__":
    unittest.main()
