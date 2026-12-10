"""Generation admission through the original adapters with an in-memory upstream."""

from dataclasses import replace
import json
import shutil

import yaml
import socket
from unittest import mock
from urllib.parse import urlsplit

from control.test_m125_inference_routing import M125Base, ROOT, scientific_payload
from control.test_inference_providers import _Response

from article_loop.budget import BudgetExceeded, BudgetLedger, BudgetLimits
from article_loop.inference import (
    GENERATION_CONTRACT, MAX_OUTPUT_TOKENS, InferenceBackendError, InferenceConfigError,
    InferenceIntegrityError, InferenceOutputError, InferenceRoutingError, InferenceRuntime,
    ModelRegistry, canonical_bytes, load_generation_contract, sha256, validate_provider_receipt,
)
from article_loop.inference_backends import (
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, LocalOpenAICompatibleBackend,
    build_ollama_native_structured_request,
)
from article_loop.inference_providers import amkl_inference_policy, inference_policy, provider_target
from scripts import local_loopback_full_cycle as runner


class SyntheticOllama:
    def __init__(self):
        self.posts = []
        self.capacity = 65_536
        self.target = None
        self.answer = {
            "message": {"content": json.dumps(scientific_payload())},
            "done": True, "done_reason": "stop", "prompt_eval_count": 20, "eval_count": 5,
        }

    def open(self, request, *, timeout):
        path = urlsplit(request.full_url).path
        if path == "/api/tags":
            reply = {"models": [{"model": self.target.model, "digest": self.target.serving.local_digest}]}
        elif path == "/api/show":
            reply = {"model_info": {"general.architecture": "fixture", "fixture.context_length": self.capacity},
                     "capabilities": ["completion"]}
        elif path == "/api/chat":
            self.posts.append(json.loads(request.data))
            reply = {"model": self.target.model, **self.answer}
        else:
            raise AssertionError(f"unexpected endpoint {path}")
        return _Response(canonical_bytes(reply))


class GenerationBudgetTests(M125Base):
    def setUp(self):
        super().setUp()
        self.upstream = SyntheticOllama()
        contract = self.root / GENERATION_CONTRACT
        contract.parent.mkdir(parents=True)
        shutil.copy(ROOT / GENERATION_CONTRACT, contract)
        _, self.contract_hash = load_generation_contract(self.root)
        block = mock.patch.object(socket.socket, "connect", side_effect=AssertionError("no live network"))
        block.start()
        self.addCleanup(block.stop)

    def setup_runtime(self, *, limit=50_000, role_limit=None, model_limit=50_000, context=65_536,
                      input_limit=15_000, budget=120_000):
        item = provider_target("ollama", target_id="prod", model="synthetic:v1",
                               independence_group="fixture", context_limit=context,
                               max_output_tokens=model_limit, accept_unverified_structured_output=True,
                               timeout_seconds=2)
        item["serving"] = {"local_digest": "c" * 64, "reported_upstream": None, "upstream": None}
        route = inference_policy([item], {"W41": ["prod"]}, privacy_mode="deny_remote")
        route["escalation"] = {"enabled": False, "max_route_attempts": 1}
        route["generation"] = {
            "contract_sha256": self.contract_hash, "max_output_tokens": limit,
            "max_input_tokens": input_limit,
            "role_max_output_tokens": {"W41": role_limit} if role_limit is not None else {},
        }
        registry = ModelRegistry(route, privacy_mode="deny_remote")
        self.upstream.target = registry.target("prod")
        ledger = BudgetLedger(self.root, "run-1", clock=self.clock, inference_policy=route, profile="cal",
                              live_enabled=True, deadline_at="2026-01-01T00:10:00Z",
                              config_hash="a" * 64, currency="USD",
                              limits=BudgetLimits(total_tokens=budget, max_calls=3, max_wall_time_seconds=60))
        ledger.authorize({
            "run_id": "run-1", "profile": "cal", "config_hash": "a" * 64,
            "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
            "token_limit": budget, "approved_at": self.clock.now_utc(), "approval_reference": "synthetic-fixture",
        })
        backend = LocalOpenAICompatibleBackend(project_root=self.root,
                                              structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA)
        backend._opener = self.upstream
        self.runtime = InferenceRuntime(self.root, ledger, registry, {item["backend_type"]: backend})

    def execute(self, requested=MAX_OUTPUT_TOKENS):
        return self.runtime.execute(replace(self.request(context_hash="d" * 64), max_output_tokens=requested),
                                    live=True)

    def reservations(self):
        return list(self.runtime.ledger._state_locked()["reservations"].values())

    def test_fifty_thousand_is_compiled_transmitted_and_audited(self):
        self.setup_runtime()
        result = self.execute()
        body, = self.upstream.posts
        self.assertEqual(body["options"], {"num_predict": 50_000, "num_ctx": 65_536, "temperature": 0})
        self.assertIn("**50000 tokens de saída**", body["messages"][0]["content"])
        self.assertEqual(body["messages"][0]["content"].count("# Orçamento de geração do modelo"), 1)
        receipt = result["receipt"]
        generation = receipt["generation"]
        self.assertEqual(sha256(body["messages"][0]["content"].encode()), receipt["prompt_hash"])
        self.assertEqual(receipt["output_tokens"], 5)
        self.assertEqual(generation["wire_output_tokens"], 50_000)
        self.assertEqual(generation["requested_output_tokens"], 50_000)
        self.assertEqual(generation["contract_sha256"], self.contract_hash)
        reservation, = self.reservations()
        self.assertEqual(reservation["estimate_tokens"], generation["estimated_input_tokens"] + 50_000)
        self.assertEqual(reservation["usage_tokens"], 25)
        self.assertEqual(reservation["inference_receipt_sha256"], receipt["receipt_hash"])
        validate_provider_receipt(receipt, result["decision"], reservation, self.runtime.registry)
        altered = dict(receipt, generation={**generation, "wire_output_tokens": 49_999})
        with self.assertRaisesRegex(InferenceIntegrityError, "forwarded ceiling"):
            validate_provider_receipt(altered, result["decision"], reservation, self.runtime.registry)
        self.assertTrue(self.execute()["replayed"])
        self.assertEqual(len(self.upstream.posts), 1)

    def test_interruption_after_output_recovers_without_second_post(self):
        self.setup_runtime()

        def interrupt(stage):
            if stage == "after_output":
                raise KeyboardInterrupt

        self.runtime.fault = interrupt
        with self.assertRaises(KeyboardInterrupt):
            self.execute()
        self.runtime.fault = None
        outcome = self.execute()
        self.assertTrue(outcome["replayed"])
        self.assertTrue(outcome["recovered_from_output"])
        self.assertEqual(len(self.upstream.posts), 1)
        self.assertEqual(self.reservations()[0]["status"], "RECONCILED")

    def test_maximum_is_enforced_in_configuration(self):
        with self.assertRaises(InferenceConfigError):
            self.setup_runtime(limit=MAX_OUTPUT_TOKENS + 1)

    def test_lower_run_limit(self):
        self.setup_runtime(limit=80)
        self.assertEqual(self.execute()["receipt"]["generation"]["effective_output_tokens"], 80)

    def test_lower_role_limit(self):
        self.setup_runtime(role_limit=60)
        self.assertEqual(self.execute()["receipt"]["generation"]["effective_output_tokens"], 60)

    def test_lower_target_limit(self):
        self.setup_runtime(model_limit=70)
        self.assertEqual(self.execute()["receipt"]["generation"]["effective_output_tokens"], 70)

    def test_output_reduced_to_remaining_context(self):
        self.setup_runtime(context=7000, model_limit=7000)
        generation = self.execute()["receipt"]["generation"]
        self.assertEqual(generation["effective_output_tokens"] + generation["estimated_input_tokens"], 7000)

    def test_incompatible_context_does_not_reserve_or_dispatch(self):
        self.setup_runtime(context=1024, model_limit=100)
        with self.assertRaisesRegex(InferenceRoutingError, "context allowance"):
            self.execute()
        self.assertEqual(self.reservations(), [])
        self.assertEqual(self.upstream.posts, [])

    def test_model_metadata_rejects_unverified_context(self):
        self.setup_runtime()
        self.upstream.capacity = 32_768
        with self.assertRaisesRegex(InferenceBackendError, "capacity is unverified"):
            self.execute()
        self.assertEqual(self.upstream.posts, [])
        self.assertEqual(self.reservations(), [])

    def test_global_budget_does_not_reserve_or_dispatch(self):
        self.setup_runtime(budget=200)
        with self.assertRaises(BudgetExceeded):
            self.execute()
        self.assertEqual(self.reservations(), [])
        self.assertEqual(self.upstream.posts, [])

    def test_discarded_parameter_blocks_before_reservation(self):
        self.setup_runtime()

        def discard(**kwargs):
            result = build_ollama_native_structured_request(**kwargs)
            body = json.loads(result.body_bytes)
            body["options"].pop("num_predict")
            return replace(result, body_bytes=canonical_bytes(body))

        with mock.patch("article_loop.inference_backends.build_ollama_native_structured_request", side_effect=discard):
            with self.assertRaisesRegex(InferenceBackendError, "serialized generation limit"):
                self.execute()
        self.assertEqual(self.reservations(), [])
        self.assertEqual(self.upstream.posts, [])

    def reject(self, expected, status):
        with self.assertRaisesRegex(InferenceOutputError, expected):
            self.execute()
        receipt, = self.runtime.store.receipts()
        self.assertIsNone(receipt["output_sha256"])
        self.assertIsNone(self.runtime.store.output_for_call(receipt["call_id"]))
        self.assertEqual(self.reservations()[0]["status"], status)
        self.assertEqual(len(self.upstream.posts), 1)
        return receipt

    def test_length_with_truncated_json_is_charged_and_never_published(self):
        self.setup_runtime(limit=80)
        self.upstream.answer.update(message={"content": '{"scope":'}, done_reason="length", eval_count=80)
        receipt = self.reject("COMPLETION_INCOMPLETE", "RECONCILED")
        self.assertEqual(receipt["output_tokens"], 80)
        self.assertEqual(receipt["provider_evidence"]["backend_finish_reason"], "length")
        self.assertEqual(self.reservations()[0]["usage_tokens"], 100)

    def test_length_with_complete_json_is_also_rejected(self):
        self.setup_runtime(limit=80)
        self.upstream.answer.update(done_reason="length", eval_count=80)
        self.reject("COMPLETION_INCOMPLETE", "RECONCILED")

    def test_malformed_json_with_stop_is_schema_invalid(self):
        self.setup_runtime()
        self.upstream.answer["message"] = {"content": '{"scope":'}
        self.assertEqual(self.reject("schema", "RECONCILED")["finish_reason"], "schema_invalid")

    def test_missing_consumption_keeps_reservation_uncertain(self):
        self.setup_runtime()
        self.upstream.answer.pop("eval_count")
        self.reject("USAGE_UNAVAILABLE", "UNCERTAIN")

    def test_contradictory_consumption_keeps_reservation_uncertain(self):
        self.setup_runtime()
        self.upstream.answer["prompt_eval_count"] = 50_000
        receipt = self.reject("USAGE_CONTRADICTORY", "UNCERTAIN")
        self.assertEqual(receipt["input_tokens"], 50_000)
        self.assertEqual(self.runtime.reconcile_interrupted()["unresolved"], [receipt["call_id"]])

    def test_three_cycle_preflight_totals_and_role_overrides(self):
        document = yaml.safe_load((ROOT / "docs/examples/amkl-inference-local.yaml").read_bytes())
        document["generation"] = {
            "max_input_tokens": 5000, "max_output_tokens": 100,
            "role_max_output_tokens": {"juror-math": 60, "W41": 80},
        }
        policy, scope = amkl_inference_policy(document, contract_sha256=self.contract_hash)
        registry = ModelRegistry(policy)
        limits = {name: 1_000_000 for name in ("total_tokens", "per_cycle_tokens",
                  "per_department_tokens", "per_role_tokens", "per_model_tokens", "max_calls")}
        plan = {"max_cycles": 3}
        estimate = runner._generation_schedule(registry, scope, plan, limits)
        self.assertEqual(estimate, {"cycles": 3, "calls": 66, "tokens": (22 * 5100 - 100) * 3})
        limits["total_tokens"] = estimate["tokens"] - 1
        with self.assertRaisesRegex(runner.LocalCycleError, "total_tokens"):
            runner._generation_schedule(registry, scope, plan, limits)
        limits["total_tokens"] += 1
        limits["max_calls"] = 65
        with self.assertRaisesRegex(runner.LocalCycleError, "max_calls"):
            runner._generation_schedule(registry, scope, plan, limits)
