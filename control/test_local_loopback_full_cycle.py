"""Offline acceptance tests for the restricted local full-cycle entry point."""
from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile


REPOSITORY = Path(__file__).resolve().parents[1]
SCRIPT = REPOSITORY / "scripts" / "local_loopback_full_cycle.py"
SPEC = importlib.util.spec_from_file_location("local_loopback_full_cycle", SCRIPT)
assert SPEC and SPEC.loader
runner = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = runner
SPEC.loader.exec_module(runner)

from article_loop.state_machine import State  # noqa: E402


class LocalLoopbackEntryTests(unittest.TestCase):
    def test_synthetic_article_source_matches_verifier_contract(self):
        from scripts.synthetic_article import BASE_SOURCE

        path = REPOSITORY / "control/fixtures/artigo-sintetico.tex"
        self.assertEqual(path.read_text(encoding="utf-8"), BASE_SOURCE)

    def test_synthetic_cycle_reaches_audited_completion_with_bounded_context(self):
        self._exercise_synthetic_cycle()

    def test_prejury_returns_wait_for_clarification_and_reach_unchanged_jury(self):
        self._exercise_synthetic_cycle(with_returns=True)

    def _exercise_synthetic_cycle(self, *, with_returns=False):
        from article_loop.inference import InferenceResult
        from article_loop.technical_review import request_view
        from control.m13_fixture import remove_fixture, synthetic_pdf
        from control.test_m131_routed_evaluation import JudgmentBackend

        (self.root / "input/inbox/artigo.pdf").write_bytes(synthetic_pdf())
        with ZipFile(self.root / "input/inbox/source.zip", "x") as archive:
            archive.writestr("paper.tex", runner.BASE_SOURCE)
        with patch.object(runner, "MAX_CALLS", 15 if with_returns else runner.MAX_CALLS):
            plan = self.prepare(context_recovery=True)
        attempt = self.root / runner.RUNTIME_RELATIVE / plan["attempt_id"]
        self.addCleanup(remove_fixture, attempt)
        jury = JudgmentBackend()
        roles = []
        return_reason = "The notation for the two sides is ambiguous."
        operator_reply = "Use the conventional notation from page one."
        technical_reply = "The note changes the presentation only."
        registry = runner.ModelRegistry.from_project(attempt)
        from article_loop.inference import ModelRouter
        router = ModelRouter(registry)

        def complete(request, target):
            from dataclasses import replace
            route = router.route(replace(request, estimate_tokens=20_000))
            expected_variant = "juror-32k" if request.actor_kind == "evaluator" else "producer-32k"
            self.assertEqual(route.target_id, expected_variant)
            if request.actor_kind == "evaluator":
                self.assertEqual(request.max_output_tokens, target.max_output_tokens)
                self.assertEqual(request.max_output_tokens, 4096)
                self.assertEqual(target.target_id, "juror")
                self.assertNotIn("input_return", request.prompt)
                self.assertNotIn(technical_reply, request.prompt)
                return jury.complete(request, target)
            role = request.role_id
            if with_returns and role in {"W11", "W51"} and role in roles:
                # Clarifications can exceed the primary model's context and use the frozen fallback.
                self.assertIn(target.target_id, {"producer", "producer-32k"})
            else:
                self.assertEqual(target.target_id, "producer")
            roles.append(role)
            self.assertNotIn("/snapshot.json", request.prompt)
            self.assertIn("latex-source/paper.tex", request.prompt)
            claim_id, = runner.Blackboard(attempt).claims(request.run_id)
            operation = {"op": "add", "target": f"evidence/{role.lower()}.txt", "value": "Proof reviewed.\n"}
            if role == "W11":
                operation = {"op": "replace", "target": "latex-source/paper.tex",
                             "value": runner.REVISED_SOURCE.removesuffix("\n")}
            payload = {
                "scope": [f"role:{role}"], "evidence_locators": ["page:1"],
                "patch_or_operations": {"kind": "operations", "operations": [operation]},
                "affected_claims": [claim_id] if role == "W22" else [], "dependencies": [],
                "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else [],
            }
            if with_returns and role == "W11":
                if roles.count("W11") == 1:
                    payload["input_return"] = {"reason": return_reason, "question": "Which notation is intended?"}
                    payload["patch_or_operations"] = {"kind": "no_op", "justification": "Awaiting clarification."}
                else:
                    self.assertIn(operator_reply, request.prompt)
            if with_returns and role == "W51":
                if roles.count("W51") == 1:
                    payload["risk"]["technical_effect_possible"] = True
                else:
                    self.assertIn("The scope of the note needs clarification.", request.prompt)
                    payload["patch_or_operations"] = {"kind": "no_op", "justification": technical_reply}
            if with_returns and role == "W22":
                (review,) = request_view(attempt, request.run_id, request.cycle_id)["requests"]
                first = roles.count("W22") == 1
                if not first:
                    self.assertIn(technical_reply, request.prompt)
                payload["patch_or_operations"] = {"kind": "no_op", "justification": "Only a technical review."}
                payload["technical_reviews"] = {review["id"]: {
                    "verdict": "reject" if first else "approve", "reason": "The scope of the note needs clarification."
                    if first else "The author's clarification preserves the technical meaning.",
                }}
            return InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")

        async def reply_while_waiting(_seconds):
            self.assertEqual(roles, ["W11"])
            self.assertFalse(list((attempt / "workspaces").glob("*/*/W11/agent-proposal.json")))
            (returned,) = runner.pending_inputs(plan["attempt_id"])
            self.assertEqual(returned["from_role"], "W11")
            self.assertEqual(returned["reason"], return_reason)
            runner.reply_to_input(plan["attempt_id"], returned["id"], operator_reply)

        deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        with patch.object(runner, "_loopback_models", return_value=[
                 "producer-local", "juror-local", "producer-local:32k", "juror-local:32k"]), \
             patch.object(runner.LocalOpenAICompatibleBackend, "complete", side_effect=complete), \
             patch("article_loop.prejury_feedback.asyncio.sleep", side_effect=reply_while_waiting):
            outcome = runner.run(plan["attempt_id"], human_authorized=True, deadline=deadline,
                                 synthetic_article=True)
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        self.assertEqual(outcome["state"], "CYCLE_COMPLETE")
        self.assertEqual(roles, ["W11", "W11", "W31", "W41", "W51", "W22", "W51", "W22"] if with_returns
                         else ["W11", "W31", "W41", "W51", "W22"])
        self.assertEqual(len(jury.calls), 7)
        self.assertEqual(outcome["audit"]["routed_inference"]["calls"], len(roles) + 7)
        if with_returns:
            returned = attempt / "state/prejury-returns"
            self.assertEqual(len(list(returned.glob("*/return.json"))), 2)
            (reply_path,) = returned.glob("*/review-reply.json")
            review_reply = json.loads(reply_path.read_text())
            self.assertEqual(review_reply["reply"], technical_reply)
            self.assertEqual(review_reply["reviewer"], "W22")
            self.assertTrue(review_reply["reply_receipt_sha256"])
            from article_loop.amkl.verification import canonical
            from article_loop.delivery import DeliveryError, verify_delivery

            review_reply["reply"] = "A different reply"
            reply_path.write_bytes(canonical(review_reply))
            with self.assertRaisesRegex(DeliveryError, "pre-jury feedback evidence differs"):
                verify_delivery(attempt, outcome["run_id"])

    def test_same_attempt_recovers_a_reconciled_m8_output_ceiling_failure(self):
        from article_loop.inference import InferenceResult
        from control.m13_fixture import remove_fixture, synthetic_pdf
        from control.test_m131_routed_evaluation import JudgmentBackend

        (self.root / "input/inbox/artigo.pdf").write_bytes(synthetic_pdf())
        with ZipFile(self.root / "input/inbox/source.zip", "x") as archive:
            archive.writestr("paper.tex", runner.BASE_SOURCE)
        plan = self.prepare(context_recovery=True)
        attempt = self.root / runner.RUNTIME_RELATIVE / plan["attempt_id"]
        self.addCleanup(remove_fixture, attempt)
        jury = JudgmentBackend()
        failed_once = {"value": False}

        def complete(request, target):
            if request.actor_kind == "evaluator":
                if not failed_once["value"]:
                    failed_once["value"] = True
                    return InferenceResult("not-json", 1737, 4096, 0, True,
                                           wall_time_seconds=1, finish_reason="length")
                return jury.complete(request, target)
            role = request.role_id
            claim_id, = runner.Blackboard(attempt).claims(request.run_id)
            operation = {"op": "add", "target": f"evidence/{role.lower()}.txt", "value": "Proof reviewed.\n"}
            if role == "W11":
                operation = {"op": "replace", "target": "latex-source/paper.tex",
                             "value": runner.REVISED_SOURCE.removesuffix("\n")}
            payload = {
                "scope": [f"role:{role}"], "evidence_locators": ["page:1"],
                "patch_or_operations": {"kind": "operations", "operations": [operation]},
                "affected_claims": [claim_id] if role == "W22" else [], "dependencies": [],
                "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else [],
            }
            return InferenceResult(json.dumps(payload), 50, 10, 0, True,
                                   wall_time_seconds=1, finish_reason="stop")

        deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        models = ["producer-local", "juror-local", "producer-local:32k", "juror-local:32k"]
        with patch.object(runner, "_loopback_models", return_value=models), \
             patch.object(runner.LocalOpenAICompatibleBackend, "preflight", return_value={"ready": True}), \
             patch.object(runner.LocalOpenAICompatibleBackend, "complete", side_effect=complete):
            initial = runner.run(plan["attempt_id"], human_authorized=True, deadline=deadline,
                                 synthetic_article=True)
            self.assertEqual(initial["status"], "blocked")
            self.assertIn("juror adapter", initial["cause"])
            completed = runner.recover(plan["attempt_id"], human_authorized=True)

        self.assertEqual(completed["status"], "complete", completed.get("cause"))
        self.assertEqual(completed["state"], "CYCLE_COMPLETE")
        self.assertEqual((attempt / "run-plan.json").read_bytes(),
                         runner._canonical(plan) + b"\n")
        self.assertEqual(json.loads((attempt / "outcome.json").read_text())["status"], "blocked")
        state = runner.status(plan["attempt_id"])
        self.assertEqual(state["effective_outcome"]["status"], "complete")
        ledger = runner.BudgetLedger.from_project(
            attempt, initial["run_id"], profile=runner.PROFILE,
            deadline_at=deadline, clock=runner._RunClock(),
        )
        budget = ledger.status(read_only=True)
        self.assertEqual(budget["limits"]["max_calls"], 13)
        self.assertEqual(budget["calls"], 13)
        self.assertEqual(budget["limit_extensions"], 1)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "project"
        self.root.mkdir()
        shutil.copytree(REPOSITORY / "config", self.root / "config")
        shutil.copytree(REPOSITORY / "prompts", self.root / "prompts")
        (self.root / "input/inbox").mkdir(parents=True)
        # This suite exercises preparation only; use a local non-article
        # regular file so the GitHub checkout never needs the ignored PDF.
        (self.root / "input/inbox/artigo.pdf").write_bytes(
            b"%PDF-1.4\n% local synthetic fixture\n%%EOF\n"
        )
        (self.root / "control").mkdir()
        self.root_patch = patch.object(runner, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        self.addCleanup(self.temp.cleanup)

    def prepare(self, *, context_recovery=False):
        kwargs = {}
        if context_recovery:
            kwargs = {
                "producer_context_32k": "producer-local:32k",
                "juror_context_32k": "juror-local:32k",
            }
        return runner.prepare(
            _legacy_pdf=True, producer_model="producer-local",
            juror_model="juror-local",
            attempt_id="attempt-" + str(uuid4()),
            **kwargs,
        )

    def test_prepare_creates_isolated_loopback_only_configuration(self):
        plan = self.prepare(context_recovery=True)
        attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
        self.assertTrue((attempt / "run-plan.json").is_file())
        self.assertEqual(plan["limits"]["max_wall_seconds"], 3600)
        self.assertEqual(plan["execution"]["backend"], "local_openai_compatible")
        self.assertFalse(plan["execution"]["remote_allowed"])
        self.assertFalse(plan["execution"]["paid_allowed"])
        registry = runner.ModelRegistry.from_project(attempt)
        self.assertEqual(set(registry.targets), {"producer", "producer-32k", "juror", "juror-32k"})
        self.assertEqual(registry.target("producer").max_output_tokens, 2048)
        self.assertEqual(registry.target("juror").max_output_tokens, 4096)
        self.assertEqual(registry.target("producer-32k").context_limit, 32768)
        self.assertEqual(registry.target("juror-32k").context_limit, 32768)
        self.assertEqual(registry.role_routes["W11"]["targets"], ("producer", "producer-32k"))
        self.assertEqual(registry.role_routes["M00"]["targets"], ("juror", "juror-32k"))
        for target in registry.targets.values():
            self.assertTrue(target.local)
            self.assertFalse(target.paid)
            self.assertEqual(target.endpoint, runner.ENDPOINT)
            self.assertIsNone(target.api_key_env)
            self.assertIsNone(target.fallback_target)
        self.assertEqual(runner.ExecutionPolicy.from_project(attempt).departments, {item: "routed" for item in runner.DEPARTMENTS})

    def _amkl_inputs(self, *, environment="6" * 64, mode="attested"):
        settings = {
            "version": 1, "mode": "complete", "lean_toolchain": str(self.root),
            "environment_sha256": "6" * 64, "timeout_seconds": 30, "imports": [],
            "import_roots": [], "targets": [{"worker": "W31", "claim": "claim-fixture",
                                             "statement": "∀ (n : Nat), n + 0 = n"}],
            "reductions": [],
        }
        policy = {
            "version": 1, "mode": mode, "environment_sha256": environment,
            "formalizations": [{"claim_text": "For every natural n, n + 0 = n.",
                                "claim_type": "theorem", "statement": "∀ (n : Nat), n + 0 = n",
                                "fidelity_reviewer": "human:fixture-reviewer"}],
            "human_reviewers": [], "programs": [],
        }
        settings_path = self.root / "amkl.json"
        policy_path = self.root / "math-policy.json"
        settings_path.write_text(json.dumps(settings), encoding="utf-8")
        policy_path.write_text(json.dumps(policy), encoding="utf-8")
        return settings_path, policy_path

    def test_prepare_and_preflight_use_the_frozen_luna_json_selection(self):
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        choices = json.loads((REPOSITORY / runner.LUNA_MODELS_FILE).read_bytes())
        choices.update(W31="chatgpt/fixture-formal", **{"juror-math": "chatgpt/fixture-juror"})
        selection = self.root / "selection.json"
        selection.write_text(json.dumps(choices), encoding="utf-8")
        settings, policy = self._amkl_inputs()
        with (
            patch.object(runner.RunSettings, "verifier", return_value=None),
            patch.object(runner, "_implementation_sha256", return_value="b" * 64),
            patch.object(runner, "backend_readiness", return_value={"ready": True, "blockers": []}),
            patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}) as catalog,
        ):
            plan = runner.prepare(_legacy_pdf=True, luna_models=selection, amkl_config=settings, math_policy=policy)
            selection.write_text("{}", encoding="utf-8")
            result = runner.preflight(plan["attempt_id"])
        self.assertTrue(result["configuration_ready"])
        self.assertEqual(result["plan_sha256"], plan["plan_sha256"])
        for role, target_id in result["inference_selection"]["roles"].items():
            self.assertEqual(plan["models"][target_id], choices[role])
        catalog.assert_called_once_with(tuple(sorted(set(choices.values()))))

    def test_context_only_plan_admits_without_token_call_or_runtime_quotas(self):
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        settings, policy = self._amkl_inputs()
        with (
            patch.object(runner.RunSettings, "verifier", return_value=None),
            patch.object(runner, "_implementation_sha256", return_value="b" * 64),
            patch.object(runner, "backend_readiness", return_value={"ready": True, "blockers": []}),
            patch.object(runner, "_run", return_value={"status": "simulated"}) as execute,
        ):
            plan = runner.prepare(_legacy_pdf=True, luna_models=selection, amkl_config=settings, math_policy=policy,
                                  skip_luna_catalog=True, context_only=True, maintenance=True)
            self.assertTrue(runner.maintenance_harness.authorized(plan))
            for field in ("max_calls", "max_retries", "max_tokens", "max_wall_seconds",
                          "external_cost_microunits"):
                self.assertIsNone(plan["limits"][field])
            self.assertTrue(runner.preflight(plan["attempt_id"])["configuration_ready"])
            self.assertEqual(runner.run(plan["attempt_id"]), {"status": "simulated"})
            self.assertEqual(execute.call_args.args[3:5], (None, None))

        attempt = runner._attempt_dir(plan["attempt_id"])
        registry = runner.ModelRegistry.from_project(attempt)
        target = registry.target(registry.role_routes["W11"]["targets"][0])

        @dataclass(frozen=True)
        class Request:
            prompt: str = "texto " * 6500
            system_prompt: str = "Check the source."
            effective_routing_role_id: str = "W11"
            activation_mode: str = "RUN"
            max_output_tokens: int = target.context_limit
            estimate_tokens: int = 1
            prompt_hash: str = ""
            requested_output_tokens: int | None = None

        runtime = SimpleNamespace(registry=registry, contract_root=attempt)
        with patch("article_loop.inference.transport_schema", return_value={}):
            compiled = runner.InferenceRuntime.compile_request(runtime, Request())
        self.assertGreater(compiled.estimate_tokens, 32768)
        self.assertEqual(compiled.estimate_tokens + compiled.max_output_tokens, target.context_limit)

        # ADR-133: past one token per byte, the request is measured at two bytes per token.
        def compile_bytes(size):
            with patch("article_loop.inference.transport_schema", return_value={}):
                return runner.InferenceRuntime.compile_request(runtime, Request(prompt="x" * size))
        dense = compile_bytes(target.context_limit + 10_000)
        self.assertLess(dense.estimate_tokens, target.context_limit * 0.6)
        self.assertGreater(dense.estimate_tokens * 2, target.context_limit + 10_000)
        self.assertEqual(dense.estimate_tokens + dense.max_output_tokens, target.context_limit)
        with self.assertRaises(runner.InferenceContextExceeded) as caught:
            compile_bytes(target.context_limit * 2)
        try:
            raise runner.LocalCycleError("juror adapter failed") from caught.exception
        except runner.LocalCycleError as wrapped:
            cause, correction = runner._context_correction(wrapped)
        self.assertIn(target.model, cause)
        self.assertEqual((correction["models"], correction["context"]["limit"]), ([target.model], target.context_limit))
        self.assertIsNone(runner._context_correction(runner.LocalCycleError("other")))

    def test_blocked_cause_names_the_error_the_jury_wrapped(self):
        def wrapped(original):
            try:
                raise runner.LocalCycleError("juror adapter 'juror-math' failed") from original
            except runner.LocalCycleError as error:
                return runner._blocked_cause(error)

        failure = runner.InferenceBackendError("BACKEND_FAILURE", "backend returned HTTP 400", sent=True,
                                               detail="http_400")
        failure.target_model = "agy/modelo"
        cause, correction = wrapped(failure)
        self.assertTrue(cause.endswith("backend returned HTTP 400 (agy/modelo, http_400)"))
        self.assertIsNone(correction)
        refused = runner._terminal_gateway_rejection("gateway_structured_output_refused", model="agy/modelo", sent=True)
        cause, correction = wrapped(refused)
        self.assertIn("juror-math", cause)
        self.assertEqual((correction["models"], correction["structured_output"], correction["after_dispatch"]),
                         (["agy/modelo"], True, True))
        self.assertEqual(runner._blocked_cause(runner.LocalCycleError("other")), ("other", None))

    def test_context_only_plan_freezes_the_window_reported_for_each_model(self):
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        choices = json.loads(selection.read_bytes())
        worker, juror, meta = choices["W11"], choices["juror-math"], choices["meta-reviewer"]
        settings, policy = self._amkl_inputs()

        def prepare(report, **options):
            with (patch.object(runner.RunSettings, "verifier", return_value=None),
                  patch.object(runner, "_implementation_sha256", return_value="b" * 64),
                  patch.object(runner, "backend_readiness", return_value={"ready": True, "blockers": []}),
                  patch.object(runner, "inspect_luna_catalog", return_value=report) as catalog):
                plan = runner.prepare(_legacy_pdf=True, luna_models=selection, amkl_config=settings,
                                      math_policy=policy, context_only=True, **options)
            return catalog, runner.ModelRegistry.from_project(runner._attempt_dir(plan["attempt_id"]))

        def windows(registry):
            return {target.model: (target.context_limit, target.max_output_tokens)
                    for target in registry.targets.values()}
        listed = {"catalog_status": "listed", "listed_models": sorted(set(choices.values())),
                  "context_limits": {worker: 1_048_576, juror: 9_000_000}}
        catalog, registry = prepare(listed)
        catalog.assert_called_once()
        self.assertEqual(windows(registry)[worker], (1_048_576, 1_048_576))
        self.assertEqual(windows(registry)[juror], (runner.MAX_CONTEXT_ONLY_LIMIT,) * 2)
        if meta not in (worker, juror):  # Not reported: the profile's value stays.
            self.assertEqual(windows(registry)[meta], (82_768, 82_768))
        for options, expected in (({"context_limit": 300_000}, 300_000), ({"skip_luna_catalog": True}, 82_768)):
            catalog, registry = prepare(listed, **options)
            catalog.assert_not_called()
            self.assertEqual({window for window, _ in windows(registry).values()}, {expected})
        with self.assertRaisesRegex(runner.LocalCycleError, "context windows .timeout."):
            prepare({"catalog_status": "timeout", "listed_models": []})
        missing = {"catalog_status": "missing_or_ambiguous_model", "listed_models": [worker]}
        with self.assertRaises(runner.TerminalInputRejected) as caught:
            prepare(missing, cycle_policy=runner.CyclePolicy(1))
        self.assertIn(juror, caught.exception.correction["models"])

    def test_terminal_policy_binds_an_open_or_extended_technical_window(self):
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        settings, math = self._amkl_inputs()
        with (
            patch.object(runner.RunSettings, "verifier", return_value=None),
            patch.object(runner, "_implementation_sha256", return_value="b" * 64),
            patch.object(runner, "backend_readiness", return_value={"ready": True, "blockers": []}),
            patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
        ):
            for ceiling, calls, seconds in ((None, 66, 23_400), (4, 88, 46_800)):
                with self.subTest(ceiling=ceiling):
                    plan = runner.prepare(_legacy_pdf=True, luna_models=selection, amkl_config=settings, math_policy=math,
                                          cycle_policy=runner.CyclePolicy(ceiling, 2))
                    self.assertEqual(plan["cycle_policy"], {"max_completed_cycles": ceiling,
                                                          "max_cycles_without_champion": 2})
                    limits = plan["limits"]
                    self.assertEqual((limits["max_cycles"], limits["max_calls"], limits["max_wall_seconds"]),
                                     (ceiling, calls, seconds))
                    budget = runner.BudgetLedger.from_project(runner._attempt_dir(plan["attempt_id"]),
                                                             "test-run", profile=runner.PROFILE)
                    self.assertEqual((budget.limits.max_cycles, budget.limits.max_calls), (ceiling, calls))
                    result = runner.preflight(plan["attempt_id"])
                    self.assertTrue(result["configuration_ready"])
                    self.assertEqual(result["generation_schedule"]["cycles"], ceiling)
                    self.assertEqual(runner.cycle_status(plan["attempt_id"]), {})

    def test_terminal_catalog_rejections_report_which_field_to_correct_before_start(self):
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        settings, math = self._amkl_inputs()
        with (
            patch.object(runner.RunSettings, "verifier", return_value=None),
            patch.object(runner, "_implementation_sha256", return_value="b" * 64),
            patch.object(runner, "backend_readiness", return_value={"ready": True, "blockers": []}),
            patch.object(runner, "inspect_luna_catalog") as catalog,
            patch.object(runner, "_run") as dispatch,
        ):
            plan = runner.prepare(_legacy_pdf=True, luna_models=selection, amkl_config=settings, math_policy=math,
                                  cycle_policy=runner.CyclePolicy(1))
            missing = "chatgpt/gpt-5.6-luna"
            for report, field, models in (
                ({"catalog_status": "http_error", "http_status": 401}, "credential", []),
                ({"catalog_status": "missing_or_ambiguous_model", "listed_models": ["chatgpt/gpt-6-luna"]},
                 "models", [missing]),
            ):
                catalog.return_value = report
                with self.assertRaises(runner.TerminalInputRejected) as rejected:
                    runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])
                self.assertEqual(rejected.exception.correction, {"field": field, "models": models, "after_dispatch": False})
            dispatch.assert_not_called()
            self.assertFalse((runner._attempt_dir(plan["attempt_id"]) / "execution-started.json").exists())

    @unittest.skipUnless(all(shutil.which(tool) for tool in ("pdflatex", "pdftoppm", "pdfinfo")),
                         "requires LaTeX and Poppler")
    def test_manuscript_review_reaches_audited_jury_without_translation_or_formalization(self):
        from dataclasses import replace

        from article_loop import latex_translation
        from article_loop.inference import InferenceResult, generation_parameter, model_output_schema
        from control.m13_fixture import remove_fixture
        from control.test_m131_routed_evaluation import JudgmentBackend

        self.addCleanup(remove_fixture, self.root)
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        staging = self.root / "tex"
        staging.mkdir()
        source = ("\\documentclass{article}\n\\begin{document}\n"
                  "Em aritmética, temos $1+1=2$.\n\\end{document}\n")
        (staging / "paper.tex").write_text(source, encoding="utf-8")
        jury = JudgmentBackend()
        reviewed = []
        replacement = "Em aritmética elementar, temos $1+1=2$."

        def complete(request, target):
            if request.actor_kind == "evaluator":
                result = jury.complete(request, target)
            else:
                role = request.role_id
                schema = model_output_schema(attempt, request)
                self.assertNotIn("lean_proofs", schema["properties"])
                self.assertNotIn("Leanify", request.prompt)
                self.assertNotIn("submitted as Lean proof terms", request.prompt)
                payload = {
                    "scope": ["source"], "evidence_locators": ["line:3"],
                    "patch_or_operations": {"kind": "no_op", "justification": "Sem outro ajuste necessário."},
                    "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                    "confidence": 1,
                    "affected_claims": (list(schema["properties"]["affected_claims"]["items"]["enum"])
                                        if role == "W31" else []),
                    "requested_validations": [],
                }
                if role == "W31" and request.cycle_id == 0:
                    self.assertIn(r"Em aritm\u00e9tica, temos", request.prompt)
                    payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                        "op": "replace_text", "target": "latex-source/paper.tex",
                        "match": "Em aritmética, temos $1+1=2$.", "value": replacement,
                    }]}
                    payload["risk"]["technical_effect_possible"] = True
                if "technical_reviews" in schema["properties"]:
                    self.assertIn("Em aritmética, temos", request.prompt)
                    self.assertIn(replacement, request.prompt)
                    reviewed.append(role)
                    payload["technical_reviews"] = {
                        key: {"verdict": "approve", "reason": "O enunciado e o argumento foram preservados."}
                        for key in schema["properties"]["technical_reviews"]["required"]
                    }
                result = InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        ready = {"ready": True, "blockers": []}
        with (patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              patch.object(runner.albert, "configured", side_effect=AssertionError("ALBERT configuration used")),
              patch.object(runner.albert, "installation", side_effect=AssertionError("ALBERT executed")),
              patch.object(latex_translation, "verify", side_effect=AssertionError("translation used")),
              patch.object(runner, "attest_formal_claims", side_effect=AssertionError("Lean executed")),
              patch.object(runner, "_implementation_sha256", return_value="b" * 64),
              patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              patch.object(runner.RemoteOpenAICompatibleBackend, "preflight", return_value=ready),
              patch.object(runner.RemoteOpenAICompatibleBackend, "gateway_status", return_value="listed"),
              patch.object(runner.RemoteOpenAICompatibleBackend, "complete", side_effect=complete)):
            plan = runner.prepare(luna_models=selection, source_dir=staging,
                                  cycle_policy=runner.CyclePolicy(2), context_only=True)
            attempt = runner._attempt_dir(plan["attempt_id"])
            self.assertIsNone(runner._amkl_settings(attempt, plan))
            self.assertTrue(runner.preflight(plan["attempt_id"])["configuration_ready"])
            self.assertNotIn("translation", plan)
            self.assertNotIn("albert_sha256", plan)
            result = runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])

        self.assertEqual(result["status"], "complete", result.get("cause"))
        self.assertEqual(result["cycle_progress"]["completed_cycles"], 2)
        self.assertEqual(len(jury.calls), 14)
        self.assertCountEqual(reviewed, ["W21", "W22"])
        self.assertEqual((attempt / "input/inbox/paper.tex").read_bytes(), source.encode("utf-8"))
        self.assertFalse((attempt / "state/albert").exists())
        self.assertFalse((attempt / "state/latex-translation").exists())
        first_gate, = [
            path for path in (attempt / "state/gates").glob("*/*.json")
            if json.loads(path.read_bytes())["cycle_id"] == 0
        ]
        report = json.loads(first_gate.read_bytes())
        candidate = attempt / "versions/challengers" / report["candidate_id"] / "latex-source/paper.tex"
        self.assertIn(replacement, candidate.read_text(encoding="utf-8"))
        gate = next(item for item in report["gates"] if item["gate_id"] == "correctness_math")
        self.assertIn("S20 review", gate["output"])
        self.assertTrue(gate["passed"])

        gate_config = attempt / "config/gates.yaml"
        gate_config.write_bytes(gate_config.read_bytes() + b"\n# altered\n")
        with self.assertRaisesRegex(runner.IntegrityError, "frozen plan"):
            runner.preflight(plan["attempt_id"])

    @unittest.skipUnless(all(shutil.which(tool) for tool in ("pdflatex", "pdftoppm", "pdfinfo")),
                         "requires LaTeX and Poppler")
    def test_multicycle_promote_propagates_champion_and_run_mode_and_pareto_audit(self):
        """ADR-124: promoted champion feeds cycle 1+ for all workers in RUN mode, and multi-Pareto audits pass."""
        from dataclasses import replace

        from article_loop.inference import InferenceResult, generation_parameter, model_output_schema
        from control.m13_fixture import remove_fixture
        from control.test_m131_routed_evaluation import JudgmentBackend

        self.addCleanup(remove_fixture, self.root)
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        staging = self.root / "tex-multi"
        staging.mkdir()
        source = ("\\documentclass{article}\n\\begin{document}\n"
                  "Em aritmética, temos $1+1=2$.\n\\end{document}\n")
        (staging / "paper.tex").write_text(source, encoding="utf-8")
        promoted_text = "Em aritmética elementar, temos $1+1=2$."
        pareto_one_text = "Em aritmética elementar, temos $1+1=2$ e $2+2=4$."
        pareto_two_text = "Em aritmética elementar, temos $1+1=2$ e $2+2=4$ (nota)."

        seen_modes = {}
        seen_w11_cycle1 = []
        jury = JudgmentBackend()

        def complete(request, target):
            if request.actor_kind == "evaluator":
                if request.cycle_id == 0:
                    result = jury.complete(request, target)
                else:
                    # Cycle 1: Pareto tie with score 3; Cycle 2: Pareto tie with score 4 (dominates cycle 1!).
                    score = 3 if request.cycle_id == 1 else 4
                    if request.requested_output_schema == "meta-verdict.schema.json":
                        payload = {"verdict": "confirm", "explanation": "Consistent tie.", "evidence_locator": "consistent_verdicts"}
                    else:
                        vec = {d: score for d in ("correctness_math", "proof_completeness", "logical_coherence",
                                                  "scientific_contribution", "semantic_precision", "clarity",
                                                  "format_integrity", "reproducibility")}
                        payload = {
                            "dimension_scores": [vec, vec],
                            "correctness_math_pass": [True, True],
                            "outcome": "tie", "winner_neutral_id": None,
                            "evidence_locators": ["document_0000.tex"],
                        }
                    result = InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")
            else:
                role = request.role_id
                seen_modes[(request.cycle_id, role)] = request.activation_mode
                schema = model_output_schema(attempt, request)
                if role in {"W11", "W31", "W41", "W51"}:
                    self.assertIn("enum", schema["properties"]["affected_claims"]["items"])
                    op_variant = next(
                        opt for opt in schema["properties"]["patch_or_operations"]["oneOf"]
                        if opt["properties"]["kind"].get("const") == "operations"
                    )
                    self.assertEqual(op_variant["properties"]["operations"]["items"]["properties"]["op"]["const"], "replace_text")
                payload = {
                    "scope": ["source"], "evidence_locators": ["line:3"],
                    "patch_or_operations": {"kind": "no_op", "justification": "Sem outro ajuste necessário."},
                    "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                    "confidence": 1,
                    "affected_claims": (list(schema["properties"]["affected_claims"]["items"]["enum"])
                                        if role == "W31" else []),
                    "requested_validations": [],
                }
                if role == "W11" and request.cycle_id == 1:
                    seen_w11_cycle1.append(request.prompt)
                    payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                        "op": "replace_text", "target": "latex-source/paper.tex",
                        "match": promoted_text, "value": pareto_one_text,
                    }]}
                elif role == "W31" and request.cycle_id == 0:
                    payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                        "op": "replace_text", "target": "latex-source/paper.tex",
                        "match": "Em aritmética, temos $1+1=2$.", "value": promoted_text,
                    }]}
                    payload["risk"]["technical_effect_possible"] = True
                elif role == "W11" and request.cycle_id == 2:
                    payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                        "op": "replace_text", "target": "latex-source/paper.tex",
                        "match": promoted_text, "value": pareto_two_text,
                    }]}
                if "technical_reviews" in schema["properties"]:
                    payload["technical_reviews"] = {
                        key: {"verdict": "approve", "reason": "Preserva o enunciado."}
                        for key in schema["properties"]["technical_reviews"]["required"]
                    }
                result = InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        ready = {"ready": True, "blockers": []}
        with (patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              patch.object(runner, "_implementation_sha256", return_value="b" * 64),
              patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              patch.object(runner.RemoteOpenAICompatibleBackend, "preflight", return_value=ready),
              patch.object(runner.RemoteOpenAICompatibleBackend, "gateway_status", return_value="listed"),
              patch.object(runner.RemoteOpenAICompatibleBackend, "complete", side_effect=complete)):
            plan = runner.prepare(luna_models=selection, source_dir=staging,
                                  cycle_policy=runner.CyclePolicy(3), context_only=True)
            attempt = runner._attempt_dir(plan["attempt_id"])
            result = runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])

        self.assertEqual(result["status"], "complete", result.get("cause"))
        self.assertEqual(result["cycle_progress"]["completed_cycles"], 3)
        self.assertEqual(result["cycle_progress"]["champion_promotions"], 1)
        self.assertEqual(result["action"], "ARCHIVE_PARETO")
        self.assertEqual(seen_modes[(1, "W11")], "RUN")
        self.assertEqual(seen_modes[(1, "W31")], "RUN")
        self.assertEqual(seen_modes[(2, "W11")], "RUN")
        snap = json.loads((attempt / "state/orchestration" / result["run_id"] / "snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(snap["activation_by_cycle"]["1"]["W22"], "CHECK")
        self.assertTrue(seen_w11_cycle1 and r"aritm\u00e9tica elementar" in seen_w11_cycle1[0])
        self.assertNotIn("/snapshot.json", seen_w11_cycle1[0])
        self.assertIn("history-W11.json", seen_w11_cycle1[0])
        self.assertEqual(len(list((attempt / "versions/pareto").iterdir())), 2)

    @unittest.skipUnless(all(shutil.which(tool) for tool in ("pdflatex", "pdftoppm", "pdfinfo")),
                         "requires LaTeX and Poppler")
    def test_manuscript_review_accepts_pdf_and_source_zip_end_to_end(self):
        """ADR-124: PDF + source.zip runs manuscript_review with immutable PDF and audited delivery."""
        from dataclasses import replace

        from article_loop.inference import InferenceResult, generation_parameter
        from control.m13_fixture import remove_fixture, synthetic_pdf
        from control.test_m131_routed_evaluation import JudgmentBackend

        self.addCleanup(remove_fixture, self.root)
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, dest)
        selection = self.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        staging = self.root / "pdf-zip-input"
        staging.mkdir()
        (staging / "artigo.pdf").write_bytes(synthetic_pdf())
        with ZipFile(staging / "source.zip", "x") as archive:
            archive.writestr("paper.tex", runner.BASE_SOURCE)
        jury = JudgmentBackend()

        def complete(request, target):
            if request.actor_kind == "evaluator":
                result = jury.complete(request, target)
            else:
                payload = {
                    "scope": ["source"], "evidence_locators": ["page:1"],
                    "patch_or_operations": {"kind": "no_op", "justification": "Sem ajuste necessário."},
                    "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                    "confidence": 1, "affected_claims": [], "requested_validations": [],
                }
                if request.role_id == "W11":
                    self.assertIn("latex-source/paper.tex", request.prompt)
                    self.assertNotIn("artifacts/extracted/", request.prompt)
                    payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                        "op": "replace_text", "target": "latex-source/paper.tex",
                        "match": "If $x=1$, then $x+x=2$. Proof: substitute.",
                        "value": "If $x=1$, then $x+x=2$. Proof: substitute $x=1$ directly.",
                    }]}
                result = InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        ready = {"ready": True, "blockers": []}
        with (patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              patch.object(runner, "_implementation_sha256", return_value="b" * 64),
              patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              patch.object(runner.RemoteOpenAICompatibleBackend, "preflight", return_value=ready),
              patch.object(runner.RemoteOpenAICompatibleBackend, "gateway_status", return_value="listed"),
              patch.object(runner.RemoteOpenAICompatibleBackend, "complete", side_effect=complete)):
            plan = runner.prepare(luna_models=selection, source_dir=staging,
                                  cycle_policy=runner.CyclePolicy(1), context_only=True,
                                  context_limit=262_144)
            self.assertIsNotNone(plan["source_zip"])
            self.assertEqual(plan["source"]["relative_path"], "input/inbox/artigo.pdf")
            attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
            registry = runner.ModelRegistry.from_project(attempt)
            self.assertTrue(all(target.context_limit == 262_144 and target.max_output_tokens == 262_144
                                for target in registry.targets.values()))
            self.assertTrue(runner.preflight(plan["attempt_id"])["configuration_ready"])
            result = runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])
        self.assertEqual(result["status"], "complete", result.get("cause"))
        self.assertEqual(result["action"], "PROMOTE")
        self.assertTrue(result["audit"]["original_pdf"]["unchanged"])
        with self.assertRaisesRegex(runner.LocalCycleError, "requires --context-only"):
            runner.prepare(luna_models=selection, source_dir=staging, context_limit=262_144)
        with self.assertRaisesRegex(runner.LocalCycleError, "bounded positive integer"):
            runner.prepare(luna_models=selection, source_dir=staging, context_only=True,
                           context_limit=runner.MAX_CONTEXT_ONLY_LIMIT + 1)

    def test_prepare_freezes_the_attested_math_policy_and_binds_it_to_the_plan(self):
        settings_path, policy_path = self._amkl_inputs()
        with patch.object(runner.RunSettings, "verifier", lambda self: None):
            plan = runner.prepare(_legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                                  attempt_id="attempt-" + str(uuid4()),
                                  amkl_config=settings_path, math_policy=policy_path)
            attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
            frozen = attempt / "config/math-evidence-policy.json"
            self.assertEqual(runner._hash_bytes(frozen.read_bytes()), plan["math_evidence_policy_sha256"])
            self.assertIsNotNone(runner._amkl_settings(attempt, plan))
            frozen.chmod(0o644)
            document = json.loads(frozen.read_bytes())
            document["formalizations"][0]["statement"] = "∀ (n : Nat), n = n"
            frozen.write_text(json.dumps(document), encoding="utf-8")
            with self.assertRaises(runner.LocalCycleError):
                runner._amkl_settings(attempt, plan)
            frozen.unlink()
            with self.assertRaises(runner.LocalCycleError):
                runner._amkl_settings(attempt, plan)

    def test_math_policy_requires_attested_mode_matching_amkl_environment(self):
        for environment, mode in (("7" * 64, "attested"), ("6" * 64, "legacy")):
            with self.subTest(environment=environment, mode=mode):
                settings_path, policy_path = self._amkl_inputs(environment=environment, mode=mode)
                with patch.object(runner.RunSettings, "verifier", lambda self: None):
                    with self.assertRaises(runner.LocalCycleError):
                        runner.prepare(_legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                                       attempt_id="attempt-" + str(uuid4()),
                                       amkl_config=settings_path, math_policy=policy_path)
        _, policy_path = self._amkl_inputs()
        with self.assertRaises(runner.LocalCycleError):
            runner.prepare(_legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                           attempt_id="attempt-" + str(uuid4()), math_policy=policy_path)
        parent = self.root / "runtime/local-full-cycle"
        self.assertFalse(parent.exists() and any(parent.iterdir()))

    def test_prepare_copies_and_binds_optional_source_zip(self):
        source = self.root / "input/inbox/source.zip"
        source.write_bytes(b"synthetic source bytes")
        plan = self.prepare()
        attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
        self.assertEqual((attempt / "input/inbox/source.zip").read_bytes(), source.read_bytes())
        self.assertEqual(plan["source_zip"]["sha256"], runner._hash_bytes(source.read_bytes()))

    def test_stop_blocks_prepare_before_writing_an_attempt(self):
        (self.root / "control/STOP").write_text("stop\n", encoding="utf-8")
        with self.assertRaises(runner.LocalCycleError):
            self.prepare()
        parent = self.root / "runtime/local-full-cycle"
        self.assertFalse(parent.exists() and any(parent.iterdir()))

    def test_one_model_is_rejected_before_writing_an_attempt(self):
        with self.assertRaises(runner.LocalCycleError):
            runner.prepare(_legacy_pdf=True, producer_model="same", juror_model="same", attempt_id="attempt-" + str(uuid4()))

    def test_run_command_admits_a_new_plan_without_additional_approval(self):
        plan = self.prepare()
        attempt_id = plan["attempt_id"]
        with patch.object(runner, "preflight", return_value={}), \
             patch.object(runner, "_run", return_value={"status": "simulated"}) as execution:
            with self.assertRaisesRegex(runner.LocalCycleError, "future UTC"):
                runner.run(attempt_id, deadline="2000-01-01T00:00:00Z")
            self.assertEqual(runner.run(attempt_id), {"status": "simulated"})
            execution.assert_called_once()
            with self.assertRaisesRegex(runner.LocalCycleError, "already started"):
                runner.run(attempt_id)

    def test_structured_admission_counts_body_and_rejects_overflow(self):
        @dataclass(frozen=True)
        class Request:
            requested_output_schema: str = "agent-proposal.schema.json"
            prompt: str = "prompt"
            max_output_tokens: int = 2048
            estimate_tokens: int = 1

        target = SimpleNamespace(endpoint="http://127.0.0.1:11434/v1/chat/completions",
                                 model="local", max_output_tokens=2048, context_limit=8192)
        fallback = SimpleNamespace(endpoint=target.endpoint, model="local:32k",
                                    max_output_tokens=2048, context_limit=32768)
        with patch.object(runner, "model_output_schema", return_value={}), \
             patch.object(runner, "build_openai_structured_request", return_value=SimpleNamespace(body_bytes=b"x" * 8000)):
            admitted = runner._admit_structured_request(self.root, Request(), target)
            self.assertEqual(admitted.estimate_tokens, 4512)
            target.context_limit = 6000
            admitted = runner._admit_structured_request(self.root, Request(), target, (fallback,))
            self.assertEqual(admitted.estimate_tokens, 4512)
            with self.assertRaisesRegex(runner.LocalCycleError, "exceeds preauthorized context variants"):
                runner._admit_structured_request(self.root, Request(), target)

    def test_preflight_requires_both_declared_models_from_loopback_catalog(self):
        plan = self.prepare()
        with patch.object(runner, "_loopback_models", return_value=["producer-local"]):
            with self.assertRaises(runner.LocalCycleError):
                runner.preflight(plan["attempt_id"])
        with patch.object(runner, "_loopback_models", return_value=["producer-local", "juror-local"]):
            report = runner.preflight(plan["attempt_id"])
        self.assertTrue(report["local_only"])
        self.assertEqual(report["selected_models"], {"producer": "producer-local", "juror_meta": "juror-local"})

    def test_catalog_ignores_unusable_names_without_blocking_valid_models(self):
        body = json.dumps({"data": [{"id": "local:2b"}, {"id": "owner/other:3b"}]}).encode()
        response = SimpleNamespace(status=200, read=lambda limit: body)
        connection = SimpleNamespace(request=lambda *args: None, getresponse=lambda: response, close=lambda: None)
        with patch.object(runner.http.client, "HTTPConnection", return_value=connection):
            self.assertEqual(runner._loopback_models(), ["local:2b"])

    def test_activation_uses_bootstrap_base_hash(self):
        from control.m13_fixture import SyntheticCycle, remove_fixture

        root = Path(self.temp.name) / "cycle"
        fixture = SyntheticCycle(root)
        self.addCleanup(lambda: remove_fixture(root) if root.exists() else None)
        board = root / "state/blackboard" / fixture.run_id
        for name in ("activation_map.json", "activation-c0000.json"):
            (board / name).unlink()
        with self.assertRaisesRegex(runner.LocalCycleError, "no canonical base hash"):
            runner._persist_activation(root, fixture.run_id, None, synthetic_article=True)
        result = runner._persist_activation(root, fixture.run_id, fixture.base_hash, synthetic_article=True)
        self.assertFalse(result["paused"])
        active = {entry["role_id"] for entry in result["roles"] if entry["mode"] != "FREEZE"}
        self.assertIn("W22", active)

    def test_preflight_rejects_changed_input_before_contacting_service(self):
        plan = self.prepare()
        attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
        (attempt / "input/inbox/artigo.pdf").write_bytes(b"changed")
        with patch.object(runner, "_loopback_models", side_effect=AssertionError("contacted service")):
            with self.assertRaisesRegex(runner.LocalCycleError, "input differs"):
                runner.preflight(plan["attempt_id"])

    def test_status_does_not_mutate_or_resume_a_prepared_attempt(self):
        plan = self.prepare()
        attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
        before = (attempt / "run-plan.json").read_bytes()
        result = runner.status(plan["attempt_id"])
        self.assertEqual(result["plan"], json.loads(before))
        self.assertEqual((attempt / "run-plan.json").read_bytes(), before)

    def test_status_reports_journal_run_id_when_historical_outcome_is_null(self):
        plan = self.prepare()
        attempt = self.root / "runtime/local-full-cycle" / plan["attempt_id"]
        run_id = "ingest-" + "a" * 64
        store = runner.DurableStore(attempt)
        store.create_run(run_id, actor_id="m3")
        store.record(
            run_id, State.INGESTED, event_id=run_id + ":ingested",
            idempotency_key=run_id + ":ingested", actor_id="m3",
            payload={"source_identity": {"input_sha256": "a" * 64}},
        )
        (attempt / "outcome.json").write_text(json.dumps({"run_id": None}), encoding="utf-8")
        result = runner.status(plan["attempt_id"])
        self.assertEqual(run_id, result["canonical_run_id"])
        self.assertEqual([run_id], result["canonical_run_ids"])
        self.assertIsNone(result["outcome"]["run_id"])


if __name__ == "__main__":
    unittest.main()
