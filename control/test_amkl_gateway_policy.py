"""Offline verification of the signed OmniRoute path and subscription accounting."""

import base64
from email.message import Message
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from unittest import mock
from urllib.request import Request

import yaml

from article_loop.gateway_evidence import (
    GATEWAY_MODELS, GATEWAY_OUTPUT_LIMIT_FIELD, GATEWAY_UPSTREAM, HYDROGEN, digest, signed_receipt, verify_receipt,
)
from article_loop.inference import (
    GATEWAY_ENDPOINT, InferenceBackendError, InferenceConfigError, InferenceIntegrityError, InferenceOutputError,
    InferenceRuntime, ModelRegistry, validate_provider_receipt,
)
from article_loop.inference_providers import amkl_inference_policy
from control.test_amkl_inference_configured import M125BaseContext
from control.test_inference_providers import SECRET, _Response, _envelope
from control.test_m125_inference_routing import M125Base, scientific_payload
from scripts import local_loopback_full_cycle as runner


ROOT = Path(__file__).resolve().parents[1]
NATIVE = HYDROGEN[4:]
INSTANCE = "fixture-instance-policy"
CAP = 400
LIMIT = 1200


def encoded(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def json_bytes(value):
    return json.dumps(value, separators=(",", ":")).encode()


def wire_headers(**values):
    headers = Message()
    for key, value in values.items():
        headers[key.replace("_", "-")] = value
    return headers


class SignedGatewayTests(M125Base):
    def setUp(self):
        super().setUp()
        signing_fixture = tempfile.TemporaryDirectory()
        self.addCleanup(signing_fixture.cleanup)
        self.prefix = Path(signing_fixture.name)
        self.key = self.prefix / "signer.pem"
        self.run_openssl("genpkey", "-algorithm", "ED25519", "-out", self.key)
        public = self.run_openssl("pkey", "-in", self.key, "-pubout", "-outform", "DER")
        self.manifest = json_bytes({
            "version": 2, "instance": INSTANCE, "endpoint": GATEWAY_ENDPOINT,
            "models": list(GATEWAY_MODELS), "upstream": GATEWAY_UPSTREAM,
            "provider": "antigravity", "fallback": False, "substitution": False,
            "retries": 0, "upstream_proxy": False, "upstream_identity": "response.modelVersion",
            "idempotency": "required", "build_sha256": "a" * 64, "output_token_limit": GATEWAY_OUTPUT_LIMIT_FIELD,
        })
        pin = {"instance": INSTANCE, "sha256": digest(self.manifest), "public_key": encoded(public[-32:])}
        self.document = yaml.safe_load((ROOT / "docs/examples/amkl-inference-omniroute.yaml").read_bytes())
        self.document.update(gateway_policy=pin, max_run_cost_microunits=LIMIT)
        for raw in self.document["targets"].values():
            raw["billing"]["max_extra_cost_per_call_microunits"] = CAP
            raw["timeout_seconds"] = 2
        self.document["operational_limits"].update(max_calls=2, max_tokens=200, max_wall_seconds=10)
        for raw in self.document["targets"].values():
            raw["max_output_tokens"] = 100
        self.configure()
        for override in (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}),
                         mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True)):
            override.start()
            self.addCleanup(override.stop)

    @staticmethod
    def run_openssl(*args):
        return subprocess.run(["openssl", *args], check=True, capture_output=True, timeout=3).stdout

    def sign(self, value):
        raw = json_bytes(value)
        payload = self.prefix / "payload"
        payload.write_bytes(raw)
        signature = self.run_openssl("pkeyutl", "-sign", "-inkey", self.key, "-rawin", "-in", payload)
        return {"payload": encoded(raw), "signature": encoded(signature)}

    def configure(self):
        self.policy, self.scope = amkl_inference_policy(self.document)
        self.registry = ModelRegistry(self.policy, privacy_mode="scoped_remote")
        self.backend = runner._backends(self.root, self.registry)["remote_openai_compatible"]
        self.target = self.registry.targets["hydrogen"]

    def wire(self, *, probe="match", status=200, usage=True, fallback=False, model=NATIVE, close_proof=False,
             completion_tokens=7, finish="stop", limit_offset=0, legacy_receipt=False):
        calls = mock.Mock(side_effect=lambda request, **_: respond(request))

        def respond(request):
            if request.get_method() == "OPTIONS":
                self.assertIsNone(request.get_header("Authorization"))
                challenge = request.get_header("X-omniroute-amkl-challenge")
                issued_at_ms = time.time_ns() // 1_000_000
                if probe == "expired":
                    issued_at_ms -= 11_000
                manifest = self.manifest
                if probe == "altered-policy":
                    manifest = json_bytes({**json.loads(manifest), "fallback": True})
                proof = self.sign({"kind": "amkl-policy", "challenge": challenge if probe != "replay" else "0" * 64,
                                   "policy": encoded(manifest), "issued_at_ms": issued_at_ms})
                if probe == "tampered":
                    proof["signature"] = "A" * 86
                response = _Response(json_bytes(proof) if probe not in {"missing", "cors"} else b"")
                response.status = 204 if probe == "cors" else 200
                response.will_close = close_proof
                return response
            self.assertEqual(request.get_header("X-omniroute-amkl-policy"), digest(self.manifest))
            self.assertEqual(request.get_header("Authorization"), "Bearer " + SECRET)
            accepted = status == 200
            content = json.dumps(scientific_payload())
            body = (_envelope(content, model=NATIVE,
                              choices=[{"message": {"content": content}, "finish_reason": finish}],
                              usage={"prompt_tokens": 11, "completion_tokens": completion_tokens,
                                     "cost": 0, "currency": "USD"} if usage else None)
                    if accepted else json_bytes({"error": {"code": "synthetic"}}))
            if isinstance(body, str):
                body = body.encode()
            record = {
                "kind": "amkl-receipt", "version": 2, "instance": INSTANCE, "policy_sha256": digest(self.manifest),
                "upstream_destination": GATEWAY_UPSTREAM, "request_body_sha256": digest(request.data),
                "request_key_sha256": digest(request.get_header("Idempotency-key").encode()),
                "requested_model": HYDROGEN, "transport_model": NATIVE, "upstream_model": model if accepted else None,
                "upstream_model_declarations": [model] if accepted else [], "served_model": NATIVE if accepted else None,
                "provider": "antigravity", "upstream_http_status": status, "gateway_http_status": status,
                "upstream_body_sha256": "b" * 64, "normalized_body_sha256": digest(body),
                "verification": "accepted" if accepted else "rejected",
                "reason": None if accepted else "amkl_upstream_http_error",
            }
            if not legacy_receipt:
                record.update(version=3, output_token_limit=json.loads(request.data)["max_tokens"] + limit_offset,
                              upstream_request_sha256="c" * 64)
            headers = wire_headers(x_omniroute_amkl_signed_receipt=encoded(json_bytes(self.sign(record))),
                                   x_omniroute_model=NATIVE, x_omniroute_provider="antigravity")
            if fallback:
                headers["x-routing-fallback"] = "unexpected"
            response = _Response(body)
            response.headers, response.status = headers, status
            return response

        self.backend._opener = mock.Mock(open=calls)
        connection = mock.Mock()

        def send(method, path, body=None, headers=None):
            request = Request("http://127.0.0.1:20128" + path, data=body, headers=headers, method=method)
            connection.getresponse.return_value = calls(request)

        connection.request.side_effect = send
        replacement = mock.patch("article_loop.inference_backends.http.client.HTTPConnection", return_value=connection)
        replacement.start()
        self.addCleanup(replacement.stop)
        return calls

    def runtime_request(self):
        ledger = self.ledger(self.policy, config_hash="c" * 64, profile="calibration",
                             live_enabled=True, currency="USD", max_run_cost_microunits=LIMIT)
        ledger.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64,
            "provider": None, "model": None, "routing_policy_hash": self.registry.policy_hash,
            "token_limit": 200, "approved_at": self.clock.now_utc(), "approval_reference": "offline-gateway",
            "max_run_cost_microunits": LIMIT, "currency": "USD",
        })
        runtime = InferenceRuntime(self.root, ledger, self.registry,
                                   {"remote_openai_compatible": self.backend}, clock=self.clock)
        return runtime, self.request(context_hash="d" * 64, privacy_mode="scoped_remote")

    def test_preflight_checks_current_signature_policy_and_instance(self):
        for probe in ("match", "cors", "missing", "tampered", "altered-policy", "replay", "expired"):
            with self.subTest(probe=probe):
                calls = self.wire(probe=probe)
                report = self.backend.preflight(self.target)
                self.assertIs(report["ready"], probe == "match")
                self.assertEqual(calls.call_count, 1)
        self.document["gateway_policy"]["instance"] = "different-instance-id"
        self.configure()
        self.wire()
        self.assertFalse(self.backend.preflight(self.target)["ready"])

    def test_legacy_policy_cannot_admit_a_new_call(self):
        legacy = json.loads(self.manifest)
        legacy["version"] = 1
        legacy.pop("output_token_limit")
        self.manifest = json_bytes(legacy)
        self.document["gateway_policy"]["sha256"] = digest(self.manifest)
        self.configure()
        calls = self.wire()
        self.assertFalse(self.backend.preflight(self.target)["ready"])
        self.assertEqual([entry.args[0].get_method() for entry in calls.call_args_list], ["OPTIONS"])

    def test_catalog_rejects_endpoint_alias_role_and_operational_overrides(self):
        cases = (
            ("endpoint", "endpoint", "http://127.0.0.1:20321/v1/chat/completions", self.document),
            ("alias", "model", "agy/hydrogen-alias", self.document["targets"]["hydrogen"]),
            ("role", "W41", "sonnet", self.document["roles"]),
            ("retry", "max_retries", 1, self.document["operational_limits"]),
            ("concurrency", "max_concurrency", 2, self.document["operational_limits"]),
            ("call ceiling", "max_extra_cost_per_call_microunits", LIMIT + 1,
             self.document["targets"]["hydrogen"]["billing"]),
        )
        for name, key, value, document in cases:
            with self.subTest(name=name), mock.patch.dict(document, {key: value}):
                with self.assertRaises(InferenceConfigError):
                    amkl_inference_policy(self.document)
        shutil.copy(ROOT / "config/budgets.yaml", self.root / "config/budgets.yaml")
        runner._configure(self.root, None, None, "fixture", max_calls=4, selection=(self.policy, self.scope))
        limits = yaml.safe_load((self.root / "config/budgets.yaml").read_bytes())["budget"]["limits"]
        self.assertEqual((limits["max_calls"], limits["total_tokens"], limits["max_wall_time_seconds"],
                          limits["max_concurrent_children"], limits["max_retries"]), (2, 200, 10, 1, 0))

    def test_unknown_tariff_is_not_declared_free(self):
        billing = self.document["targets"]["hydrogen"]["billing"]
        billing.update(regime="unknown", max_extra_cost_per_call_microunits=None)
        self.configure()
        self.wire()
        self.assertIn("gateway_cost_ceiling_unverified", self.backend.preflight(self.target)["blockers"])
        self.assertTrue(self.target.paid)
        self.assertIsNone(self.target.pricing)

    def test_chat_never_reopens_a_closed_attested_connection(self):
        calls = self.wire(close_proof=True)
        _, request = self.runtime_request()
        with self.assertRaises(InferenceBackendError) as error:
            self.backend.complete(request, self.target)
        self.assertFalse(error.exception.sent)
        self.assertEqual(error.exception.detail, "gateway_policy_channel_unverified")
        self.assertEqual([entry.args[0].get_method() for entry in calls.call_args_list], ["OPTIONS", "OPTIONS"])

    def test_metered_tokens_and_unknown_cost_persist_with_signature(self):
        self.wire()
        runtime, request = self.runtime_request()
        outcome = runtime.execute(request, live=True)
        receipt = outcome["receipt"]
        evidence = receipt["provider_evidence"]
        self.assertEqual((receipt["input_tokens"], receipt["output_tokens"]), (11, 7))
        self.assertEqual(receipt["cost_microunits"], CAP)
        self.assertEqual(evidence["cost_status"], "unknown")
        self.assertIsNone(evidence["provider_cost"])
        self.assertIsNone(evidence["quoted_cost_microunits"])
        self.assertEqual(runtime.store.receipt_for_call(receipt["call_id"]), receipt)
        reservation, = runtime.ledger.status(current_cycle=0)["reservations"]
        validate_provider_receipt(receipt, outcome["decision"], reservation, self.registry)
        evidence["gateway_receipt"]["signature"] = "A" * 86
        with self.assertRaises(InferenceIntegrityError):
            validate_provider_receipt(receipt, outcome["decision"], reservation, self.registry)

    def test_legacy_receipt_reads_offline_but_cannot_admit_a_new_result(self):
        for fixture in ({"legacy_receipt": True}, {"limit_offset": 1}):
            with self.subTest(fixture=fixture), M125BaseContext(self):
                self.configure()
                calls = self.wire(**fixture)
                runtime, request = self.runtime_request()
                with self.assertRaises(InferenceBackendError) as raised:
                    runtime.execute(request, live=True)
                self.assertEqual(raised.exception.detail, "gateway_receipt_unverified")
                post, = [entry.args[0] for entry in calls.call_args_list if entry.args[0].get_method() == "POST"]
                if fixture.get("legacy_receipt"):
                    headers = calls.side_effect(post).headers
                    proof = signed_receipt(headers["x-omniroute-amkl-signed-receipt"])
                    self.assertEqual(verify_receipt(proof, self.target.gateway_policy, model=HYDROGEN,
                                                   request_key=request.request_hash, output_limit=100)["version"], 2)

    def test_interrupted_signed_receipt_reconciles_without_resending(self):
        calls = self.wire()
        runtime, request = self.runtime_request()

        def interrupted(stage):
            if stage == "after_receipt":
                raise SystemExit("simulated process death")

        runtime.fault = interrupted
        with self.assertRaises(SystemExit):
            runtime.execute(request, live=True)
        receipt, = runtime.store.receipts()
        reservation, = runtime.ledger.status(current_cycle=0)["reservations"]
        self.assertEqual(reservation["status"], "ADMITTED")
        recovered = InferenceRuntime(self.root, runtime.ledger, runtime.registry, {}, clock=self.clock)
        self.assertEqual(recovered.reconcile_interrupted(), {"reconciled": [receipt["call_id"]], "unresolved": []})
        self.assertEqual(sum(entry.args[0].get_method() == "POST" for entry in calls.call_args_list), 1)

    def test_response_at_limit_and_usage_contradiction(self):
        scenarios = ((100, "stop", None), (100, "length", "PROVIDER_COMPLETION_INCOMPLETE"),
                     (0, "length", "PROVIDER_USAGE_UNAVAILABLE"))
        for completion, finish, reason in scenarios:
            with self.subTest(completion=completion, finish=finish), M125BaseContext(self):
                self.configure()
                calls = self.wire(completion_tokens=completion, finish=finish)
                runtime, request = self.runtime_request()
                if reason is None:
                    runtime.execute(request, live=True)
                else:
                    with self.assertRaisesRegex(InferenceOutputError, reason):
                        runtime.execute(request, live=True)
                receipt, = runtime.store.receipts()
                self.assertEqual(receipt["provider_evidence"]["output_token_limit"], 100)
                self.assertEqual(receipt["provider_evidence"]["failure"], reason)
                if completion == 0:
                    reservation, = runtime.ledger.status(current_cycle=0)["reservations"]
                    self.assertEqual(reservation["status"], "UNCERTAIN")
                    self.assertIsNone(receipt["output_tokens"])
                self.assertEqual(sum(entry.args[0].get_method() == "POST" for entry in calls.call_args_list), 1)

    def test_missing_usage_fails_closed_at_full_reservation(self):
        self.wire(usage=False)
        runtime, request = self.runtime_request()
        with self.assertRaises(InferenceOutputError):
            runtime.execute(request, live=True)
        receipt, = runtime.store.receipts()
        reservation, = runtime.ledger.status(current_cycle=0)["reservations"]
        self.assertFalse(receipt["usage_available"])
        self.assertEqual(receipt["provider_evidence"]["failure"], "PROVIDER_USAGE_UNAVAILABLE")
        self.assertEqual(reservation["status"], "UNCERTAIN")
        self.assertEqual(reservation["estimated_cost_microunits"], CAP)

    def test_http_failures_and_identity_divergence_never_retry(self):
        cases = (
            ({"status": 429}, "http_429_rate_limited", True),
            ({"status": 503}, "http_503_provider_error", True),
            ({"fallback": True}, "gateway_substitution", False),
            ({"model": GATEWAY_MODELS[0][4:]}, "gateway_receipt_unverified", False),
        )
        for fixture, reason, saved in cases:
            with self.subTest(reason=reason), M125BaseContext(self):
                # M125BaseContext uses the base fixture only. Keep the signing key
                # from the enclosing test and use a fresh attempt directory here.
                self.configure()
                calls = self.wire(**fixture)
                runtime, request = self.runtime_request()
                with self.assertRaises(InferenceBackendError) as error:
                    runtime.execute(request, live=True)
                self.assertEqual(error.exception.detail, reason)
                sent = [entry.args[0] for entry in calls.call_args_list if entry.args[0].get_method() == "POST"]
                self.assertEqual(len(sent), 1)
                self.assertEqual(bool(list(runtime.store.receipts_dir.glob("*.gateway-rejection"))), saved)
