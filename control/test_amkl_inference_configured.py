"""Phase 3 configuration, accounting and failure tests with synthetic HTTP only."""

from dataclasses import replace
import json
import os
import socket
from threading import Barrier, Thread
from unittest import TestCase, mock

import yaml

from article_loop.budget import BudgetExceeded, BudgetStateError
from article_loop.inference import (
    InferenceBackendError, InferenceConfigError, InferenceIntegrityError, InferenceOutputError, InferenceRoutingError, InferenceRuntime, ModelRegistry,
    canonical_bytes, sha256, validate_provider_receipt,
)
from article_loop.inference_providers import amkl_inference_policy, inference_policy, provider_target
from article_loop.ingestion import _tool
from control.test_inference_providers import ENV, ROOT, SECRET, _Opener, _Response, _envelope, _http_error
from control.test_m125_inference_routing import M125Base, scientific_payload
from scripts import local_loopback_full_cycle as runner


class ConfiguredSelectionTests(TestCase):
    def load(self, modality):
        return yaml.safe_load((ROOT / "docs/examples" / f"amkl-inference-{modality}.yaml").read_bytes())

    def test_examples_have_no_alternate_routes_and_explicit_remote_context(self):
        for modality in ("local", "remote", "hybrid"):
            with self.subTest(modality=modality):
                policy, scope = amkl_inference_policy(self.load(modality))
                self.assertEqual(scope["modality"], modality)
                registry = ModelRegistry(policy, privacy_mode=scope["privacy"])
                self.assertEqual(len(registry.role_routes), 19)
                self.assertFalse(registry.escalation_enabled)
                self.assertTrue(all(len(route["targets"]) == 1 for route in registry.role_routes.values()))
                self.assertTrue(all(target.fallback_target is None for target in registry.targets.values()))

    def test_rejects_remote_without_consent_and_overlapping_jury_identity(self):
        remote = self.load("remote")
        remote["remote_context_roles"].remove("juror-math")
        with self.assertRaisesRegex(InferenceConfigError, "permission"):
            amkl_inference_policy(remote)
        for field in ("model", "independence_group", "local_digest"):
            hybrid = self.load("hybrid")
            hybrid["targets"]["meta"][field] = hybrid["targets"]["producer"][field]
            with self.assertRaisesRegex(InferenceConfigError, "evaluator models"):
                amkl_inference_policy(hybrid)
        hybrid = self.load("hybrid")
        hybrid["targets"]["scope"].pop("accept_unverified_structured_output")
        with self.assertRaisesRegex(InferenceConfigError, "acknowledge"):
            amkl_inference_policy(hybrid)

    def test_ingestion_tools_do_not_inherit_provider_credentials(self):
        with mock.patch.dict(os.environ, {ENV: SECRET, "COMMAND_CODE_API_KEY": SECRET}), mock.patch(
                "article_loop.ingestion.subprocess.run") as run:
            run.return_value.returncode = 0
            _tool(["pdfinfo", "fixture.pdf"], error="fixture")
        environment = run.call_args.kwargs["env"]
        self.assertNotIn(ENV, environment)
        self.assertNotIn("COMMAND_CODE_API_KEY", environment)

    def test_local_preflight_rejects_cloud_and_digest_mismatch(self):
        policy, scope = amkl_inference_policy(self.load("local"))
        registry = ModelRegistry(policy, privacy_mode=scope["privacy"])
        entries = [{"model": target.model, "digest": target.serving.local_digest}
                   for target in registry.targets.values()]
        with mock.patch.object(runner, "_ollama_catalog", return_value={"models": entries}):
            runner._check_ollama_digests(*registry.targets.values())
            entries[0]["remote_host"] = "https://cloud.invalid"
            with self.assertRaisesRegex(runner.LocalCycleError, "pinned local digest"):
                runner._check_ollama_digests(*registry.targets.values())
            del entries[0]["remote_host"]
            entries[0]["digest"] = "a" * 64
            with self.assertRaisesRegex(runner.LocalCycleError, "pinned local digest"):
                runner._check_ollama_digests(*registry.targets.values())


class ConfiguredRuntimeTests(M125Base):
    def setUp(self):
        super().setUp()
        self.block_network = mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        self.block_network.start()
        self.addCleanup(self.block_network.stop)

    def setup_runtime(self, opener, *, limit=30_000, provider="openrouter", dialect=None, free=False, valid_until=None):
        target = provider_target(
            provider, target_id="prod", model="vendor/model-a", independence_group="production",
            context_limit=8192, max_output_tokens=100, timeout_seconds=1, paid=not free,
            accept_unverified_structured_output=True,
            pricing={"currency": "USD", "input_microunits_per_million": 0 if free else 1_000_000,
                     "output_microunits_per_million": 0 if free else 3_000_000},
        )
        target["serving"] = {
            "local_digest": None,
            "upstream": "fixture" if provider == "openrouter" else None,
            "reported_upstream": "Fixture" if provider == "openrouter" else None,
        }
        if valid_until is not None:
            target["valid_until"] = valid_until
        if free:
            limit = 0
        if dialect is not None:
            target["schema_dialect"] = dialect
        route_policy = inference_policy([target], {"W41": ["prod"]}, privacy_mode="scoped_remote")
        route_policy["escalation"] = {"enabled": False, "max_route_attempts": 1}
        registry = ModelRegistry(route_policy, privacy_mode="scoped_remote")
        ledger = self.ledger(route_policy, config_hash="c" * 64, profile="calibration", live_enabled=True,
                             currency="USD", max_run_cost_microunits=limit)
        ledger.authorize({
            "run_id": "run-1", "profile": "calibration", "config_hash": "c" * 64,
            "provider": None, "model": None, "routing_policy_hash": registry.policy_hash,
            "token_limit": 200, "approved_at": self.clock.now_utc(), "approval_reference": "offline-phase-three",
            "max_run_cost_microunits": limit, "currency": "USD",
        })
        backend = runner._backends(self.root, registry)[target["backend_type"]]
        backend._opener = opener
        self.runtime = InferenceRuntime(self.root, ledger, registry, {target["backend_type"]: backend})
        self.req = self.request(context_hash="d" * 64, privacy_mode="scoped_remote")

    def envelope(self, content=None, **fields):
        body = {"model": "vendor/model-a", "provider": "Fixture"} | fields
        return _envelope(json.dumps(scientific_payload()) if content is None else content, **body)

    def dispatch(self, request=None):
        with mock.patch.dict(os.environ, {ENV: SECRET, "COMMAND_CODE_API_KEY": SECRET}, clear=False):
            return self.runtime.execute(request or self.req, live=True)

    def reservations(self):
        return self.runtime.ledger.status(current_cycle=0)["reservations"]

    def test_missing_credential_does_not_reserve_or_send(self):
        opener = _Opener(_Response(self.envelope()))
        self.setup_runtime(opener)
        with mock.patch.dict(os.environ, {ENV: ""}), self.assertRaises(InferenceBackendError) as caught:
            self.runtime.execute(self.req, live=True)
        self.assertEqual(caught.exception.detail, "credential_missing")
        self.assertEqual(opener.requests, [])
        self.assertEqual(self.reservations(), [])

    def test_confirmed_cost_rounds_up_and_receipt_is_hash_bound(self):
        opener = _Opener(_Response(self.envelope().replace(b"0.000123", b"0.0001230000001")))
        self.setup_runtime(opener)
        first = self.dispatch()
        receipt = first["receipt"]
        evidence = receipt["provider_evidence"]
        self.assertEqual(receipt["cost_microunits"], 124)
        self.assertEqual(evidence["quoted_cost_microunits"], 32)
        self.assertEqual(evidence["provider_cost"], "0.0001230000001")
        self.assertEqual(evidence["cost_status"], "confirmed")
        self.assertEqual(first["reconciled"]["inference_receipt_sha256"], receipt["receipt_hash"])
        self.assertTrue(self.dispatch()["replayed"])
        self.assertEqual(len(opener.requests), 1)
        self.assertNotIn(SECRET, str(self.runtime.ledger.logger.read_events()))

    def test_subset_dialect_projects_transport_and_binds_it_to_the_receipt(self):
        opener = _Opener(_Response(self.envelope()))
        self.setup_runtime(opener, dialect="json_schema_subset_v1")
        receipt = self.dispatch()["receipt"]
        schema = json.loads(opener.requests[0].data)["response_format"]["json_schema"]["schema"]
        self.assertNotIn("uniqueItems", json.dumps(schema))
        self.assertIn("anyOf", schema["properties"]["patch_or_operations"])
        self.assertEqual(receipt["provider_evidence"]["transport_schema_sha256"],
                         sha256(canonical_bytes(schema)))
        reservation, = self.reservations()
        route = next(item for item in self.runtime.store.routes()
                     if item["route_decision_hash"] == receipt["route_decision_hash"])
        validate_provider_receipt(receipt, route, reservation, self.runtime.registry)

    def test_duplicates_accepted_by_the_transport_are_rejected_locally(self):
        payload = scientific_payload()
        payload["evidence_locators"] = ["loc", "loc"]
        opener = _Opener(_Response(self.envelope(json.dumps(payload))))
        self.setup_runtime(opener, dialect="json_schema_subset_v1")
        with self.assertRaises(InferenceOutputError):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["finish_reason"], "schema_invalid")

    def rejected(self):
        path, = (self.runtime.store.inference_dir / "rejected").iterdir()
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        return path.read_bytes()

    def test_length_with_zero_reported_usage_debits_the_ceiling(self):
        body = self.envelope("{\"scope\"", usage={"prompt_tokens": 11, "completion_tokens": 0, "cost": 0},
                             choices=[{"message": {"content": "{\"scope\""}, "finish_reason": "length"}])
        self.setup_runtime(_Opener(_Response(body)))
        with self.assertRaisesRegex(InferenceOutputError, "USAGE_UNAVAILABLE"):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertFalse(receipt["usage_available"])
        self.assertEqual(receipt["cost_microunits"], 8492)
        self.assertEqual(self.reservations()[0]["status"], "UNCERTAIN")
        self.assertEqual(self.rejected(), b"{\"scope\"")

    def test_null_content_keeps_the_raw_envelope_without_retry(self):
        body = self.envelope(choices=[{"message": {"content": None}, "finish_reason": "length"}])
        opener = _Opener(_Response(body))
        self.setup_runtime(opener)
        with self.assertRaises(InferenceBackendError):
            self.dispatch()
        self.assertEqual(self.rejected(), body)
        self.assertEqual(self.reservations()[0]["status"], "UNCERTAIN")
        self.assertEqual(len(opener.requests), 1)

    def test_schema_invalid_response_is_preserved_with_the_receipt_hash(self):
        content = json.dumps(scientific_payload())[:-1] + ', "confidence": 1}'
        self.setup_runtime(_Opener(_Response(self.envelope(content))))
        with self.assertRaises(InferenceOutputError):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(sha256(self.rejected()), receipt["response_hash"])
        self.assertNotIn("confidence", str(self.runtime.ledger.logger.read_events()))

    def test_oversized_string_is_a_rejected_answer_not_a_harness_fault(self):
        payload = scientific_payload()
        payload["scope"] = ["abc " + "".join(str(n) for n in range(900))]
        self.setup_runtime(_Opener(_Response(self.envelope(json.dumps(payload)))))
        with self.assertRaises(InferenceOutputError):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["finish_reason"], "schema_invalid")

    def test_free_route_dispatches_with_a_zero_ceiling_and_any_charge_blocks(self):
        opener = _Opener(_Response(self.envelope().replace(b"0.000123", b"0")))
        self.setup_runtime(opener, free=True)
        receipt = self.dispatch()["receipt"]
        self.assertEqual((receipt["cost_microunits"], receipt["provider_evidence"]["cost_status"]), (0, "confirmed"))
        self.assertEqual(self.reservations()[0]["status"], "RECONCILED")
        opener.response = _Response(self.envelope())
        with self.assertRaisesRegex(InferenceOutputError, "COST_OVERRUN"):
            self.dispatch(replace(self.req, task_id="second-task"))
        with self.assertRaises(BudgetExceeded):
            self.dispatch(replace(self.req, task_id="third-task"))
        self.assertEqual(len(opener.requests), 2)

    def test_expired_model_or_local_path_never_reserves_or_sends(self):
        for options, leak in (({"valid_until": "2000-01-01"}, False), ({}, True)):
            with self.subTest(options=options, leak=leak), M125BaseContext(self):
                opener = _Opener(_Response(self.envelope()))
                self.setup_runtime(opener, **options)
                request = self.req
                if leak:
                    prompt = f"see {self.root}/state"
                    request = replace(request, prompt=prompt, prompt_hash=sha256(prompt.encode()))
                with self.assertRaises(InferenceRoutingError):
                    self.dispatch(request)
                self.assertEqual(self.reservations(), [])
                self.assertEqual(opener.requests, [])

    def test_reported_fraction_rounds_up_at_the_integer_accounting_limit(self):
        raw = self.envelope().replace(b"0.000123", b"9223372036854.775806000000000001")
        opener = _Opener(_Response(raw))
        self.setup_runtime(opener)
        with self.assertRaisesRegex(InferenceOutputError, "COST_OVERRUN"):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["cost_microunits"], 2**63 - 1)
        self.assertEqual(len(opener.requests), 1)

    def test_command_code_estimate_keeps_full_reserve_and_shared_ceiling(self):
        opener = _Opener(_Response(self.envelope(usage={"prompt_tokens": 11, "completion_tokens": 7})))
        self.setup_runtime(opener, provider="command_code", limit=10_000)
        first = self.dispatch()["receipt"]
        self.assertEqual(first["provider_evidence"]["cost_status"], "estimated")
        self.assertEqual(first["provider_evidence"]["quoted_cost_microunits"], 32)
        self.assertEqual(first["cost_microunits"], 8492)
        with self.assertRaises(BudgetExceeded):
            self.dispatch(replace(self.req, task_id="second-task"))
        self.assertEqual(len(opener.requests), 1)

    def test_known_currency_is_required_to_use_command_code_cost(self):
        opener = _Opener(_Response(self.envelope()))
        self.setup_runtime(opener, provider="command_code")
        with self.assertRaisesRegex(InferenceOutputError, "CURRENCY_UNVERIFIED"):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["provider_evidence"]["cost_status"], "unknown")
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(receipt["cost_microunits"], 8492)

    def test_request_over_shared_budget_never_dispatches(self):
        opener = _Opener(_Response(self.envelope()))
        self.setup_runtime(opener, limit=8491)
        with self.assertRaises(BudgetExceeded):
            self.dispatch()
        self.assertEqual(opener.requests, [])
        self.assertEqual(self.reservations(), [])

    def test_confirmed_overrun_is_recorded_and_blocks_further_reservations(self):
        opener = _Opener(_Response(self.envelope().replace(b"0.000123", b"0.1")))
        self.setup_runtime(opener, limit=10_000)
        with self.assertRaisesRegex(InferenceOutputError, "COST_OVERRUN"):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["cost_microunits"], 100_000)
        self.assertIsNone(receipt["output_sha256"])
        self.assertTrue(self.reservations()[0]["over_cost_reserve"])
        with self.assertRaises(BudgetExceeded):
            self.dispatch(replace(self.req, task_id="second-task"))
        self.assertEqual(len(opener.requests), 1)

    def test_served_model_mismatch_is_recorded_without_scientific_output_or_retry(self):
        opener = _Opener(_Response(self.envelope(model="vendor/alternate")))
        self.setup_runtime(opener)
        for _ in range(2):
            with self.assertRaisesRegex(InferenceOutputError, "IDENTITY_MISMATCH"):
                self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["model"], "vendor/model-a")
        self.assertEqual(receipt["provider_evidence"]["served_model"], "vendor/alternate")
        self.assertIsNone(receipt["output_sha256"])
        self.assertEqual(len(opener.requests), 1)

    def test_upstream_mismatch_has_no_fallback(self):
        opener = _Opener(_Response(self.envelope(provider="Unexpected")))
        self.setup_runtime(opener)
        with self.assertRaisesRegex(InferenceOutputError, "IDENTITY_MISMATCH"):
            self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["provider_evidence"]["served_upstream"], "Unexpected")
        self.assertEqual(len(opener.requests), 1)

    def test_invalid_structured_payload_is_accounted_for_and_replay_still_fails(self):
        opener = _Opener(_Response(self.envelope(content='{"patch":')))
        self.setup_runtime(opener)
        for _ in range(2):
            with self.assertRaisesRegex(InferenceOutputError, "schema"):
                self.dispatch()
        receipt, = self.runtime.store.receipts()
        self.assertEqual(receipt["finish_reason"], "schema_invalid")
        self.assertEqual(len(opener.requests), 1)

    def test_failures_after_dispatch_are_uncertain_without_retry(self):
        for error, data, detail in (
            (_http_error(401), None, "http_401_auth_rejected"),
            (_http_error(403), None, "http_403_auth_rejected"),
            (_http_error(429), None, "http_429_rate_limited"),
            (socket.timeout(), None, None),
            (None, b"{", None),
            (None, self.envelope(content=SECRET), None),
        ):
            with self.subTest(detail=detail, error=type(error).__name__, response=bool(data)):
                with M125BaseContext(self):
                    opener = _Opener(_Response(data) if data else None, error)
                    self.setup_runtime(opener)
                    with self.assertRaises(InferenceBackendError) as caught:
                        self.dispatch()
                    self.assertEqual(caught.exception.detail, detail)
                    self.assertEqual(self.reservations()[0]["status"], "UNCERTAIN")
                    call_id = self.reservations()[0]["call_id"]
                    self.assertEqual(self.runtime.reconcile_interrupted(), {"reconciled": [], "unresolved": [call_id]})
                    with self.assertRaises(BudgetStateError):
                        self.dispatch()
                    self.assertEqual(len(opener.requests), 1)
                    self.assertNotIn(SECRET, str(self.runtime.ledger.logger.read_events()))

    def test_interruption_recovers_durable_evidence_once_without_dispatch(self):
        for point in ("after_admit", "after_output", "after_receipt", "after_reconcile"):
            with self.subTest(point=point), M125BaseContext(self):
                opener = _Opener(_Response(self.envelope()))
                self.setup_runtime(opener)

                def interrupt(stage):
                    if stage == point:
                        raise KeyboardInterrupt()

                self.runtime.fault = interrupt
                with self.assertRaises(KeyboardInterrupt):
                    self.dispatch()
                call_id = self.reservations()[0]["call_id"]
                offline = InferenceRuntime(self.root, self.runtime.ledger, self.runtime.registry, {})
                expected = {
                    "reconciled": [call_id] if point in {"after_output", "after_receipt"} else [],
                    "unresolved": [call_id] if point == "after_admit" else [],
                }
                self.assertEqual(offline.reconcile_interrupted(), expected)
                self.assertEqual(offline.reconcile_interrupted(), {"reconciled": [], "unresolved": expected["unresolved"]})
                if point == "after_admit":
                    with self.assertRaises(InferenceBackendError):
                        self.dispatch()
                    self.assertEqual(self.reservations()[0]["status"], "UNCERTAIN")
                else:
                    self.assertTrue(self.dispatch()["replayed"])
                self.assertEqual(len(opener.requests), int(point != "after_admit"))
                self.assertEqual(len(self.runtime.ledger._state_locked()["reservations"]), 1)

    def test_concurrent_admission_has_one_dispatch(self):
        opener = _Opener(_Response(self.envelope()))
        self.setup_runtime(opener)
        # The reserve can race between idempotent readers, but admission may
        # have only one owner. Exercise both callers against the same request.
        entered = Barrier(2)
        original = self.runtime.store.receipt_for_call

        def before_reserve(call_id):
            value = original(call_id)
            entered.wait(timeout=10)
            return value

        def execute():
            try:
                results.append(self.runtime.execute(self.req, live=True)["receipt"])
            except (InferenceBackendError, BudgetStateError, InferenceIntegrityError) as error:
                results.append(error)

        results = []
        with mock.patch.dict(os.environ, {ENV: SECRET}), mock.patch.object(
                self.runtime.store, "receipt_for_call", side_effect=before_reserve):
            threads = [Thread(target=execute) for _ in range(2)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=15)
        self.assertFalse(any(thread.is_alive() for thread in threads))
        self.assertEqual(len(results), 2)
        self.assertEqual(len(opener.requests), 1)


class M125BaseContext:
    """Give each failure injection a new immutable attempt and ledger."""

    def __init__(self, test):
        self.test = test

    def __enter__(self):
        self.test.temp.cleanup()
        M125Base.setUp(self.test)

    def __exit__(self, *args):
        self.test.temp.cleanup()
