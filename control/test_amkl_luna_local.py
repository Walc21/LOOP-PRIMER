"""Offline coverage of the optional Luna acceptance limit and subscription proof."""

from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import socket
import time
from unittest import TestCase, mock
from urllib.request import Request

import yaml

from control import test_amkl_gateway_policy as signed_fixture
from control.test_m125_inference_routing import M125Base, scientific_payload
from article_loop.budget import BudgetExceeded, BudgetLedger, BudgetLimits, BudgetStateError
from article_loop.gateway_evidence import (
    LUNA_20128_ENDPOINT, LUNA_MAX_RUN_COST_MICROUNITS, LUNA_UPSTREAM, digest,
)
from article_loop.inference import (
    InferenceBackendError, InferenceConfigError, InferenceIntegrityError, InferenceOutputError,
    InferenceRuntime, LUNA_GENERATION_CONTRACT, ModelRegistry, load_generation_contract,
    canonical_bytes, sha256, transport_schema, validate_provider_receipt,
)
from article_loop.inference_providers import AMKL_REVIEW_ROLES, AMKL_WORKER_ROLES, amkl_inference_policy
from article_loop.routed_evaluation import META_PROMPT_VERSION
from control.test_amkl_gateway_policy import INSTANCE, encoded, json_bytes, wire_headers
from control.test_amkl_luna_20128 import LUNA_20128_MODELS
from control.test_inference_providers import SECRET, _Response
from article_loop.evaluation import DIMENSIONS
from scripts import local_loopback_full_cycle as runner


PROFILE = runner.ROOT / "docs/examples/amkl-inference-omniroute-luna-local.yaml"
CALL_RESERVE = 151_515


class ProfileTests(TestCase):
    def test_budget_and_distinct_evidence_for_all_six_gateways_checks(self):
        with (mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")),
              mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=False)):
            report = runner.inspect_luna(PROFILE)
        self.assertEqual(report["generation_schedule"], {
            "cycles": 3, "calls": 66, "tokens": 5_453_376, "inference_timeout_seconds": 21_240,
            "max_reserved_cost_microunits": 9_999_990,
        })
        self.assertEqual(report["operator_cost_ceiling_microunits"], LUNA_MAX_RUN_COST_MICROUNITS)
        for target in report["targets"].values():
            self.assertFalse(target["ready"])
            self.assertEqual(target["upstream_output_ceiling"], "unsupported_operator_accepted")
            self.assertEqual(target["context_capacity"], "declared_unverified")
            self.assertEqual(target["quota_independence"], "unverified_operator_accepted")
            self.assertTrue({"gateway_namespace_required", "gateway_model_policy_unverified",
                             "gateway_cost_ceiling_unverified"} <= set(target["blockers"]))
            self.assertFalse({"gateway_output_ceiling_unsupported", "generation_capacity_unverified",
                              "gateway_quota_groups_unverified"} & set(target["blockers"]))

    def test_direct_preparation_still_requires_gateway_isolation(self):
        with (mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")),
              mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=False),
              mock.patch.object(runner, "_source_pdf") as read_source,
              self.assertRaisesRegex(runner.LocalCycleError, "gateway_namespace_required")):
            runner.prepare(_legacy_pdf=True, inference_config=PROFILE, amkl_config=PROFILE, amkl_cycles=3,
                           math_policy=PROFILE)
        read_source.assert_not_called()

    def test_exact_model_groups_subscription_endpoint_and_no_fallback(self):
        document = yaml.safe_load(PROFILE.read_bytes())
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        cases = (
            ((), "endpoint", LUNA_20128_ENDPOINT.replace("localhost", "127.0.0.1")),
            ((), "credential_env", "OTHER_KEY"),
            ((), "max_run_cost_microunits", LUNA_MAX_RUN_COST_MICROUNITS + 1),
            ((), "max_run_cost_microunits", False),
            (("roles",), "juror-math", "producer"),
            (("operational_limits",), "max_retries", 1),
            (("operational_limits",), "max_concurrency", 2),
            (("targets", "reviewer"), "model", "chatgpt/other-reviewer-low"),
            (("targets", "reviewer"), "model", "openai/gpt-5.6-luna"),
            (("targets", "reviewer"), "fallback_target", "producer"),
            (("targets", "producer", "billing"), "max_extra_cost_per_call_microunits", LUNA_MAX_RUN_COST_MICROUNITS + 1),
            (("targets", "producer", "billing"), "regime", "unknown"),
            ((), "remote_context_roles", []),
        )
        for parents, field, value in cases:
            candidate = deepcopy(document)
            node = candidate
            for name in parents:
                node = node[name]
            node[field] = value
            with self.subTest(parents=parents, field=field, value=value):
                with self.assertRaises(InferenceConfigError):
                    amkl_inference_policy(candidate, contract_sha256=contract)
        routing, _ = amkl_inference_policy(document, contract_sha256=contract)
        self.assertTrue(ModelRegistry(routing).luna_local_generation)
        unrelated = deepcopy(routing)
        unrelated["role_routes"]["W11"]["targets"] = ["reviewer"]
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(unrelated)


    def test_plan_rejects_per_call_reserves_that_sum_to_over_ten_dollars(self):
        document = yaml.safe_load(PROFILE.read_bytes())
        for target in document["targets"].values():
            target["billing"]["max_extra_cost_per_call_microunits"] = CALL_RESERVE + 1
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        routing, scope = amkl_inference_policy(document, contract_sha256=contract)
        limits = runner._configured_limits(scope, 66, 3)
        with self.assertRaisesRegex(runner.LocalCycleError, "planned calls exceed the frozen monetary limit"):
            runner._generation_schedule(ModelRegistry(routing), scope, {"max_cycles": 3}, limits)


class LocalLunaTransportTests(M125Base):
    # Reuse the historical Ed25519 fixture helpers, with a different manifest.
    run_openssl = staticmethod(signed_fixture.SignedGatewayTests.run_openssl)
    sign = signed_fixture.SignedGatewayTests.sign

    def setUp(self):
        super().setUp()
        for patch in (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}),
                      mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True),
                      # ADR-072: the catalog check has its own tests; here the gateway is available.
                      mock.patch("article_loop.inference_backends.inspect_luna_catalog",
                                 return_value={"catalog_status": "listed"}),
                      mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))):
            patch.start()
            self.addCleanup(patch.stop)
        self.prefix = self.root
        self.key = self.root / "synthetic-key"
        self.run_openssl("genpkey", "-algorithm", "ED25519", "-out", self.key)
        public = self.run_openssl("pkey", "-in", self.key, "-pubout", "-outform", "DER")
        self.public_key = encoded(public[-32:])
        path = self.root / LUNA_GENERATION_CONTRACT
        path.parent.mkdir(parents=True)
        shutil.copyfile(runner.ROOT / LUNA_GENERATION_CONTRACT, path)
        _, self.contract = load_generation_contract(self.root, luna_local=True)
        self.usage = {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18,
                      "completion_tokens_details": {"reasoning_tokens": 3}, "cost": 999}
        self.cost = 0
        self.finish_reason = "stop"
        self.null_content = False
        self.posts = []
        self.response_override = None
        self.post_bytes = []
        self.same_channel_status = 200
        self.status = 200
        self.evaluator = False

    def configure(self, *, billing=None, run_cap=LUNA_MAX_RUN_COST_MICROUNITS, call_cap=CALL_RESERVE,
                  models=LUNA_20128_MODELS, signed_models=None):
        if billing is None:
            billing = self.bounded_billing(cap=call_cap)
        self.manifest = json_bytes({
            "version": 3, "instance": INSTANCE, "endpoint": LUNA_20128_ENDPOINT,
            "models": list(models if signed_models is None else signed_models),
            "upstream": LUNA_UPSTREAM, "provider": "chatgpt",
            "fallback": False, "substitution": False, "retries": 0, "upstream_proxy": False,
            "upstream_identity": "response.model", "idempotency": "required",
            "build_sha256": "a" * 64, "output_token_limit": None,
            "usage_source": "upstream_reported_only", "billing": billing,
        })
        document = yaml.safe_load(PROFILE.read_bytes())
        document["max_run_cost_microunits"] = run_cap
        self.models = models
        for target_id, model in zip(("producer", "reviewer"), models):
            document["targets"][target_id].update(model=model, independence_group=model.removeprefix("chatgpt/"))
        for target in document["targets"].values():
            target["billing"]["max_extra_cost_per_call_microunits"] = call_cap
        document["gateway_policy"] = {"instance": INSTANCE, "sha256": digest(self.manifest),
                                      "public_key": self.public_key}
        routing, scope = amkl_inference_policy(document, contract_sha256=self.contract)
        registry = ModelRegistry(routing, privacy_mode="scoped_remote")
        self.backend = runner._backends(self.root, registry)["remote_openai_compatible"]
        self.backend._opener = mock.Mock()
        self.backend._opener.open.side_effect = self.respond
        ledger = BudgetLedger(
            self.root, "run-1", clock=self.clock, inference_policy=routing, profile=runner.PROFILE,
            config_hash="b" * 64, live_enabled=True, deadline_at="2026-01-01T00:10:00Z",
            currency="USD", max_run_cost_microunits=run_cap,
            limits=BudgetLimits(**runner._configured_limits(scope, 66, 3)),
        )
        runner._authorize(ledger, "synthetic-luna", token_limit=5_453_376)
        self.runtime = InferenceRuntime(self.root, ledger, registry,
                                        {"remote_openai_compatible": self.backend}, clock=self.clock)
        self.connection = mock.Mock()
        self.connection.request.side_effect = self.send
        replacement = mock.patch("article_loop.inference_backends.http.client.HTTPConnection",
                                 return_value=self.connection)
        replacement.start()
        self.addCleanup(replacement.stop)
        self.request_value = replace(self.request(context_hash="c" * 64, privacy_mode="scoped_remote"),
                                     max_output_tokens=50_000)

    def send(self, method, path, body=None, headers=None):
        request = Request("http://127.0.0.1:20128" + path, data=body, headers=headers, method=method)
        response = self.respond(request)
        if method == "OPTIONS":
            response.status = self.same_channel_status
        self.connection.getresponse.return_value = response

    def respond(self, request, **_):
        if request.get_method() == "OPTIONS":
            self.assertIsNone(request.get_header("Authorization"))
            proof = self.sign({
                "kind": "amkl-policy", "challenge": request.get_header("X-omniroute-amkl-challenge"),
                "policy": encoded(self.manifest), "issued_at_ms": time.time_ns() // 1_000_000,
            })
            response = _Response(json_bytes(proof))
            response.status, response.will_close = 200, False
            return response
        self.posts.append(json.loads(request.data))
        self.post_bytes.append(request.data)
        self.assertEqual(request.selector, "/v1/chat/completions")
        self.assertEqual(request.get_header("Host"), "localhost:20128")
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertEqual(request.get_header("Accept"), "application/json")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("X-omniroute-amkl-policy"), digest(self.manifest))
        self.assertEqual(request.get_header("Authorization"), "Bearer " + SECRET)
        model = self.models[self.evaluator]
        native = model.removeprefix("chatgpt/")
        accepted = self.status == 200
        if self.evaluator:
            payload = {
                "dimension_scores": [{dim: score for dim in DIMENSIONS} for score in (3, 5)],
                "outcome": "winner", "winner_neutral_id": "B", "correctness_math_pass": [True, True],
                "evidence_locators": ["B/document_0000.tex"],
            }
        else:
            payload = scientific_payload()
        envelope = {
            "object": "chat.completion", "model": native, "usage": self.usage,
            "choices": [{"index": 0, "finish_reason": self.finish_reason,
                         "message": {"role": "assistant", "content": None if self.null_content else json.dumps(payload)}}],
        } if accepted else {"error": {"code": "synthetic"}}
        body = self.response_override(envelope) if self.response_override else json_bytes(envelope)
        proof = self.sign({
            "kind": "amkl-receipt", "version": 4, "instance": INSTANCE, "policy_sha256": digest(self.manifest),
            "upstream_destination": LUNA_UPSTREAM, "request_body_sha256": digest(request.data),
            "request_key_sha256": digest(request.get_header("Idempotency-key").encode()),
            "requested_model": model, "transport_model": native, "upstream_model": native if accepted else None,
            "upstream_model_declarations": [native] if accepted else [], "served_model": native if accepted else None,
            "provider": "chatgpt", "upstream_http_status": self.status, "gateway_http_status": self.status,
            "upstream_body_sha256": "b" * 64, "normalized_body_sha256": digest(body),
            "verification": "accepted" if accepted else "rejected",
            "reason": None if accepted else "amkl_upstream_http_error", "output_token_limit": None,
            "upstream_request_sha256": "c" * 64, "incremental_cost_microunits": self.cost,
        })
        response = _Response(body)
        response.status = self.status
        response.headers = wire_headers(x_omniroute_amkl_signed_receipt=encoded(json_bytes(proof)),
                                        x_omniroute_provider="chatgpt", x_omniroute_model=native)
        return response

    def reservation(self):
        items = self.runtime.ledger._state_locked()["reservations"]
        self.assertEqual(len(items), 1)
        return next(iter(items.values()))

    def verify_m13(self, receipt):
        validate_provider_receipt(receipt, self.runtime.store.routes()[0],
                                  self.reservation(), self.runtime.registry)

    def test_accepted_receipt_preserves_both_identities_and_local_controls(self):
        self.configure()
        outcome = self.runtime.execute(self.request_value, live=True)
        receipt = outcome["receipt"]
        self.verify_m13(receipt)
        self.assertEqual(receipt["schema_version"], "1.7.0")
        self.assertEqual(receipt["generation"]["effective_output_tokens"], 12_000)
        self.assertIsNone(receipt["generation"]["wire_output_parameter"])
        self.assertIsNone(receipt["generation"]["model_context_tokens"])
        self.assertEqual(receipt["generation"]["declared_context_tokens"], 82_768)
        self.assertEqual(receipt["provider_evidence"]["served_upstream"], "chatgpt")
        self.assertEqual(receipt["provider_evidence"]["served_model"], "gpt-6-luna")
        self.assertEqual(receipt["cost_microunits"], 0)
        post, = self.posts
        self.assertEqual(post["model"], LUNA_20128_MODELS[0])
        self.assertTrue(post["response_format"]["json_schema"]["strict"])
        self.assertEqual(set(post), {"model", "messages", "response_format", "stream"})
        prompt = post["messages"][0]["content"]
        self.assertIn("**12000 tokens de saída**", prompt)
        self.assertIn("Não há\nquantidade mínima", prompt)
        self.assertIn("não aplica um\nteto de geração por chamada", prompt)
        forged = deepcopy(receipt)
        forged["generation"]["declared_context_tokens"] = 1
        with self.assertRaises(InferenceIntegrityError):
            self.verify_m13(forged)
        self.assertTrue(self.runtime.execute(self.request_value, live=True)["replayed"])
        self.assertEqual(len(self.posts), 1)

    def test_signed_luna_route_uses_the_frozen_model_selection(self):
        models = ("chatgpt/fixture-production", "chatgpt/fixture-review")
        self.configure(models=models)
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        self.assertEqual(receipt["model"], models[0])
        self.assertEqual(self.posts[0]["model"], models[0])
        self.verify_m13(receipt)

    def test_signed_luna_route_rejects_a_different_model_set(self):
        models = ("chatgpt/fixture-production", "chatgpt/fixture-review")
        self.configure(models=models, signed_models=LUNA_20128_MODELS)
        with self.assertRaisesRegex(InferenceBackendError, "preflight blocked"):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.posts, [])
        self.assertEqual(self.runtime.ledger.status()["reservations"], [])

    def test_evaluator_receipt_binds_the_reviewer_without_a_reasoning_alias(self):
        self.configure()
        self.evaluator = True
        shutil.copyfile(runner.ROOT / "config/schemas/jury-verdict.schema.json",
                        self.root / "config/schemas/jury-verdict.schema.json")
        context = {
            "input_sha256": "c" * 64,
            "envelope": {
                "schema_version": "1.1.0", "comparison_id": "synthetic-comparison", "juror_id": "juror-math",
                "candidate_neutral_ids": ["A", "B"], "content_hashes": ["a" * 64, "b" * 64],
                "presentation_order": ["A", "B"], "order_seed": 1, "rubric_version": "v1",
                "submitted_at": self.clock.now_utc(),
            },
        }
        request = replace(self.evaluator_request(), context_hash="c" * 64, privacy_mode="scoped_remote",
                          max_output_tokens=50_000, producer_target="producer",
                          producer_group="gpt-6-luna", producer_model=LUNA_20128_MODELS[0],
                          judgment_context=canonical_bytes(context).decode())
        receipt = self.runtime.execute(request, live=True)["receipt"]
        self.verify_m13(receipt)
        self.assertEqual(receipt["schema_version"], "1.8.0")
        self.assertEqual(receipt["actor_id"], "juror-math")
        self.assertEqual(receipt["model"], LUNA_20128_MODELS[1])
        self.assertEqual(receipt["generation"]["effective_output_tokens"], 24_000)
        self.assertEqual(len(self.posts), 1)

    def test_exact_http_body_and_observed_envelopes_for_every_routed_role(self):
        self.configure()
        fixtures = json.loads((Path(__file__).parent / "fixtures/omniroute-luna-diagnostics.json").read_bytes())
        for name in ("jury-verdict.schema.json", "meta-verdict.schema.json"):
            shutil.copyfile(runner.ROOT / "config/schemas" / name, self.root / "config/schemas" / name)

        self.assertEqual(sum(row["usage"]["total_tokens"] for model in fixtures.values()
                             for row in model.values()), 154)

        requests = [replace(self.request_value, role_id=role, department_id=f"S{role[1]}0")
                    for role in AMKL_WORKER_ROLES]
        for actor, route in AMKL_REVIEW_ROLES.items():
            request = self.evaluator_request(routing_role_id=route)
            if actor == "meta-reviewer":
                request = replace(request, actor_id=actor, requested_output_schema="meta-verdict.schema.json",
                                  prompt_version=META_PROMPT_VERSION)
            requests.append(replace(request, actor_id=actor, context_hash="c" * 64, privacy_mode="scoped_remote",
                                    max_output_tokens=50_000, producer_group="gpt-6-luna",
                                    producer_model=LUNA_20128_MODELS[0]))

        for request in requests:
            with self.subTest(role=request.actor_id or request.role_id):
                self.evaluator = request.actor_kind == "evaluator"
                compiled = self.runtime.compile_request(request)
                decision = self.runtime.router.route(compiled)
                target = self.runtime.registry.target(decision.target_id)
                self.assertEqual(target.model, LUNA_20128_MODELS[self.evaluator])
                self.assertIsNone(target.fallback_target)
                schema_name = compiled.requested_output_schema.removesuffix(".schema.json").replace("-", "_")
                expected = {
                    "model": target.model,
                    "messages": [{"role": "user", "content": compiled.prompt}],
                    "stream": False,
                    "response_format": {"type": "json_schema", "json_schema": {
                        "name": schema_name, "strict": True, "schema": transport_schema(self.root, compiled, target),
                    }},
                }
                # Feed both observed response shapes through the one Chat Completions parser.
                # Scientific payload acceptance is covered by the separate M12/M13 tests.
                for kind, envelope in fixtures[target.model].items():
                    self.response_override = lambda _, envelope=envelope: json_bytes(envelope)
                    result = self.backend.complete(compiled, target)
                    self.assertEqual(self.post_bytes[-1], json.dumps(
                        expected, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode())
                    self.assertNotIn(SECRET.encode(), self.post_bytes[-1])
                    self.assertEqual(result.response, envelope["choices"][0]["message"]["content"])
                    if kind == "json_schema":
                        self.assertEqual(json.loads(result.response), {"status": "OK"})
                    self.assertEqual(result.finish_reason, "stop")
                    self.assertEqual(result.input_tokens + result.output_tokens, envelope["usage"]["total_tokens"])
                self.connection.sock.settimeout.assert_called_with(target.timeout_seconds)
                with self.assertRaises(InferenceBackendError) as error:
                    self.backend.admit_generation(replace(compiled, estimate_tokens=len(self.post_bytes[-1]) - 1), target)
                self.assertFalse(error.exception.sent)

    def test_empty_scientific_content_and_invalid_json_are_reconciled_but_rejected(self):
        self.configure()
        for index, content in enumerate(("", "{")):
            with self.subTest(content=content):
                def invalid_content(envelope):
                    envelope["choices"][0]["message"]["content"] = content
                    return json_bytes(envelope)

                self.response_override = invalid_content
                request = replace(self.request_value, task_id=f"invalid-content-{index}")
                with self.assertRaises(InferenceOutputError):
                    self.runtime.execute(request, live=True)
        receipts = self.runtime.store.receipts()
        self.assertEqual(len(receipts), 2)
        for receipt in receipts:
            self.assertEqual(receipt["finish_reason"], "schema_invalid")
            self.assertIsNone(receipt["output_sha256"])
        self.assertEqual({row["status"] for row in self.runtime.ledger._state_locked()["reservations"].values()},
                         {"RECONCILED"})

    def test_unexpected_responses_api_envelope_cannot_publish_as_chat_completion(self):
        self.configure()

        def responses_envelope(envelope):
            envelope["object"] = "response"
            envelope["status"] = "completed"
            envelope["output"] = [{"type": "message", "role": "assistant",
                                   "content": [{"type": "output_text", "text": "{}"}]}]
            # Include a valid-looking `choices` projection too.
            return json_bytes(envelope)

        self.response_override = responses_envelope
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_COMPLETION_INCOMPLETE"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(self.reservation()["status"], "RECONCILED")

    def test_invalid_outer_json_leaves_no_scientific_receipt(self):
        self.configure()
        compiled = self.runtime.compile_request(self.request_value)
        self.response_override = lambda _: b""
        with self.assertRaises(InferenceBackendError) as empty:
            self.backend.complete(compiled, self.runtime.registry.target("producer"))
        self.assertEqual(empty.exception.detail, "malformed_response")

        self.response_override = lambda _: b"["
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(error.exception.detail, "malformed_response")
        self.assertEqual(self.runtime.store.receipts(), [])
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")

    def test_http_response_byte_limit_blocks_before_scientific_validation(self):
        self.configure()
        self.backend.max_response_bytes = 1024
        self.response_override = lambda _: b"x" * 1025
        with self.assertRaisesRegex(InferenceBackendError, "response exceeds size limit"):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.runtime.store.receipts(), [])
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")

    def test_incomplete_termination_is_rejected_and_debited(self):
        self.configure()
        self.finish_reason = "length"
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_COMPLETION_INCOMPLETE"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(self.reservation()["usage_tokens"], 18)

    def test_missing_total_usage_leaves_reservation_uncertain(self):
        self.configure()
        del self.usage["total_tokens"]
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_USAGE_UNAVAILABLE"):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")

    def test_missing_credential_blocks_before_any_network_or_reservation(self):
        self.configure()
        with mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": ""}):
            with self.assertRaises(InferenceBackendError) as error:
                self.runtime.execute(self.request_value, live=True)
            self.assertEqual(error.exception.detail, "credential_missing")
            readiness = self.backend.preflight(self.runtime.registry.target("producer"))
        self.assertIn("credential_missing", readiness["blockers"])
        self.backend._opener.open.assert_not_called()
        self.connection.connect.assert_not_called()
        self.assertFalse(self.runtime.ledger._state_locked()["reservations"])

    def test_credential_in_prompt_blocks_before_post(self):
        self.configure()
        prompt = "synthetic prompt " + SECRET
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(replace(self.request_value, prompt=prompt, prompt_hash=sha256(prompt.encode())), live=True)
        self.assertEqual(error.exception.detail, "credential_in_request")
        self.assertFalse(error.exception.sent)
        self.assertEqual(self.posts, [])
        self.assertNotIn(SECRET, str(error.exception))

    def test_reflected_credential_is_not_persisted(self):
        self.configure()

        def reflected(envelope):
            content = "\\u%04x" % ord(SECRET[0]) + SECRET[1:]
            body = json_bytes(envelope)
            return body.replace(json_bytes(envelope["choices"][0]["message"]["content"]),
                                ('"' + content + '"').encode())

        self.response_override = reflected
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertNotIn(SECRET, str(error.exception))
        self.assertEqual(self.runtime.store.receipts(), [])
        self.assertFalse(list(self.runtime.store.inference_dir.rglob("*rejected*")))
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")

    def test_stop_blocks_before_any_luna_dispatch(self):
        self.configure()
        self.runtime.ledger.stop()
        with self.assertRaisesRegex(BudgetStateError, "run is stopped"):
            self.runtime.execute(self.request_value, live=True)
        self.backend._opener.open.assert_not_called()
        self.assertFalse(self.runtime.ledger._state_locked()["reservations"])

    def test_reported_output_overrun_is_rejected_and_debited_in_full(self):
        self.configure()
        self.usage.update(completion_tokens=50_001, total_tokens=50_012)
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_TOKEN_OVERRUN"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(receipt["output_tokens"], 50_001)
        self.assertEqual(self.reservation()["usage_tokens"], 50_012)
        self.assertTrue(self.reservation()["over_estimate"])
        self.assertEqual(self.reservation()["status"], "RECONCILED")
        with self.assertRaises(InferenceOutputError):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(len(self.posts), 1)

    def test_signed_usage_is_charged_even_if_the_completion_has_no_content(self):
        self.configure()
        self.null_content = True
        self.usage.update(completion_tokens=12_005, total_tokens=12_016)
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_TOKEN_OVERRUN"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(self.reservation()["usage_tokens"], 12_016)

    def test_unknown_usage_preserves_uncertain_reservation(self):
        self.configure()
        self.usage = None
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_USAGE_UNAVAILABLE"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")
        self.assertIsNone(receipt["output_tokens"])

    def test_contradictory_usage_remains_uncertain_even_above_limit(self):
        self.configure()
        self.usage["completion_tokens"] = 12_001  # The supplied total still says 18.
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_USAGE_CONTRADICTORY"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")

    @staticmethod
    def bounded_billing(*, cap=CALL_RESERVE, enforcement="hard_per_call"):
        return {
            "regime": "monthly_subscription", "currency": "USD", "additional_credits": True,
            "usage_billing": True, "incremental_cost_ceiling_microunits": cap, "enforcement": enforcement,
        }

    def test_legacy_zero_cost_proof_remains_valid_with_a_zero_call_reserve(self):
        self.configure(run_cap=0, call_cap=0, billing={
            "regime": "base_subscription_only", "additional_credits": False,
            "usage_billing": False, "incremental_cost_ceiling_microunits": 0,
        })
        self.assertEqual(self.runtime.execute(self.request_value, live=True)["receipt"]["cost_microunits"], 0)

    def test_no_dispatch_when_signed_route_has_only_a_cost_alert(self):
        self.configure(billing=self.bounded_billing(enforcement="alert_only"))
        readiness = self.backend.preflight(self.runtime.registry.target("producer"))
        self.assertTrue(readiness["model_policy_verified"])
        self.assertEqual(readiness["blockers"], ["gateway_cost_ceiling_unverified"])
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(error.exception.detail, "gateway_cost_ceiling_unverified")
        self.assertFalse(error.exception.sent)
        self.assertEqual(self.posts, [])
        self.assertFalse(self.runtime.ledger._state_locked()["reservations"])

    def test_never_posts_on_a_socket_without_fresh_policy_evidence(self):
        self.configure()
        self.same_channel_status = 204
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(error.exception.detail, "gateway_policy_channel_unverified")
        self.assertFalse(error.exception.sent)
        self.assertEqual(self.posts, [])

    def test_gateway_cap_above_reserve_blocks_before_dispatch(self):
        self.configure(billing=self.bounded_billing(cap=CALL_RESERVE + 1))
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(error.exception.detail, "gateway_cost_ceiling_unverified")
        self.assertFalse(error.exception.sent)
        self.assertEqual(self.posts, [])

    def test_positive_charge_reconciles_and_uses_up_shared_run_budget(self):
        self.configure(billing=self.bounded_billing(), run_cap=2 * CALL_RESERVE)
        self.cost = CALL_RESERVE
        first = self.runtime.execute(self.request_value, live=True)["receipt"]
        self.verify_m13(first)
        self.assertEqual(first["cost_microunits"], CALL_RESERVE)
        second = replace(self.request_value, task_id="synthetic-second")
        self.assertEqual(self.runtime.execute(second, live=True)["receipt"]["cost_microunits"], CALL_RESERVE)
        with self.assertRaisesRegex(BudgetExceeded, "max_run_cost_microunits exceeded"):
            self.runtime.execute(replace(self.request_value, task_id="synthetic-third"), live=True)
        self.assertEqual(len(self.posts), 2)

    def test_signed_financial_overrun_stops_the_run(self):
        self.configure(billing=self.bounded_billing())
        self.cost = CALL_RESERVE + 1
        with self.assertRaisesRegex(InferenceOutputError, "PROVIDER_COST_OVERRUN"):
            self.runtime.execute(self.request_value, live=True)
        receipt, = self.runtime.store.receipts()
        self.verify_m13(receipt)
        self.assertTrue(self.reservation()["over_cost_reserve"])
        self.assertEqual(self.reservation()["cost_microunits"], CALL_RESERVE + 1)
        with self.assertRaisesRegex(BudgetExceeded, "prior call exceeded its monetary reserve"):
            self.runtime.execute(replace(self.request_value, task_id="synthetic-after-overrun"), live=True)
        self.assertEqual(len(self.posts), 1)

    def test_no_retry_or_fallback_on_rate_limit(self):
        self.configure()
        self.status = 429
        with self.assertRaises(InferenceBackendError) as error:
            self.runtime.execute(self.request_value, live=True)
        self.assertTrue(error.exception.sent)
        self.assertEqual(len(self.posts), 1)
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")
        self.assertFalse(self.runtime.registry.escalation_enabled)
