"""The Luna catalog and plan can be checked without admitting model generation."""

import json
import os
from pathlib import Path
import shutil
import socket
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import yaml

from control.test_m125_inference_routing import M125Base
from article_loop.budget import BudgetLedger, BudgetLimits
from article_loop.gateway_evidence import LUNA_20128_ENDPOINT
from article_loop.inference import (
    GENERATION_CONTRACT, InferenceBackendError, InferenceConfigError,
    InferenceIntegrityError, InferenceRoutingError, InferenceRuntime, ModelRegistry, ModelRouter,
    load_generation_contract, transport_schema, validate_provider_receipt,
)
from article_loop.inference_backends import (
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, RemoteOpenAICompatibleBackend,
    build_openai_structured_request, inspect_luna_catalog,
)
from article_loop.inference_providers import AMKL_REVIEW_ROLES, AMKL_WORKER_ROLES, amkl_inference_policy
from scripts import local_loopback_full_cycle as runner


EXAMPLE = runner.ROOT / "docs/examples/amkl-inference-omniroute-luna.yaml"
LUNA_20128_MODELS = ("chatgpt/gpt-6-luna", "chatgpt/gpt-5.6-luna")
FIXTURE_KEY = "synthetic-luna-catalog-only"


def document():
    return yaml.safe_load(EXAMPLE.read_bytes())


def compile_selection(config):
    return amkl_inference_policy(config, contract_sha256=load_generation_contract(runner.ROOT)[1])


class SelectionTests(TestCase):
    def test_json_accepts_a_distinct_exact_model_for_each_role(self):
        roles = (*AMKL_WORKER_ROLES, *AMKL_REVIEW_ROLES)
        choices = {role: f"chatgpt/fixture-{role.lower()}" for role in roles}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "models.json"
            path.write_text(json.dumps(choices), encoding="utf-8")
            with mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")):
                report = runner.validate_luna_models(path, 3)
                policy, scope = runner._load_luna_models(path)
            self.assertEqual(report["models"], choices)
            self.assertEqual(report["generation_schedule"]["calls"], 66)
            registry = ModelRegistry(policy, privacy_mode="scoped_remote")
            self.assertEqual(len(registry.luna_producer_targets), 15)
            for role, model in choices.items():
                route = registry.role_routes[AMKL_REVIEW_ROLES.get(role, role)]["targets"]
                self.assertEqual(route, (scope["roles"][role],))
                self.assertEqual(registry.target(route[0]).model, model)

    def test_json_rejects_duplicate_missing_and_overlapping_selections(self):
        choices = json.loads((runner.ROOT / runner.LUNA_MODELS_FILE).read_bytes())
        missing = {role: model for role, model in choices.items() if role != "W12"}
        overlap = choices | {"W33": "chatgpt/fixture-same", "juror-clarity": "chatgpt/fixture-same"}
        duplicate = json.dumps(choices)[:-1] + ', "W12": "chatgpt/fixture-second-entry"}'
        with TemporaryDirectory() as directory:
            path = Path(directory) / "models.json"
            for invalid in (json.dumps(missing), json.dumps(overlap), duplicate):
                with self.subTest(invalid=invalid), self.assertRaises(runner.LocalCycleError):
                    path.write_text(invalid, encoding="utf-8")
                    runner.validate_luna_models(path, 1)

    def test_json_accepts_non_luna_omniroute_models_and_effort_variants(self):
        """ADR-125: distinct effort variants and non-chatgpt OmniRoute prefixes are valid."""
        terra_choices = {
            **dict.fromkeys(AMKL_WORKER_ROLES, "chatgpt/gpt-6.1-terra"),
            **dict.fromkeys(AMKL_REVIEW_ROLES, "chatgpt/gpt-6.1-terra-low"),
        }
        mixed_choices = {
            **dict.fromkeys(AMKL_WORKER_ROLES, "codex/gpt-6.1-terra"),
            **dict.fromkeys(AMKL_REVIEW_ROLES, "openai/gpt-5.6-luna"),
        }
        with TemporaryDirectory() as directory:
            path = Path(directory) / "models.json"
            for choices, expected_upstreams in (
                (terra_choices, {"chatgpt"}),
                (mixed_choices, {"codex", "openai"}),
            ):
                with self.subTest(choices=sorted(set(choices.values()))):
                    path.write_text(json.dumps(choices), encoding="utf-8")
                    with mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")):
                        report = runner.validate_luna_models(path, 1)
                        policy, scope = runner._load_luna_models(path)
                    self.assertEqual(report["models"], choices)
                    registry = ModelRegistry(policy, privacy_mode=scope["privacy"])
                    self.assertEqual({t.serving.reported_upstream for t in registry.targets.values()}, expected_upstreams)
                    self.assertEqual(len({t.independence_group for t in registry.targets.values()}), 2)

    def test_luna_jury_route_requires_every_frozen_producer_and_the_exact_juror(self):
        choices = json.loads((runner.ROOT / runner.LUNA_MODELS_FILE).read_bytes())
        choices.update(W31="chatgpt/fixture-formal", **{"juror-math": "chatgpt/fixture-math"})
        with TemporaryDirectory() as directory:
            path = Path(directory) / "models.json"
            path.write_text(json.dumps(choices), encoding="utf-8")
            policy, scope = runner._load_luna_models(path)
        registry = ModelRegistry(policy, privacy_mode="scoped_remote")
        router = ModelRouter(registry)
        request = replace(M125Base.evaluator_request(self), producer_target=None, producer_group=None,
                          producer_model=None, producer_targets=registry.luna_producer_targets,
                          requested_output_tokens=100, privacy_mode="scoped_remote")
        decision = router.route(request)
        self.assertEqual((decision.target_id, decision.model), (scope["roles"]["juror-math"], choices["juror-math"]))
        with self.assertRaisesRegex(InferenceRoutingError, "all frozen producer targets"):
            router.route(replace(request, producer_targets=registry.luna_producer_targets[:1]))
        with self.assertRaisesRegex(InferenceRoutingError, "frozen role route"):
            router.route(replace(request, actor_id="juror-clarity"))

    def test_exact_endpoint_and_independent_model_families(self):
        routing, scope = compile_selection(document())
        registry = ModelRegistry(routing)
        self.assertEqual(scope["gateway_endpoint"], LUNA_20128_ENDPOINT)
        self.assertEqual(len(registry.role_routes), 19)
        self.assertFalse(registry.escalation_enabled)
        for roles, model in ((AMKL_WORKER_ROLES, LUNA_20128_MODELS[0]), (AMKL_REVIEW_ROLES, LUNA_20128_MODELS[1])):
            for role in roles:
                target = registry.target(scope["roles"][role])
                self.assertEqual((target.model, target.endpoint), (model, LUNA_20128_ENDPOINT))
                self.assertFalse(target.local)
                self.assertIsNone(target.fallback_target)
        for change in (
            {"endpoint": "http://127.0.0.1:20128/v1/chat/completions"},
            {"endpoint": "http://localhost:2128/v1/chat/completions"},
            {"endpoint": LUNA_20128_ENDPOINT + "?redirect=1"},
            {"endpoint": LUNA_20128_ENDPOINT.replace("localhost", "provider.invalid")},
            {"credential_env": "OTHER_KEY"},
        ):
            with self.subTest(change=change), self.assertRaises(InferenceConfigError):
                compile_selection({**document(), **change})
        for model in ("chatgpt/auto", "openai/latest", "auto/strong", "bare-model", LUNA_20128_MODELS[0]):
            candidate = document()
            candidate["targets"]["reviewer"]["model"] = model
            with self.subTest(model=model), self.assertRaises(InferenceConfigError):
                compile_selection(candidate)
        non_chatgpt = document()
        non_chatgpt["targets"]["reviewer"].update(
            model="openai/gpt-5.6-luna", independence_group="openai:gpt-5.6-luna", reported_upstream="openai",
        )
        routing_other, _ = compile_selection(non_chatgpt)
        self.assertEqual(ModelRegistry(routing_other).target("reviewer").model, "openai/gpt-5.6-luna")
        candidate = document()
        candidate["roles"]["W31"] = "reviewer"
        with self.assertRaises(InferenceConfigError):
            compile_selection(candidate)

    def test_plan_budget_uses_all_three_cycles_and_both_blind_orders(self):
        with mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")):
            report = runner.inspect_luna(EXAMPLE)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["generation_schedule"], {
            "cycles": 3, "calls": 66, "tokens": 5_453_376, "inference_timeout_seconds": 21_240,
        })
        self.assertIsNone(report["operator_cost_ceiling_microunits"])
        self.assertTrue(all("generation_capacity_unverified" in target["blockers"] for target in report["targets"].values()))
        routing, scope = compile_selection(document())
        limits = runner._configured_limits(scope, 66, 3)
        self.assertEqual(limits["max_wall_time_seconds"], 23_400)
        for name in ("total_tokens", "max_calls", "max_wall_time_seconds"):
            with self.subTest(name=name), self.assertRaisesRegex(runner.LocalCycleError, name):
                runner._generation_schedule(ModelRegistry(routing), scope, {"max_cycles": 3},
                                            {**limits, name: 1})

    def test_previous_v2_profile_retains_its_endpoint_caps_and_alias(self):
        old = yaml.safe_load(EXAMPLE.with_name("amkl-inference-omniroute-luna-v2.yaml").read_bytes())
        routing, scope = amkl_inference_policy(old)
        self.assertNotIn("gateway_endpoint", scope)
        self.assertEqual(routing["targets"]["reviewer"]["model"], "chatgpt/gpt-5.6-luna-low")
        self.assertEqual(routing["targets"]["reviewer"]["endpoint"], "http://127.0.0.1:20128/v1/chat/completions")
        self.assertEqual(scope["operational_limits"]["max_wall_seconds"], 3600)

    def test_generation_wall_override_can_tighten_but_never_raise_the_ceiling(self):
        config = document()
        config["generation_budget"]["max_wall_time_seconds"] = 22_000
        routing, scope = compile_selection(config)
        limits = runner._configured_limits(scope, 66, 3)
        self.assertEqual(limits["max_wall_time_seconds"], 22_000)
        schedule = runner._generation_schedule(ModelRegistry(routing), scope, {"max_cycles": 3}, limits)
        self.assertEqual(schedule["inference_timeout_seconds"], 21_240)

        for wall in (23_401, 21_239):
            with self.subTest(wall=wall), self.assertRaises(runner.LocalCycleError):
                config["generation_budget"]["max_wall_time_seconds"] = wall
                routing, scope = compile_selection(config)
                limits = runner._configured_limits(scope, 66, 3)
                runner._generation_schedule(ModelRegistry(routing), scope, {"max_cycles": 3}, limits)

    def test_frozen_generation_budget_checks_wall_overrides_and_active_profile(self):
        plan = {"max_tokens": 120, "max_wall_seconds": 60, "max_calls": 4, "max_cycles": 1}
        limits = {"total_tokens": 120, "max_wall_time_seconds": 60, "max_calls": 4,
                  "max_cycles": 1, "per_role_tokens": 70}
        profiles = {runner.PROFILE: {"enabled": True, "limits": limits}}
        budget = {"limits": limits, "profiles": profiles}
        runner._validate_frozen_generation_budget(plan, budget, {"per_role_tokens": 70})
        for altered_plan, altered_budget, overrides in (
            ({**plan, "max_wall_seconds": 61}, budget, {}),
            (plan, budget, {"per_role_tokens": 71}),
            (plan, {**budget, "profiles": {runner.PROFILE: {"enabled": True, "limits":
                 {**limits, "max_wall_time_seconds": 61}}}}, {}),
        ):
            with self.subTest(plan=altered_plan, budget=altered_budget, overrides=overrides):
                with self.assertRaisesRegex(runner.LocalCycleError, "frozen plan"):
                    runner._validate_frozen_generation_budget(altered_plan, altered_budget, overrides)

    def test_configured_admission_records_the_earlier_absolute_deadline(self):
        stamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
        frozen = "a" * 64
        for human_seconds in (30, 120):
            with self.subTest(human_seconds=human_seconds), TemporaryDirectory() as name:
                attempt = Path(name)
                plan = {"inference_selection": {}, "limits": {"max_wall_seconds": 60}}
                human_deadline = stamp + timedelta(seconds=human_seconds)
                with (
                    mock.patch.object(runner, "_amkl_settings", return_value=None),
                    mock.patch.object(runner, "plan_digest", return_value=frozen),
                    mock.patch.object(runner, "_read_plan", return_value=plan),
                    mock.patch.object(runner, "preflight", return_value={
                        "configuration_ready": True, "plan_sha256": frozen,
                    }),
                    mock.patch.object(runner.ModelRegistry, "from_project") as registry,
                    mock.patch.object(runner, "_check_ollama_digests"),
                    mock.patch.object(runner, "datetime") as clock,
                    mock.patch.object(runner, "_run") as run,
                ):
                    registry.return_value.targets = {}
                    clock.now.return_value = stamp
                    runner._admitted_run(attempt, plan, human_deadline, human_deadline.isoformat(),
                                         False, frozen)
                expected = stamp + timedelta(seconds=min(human_seconds, 60))
                run.assert_called_once_with(attempt, plan, None, expected, expected.isoformat(), False)
                marker = json.loads((attempt / "execution-started.json").read_text())
                self.assertEqual(marker, {"plan_sha256": frozen, "deadline": expected.isoformat()})

    def test_configure_persists_budget_without_using_historical_defaults(self):
        candidate = document()
        candidate["max_run_cost_microunits"] = 100
        with TemporaryDirectory() as name:
            root = Path(name)
            (root / "config").mkdir()
            config = root / "config/budgets.yaml"
            shutil.copy2(runner.ROOT / "config/budgets.yaml", config)
            runner._configure(root, None, None, "synthetic-auth", max_calls=66, max_cycles=3,
                              selection=compile_selection(candidate))
            limits = yaml.safe_load(config.read_bytes())["budget"]["limits"]
        self.assertEqual((limits["total_tokens"], limits["max_wall_time_seconds"], limits["max_calls"]),
                         (5_453_376, 23_400, 66))


class CatalogTests(TestCase):
    def probe(self, rows, *, peer="::1", status=200, key=FIXTURE_KEY):
        with (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": key}),
              mock.patch("article_loop.inference_backends.http.client.HTTPConnection") as factory):
            conn = factory.return_value
            conn.sock.getpeername.return_value = (peer, 20128)
            response = conn.getresponse.return_value.__enter__.return_value
            response.status = status
            response.read.return_value = json.dumps({"data": rows}).encode()
            report = inspect_luna_catalog(LUNA_20128_MODELS)
            if key:
                factory.assert_called_once_with("127.0.0.1", 20128, timeout=4)
                conn.close.assert_called_once_with()
            else:
                factory.assert_not_called()
        return report, conn

    def test_local_authenticated_catalog_only_projects_exact_ids(self):
        report, conn = self.probe([{"id": model} for model in (*LUNA_20128_MODELS, "elsewhere/model")])
        self.assertEqual(report["catalog_status"], "listed")
        self.assertEqual(report["listed_models"], list(LUNA_20128_MODELS))
        self.assertNotIn(FIXTURE_KEY, repr(report))
        conn.request.assert_called_once_with("GET", "/v1/models", headers={
            "Host": "localhost:20128",
            "Authorization": "Bearer " + FIXTURE_KEY, "Accept": "application/json", "Cache-Control": "no-store",
        })

    def test_catalog_rejects_redirect_missing_exact_id_and_ambiguous_id(self):
        report, _ = self.probe([{"id": "chatgpt/gpt-5.6-luna-low"}], status=302)
        self.assertEqual(report["http_status"], 302)
        for rows in ([], [{"id": LUNA_20128_MODELS[0]}] * 2, [{"id": "chatgpt/gpt-5.6-luna-low"}]):
            report, _ = self.probe(rows)
            self.assertEqual(report["catalog_status"], "missing_or_ambiguous_model")
            self.assertEqual(report["listed_models"], [])

    def test_never_sends_credential_to_non_loopback_or_when_missing(self):
        report, conn = self.probe([], peer="192.0.2.1")
        self.assertEqual(report["catalog_status"], "peer_not_loopback")
        conn.request.assert_not_called()
        report, conn = self.probe([], key="")
        self.assertEqual(report["catalog_status"], "credential_missing")
        conn.request.assert_not_called()


class DispatchBoundaryTests(M125Base):
    def setup_candidate(self):
        candidate = document()
        candidate["max_run_cost_microunits"] = 1000
        candidate["gateway_policy"] = {"instance": "fixture-instance", "sha256": "a" * 64, "public_key": "A" * 43}
        for target in candidate["targets"].values():
            target["billing"]["max_extra_cost_per_call_microunits"] = 10
        path = self.root / GENERATION_CONTRACT
        path.parent.mkdir(parents=True)
        shutil.copy2(runner.ROOT / GENERATION_CONTRACT, path)
        routing, scope = compile_selection(candidate)
        registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
        ledger = BudgetLedger(self.root, "run-1", clock=self.clock, inference_policy=routing,
                              config_hash="b" * 64, profile=runner.PROFILE,
                              currency="USD", max_run_cost_microunits=1000,
                              limits=BudgetLimits(total_tokens=5_453_376, max_calls=66))
        backend = RemoteOpenAICompatibleBackend(project_root=self.root,
                                              structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA)
        runtime = InferenceRuntime(self.root, ledger, registry, {"remote_openai_compatible": backend})
        return runtime, backend

    def test_default_m12_authorization_respects_a_smaller_frozen_ledger(self):
        runtime, _ = self.setup_candidate()
        ledger = BudgetLedger(self.root, "smaller", clock=self.clock,
                              config_hash=runtime.ledger.config_hash, profile=runner.PROFILE,
                              limits=BudgetLimits(total_tokens=36_096))
        runner._authorize(ledger, "synthetic-plan")
        self.assertEqual(ledger._state_locked()["authorization"]["token_limit"], 36_096)

    def test_m12_authorization_can_bind_the_explicit_total(self):
        runtime, _ = self.setup_candidate()
        runner._authorize(runtime.ledger, "synthetic-plan", token_limit=5_453_376)
        self.assertEqual(runtime.ledger._state_locked()["authorization"]["token_limit"], 5_453_376)

    def test_serialized_parameters_keep_budget_and_scientific_schema(self):
        runtime, _ = self.setup_candidate()
        target = runtime.registry.target("producer")
        request = replace(self.request(context_hash="c" * 64, privacy_mode="scoped_remote"), max_output_tokens=50_000)
        compiled = runtime.compile_request(request)
        schema = transport_schema(self.root, compiled, target)
        request_body = build_openai_structured_request(
            dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, endpoint=target.endpoint, model=target.model,
            prompt=compiled.prompt, max_output_tokens=compiled.max_output_tokens,
            target_max_output_tokens=target.max_output_tokens, schema_name="luna_fixture", schema=schema,
        )
        payload = json.loads(request_body.body_bytes)
        self.assertEqual(compiled.requested_output_tokens, 50_000)
        self.assertEqual(payload["max_tokens"], 12_000)
        self.assertIn("**12000 tokens de saída**", payload["messages"][0]["content"])
        self.assertEqual(payload["response_format"]["json_schema"]["schema"], schema)
        self.assertFalse({"provider", "models", "fallback", "max_completion_tokens"} & payload.keys())

    def test_no_post_reservation_or_accepted_m13_receipt_without_wire_proof(self):
        runtime, backend = self.setup_candidate()
        request = self.request(context_hash="c" * 64, privacy_mode="scoped_remote")
        with (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": FIXTURE_KEY}),
              mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")),
              mock.patch.object(backend._opener, "open") as opener):
            for target in runtime.registry.targets.values():
                self.assertFalse(backend.preflight(target)["ready"])
                with self.assertRaises(InferenceBackendError) as rejected:
                    backend.complete(request, target)
                self.assertFalse(rejected.exception.sent)
            with self.assertRaisesRegex(InferenceBackendError, "capacity is unverified"):
                runtime.execute(request, live=True)
            opener.assert_not_called()
        self.assertEqual(runtime.ledger.status(current_cycle=0)["reservations"], [])
        self.assertEqual(runtime.store.receipts(), [])
        with self.assertRaisesRegex(InferenceIntegrityError, "upstream output ceiling"):
            validate_provider_receipt({"target_id": "producer"}, {}, {}, runtime.registry)
