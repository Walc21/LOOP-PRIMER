"""Offline tests for opt-in Ollama response custody."""

from base64 import b64decode
from hashlib import sha256
import http.client
import io
import json
import socket
import stat
from unittest.mock import patch
import urllib.error

from control.test_m125_inference_routing import M125Base, policy, scientific_payload, target
from article_loop.inference import (
    InferenceBackendError, InferenceIntegrityError, InferenceOutputError, InferenceRuntime, ModelRegistry,
)
from article_loop.inference_backends import LocalOpenAICompatibleBackend, OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA


PLAN = "d" * 64
MODEL = "fixture:local"


class Response(io.BytesIO):
    status = 200

    def read1(self, size):
        return self.read(min(size, 53))


class RawResponseTests(M125Base):
    def setUp(self):
        super().setUp()
        network = patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        network.start()
        self.addCleanup(network.stop)
        route = target("producer", backend_type="local_openai_compatible",
                       endpoint="http://127.0.0.1:11434/v1/chat/completions")
        route.update(provider="ollama", model=MODEL, pricing=None, serving={
            "local_digest": "a" * 64, "upstream": None, "reported_upstream": None,
        })
        self.route_policy = policy(route)
        self.route_policy["escalation"] = {"enabled": False, "max_route_attempts": 1}
        self.registry = ModelRegistry(self.route_policy, privacy_mode="deny_remote")
        self.ledger_ = self.ledger(self.route_policy, config_hash="c" * 64, profile="calibration",
                                   live_enabled=True, currency="USD", max_run_cost_microunits=0)
        self.ledger_.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64,
            "provider": None, "model": None, "routing_policy_hash": self.registry.policy_hash,
            "token_limit": 200, "approved_at": self.clock.now_utc(), "approval_reference": "fixture",
            "max_run_cost_microunits": 0, "currency": "USD",
        })
        self.backend = LocalOpenAICompatibleBackend(project_root=self.root, max_response_bytes=1024,
                                                    structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA)

    def runtime_(self, *, restart=False, fault=None):
        backends = {} if restart else {"local_openai_compatible": self.backend}
        return InferenceRuntime(self.root, self.ledger_, self.registry, backends, clock=self.clock,
                                raw_response_plan_sha256=PLAN, fault=fault)

    def envelope(self, content=None, *, finish="stop"):
        return json.dumps({
            "model": MODEL, "choices": [{"message": {
                "content": json.dumps(scientific_payload()) if content is None else content,
            }, "finish_reason": finish}], "usage": {"prompt_tokens": 19, "completion_tokens": 4},
        }, indent=1).encode()

    def send(self):
        with patch.object(self.backend._opener, "open", return_value=self.response):
            return self.runtime.execute(self.request(context_hash="b" * 64), live=True)

    def evidence(self, kind="body"):
        directory = self.runtime.raw_responses.directory
        path, = directory.glob(f"*.{kind}.json")
        self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        return path, json.loads(path.read_bytes())

    def test_preserves_exact_bytes_and_binds_validated_output_and_receipt(self):
        self.runtime, raw = self.runtime_(), self.envelope()
        self.response = Response(raw)
        receipt = self.send()["receipt"]
        self.runtime.raw_responses.verify(receipt)
        _, capture = self.evidence()
        _, binding = self.evidence("receipt")
        self.assertEqual(b64decode(capture["body_base64"]), raw)
        self.assertEqual(capture["body_sha256"], sha256(raw).hexdigest())
        self.assertEqual(capture["plan_sha256"], PLAN)
        self.assertEqual((capture["role_id"], capture["model"], capture["attempt"]), ("W41", MODEL, 0))
        self.assertEqual(binding["output_sha256"], receipt["output_sha256"])
        self.assertEqual(binding["receipt_sha256"], receipt["receipt_hash"])
        self.assertEqual(binding["input_tokens"], 19)
        self.assertGreaterEqual(capture["elapsed_ms"], 0)

    def test_records_schema_rejection_with_original_body(self):
        self.runtime, raw = self.runtime_(), self.envelope("{}")
        self.response = Response(raw)
        with self.assertRaises(InferenceOutputError):
            self.send()
        self.assertEqual(self.evidence()[1]["body_sha256"], sha256(raw).hexdigest())
        binding = self.evidence("receipt")[1]
        self.assertIsNone(binding["output_sha256"])
        self.assertEqual(binding["rejection_reason"], "OUTPUT_SCHEMA_INVALID")

    def test_distinguishes_generation_truncation_from_http_interruption(self):
        self.runtime, raw = self.runtime_(), self.envelope(finish="length")
        self.response = Response(raw)
        with self.assertRaises(InferenceOutputError):
            self.send()
        self.assertEqual(self.evidence()[1]["state"], "complete")
        self.assertEqual(self.evidence("receipt")[1]["rejection_reason"], "PROVIDER_COMPLETION_INCOMPLETE")

    def test_keeps_partial_bytes_when_receive_times_out(self):
        class Interrupted(Response):
            def read1(self, size):
                if self.tell():
                    raise TimeoutError()
                return self.read(8)

        self.runtime, raw = self.runtime_(), self.envelope()
        self.response = Interrupted(raw)
        with self.assertRaises(InferenceBackendError):
            self.send()
        _, capture = self.evidence()
        self.assertEqual((capture["state"], capture["reason"]), ("interrupted", "read_timeout"))
        self.assertEqual(b64decode(capture["body_base64"]), raw[:8])
        self.assertEqual(self.runtime_(restart=True).reconcile_interrupted()["unresolved"], [capture["call_id"]])
        self.assertFalse(self.runtime.store.receipts())

    def test_keeps_bytes_from_http_incomplete_read(self):
        class Interrupted(Response):
            def read1(self, size):
                if self.tell():
                    raise http.client.IncompleteRead(b"tail", 12)
                return self.read(3)

        self.runtime = self.runtime_()
        self.response = Interrupted(b"abc")
        with self.assertRaises(http.client.IncompleteRead):
            self.send()
        _, capture = self.evidence()
        self.assertEqual(b64decode(capture["body_base64"]), b"abctail")
        self.assertEqual(capture["reason"], "incomplete_http_body")

    def test_keeps_malformed_body_without_receipt(self):
        self.runtime, raw = self.runtime_(), b'{"broken"'
        self.response = Response(raw)
        with self.assertRaises(InferenceBackendError):
            self.send()
        self.assertEqual(b64decode(self.evidence()[1]["body_base64"]), raw)
        self.assertEqual(self.evidence("failure")[1]["detail"], "malformed_response")
        self.assertFalse(self.runtime.store.receipts())

    def test_http_error_body_keeps_status(self):
        self.runtime = self.runtime_()
        raw = b'{"error":"synthetic refusal"}'
        error = urllib.error.HTTPError("http://127.0.0.1", 503, "fixture", {}, Response(raw))
        with patch.object(self.backend._opener, "open", side_effect=error), self.assertRaises(InferenceBackendError):
            self.runtime.execute(self.request(context_hash="b" * 64), live=True)
        _, capture = self.evidence()
        self.assertEqual(capture["http_status"], 503)
        self.assertEqual(b64decode(capture["body_base64"]), raw)

    def test_oversize_retains_bounded_prefix_only(self):
        self.runtime = self.runtime_()
        self.response = Response(b"x" * 1200)
        with self.assertRaises(InferenceBackendError):
            self.send()
        _, capture = self.evidence()
        self.assertEqual((capture["state"], capture["observed_bytes"]), ("oversize", 1025))
        self.assertEqual(b64decode(capture["body_base64"]), b"x" * 1024)

    def test_withholds_credential_like_content(self):
        self.runtime = self.runtime_()
        self.response = Response(self.envelope("Bearer synthetic-credential-value"))
        with self.assertRaisesRegex(InferenceIntegrityError, "withheld"):
            self.send()
        _, capture = self.evidence()
        self.assertEqual(capture["state"], "withheld")
        self.assertIsNone(capture["body_base64"])
        self.assertIsNone(capture["body_sha256"])
        self.assertFalse(self.runtime.store.receipts())

    def test_restart_reconciles_once_and_refuses_modified_evidence(self):
        def stop(stage):
            if stage == "after_output":
                raise KeyboardInterrupt()

        self.runtime = self.runtime_(fault=stop)
        self.response = Response(self.envelope())
        with self.assertRaises(KeyboardInterrupt):
            self.send()
        path, capture = self.evidence()
        original = path.read_bytes()
        restart = self.runtime_(restart=True)
        modified = original.replace(capture["body_sha256"].encode(), b"0" * 64)
        path.write_bytes(modified)
        with self.assertRaisesRegex(InferenceIntegrityError, "digest differs"):
            restart.reconcile_interrupted()
        self.assertFalse(restart.store.receipts())
        path.write_bytes(original)
        self.assertEqual(restart.reconcile_interrupted()["reconciled"], [capture["call_id"]])
        self.assertEqual(restart.reconcile_interrupted()["reconciled"], [])
        receipt, = restart.store.receipts()
        restart.raw_responses.verify(receipt)
        self.assertEqual(path.read_bytes(), original)

    def test_atomic_write_conflict_preserves_first_body(self):
        self.runtime = self.runtime_()
        self.response = Response(self.envelope())
        self.send()
        path, capture = self.evidence()
        previous = path.read_bytes()
        with self.assertRaisesRegex(InferenceIntegrityError, "conflicting"):
            self.runtime.raw_responses._publish(path, capture | {"http_status": 501})
        self.assertEqual(path.read_bytes(), previous)

    def test_storage_error_retains_uncertain_admission(self):
        self.runtime = self.runtime_()
        self.response = Response(self.envelope())
        publish = self.runtime.store._atomic

        def fail(path, data):
            if path.parent.name == "raw-responses":
                raise OSError("fixture write failure")
            return publish(path, data)

        with patch.object(self.runtime.store, "_atomic", side_effect=fail):
            with self.assertRaisesRegex(OSError, "fixture write failure"):
                self.send()
        self.assertFalse(self.runtime.store.receipts())
        reservation, = self.ledger_.status(current_cycle=0)["reservations"]
        self.assertEqual(reservation["status"], "UNCERTAIN")
