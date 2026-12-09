"""OpenRouter Luna with the original HTTP adapter and an in-memory upstream."""

from copy import deepcopy
from dataclasses import replace
import json
import os
import shutil
import socket
from unittest import mock
from urllib.parse import urlsplit

import yaml

from control.test_m125_inference_routing import M125Base, ROOT, scientific_payload
from control.test_inference_providers import _Response
from article_loop import openrouter_generation as openrouter
from article_loop.budget import BudgetAuthorizationError, BudgetLedger, BudgetLimits
from article_loop.inference import (
    GENERATION_CONTRACT, InferenceBackendError, InferenceConfigError, InferenceIntegrityError,
    InferenceOutputError, InferenceRuntime, ModelRegistry, canonical_bytes, load_generation_contract,
    sha256, validate_provider_receipt,
)
from article_loop.inference_backends import OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, RemoteOpenAICompatibleBackend
from article_loop.inference_providers import amkl_inference_policy
from scripts import local_loopback_full_cycle as runner


PROFILE = ROOT / "docs/examples/amkl-inference-openrouter-luna.yaml"


class SyntheticOpenRouter:
    def __init__(self):
        self.requests = []
        self.mutate_catalog = lambda entry: None
        self.mutate_key = lambda key: None
        self.mutate_completion = lambda reply: None

    def open(self, request, *, timeout):
        assert urlsplit(request.full_url).hostname == "openrouter.ai"
        assert request.get_header("Authorization") == "Bearer synthetic-key-only-for-tests"
        self.requests.append(request)
        path = urlsplit(request.full_url).path
        if path.endswith("/endpoints"):
            model = path.removeprefix("/api/v1/models/").removesuffix("/endpoints")
            review = model == openrouter.OPENROUTER_REVIEWER
            entry = {
                "name": "OpenAI | " + openrouter.SNAPSHOTS[model], "model_id": model,
                "tag": "openai", "provider_name": "OpenAI", "service_tier": None, "status": 0,
                "context_length": 1_050_000, "max_prompt_tokens": 922_000, "max_completion_tokens": 128_000,
                "supported_parameters": ["max_tokens", "response_format", "structured_outputs", "reasoning"],
                "pricing": {
                    "prompt": "0.0000002" if review else "0.0000001",
                    "completion": "0.0000012" if review else "0.0000005",
                    "input_cache_write": "0.00000025" if review else "0.000000125",
                    "input_cache_read": "0.00000002" if review else "0.00000001",
                },
            }
            self.mutate_catalog(entry)
            reply = {"data": {"id": model, "endpoints": [entry]}}
        elif path == "/api/v1/key":
            info = {"limit": 2, "limit_remaining": 2, "limit_reset": None, "include_byok_in_limit": True}
            self.mutate_key(info)
            reply = {"data": info}
        elif path == "/api/v1/chat/completions":
            assert request.get_method() == "POST"
            assert request.get_header("X-openrouter-metadata") == "enabled"
            model = json.loads(request.data)["model"]
            reply = {
                "id": "gen-test", "model": model, "service_tier": "default",
                "choices": [{"message": {"content": json.dumps(scientific_payload())}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 5, "total_tokens": 25,
                          "completion_tokens_details": {"reasoning_tokens": 3}, "cost": 0.00001},
                "openrouter_metadata": {
                    "requested": model, "attempt": 1, "is_byok": False,
                    "endpoints": {"total": 1, "available": [{"provider": "OpenAI", "model": model, "selected": True}]},
                },
            }
            self.mutate_completion(reply)
        else:
            raise AssertionError(f"unexpected request: {path}")
        response = _Response(canonical_bytes(reply))
        response.status = 200
        return response


class OpenRouterGenerationTests(M125Base):
    def setUp(self):
        super().setUp()
        contract = self.root / GENERATION_CONTRACT
        contract.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / GENERATION_CONTRACT, contract)
        _, self.contract_hash = load_generation_contract(self.root)
        self.profile = yaml.safe_load(PROFILE.read_text())
        self.upstream = SyntheticOpenRouter()
        self.enterContext(mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network blocked")))
        self.enterContext(mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "synthetic-key-only-for-tests"}))

    def setup_runtime(self, authorized=True):
        self.profile["generation"]["role_max_output_tokens"].pop("W41")
        route, self.scope = amkl_inference_policy(self.profile, contract_sha256=self.contract_hash)
        registry = ModelRegistry(route, privacy_mode="scoped_remote")
        ledger = BudgetLedger(
            self.root, "run-1", clock=self.clock, inference_policy=route, profile="cal",
            live_enabled=True, deadline_at="2026-01-01T01:00:00Z",
            config_hash="a" * 64, currency="USD", max_run_cost_microunits=2_000_000,
            limits=BudgetLimits(total_tokens=120_000, max_calls=2, max_wall_time_seconds=1000),
        )
        if authorized:
            ledger.authorize({
                "run_id": "run-1", "profile": "cal", "config_hash": "a" * 64,
                "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
                "token_limit": 120_000, "approved_at": self.clock.now_utc(), "approval_reference": "fixture",
                "max_run_cost_microunits": 2_000_000, "currency": "USD",
            })
        self.backend = RemoteOpenAICompatibleBackend(
            project_root=self.root, structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        )
        self.backend._opener = self.upstream
        self.runtime = InferenceRuntime(self.root, ledger, registry, {"remote_openai_compatible": self.backend})

    def execute(self, cap=50_000):
        request = replace(self.request(context_hash="d" * 64, privacy_mode="scoped_remote"),
                          max_output_tokens=cap)
        return self.runtime.execute(request, live=True)

    def reservations(self):
        return list(self.runtime.ledger._state_locked()["reservations"].values())

    def test_body_receipt_and_m12_reconcile_at_50000(self):
        self.setup_runtime()
        result = self.execute()
        self.assertEqual([item.get_method() for item in self.upstream.requests], ["GET", "GET", "POST"])
        sent = self.upstream.requests[-1].data
        body = json.loads(sent)
        self.assertIn("**50000 tokens de saída**", body["messages"][0]["content"])
        self.assertEqual(body["max_tokens"], 50000)
        self.assertEqual(body["response_format"]["json_schema"]["strict"], True)
        self.assertEqual(body["provider"]["only"], ["openai"])
        self.assertEqual(body["provider"]["order"], ["openai"])
        self.assertIs(body["provider"]["allow_fallbacks"], False)
        self.assertIs(body["provider"]["require_parameters"], True)
        self.assertEqual(body["service_tier"], "default")
        receipt = result["receipt"]
        generation = receipt["generation"]
        self.assertEqual(generation["reasoning_tokens"], 3)
        self.assertEqual(generation["openrouter"]["request_body_sha256"], sha256(sent))
        self.assertEqual(generation["openrouter"]["generation_id"], "gen-test")
        reservation, = self.reservations()
        self.assertEqual(reservation["estimate_tokens"], 2 * generation["estimated_input_tokens"] + 50_000)
        self.assertEqual(reservation["usage_tokens"], 25)
        self.assertEqual(reservation["inference_receipt_sha256"], receipt["receipt_hash"])
        validate_provider_receipt(receipt, result["decision"], reservation, self.runtime.registry)
        tampered = deepcopy(receipt)
        tampered["generation"]["openrouter"]["model_output_tokens"] = 49_999
        with self.assertRaisesRegex(InferenceIntegrityError, "OpenRouter generation evidence"):
            validate_provider_receipt(tampered, result["decision"], reservation, self.runtime.registry)
        self.assertTrue(self.execute()["replayed"])
        self.assertEqual(len(self.upstream.requests), 3)

    def test_reviewer_support_and_low_wire_configuration(self):
        self.setup_runtime()
        target = self.runtime.registry.target("reviewer")
        capacity = self.backend.verify_openrouter_generation(
            target, input_tokens=32_768, output_tokens=50_000, run_cost=2_000_000, required_cost=1_562_304,
        )
        self.assertEqual(capacity["model_output_tokens"], 128_000)
        from article_loop.inference_backends import build_openai_structured_request
        wire = build_openai_structured_request(
            dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, endpoint=target.endpoint,
            model=target.model, prompt="fixture", max_output_tokens=24000,
            target_max_output_tokens=target.max_output_tokens, schema_name="fixture",
            schema={"type": "object"}, openrouter_upstream=target.serving.upstream, openrouter_luna=target,
        )
        self.assertEqual(json.loads(wire.body_bytes)["reasoning"], {"effort": "low", "exclude": True})

    def test_foreign_model_or_swapped_role_is_rejected(self):
        for model in ("other/gpt-6-luna", "openai/gpt-5.6-luna"):
            with self.subTest(model=model):
                invalid = deepcopy(self.profile)
                invalid["targets"]["producer"]["model"] = model
                with self.assertRaisesRegex(InferenceConfigError, "pinned Luna model"):
                    amkl_inference_policy(invalid, contract_sha256=self.contract_hash)

    def test_absent_authorization_blocks_even_metadata(self):
        self.setup_runtime(authorized=False)
        with self.assertRaises(BudgetAuthorizationError):
            self.execute()
        self.assertEqual(self.upstream.requests, [])

    def test_output_capability_or_parameter_missing_blocks_before_post(self):
        self.setup_runtime()
        for mutation in (
            lambda entry: entry.update(max_completion_tokens=49_999),
            lambda entry: entry["supported_parameters"].remove("reasoning"),
            lambda entry: entry["pricing"].update(input_cache_write="0.0000002"),
        ):
            self.upstream.mutate_catalog = mutation
            with self.assertRaisesRegex(InferenceBackendError, "capacity, price or key limit"):
                self.execute()
        self.assertTrue(all(item.get_method() == "GET" for item in self.upstream.requests))
        self.assertEqual(self.reservations(), [])

    def test_insufficient_or_unbounded_key_blocks_before_post(self):
        self.setup_runtime()
        for changes in ({"limit_remaining": 0.001}, {"limit": None}, {"limit_reset": "daily"}):
            self.upstream.mutate_key = lambda key: key.update(changes)
            with self.assertRaisesRegex(InferenceBackendError, "capacity, price or key limit"):
                self.execute()
        self.assertTrue(all(item.get_method() == "GET" for item in self.upstream.requests))
        self.assertEqual(self.reservations(), [])

    def test_truncation_and_invalid_schema_are_receipted_without_output(self):
        self.setup_runtime()
        for reason, error in (("length", "COMPLETION_INCOMPLETE"), ("stop", "schema")):
            self.upstream.mutate_completion = lambda reply: reply["choices"][0].update(
                finish_reason=reason, message={"content": '{"scope":'},
            )
            with self.assertRaisesRegex(InferenceOutputError, error):
                self.execute(cap=100 if reason == "length" else 101)
        self.assertEqual([item["status"] for item in self.reservations()], ["RECONCILED", "RECONCILED"])
        self.assertTrue(all(item["output_sha256"] is None for item in self.runtime.store.receipts()))

    def test_unexpected_upstream_retry_is_uncertain_and_stops(self):
        self.setup_runtime()
        self.upstream.mutate_completion = lambda reply: reply["openrouter_metadata"].update(attempt=2)
        with self.assertRaisesRegex(InferenceBackendError, "routing evidence"):
            self.execute()
        self.assertEqual(self.reservations()[0]["status"], "UNCERTAIN")
        self.assertEqual(len(self.upstream.requests), 3)

    def test_schedule_and_wall_time_bound(self):
        route, scope = amkl_inference_policy(self.profile, contract_sha256=self.contract_hash)
        registry = ModelRegistry(route)
        limits = {"max_calls": 66, **scope["generation_budget"]}
        result = runner._generation_schedule(registry, scope, {"max_cycles": 3}, limits)
        self.assertEqual(result, {"calls": 66, "cycles": 3, "tokens": 5_453_376,
                                  "call_timeouts_seconds": 21_240, "reserved_cost_microunits": 1_562_304})
        with self.assertRaisesRegex(runner.LocalCycleError, "max_wall_time_seconds"):
            runner._generation_schedule(registry, scope, {"max_cycles": 3},
                                        {**limits, "max_wall_time_seconds": 3600})
        del self.profile["generation_budget"]["max_wall_time_seconds"]
        with self.assertRaisesRegex(InferenceConfigError, "explicit wall"):
            amkl_inference_policy(self.profile, contract_sha256=self.contract_hash)
