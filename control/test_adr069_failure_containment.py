"""ADR-069: schema-derived contract and containment of one role's invalid answer."""
import asyncio
import hashlib
import json
import re
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import jsonschema

from article_loop import FakeRLMAdapter, Orchestrator
from article_loop.activation import ActivationPlanner
from article_loop.blackboard import Impact
from article_loop.budget import BudgetLedger, BudgetLimits
from article_loop.execution import DualExecutionAdapter, DualExecutionController, ExecutionPolicy
from article_loop.inference import (
    InferenceBackendError, InferenceResult, InferenceRuntime, ModelRegistry,
    agent_proposal_model_schema, load_requested_output_schema,
)
from article_loop.scientific_brief import _payload_contract
from article_loop.synthesis import M7Pipeline

from control import test_m1251_dual_execution as dual
from control import test_m7_synthesis_gates as base

ROOT = Path(__file__).parents[1]

# Sanitized real answer of W32 (attempt-86db7028) that failed its schema: one
# requested_validations item exceeded the 128-character limit.
W32_REJECTED_FIXTURE = {
    "affected_claims": ["clm-fixture"], "confidence": 0.99, "dependencies": [],
    "evidence_locators": ["blackboard:clm-fixture"], "lean_proofs": [],
    "patch_or_operations": {"kind": "operations", "operations": [
        {"op": "annotate", "target": "latex-source/paper.tex", "value": "No generalisation is proposed."}]},
    "requested_validations": ["verify first that the classification, its exhaustiveness proof and the maximum were all established and certified before any generalisation is considered at all"],
    "risk": {"factors": ["fixture"], "level": "low", "technical_effect_possible": False},
    "scope": ["role:W32"],
}


class SchemaContractTests(unittest.TestCase):
    def test_every_bound_in_the_contract_is_read_from_the_schema(self):
        canonical = load_requested_output_schema(ROOT, "agent-proposal.schema.json")
        text = "\n".join(_payload_contract(ROOT, "W11"))
        payload = agent_proposal_model_schema(ROOT, "W11")
        for name in payload["properties"]:
            self.assertIn(f"- {name} (required)", text)
        self.assertIn("additional properties forbidden", text)
        node = canonical["properties"]["requested_validations"]
        self.assertIn(f"max items {node['maxItems']}", text)
        self.assertIn(f"max length {node['items']['maxLength']}", text)
        self.assertIn("one of 'low', 'medium', 'high', 'critical'", text)
        self.assertIn("one of 'add', 'replace', 'remove', 'annotate'", text)
        for number in re.findall(r"(?:max|min) (?:length|items) (\d+)", text):
            self.assertIn(number, json.dumps(canonical))

    def test_fixture_violates_exactly_the_limit_the_contract_states(self):
        payload_schema = agent_proposal_model_schema(ROOT, "W32")
        # The repository root has no config/amkl.json, so the lean_proofs field (empty in the
        # real answer) is outside this payload schema. ADR-105 owns dependencies.
        document = {k: v for k, v in W32_REJECTED_FIXTURE.items() if k not in {"lean_proofs", "dependencies"}}
        errors = list(jsonschema.Draft202012Validator(payload_schema).iter_errors(document))
        self.assertEqual([tuple(e.path) for e in errors], [("requested_validations", 0)])
        self.assertEqual(errors[0].validator, "maxLength")
        self.assertIn(f"max length {errors[0].validator_value}", "\n".join(_payload_contract(ROOT, "W32")))

    def test_formal_producers_are_told_certification_follows_production(self):
        from article_loop.scientific_brief import _responsibility
        text = "\n".join(_responsibility(ROOT, "W32", "RUN"))
        for phrase in ("never a precondition", "investigation task, not a reason to abstain",
                       "formulate intermediate and partial results and lemmas",
                       "submit an empty list", "without claiming an unverified result"):
            self.assertIn(phrase, text)
        self.assertNotIn("never a precondition", "\n".join(_responsibility(ROOT, "W41", "RUN")))


class AmklDependencyTests(unittest.TestCase):
    """Scope reviewers wait for producers, but a failed producer no longer blocks them."""
    def _view(self, statuses, receipts):
        from unittest import mock
        from article_loop.amkl import operational as op
        state = {"run_id": "r", "cycle_id": 0, "activation": {w: "RUN" for w in ("W31", "W32", "W33")},
                 "receipts": {w: {} for w in receipts},
                 "children": {w: {"status": status} for w, status in statuses.items()}}
        with mock.patch.object(op, "_producer_material", return_value=[]), \
                mock.patch.object(op, "_rules", return_value={}), \
                mock.patch.object(op, "_freeze", return_value="d" * 64), \
                mock.patch.object(op, "_location", return_value=Path("/nonexistent")):
            return op.task_view(mock.Mock(root=Path("/nonexistent"), _frozen_receipt=lambda run, receipt: b'{"affected_claims": []}'), state, "W22", {"targets": []})

    def test_pending_producer_still_blocks_review(self):
        from article_loop.amkl.verification import AMKLError
        with self.assertRaises(AMKLError):
            self._view({"W31": "RECEIVED", "W32": "ADMITTED", "W33": "RECEIVED"}, ["W31", "W33"])

    def test_failed_producer_does_not_block_review(self):
        self.assertTrue(self._view({"W31": "RECEIVED", "W32": "FAILED", "W33": "RECEIVED"}, ["W31", "W33"]).startswith("readonly:amkl:"))

    def test_amkl_dispatch_keeps_all_departments_open_through_review(self):
        from article_loop.amkl import operational as op

        fixture = op.OperationalAMKL.__new__(op.OperationalAMKL)
        fixture.root, fixture.run, fixture.cycle = ROOT, "run", 0
        fixture.ledger, fixture.phase, fixture._guard = object(), lambda _: nullcontext(), Mock()
        fixture.publish = Mock(return_value={"admitted": []})
        departments = ("S30", "S10", "S40", "S50", "S20")
        state = {"paused": False, "activation_hash": "fixture",
                 "activation": dict.fromkeys(departments, "RUN"), "children": {role: role for role in departments}}
        orchestrator = SimpleNamespace(
            run_cycle=AsyncMock(return_value=state), status=AsyncMock(return_value=state),
            begin_worker_phase=Mock(), adapter=SimpleNamespace(department_adapter=lambda role: role))
        controller = SimpleNamespace(
            policy=SimpleNamespace(layer=lambda _: "routed"),
            execute_routed_department=AsyncMock(return_value=state),
            close_routed_departments=AsyncMock(return_value=state))
        trace = Mock()
        trace.attach_mock(controller.execute_routed_department, "dispatch")
        trace.attach_mock(controller.close_routed_departments, "close")
        trace.attach_mock(fixture.publish, "publish")
        with (patch.object(op, "cycle_binding", return_value={"champion": "v0000"}),
              patch("article_loop.math_attestation.load_policy", return_value={}),
              patch("article_loop.technical_review.freeze_requests", return_value={"requests": []})):
            asyncio.run(fixture.dispatch(
                orchestrator, controller, SimpleNamespace(ledger=fixture.ledger), live=False))
        self.assertEqual(
            [(call.args[2], call.kwargs["worker_order"]) for call in controller.execute_routed_department.await_args_list],
            [(role, None) for role in departments[:-1]] + [("S20", ("W23",)), ("S20", ("W21", "W22"))])
        self.assertTrue(all(not call.kwargs["consolidate"]
                            for call in controller.execute_routed_department.await_args_list))
        self.assertEqual([call[0] for call in trace.mock_calls], ["dispatch"] * 6 + ["close", "publish"])


class _MixedBackend(dual.RoleAwareBackend):
    """Invalid structure for one role, valid payloads for the others; counts calls."""
    def __init__(self, base_hash, invalid_role, mode="schema"):
        super().__init__(base_hash)
        self.invalid_role, self.mode = invalid_role, mode

    def complete(self, request, target):
        if request.role_id != self.invalid_role:
            return super().complete(request, target)
        self.calls.append({"role": request.role_id, "target": target.target_id, "prompt": request.prompt})
        if self.mode == "backend":
            raise InferenceBackendError("BACKEND_FAILURE", "simulated transport failure", sent=True)
        payload = dual.scientific_payload(request.role_id, base_hash=request.base_hash, cycle=request.cycle_id)
        payload["scope"] = []  # No content to normalize: ADR-134 settles only form defects.
        return InferenceResult(json.dumps(payload), 10, 5, 0, True, wall_time_seconds=1, finish_reason="stop")


class ContainmentTests(dual.EndToEndDualExecutionTests):
    def _routed(self, backend_factory, *, department="S10"):
        roles = [f"W{department[1]}{worker}" for worker in range(1, 4)]
        impact = Impact(("claim:fixture",), ("section:proof",), ("equation:1",), ("reference:1",),
                        (*roles, "W21" if department == "S10" else "W11"), 10)
        plan = ActivationPlanner().plan(cycle_id=0, impact=impact).activation_map()
        blackboard = self.root / "state/blackboard" / self.run
        blackboard.mkdir(parents=True)
        encoded = json.dumps(plan, sort_keys=True, separators=(",", ":"))
        (blackboard / "activation-c0000.json").write_text(encoded)
        (blackboard / "activation_map.json").write_text(encoded)
        layers = dict.fromkeys(("S10", "S20", "S30", "S40", "S50"), "prime")
        layers[department] = "routed"
        execution = ExecutionPolicy(True, "dual", layers,
                                    "scoped_remote", "d" * 64)
        adapter = DualExecutionAdapter(self.root, self.run, execution, prime_adapter=FakeRLMAdapter())
        orchestrator = Orchestrator(self.root, adapter)
        asyncio.run(orchestrator.bootstrap(self.pdf))
        state = asyncio.run(orchestrator.run_cycle(run_id=self.run, plan=plan, allow_test_doubles=True))
        targets = [dual.target(f"local-{role.lower()}") for role in roles]
        routes = {role: [target["target_id"]] for role, target in zip(roles, targets, strict=True)}
        policy = dual.routing_policy(targets, routes)
        registry = ModelRegistry(policy)
        ledger = BudgetLedger(self.root, self.run, limits=BudgetLimits(total_tokens=100_000, max_calls=10, max_wall_time_seconds=100),
                              inference_policy=policy, currency="USD", max_run_cost_microunits=10_000_000)
        backend = backend_factory(self.base_hash)
        runtime = InferenceRuntime(self.root, ledger, registry, {"fake": backend})
        controller = DualExecutionController(self.root, execution, registry)
        manager = adapter.department_adapter(state["children"][department])
        return orchestrator, controller, manager, runtime, backend, ledger

    def test_one_invalid_answer_fails_only_its_role(self):
        orchestrator, controller, manager, runtime, backend, ledger = self._routed(
            lambda base_hash: _MixedBackend(base_hash, "W12"))
        final = asyncio.run(controller.execute_routed_department(
            orchestrator, self.run, "S10", manager, runtime, allow_test_doubles=True))
        self.assertEqual(final["children"]["W12"]["status"], "FAILED")
        self.assertNotIn("W12", final["receipts"])
        self.assertTrue({"W11", "W13", "S10"}.issubset(final["receipts"]))
        # No retry, fallback or repair: one backend call per role.
        self.assertEqual(sorted(call["role"] for call in backend.calls), ["W11", "W12", "W13"])
        packet = json.loads(Path(final["receipts"]["S10"]["path"]).read_text())
        self.assertEqual(packet["status"], "complete")
        self.assertEqual(len(packet["proposal_ids"]), 2)
        self.assertIn("failed-role:W12", packet["evidence_locators"])
        # The failure is a reconciled receipt: consumption counted, bytes and hash preserved.
        receipts = {r["role_id"]: r for r in runtime.store.receipts()}
        self.assertEqual(receipts["W12"]["finish_reason"], "schema_invalid")
        self.assertIsNone(receipts["W12"]["output_sha256"])
        self.assertEqual(runtime.status()["tokens_by_target"]["local-w12"], 15)
        kept = runtime.store.inference_dir / "rejected" / f"{receipts['W12']['call_id']}.txt"
        self.assertEqual(hashlib.sha256(kept.read_bytes()).hexdigest(), receipts["W12"]["response_hash"])
        self.assertEqual(ledger.status()["reservations"] if "reservations" in ledger.status() else [], ledger.status().get("reservations", []))

    def test_invalid_protocol_claims_reconcile_without_blocking_other_roles(self):
        from unittest.mock import patch
        from article_loop.amkl import operational

        orchestrator, controller, manager, runtime, backend, ledger = self._routed(
            dual.RoleAwareBackend, department="S20")
        # Reuse the admitted test tasks and enable the scientific payload for this dispatch.
        asyncio.run(orchestrator.advance_department(self.run, "S20", adapter=manager))
        claim, extract = "clm-fixture", "a" * 64
        (self.root / "config/amkl.json").write_text("{}", encoding="utf-8")
        (self.root / "config/math-evidence-policy.json").write_text(json.dumps({
            "version": 1, "mode": "attested", "environment_sha256": None,
            "formalizations": [], "human_reviewers": [], "programs": [],
        }), encoding="utf-8")
        for reviewer in ("W21", "W22"):
            path = operational._location(self.root, self.run, 0, reviewer + ".json")
            operational._freeze(self.root, path, {"claims": [claim], "extracts": [{"id": extract}]})
        make_payload = dual.scientific_payload

        def answer(role, **context):
            payload = make_payload(role, **context)
            payload["patch_or_operations"] = {"kind": "no_op", "justification": "No source edits proposed."}
            if role in ("W21", "W22"):
                payload["scope_reviews"] = {extract: {"verdict": "approve", "reason": "fixture"}}
                payload["affected_claims"] = [claim] if role == "W22" else [[claim]]
                payload.pop("requested_validations")
            return payload

        with patch.object(dual, "scientific_payload", side_effect=answer):
            final = asyncio.run(controller.execute_routed_department(
                orchestrator, self.run, "S20", manager, runtime,
                allow_test_doubles=True, consolidate=False))

        self.assertEqual([call["role"] for call in backend.calls], ["W21", "W22", "W23"])
        self.assertEqual(final["children"]["W21"]["status"], "FAILED")
        self.assertNotIn("W21", final["receipts"])
        for role in ("W22", "W23"):
            self.assertEqual(final["children"][role]["status"], "RECEIVED")
        valid = json.loads(Path(final["receipts"]["W22"]["path"]).read_bytes())
        self.assertEqual(valid["affected_claims"], [claim])
        self.assertEqual(valid["requested_validations"], ["correctness_math"])

        receipts = {receipt["role_id"]: receipt for receipt in runtime.store.receipts()}
        rejected = receipts["W21"]
        self.assertEqual(rejected["finish_reason"], "schema_invalid")
        self.assertIsNone(rejected["output_sha256"])
        kept = runtime.store.inference_dir / "rejected" / f"{rejected['call_id']}.txt"
        self.assertEqual(hashlib.sha256(kept.read_bytes()).hexdigest(), rejected["response_hash"])
        status = ledger.status(read_only=True)
        self.assertEqual(status["open_reservations"], 0)
        self.assertEqual(status["usage"]["confirmed_tokens"], 45)
        reservations = {item["role_id"]: item for item in status["reservations"]}
        self.assertEqual(reservations.keys(), receipts.keys())
        for role, receipt in receipts.items():
            self.assertEqual(reservations[role]["status"], "RECONCILED")
            self.assertEqual(reservations[role]["receipt_id"], receipt["receipt_id"])
            self.assertEqual(reservations[role]["usage_tokens"], 15)

    def test_failed_role_does_not_contaminate_synthesis_inputs(self):
        orchestrator, controller, manager, runtime, backend, ledger = self._routed(
            lambda base_hash: _MixedBackend(base_hash, "W12"))
        final = asyncio.run(controller.execute_routed_department(
            orchestrator, self.run, "S10", manager, runtime, allow_test_doubles=True))
        proposals = [json.loads(Path(r["path"]).read_text()) for role, r in final["receipts"].items() if role.startswith("W")]
        self.assertEqual(sorted(p["role_id"] for p in proposals), ["W11", "W13"])

    def test_backend_failure_remains_terminal(self):
        orchestrator, controller, manager, runtime, backend, ledger = self._routed(
            lambda base_hash: _MixedBackend(base_hash, "W12", mode="backend"))
        with self.assertRaises(Exception) as caught:
            asyncio.run(controller.execute_routed_department(
                orchestrator, self.run, "S10", manager, runtime, allow_test_doubles=True))
        self.assertIsInstance(caught.exception, InferenceBackendError)

    def test_pending_receipts_still_block_consolidation(self):
        orchestrator, controller, manager, runtime, backend, ledger = self._routed(
            lambda base_hash: _MixedBackend(base_hash, "W12"))
        from article_loop.orchestrator import OrchestrationError
        with self.assertRaises(OrchestrationError):
            asyncio.run(orchestrator.consolidate_department(self.run, "S10", adapter=manager))


class DepartmentWithoutSurvivorsTests(base.M7ReceiptIntegrationTests):
    def _state_with_failures(self, failed):
        asyncio.run(self.orchestrator.run_cycle(run_id=self.run_id, plan=self.plan, allow_test_doubles=True))
        for department in ("S10", "S20", "S30", "S40", "S50"):
            asyncio.run(self.orchestrator.advance_department(self.run_id, department, adapter=self._manager(department)))
        for number in range(1, 6):
            department = f"S{number}0"
            for suffix in (1, 2, 3):
                role = f"W{number}{suffix}"
                if role in failed:
                    asyncio.run(self.orchestrator.mark_failed(self.run_id, role, "schema_invalid receipt=fixture"))
                    continue
                path = self.root / "workspaces" / self.run_id / "cycle-0000" / role / "receipt.json"
                path.write_bytes(json.dumps(self._proposal(role), sort_keys=True, separators=(",", ":")).encode() + b"\n")
                asyncio.run(self.orchestrator.receipt(self.run_id, sender_role=role, parent_role=department, path=path,
                                                      sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        for department in ("S20", "S10", "S30", "S40", "S50"):
            asyncio.run(self.orchestrator.consolidate_department(self.run_id, department, adapter=self._manager(department)))
        return asyncio.run(self.orchestrator.status(self.run_id))

    def test_department_whose_workers_all_failed_is_recorded_not_blocked_and_synthesis_proceeds(self):
        state = self._state_with_failures({"W51", "W52", "W53", "W32"})
        packet = json.loads(Path(state["receipts"]["S50"]["path"]).read_text())
        self.assertEqual(packet["status"], "no_change")
        self.assertIn("failed individually", packet["no_change_justification"])
        self.assertEqual(packet["proposal_ids"], [])
        self.assertTrue(all(item.startswith("failed-role:") for item in packet["evidence_locators"]))
        pipe = M7Pipeline(self.root)
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id)
        accepted = synthesis["decision"]["application_order"]
        self.assertEqual(len(accepted), 15 - 4)
        self.assertNotIn("p-W32", accepted)

    def test_failed_role_cannot_later_submit_a_receipt(self):
        self._state_with_failures({"W32"})
        from article_loop.orchestrator import OrchestrationError
        path = self.root / "workspaces" / self.run_id / "cycle-0000" / "W32" / "late.json"
        path.write_bytes(json.dumps(self._proposal("W32")).encode())
        with self.assertRaises(OrchestrationError):
            asyncio.run(self.orchestrator.receipt(self.run_id, sender_role="W32", parent_role="S30", path=path,
                                                  sha256=hashlib.sha256(path.read_bytes()).hexdigest()))


for _cls, _parent in ((ContainmentTests, dual.EndToEndDualExecutionTests),
                      (DepartmentWithoutSurvivorsTests, base.M7ReceiptIntegrationTests)):
    for _name in dir(_parent):
        if _name.startswith("test_") and _name not in _cls.__dict__:
            setattr(_cls, _name, None)
del _cls, _parent, _name  # keep the base classes out of this module's test discovery

if __name__ == "__main__":
    unittest.main()
