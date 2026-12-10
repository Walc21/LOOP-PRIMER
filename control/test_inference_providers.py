"""Offline tests for the closed provider catalog and remote backends (ADR-051).

Every HTTP exchange is simulated by replacing the backend opener. No test
reaches a real provider and no test needs a real credential.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import sys
import unittest
from unittest import mock
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / ".prime/agent/skills/article-loop/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from article_loop.inference import (  # noqa: E402
    InferenceBackendError, InferenceConfigError, InferenceIntegrityError,
    InferenceOutputError, InferenceRequest, InferenceRoutingError,
    InferenceRuntime, ModelRegistry, model_output_schema,
)
from article_loop.inference_backends import (  # noqa: E402
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, RemoteOpenAICompatibleBackend,
    build_openai_structured_request, structured_chat_path_allowed,
)
from article_loop.inference_providers import (  # noqa: E402
    PROVIDERS, credential_status, inference_policy, provider_target,
)
from control.test_m125_inference_routing import M125Base, scientific_payload  # noqa: E402

SECRET = "synthetic-provider-secret-0123456789"
ENV = "OPENROUTER_API_KEY"


class _Response:
    def __init__(self, raw: bytes):
        self.raw = raw

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit):
        return self.raw[:limit]


class _Opener:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.requests = response, error, []

    def open(self, request, timeout):
        self.requests.append(request)
        if self.error is not None:
            raise self.error
        return self.response


def _envelope(content: str, **extra) -> bytes:
    value = {
        "id": "gen-fixture", "model": "vendor/model-a-served",
        "choices": [{"message": {"content": content}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7,
                  "prompt_tokens_details": {"cached_tokens": 0}, "cost": 0.000123},
    }
    value.update(extra)
    return json.dumps(value).encode()


def _http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(
        "https://openrouter.ai/api/v1/chat/completions", code, "fixture", {}, None,
    )


class ProviderCatalogTests(unittest.TestCase):
    def test_catalog_is_closed_and_fixes_endpoint_and_credential_names(self):
        self.assertEqual(set(PROVIDERS), {"ollama", "openrouter", "command_code", "omniroute"})
        self.assertEqual(PROVIDERS["openrouter"].api_key_env, "OPENROUTER_API_KEY")
        self.assertEqual(PROVIDERS["command_code"].api_key_env, "COMMAND_CODE_API_KEY")
        self.assertIsNone(PROVIDERS["ollama"].api_key_env)
        for item in PROVIDERS.values():
            self.assertEqual(item.availability, "não verificada")
            self.assertTrue(structured_chat_path_allowed(item.endpoint))
        with self.assertRaises(InferenceConfigError):
            provider_target("openai-direct", target_id="t", model="m", independence_group="g")
        with self.assertRaises(TypeError):
            provider_target("openrouter", target_id="t", model="m", independence_group="g",
                            endpoint="https://attacker.example/v1/chat/completions")

    def test_unverified_structured_output_needs_explicit_acknowledgement(self):
        with self.assertRaisesRegex(InferenceConfigError, "unverified"):
            provider_target("command_code", target_id="cc", model="m", independence_group="g")
        value = provider_target("command_code", target_id="cc", model="m", independence_group="g",
                                accept_unverified_structured_output=True)
        self.assertEqual(value["endpoint"], "https://api.commandcode.ai/provider/v1/chat/completions")
        plain = provider_target("command_code", target_id="cc", model="m", independence_group="g",
                                capabilities=("language",))
        self.assertEqual(plain["capabilities"], ["language"])

    def test_policy_requires_remote_privacy_and_rejects_foreign_targets(self):
        remote = provider_target("openrouter", target_id="prod", model="vendor/model-a", independence_group="g1")
        local = provider_target("ollama", target_id="jury", model="llama3.1:8b", independence_group="g2")
        routes = {"W41": ["prod"], "M00": ["jury"]}
        with self.assertRaisesRegex(InferenceConfigError, "privacy"):
            inference_policy([remote, local], routes)
        built = inference_policy([remote, local], routes, privacy_mode="scoped_remote")
        self.assertTrue(built["allow_remote"])
        self.assertFalse(built["allow_paid"])
        registry = ModelRegistry(built, privacy_mode="scoped_remote")
        self.assertEqual(registry.target("prod").model, "vendor/model-a")
        forged = dict(remote, endpoint="https://attacker.example/v1/chat/completions")
        with self.assertRaisesRegex(InferenceConfigError, "closed provider catalog"):
            inference_policy([forged], {"W41": ["prod"]}, privacy_mode="scoped_remote")
        with self.assertRaises(InferenceConfigError):
            provider_target("openrouter", target_id="p", model="m", independence_group="g", paid=True)
        with self.assertRaises(InferenceConfigError):
            provider_target("ollama", target_id="p", model="m", independence_group="g", paid=True,
                            pricing={"currency": "USD"})

    def test_model_identifiers_allow_one_namespace_but_no_paths(self):
        for model in ("vendor/model-a", "model:latest", "org/model-7b@v1"):
            provider_target("openrouter", target_id="p", model=model, independence_group="g")
        for model in ("../model", "a/b/c", "/model", "model/", "a b", ""):
            with self.subTest(model=model), self.assertRaises(InferenceConfigError):
                provider_target("openrouter", target_id="p", model=model, independence_group="g")

    def test_credential_status_never_returns_the_value(self):
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            os.environ.pop("COMMAND_CODE_API_KEY", None)
            status = credential_status(["ollama", "openrouter", "command_code"])
        self.assertEqual(status, {"ollama": "not_required", "openrouter": "present",
                                  "command_code": "missing"})
        self.assertNotIn(SECRET, json.dumps(status))

    def test_env_example_lists_names_without_values(self):
        lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
        assignments = [line for line in lines if line and not line.startswith("#")]
        self.assertEqual(sorted(line.split("=", 1)[0] for line in assignments),
                         ["COMMAND_CODE_API_KEY", "OMNIROUTE_API_KEY", "OPENROUTER_API_KEY"])
        self.assertTrue(all(line.endswith("=") for line in assignments))


class StructuredEndpointTests(unittest.TestCase):
    def test_remote_prefix_is_accepted_only_for_https(self):
        self.assertTrue(structured_chat_path_allowed("https://openrouter.ai/api/v1/chat/completions"))
        self.assertTrue(structured_chat_path_allowed("http://127.0.0.1:11434/v1/chat/completions"))
        for endpoint in (
            "http://127.0.0.1:11434/api/v1/chat/completions",
            "https://openrouter.ai/api/chat",
            "https://openrouter.ai/v1/chat/completions?x=1",
            "https://openrouter.ai/../v1/chat/completions",
            "https://openrouter.ai/a/b/c/d/v1/chat/completions",
        ):
            with self.subTest(endpoint=endpoint):
                self.assertFalse(structured_chat_path_allowed(endpoint))
        with self.assertRaises(InferenceIntegrityError):
            build_openai_structured_request(
                dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                endpoint="http://127.0.0.1:9999/api/v1/chat/completions", model="m",
                prompt="p", max_output_tokens=1, target_max_output_tokens=1,
                schema_name="s", schema={"type": "object"},
            )


class RemoteProviderRuntimeTests(M125Base):
    def setUp(self):
        super().setUp()
        self.remote = provider_target(
            "openrouter", target_id="prod", model="vendor/model-a", independence_group="g1",
            context_limit=8192, max_output_tokens=2048, timeout_seconds=1,
        )
        self.route_policy = inference_policy(
            [self.remote], {"W41": ["prod"]}, privacy_mode="scoped_remote",
        )
        self.registry = ModelRegistry(self.route_policy, privacy_mode="scoped_remote")
        self.backend = RemoteOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=100_000,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        )
        ledger = self.ledger(self.route_policy, config_hash="c" * 64,
                             profile="calibration", live_enabled=True)
        ledger.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64,
            "provider": None, "model": None, "routing_policy_hash": self.registry.policy_hash,
            "token_limit": 200, "approved_at": self.clock.now_utc(),
            "approval_reference": "offline-provider-fixture",
        })
        self.runtime = InferenceRuntime(
            self.root, ledger, self.registry,
            {"remote_openai_compatible": self.backend}, clock=self.clock,
        )

    def remote_request(self, **kwargs) -> InferenceRequest:
        return self.request(context_hash="d" * 64, privacy_mode="scoped_remote", **kwargs)

    def reservations(self) -> list[dict]:
        return list(self.runtime.ledger.status(current_cycle=0).get("reservations", []))

    def logged(self) -> str:
        parts = []
        for path in sorted(self.root.rglob("*")):
            if path.is_file() and path.suffix in {".jsonl", ".log", ".json"}:
                parts.append(path.read_text(encoding="utf-8", errors="replace"))
        return "\n".join(parts)

    def test_missing_credential_is_refused_before_any_reservation(self):
        opener = _Opener(_Response(_envelope("{}")))
        self.backend._opener = opener
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            with self.assertRaises(InferenceBackendError) as caught:
                self.runtime.execute(self.remote_request(), live=True)
        self.assertFalse(caught.exception.sent)
        self.assertEqual(caught.exception.detail, "credential_missing")
        self.assertEqual(opener.requests, [])
        self.assertEqual(self.reservations(), [])
        self.assertEqual(self.runtime.ledger.status(current_cycle=0)["calls"], 0)

    def test_success_records_receipt_served_model_and_provider_cost_without_secret(self):
        opener = _Opener(_Response(_envelope(json.dumps(scientific_payload()))))
        self.backend._opener = opener
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            outcome = self.runtime.execute(self.remote_request(), live=True)
        receipt = outcome["receipt"]
        self.assertEqual((receipt["provider"], receipt["model"]), ("openrouter", "vendor/model-a"))
        self.assertEqual((receipt["input_tokens"], receipt["output_tokens"]), (11, 7))
        sent = opener.requests[0]
        self.assertEqual(sent.full_url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(sent.get_header("Authorization"), "Bearer " + SECRET)
        body = json.loads(sent.data)
        self.assertEqual(body["model"], "vendor/model-a")
        self.assertEqual(body["response_format"]["type"], "json_schema")
        self.assertEqual(body["response_format"]["json_schema"]["schema"],
                         model_output_schema(self.root, self.remote_request()))
        text = self.logged()
        self.assertIn('"served_model":"vendor/model-a-served"', text.replace(" ", ""))
        self.assertIn('"provider_cost":"0.000123"', text.replace(" ", ""))
        self.assertNotIn(SECRET, text)
        self.assertEqual(self.runtime.ledger.status(current_cycle=0)["calls"], 1)

    def test_http_failures_are_classified_and_stay_uncertain(self):
        cases = {
            429: ("BACKEND_FAILURE", "http_429_rate_limited"),
            401: ("BACKEND_FAILURE", "http_401_auth_rejected"),
            503: ("BACKEND_FAILURE", "http_503_provider_error"),
            408: ("TIMEOUT", "http_408_timeout"),
        }
        for index, (code, (reason, detail)) in enumerate(cases.items()):
            with self.subTest(code=code):
                self.temp.cleanup()
                self.setUp()
                self.backend._opener = _Opener(error=_http_error(code))
                with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
                    with self.assertRaises(InferenceBackendError) as caught:
                        self.runtime.execute(self.remote_request(), live=True)
                self.assertEqual((caught.exception.reason_code, caught.exception.detail), (reason, detail))
                self.assertTrue(caught.exception.sent)
                statuses = [item.get("status") for item in self.reservations()]
                self.assertEqual(statuses, ["UNCERTAIN"])
                self.assertIn(detail, self.logged())
                self.assertNotIn(SECRET, self.logged())

    def test_error_body_timeout_and_malformed_envelope_fail_closed(self):
        cases = [
            (_Opener(_Response(json.dumps({"error": {"code": 402, "message": "fixture"}}).encode())),
             "BACKEND_FAILURE", "provider_error_body"),
            (_Opener(error=socket.timeout("fixture")), "TIMEOUT", None),
            (_Opener(_Response(b"<html>not json</html>")), "BACKEND_FAILURE", None),
        ]
        for opener, reason, detail in cases:
            with self.subTest(reason=reason, detail=detail):
                self.temp.cleanup()
                self.setUp()
                self.backend._opener = opener
                with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
                    with self.assertRaises(InferenceBackendError) as caught:
                        self.runtime.execute(self.remote_request(), live=True)
                self.assertEqual((caught.exception.reason_code, caught.exception.detail), (reason, detail))
                self.assertEqual([item.get("status") for item in self.reservations()], ["UNCERTAIN"])

    def test_invalid_structured_content_is_receipted_as_schema_invalid(self):
        self.backend._opener = _Opener(_Response(_envelope('{"unexpected": true}')))
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            with self.assertRaises(InferenceOutputError):
                self.runtime.execute(self.remote_request(), live=True)
        receipts = list((self.root / "state").rglob("receipts/*.json"))
        self.assertEqual(len(receipts), 1)
        receipt = json.loads(receipts[0].read_text())
        self.assertEqual(receipt["finish_reason"], "schema_invalid")
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual([item.get("status") for item in self.reservations()], ["RECONCILED"])

    def test_disk_full_while_persisting_the_receipt_leaves_the_call_uncertain(self):
        import errno
        self.backend._opener = _Opener(_Response(_envelope(json.dumps(scientific_payload()))))
        with mock.patch.object(self.runtime.store, "persist_receipt",
                               side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
                with self.assertRaises(OSError):
                    self.runtime.execute(self.remote_request(), live=True)
        self.assertEqual([item.get("status") for item in self.reservations()], ["UNCERTAIN"])
        self.assertEqual(list((self.root / "state").rglob("receipts/*.json")), [])
        # Fail closed: no automatic resend while the admitted call is uncertain;
        # the output persisted before the failure stays for operator recovery.
        from article_loop.budget import BudgetStateError
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            with self.assertRaises(BudgetStateError):
                self.runtime.execute(self.remote_request(), live=True)
        self.assertEqual(len(self.backend._opener.requests), 1)
        self.assertEqual(len(list((self.root / "state").rglob("outputs/*"))) > 0, True)
        self.assertNotIn(SECRET, self.logged())

    def test_context_limit_and_privacy_are_enforced_before_sending(self):
        opener = _Opener(_Response(_envelope("{}")))
        self.backend._opener = opener
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            with self.assertRaises(InferenceRoutingError):
                self.runtime.execute(self.request(privacy_mode="scoped_remote"), live=True)
            with self.assertRaises(InferenceRoutingError):
                self.runtime.execute(self.request(context_hash="d" * 64, privacy_mode="deny_remote"), live=True)
            oversized = InferenceRequest.from_agent_task(
                self.root, self.task(), prompt="bounded", required_capabilities=["language", "structured_output"],
                estimate_tokens=9000, max_output_tokens=100, context_hash="d" * 64,
                privacy_mode="scoped_remote",
            )
            with self.assertRaises(InferenceRoutingError):
                self.runtime.execute(oversized, live=True)
        self.assertEqual(opener.requests, [])
        self.assertEqual(self.reservations(), [])

    def test_offline_execution_without_live_authorization_never_sends(self):
        opener = _Opener(_Response(_envelope("{}")))
        self.backend._opener = opener
        with mock.patch.dict(os.environ, {ENV: SECRET}, clear=False):
            with self.assertRaisesRegex(InferenceBackendError, "live authorization"):
                self.runtime.execute(self.remote_request())
        self.assertEqual(opener.requests, [])


if __name__ == "__main__":
    unittest.main()
