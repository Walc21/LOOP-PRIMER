"""ADR-071: the compiled prompt no longer repeats the schema the transport already enforces."""
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from article_loop.execution import DualExecutionController
from article_loop.inference import load_requested_output_schema

REPOSITORY = Path(__file__).resolve().parents[1]
MARKER = DualExecutionController._SCHEMA_MARKER


def _controller():
    return SimpleNamespace(root=REPOSITORY, _SCHEMA_MARKER=MARKER,
                           _SCHEMA_NOTE=DualExecutionController._SCHEMA_NOTE)


def _canonical():
    return json.dumps(load_requested_output_schema(REPOSITORY, "agent-proposal.schema.json"),
                      ensure_ascii=False, sort_keys=True, separators=(",", ":"))


class EmbeddedSchemaTests(unittest.TestCase):
    head = "# Papel\nconteúdo do papel\n\n# Contexto do ciclo\n{\"run_id\":\"r\"}"

    def strip(self, prompt):
        return DualExecutionController._without_embedded_schema(_controller(), prompt)

    def test_exact_envelope_is_replaced_by_a_note_and_everything_before_it_is_kept(self):
        prompt = self.head + MARKER + _canonical() + "\n"
        stripped = self.strip(prompt)
        self.assertTrue(stripped.startswith(self.head + MARKER))
        self.assertTrue(stripped.endswith(DualExecutionController._SCHEMA_NOTE))
        self.assertNotIn('"additionalProperties"', stripped)
        self.assertGreater(len(prompt.encode()) - len(stripped.encode()), 3_000)

    def test_any_other_tail_is_left_untouched(self):
        altered = self.head + MARKER + _canonical().replace("AgentProposal", "Other") + "\n"
        self.assertEqual(self.strip(altered), altered)
        self.assertEqual(self.strip(self.head), self.head)
        extra = self.head + MARKER + _canonical() + "\nmais texto\n"
        self.assertEqual(self.strip(extra), extra)

    def test_is_idempotent(self):
        once = self.strip(self.head + MARKER + _canonical() + "\n")
        self.assertEqual(self.strip(once), once)

    def test_the_payload_schema_the_model_follows_is_not_the_removed_block(self):
        # The removed block is the full envelope (protocol fields the model must not emit);
        # the payload schema sent as response_format is a different, smaller document.
        from article_loop.inference import agent_proposal_model_schema
        payload = agent_proposal_model_schema(REPOSITORY, "W31")
        self.assertNotIn("proposal_id", payload["properties"])
        self.assertLess(len(json.dumps(payload, sort_keys=True, separators=(",", ":"))), len(_canonical()))


class InputAllowanceTests(unittest.TestCase):
    """49.152 bytes of input, reservations recomputed, output limits and context preserved."""

    def setUp(self):
        import yaml
        self.path = REPOSITORY / "docs/examples/amkl-inference-omniroute-luna-exploratory.yaml"
        self.document = yaml.safe_load(self.path.read_bytes())

    def test_allowance_reservations_and_model_capacity_are_consistent(self):
        from scripts import local_loopback_full_cycle as runner
        from article_loop.inference import ModelRegistry
        routing, scope = runner._load_inference_selection(self.path)
        registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
        self.assertEqual(registry.generation["max_input_tokens"], 49_152)
        limits = {"per_role_tokens": 390_912, "per_department_tokens": 1_858_560,
                  "per_model_tokens": 5_143_680, "per_cycle_tokens": 2_538_688,
                  "total_tokens": 7_616_064, "max_calls": 66, "max_wall_time_seconds": 23_400}
        self.assertEqual({k: scope["generation_budget"][k] for k in
                          ("per_role_tokens", "per_department_tokens", "per_model_tokens", "per_cycle_tokens")},
                         {k: v for k, v in limits.items() if k.startswith("per_")})
        schedule = runner._generation_schedule(registry, scope, {"max_cycles": 3}, limits)
        self.assertEqual((schedule["calls"], schedule["tokens"]), (66, 7_616_064))
        for role, target_id in scope["roles"].items():
            target = registry.target(target_id)
            output = registry.output_limit(runner.AMKL_REVIEW_ROLES.get(role, role), target)
            self.assertLessEqual(49_152 + output, target.context_limit)

    def test_output_limits_financial_ceiling_and_schedule_are_unchanged(self):
        self.assertEqual(self.document["max_run_cost_microunits"], 10_000_000)
        self.assertEqual(self.document["generation"]["max_output_tokens"], 50_000)
        outputs = self.document["generation"]["role_max_output_tokens"]
        self.assertEqual((outputs["W31"], outputs["W11"], outputs["juror-math"], outputs["meta-reviewer"]),
                         (32_000, 12_000, 24_000, 24_000))
        limits = self.document["operational_limits"]
        self.assertEqual((limits["max_calls"], limits["max_wall_seconds"], limits["max_concurrency"],
                          limits["max_retries"]), (66, 23_400, 1, 0))
        self.assertEqual({t["timeout_seconds"] for t in self.document["targets"].values()}, {360, 240})


class CodeIdentityTests(unittest.TestCase):
    def test_plan_binds_the_executed_code_and_preflight_refuses_a_divergence(self):
        from unittest import mock
        from scripts import local_loopback_full_cycle as runner
        first = runner._implementation_sha256()
        self.assertRegex(first, "^[a-f0-9]{64}$")
        self.assertEqual(first, runner._implementation_sha256())
        plan = {"authorization_reference": "human-authorized:attempt-x",
                "implementation_sha256": "0" * 64}
        with (mock.patch.object(runner, "_attempt_dir", return_value=Path("/nonexistent")),
              mock.patch.object(runner, "_read_plan", return_value=plan),
              mock.patch.object(runner, "_require_no_stop"),
              mock.patch.object(runner, "_amkl_settings")):
            with self.assertRaisesRegex(runner.LocalCycleError, "executed code differs"):
                runner.preflight("attempt-x")


if __name__ == "__main__":
    unittest.main()
