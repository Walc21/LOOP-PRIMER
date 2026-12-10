"""Offline reproductions of the harness-model contract failures (ADRs 056-061)."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))

import jsonschema
import yaml

from article_loop.amkl.evidence import EXTRACT_PREFIX, no_review_proposal, producer_extracts, scope_decisions
from article_loop.synthesis import M7Pipeline
from article_loop.amkl.verification import AMKLError, identity
from article_loop.inference import (
    InferenceConfigError, InferenceIntegrityError, ModelRegistry, agent_proposal_payload_schema,
    degenerate_repetition, load_requested_output_schema, project_schema,
)
from article_loop.inference_providers import amkl_inference_policy
from article_loop.routed_evaluation import META_PROMPT_VERSION, judgment_payload_schema

# Keywords the remote provider refused or that were never accepted by it.
REFUSED = {"oneOf", "uniqueItems", "const", "minLength", "minItems", "minimum", "maximum", "allOf", "if"}


def keywords(schema):
    found = set()
    if isinstance(schema, dict):
        for key, value in schema.items():
            found.add(key)
            if key == "properties":
                for item in value.values():
                    found |= keywords(item)
            elif key != "enum":
                found |= keywords(value)
    elif isinstance(schema, list):
        for item in schema:
            found |= keywords(item)
    return found


def payload():
    return {
        "scope": ["s"], "evidence_locators": ["loc"],
        "patch_or_operations": {"kind": "operations", "operations": [
            {"op": "annotate", "target": "t", "value": "v"}]},
        "affected_claims": [], "dependencies": [],
        "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
        "confidence": 0.5, "requested_validations": [],
    }


def example(name):
    return yaml.safe_load((ROOT / "docs/examples" / f"amkl-inference-{name}.yaml").read_bytes())


class SchemaProjectionTests(TestCase):
    def setUp(self):
        self.official = agent_proposal_payload_schema(
            load_requested_output_schema(ROOT, "agent-proposal.schema.json"))

    def test_projection_removes_refused_constructs_deterministically(self):
        schemas = [self.official]
        for name in ("jury-verdict.schema.json", "meta-verdict.schema.json"):
            canonical = load_requested_output_schema(ROOT, name)
            schemas.append(judgment_payload_schema(canonical))
        schemas.append(judgment_payload_schema(canonical, prompt_version=META_PROMPT_VERSION))
        for schema in schemas:
            before = deepcopy(schema)
            projected = project_schema(schema, "json_schema_subset_v1")
            self.assertEqual(projected, project_schema(schema, "json_schema_subset_v1"))
            self.assertEqual(schema, before)
            self.assertFalse(keywords(projected) & REFUSED)
            jsonschema.Draft202012Validator.check_schema(projected)
        self.assertEqual(project_schema(self.official, "json_schema_full"), self.official)

    def test_official_schema_still_rejects_what_the_projection_accepts(self):
        projected = jsonschema.Draft202012Validator(project_schema(self.official, "json_schema_subset_v1"))
        official = jsonschema.Draft202012Validator(self.official)
        self.assertTrue(official.is_valid(payload()) and projected.is_valid(payload()))
        duplicate = {**payload(), "evidence_locators": ["loc", "loc"]}
        mixed = {**payload(), "patch_or_operations": {"kind": "unified_diff", "operations": []}}
        for invalid in (duplicate, {**payload(), "scope": []}, {**payload(), "confidence": 2}):
            self.assertTrue(projected.is_valid(invalid))
            self.assertFalse(official.is_valid(invalid))
        self.assertFalse(official.is_valid(mixed))

    def test_unknown_construct_or_dialect_fails_before_dispatch(self):
        for schema in ({"type": "array", "prefixItems": []}, {"not": {"type": "string"}}):
            with self.assertRaises(InferenceIntegrityError):
                project_schema(schema, "json_schema_subset_v1")
        with self.assertRaises(InferenceIntegrityError):
            project_schema(self.official, "other")

    def test_remote_targets_declare_a_dialect_and_local_policies_are_unchanged(self):
        undeclared = example("remote")
        del undeclared["targets"]["producer"]["schema_dialect"]
        with self.assertRaisesRegex(InferenceConfigError, "dialect"):
            amkl_inference_policy(undeclared)
        local, scope = amkl_inference_policy(example("local"))
        registry = ModelRegistry(local, privacy_mode=scope["privacy"])
        self.assertTrue(all("schema_dialect" not in item.public() for item in registry.targets.values()))
        wrong = example("local")
        wrong["targets"]["producer"]["schema_dialect"] = "json_schema_subset_v1"
        with self.assertRaises(InferenceConfigError):
            amkl_inference_policy(wrong)


class LeanProofFieldTests(TestCase):
    WIRE = {"claim": "c1", "locator": "page:1", "name": "AMKL.Q", "statement": "True",
            "proof": "True.intro", "dependencies": []}
    STATE = {"run_id": "r", "cycle_id": 0, "base_hash": "a" * 64, "children": {"W31": {"task_hash": "b" * 64}}}

    def extracts(self, *, inline, field):
        document = {"role_id": "W31", "affected_claims": ["c1"], "evidence_locators": ["page:1"]}
        if inline:
            document["evidence_locators"].append(EXTRACT_PREFIX + json.dumps(self.WIRE))
        if field is not None:
            document["lean_proofs"] = field
        return producer_extracts(document, self.STATE, None, "e" * 64)

    def test_both_encodings_yield_one_identical_extract(self):
        old, new = self.extracts(inline=True, field=None), self.extracts(inline=False, field=[self.WIRE])
        self.assertEqual(identity(old[0]), identity(new[0]))
        self.assertEqual(self.extracts(inline=True, field=[self.WIRE]), new)
        self.assertEqual(self.extracts(inline=False, field=[]), [])
        with self.assertRaises(AMKLError):
            self.extracts(inline=False, field=[{**self.WIRE, "claim": "other"}])

    def test_only_amkl_producers_are_asked_for_the_field(self):
        canonical = load_requested_output_schema(ROOT, "agent-proposal.schema.json")
        self.assertNotIn("lean_proofs", canonical["required"])
        self.assertNotIn("lean_proofs", agent_proposal_payload_schema(canonical)["properties"])
        producer = agent_proposal_payload_schema(canonical, lean_proofs=True)
        self.assertIn("lean_proofs", producer["required"])
        validator = jsonschema.Draft202012Validator(producer)
        self.assertTrue(validator.is_valid({**payload(), "lean_proofs": [self.WIRE]}))
        self.assertTrue(validator.is_valid({**payload(), "lean_proofs": []}))
        self.assertFalse(validator.is_valid({**payload(), "lean_proofs": [{**self.WIRE, "name": "Q"}]}))
        self.assertFalse(validator.is_valid(payload()))
        historical = deepcopy(canonical)
        del historical["properties"]["lean_proofs"]
        self.assertEqual(agent_proposal_payload_schema(historical), agent_proposal_payload_schema(canonical))


class NoObjectReviewTests(TestCase):
    def test_no_op_is_valid_changes_nothing_and_approves_nothing(self):
        canonical = load_requested_output_schema(ROOT, "agent-proposal.schema.json")
        document = no_review_proposal("W22", 0, "a" * 64, "p1")
        jsonschema.Draft202012Validator(canonical).validate(document)
        self.assertEqual(document, no_review_proposal("W22", 0, "a" * 64, "p1"))
        self.assertEqual(scope_decisions(document, root=ROOT), {})
        with TemporaryDirectory() as stage:
            M7Pipeline._apply(None, Path(stage), [document])
            self.assertEqual(list(Path(stage).iterdir()), [])
        for change in ({"kind": "no_op"}, {"kind": "no_op", "justification": "short"},
                       {"kind": "no_op", "justification": "long enough text", "operations": []}):
            invalid = {**document, "patch_or_operations": change}
            self.assertFalse(jsonschema.Draft202012Validator(canonical).is_valid(invalid))
        projected = project_schema(agent_proposal_payload_schema(canonical), "json_schema_subset_v1")
        self.assertEqual(len(projected["properties"]["patch_or_operations"]["anyOf"]), 3)

    def test_ineligible_extract_is_recorded_not_reviewed(self):
        wire = LeanProofFieldTests.WIRE
        document = {"role_id": "W31", "affected_claims": ["c1"], "evidence_locators": ["page:1"],
                    "lean_proofs": [wire, {**wire, "claim": "outside"}]}
        rejected = []
        material = producer_extracts(document, LeanProofFieldTests.STATE, None, "e" * 64, rejected)
        self.assertEqual([item["claim"] for item in material], ["c1"])
        self.assertEqual([item["role"] for item in rejected], ["W31"])


class GenerationBoundTests(TestCase):
    def test_observed_loops_are_detected_and_ordinary_repetition_passes(self):
        self.assertTrue(degenerate_repetition("simp [Nat.pow_two" + ", mul_add, mul_comm" * 80))
        block = "      &= a^2 + 2ab + b^2 \\\\\n     \\end{align*}\n\n     \\begin{align*}\n"
        self.assertTrue(degenerate_repetition(block * 40))
        table = "".join(f"{n} & {n * n} \\\\\n" for n in range(200))
        proof = "by\n  intro n\n  " + "rw [Nat.add_comm]\n  " * 8 + "omega"
        for legitimate in (table, proof, "-" * 2000, " " * 2000, "\\hline\n" * 11):
            self.assertFalse(degenerate_repetition(legitimate))

    def test_official_schema_bounds_arrays_strings_and_duplicates(self):
        canonical = load_requested_output_schema(ROOT, "agent-proposal.schema.json")
        official = jsonschema.Draft202012Validator(agent_proposal_payload_schema(canonical))
        operation = {"op": "add", "target": "t", "value": "v"}
        for change in ({"affected_claims": [str(n) for n in range(65)]},
                       {"patch_or_operations": {"kind": "operations", "operations": [operation, operation]}}):
            self.assertFalse(official.is_valid({**payload(), **change}))
        self.assertTrue(official.is_valid(payload()))
        # Large bounds stay out of the generation schema and apply on composition.
        self.assertTrue(official.is_valid({**payload(), "scope": ["x" * 2049]}))
        self.assertFalse(jsonschema.Draft202012Validator(canonical["properties"]["scope"]).is_valid(["x" * 2049]))
        self.assertNotIn('"maxLength": 200000', json.dumps(official.schema))


def free_remote():
    document = example("remote")
    for target in document["targets"].values():
        target["pricing"] = {"currency": "USD", "input_microunits_per_million": 0,
                             "output_microunits_per_million": 0}
    document["max_run_cost_microunits"] = 0
    return document


class ExplicitRemoteRouteTests(TestCase):
    def registry(self, document):
        policy, scope = amkl_inference_policy(document)
        return ModelRegistry(policy, privacy_mode=scope["privacy"]), policy

    def test_free_routes_need_zero_prices_and_no_budget_fiction(self):
        registry, policy = self.registry(free_remote())
        self.assertFalse(policy["allow_paid"])
        for target in registry.targets.values():
            self.assertFalse(target.paid or target.local)
            self.assertEqual(target.pricing.ceiling(target.context_limit, target.max_output_tokens), 0)
        for broken in ({"max_run_cost_microunits": 1}, {}):
            document = {**free_remote(), **broken}
            if not broken:
                del document["targets"]["producer"]["pricing"]
            with self.assertRaises(InferenceConfigError):
                amkl_inference_policy(document)

    def test_data_policy_and_validity_are_declared_per_target(self):
        for field, value in (("data_policy", None), ("data_policy", "anything"), ("valid_until", "soon")):
            document = example("remote")
            if value is None:
                del document["targets"]["producer"][field]
            else:
                document["targets"]["producer"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(InferenceConfigError):
                amkl_inference_policy(document)
        document = example("remote")
        document["targets"]["producer"].update(data_policy="allow", valid_until="2027-01-31")
        registry, _ = self.registry(document)
        public = next(item.public() for key, item in registry.targets.items() if key == "producer")
        self.assertEqual((public["data_policy"], public["valid_until"]), ("allow", "2027-01-31"))
