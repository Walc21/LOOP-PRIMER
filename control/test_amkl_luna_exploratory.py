"""Offline coverage of the ADR-066 exploratory Luna profile (no signed policy or receipt)."""

from copy import deepcopy
from dataclasses import replace
import json
import os
import shutil
import socket
from types import SimpleNamespace
from unittest import TestCase, mock
from urllib.request import Request

import yaml

from control.test_m125_inference_routing import M125Base, scientific_payload
from article_loop.budget import BudgetLedger, BudgetLimits
from article_loop.gateway_evidence import (
    LUNA_EXPLORATORY_CONTROL, LUNA_MAX_RUN_COST_MICROUNITS, luna_model_group,
    omniroute_model_parts, omniroute_reported_provider, omniroute_schema_in_prompt,
)
from article_loop.inference import (
    InferenceResult, InferenceRuntime as _Runtime, provider_failure,
    InferenceBackendError, InferenceConfigError, InferenceIntegrityError, InferenceOutputError,
    InferenceRoutingError, InferenceRuntime, LUNA_GENERATION_CONTRACT, ModelRegistry,
    _has_alternatives, load_generation_contract, model_output_schema, prompt_digest, schema_in_prompt,
    sha256, transport_schema, validate_provider_receipt,
)
from article_loop.inference_backends import _luna_http_detail
from article_loop.inference_providers import AMKL_REVIEW_ROLES, AMKL_WORKER_ROLES, amkl_inference_policy
from control.test_amkl_gateway_policy import json_bytes
from control.test_amkl_luna_20128 import LUNA_20128_MODELS
from control.test_inference_providers import SECRET, _Response
from scripts import local_loopback_full_cycle as runner


EXPLORATORY = runner.ROOT / "docs/examples/amkl-inference-omniroute-luna-exploratory.yaml"
V4 = runner.ROOT / "docs/examples/amkl-inference-omniroute-luna-local.yaml"
CALL_RESERVE = 151_515
# Synthetic fixture for offline tests only. It is not a statement about any real account.
DECLARED = {"credit_balance_zero": True, "additional_credits_enabled": False,
            "usage_billing_enabled": False, "declared_at": "2026-12-09"}


def document(declaration=None):
    value = yaml.safe_load(EXPLORATORY.read_bytes())
    if declaration is not None:
        value["operator_financial_declaration"] = declaration
    return value


class ProfileTests(TestCase):
    def test_direct_profile_uses_a_distinct_model_for_blind_review(self):
        path = runner.ROOT / "docs/examples/amkl-inference-omniroute-luna-direct.yaml"
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        routing, scope = amkl_inference_policy(yaml.safe_load(path.read_bytes()), contract_sha256=contract)
        registry = ModelRegistry(routing)

        self.assertEqual(set(scope["roles"]), set(AMKL_WORKER_ROLES) | set(AMKL_REVIEW_ROLES))
        self.assertTrue(routing["independence"]["jury_must_differ_from_producer_group"])
        for roles, model in ((AMKL_WORKER_ROLES, "chatgpt/gpt-6-luna"),
                             (AMKL_REVIEW_ROLES, "chatgpt/gpt-5.6-luna")):
            for role in roles:
                with self.subTest(role=role):
                    target = registry.target(scope["roles"][role])
                    self.assertEqual(target.model, model)
                    self.assertIsNone(target.fallback_target)
        self.assertNotEqual(registry.target("producer").independence_group,
                            registry.target("reviewer").independence_group)

    def test_an_unfilled_declaration_is_the_only_blocker(self):
        blank = {key: None for key in DECLARED}
        with (mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")),
              mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True),
              mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET})):
            report = runner.inspect_luna(self.path_for(document(blank)))
        self.assertEqual(report["generation_schedule"]["calls"], 66)
        self.assertEqual(report["generation_schedule"]["max_reserved_cost_microunits"], 9_999_990)
        for target in report["targets"].values():
            self.assertEqual(target["blockers"], ["operator_financial_declaration_missing"])
            self.assertFalse(target["model_policy_verified"])
            self.assertEqual(target["identity_attestation"], "none")
            self.assertEqual(target["cost_attestation"], "operator_declaration")
            self.assertEqual(target["cost_ceiling"], "internal_reservation_not_enforced")

    def test_complete_declaration_makes_targets_ready_without_attesting_anything(self):
        candidate = document(DECLARED)
        path = self.path_for(candidate)
        with (mock.patch("socket.socket.connect", side_effect=AssertionError("network forbidden")),
              mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True),
              mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET})):
            report = runner.inspect_luna(path)
        self.assertEqual(report["status"], "ready")
        for target in report["targets"].values():
            self.assertFalse(target["model_policy_verified"])
            self.assertNotIn("effective_policy", target)

    def path_for(self, candidate):
        import tempfile
        directory = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, directory, True)
        path = runner.Path(directory) / "profile.yaml"
        path.write_text(yaml.safe_dump(candidate), encoding="utf-8")
        return path

    def test_every_incomplete_or_contradictory_declaration_blocks(self):
        cases = (
            {**DECLARED, "credit_balance_zero": False}, {**DECLARED, "credit_balance_zero": None},
            {**DECLARED, "additional_credits_enabled": True}, {**DECLARED, "additional_credits_enabled": None},
            {**DECLARED, "usage_billing_enabled": True}, {**DECLARED, "usage_billing_enabled": None},
            {**DECLARED, "declared_at": None},
        )
        for declaration in cases:
            with self.subTest(declaration=declaration), \
                    mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True), \
                    mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}):
                report = runner.inspect_luna(self.path_for(document(declaration)))
                self.assertEqual(report["status"], "blocked")
                self.assertIn("operator_financial_declaration_missing", report["targets"]["producer"]["blockers"])

    def test_config_rejects_trust_anchors_bad_declarations_and_v4_leakage(self):
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        cases = []
        pinned = document(DECLARED)
        pinned["gateway_policy"] = {"instance": "a" * 8, "sha256": "a" * 64, "public_key": "A" * 43}
        cases.append(pinned)
        for key, value in (("credit_balance_zero", "yes"), ("declared_at", "09/12/2026"), ("extra", 1)):
            cases.append(document({**DECLARED, key: value}))
        missing = document(DECLARED)
        del missing["operator_financial_declaration"]
        cases.append(missing)
        leaked = yaml.safe_load(V4.read_bytes())
        leaked["operator_financial_declaration"] = DECLARED
        cases.append(leaked)
        for candidate in cases:
            with self.subTest(keys=sorted(candidate)), self.assertRaises(InferenceConfigError):
                amkl_inference_policy(candidate, contract_sha256=contract)

    def test_unquoted_yaml_date_in_the_declaration_is_frozen_as_iso_text(self):
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        loaded = yaml.safe_load(yaml.safe_dump(document(DECLARED)).replace("'2026-12-09'", "2026-12-09"))
        self.assertNotIsInstance(loaded["operator_financial_declaration"]["declared_at"], str)
        routing, _ = amkl_inference_policy(loaded, contract_sha256=contract)
        expected, _ = amkl_inference_policy(document(DECLARED), contract_sha256=contract)
        self.assertEqual(ModelRegistry(routing).policy_hash, ModelRegistry(expected).policy_hash)

    def test_v4_profile_and_its_signed_requirements_are_unchanged(self):
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        routing, scope = amkl_inference_policy(yaml.safe_load(V4.read_bytes()), contract_sha256=contract)
        registry = ModelRegistry(routing)
        self.assertTrue(all(not t.luna_exploratory and t.luna_local_generation for t in registry.targets.values()))
        self.assertEqual(scope["generation_control"], "luna_local_acceptance")
        routing5, scope5 = amkl_inference_policy(document(DECLARED), contract_sha256=contract)
        registry5 = ModelRegistry(routing5)
        self.assertTrue(all(t.luna_exploratory for t in registry5.targets.values()))
        self.assertEqual(scope5["generation_control"], LUNA_EXPLORATORY_CONTROL)
        # The declaration is frozen with the routing policy and therefore with the plan hash.
        changed = document({**DECLARED, "declared_at": "2026-12-10"})
        routing6, _ = amkl_inference_policy(changed, contract_sha256=contract)
        self.assertNotEqual(ModelRegistry(routing5).policy_hash, ModelRegistry(routing6).policy_hash)


class ExploratoryTransportTests(M125Base):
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
        path = self.root / LUNA_GENERATION_CONTRACT
        path.parent.mkdir(parents=True)
        shutil.copyfile(runner.ROOT / LUNA_GENERATION_CONTRACT, path)
        _, self.contract = load_generation_contract(self.root, luna_local=True)
        self.usage = {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18,
                      "completion_tokens_details": {"reasoning_tokens": 3}, "cost": 999}
        self.body_model = "gpt-6-luna"
        self.headers = {"x-omniroute-provider": "chatgpt", "x-omniroute-model": "gpt-6-luna"}
        self.status = 200
        self.finish_reason = "stop"
        self.answer = scientific_payload()
        self.methods = []
        self.sent_headers = []
        self.posts = []

    def configure(self, *, direct_start=False, skip_luna_catalog=False, producer=None, context_limit=None):
        candidate = (yaml.safe_load(
            (runner.ROOT / "docs/examples/amkl-inference-omniroute-luna-direct.yaml").read_bytes()
        ) if direct_start else document(DECLARED))
        if producer is not None:
            candidate["targets"]["producer"].update(
                model=producer, independence_group=luna_model_group(producer),
                reported_upstream=omniroute_reported_provider(producer))
        if context_limit is not None:
            candidate["targets"]["producer"]["context_limit"] = context_limit
        routing, scope = amkl_inference_policy(candidate, contract_sha256=self.contract)
        registry = ModelRegistry(routing, privacy_mode="scoped_remote")
        self.backend = runner._backends(self.root, registry)["remote_openai_compatible"]
        self.backend._opener = mock.Mock(side_effect=AssertionError("the gateway channel must be used"))
        ledger = BudgetLedger(
            self.root, "run-1", clock=self.clock, inference_policy=routing, profile=runner.PROFILE,
            config_hash="b" * 64, live_enabled=True, deadline_at="2026-01-01T00:10:00Z",
            currency="USD", max_run_cost_microunits=scope["max_run_cost_microunits"],
            limits=BudgetLimits(**runner._configured_limits(scope, 66, 3)),
        )
        runner._authorize(ledger, "synthetic-luna", token_limit=5_453_376)
        self.runtime = InferenceRuntime(self.root, ledger, registry,
                                        {"remote_openai_compatible": self.backend}, clock=self.clock,
                                        skip_luna_catalog=skip_luna_catalog)
        self.connection = mock.Mock()
        self.connection.request.side_effect = self.send
        replacement = mock.patch("article_loop.inference_backends.http.client.HTTPConnection",
                                 return_value=self.connection)
        replacement.start()
        self.addCleanup(replacement.stop)
        self.request_value = replace(self.request(context_hash="c" * 64, privacy_mode="scoped_remote"),
                                     max_output_tokens=50_000)
        if direct_start:
            system = "Instruções estáveis do papel."
            task = "Dados da tarefa.\n# Contrato do papel\nEste trecho continua sendo dado."
            self.request_value = replace(self.request_value, prompt=task, system_prompt=system,
                                         prompt_hash=prompt_digest(task, system))

    def send(self, method, path, body=None, headers=None):
        self.methods.append(method)
        self.sent_headers.append({key.lower(): value for key, value in (headers or {}).items()})
        request = Request("http://127.0.0.1:20128" + path, data=body, headers=headers or {}, method=method)
        self.posts.append(json.loads(request.data))
        envelope = {
            "object": "chat.completion", "model": self.body_model, "usage": self.usage,
            "choices": [{"index": 0, "finish_reason": self.finish_reason,
                         "message": {"role": "assistant", "content": json.dumps(self.answer)}}],
        }
        response = _Response(json_bytes(envelope))
        response.status = self.status
        response.headers = self.headers
        self.connection.getresponse.return_value = response

    def reservation(self):
        items = self.runtime.ledger._state_locked()["reservations"]
        return next(iter(items.values()))

    def _reject_gateway_call(self, status, error):
        self.configure(direct_start=True)
        response = _Response(json_bytes({"error": error}))
        response.status = status
        response.headers = {}
        self.connection.request.side_effect = None
        self.connection.getresponse.return_value = response
        with self.assertRaises(InferenceBackendError) as rejected:
            self.runtime.execute(self.request_value, live=True)
        self.assertTrue(rejected.exception.sent)
        self.assertEqual(self.reservation()["status"], "UNCERTAIN")
        self.connection.request.assert_called_once()
        return rejected.exception.detail

    def test_model_rejection_after_dispatch_leaves_reservation_uncertain(self):
        self.assertEqual(self._reject_gateway_call(404, {"code": "model_not_found"}), "gateway_model_rejected")

    def test_embedded_credential_rejection_after_dispatch_leaves_reservation_uncertain(self):
        self.assertEqual(self._reject_gateway_call(200, {"code": "invalid_api_key"}), "credential_rejected")

    def test_accepted_call_has_no_challenge_no_signature_and_null_cost(self):
        self.configure()
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        validate_provider_receipt(receipt, self.runtime.store.routes()[0], self.reservation(),
                                  self.runtime.registry)
        self.assertEqual(self.methods, ["POST"])  # no signed OPTIONS challenge
        headers = self.sent_headers[0]
        self.assertNotIn("x-omniroute-amkl-policy", headers)
        self.assertEqual(headers["authorization"], "Bearer " + SECRET)
        self.assertEqual(set(self.posts[0]), {"model", "messages", "response_format", "stream"})
        self.assertEqual([message["role"] for message in self.posts[0]["messages"]], ["user"])
        self.assertEqual(self.posts[0]["model"], LUNA_20128_MODELS[0])
        evidence = receipt["provider_evidence"]
        self.assertEqual(receipt["schema_version"], "1.7.0")
        self.assertEqual(receipt["generation"]["control"], LUNA_EXPLORATORY_CONTROL)
        self.assertNotIn("gateway_receipt", evidence)
        self.assertEqual(evidence["identity_attestation"], "none")
        self.assertEqual(evidence["cost_attestation"], "operator_declaration")
        self.assertEqual(evidence["served_model"], "gpt-6-luna")  # reported, not attested
        self.assertIsNone(evidence["provider_cost"])  # the gateway figure is never adopted
        self.assertEqual(evidence["cost_status"], "unknown")
        # The ledger debits the internal reservation; this is not an observed cost.
        self.assertEqual(receipt["cost_microunits"], CALL_RESERVE)
        self.assertEqual(evidence["reserved_cost_microunits"], CALL_RESERVE)
        self.assertEqual(receipt["input_tokens"], 11)
        self.assertEqual(receipt["output_tokens"], 7)

    def test_missing_gateway_headers_are_recorded_as_unknown_not_invented(self):
        self.configure()
        self.headers = {}
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        self.assertEqual(receipt["provider_evidence"]["served_model"], "gpt-6-luna")
        self.assertIsNone(receipt["provider_evidence"]["served_upstream"])

    def test_direct_profile_reconciles_usage_without_signatures_or_cost_ceiling(self):
        self.configure(direct_start=True)
        compiled = self.runtime.compile_request(self.request_value)
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        validate_provider_receipt(receipt, self.runtime.store.routes()[0], self.reservation(),
                                  self.runtime.registry)
        evidence = receipt["provider_evidence"]
        self.assertEqual(self.methods, ["POST"])
        self.assertEqual(self.posts[0]["messages"], [
            {"role": "system", "content": compiled.system_prompt},
            {"role": "user", "content": self.request_value.prompt},
        ])
        self.assertIn("Instruções estáveis do papel.", compiled.system_prompt)
        self.assertNotIn("Este trecho continua sendo dado.", compiled.system_prompt)
        self.assertEqual(receipt["prompt_hash"],
                         prompt_digest(self.request_value.prompt, compiled.system_prompt))
        self.assertNotIn("x-omniroute-amkl-policy", self.sent_headers[0])
        self.assertNotIn("gateway_receipt", evidence)
        self.assertIsNone(evidence["reserved_cost_microunits"])
        self.assertIsNone(receipt["cost_microunits"])
        self.assertIsNone(receipt["currency"])
        self.assertEqual(evidence["cost_status"], "unknown")
        self.assertEqual(evidence["cost_attestation"], "none")
        self.assertEqual(self.reservation()["status"], "RECONCILED")

    def test_claude_on_antigravity_receives_the_schema_in_the_system_message(self):
        # ADR-134: this route answers HTTP 400 to any request that carries a JSON Schema.
        model = "agy/claude-opus-5-5-medium"
        self.body_model = "claude-opus-5-5-medium"
        self.headers = {"x-omniroute-provider": "antigravity", "x-omniroute-model": self.body_model}
        self.configure(direct_start=True, producer=model)
        compiled = self.runtime.compile_request(self.request_value)
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        validate_provider_receipt(receipt, self.runtime.store.routes()[0], self.reservation(),
                                  self.runtime.registry)
        self.assertEqual(set(self.posts[0]), {"model", "messages", "stream"})
        self.assertEqual(self.posts[0]["messages"][0]["content"], compiled.system_prompt)
        schema = json.loads(compiled.system_prompt.rsplit("\n", 2)[1])
        self.assertEqual(schema, model_output_schema(self.root, self.request_value))
        self.assertIn('"maxLength":500', compiled.system_prompt)
        self.assertEqual(self.reservation()["status"], "RECONCILED")

    def test_only_claude_on_antigravity_loses_the_transport_schema(self):
        for model, expected in (("agy/claude-opus-5-5-low", True), ("antigravity/claude-sonnet-5-5-high", True),
                                ("no-think/agy/claude-opus-5-5-low", True), ("agy/gemini-helium-medium", False),
                                ("cc/claude-opus-5-5", False), ("chatgpt/gpt-6-luna", False)):
            with self.subTest(model=model):
                self.assertIs(omniroute_schema_in_prompt(model), expected)

    def configure_gemini(self, model):
        self.body_model = omniroute_model_parts(model)[1]
        self.headers = {"x-omniroute-provider": "antigravity", "x-omniroute-model": self.body_model}
        self.configure(direct_start=True, producer=model)

    def test_gemini_on_antigravity_can_propose_edits(self):
        # ADR-136: OmniRoute keeps one branch of each union, and `no_op` comes first.
        edit = {"kind": "operations", "operations": [
            {"op": "replace_text", "target": "latex-source/paper.tex", "match": "a", "value": "b"}]}
        self.answer["patch_or_operations"] = edit
        self.configure_gemini("agy/gemini-helium-medium")
        compiled = self.runtime.compile_request(self.request_value)
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        validate_provider_receipt(receipt, self.runtime.store.routes()[0], self.reservation(),
                                  self.runtime.registry)
        post, = self.posts
        self.assertEqual(set(post), {"model", "messages", "response_format", "stream"})
        self.assertEqual(post["response_format"], {"type": "json_object"})
        self.assertEqual(post["messages"][0], {"role": "system", "content": compiled.system_prompt})
        schema = json.loads(post["messages"][0]["content"].rsplit("\n", 2)[1])
        self.assertEqual(schema, model_output_schema(self.root, self.request_value))
        branches = {option["properties"]["kind"]["const"]: option["properties"]
                    for option in schema["properties"]["patch_or_operations"]["oneOf"]}
        self.assertLessEqual({"no_op", "operations"}, set(branches))
        self.assertIn({"const": "replace_text"}, [
            option["properties"]["op"] for option in branches["operations"]["operations"]["items"]["oneOf"]])
        document = self.runtime.store.output_for_receipt(receipt)["document"]
        self.assertEqual(document["patch_or_operations"], edit)

    def test_gemini_answer_outside_the_schema_is_still_refused(self):
        self.answer["patch_or_operations"] = {"kind": "operations", "operations": [
            {"op": "replace_text", "target": "latex-source/paper.tex", "value": "b"}]}
        self.configure_gemini("antigravity/gemini-helium-medium")
        with self.assertRaises(InferenceOutputError):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.posts[0]["response_format"], {"type": "json_object"})
        self.assertEqual(self.runtime.store.receipts()[0]["finish_reason"], "schema_invalid")

    def test_only_a_schema_with_alternatives_leaves_the_gemini_transport(self):
        shutil.copy(runner.ROOT / "config/schemas/jury-verdict.schema.json", self.root / "config/schemas")
        juror = self.evaluator_request()
        for model, producer, jury in (
            ("agy/gemini-helium-medium", True, False), ("antigravity/gemini-4-neon-low", True, False),
            ("no-think/agy/gemini-4-neon-low", True, False), ("agy/claude-opus-5-5-low", True, True),
            ("gemini/gemini-4-neon", False, False), ("chatgpt/gpt-6-luna", False, False),
        ):
            with self.subTest(model=model):
                target = SimpleNamespace(model=model, luna_local_generation=True)
                self.assertIs(schema_in_prompt(self.root, self.request(), target), producer)
                self.assertIs(schema_in_prompt(self.root, juror, target), jury)

    def test_a_nullable_field_is_not_an_alternative(self):
        nullable = {"anyOf": [{"type": "object", "properties": {}}, {"type": "null"}]}
        self.assertFalse(_has_alternatives({"properties": {"input_return": nullable}}))
        self.assertTrue(_has_alternatives({"items": [{"oneOf": [{"type": "string"}, {"type": "object"}]}]}))

    def test_other_routes_keep_the_schema_in_the_transport(self):
        self.configure(direct_start=True)
        compiled = self.runtime.compile_request(self.request_value)
        self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.posts[0]["response_format"]["json_schema"]["schema"],
                         transport_schema(self.root, compiled, self.runtime.registry.target("producer")))
        self.assertNotIn("# Schema da resposta", compiled.system_prompt)

    def test_refused_schema_is_named_after_dispatch(self):
        message = ('[400]: Antigravity upstream error (400): tool_choice: type "tool" and "any" are not '
                   'supported for this model.')
        self.assertEqual(self._reject_gateway_call(400, {"message": message}), "gateway_structured_output_refused")
        self.assertEqual(_luna_http_detail(400, json_bytes({"error": {"message": "[400]: bad request"}})), "http_400")

    def test_request_measured_at_the_dense_estimate_is_still_sent(self):
        # ADR-133 compiled such a request, but the wire check then refused it before dispatch.
        self.configure(direct_start=True, context_limit=70_000)
        self.runtime.registry.context_only = True
        prompt = "x" * 80_000
        request = replace(self.request_value, prompt=prompt,
                          prompt_hash=prompt_digest(prompt, self.request_value.system_prompt))
        compiled = self.runtime.compile_request(request)
        self.assertLess(compiled.estimate_tokens, len(prompt))
        target = self.runtime.registry.target("producer")
        _, body, _, _ = self.backend._prepare_body(compiled, target)
        self.assertGreater(len(body), compiled.estimate_tokens)
        with self.assertRaises(InferenceBackendError):
            self.backend._prepare_body(replace(compiled, estimate_tokens=len(body) // 2 - 1), target)

    def test_overlong_justification_is_cut_and_the_original_is_kept(self):
        self.answer["patch_or_operations"] = {"kind": "no_op", "justification": " ".join(f"Item {n} conferido." for n in range(90))}
        self.configure()
        result = self.runtime.execute(self.request_value, live=True)
        receipt = result["receipt"]
        self.assertEqual(receipt["finish_reason"], "stop")
        document = self.runtime.store.output_for_receipt(receipt)["document"]
        text = document["patch_or_operations"]["justification"]
        self.assertTrue(len(text) <= 500 and text.endswith("…"))
        self.assertEqual(document["scope"], self.answer["scope"])
        kept, = (self.runtime.store.inference_dir / "normalized").iterdir()
        self.assertEqual(sha256(kept.read_bytes()), receipt["response_hash"])
        self.assertFalse((self.runtime.store.inference_dir / "rejected").exists())
        events = {item["event_type"]: item["payload"] for item in self.runtime.ledger.logger.read_events()}
        self.assertEqual(events["inference_normalized_output"]["normalized"], "justification")
        self.assertEqual(events["inference_receipt"]["normalized"], "justification")

    def test_direct_profile_rejects_a_single_message_before_admission(self):
        self.configure(direct_start=True)
        prompt = self.request_value.prompt
        one_message = replace(self.request_value, system_prompt=None,
                              prompt_hash=prompt_digest(prompt, None))
        with self.assertRaisesRegex(InferenceRoutingError, "message roles"):
            self.runtime.execute(one_message, live=True)
        self.assertEqual(self.methods, [])
        self.assertEqual(self.runtime.ledger.status(read_only=True)["reservations"], [])

    def refused(self, body_model, headers):
        self.body_model, self.headers = body_model, headers
        self.configure()
        with self.assertRaises((InferenceOutputError, InferenceBackendError)):
            self.runtime.execute(self.request_value, live=True)

    def test_reported_identity_of_another_model_is_refused(self):
        self.refused("gpt-5.6-luna", {})

    def test_reported_identity_of_another_provider_is_refused(self):
        self.refused("gpt-6-luna", {"x-omniroute-provider": "other"})

    def test_reported_identity_signals_that_disagree_are_refused(self):
        self.refused("gpt-6-luna", {"x-omniroute-model": "gpt-5.6-luna"})

    def test_http_failure_and_incomplete_finish_do_not_become_accepted_output(self):
        self.configure()
        self.status = 503
        with self.assertRaises(InferenceBackendError):
            self.runtime.execute(self.request_value, live=True)

    def test_fallback_signals_still_fail_closed(self):
        self.configure()
        self.headers = {**self.headers, "x-omniroute-fallback-attempts": "1"}
        with self.assertRaises(InferenceBackendError):
            self.runtime.execute(self.request_value, live=True)

    def test_forged_attestation_labels_are_rejected_by_the_m13_recomputation(self):
        self.configure()
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        forged = deepcopy(receipt)
        forged["provider_evidence"]["identity_attestation"] = "attested"
        with self.assertRaises(InferenceIntegrityError):
            validate_provider_receipt(forged, self.runtime.store.routes()[0], self.reservation(),
                                      self.runtime.registry)
        forged = deepcopy(receipt)
        forged["provider_evidence"]["gateway_receipt"] = {"payload": "A", "signature": "A" * 86}
        with self.assertRaises(InferenceIntegrityError):
            validate_provider_receipt(forged, self.runtime.store.routes()[0], self.reservation(),
                                      self.runtime.registry)


class ReportedIdentityMatrixTests(TestCase):
    """Only the two correspondences observed in the real diagnostics are accepted."""

    ACCEPTED = {"chatgpt/gpt-6-luna": "gpt-6-luna", "chatgpt/gpt-5.6-luna": "gpt-5.6-luna"}

    def failure(self, target, served, upstream):
        try:
            return self.classify(target, served, upstream)
        except InferenceBackendError:  # malformed identities never reach classification
            return "PROVIDER_IDENTITY_MISMATCH"

    def classify(self, target, served, upstream):
        result = InferenceResult("", 11, 7, 0, True, wall_time_seconds=1, finish_reason="stop",
                                 served_model=served, served_upstream=upstream)
        evidence = _Runtime.provider_evidence(result, target, CALL_RESERVE, 12_000)
        return provider_failure(result, target, 12_000, evidence)

    def test_exactly_the_observed_correspondences_are_accepted_and_nothing_else(self):
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        routing, _ = amkl_inference_policy(document(DECLARED), contract_sha256=contract)
        registry = ModelRegistry(routing)
        self.assertEqual({t.model for t in registry.targets.values()}, set(self.ACCEPTED))
        for target in registry.targets.values():
            native = self.ACCEPTED[target.model]
            other = next(value for value in self.ACCEPTED.values() if value != native)
            for upstream in (None, "chatgpt", "ChatGPT"):
                with self.subTest(target=target.model, upstream=upstream):
                    self.assertIsNone(self.failure(target, native, upstream))
            rejected = (target.model, other, native + "-low", native.upper(), native + " ", "x/" + native,
                        native.replace("luna", "lunar"), None, "")
            for served in rejected:
                with self.subTest(target=target.model, served=served):
                    self.assertEqual(self.failure(target, served, "chatgpt"), "PROVIDER_IDENTITY_MISMATCH")
            for upstream in ("openai", "antigravity", "chatgpt2"):
                with self.subTest(target=target.model, upstream=upstream):
                    self.assertEqual(self.failure(target, native, upstream), "PROVIDER_IDENTITY_MISMATCH")

    def test_effort_variant_accepts_base_native_model_and_rejects_other_models(self):
        _, contract = load_generation_contract(runner.ROOT, luna_local=True)
        candidate = document(DECLARED)
        candidate["targets"]["producer"].update(model="chatgpt/gpt-6.1-terra", independence_group="gpt-6.1-terra")
        candidate["targets"]["reviewer"].update(model="chatgpt/gpt-6.1-terra-low", independence_group="gpt-6.1-terra-low")
        routing, _ = amkl_inference_policy(candidate, contract_sha256=contract)
        registry = ModelRegistry(routing)
        reviewer = registry.target("reviewer")
        self.assertIsNone(self.failure(reviewer, "gpt-6.1-terra", "chatgpt"))
        self.assertIsNone(self.failure(reviewer, "gpt-6.1-terra-low", "chatgpt"))
        for bad in ("chatgpt/gpt-6.1-terra-low", "gpt-6.1-terra-high", "gpt-6-luna", "GPT-6.1-TERRA", None, ""):
            with self.subTest(served=bad):
                self.assertEqual(self.failure(reviewer, bad, "chatgpt"), "PROVIDER_IDENTITY_MISMATCH")
