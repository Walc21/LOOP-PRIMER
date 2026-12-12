"""Operational AMKL through actual routed, durable M5–M13 interfaces."""

import asyncio
from contextlib import redirect_stdout
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

from control.m13_fixture import DEPARTMENTS, PayloadBackend, SyntheticCycle, fake_policy, inventory, remove_fixture
from article_loop.activation import ActivationPlanner
from article_loop.amkl.evidence import EXTRACT_PREFIX, SCOPE_PREFIX
from article_loop.amkl.formal_receipts import read_receipt
from article_loop.amkl.operational import (
    AMKLCooperationRejected, AMKLTargetSubmissionMissing, OperationalAMKL, RunSettings, formal_revision_chain,
    read_publication,
)
from article_loop.amkl.library import View
from article_loop.amkl.search import Mode
from article_loop.amkl.timing import read_timing
from article_loop.amkl.verification import LeanVerifier, canonical, identity
from article_loop.blackboard import Blackboard, Impact
from article_loop.budget import BudgetLedger, BudgetLimits, RunAuthorization
from article_loop.delivery import DeliveryError, verify_amkl_gate_checkpoint, verify_delivery
from article_loop.diagnosis import diagnose_cycle
from article_loop.evaluation import evaluate_candidate, FakeMetaReviewerAdapter
from article_loop.execution import DualExecutionAdapter, DualExecutionController, ExecutionPolicy
from article_loop.finalization import finalize_decision
from article_loop.gates import run_gates
from article_loop.inference import InferenceResult, InferenceRuntime, ModelRegistry
from article_loop.orchestrator import Orchestrator
from article_loop.policy import decide
from article_loop.store import IntegrityError
from scripts.synthetic_article import verify_synthetic_candidate


STATEMENT = "∀ (x : Nat), x = 1 → x + x = 2"
PROOF = "by intro x h; rw [h]"
COOPERATIVE_TARGETS = {"W32": "True", "W33": "0 = (0 : Nat)", "W31": "True ∧ (0 = (0 : Nat))"}


class FormalProposalBackend(PayloadBackend):
    transfer_goal = False
    withhold_proofs = False
    cooperative = False
    reject_scope: str | None = None
    invalid_proof: str | None = None

    def complete(self, request, target):
        self.calls.append(request)
        role = request.role_id
        proposal = self.fixture.proposal(role)
        # ADR-073/074: every worker can only answer no_op for files
        proposal["patch_or_operations"] = {"kind": "no_op", "justification": "No change to the manuscript is proposed."}
        for operation in proposal["patch_or_operations"].get("operations", ()):
            if operation["op"] == "add" and request.cycle_id:  # ADR-067: a file added earlier exists
                operation["target"] = operation["target"].replace(".txt", f"-c{request.cycle_id}.txt")
        context = request.prompt.split("# Materialized authorized context\n", 1)[1]
        view = json.loads(context.split("\n\n# Routed model output contract", 1)[0])
        formal = next((json.loads(item["text"]) for item in view["items"]
                       if item["locator"].startswith("readonly:amkl:")), {})
        claim = self.fixture.claim_id
        data = None
        if role == "W31":
            keys = []
            proof = PROOF
            statement = STATEMENT
            if (request.cycle_id or self.transfer_goal) and formal["library_lemmas"]:
                found = next(item for item in formal["library_lemmas"] if item["name"] == "AMKL.Premise")
                keys = [found["id"]]
                proof = found["name"]
            if self.transfer_goal:
                statement = f"True ∧ ({STATEMENT})"
                proof = "And.intro True.intro " + proof
            data = {
                "claim": claim, "locator": "page:1",
                "name": "AMKL.Follow" if request.cycle_id or self.transfer_goal else "AMKL.Premise",
                "statement": statement, "proof": proof, "dependencies": keys,
            }
        elif role == "W32" and request.cycle_id and formal["ready_reductions"]:
            matched = formal["ready_reductions"][0]["matching"][0]
            known, = [item for item in formal["library_lemmas"] if item["id"] == matched]
            data = {
                "claim": claim, "locator": "page:1", "name": "AMKL.Closure",
                "statement": f"True ∧ ({STATEMENT})", "proof": "And.intro True.intro " + known["name"],
                "dependencies": [matched],
            }
        elif role in {"W21", "W22"}:
            for material in formal["extracts"]:
                proposal["evidence_locators"].append(SCOPE_PREFIX + canonical({
                    "extract": material["id"], "approved": material["name"] != self.reject_scope,
                }).decode())
            proposal["affected_claims"] = [claim]
        if self.cooperative and role in COOPERATIVE_TARGETS:
            name, proof = {
                "W32": ("AMKL.Generalization", "True.intro"),
                "W33": ("AMKL.Application", "rfl"),
                "W31": ("AMKL.Combined", "And.intro AMKL.Generalization AMKL.Application"),
            }[role]
            dependencies = []
            if role == "W31":
                handoff = json.loads(request.prompt.rsplit("\n", 1)[-1])
                dependencies = [row["lemma_id"] for row in handoff]
            data = {
                "claim": claim, "locator": "page:1", "name": name,
                "statement": COOPERATIVE_TARGETS[role], "dependencies": dependencies,
                "proof": "False.elim True.intro" if role == self.invalid_proof else proof,
            }
        if self.withhold_proofs:
            data = None
        if role in {"W31", "W32", "W33"}:
            proposal["lean_proofs"] = [] if data is None else [data]
        if data is not None:
            proposal["evidence_locators"].append("page:1")
            proposal["evidence_locators"] = list(dict.fromkeys(proposal["evidence_locators"]))
            proposal["affected_claims"] = [claim]
        for field in ("schema_version", "proposal_id", "role_id", "cycle_id", "base_hash", "prompt_version"):
            proposal.pop(field)
        if role in {"W21", "W22"} and "# Scope decisions" in request.prompt:  # ADR-075
            proposal["scope_reviews"] = {item["id"]: {"verdict": "abstain" if item["name"] == "AMKL.OpenTry" else "approve", "reason": "fixture"}
                                       for item in formal["extracts"]}
        return InferenceResult(canonical(proposal).decode(), 10, 5, 0, True,
                               wall_time_seconds=0, finish_reason="stop")


class OperationalAMKLIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lean_path = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        cls.context = LeanVerifier(cls.lean_path).context_id

    def setup_mode(self, mode, *, root=None, transfer=None, registered_goals=True, cooperative=False):
        if root is None:
            destination = TemporaryDirectory(prefix="amkl-operational-")
            self.addCleanup(destination.cleanup)
            root = Path(destination.name) / "run"
        fixture = SyntheticCycle(root, persist_activation=False)
        self.addCleanup(remove_fixture, fixture.root)
        config = fixture.root / "config"
        budgets_path = config / "budgets.yaml"
        budgets = yaml.safe_load(budgets_path.read_text())
        policy = fake_policy()
        policy["role_routes"] = {
            f"W{i}{j}": {"targets": ["producer"], "required_capabilities": ["language", "structured_output"]}
            for i in range(1, 6) for j in range(1, 4)
        }
        budgets["inference"] = policy
        budgets["execution"].update(enabled=True, mode="dual",
                                    departments={role: "routed" for role in DEPARTMENTS})
        budgets["budget"]["limits"] = asdict(BudgetLimits(total_tokens=1000000, max_calls=60,
                                                         max_wall_time_seconds=900, max_cycles=2))
        budgets_path.write_text(yaml.safe_dump(budgets))
        settings_doc = {
            "version": 1, "mode": mode.value, "lean_toolchain": str(self.lean_path),
            "environment_sha256": self.context, "timeout_seconds": 20,
            "imports": [], "import_roots": [],
            "targets": [{"worker": "W31", "claim": "$source", "statement": statement}
                        for statement in (STATEMENT, "True")],
            "reductions": [{"goal": f"True ∧ ({STATEMENT})", "premises": [STATEMENT],
                            "conditional_proof": "fun p => And.intro True.intro p",
                            "claim": "$source", "worker": "W32", "family": "synthetic"}],
        }
        if transfer is not None:
            settings_doc["transfer"] = transfer
            settings_doc["targets"][0]["statement"] = f"True ∧ ({STATEMENT})"
        if not registered_goals:
            settings_doc.update(targets=[], reductions=[])
        if cooperative:
            settings_doc.update(targets=[
                {"worker": role, "claim": "$source", "statement": statement}
                for role, statement in COOPERATIVE_TARGETS.items()
            ], reductions=[])
        (config / "amkl.json").write_bytes(canonical(settings_doc))
        settings = RunSettings.from_project(fixture.root)
        deadline = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
        ledger = BudgetLedger.from_project(fixture.root, fixture.run_id, deadline_at=deadline)
        ledger.authorize(RunAuthorization(
            ledger.run_id, None, ledger.config_hash, None, None, 1000000,
            ledger.clock.now_utc(), "offline AMKL validation", ledger.routing_policy_hash,
            ledger.max_run_cost_microunits, ledger.currency,
            formal_policy_sha256=settings.fingerprint,
        ))
        execution = ExecutionPolicy.from_project(fixture.root)
        adapter = DualExecutionAdapter(fixture.root, fixture.run_id, execution)
        fixture.orchestrator = Orchestrator(fixture.root, adapter)
        registry = ModelRegistry.from_project(fixture.root)
        backend = FormalProposalBackend(fixture)
        backend.transfer_goal = transfer is not None
        backend.cooperative = cooperative
        runtime = InferenceRuntime(fixture.root, ledger, registry, {"fake": backend})
        controller = DualExecutionController(fixture.root, execution, registry)
        return fixture, settings, runtime, controller, backend

    def complete_first(self, fixture, settings, runtime, controller, backend, *, promote_first=False,
                       approve=None):
        orchestrator = fixture.orchestrator
        impact = Impact((fixture.claim_id,), ("proof",), (), (), ("W41",), 50)
        first = OperationalAMKL(runtime.ledger, settings, 0, guard=lambda: None)
        first.prepare(orchestrator, impact=impact, planner=ActivationPlanner())
        state, publication = asyncio.run(first.dispatch(
            orchestrator, controller, runtime, live=False, allow_test_doubles=True))
        proofs = not backend.withhold_proofs
        expected_order = ["W31", "W21", "W22", "W11", "W41", "W51"] if proofs else [
            "W31", "W11", "W41", "W51"]
        self.assertEqual([call.role_id for call in backend.calls], expected_order)
        for role in ("W32", "W33"):
            self.assertEqual(state["activation"][role], "FREEZE")
            self.assertNotIn(role, state["children"])
            self.assertNotIn(role, state["receipts"])
        self.assertEqual(len(publication["admitted"]), int(proofs and settings.mode.library))
        self.assertEqual(len(publication["receipts"]), int(proofs))

        fixture.synthesis = fixture.pipe.synthesize(state["receipts"], run_id=fixture.run_id)
        fixture.pipe.record_synthesis(fixture.store, fixture.synthesis)
        fixture.manifest = fixture.pipe.build(fixture.synthesis, fixture.root / "versions/champion/v0000")
        fixture.pipe.record_candidate(fixture.store, fixture.manifest)
        fixture.candidate_dir = fixture.root / "versions/challengers" / fixture.manifest["candidate_id"]
        if approve is None:
            verify_synthetic_candidate(fixture.candidate_dir)
        else:
            approve(fixture, fixture.candidate_dir, fixture.manifest)
        fixture.gates()
        fixture.evaluate(math_pass=promote_first)
        fixture.diagnose()
        fixture.decide()
        fixture.finalize()
        report = verify_delivery(fixture.root, fixture.run_id)
        self.assertEqual(report["action"], "PROMOTE" if promote_first else "REJECT")
        self.assertEqual(report["routed_inference"]["amkl_cycle"], publication)
        self.assertGreaterEqual(report["routed_inference"]["formal_verification"]["operations"], 1)
        self.assertEqual(report["routed_inference"]["calls"], len(backend.calls))
        return publication, report

    def exercise(self, mode, *, promote_first=False):
        fixture, settings, runtime, controller, backend = self.setup_mode(mode)
        orchestrator = fixture.orchestrator
        if promote_first:
            from control.test_claim_revalidation import review, review_policy
            review_policy(fixture.root)
        publication, _ = self.complete_first(fixture, settings, runtime, controller, backend,
                                             promote_first=promote_first, approve=review if promote_first else None)

        board = Blackboard(fixture.root)
        claim = board.claims(fixture.run_id)[fixture.claim_id]
        if promote_first:
            from article_loop.claim_revalidation import revalidate_claims, require_claims
            record = revalidate_claims(fixture.root, fixture.run_id, 1)
            fixture.claim_id = require_claims(record, [fixture.claim_id])[fixture.claim_id]
        else:
            board.append(fixture.run_id, "claims", {**claim, "last_validated_cycle": 1})
        impact = Impact((fixture.claim_id,), ("proof",), (), (), ("W41",), 50)
        second = OperationalAMKL(runtime.ledger, settings, 1, guard=lambda: None)
        if mode.library:
            with patch.object(second.library, "active_view", return_value=View("a" * 64, {})):
                with self.assertRaises(IntegrityError):
                    second.prepare(orchestrator, impact=impact, planner=ActivationPlanner())
        plan = second.prepare(orchestrator, impact=impact, planner=ActivationPlanner())
        self.assertEqual([item["worker"] for item in plan["adaptive"]], ["W32"] if mode.adaptive else [])
        self.assertEqual(bool(plan["input_root"]), mode.library)
        state, published = asyncio.run(second.dispatch(
            orchestrator, controller, runtime, live=False, allow_test_doubles=True))
        self.assertEqual(state["activation"]["S10"], "FREEZE")
        self.assertNotIn("S10", state["children"])
        frozen = json.loads(orchestrator._frozen_receipt(fixture.run_id, state["receipts"]["S10"]))
        self.assertEqual(frozen["status"], "no_change")
        self.assertEqual(frozen["specialist_task_ids"], [])
        history = fixture.root / "state/formal" / fixture.run_id / "cycles/c0001/history-W31.json"
        view = json.loads(history.read_bytes())
        prior = orchestrator._state(fixture.run_id)["receipts_by_cycle"]["0"]["W31"]
        self.assertEqual(view["role_id"], "W31")
        self.assertEqual([row["receipt_sha256"] for row in view["receipts"]], [prior["sha256"]])
        self.assertEqual(any(call.cycle_id == 1 and call.role_id == "W32" for call in backend.calls),
                         mode.adaptive)
        roots = second.library.active_view().lemmas
        if mode.library:
            follow, = [item for item in roots.values() if item["core"]["name"] == "AMKL.Follow"]
            self.assertEqual(follow["core"]["dependencies"], publication["admitted"])
        else:
            self.assertEqual(roots, {})
        self.assertEqual(len(published["admitted"]), 2 if mode.adaptive else int(mode.library))
        self.assertEqual(len(published["unreviewed"]), 0)
        self.assertEqual(runtime.ledger.status(read_only=True)["open_reservations"], 0)
        self.assertEqual(state["receipts"]["S10"]["sender_role"], "S10")
        champion = fixture.root / "versions/champion" / plan["champion"]
        synthesis = fixture.pipe.synthesize(state["receipts"], run_id=fixture.run_id,
                                            rejections=fixture.pipe.screen_proposals(
                                                state["receipts"], run_id=fixture.run_id, champion=champion))
        fixture.pipe.record_synthesis(fixture.store, synthesis)
        manifest = fixture.pipe.build(synthesis, champion)
        fixture.pipe.record_candidate(fixture.store, manifest)
        candidate = fixture.root / "versions/challengers" / manifest["candidate_id"]
        if promote_first:
            review(fixture, candidate, manifest)
        else:
            verify_synthetic_candidate(candidate)
        gates = run_gates(candidate)
        failures = [item for item in gates["gates"] if not item["passed"]]
        self.assertEqual(failures, [])
        fixture.pipe.record_gates(fixture.store, gates["report_locator"])
        evaluate_candidate(fixture.root, fixture.run_id, cycle_id=1, candidate_id=manifest["candidate_id"],
                           gate_report_locator=gates["report_locator"], juror_adapters=fixture.jurors,
                           meta_adapter=FakeMetaReviewerAdapter(), allow_test_doubles=True)
        diagnose_cycle(fixture.root, fixture.run_id, cycle_id=1, candidate_id=manifest["candidate_id"],
                       window_size=1)
        decide(fixture.root, fixture.run_id, cycle_id=1)
        self.assertEqual(finalize_decision(fixture.root, fixture.run_id, cycle_id=1)["action"],
                         "PROMOTE" if promote_first else "REJECT")
        final_audit = verify_delivery(fixture.root, fixture.run_id, cycle_id=1)
        self.assertEqual(final_audit["routed_inference"]["amkl_cycle"], published)
        self.assertEqual(final_audit["routed_inference"]["calls"], len(backend.calls))
        audited = final_audit["routed_inference"]
        self.assertEqual(audited["amkl_condition"]["mode"], mode.value)
        target_cycles = audited["amkl_target_cycles"]
        self.assertEqual([item["cycle_id"] for item in target_cycles], [0, 1])
        target_first, target_second = [item["targets"][0] for item in target_cycles]
        self.assertEqual(target_first["type_sha256"], target_second["type_sha256"])
        self.assertEqual([len(item["certificates"]) for item in (target_first, target_second)], [1, 1])
        self.assertTrue(all(not item["targets"][1]["certificates"] for item in target_cycles))
        self.assertEqual(target_second["certificates"][0]["dependencies"], publication["admitted"])
        costs = audited["amkl_operation_costs"]
        self.assertEqual(sum(item["inference_calls"] for item in costs), len(backend.calls))
        self.assertEqual(sum(item["lean_budget_seconds"] for item in costs),
                         audited["formal_verification"]["wall_time_seconds"])
        self.assertTrue(all(item["lean_operations"]["inspect"] >= 1 for item in costs))
        if mode is Mode.BASELINE:
            from scripts.amkl import main

            output = StringIO()
            with redirect_stdout(output), patch.object(LeanVerifier, "_execute", side_effect=AssertionError):
                self.assertEqual(main(["--project", str(fixture.root), "audit", "--run-id", fixture.run_id,
                                       "--cycle", "1"]), 0)
            self.assertEqual(json.loads(output.getvalue()), final_audit)
        if mode.adaptive:
            proof_receipt = next((fixture.root / "state/formal" / fixture.run_id / "receipts").glob("*.json"))
            proof_receipt.write_bytes(b"{}")
            with self.assertRaises(DeliveryError):
                verify_delivery(fixture.root, fixture.run_id, cycle_id=1)

    def test_cycle_without_proofs_skips_scope_review_and_stays_auditable(self):
        values = self.setup_mode(Mode.PARTIAL)
        fixture, backend = values[0], values[-1]
        backend.withhold_proofs = True
        publication, report = self.complete_first(*values)
        self.assertEqual(publication["admitted"], [])
        called = {call.role_id for call in backend.calls}
        self.assertFalse(called & {"W21", "W22"})
        self.assertIn("W31", called)
        state = fixture.orchestrator._state(fixture.run_id)
        for role in ("W21", "W22"):
            proposal = json.loads(fixture.orchestrator._frozen_receipt(fixture.run_id, state["receipts"][role]))
            self.assertEqual(proposal["patch_or_operations"]["kind"], "no_op")
            # Only W22 keeps the request for independent mathematical verification.
            self.assertEqual(proposal["affected_claims"], [fixture.claim_id] if role == "W22" else [])
            self.assertEqual(proposal["confidence"], 0)
        self.assertEqual(report["action"], "REJECT")

    def test_focal_formal_worker_gets_scope_review_without_registered_targets(self):
        values = self.setup_mode(Mode.PARTIAL, registered_goals=False)
        fixture = values[0]
        publication, _ = self.complete_first(*values)
        self.assertEqual(len(publication["admitted"]), 1)
        activation = fixture.orchestrator._state(fixture.run_id)["activation"]
        self.assertEqual(activation["W21"], "RUN")
        self.assertEqual(activation["W22"], "CHECK")

    def test_baseline(self):
        self.exercise(Mode.BASELINE)

    def test_partial(self):
        self.exercise(Mode.PARTIAL)

    def test_complete(self):
        self.exercise(Mode.COMPLETE)

    def test_promoted_champion_can_be_revalidated_in_a_later_cycle(self):
        self.exercise(Mode.PARTIAL, promote_first=True)

    def prepare_cooperation(self):
        fixture, settings, runtime, controller, backend = self.setup_mode(Mode.PARTIAL, cooperative=True)
        formal = OperationalAMKL(runtime.ledger, settings, 0, guard=lambda: None)
        formal.prepare(fixture.orchestrator, impact=Impact((fixture.claim_id,), ("proof",), (), (), (), 50),
                       planner=ActivationPlanner())
        return fixture, runtime, controller, backend, formal

    def test_cooperative_proofs_pass_scope_and_lean_before_synthesis(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        with patch("article_loop.math_attestation.load_policy", return_value={"certified_appendix": True}):
            state, publication = asyncio.run(formal.dispatch(
                fixture.orchestrator, controller, runtime, live=False,
                allow_test_doubles=True, formal_revisions=1, formal_cooperation=True))
        self.assertEqual([call.role_id for call in backend.calls][:5], ["W32", "W33", "W31", "W21", "W22"])
        for call in backend.calls[:3]:
            assignment = canonical([{"claim": fixture.claim_id,
                                     "statement": COOPERATIVE_TARGETS[call.role_id]}]).decode()
            self.assertIn(assignment, call.prompt.split("# Exact Lean assignment for this role", 1)[1])
        self.assertEqual(len(publication["admitted"]), 3)
        self.assertIn("S30", state["receipts"])

    def test_cooperative_scope_veto_is_preserved_and_blocks_before_synthesis(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        backend.reject_scope = "AMKL.Generalization"
        with self.assertRaisesRegex(AMKLCooperationRejected, "W32.*publication.json"):
            asyncio.run(formal.dispatch(fixture.orchestrator, controller, runtime, live=False,
                                       allow_test_doubles=True, formal_revisions=1, formal_cooperation=True))
        order = [call.role_id for call in backend.calls]
        self.assertEqual(order[:5], ["W32", "W33", "W31", "W21", "W22"])
        for call in backend.calls[:3]:
            self.assertNotRegex(call.prompt, "bounded natural coordinates|Maximization obligation|Pythagorean perimeter")
        publication = read_publication(fixture.root, fixture.run_id, 0)
        entries = [formal.library._get("receipts", key) for key in publication["receipts"]]
        self.assertIn(("rejected", "scope_mismatch"), {(entry["status"], entry["reason"]) for entry in entries})
        self.assertEqual(len(publication["admitted"]), 1)
        self.assertIn("W32", fixture.orchestrator._state(fixture.run_id)["receipts"])

    def test_cooperative_lean_rejection_cannot_reach_w31(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        backend.invalid_proof = "W32"
        (fixture.root / "run-plan.json").write_bytes(canonical({"formal_revisions": 1}))
        with self.assertRaisesRegex(AMKLTargetSubmissionMissing, "W32.*Lean rejected"):
            asyncio.run(formal.dispatch(fixture.orchestrator, controller, runtime, live=False,
                                       allow_test_doubles=True, formal_revisions=1, formal_cooperation=True))
        self.assertEqual([call.role_id for call in backend.calls], ["W32", "W32"])
        self.assertIn("Formal revision 1", backend.calls[1].prompt)
        self.assertNotIn("maximizing sublist", backend.calls[1].prompt)
        state = fixture.orchestrator._state(fixture.run_id)
        self.assertNotIn("W32", state["receipts"])
        self.assertIsNone(formal.library.active_root())
        chain = formal_revision_chain(fixture.root, fixture.run_id, 0, "W32")
        self.assertIsNone(chain["final"])
        self.assertEqual(len(chain["drafts"]), 2)
        receipts = fixture.root / "state/formal" / fixture.run_id / "receipts"
        self.assertIn("rejected", {json.loads(path.read_bytes())["outcome"] for path in receipts.glob("*.json")})

    def test_same_worker_replaces_rejected_draft_before_handoff(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        (fixture.root / "run-plan.json").write_bytes(canonical({"formal_revisions": 1}))
        complete = backend.complete

        def reject_first_then_accept(request, target):
            backend.invalid_proof = "W32" if not backend.calls else None
            return complete(request, target)

        with patch.object(backend, "complete", side_effect=reject_first_then_accept):
            _, publication = asyncio.run(formal.dispatch(
                fixture.orchestrator, controller, runtime, live=False,
                allow_test_doubles=True, formal_revisions=1, formal_cooperation=True))

        self.assertEqual([call.role_id for call in backend.calls][:4], ["W32", "W32", "W33", "W31"])
        self.assertNotIn("False.elim True.intro", backend.calls[1].prompt)
        self.assertIn("type mismatch", backend.calls[1].prompt.lower())
        chain = formal_revision_chain(fixture.root, fixture.run_id, 0, "W32")
        self.assertEqual(len(chain["drafts"]), 1)
        self.assertIsNotNone(chain["final"])
        self.assertNotIn(chain["final"], chain["drafts"])
        self.assertEqual(len(publication["admitted"]), 3)

    def test_formal_revisions_surface_structured_diagnostics_and_history_without_raw_terms(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        (fixture.root / "run-plan.json").write_bytes(canonical({"formal_revisions": 2}))
        complete = backend.complete

        def two_distinct_rejections_then_accept(request, target):
            attempt = sum(1 for call in backend.calls if call.role_id == "W32")
            result = complete(request, target)
            if request.role_id != "W32" or attempt >= 2:
                return result
            doc = json.loads(result.response)
            if attempt == 0:
                doc["lean_proofs"][0]["proof"] = "by intro a b; calc a + b = a + b := rfl"
            else:
                doc["lean_proofs"][0]["proof"] = "False.elim True.intro"
            return replace(result, response=canonical(doc).decode("utf-8"))

        with patch.object(backend, "complete", side_effect=two_distinct_rejections_then_accept):
            _, publication = asyncio.run(formal.dispatch(
                fixture.orchestrator, controller, runtime, live=False,
                allow_test_doubles=True, formal_revisions=2, formal_cooperation=True))

        w32_calls = [call for call in backend.calls if call.role_id == "W32"]
        self.assertEqual(len(w32_calls), 3)
        self.assertIn("Formal revision 1", w32_calls[1].prompt)
        self.assertIn("Lean.calcTactic", w32_calls[1].prompt)
        self.assertNotIn("calc a + b = a + b := rfl", w32_calls[1].prompt)
        self.assertIn("Formal revision 2", w32_calls[2].prompt)
        self.assertIn("type mismatch", w32_calls[2].prompt.lower())
        self.assertIn("# Prior formal rejection diagnostics", w32_calls[2].prompt)
        self.assertIn("Lean.calcTactic", w32_calls[2].prompt)
        self.assertNotIn("False.elim True.intro", w32_calls[2].prompt)
        receipts = [
            json.loads(path.read_bytes())
            for path in (fixture.root / "state/formal" / fixture.run_id / "receipts").glob("*.json")
        ]
        rejected = [r for r in receipts if r["outcome"] == "rejected"]
        self.assertEqual(len(rejected), 2)
        categories = {d["category"] for r in rejected for d in r.get("diagnostics", [])}
        self.assertEqual(categories, {"unsupported_syntax", "type_mismatch"})
        self.assertEqual(len(publication["admitted"]), 3)

    def test_formal_replacement_reviews_all_three_and_hands_off_first_verified(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        (fixture.root / "run-plan.json").write_bytes(canonical({"formal_revisions": 3}))
        complete = backend.complete

        def reject_initial_then_accept(request, target):
            backend.invalid_proof = "W32" if not backend.calls else None
            return complete(request, target)

        with patch.object(backend, "complete", side_effect=reject_initial_then_accept):
            state, publication = asyncio.run(formal.dispatch(
                fixture.orchestrator, controller, runtime, live=False,
                allow_test_doubles=True, formal_revisions=3, formal_cooperation=True))

        self.assertEqual([call.role_id for call in backend.calls][:6],
                         ["W32", "W32", "W32", "W32", "W33", "W31"])
        calls = backend.calls[:4]
        receipt_by_prompt = {receipt["prompt_hash"]: receipt for receipt in runtime.store.receipts()}
        receipts = [receipt_by_prompt[call.prompt_hash] for call in calls]
        chain = formal_revision_chain(fixture.root, fixture.run_id, 0, "W32")
        self.assertEqual(chain["version"], 2)
        self.assertEqual(chain["proposals"], [receipt["receipt_hash"] for receipt in receipts])
        self.assertEqual(chain["final"], receipts[1]["receipt_hash"])
        self.assertEqual(state["receipts"]["W32"]["sha256"], receipts[1]["output_sha256"])
        self.assertEqual(len(publication["admitted"]), 3)
        for index, call in enumerate(calls[1:], 1):
            self.assertIn(f"Fresh formal proposal {index} of 3", call.prompt)
            self.assertNotIn("False.elim True.intro", call.prompt)

    def test_formal_replacement_exhaustion_admits_no_worker_proposal(self):
        fixture, runtime, controller, backend, formal = self.prepare_cooperation()
        (fixture.root / "run-plan.json").write_bytes(canonical({"formal_revisions": 3}))
        backend.invalid_proof = "W32"
        with self.assertRaisesRegex(AMKLTargetSubmissionMissing, "W32 exhausted three replacement proposals"):
            asyncio.run(formal.dispatch(
                fixture.orchestrator, controller, runtime, live=False,
                allow_test_doubles=True, formal_revisions=3, formal_cooperation=True))
        self.assertEqual([call.role_id for call in backend.calls], ["W32"] * 4)
        chain = formal_revision_chain(fixture.root, fixture.run_id, 0, "W32")
        self.assertEqual(len(chain["proposals"]), 4)
        self.assertIsNone(chain["final"])
        self.assertNotIn("W32", fixture.orchestrator._state(fixture.run_id)["receipts"])

    def test_transfer_reuses_a_certified_view_and_checks_the_independent_origin(self):
        attempts = TemporaryDirectory(prefix="amkl-transfer-")
        self.addCleanup(attempts.cleanup)
        parent = Path(attempts.name)
        origin = self.setup_mode(Mode.PARTIAL, root=parent / "construction")
        origin_publication, report = self.complete_first(*origin)
        source = origin[0]
        source_before = inventory(source.root)
        transfer = {"attempt": source.root.name, "run": source.run_id, "cycle": 0,
                    "event_tip_sha256": report["event_tip_sha256"],
                    "root": origin_publication["publication_root"]}
        target = self.setup_mode(Mode.PARTIAL, root=parent / "transfer", transfer=transfer)
        destination_publication, result = self.complete_first(*target)
        self.assertEqual(destination_publication["input_root"], transfer["root"])
        routed = result["routed_inference"]
        self.assertEqual(routed["amkl_condition"]["transfer"], transfer)
        certificate, = routed["amkl_target_cycles"][0]["targets"][0]["certificates"]
        self.assertEqual(certificate["dependencies"], origin_publication["admitted"])
        self.assertEqual(inventory(source.root), source_before)
        formal = next((source.root / "state/formal" / source.run_id / "receipts").glob("*.json"))
        formal.write_bytes(b"{}")
        with self.assertRaises(DeliveryError):
            verify_delivery(target[0].root, target[0].run_id)

    def test_local_cli_runs_the_formal_pipeline_with_stubbed_backend(self):
        self.exercise_local_cli(synthetic_article=True)

    def test_local_cli_generic_challenger_stops_without_independent_approval(self):
        self.exercise_local_cli(synthetic_article=False)

    def exercise_local_cli(self, *, synthetic_article):
        from unittest.mock import patch
        from uuid import uuid4
        from zipfile import ZipFile
        from control.m13_fixture import synthetic_pdf
        from control.test_m131_routed_evaluation import JudgmentBackend
        from scripts import local_loopback_full_cycle as runner

        temporary = TemporaryDirectory(prefix="amkl-local-cli-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "project"
        root.mkdir()
        import shutil

        shutil.copytree(Path(__file__).parents[1] / "config", root / "config")
        shutil.copytree(Path(__file__).parents[1] / "prompts", root / "prompts")
        (root / "input/inbox").mkdir(parents=True)
        (root / "control").mkdir()
        (root / "input/inbox/artigo.pdf").write_bytes(synthetic_pdf())
        with ZipFile(root / "input/inbox/source.zip", "x") as archive:
            archive.writestr("paper.tex", runner.BASE_SOURCE)
        config = root / "amkl-policy.json"
        config.write_bytes(canonical({
            "version": 1, "mode": "complete" if synthetic_article else "baseline",
            "lean_toolchain": str(self.lean_path),
            "environment_sha256": self.context, "timeout_seconds": 20,
            "imports": [], "import_roots": [],
            "source_claim": {"text": runner.CLAIM, "type": "theorem", "location": {"page": 1},
                             "evidence": ["page:1"]},
            "targets": [{"worker": "W31", "claim": "$source", "statement": STATEMENT}],
            "reductions": [{"goal": f"True ∧ ({STATEMENT})", "premises": [STATEMENT],
                            "conditional_proof": "fun p => And.intro True.intro p",
                            "claim": "$source", "worker": "W32", "family": "synthetic"}],
        }))
        jury = JudgmentBackend()
        jury.mutate = lambda payload: payload.update(correctness_math_pass=[True, False]) \
            if "correctness_math_pass" in payload else None

        def complete(request, target):
            if request.actor_kind == "evaluator":
                return jury.complete(request, target)
            claim, = Blackboard(attempt).claims(request.run_id)
            role = request.role_id
            context = request.prompt.split("# Materialized authorized context\n", 1)[1]
            view = json.loads(context.split("\n\n# Routed model output contract", 1)[0])
            formal = next((json.loads(item["text"]) for item in view["items"]
                           if item["locator"].startswith("readonly:amkl:")), {})
            evidence = ["page:1"]
            if role == "W31":
                dependency = []
                proof = PROOF
                if request.cycle_id:
                    premise, = [item for item in formal["library_lemmas"]
                                if item["name"] == "AMKL.Premise"]
                    dependency = [premise["id"]]
                    proof = premise["name"]
                evidence.append(EXTRACT_PREFIX + canonical({
                    "claim": claim, "locator": "page:1",
                    "name": "AMKL.Premise" if request.cycle_id == 0 else "AMKL.Follow",
                    "statement": STATEMENT, "proof": proof, "dependencies": dependency,
                }).decode())
            if role == "W32" and request.cycle_id:
                premise_id, = formal["ready_reductions"][0]["matching"]
                premise, = [item for item in formal["library_lemmas"] if item["id"] == premise_id]
                evidence.append(EXTRACT_PREFIX + canonical({
                    "claim": claim, "locator": "page:1", "name": "AMKL.Closure",
                    "statement": f"True ∧ ({STATEMENT})",
                    "proof": "And.intro True.intro " + premise["name"], "dependencies": [premise_id],
                }).decode())
            if role in {"W21", "W22"}:
                evidence.extend(SCOPE_PREFIX + canonical({
                    "extract": item["id"], "approved": True,
                }).decode() for item in formal["extracts"])
            operation = {"op": "add", "target": f"evidence/{role.lower()}.txt",
                         "value": "Reviewed."}
            # ADR-073: only the two proof authors may propose a file operation.
            if role == "W11" and synthetic_article:
                operation = {"op": "replace", "target": "latex-source/paper.tex",
                             "value": runner.REVISED_SOURCE.removesuffix("\n")}
            patch = ({"kind": "operations", "operations": [operation]}
                     if synthetic_article
                     else {"kind": "no_op", "justification": "No change to the manuscript is proposed."})
            payload = {
                "scope": [f"role:{role}"], "evidence_locators": evidence,
                "patch_or_operations": patch,
                "affected_claims": [claim] if role in {"W21", "W22", "W31", "W32"} else [],
                "dependencies": [], "risk": {"level": "low", "factors": [],
                                              "technical_effect_possible": False},
                "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else [],
            }
            if role in {"W31", "W32", "W33"}:
                payload["lean_proofs"] = []
            if role in {"W21", "W22"} and "# Scope decisions" in request.prompt:  # ADR-075
                payload["scope_reviews"] = {item["id"]: {"verdict": "abstain" if item["name"] == "AMKL.OpenTry" else "approve", "reason": "fixture"}
                                           for item in formal["extracts"]}
            return InferenceResult(json.dumps(payload), 10, 5, 0, True,
                                   wall_time_seconds=0, finish_reason="stop")

        with patch.object(runner, "ROOT", root), patch.object(
                runner, "_loopback_models", return_value=["producer-local", "juror-local",
                                                          "producer-local-32k", "juror-local-32k"]), patch.object(
                runner.LocalOpenAICompatibleBackend, "complete", side_effect=complete):
            variant = {} if synthetic_article else {"producer_context_32k": "producer-local-32k",
                                                     "juror_context_32k": "juror-local-32k"}
            plan = runner.prepare(_legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                                  attempt_id="attempt-" + str(uuid4()), amkl_config=config,
                                  amkl_cycles=2 if synthetic_article else 1, **variant)
            attempt = root / runner.RUNTIME_RELATIVE / plan["attempt_id"]
            self.addCleanup(remove_fixture, attempt)
            deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
            outcome = runner.run(plan["attempt_id"], human_authorized=True, deadline=deadline,
                                 synthetic_article=synthetic_article)
            if synthetic_article:
                self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
                self.assertEqual(outcome["action"], "REJECT")
                self.assertEqual(outcome["audit"]["cycle_id"], 1)
                self.assertEqual(len(outcome["audit"]["routed_inference"]["amkl_cycle"]["admitted"]), 2)
                timing = read_timing(attempt, outcome["run_id"])
                self.assertEqual(timing, outcome["amkl_timing"])
                self.assertEqual([row["cycle_id"] for row in timing["cycles"]], [0, 1])
                self.assertTrue(all(elapsed > 0 for row in timing["cycles"]
                                    for elapsed in row["phase_ns"].values()))
                for row in timing["cycles"]:
                    bound = row["formal_publication"]
                    self.assertLess(sum(bound["phase_ns"].values()), sum(row["phase_ns"].values()))
                return

            # An ordinary manuscript gets no synthetic verifier, even when a
            # worker supplies the same kernel-checked lemma.
            blocked = outcome
            self.assertEqual(blocked["status"], "gates_failed", blocked.get("cause"))
            self.assertEqual(jury.calls, [])
            gate = json.loads((attempt / blocked["gate_report_locator"]).read_bytes())
            math, = [item for item in gate["gates"] if item["gate_id"] == "correctness_math"]
            self.assertIn("independent approvals", math["output"])
            self.assertFalse(math["passed"])
            self.assertEqual(blocked["state"], "CANDIDATE_BUILT")
            run_id = blocked["run_id"]
            receipts = attempt / "state/formal" / run_id / "receipts"
            recorded = [read_receipt(attempt, run_id, path.stem) for path in receipts.glob("*.json")]
            verified, = [receipt for receipt in recorded if receipt["request"]["purpose"] == "verify"]
            self.assertEqual(verified["outcome"], "verified")
            self.assertEqual(verified["results"][0]["name"], "AMKL.Premise")
            timing = read_timing(attempt, blocked["run_id"])
            row, = timing["cycles"]
            self.assertEqual(row["status"], "gates_failed")
            self.assertEqual(row["phase_ns"]["retrieval"], 0)
            self.assertGreater(row["phase_ns"]["verification"], 0)

            from scripts.amkl import main

            before = inventory(attempt)
            output = StringIO()
            with redirect_stdout(output), patch.object(LeanVerifier, "_execute", side_effect=AssertionError):
                self.assertEqual(main(["--project", str(attempt), "audit", "--run-id", run_id,
                                       "--cycle", "0", "--gate-checkpoint"]), 0)
            audited = json.loads(output.getvalue())
            self.assertEqual(inventory(attempt), before)
            self.assertEqual(audited["scope"], "amkl_gate_checkpoint")
            self.assertEqual(audited["state"], "CANDIDATE_BUILT")
            self.assertIn("correctness_math", audited["failed_gates"])
            self.assertNotIn("action", audited)
            self.assertEqual(audited["amkl_timing"], timing)
            routed = audited["routed_inference"]
            target, = routed["amkl_target_cycles"][0]["targets"]
            certificate, = target["certificates"]
            self.assertEqual(certificate["lean"], verified["receipt_id"])
            self.assertEqual(routed["amkl_cycle"]["admitted"], [])
            sample = row["formal_publication"]
            self.assertEqual(timing["version"], 2)
            self.assertEqual(sample["publication_sha256"], identity(routed["amkl_cycle"]))
            self.assertLess(sum(sample["phase_ns"].values()), sum(row["phase_ns"].values()))
            with self.assertRaises(DeliveryError):
                verify_delivery(attempt, run_id)
            formal_path = receipts / (verified["receipt_id"] + ".json")
            original = formal_path.read_bytes()
            formal_path.write_bytes(b"{}")
            with self.assertRaises(DeliveryError):
                verify_amkl_gate_checkpoint(attempt, run_id)
            formal_path.write_bytes(original)

            def write_timing():
                body = {k: v for k, v in timing.items() if k != "sha256"}
                blocked["amkl_timing"] = {**body, "sha256": identity(body)}
                (attempt / "outcome.json").write_bytes(canonical(blocked))

            measured = sample["phase_ns"]["verification"]
            sample["phase_ns"]["verification"] = row["phase_ns"]["verification"] + 1
            write_timing()
            with self.assertRaisesRegex(IntegrityError, "exceeds the cycle"):
                read_timing(attempt, run_id)
            sample["phase_ns"]["verification"] = measured
            row["event_tip_sha256"] = "0" * 64
            write_timing()
            with self.assertRaisesRegex(IntegrityError, "event binding"):
                read_timing(attempt, blocked["run_id"])
