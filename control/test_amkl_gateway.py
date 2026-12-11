"""ADR-062 gateway route: configuration, identity and substitution, with synthetic HTTP only."""

import json
import os
import socket
from contextlib import nullcontext
from pathlib import Path
from unittest import TestCase, mock

import yaml

from article_loop.gateway_evidence import CHATGPT_LUNA_PRODUCER, CHATGPT_LUNA_REVIEWER
from article_loop.inference import (
    GATEWAY_ENDPOINT, InferenceBackendError, InferenceConfigError, InferenceOutputError, InferenceRuntime,
    ModelRegistry, validate_provider_receipt,
)
from article_loop.inference_backends import RemoteOpenAICompatibleBackend
from article_loop.inference_providers import (
    AMKL_REVIEW_ROLES, AMKL_WORKER_ROLES, amkl_inference_policy, inference_policy, provider_target,
)
from control import test_amkl_inference_configured as configured
from control.test_inference_providers import SECRET, _Opener, _Response, _envelope
from control.test_m125_inference_routing import M125Base, scientific_payload
from scripts import local_loopback_full_cycle as runner

FREE = {"currency": "USD", "input_microunits_per_million": 0, "output_microunits_per_million": 0}


def selection():
    document = configured.ConfiguredSelectionTests().load("remote")
    document["max_run_cost_microunits"] = 0
    for name, target in document["targets"].items():
        for key in ("upstream", "reported_upstream", "accept_unverified_structured_output"):
            target.pop(key, None)
        target.update(provider="omniroute", model=f"agy/{name}", reported_upstream="antigravity",
                      data_policy="provider_default", pricing=dict(FREE),
                      accept_unverified_structured_output=True)
    return document


class GatewaySelectionTests(TestCase):
    def test_loopback_gateway_is_a_remote_route_with_scoped_content(self):
        policy, scope = amkl_inference_policy(selection())
        self.assertEqual((scope["modality"], scope["privacy"]), ("remote", "scoped_remote"))
        for target in ModelRegistry(policy, privacy_mode="scoped_remote").targets.values():
            self.assertFalse(target.local)
            self.assertEqual((target.endpoint, target.api_key_env), (GATEWAY_ENDPOINT, "OMNIROUTE_API_KEY"))

    def test_rejects_automatic_models_local_labels_and_other_plain_http(self):
        for model in ("auto", "auto/best", "agy/auto-high", "nvidia/Auto-Select", "agy", "agy/a/b"):
            document = selection()
            document["targets"]["producer"]["model"] = model
            with self.subTest(model=model), self.assertRaises(InferenceConfigError):
                amkl_inference_policy(document)
        policy, scope = amkl_inference_policy(selection())
        for change in ({"local": True}, {"endpoint": "http://127.0.0.1:9999/v1/chat/completions"},
                       {"provider": "command_code"}, {"model": "nvidia/auto"}):
            targets = {key: dict(value) for key, value in policy["targets"].items()}
            targets["producer"].update(change)
            with self.subTest(change=change), self.assertRaises(InferenceConfigError):
                ModelRegistry({**policy, "targets": targets}, privacy_mode=scope["privacy"])

    def test_explicit_gateway_namespace_is_selected_by_configuration(self):
        document = selection()
        document["targets"]["producer"].update(model="nvidia/model", reported_upstream="nvidia")
        policy, scope = amkl_inference_policy(document)
        target = ModelRegistry(policy, privacy_mode=scope["privacy"]).targets["producer"]
        self.assertEqual((target.provider, target.model), ("omniroute", "nvidia/model"))

    def test_same_model_cannot_both_produce_and_judge(self):
        document = selection()
        document["roles"]["W21"] = document["roles"]["juror-math"]
        with self.assertRaisesRegex(InferenceConfigError, "differ"):
            amkl_inference_policy(document)

    def test_cannot_mix_gateway_with_an_unreachable_provider(self):
        document = selection()
        remote_example = configured.ConfiguredSelectionTests().load("remote")
        document["targets"]["jury"] = remote_example["targets"]["jury"]
        # Keep the paid jury inside a valid fixture budget so isolation is the failure.
        document["max_run_cost_microunits"] = 8_000_000
        with self.assertRaisesRegex(InferenceConfigError, "only OmniRoute"):
            amkl_inference_policy(document)

    def test_proposed_selection_covers_each_role_and_requires_account_evidence(self):
        path = Path(__file__).resolve().parents[1] / "docs/examples/amkl-inference-omniroute.yaml"
        document = yaml.safe_load(path.read_text())
        self.assertEqual(document["roles"], {
            **dict.fromkeys(AMKL_WORKER_ROLES, "hydrogen"),
            **dict.fromkeys(AMKL_REVIEW_ROLES, "sonnet"),
        })
        self.assertCountEqual(document["remote_context_roles"], document["roles"])
        self.assertEqual(
            {key: (value["model"], value["independence_group"]) for key, value in document["targets"].items()},
            {"hydrogen": ("agy/gemini-4-hydrogen-low", "gemini"), "sonnet": ("agy/claude-sonnet-5-5-low", "claude")},
        )
        routing, scope = amkl_inference_policy(document)
        self.assertIsNone(scope["max_run_cost_microunits"])
        self.assertIsNone(scope["quota"]["shared_limit"])
        self.assertTrue(all(target["gateway_policy"]["sha256"] is None and target["pricing"] is None
                            for target in routing["targets"].values()))

    def test_luna_selection_compiles_but_blocks_before_network(self):
        path = Path(__file__).resolve().parents[1] / "docs/examples/amkl-inference-omniroute-luna-v2.yaml"
        document = yaml.safe_load(path.read_text())
        document["gateway_policy"] = {"instance": "fixture-instance", "sha256": "a" * 64, "public_key": "A" * 43}
        document["max_run_cost_microunits"] = 100
        for target in document["targets"].values():
            target["billing"]["max_extra_cost_per_call_microunits"] = 10
        policy, scope = amkl_inference_policy(document)
        registry = ModelRegistry(policy, privacy_mode=scope["privacy"])
        self.assertEqual(scope["quota"]["observed_families"], {})
        for roles, model in ((AMKL_WORKER_ROLES, CHATGPT_LUNA_PRODUCER), (AMKL_REVIEW_ROLES, CHATGPT_LUNA_REVIEWER)):
            self.assertEqual({registry.target(scope["roles"][role]).model for role in roles}, {model})

        backend = RemoteOpenAICompatibleBackend()
        with (mock.patch("article_loop.inference_backends.gateway_network_isolated", return_value=True),
              mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}),
              mock.patch.object(backend._opener, "open") as network,
              mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))):
            for target in registry.targets.values():
                with self.subTest(model=target.model):
                    readiness = backend.preflight(target)
                    self.assertFalse(readiness["ready"])
                    self.assertEqual(readiness["blockers"], [
                        "gateway_output_ceiling_unsupported", "gateway_quota_groups_unverified",
                        "gateway_model_policy_unverified",
                    ])
                    with self.assertRaises(InferenceBackendError) as blocked:
                        backend.complete(None, target)
                    self.assertFalse(blocked.exception.sent)
            network.assert_not_called()

    def test_luna_selection_rejects_swapped_models_and_invented_quota_families(self):
        path = Path(__file__).resolve().parents[1] / "docs/examples/amkl-inference-omniroute-luna-v2.yaml"
        document = yaml.safe_load(path.read_text())
        roles = document["roles"]
        document["roles"] = {role: "reviewer" if target == "producer" else "producer" for role, target in roles.items()}
        with self.assertRaisesRegex(InferenceConfigError, "role, policy, or timeout"):
            amkl_inference_policy(document)
        document["roles"] = roles
        document["quota"]["observed_families"] = {CHATGPT_LUNA_PRODUCER: "family:gpt-6-luna"}
        with self.assertRaisesRegex(InferenceConfigError, "quota metadata"):
            amkl_inference_policy(document)


class _Routed(_Response):
    def __init__(self, raw, headers):
        super().__init__(raw)
        self.headers = headers


class GatewayRuntimeTests(M125Base):
    def setUp(self):
        super().setUp()
        blocked = mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        blocked.start()
        self.addCleanup(blocked.stop)

    def dispatch(self, *, served="model-a", provider="antigravity", fixture_admitted=True, **headers):
        target = provider_target(
            "omniroute", target_id="prod", model="agy/model-a", independence_group="production",
            context_limit=8192, max_output_tokens=100, timeout_seconds=1, pricing=dict(FREE),
            accept_unverified_structured_output=True)
        target.update(schema_dialect="json_schema_subset_v1", data_policy="provider_default",
                      serving={"local_digest": None, "upstream": None, "reported_upstream": "antigravity"})
        policy = inference_policy([target], {"W41": ["prod"]}, privacy_mode="scoped_remote")
        policy["escalation"] = {"enabled": False, "max_route_attempts": 1}
        self.registry = ModelRegistry(policy, privacy_mode="scoped_remote")
        ledger = self.ledger(policy, config_hash="c" * 64, profile="calibration", live_enabled=True,
                             currency="USD", max_run_cost_microunits=0)
        ledger.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64, "provider": None,
            "model": None, "routing_policy_hash": self.registry.policy_hash, "token_limit": 200,
            "approved_at": self.clock.now_utc(), "approval_reference": "offline-gateway",
            "max_run_cost_microunits": 0, "currency": "USD"})
        routed = {"X-OmniRoute-Model": served, "X-OmniRoute-Provider": provider,
                  "X-OmniRoute-Cache": "MISS", **headers}
        # The body echoes the request; identity must come from the routing headers.
        body = _envelope(json.dumps(scientific_payload()), model="agy/model-a",
                         usage={"prompt_tokens": 11, "completion_tokens": 7})
        self.opener = _Opener(_Routed(body, {k: v for k, v in routed.items() if v is not None}))
        self.backend = runner._backends(self.root, self.registry)["remote_openai_compatible"]
        self.backend._opener = self.opener
        self.runtime = InferenceRuntime(self.root, ledger, self.registry, {"remote_openai_compatible": self.backend})
        self.gateway_request = self.request(context_hash="d" * 64, privacy_mode="scoped_remote")
        # Only the original offline wire fixtures may pass the admission gate.
        admitted = mock.patch.object(self.backend, "preflight", return_value={"ready": True})
        with mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}), admitted if fixture_admitted else nullcontext():
            return self.runtime.execute(self.gateway_request, live=True)

    def test_missing_gateway_evidence_blocks_runtime_and_direct_http_before_send(self):
        for isolated, expected in ((False, "gateway_namespace_required"), (True, "gateway_model_policy_unverified")):
            with self.subTest(isolated=isolated), configured.M125BaseContext(self), mock.patch(
                "article_loop.inference_backends.gateway_network_isolated", return_value=isolated,
            ):
                with self.assertRaises(InferenceBackendError) as caught:
                    self.dispatch(fixture_admitted=False)
                self.assertFalse(caught.exception.sent)
                self.assertEqual(caught.exception.detail, expected)
                self.assertEqual(self.runtime.ledger.status(current_cycle=0)["reservations"], [])
                with mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET}):
                    with self.assertRaises(InferenceBackendError) as direct:
                        self.backend.complete(self.gateway_request, self.registry.target("prod"))
                self.assertFalse(direct.exception.sent)
                self.assertEqual(direct.exception.detail, expected)
                self.assertEqual(self.opener.requests, [])

    def test_runner_reports_gateway_block_before_marking_the_attempt_started(self):
        plan = {"inference_selection": {"modality": "remote"}}
        result = {
            "configuration_ready": False,
            "targets": {"sonnet": {"blockers": ["gateway_model_policy_unverified"]}},
        }
        with (
            mock.patch.object(runner, "_amkl_settings"),
            mock.patch.object(runner, "plan_digest", return_value="plan-hash"),
            mock.patch.object(runner, "preflight", return_value=result),
            mock.patch.object(runner, "_run") as run,
        ):
            with self.assertRaisesRegex(runner.LocalCycleError, "gateway_model_policy_unverified"):
                runner._admitted_run(self.root, plan, None, None, False, "plan-hash")
        run.assert_not_called()
        self.assertFalse((self.root / "execution-started.json").exists())

    def test_receipt_binds_requested_and_served_identity_without_the_credential(self):
        outcome = self.dispatch()
        receipt = outcome["receipt"]
        self.assertEqual(receipt["model"], "agy/model-a")
        evidence = receipt["provider_evidence"]
        self.assertEqual((evidence["served_model"], evidence["served_upstream"]), ("model-a", "antigravity"))
        self.assertIsNone(evidence["failure"])
        self.assertIn("transport_schema_sha256", evidence)
        reservation, = self.runtime.ledger.status(current_cycle=0)["reservations"]
        validate_provider_receipt(receipt, outcome["decision"], reservation, self.registry)
        sent, = self.opener.requests
        self.assertEqual(sent.full_url, GATEWAY_ENDPOINT)
        names = {key.lower() for key in sent.headers}
        self.assertTrue({"x-omniroute-no-cache", "x-omniroute-no-memory", "x-omniroute-compression"} <= names)
        for path in self.root.rglob("*"):
            if path.is_file():
                self.assertNotIn(SECRET.encode(), path.read_bytes(), path)

    def test_substituted_or_unidentified_answers_are_refused_without_retry(self):
        cases = {
            "other model": {"served": "model-b"}, "other provider": {"provider": "elsewhere"},
            "no identity": {"served": None},
            "cache": {"X-OmniRoute-Cache": "HIT"},
            "fallback": {"X-OmniRoute-Fallback-Attempts": "1"},
            "emergency": {"X-OmniRoute-Emergency-Fallback": "true"},
            "account": {"X-OmniRoute-Account-Fallbacks": "2"},
            "compression": {"X-OmniRoute-Compression": "stacked; source=default"},
        }
        for name, case in cases.items():
            with self.subTest(name), configured.M125BaseContext(self):
                with self.assertRaises((InferenceBackendError, InferenceOutputError)):
                    self.dispatch(**case)
                self.assertEqual(len(self.opener.requests), 1)
