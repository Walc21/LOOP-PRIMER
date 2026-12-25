"""Offline acceptance and adversarial tests for M12.5 inference routing."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import http.client
import io
import json
from pathlib import Path
import shutil
import socket
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
import urllib.error

import jsonschema


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / ".prime/agent/skills/article-loop/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from article_loop.budget import (  # noqa: E402
    BudgetAuthorizationError,
    BudgetError,
    BudgetIntegrityError,
    BudgetLedger,
    BudgetLimits,
    BudgetStateError,
    ManualClock,
    RunAuthorization,
    load_budget_config,
)
from article_loop.inference import (  # noqa: E402
    InferenceBackendError,
    InferenceConfigError,
    InferenceIntegrityError,
    InferenceOutputError,
    InferenceRequest,
    InferenceResult,
    InferenceRoutingError,
    InferenceRuntime,
    InferenceStore,
    ModelRegistry,
    ModelRouter,
    PRIME_PER_CHILD_MODEL_SELECTION,
    agent_proposal_model_schema, agent_proposal_payload_schema,
    canonical_bytes,
    compose_agent_proposal,
    load_requested_output_schema,
    model_output_schema,
    output_identity_matches,
    output_identity_values,
    sha256,
    trusted_protocol_envelope,
)
from article_loop.inference_backends import (  # noqa: E402
    FakeInferenceBackend,
    LocalOpenAICompatibleBackend,
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
    build_ollama_native_structured_request,
    build_openai_structured_request,
)


def target(
    target_id: str, *, backend_type: str = "fake", local: bool = True,
    paid: bool = False, tier: str = "mid", group: str | None = None,
    endpoint: str | None = None, enabled: bool = True,
    fallback_target: str | None = None,
    capabilities: list[str] | None = None,
) -> dict:
    return {
        "target_id": target_id,
        "provider": "provider-" + target_id,
        "model": "model-" + target_id,
        "backend_type": backend_type,
        "enabled": enabled,
        "local": local,
        "paid": paid,
        "tier": tier,
        "capabilities": capabilities or ["language", "structured_output", "math_high_assurance"],
        "context_limit": 8192,
        "max_output_tokens": 2048,
        "independence_group": group or "group-" + target_id,
        "endpoint": endpoint,
        "api_key_env": None,
        "timeout_seconds": 1,
        "fallback_target": fallback_target,
    }


def policy(*targets: dict, enabled: bool = True, allow_local: bool = True) -> dict:
    values = {item["target_id"]: item for item in targets}
    return {
        "schema_version": "1.0.0",
        "enabled": enabled,
        "allow_local": allow_local,
        "allow_remote": False,
        "allow_paid": False,
        "routing_mode": "deterministic",
        "targets": values,
        "role_routes": {
            "W41": {
                "targets": list(values),
                "required_capabilities": ["language", "structured_output"],
            }
        } if values else {},
        "escalation": {"enabled": True, "max_route_attempts": 2},
        "independence": {"jury_must_differ_from_producer_group": True},
    }


def proposal() -> dict:
    return {
        "schema_version": "1.1.0", "proposal_id": "p-W41", "role_id": "W41",
        "cycle_id": 0, "base_hash": "a" * 64, "scope": ["language"],
        "evidence_locators": ["page:1"],
        "patch_or_operations": {"kind": "operations", "operations": [{"op": "annotate", "target": "text", "value": "note"}]},
        "affected_claims": [], "dependencies": [],
        "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
        "confidence": 1, "requested_validations": [], "prompt_version": "test",
    }


def scientific_payload() -> dict:
    value = proposal()
    for field in (
        "schema_version", "proposal_id", "role_id", "cycle_id", "base_hash",
        "prompt_version",
    ):
        del value[field]
    return value


class M125Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "config/schemas").mkdir(parents=True)
        (self.root / "control").mkdir()
        for name in ("agent-task.schema.json", "agent-proposal.schema.json", "inference-receipt.schema.json"):
            shutil.copy(ROOT / "config/schemas" / name, self.root / "config/schemas" / name)
        self.clock = ManualClock(current=datetime(2026, 1, 1, tzinfo=timezone.utc))

    def tearDown(self):
        self.temp.cleanup()

    def task(self, mode: str = "RUN") -> dict:
        return {
            "schema_version": "1.1.0", "task_id": "run-1-W41-c0000",
            "run_id": "run-1", "cycle_id": 0, "role_id": "W41",
            "activation_mode": mode, "created_at": "2026-01-01T00:00:00Z",
            "base_hash": "a" * 64, "scope": ["language"],
            "input_locators": ["readonly:fixture"],
            "requested_output_schema": "agent-proposal.schema.json",
            "prompt_version": "test", "constraints": ["receipt_only"],
        }

    def request(
        self, mode: str = "RUN", *, capabilities=None, **kwargs,
    ) -> InferenceRequest:
        return InferenceRequest.from_agent_task(
            self.root, self.task(mode), prompt="review the bounded fixture",
            required_capabilities=(
                ["language", "structured_output"]
                if capabilities is None else capabilities
            ),
            estimate_tokens=20, max_output_tokens=100, **kwargs,
        )

    def evaluator_request(self, *, actor_id="juror-math", routing_role_id="M00"):
        prompt = "review bounded blind evidence"
        return InferenceRequest(
            run_id="run-1", cycle_id=0, task_id="review-fixed", role_id=None,
            department_id="M00", activation_mode="RUN",
            prompt_hash=sha256(prompt.encode()), prompt_version="routed-m8-v1",
            base_hash="b" * 64, requested_output_schema="jury-verdict.schema.json",
            required_capabilities=("language", "structured_output"),
            estimate_tokens=20, max_output_tokens=100, attempt=0,
            extra_judgment=False, jury=True, producer_target="producer",
            producer_group="producer-group", producer_model="producer-model",
            prompt=prompt, judgment_context='{"envelope":{},"input_sha256":"' + "c" * 64 + '"}',
            routing_role_id=routing_role_id, actor_kind="evaluator", actor_id=actor_id,
        )

    def ledger(self, route_policy: dict, **kwargs) -> BudgetLedger:
        if kwargs.get("live_enabled") is True:
            kwargs.setdefault("deadline_at", "2026-01-01T00:10:00Z")
        return BudgetLedger(
            self.root, "run-1",
            limits=BudgetLimits(total_tokens=200, per_model_tokens=200, max_calls=5, max_retries=2, max_wall_time_seconds=10),
            clock=self.clock, inference_policy=route_policy, **kwargs,
        )

    def runtime(self, route_policy: dict, backend, **kwargs) -> InferenceRuntime:
        registry = ModelRegistry(route_policy)
        ledger = self.ledger(route_policy)
        return InferenceRuntime(self.root, ledger, registry, {next(iter(registry.targets.values())).backend_type: backend}, clock=self.clock, **kwargs)


class M125ConfigurationAndRoutingTests(M125Base):
    def test_evaluator_identity_is_explicit_hash_bound_and_uses_route_authority(self):
        judge = target("judge")
        route_policy = policy(judge)
        route_policy["role_routes"]["M00"] = route_policy["role_routes"].pop("W41")
        first = self.evaluator_request()
        second = self.evaluator_request(actor_id="juror-clarity")
        self.assertIsNone(first.role_id)
        self.assertEqual(first.effective_routing_role_id, "M00")
        self.assertEqual(ModelRouter(ModelRegistry(route_policy)).route(first).target_id, "judge")
        self.assertNotEqual(first.request_hash, second.request_hash)
        self.assertEqual(first.identity()["actor_id"], "juror-math")
        self.assertEqual(first.identity()["routing_role_id"], "M00")

    def test_evaluator_cannot_claim_routing_authority_as_executing_role(self):
        values = dict(self.evaluator_request().__dict__)
        values["role_id"] = "M00"
        with self.assertRaises(InferenceConfigError):
            InferenceRequest(**values)

    def test_project_defaults_are_fail_closed(self):
        registry = ModelRegistry.from_project(ROOT)
        status = registry.status()
        self.assertFalse(status["enabled"])
        self.assertEqual(status["enabled_targets"], [])
        self.assertTrue(status["paid_runtime_ready"])
        self.assertEqual(status["prime_child_model_routing"], "unknown_on_current_version")

    def test_disabled_inference_never_calls_backend(self):
        route_policy = policy(enabled=False)
        backend = FakeInferenceBackend()
        runtime = InferenceRuntime(self.root, self.ledger(route_policy), ModelRegistry(route_policy), {"fake": backend}, clock=self.clock)
        with self.assertRaises(Exception):
            runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(backend.calls, [])

    def test_unknown_target_role_duplicate_and_fallback_cycle_are_rejected(self):
        one = target("one")
        bad_target = policy(one)
        bad_target["role_routes"]["W41"]["targets"] = ["missing"]
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(bad_target)
        bad_role = policy(one)
        bad_role["role_routes"]["UNKNOWN"] = bad_role["role_routes"].pop("W41")
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(bad_role)
        duplicate = policy(one)
        duplicate["targets"] = [one, dict(one)]
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(duplicate)
        a = target("a", fallback_target="b")
        b = target("b", fallback_target="a")
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(policy(a, b))

    def test_duplicate_target_key_in_yaml_is_rejected_before_routing(self):
        (self.root / "config/budgets.yaml").write_text(
            "inference:\n  targets:\n    same: {}\n    same: {}\n",
            encoding="utf-8",
        )
        with self.assertRaises(BudgetError):
            load_budget_config(self.root)

    def test_secret_literal_remote_http_and_unapproved_local_are_rejected(self):
        secret = target("secret")
        secret["api_key_env"] = "sk-literal"
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(policy(secret))
        remote = target("remote", backend_type="remote_openai_compatible", local=False, endpoint="http://example.invalid/v1/chat/completions")
        remote_policy = policy(remote, allow_local=False)
        remote_policy["allow_remote"] = True
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(remote_policy)
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(policy(target("local"), allow_local=False))

    def test_loopback_local_requires_explicit_enablement_and_paid_stays_closed(self):
        local = target("local", backend_type="local_openai_compatible", endpoint="http://127.0.0.1:9999/v1/chat/completions")
        self.assertEqual(ModelRegistry(policy(local)).status()["enabled_targets"], ["local"])
        paid = target("paid", paid=True)
        with self.assertRaises(InferenceConfigError):
            ModelRegistry(policy(paid))

    def test_route_and_hash_are_deterministic_and_policy_target_changes_matter(self):
        first_policy = policy(target("small"), target("large"))
        registry = ModelRegistry(first_policy)
        request = self.request()
        one = ModelRouter(registry).route(request)
        two = ModelRouter(registry).route(request)
        self.assertEqual(one.decision_hash, two.decision_hash)
        self.clock.advance(seconds=10)
        store = InferenceStore(self.root, "run-1", clock=self.clock)
        persisted_one = store.persist_route(one)
        self.clock.advance(seconds=10)
        persisted_two = store.persist_route(two)
        self.assertEqual(persisted_one, persisted_two)
        changed = policy(target("other"))
        changed_decision = ModelRouter(ModelRegistry(changed)).route(request)
        self.assertNotEqual(registry.policy_hash, ModelRegistry(changed).policy_hash)
        self.assertNotEqual(one.decision_hash, changed_decision.decision_hash)

    def test_freeze_selects_nothing(self):
        registry = ModelRegistry(policy(target("small")))
        decision = ModelRouter(registry).route(self.request("FREEZE"))
        self.assertEqual(decision.reason_code, "NO_INFERENCE_REQUIRED")
        self.assertIsNone(decision.target_id)

    def test_prompt_larger_than_target_bound_has_no_route(self):
        registry = ModelRegistry(policy(target("bounded")))
        oversized = InferenceRequest.from_agent_task(
            self.root, self.task(), prompt="x" * 140_000,
            required_capabilities=["language", "structured_output"],
            estimate_tokens=20, max_output_tokens=100,
        )
        with self.assertRaises(InferenceRoutingError):
            ModelRouter(registry).route(oversized)

    def test_escalation_is_closed_bounded_and_not_self_confidence_driven(self):
        registry = ModelRegistry(policy(target("small"), target("large", tier="high_assurance")))
        router = ModelRouter(registry)
        first = router.route(self.request())
        second_request = self.request().escalated(first.decision_hash, "DETERMINISTIC_GATE_FAILED")
        second = router.route(second_request)
        self.assertEqual((first.target_id, second.target_id), ("small", "large"))
        with self.assertRaises(Exception):
            self.request().escalated(first.decision_hash, "SELF_CONFIDENCE_LOW")
        third = second_request.escalated(second.decision_hash, "BACKEND_FAILURE")
        with self.assertRaises(Exception):
            router.route(third)

    def test_jury_independence_is_enforced(self):
        same = target("same", group="producer-group")
        independent = target("independent", group="jury-group")
        request = self.request(jury=True, producer_target="producer", producer_group="producer-group")
        decision = ModelRouter(ModelRegistry(policy(same, independent))).route(request)
        self.assertEqual(decision.target_id, "independent")
        with self.assertRaises(Exception):
            ModelRouter(ModelRegistry(policy(same))).route(request)


class M125BudgetCompatibilityTests(M125Base):
    def test_legacy_authorization_public_shape_and_admission_remain_unchanged(self):
        route_policy = policy(target("legacy"))
        ledger = self.ledger(route_policy, config_hash="b" * 64, profile="calibration", live_enabled=True)
        authorization = RunAuthorization.from_mapping({
            "run_id": "run-1", "profile": "calibration", "config_hash": "b" * 64,
            "provider": "provider-legacy", "model": "model-legacy", "token_limit": 50,
            "approved_at": self.clock.now_utc(), "approval_reference": "approval-legacy",
        })
        self.assertNotIn("routing_policy_hash", authorization.public())
        ledger.authorize(authorization)
        reservation = ledger.reserve("legacy-call", 10, role_id="W41", provider="provider-legacy", model="model-legacy", live=True)
        self.assertEqual(reservation["status"], "reserved")
        self.assertNotIn("routing_role_id", reservation)

    def test_evaluator_budget_uses_route_authority_without_role_bucket(self):
        routed = target("eval")
        route_policy = policy(routed)
        route_policy["role_routes"]["M00"] = route_policy["role_routes"].pop("W41")
        limits = BudgetLimits(total_tokens=100, per_cycle_tokens=100,
            per_department_tokens=100, per_role_tokens=1, per_model_tokens=100,
            max_calls=2, max_wall_time_seconds=10)
        ledger = BudgetLedger(self.root, "run-1", limits=limits, clock=self.clock,
                              inference_policy=route_policy)
        reservation = ledger.reserve("eval-call", 10, cycle_id=0,
            department_id="M00", role_id=None, routing_role_id="M00",
            provider="provider-eval", model="model-eval", estimated_wall_time_seconds=2)
        ledger.admit(reservation["reservation_id"], "eval-receipt")
        ledger.reconcile(reservation["reservation_id"], receipt_id="eval-receipt",
                         input_tokens=3, output_tokens=4, cache_tokens=0,
                         wall_time_seconds=2, usage_available=True)
        status = ledger.status()
        usage = status["usage_by_limit"]
        self.assertEqual(usage["per_role_tokens"], {})
        self.assertEqual(usage["total_tokens"]["confirmed"], 7)
        self.assertEqual(usage["per_cycle_tokens"]["0"]["confirmed"], 7)
        self.assertEqual(usage["per_department_tokens"]["M00"]["confirmed"], 7)
        self.assertEqual(usage["per_model_tokens"]["model-eval"]["confirmed"], 7)
        self.assertEqual(usage["max_calls"]["confirmed"], 1)
        self.assertEqual(usage["max_wall_time_seconds"]["confirmed"], 2)

    def test_evaluator_live_authorization_uses_routing_role(self):
        routed = target("eval")
        route_policy = policy(routed)
        route_policy["role_routes"]["M00"] = route_policy["role_routes"].pop("W41")
        registry = ModelRegistry(route_policy)
        ledger = self.ledger(route_policy, config_hash="9" * 64,
                             profile="calibration", live_enabled=True)
        ledger.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "9" * 64,
            "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
            "token_limit": 50, "approved_at": self.clock.now_utc(),
            "approval_reference": "approval-evaluator",
        })
        accepted = ledger.reserve("eval-live", 10, department_id="M00", role_id=None,
            routing_role_id="M00", provider="provider-eval", model="model-eval", live=True)
        self.assertEqual(accepted["routing_role_id"], "M00")
        with self.assertRaises(BudgetAuthorizationError):
            ledger.reserve("eval-wrong-route", 1, department_id="M00", role_id=None,
                routing_role_id="S10", provider="provider-eval", model="model-eval", live=True)

    def test_routed_authorization_accepts_only_bound_enabled_role_target(self):
        route_policy = policy(target("routed"))
        registry = ModelRegistry(route_policy)
        ledger = self.ledger(route_policy, config_hash="c" * 64, profile="calibration", live_enabled=True)
        authorization = {
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64,
            "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
            "token_limit": 50, "approved_at": self.clock.now_utc(),
            "approval_reference": "approval-routed",
        }
        ledger.authorize(authorization)
        reservation = ledger.reserve("routed-call", 10, role_id="W41", provider="provider-routed", model="model-routed", live=True)
        self.assertEqual(reservation["model"], "model-routed")
        with self.assertRaises(BudgetAuthorizationError):
            ledger.reserve("unknown-target", 1, role_id="W41", provider="provider-x", model="model-x", live=True)
        with self.assertRaises(BudgetAuthorizationError):
            ledger.reserve("unknown-role", 1, role_id="W42", provider="provider-routed", model="model-routed", live=True)

    def test_routed_authorization_rejects_disabled_and_divergent_policy(self):
        disabled_target = target("off", enabled=False)
        route_policy = policy(disabled_target)
        registry = ModelRegistry(route_policy)
        ledger = self.ledger(route_policy, config_hash="d" * 64, profile="calibration", live_enabled=True)
        auth = {
            "run_id": "run-1", "profile": "calibration", "config_hash": "d" * 64,
            "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
            "token_limit": 50, "approved_at": self.clock.now_utc(), "approval_reference": "approval",
        }
        ledger.authorize(auth)
        with self.assertRaises(BudgetAuthorizationError):
            ledger.reserve("disabled", 1, role_id="W41", provider="provider-off", model="model-off", live=True)
        other = self.ledger(route_policy, config_hash="e" * 64, profile="calibration", live_enabled=True)
        with self.assertRaises(BudgetAuthorizationError):
            other.authorize({**auth, "config_hash": "e" * 64, "routing_policy_hash": "0" * 64})

    def test_changed_run_binding_fails_and_selected_model_is_accounted(self):
        route_policy = policy(target("small"))
        backend = FakeInferenceBackend(result=InferenceResult(json.dumps(scientific_payload()), 3, 4, 1, True, wall_time_seconds=1, finish_reason="stop"))
        runtime = self.runtime(route_policy, backend)
        runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(runtime.ledger.status()["usage_by_limit"]["per_model_tokens"]["model-small"]["confirmed"], 8)
        with self.assertRaises(BudgetIntegrityError):
            BudgetLedger(self.root, "run-1", limits=runtime.ledger.limits, config_hash="f" * 64, inference_policy=route_policy, clock=self.clock)

    def test_runtime_rejects_registry_ledger_policy_drift(self):
        ledger_policy = policy(target("ledger"))
        registry_policy = policy(target("registry"))
        with self.assertRaises(InferenceIntegrityError):
            InferenceRuntime(
                self.root, self.ledger(ledger_policy), ModelRegistry(registry_policy),
                {"fake": FakeInferenceBackend()}, clock=self.clock,
            )


class M125TransactionTests(M125Base):
    def test_route_reserve_admit_backend_receipt_reconcile_order(self):
        route_policy = policy(target("ordered"))
        registry = ModelRegistry(route_policy)
        ledger = self.ledger(route_policy)
        seen = {}

        class OrderedBackend:
            is_test_double = True

            def preflight(self, _target):
                return {"ready": True}

            def complete(inner_self, request, _target):
                route_files = list((self.root / "state/inference/run-1/routes").glob("*.json"))
                reservations = ledger.status()["reservations"]
                seen.update(route=bool(route_files), status=reservations[0]["status"])
                return InferenceResult(json.dumps(scientific_payload()), 2, 2, 0, True, wall_time_seconds=1, finish_reason="stop")

        runtime = InferenceRuntime(self.root, ledger, registry, {"fake": OrderedBackend()}, clock=self.clock)
        outcome = runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(seen, {"route": True, "status": "ADMITTED"})
        self.assertEqual(outcome["reconciled"]["status"], "RECONCILED")
        self.assertTrue(list((self.root / "state/inference/run-1/receipts").glob("*.json")))

    def test_crash_after_receipt_recovers_without_second_backend_call(self):
        route_policy = policy(target("recover"))
        backend = FakeInferenceBackend(result=InferenceResult(json.dumps(scientific_payload()), 2, 2, 0, True, wall_time_seconds=1, finish_reason="stop"))
        raised = False

        def fault(stage):
            nonlocal raised
            if stage == "after_receipt" and not raised:
                raised = True
                raise SystemExit("simulated process death")

        runtime = self.runtime(route_policy, backend, fault=fault)
        with self.assertRaises(SystemExit):
            runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(runtime.ledger.status()["reservations"][0]["status"], "ADMITTED")
        recovered = InferenceRuntime(self.root, runtime.ledger, runtime.registry, {"fake": backend}, clock=self.clock)
        outcome = recovered.execute(self.request(), allow_test_doubles=True)
        self.assertTrue(outcome["replayed"])
        self.assertEqual(len(backend.calls), 1)
        self.assertEqual(outcome["reconciled"]["status"], "RECONCILED")

    def test_exception_after_admission_is_uncertain_and_never_refunded(self):
        route_policy = policy(target("fail"))
        backend = FakeInferenceBackend(failure="timeout")
        runtime = self.runtime(route_policy, backend)
        with self.assertRaises(InferenceBackendError):
            runtime.execute(self.request(), allow_test_doubles=True)
        status = runtime.ledger.status()
        self.assertEqual(status["reservations"][0]["status"], "UNCERTAIN")
        self.assertEqual(status["usage"]["reserved_tokens"], 120)
        self.assertEqual(status["children"], 1)
        self.assertEqual(len(backend.calls), 1)

    def test_uncertain_blocks_new_runtime_before_route_or_backend(self):
        route_policy = policy(target("blocked"))
        ledger = self.ledger(route_policy)
        reservation = ledger.reserve("prior-call", 1)
        ledger.admit(reservation["reservation_id"], "prior-receipt")
        ledger.mark_uncertain(
            reservation["reservation_id"], "response_unknown_after_admission",
            receipt_id="prior-receipt",
        )
        backend = FakeInferenceBackend()
        runtime = InferenceRuntime(
            self.root, ledger, ModelRegistry(route_policy), {"fake": backend}, clock=self.clock,
        )
        with self.assertRaises(BudgetStateError):
            runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(backend.calls, [])
        self.assertEqual(list((self.root / "state/inference/run-1/routes").glob("*.json")), [])

    def test_backend_content_over_routed_bound_is_uncertain(self):
        route_policy = policy(target("oversized"))
        backend = FakeInferenceBackend(result=InferenceResult("x" * 70_000))
        runtime = self.runtime(route_policy, backend)
        with self.assertRaises(InferenceBackendError):
            runtime.execute(self.request(), allow_test_doubles=True)
        self.assertEqual(runtime.ledger.status()["reservations"][0]["status"], "UNCERTAIN")

    def test_real_backend_requires_live_run_authorization(self):
        route_policy = policy(target("real"))

        class RealBackend:
            is_test_double = False

            def preflight(self, _target):
                return {"ready": True}

            def complete(self, _request, _target):
                raise AssertionError("must not be called without live authorization")

        runtime = self.runtime(route_policy, RealBackend())
        with self.assertRaises(InferenceBackendError):
            runtime.execute(self.request())
        self.assertEqual(runtime.ledger.read_events(), [])

    def test_duplicate_call_is_idempotent_and_conflicting_receipt_rejected(self):
        route_policy = policy(target("repeat"))
        backend = FakeInferenceBackend(result=InferenceResult(json.dumps(scientific_payload()), 1, 1, 0, True, wall_time_seconds=1, finish_reason="stop"))
        runtime = self.runtime(route_policy, backend)
        first = runtime.execute(self.request(), allow_test_doubles=True)
        second = runtime.execute(self.request(), allow_test_doubles=True)
        self.assertTrue(second["replayed"])
        self.assertEqual(len(backend.calls), 1)
        path = runtime.store.receipts_dir / f"{first['receipt']['call_id']}.json"
        copied = runtime.store.receipts_dir / "different-call.json"
        shutil.copy(path, copied)
        with self.assertRaises(InferenceIntegrityError):
            runtime.store.receipt_for_call("different-call")
        copied.unlink()
        value = json.loads(path.read_text())
        value["response_hash"] = "0" * 64
        path.write_text(json.dumps(value))
        with self.assertRaises(InferenceIntegrityError):
            runtime.execute(self.request(), allow_test_doubles=True)

    def test_freeze_has_no_route_file_reservation_or_backend_call(self):
        route_policy = policy(target("freeze"))
        backend = FakeInferenceBackend()
        runtime = self.runtime(route_policy, backend)
        outcome = runtime.execute(self.request("FREEZE"), allow_test_doubles=True)
        self.assertEqual(outcome["decision"]["reason_code"], "NO_INFERENCE_REQUIRED")
        self.assertEqual(runtime.ledger.read_events(), [])
        self.assertEqual(runtime.store.routes(), [])
        self.assertEqual(backend.calls, [])

    def test_schema_invalid_is_receipted_reconciled_and_escalatable(self):
        route_policy = policy(target("small"), target("large"))
        backend = FakeInferenceBackend(failure="schema_invalid")
        runtime = self.runtime(route_policy, backend)
        request = self.request()
        first = runtime.router.route(request)
        with self.assertRaises(InferenceOutputError):
            runtime.execute(request, allow_test_doubles=True)
        self.assertEqual(runtime.ledger.status()["reservations"][0]["status"], "RECONCILED")
        second = runtime.escalation(request, first, "OUTPUT_SCHEMA_INVALID")
        self.assertEqual(second.target_id, "large")

    def test_receipt_and_logs_never_persist_prompt_or_scientific_output(self):
        route_policy = policy(target("redacted"))
        sensitive_prompt = "PROMPT-SHOULD-NOT-PERSIST"
        response = scientific_payload()
        response["patch_or_operations"]["operations"][0]["value"] = "RESPONSE-SHOULD-NOT-PERSIST"
        backend = FakeInferenceBackend(result=InferenceResult(json.dumps(response), 1, 1, 0, True, wall_time_seconds=1, finish_reason="stop"))
        runtime = self.runtime(route_policy, backend)
        request = InferenceRequest.from_agent_task(self.root, self.task(), prompt=sensitive_prompt, required_capabilities=["language", "structured_output"], estimate_tokens=20, max_output_tokens=100)
        outcome = runtime.execute(request, allow_test_doubles=True)
        metadata = "\n".join(
            path.read_text(errors="ignore")
            for directory in (self.root / "state/budgets", self.root / "state/inference/run-1/routes", self.root / "state/inference/run-1/receipts", self.root / "logs")
            if directory.exists()
            for path in directory.rglob("*") if path.is_file()
        )
        self.assertNotIn(sensitive_prompt, metadata)
        self.assertNotIn("RESPONSE-SHOULD-NOT-PERSIST", metadata)
        output = self.root / outcome["receipt"]["output_locator"]
        self.assertIn("RESPONSE-SHOULD-NOT-PERSIST", output.read_text())

    def test_symlink_and_path_traversal_are_rejected(self):
        with self.assertRaises(Exception):
            InferenceStore(self.root, "../escape")
        (self.root / "state").mkdir(exist_ok=True)
        outside = self.root / "outside"
        outside.mkdir()
        (self.root / "state/inference").symlink_to(outside)
        with self.assertRaises(InferenceIntegrityError):
            InferenceStore(self.root, "run-1")


class M125SchemaIdentityBindingTests(M125Base):
    def test_legacy_request_identity_hash_route_and_call_id_are_byte_stable(self):
        request = self.request()
        decision = ModelRouter(ModelRegistry(policy(target("primary")))).route(request)
        self.assertEqual(canonical_bytes(request.identity()).decode(),
            '{"activation_mode":"RUN","attempt":0,"base_hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","context_hash":null,"cycle_id":0,"department_id":"S40","escalation_from":null,"escalation_reason":null,"estimate_tokens":20,"extra_judgment":false,"jury":false,"max_output_tokens":100,"privacy_mode":"deny_remote","producer_group":null,"producer_model":null,"producer_target":null,"prompt_hash":"4c967d71332e53b7e6673a13c2844856955d3d6aa2274ab46fb0d97b60138c2a","prompt_version":"test","requested_output_schema":"agent-proposal.schema.json","required_capabilities":["language","structured_output"],"role_id":"W41","run_id":"run-1","task_id":"run-1-W41-c0000"}')
        self.assertEqual(request.request_hash, "3c903c2963f110af6a3f30a5d156334f1b8047c9e92e0bf71b96a43940c968d2")
        self.assertEqual(decision.decision_hash, "f4da7b11fbf0822d6e0a1666aa6724af15c66ac0ac6314d8b432c9d8afc7b385")
        self.assertEqual(InferenceRuntime.call_id(request, decision), "ic-e7203ba223ea6d676da070aeb364e3c59c34fa1dd5d4732f")

    def test_legacy_receipt_versions_remain_closed(self):
        route_policy = policy(target("closed"))
        backend = FakeInferenceBackend(result=InferenceResult(json.dumps(scientific_payload()), 1, 1, 0, True, wall_time_seconds=1, finish_reason="stop"))
        receipt = self.runtime(route_policy, backend).execute(self.request(), allow_test_doubles=True)["receipt"]
        schema = load_requested_output_schema(self.root, "inference-receipt.schema.json")
        validator = jsonschema.Draft202012Validator(schema)
        validator.validate(receipt)
        for change in ({"routing_role_id": "M00"}, {"actor_kind": "evaluator"},
                       {"actor_id": "juror-math"}, {"role_id": "M00"},
                       {"requested_output_schema": "jury-verdict.schema.json"}):
            forged = {**receipt, **change}
            with self.subTest(change=change), self.assertRaises(jsonschema.ValidationError):
                validator.validate(forged)

    def test_payload_schema_projects_exact_scientific_constraints_immutably(self):
        request = self.request()
        canonical = load_requested_output_schema(self.root, request.requested_output_schema)
        before = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
        payload_schema = agent_proposal_payload_schema(canonical)
        self.assertEqual(payload_schema["additionalProperties"], False)
        self.assertEqual(set(payload_schema["required"]), set(scientific_payload()))
        self.assertFalse(set(payload_schema["properties"]) & {
            "schema_version", "proposal_id", "role_id", "cycle_id", "base_hash", "prompt_version",
        })
        for field in scientific_payload():
            # ADR-060: length bounds above 1024 are enforced canonically only.
            expected = json.loads(
                json.dumps(canonical["properties"][field]),
                object_hook=lambda node: {key: item for key, item in node.items()
                                          if not (key == "maxLength" and item > 1024)})
            self.assertEqual(payload_schema["properties"][field], expected)
        unsafe = json.loads(json.dumps(canonical))
        unsafe["properties"]["risk"]["$ref"] = "#/definitions/untrusted"
        with self.assertRaises(InferenceIntegrityError):
            agent_proposal_payload_schema(unsafe)
        self.assertEqual(json.dumps(canonical, sort_keys=True, separators=(",", ":")), before)
        self.assertEqual(
            (self.root / "config/schemas/agent-proposal.schema.json").read_text(),
            (ROOT / "config/schemas/agent-proposal.schema.json").read_text(),
        )

    def test_payload_schema_is_strict_for_missing_extra_and_protocol_fields(self):
        schema = agent_proposal_payload_schema(load_requested_output_schema(
            self.root, self.request().requested_output_schema,
        ))
        validator = jsonschema.Draft202012Validator(schema)
        validator.validate(scientific_payload())
        missing = scientific_payload()
        del missing["scope"]
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(missing)
        injected = scientific_payload()
        injected["base_hash"] = "b" * 64
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(injected)

    def test_empty_operation_list_is_normalized_without_an_edit(self):
        request = self.request()
        payload = scientific_payload()
        original = {"kind": "operations", "operations": []}
        payload["patch_or_operations"] = original
        proposal = compose_agent_proposal(self.root, request, payload)
        self.assertEqual(proposal["patch_or_operations"]["kind"], "no_op")
        self.assertEqual(payload["patch_or_operations"], original)
        self.assertEqual(proposal["scope"], payload["scope"])
        canonical = load_requested_output_schema(self.root, request.requested_output_schema)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.Draft202012Validator(canonical).validate({**proposal, "patch_or_operations": original})

    def test_form_defects_are_settled_without_touching_the_edit(self):
        """ADR-134: only explanatory text and requests that name no gate are adjusted."""
        request = self.request()
        sentence = "Conferir se a classificação está completa antes de qualquer generalização. " * 3

        def compose(**changes):
            notes = []
            return compose_agent_proposal(self.root, request, {**scientific_payload(), **changes}, notes=notes), notes

        proposal, notes = compose(patch_or_operations={"kind": "unified_diff", "patch": ""})
        self.assertEqual((proposal["patch_or_operations"]["kind"], notes), ("no_op", ["patch_or_operations"]))
        proposal, notes = compose(requested_validations=[sentence, "latex_build"])
        self.assertEqual((proposal["requested_validations"], notes), (["latex_build"], ["requested_validations"]))
        exact = {"kind": "no_op", "justification": "x" * 500}
        proposal, notes = compose(patch_or_operations=exact)
        self.assertEqual((proposal["patch_or_operations"], notes), (exact, []))
        edit = {"op": "replace_text", "target": "latex-source/paper.tex", "match": "a", "value": "b"}
        for changes in (
            {"requested_validations": ["correctness_math: " + sentence]},
            {"patch_or_operations": {"kind": "operations", "operations": [edit, edit]}},
            {"patch_or_operations": {"kind": "operations", "operations": [{**edit, "target": "t" * 513}]}},
            {"patch_or_operations": {"kind": "no_op", "justification": " " * 900}},
            {"patch_or_operations": {"kind": "no_op", "justification": "curta"}},
            {"confidence": 2},
        ):
            with self.subTest(changes=str(changes)[:60]), self.assertRaises(InferenceOutputError):
                compose(**changes)

    def test_schema_diagnostic_names_the_defect_inside_the_chosen_operation(self):
        schema = agent_proposal_model_schema(self.root, "W41")
        payload = {key: value for key, value in scientific_payload().items() if key in schema["properties"]}
        for patch_value, expected in (
            ({"kind": "no_op", "justification": "x" * 501}, "maxLength:patch_or_operations"),
            ({"kind": "operations", "operations": [{"op": "replace_text", "target": "a", "value": "b"}]},
             "required:patch_or_operations"),
            ({"kind": "outro"}, "oneOf:patch_or_operations"),
        ):
            with self.subTest(expected=expected), self.assertRaises(jsonschema.ValidationError) as caught:
                jsonschema.Draft202012Validator(schema).validate(
                    {**payload, "patch_or_operations": patch_value})
            self.assertEqual(InferenceRuntime._schema_diagnostic(caught.exception), expected)

    def test_composition_requires_complete_manuscript_for_whole_file_replace(self):
        request = self.request()
        payload = scientific_payload()
        operation = {"op": "replace", "target": "latex-source/paper.tex",
                     "value": "Ambas as trajetórias se aproximam da origem"}
        payload["patch_or_operations"] = {"kind": "operations", "operations": [operation]}
        with self.assertRaisesRegex(InferenceOutputError, "complete LaTeX document"):
            compose_agent_proposal(self.root, request, payload)
        operation.update(op="replace_text", match="Ambas as trajetórias aproximam-se da origem")
        proposal = compose_agent_proposal(self.root, request, payload)
        self.assertEqual(proposal["patch_or_operations"]["operations"], [operation])

    def test_composition_owns_identity_and_is_deterministic(self):
        request = self.request()
        payload = scientific_payload()
        del payload["dependencies"]
        original = json.loads(json.dumps(payload))
        first = compose_agent_proposal(self.root, request, payload)
        second = compose_agent_proposal(self.root, request, {**payload, "dependencies": []})
        self.assertEqual(payload, original)
        self.assertEqual(first, second)
        self.assertEqual(first["schema_version"], "1.1.0")
        self.assertEqual(first["role_id"], request.role_id)
        self.assertEqual(first["cycle_id"], request.cycle_id)
        self.assertEqual(first["base_hash"], request.base_hash)
        self.assertEqual(first["prompt_version"], request.prompt_version)
        self.assertEqual(first["dependencies"], [])
        self.assertTrue(first["proposal_id"].startswith("p-"))
        self.assertEqual(first["proposal_id"], trusted_protocol_envelope(self.root, request, payload)["proposal_id"])
        self.assertTrue(output_identity_matches(request, first))
        jsonschema.Draft202012Validator(load_requested_output_schema(
            self.root, request.requested_output_schema,
        )).validate(first)

    def test_runtime_fails_closed_for_protocol_injection_and_invalid_science(self):
        request = self.request()
        injected = scientific_payload()
        injected["role_id"] = "S40"
        runtime = SimpleNamespace(root=self.root)
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, json.dumps(injected)),
            (None, "OUTPUT_SCHEMA_INVALID"),
        )
        malformed = scientific_payload()
        malformed["scope"] = []
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, json.dumps(malformed)),
            (None, "OUTPUT_SCHEMA_INVALID"),
        )
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, "{"),
            (None, "OUTPUT_INVALID_JSON"),
        )
        del malformed["scope"]
        diagnostic = {}
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, json.dumps(malformed), diagnostics=diagnostic),
            (None, "OUTPUT_SCHEMA_INVALID"),
        )
        self.assertEqual(diagnostic, {"detail": "required:scope"})

    def test_model_content_accepts_one_json_object_inside_an_exact_fence(self):
        request = self.request()
        runtime = SimpleNamespace(root=self.root)
        payload = scientific_payload()
        raw = json.dumps(payload)
        fenced = f"```json\r\n{raw}\r\n```"
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, fenced),
            (compose_agent_proposal(self.root, request, payload), None),
        )
        for response in ("texto", fenced + " explicação", fenced + "\n" + fenced, json.dumps(raw)):
            with self.subTest(response=response[:35]):
                self.assertIsNone(InferenceRuntime._validated_document(runtime, request, response)[0])
        duplicated = '{"scope":[],' + raw[1:]
        self.assertEqual(
            InferenceRuntime._validated_document(runtime, request, duplicated),
            (None, "OUTPUT_CONTRACT_INVALID"),
        )

    def test_non_agent_schema_remains_canonical_and_backward_compatible(self):
        task = self.task()
        task.update({"role_id": "S40", "task_id": "run-1-S40-c0000", "requested_output_schema": "department-packet.schema.json"})
        shutil.copy(ROOT / "config/schemas/department-packet.schema.json", self.root / "config/schemas/department-packet.schema.json")
        request = InferenceRequest.from_agent_task(
            self.root, task, prompt="review the bounded fixture",
            required_capabilities=["language", "structured_output"], estimate_tokens=20, max_output_tokens=100,
        )
        canonical = load_requested_output_schema(self.root, request.requested_output_schema)
        self.assertEqual(model_output_schema(self.root, request), canonical)


class _FixtureHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):  # noqa: A002
        return

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        self.server.last_body = self.rfile.read(length)
        mode = getattr(self.server, "fixture_mode", self.path)
        if mode == "/timeout":
            time.sleep(1.3)
            return
        if mode == "/closed":
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
            return
        if mode == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/valid")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if mode == "/error":
            self.send_response(500)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if mode == "/malformed":
            raw = b"not-json"
        elif mode == "/oversize":
            raw = b"x" * 2048
        else:
            envelope = {"choices": [{"message": {"content": json.dumps(scientific_payload())}, "finish_reason": "stop"}]}
            if mode == "/valid":
                envelope["usage"] = {"prompt_tokens": 3, "completion_tokens": 4, "prompt_tokens_details": {"cached_tokens": 1}}
            raw = json.dumps(envelope).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        try:
            self.wfile.write(raw)
        except BrokenPipeError:
            pass


class M125LoopbackBackendTests(M125Base):
    @classmethod
    def setUpClass(cls):
        try:
            cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _FixtureHandler)
        except PermissionError as error:
            raise unittest.SkipTest("environment forbids loopback sockets") from error
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def local_target(self, path: str) -> object:
        port = self.server.server_address[1]
        self.server.fixture_mode = path
        value = target(
            "http", backend_type="local_openai_compatible",
            endpoint=f"http://127.0.0.1:{port}/v1/chat/completions",
        )
        return ModelRegistry(policy(value)).target("http")

    def test_request_valid_response_and_usage(self):
        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=4096,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            reasoning_effort="none",
        )
        result = backend.complete(self.request(), self.local_target("/valid"))
        self.assertTrue(result.usage_available)
        self.assertEqual((result.input_tokens, result.output_tokens, result.cache_tokens), (3, 4, 1))
        sent = json.loads(self.server.last_body)
        self.assertEqual(sent["model"], "model-http")
        self.assertEqual(sent["messages"][0]["content"], self.request().prompt)

    def test_usage_absent_remains_unknown(self):
        result = LocalOpenAICompatibleBackend(
            project_root=self.root,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        ).complete(
            self.request(), self.local_target("/usage-absent"),
        )
        self.assertFalse(result.usage_available)
        self.assertIsNone(result.input_tokens)

    def test_malformed_oversize_http_error_redirect_timeout_and_closed_fail(self):
        cases = {
            "/malformed": "BACKEND_FAILURE",
            "/oversize": "BACKEND_FAILURE",
            "/error": "BACKEND_FAILURE",
            "/redirect": "BACKEND_FAILURE",
            "/timeout": "TIMEOUT",
            "/closed": "BACKEND_FAILURE",
        }
        for path, reason in cases.items():
            with self.subTest(path=path):
                backend = LocalOpenAICompatibleBackend(
                    project_root=self.root, max_response_bytes=1024,
                    structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                )
                with self.assertRaises(InferenceBackendError) as caught:
                    backend.complete(self.request(), self.local_target(path))
                self.assertEqual(caught.exception.reason_code, reason)


class M125BackendUnitTests(M125Base):
    class Response:
        def __init__(self, raw: bytes):
            self.raw = raw

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit):
            return self.raw[:limit]

    class Opener:
        def __init__(self, response=None, error=None):
            self.response = response
            self.error = error
            self.request = None

        def open(self, request, timeout):
            self.request = request
            self.timeout = timeout
            if self.error is not None:
                raise self.error
            return self.response

    def local_target(self, *, capabilities=None):
        value = target(
            "unit", backend_type="local_openai_compatible",
            endpoint="http://127.0.0.1:9999/v1/chat/completions",
            capabilities=capabilities,
        )
        return ModelRegistry(policy(value)).target("unit")

    def test_openai_request_and_response_parse_without_persisting_content(self):
        envelope = {
            "choices": [{"message": {"content": json.dumps(scientific_payload())}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 4, "prompt_tokens_details": {"cached_tokens": 1}},
        }
        opener = self.Opener(self.Response(json.dumps(envelope).encode()))
        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=4096,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            reasoning_effort="none",
        )
        backend._opener = opener
        result = backend.complete(self.request(), self.local_target())
        sent = json.loads(opener.request.data)
        self.assertEqual(sent["messages"][0]["content"], self.request().prompt)
        schema = json.loads(
            (self.root / "config/schemas/agent-proposal.schema.json")
            .read_text(encoding="utf-8")
        )
        payload_schema = model_output_schema(self.root, self.request())
        built = build_openai_structured_request(
            dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            endpoint=self.local_target().endpoint,
            model=self.local_target().model,
            prompt=self.request().prompt,
            max_output_tokens=self.request().max_output_tokens,
            target_max_output_tokens=self.local_target().max_output_tokens,
            schema_name="agent_proposal", schema=payload_schema,
            reasoning_effort="none",
        )
        self.assertEqual(built.body_bytes, opener.request.data)
        manifest = built.manifest()
        self.assertEqual(len(built.body_bytes), manifest["request_body_bytes"])
        self.assertEqual(
            manifest["request_body_bytes"],
            manifest["messages_bytes"] + manifest["structured_schema_bytes"]
            + manifest["response_format_envelope_bytes"]
            + manifest["request_envelope_bytes"],
        )
        self.assertEqual(sent["temperature"], 0)
        self.assertEqual(sent["reasoning_effort"], "none")
        self.assertIs(sent["think"], False)
        self.assertEqual(sent["response_format"], {
            "type": "json_schema",
            "json_schema": {
                "name": "agent_proposal", "strict": True, "schema": payload_schema,
            },
        })
        self.assertEqual((result.input_tokens, result.output_tokens, result.cache_tokens), (3, 4, 1))

    def test_native_ollama_structured_chat_disables_thinking_on_loopback(self):
        envelope = {
            "message": {"role": "assistant", "content": json.dumps(scientific_payload())},
            "done": True, "done_reason": "stop", "prompt_eval_count": 3, "eval_count": 4,
        }
        opener = self.Opener(self.Response(json.dumps(envelope).encode()))
        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=4096,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            native_ollama_chat=True,
        )
        backend._opener = opener
        native_target = ModelRegistry(policy(target(
            "ollama-native", backend_type="local_openai_compatible",
            endpoint="http://127.0.0.1:11434/v1/chat/completions",
        ))).target("ollama-native")
        result = backend.complete(self.request(), native_target)
        body = json.loads(opener.request.data)
        self.assertEqual(opener.request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertIs(body["think"], False)
        self.assertEqual(body["options"], {"num_predict": 100, "temperature": 0})
        self.assertEqual(body["format"], model_output_schema(self.root, self.request()))
        self.assertNotIn("reasoning_effort", body)
        self.assertEqual((result.input_tokens, result.output_tokens, result.cache_tokens), (3, 4, 0))
        self.assertEqual(result.finish_reason, "stop")

        with self.assertRaises(InferenceIntegrityError):
            build_ollama_native_structured_request(
                endpoint="https://example.test/v1/chat/completions", model="local",
                prompt="safe", max_output_tokens=10, target_max_output_tokens=100,
                schema={"type": "object"},
            )

    def test_historical_prompt_only_estimate_fits_while_real_request_does_not(self):
        prompt = "x" * 16_000
        schema = model_output_schema(self.root, self.request())
        built = build_openai_structured_request(
            dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            endpoint=self.local_target().endpoint,
            model=self.local_target().model, prompt=prompt,
            max_output_tokens=2048, target_max_output_tokens=2048,
            schema_name="agent_proposal", schema=schema,
        )
        old_prompt_only = (len(prompt.encode("utf-8")) + 3) // 4 + 2048 + 512
        request_upper_bound = (len(built.body_bytes) * 2 + 3) // 4 + 2048 + 512
        self.assertLessEqual(old_prompt_only, 8192)
        self.assertGreater(request_upper_bound, 8192)
        self.assertGreater(len(built.body_bytes), len(prompt.encode("utf-8")))

    def test_structured_dialect_and_endpoint_are_explicit_and_fail_closed(self):
        target_value = self.local_target()
        backend = LocalOpenAICompatibleBackend(project_root=self.root)
        backend._opener = self.Opener(self.Response(b"{}"))
        with self.assertRaises(InferenceBackendError) as missing:
            backend.complete(self.request(), target_value)
        self.assertFalse(missing.exception.sent)
        self.assertIsNone(backend._opener.request)
        with self.assertRaises(ValueError):
            LocalOpenAICompatibleBackend(
                project_root=self.root, structured_output_dialect="automatic",
            )
        with self.assertRaises(InferenceIntegrityError):
            build_openai_structured_request(
                dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                endpoint="http://127.0.0.1:9999/api/chat",
                model=target_value.model, prompt=self.request().prompt,
                max_output_tokens=100,
                target_max_output_tokens=target_value.max_output_tokens,
                schema_name="agent_proposal",
                schema=model_output_schema(self.root, self.request()),
            )

    def test_non_structured_target_is_backward_compatible_but_cannot_fake_capability(self):
        envelope = {"choices": [{"message": {"content": json.dumps(scientific_payload())}, "finish_reason": "stop"}]}
        opener = self.Opener(self.Response(json.dumps(envelope).encode()))
        backend = LocalOpenAICompatibleBackend(max_response_bytes=4096)
        backend._opener = opener
        plain_target = self.local_target(capabilities=["language"])
        backend.complete(
            self.request(capabilities=["language"]), plain_target,
        )
        sent = json.loads(opener.request.data)
        self.assertNotIn("response_format", sent)
        self.assertNotIn("temperature", sent)
        refusing = self.Opener(self.Response(json.dumps(envelope).encode()))
        backend._opener = refusing
        with self.assertRaises(InferenceBackendError) as caught:
            backend.complete(self.request(), plain_target)
        self.assertEqual(caught.exception.reason_code, "ROUTE_CAPABILITY_INSUFFICIENT")
        self.assertIsNone(refusing.request)

    def test_structured_schema_path_and_document_fail_closed_before_send(self):
        outside = self.root / "outside.schema.json"
        outside.write_text('{"$id":"agent-proposal.schema.json","type":"object"}', encoding="utf-8")
        schema_path = self.root / "config/schemas/agent-proposal.schema.json"
        with self.assertRaises(InferenceIntegrityError):
            load_requested_output_schema(self.root, "../outside.schema.json")
        with self.assertRaises(InferenceIntegrityError):
            load_requested_output_schema(self.root, str(outside))
        schema_path.unlink()
        schema_path.symlink_to(outside)
        with self.assertRaises(InferenceIntegrityError):
            load_requested_output_schema(self.root, "agent-proposal.schema.json")
        schema_path.unlink()

        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=4096,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        )
        for raw in (
            None,
            "not-json",
            '{"$id":"agent-proposal.schema.json","type":7}',
            '{"$id":"different.schema.json","type":"object"}',
        ):
            with self.subTest(raw=raw):
                if raw is not None:
                    schema_path.write_text(raw, encoding="utf-8")
                opener = self.Opener(self.Response(b"{}"))
                backend._opener = opener
                with self.assertRaises(InferenceBackendError) as caught:
                    backend.complete(self.request(), self.local_target())
                self.assertFalse(caught.exception.sent)
                self.assertIsNone(opener.request)
                if schema_path.exists():
                    schema_path.unlink()

    def test_unknown_usage_malformed_oversize_redirect_and_timeout_fail_closed(self):
        no_usage = {"choices": [{"message": {"content": json.dumps(scientific_payload())}, "finish_reason": "stop"}]}
        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, max_response_bytes=4096,
            structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        )
        backend._opener = self.Opener(self.Response(json.dumps(no_usage).encode()))
        self.assertFalse(backend.complete(self.request(), self.local_target()).usage_available)
        malformed_finish = {"choices": [{"message": {"content": "{}"}, "finish_reason": []}]}
        error_body = io.BytesIO(b"synthetic response body")
        cases = [
            (self.Response(b"not-json"), None, "BACKEND_FAILURE"),
            (self.Response(json.dumps(malformed_finish).encode()), None, "BACKEND_FAILURE"),
            (self.Response(b"x" * 2048), None, "BACKEND_FAILURE"),
            (None, TimeoutError(), "TIMEOUT"),
            (None, http.client.RemoteDisconnected("closed without response"), "BACKEND_FAILURE"),
            (None, urllib.error.URLError(ConnectionResetError("closed")), "BACKEND_FAILURE"),
            (None, urllib.error.HTTPError("http://127.0.0.1/", 302, "redirect", {}, error_body), "BACKEND_FAILURE"),
        ]
        for response, error, reason in cases:
            with self.subTest(reason=reason, error=type(error).__name__ if error else "response"):
                candidate = LocalOpenAICompatibleBackend(
                    project_root=self.root, max_response_bytes=1024,
                    structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                )
                candidate._opener = self.Opener(response, error)
                with self.assertRaises(InferenceBackendError) as caught:
                    candidate.complete(self.request(), self.local_target())
                self.assertEqual(caught.exception.reason_code, reason)
        self.assertTrue(error_body.closed)

    def test_backend_rejects_invalid_endpoint_before_dispatch(self):
        backend = LocalOpenAICompatibleBackend(
            project_root=self.root, structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        )
        opener = self.Opener()
        backend._opener = opener
        for endpoint in (
            "http://127.0.0.1:65536/v1/chat/completions",
            "http://127.0.0.1/v1/chat/completions?fixture=1",
            "http://127.0.0.1/v1/chat/completions#fixture",
        ):
            with self.subTest(endpoint=endpoint):
                with self.assertRaises(InferenceBackendError) as caught:
                    backend.complete(self.request(), replace(self.local_target(), endpoint=endpoint))
                self.assertFalse(caught.exception.sent)
                self.assertIsNone(opener.request)


class M125PrimeBoundaryTests(unittest.TestCase):
    def test_prime_selection_is_not_claimed_and_adapter_signature_stays_minimal(self):
        import inspect
        from article_loop.adapters import PrimeRLMAdapter

        self.assertEqual(PRIME_PER_CHILD_MODEL_SELECTION, "unknown_on_current_version")
        self.assertEqual(list(inspect.signature(PrimeRLMAdapter.spawn).parameters), ["self", "prompt", "name"])
        source = inspect.getsource(PrimeRLMAdapter.spawn)
        self.assertIn("self.rlm_api.spawn", source)
        self.assertNotIn("model=", source)


if __name__ == "__main__":
    unittest.main()
