"""Lean integration tests. Run explicitly with AMKL_TEST_LEAN_TOOLCHAIN."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from article_loop.amkl.verification import LeanVerifier, Proof, ProofRejected, identity


class LeanKernelIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        toolchain = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        temp = TemporaryDirectory(prefix="amkl-lean-fixture-")
        cls.addClassCleanup(temp.cleanup)
        imports = Path(temp.name)
        module = imports / "AMKLFixture.lean"
        module.write_text(
            "axiom testExtraAxiom : True\n"
            "theorem testViaExtraAxiom : True := testExtraAxiom\n"
            "theorem testViaSorry : True := by sorry\n",
            encoding="utf-8",
        )
        output = subprocess.run([str(toolchain / "bin/lean"), "-o", "AMKLFixture.olean",
                                 module.name], cwd=imports, env={}, check=True,
                                capture_output=True)
        if b"sorry" not in output.stdout + output.stderr:
            raise AssertionError("invalid Lean fixture did not use sorry")
        cls.verifier = LeanVerifier(toolchain, imports=("AMKLFixture",), import_roots=(imports,))

    def test_type_fingerprint_and_observed_reuse(self):
        results = self.verifier.verify([
            Proof("AMKL.AddZero", "∀ (n : Nat), n + 0 = n", "by intro n; exact Nat.add_zero n"),
            Proof("AMKL.Follow", "∀ (x : Nat), x + 0 = x", "AMKL.AddZero"),
            Proof("AMKL.Reproved", "∀ (n : Nat), n + 0 = n", "Nat.add_zero"),
        ])
        self.assertEqual(len({result.type_sha256 for result in results}), 1)
        self.assertEqual([result.dependencies for result in results], [(), ("AMKL.AddZero",), ()])
        self.assertTrue(all(not result.axioms for result in results))

    def test_invalid_incomplete_and_unsafe_terms_fail_closed(self):
        for statement, proof in [
            ("False", "True.intro"), ("True", "by sorry"), ("True", "by exact ?_"),
            ("True", "by native_decide"), ("True", "by run_tac pure ()"),
            ("True", 'True.intro\naxiom injected : False'),
            ("Nat", "1"), ("True", "unknownHypothesis"),
            ("True", "testViaExtraAxiom"), ("True", "testViaSorry"),
            ("True", "by exact testViaExtraAxiom"),
        ]:
            with self.subTest(statement=statement, proof=proof), self.assertRaises(ProofRejected):
                self.verifier.verify([Proof("AMKL.Probe", statement, proof)])

    def test_structured_diagnostics_identify_real_lean_rejection_causes(self):
        cases = [
            ("rw-at", "forall a : Nat, a = a -> a = a",
             "by intro a h; rw [Nat.add_zero] at h; exact h",
             "unsupported_syntax", "Lean.Parser.Tactic.location"),
            ("calc", "forall a : Nat, a = a",
             "by intro a; calc a = a := rfl",
             "unsupported_syntax", "Lean.calcTactic"),
            ("simpa", "forall a : Nat, a = a",
             "by intro a; simpa using rfl",
             "unsupported_syntax", "Lean.Parser.Tactic.simpa"),
            ("induction", "forall xs : List Nat, xs = xs",
             "by intro xs; induction xs with | nil => rfl | cons x xs ih => rfl",
             "unsupported_syntax", "Lean.Parser.Tactic.induction"),
            ("simp-only-loop", "forall m k x y c : Nat, x % m = y % m -> (k * x + c) % m = (k * y + c) % m",
             "by intro m k x y c h; simp only [Nat.add_mod, Nat.mul_mod, h]",
             "resource_limit", "max_recursion_depth"),
            ("rw-unsolved", "forall m k x y c : Nat, x % m = y % m -> (k * x + c) % m = (k * y + c) % m",
             "by intro m k x y c h; rw [Nat.add_mod, Nat.add_mod, Nat.mul_mod, Nat.mul_mod, h]",
             "unsolved_goals", "unsolved_goals"),
            ("unknown-ident", "True", "Nat.definitelyMissingLemmaName",
             "unknown_identifier", "Nat.definitelyMissingLemmaName"),
            ("type-mismatch", "False", "False.elim True.intro",
             "type_mismatch", "type_mismatch"),
        ]
        for label, statement, proof, expected_cat, expected_detail in cases:
            with self.subTest(case=label):
                with self.assertRaises(ProofRejected) as ctx:
                    self.verifier.verify([Proof("AMKL.DiagProbe", statement, proof)])
                self.assertIn({"category": expected_cat, "detail": expected_detail},
                              ctx.exception.diagnostics)
                self.assertNotIn("False.elim True.intro", str(ctx.exception.diagnostics))

    def test_redundant_simp_argument_does_not_reject_a_valid_proof(self):
        proof = Proof("AMKL.RedundantSimp", "True", "by simp [Nat.add_zero]")
        result, = self.verifier.verify([proof])
        self.assertEqual(result.name, "AMKL.RedundantSimp")
        self.assertEqual(result.axioms, ())
        old_environment = dict(self.verifier.environment)
        del old_environment["allowed_warnings"]
        with self.assertRaises(ProofRejected):
            self.verifier.for_environment(identity(old_environment)).verify([proof])

    def test_authorized_axioms_are_observed(self):
        result, = self.verifier.verify([
            Proof("AMKL.ExcludedMiddle", "∀ (p : Prop), p ∨ ¬ p", "Classical.em"),
        ])
        self.assertIn("Classical.choice", result.axioms)
        self.assertNotIn("sorryAx", result.axioms)

    def test_scoped_arithmetic_syntax_and_omega(self):
        results = self.verifier.verify([
            Proof("AMKL.LowerBound", "∀ (n : Nat), n ≤ n + 1", "by\n  intro n\n  omega"),
            Proof("AMKL.Reverse", "∀ (a b : Nat), a = b → b = a", "by intro a b h; rw [← h]"),
            Proof("AMKL.Exists", "∃ (n : Nat), n = 0", "⟨0, rfl⟩"),
            Proof("AMKL.ExistsPair", "∃ n m : Nat, n = m", "⟨0, 0, rfl⟩"),
            Proof("AMKL.Mod", "5 % 2 = 1", "rfl"),
            Proof("AMKL.Divides", "2 ∣ (4 : Nat)", "⟨2, rfl⟩"),
            Proof("AMKL.AfterOmega", "∀ (n : Nat), n ≤ n + 1", "AMKL.LowerBound"),
        ])
        self.assertEqual(results[-1].dependencies, ("AMKL.LowerBound",))
        self.assertEqual(results[0].type_sha256, results[-1].type_sha256)
        self.assertNotIn("sorryAx", results[0].axioms)

    def test_arithmetic_syntax_does_not_bypass_ast_kernel_or_axioms(self):
        for statement, term in [
            ("∀ (n : Nat), n + 1 ≤ n", "by\n  intro n\n  omega"),
            ("∃ (n : Nat), n = 0", "⟨1, rfl⟩"),
            ("5 % 2 = 0", "rfl"),
            ("2 ∣ (3 : Nat)", "by omega"),
            ("∀ (a b : Nat), a = b → b = a", "by intro a b h; rw [← (by sorry)]"),
            ("∃ (n : Nat), n = 0", "⟨0, by native_decide⟩"),
            ("∃ (n : Nat), n = 0", "⟨?_ , rfl⟩"),
            ("∃ (n : Nat), True", "⟨0, testViaExtraAxiom⟩"),
            ("∃ (n : Nat), True", "⟨0, testViaSorry⟩"),
            ("∃ (n : Nat), n = 0", "⟨0, rfl⟩\naxiom injected : False"),
            ("True", "do\n  let p ← pure True.intro\n  pure p"),
        ]:
            with self.subTest(statement=statement, term=term), self.assertRaises(ProofRejected):
                self.verifier.verify([Proof("AMKL.ArithmeticProbe", statement, term)])

    def test_proof_reduction_and_composition(self):
        result = self.verifier.verify([
            Proof("AMKL.Premise", "1 = 1", "rfl"),
            Proof("AMKL.Reduction", "(1 = 1) → (1 = 1 ∧ True)",
                  "fun h => And.intro h True.intro"),
            Proof("AMKL.Composition", "1 = 1 ∧ True", "AMKL.Reduction AMKL.Premise"),
        ])
        self.assertEqual(result[-1].dependencies, ("AMKL.Premise", "AMKL.Reduction"))


class LibraryIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verifier = LeanVerifier(Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"]))

    def setUp(self):
        from article_loop.amkl.library import Library

        temp = TemporaryDirectory(prefix="amkl-library-fixture-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.library = Library(self.root, "complete", self.verifier)

    def candidate(self, name, statement, term, dependencies=(), *, approved=True):
        from article_loop.amkl.library import Candidate

        return Candidate(Proof("AMKL." + name, statement, term), tuple(dependencies),
                         {"run": "test", "role": "W31"}, {"approved": approved})

    def admit(self, *items, base=None, label="fixture", retain=True):
        return self.library.admit(base=base, candidates=items, authority={"fixture": label},
                                  wall_seconds=60, guard=lambda: None, retain=retain)

    def test_admission_reopen_replay_exact_dependencies_and_revocation(self):
        from article_loop.amkl.library import Library
        from article_loop.amkl.verification import identity

        first = self.candidate("First", "True", "True.intro")
        first_id = identity(first.proof.core(self.verifier.context_id, ()))
        second = self.candidate("Second", "True", "AMKL.First", (first_id,))
        unrelated = self.candidate("Other", "1 = 1", "rfl")
        root = self.admit(second, unrelated, first)
        self.assertEqual(self.admit(first, unrelated, second), root)
        reopened = Library(self.root, "complete", self.verifier)
        view = reopened.active_view()
        self.assertEqual(len(view.lemmas), 3)
        self.assertLess(root["accepted"].index(first_id),
                        root["accepted"].index(next(i for i in view.lemmas
                                                     if view.lemmas[i]["core"]["name"] == "AMKL.Second")))
        fake = self.candidate("Pretended", "True", "True.intro", (first_id,))
        false = self.admit(fake, base=root["root"], label="invalid dependency claim")
        self.assertEqual(false["accepted"], [])
        receipt = reopened._get("receipts", false["receipts"][0])
        self.assertEqual(receipt["status"], "rejected")
        revoked = reopened.revoke(base=false["root"], lemmas=[first_id],
                                  reason="new review evidence", authority={"fixture": "revoke"},
                                  guard=lambda: None)
        self.assertEqual(len(revoked["removed"]), 2)
        self.assertEqual(len(revoked["revision_queue"]), 2)
        self.assertEqual(len(reopened.active_view().lemmas), 1)
        self.assertEqual(len(reopened.view(root["root"]).lemmas), 3)

    def test_missing_and_rejected_prerequisites_leave_other_branches_eligible(self):
        from article_loop.amkl.verification import identity

        rejected = self.candidate("Rejected", "True", "True.intro", approved=False)
        rejected_id = identity(rejected.proof.core(self.verifier.context_id, ()))
        blocked = self.candidate("Blocked", "True", "AMKL.Rejected", (rejected_id,))
        missing = self.candidate("Missing", "True", "True.intro", ("9" * 64,))
        root = self.admit(rejected, blocked, missing, self.candidate("Branch", "True", "True.intro"))
        entries = [self.library._get("receipts", digest) for digest in root["receipts"]]
        self.assertCountEqual([item["status"] for item in entries],
                              ["rejected", "blocked", "blocked", "certified"])
        self.assertCountEqual([item["reason"] for item in entries],
                              ["scope_mismatch", "dependency_rejected", "dependency_missing", None])
        self.assertEqual(len(root["accepted"]), 1)

    def test_interruption_before_activation_recovers_without_rechecking_proof(self):
        from pathlib import Path
        from unittest.mock import patch

        candidate = self.candidate("Prepared", "True", "True.intro")
        real_write = self.library._write

        def fail_before_pointer(path, *args, **kwargs):
            if path == Path("active.json"):
                raise OSError("simulated interruption")
            return real_write(path, *args, **kwargs)

        with patch.object(self.library, "_write", side_effect=fail_before_pointer):
            with self.assertRaises(OSError):
                self.admit(candidate)
        self.assertIsNone(self.library.active_root())
        with patch.object(self.verifier, "verify", side_effect=AssertionError("rechecked proof")):
            committed = self.admit(candidate)
        self.assertEqual(self.library.active_root(), committed["root"])
        self.assertEqual(len(self.library.active_view().lemmas), 1)

    def test_stage_recovers_before_manifest_and_after_pointer_without_lean(self):
        import errno
        from unittest.mock import patch

        candidate = self.candidate("Staged", "True", "True.intro")
        write = self.library._write

        def fail_before_receipt(path, *args, **kwargs):
            if path.parts[0] == "receipts":
                raise OSError(errno.ENOSPC, "full before immutable receipt")
            return write(path, *args, **kwargs)

        with patch.object(self.library, "_write", side_effect=fail_before_receipt):
            with self.assertRaisesRegex(OSError, "full before"):
                self.admit(candidate)
        stage, = (self.root / self.library.directory / "stages").glob("*/*/*.json")
        path = self.root / self.library.directory / "stage-results" / (json.loads(stage.read_bytes())["sha256"] + ".json")
        pristine = path.read_bytes()
        path.write_bytes(pristine.replace(b'"certified"', b'"rejected"'))
        self.assertIsNone(self.library.active_root())
        from article_loop.store import IntegrityError

        with patch.object(self.verifier, "verify", side_effect=AssertionError("rechecked durable proof")):
            with self.assertRaisesRegex(IntegrityError, "digest differs"):
                self.admit(candidate)
            path.write_bytes(pristine)

            def fail_after_pointer(path, *args, **kwargs):
                write(path, *args, **kwargs)
                if path == Path("active.json"):
                    raise OSError(errno.ENOSPC, "failed after pointer rename")

            with patch.object(self.library, "_write", side_effect=fail_after_pointer):
                with self.assertRaisesRegex(OSError, "after pointer"):
                    self.admit(candidate)
            published = self.library.active_view()
            self.assertEqual(len(published.lemmas), 1)
            self.assertEqual(self.admit(candidate)["root"], published.root)
            self.assertEqual(len(self.library.history(published.root)), 1)

    def test_blocked_graph_separates_cycles_from_unavailable_dependencies(self):
        from article_loop.amkl.library import Library

        graph = {key: {"lemma": key, "core": {"dependencies": dependencies}}
                 for key, dependencies in {
                     "cycle_a": ["cycle_b"], "cycle_b": ["cycle_a"],
                     "waiting": ["cycle_a"], "missing": ["out_of_view"],
                     "rejected": ["declined"], "unavailable": ["time_limit"],
                 }.items()}
        self.assertEqual(Library._blocked_reasons(graph, {}, {
            "declined": {"rejected"}, "time_limit": {"pending"},
        }), {
            "cycle_a": "dependency_cycle", "cycle_b": "dependency_cycle",
            "waiting": "dependency_blocked", "missing": "dependency_missing",
            "rejected": "dependency_rejected", "unavailable": "dependency_unavailable",
        })

    def test_instantiation_requires_kernel_and_no_early_assignment(self):
        from article_loop.amkl.search import (
            Mode, Reduction, check_application, check_reduction, impacted, plan_cycle,
        )
        from article_loop.activation import ActivationPlanner
        from article_loop.blackboard import Impact

        premise = "2 = 2"
        conditional = check_reduction(self.library, Reduction(
            goal=premise, premises=(premise,), conditional_proof="fun h => h",
            claim="claim:fixture", worker="W31", family="instantiation",
            applications=("{lemma} 2",),
        ), wall_seconds=20)
        origin = self.admit(self.candidate("Wrong", "True", "True.intro"))
        attempts = []

        def probe(goal, term, lemma, type_key):
            try:
                actual = check_application(self.library, self.library.active_view(), goal, term,
                                           [lemma], wall_seconds=10)
            except ProofRejected:
                attempts.append(False)
                return False
            attempts.append(True)
            return actual["type_sha256"] == type_key

        planner, impact = ActivationPlanner(), Impact((), (), (), (), ("W31",), 1)
        events = impacted(self.library, origin["root"], since=None, routes=[conditional],
                          coverage=True, probe=probe)
        self.assertEqual(events[0]["pending"], [0])
        self.assertFalse(plan_cycle(Mode.COMPLETE, planner, cycle_id=1, impact=impact,
                                   events=events, available_seconds=120)[1])
        usable = self.candidate("Poly", "∀ (n : Nat), n = n", "fun n => rfl")
        published = self.admit(usable, base=origin["root"])
        events = impacted(self.library, published["root"], since=origin["root"], routes=[conditional],
                          probe=probe)
        self.assertEqual(events[0]["pending"], [])
        self.assertFalse(plan_cycle(Mode.COMPLETE, planner, cycle_id=1, impact=impact,
                                   events=events, available_seconds=119)[1])
        self.assertTrue(plan_cycle(Mode.COMPLETE, planner, cycle_id=1, impact=impact,
                                  events=events, available_seconds=120)[1])
        self.assertEqual(attempts, [False, True])

    def test_concurrent_batches_publish_in_audit_order(self):
        from concurrent.futures import ThreadPoolExecutor

        candidates = [self.candidate("ConcurrentA", "True", "True.intro"),
                      self.candidate("ConcurrentB", "True", "True.intro")]
        with ThreadPoolExecutor(max_workers=2) as executor:
            roots = list(executor.map(lambda item: self.admit(item, label=item.proof.name),
                                      candidates))
        history = self.library.history(self.library.active_root())
        self.assertEqual({root for root, _ in history}, {item["root"] for item in roots})
        self.assertEqual(history[1][1]["parent"], history[0][0])
        self.assertEqual(len(self.library.view(history[0][0]).lemmas), 1)
        self.assertEqual(len(self.library.active_view().lemmas), 2)

    def test_impact_closure_plan_and_observed_transfer(self):
        from article_loop.activation import ActivationPlanner
        from article_loop.amkl.metrics import Observation, library_counts, summarize
        from article_loop.amkl.search import (
            Mode, Reduction, composition, impacted, plan_cycle, read_reduction, record_reduction,
        )
        from article_loop.amkl.library import Candidate
        from article_loop.blackboard import Impact

        checked_id = record_reduction(
            self.library, Reduction("True ∧ (1 = 1)", ("True", "1 = 1"),
                                    "fun h1 h2 => And.intro h1 h2", "claim:r", "W32", "logic"),
            wall_seconds=30, origin={"fixture": "two premises"}, guard=lambda: None,
        )
        route = read_reduction(self.library, checked_id)
        first = self.admit(self.candidate("P1", "True", "True.intro"), label="first")
        event, = impacted(self.library, first["root"], since=None, routes=[route])
        self.assertEqual(event["pending"], [1])

        second = self.admit(self.candidate("P2", "1 = 1", "rfl"), base=first["root"], label="second")
        ready, = impacted(self.library, second["root"], since=first["root"], routes=[route])
        self.assertEqual(ready["pending"], [])
        impact = Impact((), (), (), (), ())
        plan, choices = plan_cycle(Mode.COMPLETE, ActivationPlanner(), cycle_id=1, impact=impact,
                                   events=[ready], available_seconds=180)
        self.assertEqual([item["worker"] for item in choices], ["W32"])
        self.assertEqual(next(item.mode for item in plan.entries if item.role_id == "W32"), "RUN")

        proof, dependencies = composition(self.library, self.library.active_view(), route, ready,
                                          "AMKL.Goal")
        third = self.admit(Candidate(proof, dependencies, {"fixture": "compose"},
                                     {"approved": True}), base=second["root"], label="goal")
        self.assertEqual(len(third["accepted"]), 1)
        receipt, = third["receipts"]
        goal = self.library._get("receipts", receipt)["formal"]["type_sha256"]
        summary = summarize(self.library, [Observation(
            "task", "logic", 2, Mode.COMPLETE, 30000,
            dict(planning=10, retrieval=10, generation=10, review=10, verification=10),
            goal, second["root"], third["root"], receipt, 2, 2,
        )], initial_root=None)
        self.assertEqual(summary["modes"]["complete"]["certified_reuse"]["value"], 1)
        self.assertEqual(summary["modes"]["complete"]["success_within_budget"]["value"], 1)
        self.assertIsNone(summary["modes"]["partial"]["success_within_budget"]["value"])
        self.assertEqual(library_counts(self.library, third["root"])["statuses"]["admitted"], 3)

    def test_baseline_certifies_in_same_environment_without_retention_and_respects_stop(self):
        from article_loop.store import StopRequested

        root = self.admit(self.candidate("Baseline", "True", "True.intro"), retain=False)
        self.assertEqual(root["accepted"], [])
        self.assertEqual(self.library.active_view().lemmas, {})
        result = self.library._get("receipts", root["receipts"][0])
        self.assertEqual(result["status"], "certified")
        stop = self.root / "control/STOP"
        stop.parent.mkdir()
        stop.touch()
        with self.assertRaises(StopRequested):
            self.admit(self.candidate("Stopped", "True", "True.intro"))
        self.assertEqual(self.library.active_root(), root["root"])


class FrozenReceiptIntegration(unittest.TestCase):
    def test_reject_preserves_champion_and_frozen_proposal_can_certify_locally(self):
        import asyncio

        from article_loop.amkl.evidence import bind_extract
        from article_loop.amkl.library import Library
        from article_loop.amkl.metrics import rejected_cycle_yield
        from article_loop.amkl.verification import AMKLError, identity
        from article_loop.delivery import verify_delivery
        from control.m13_fixture import DEPARTMENTS, SyntheticCycle, canonical, digest, remove_fixture
        from scripts.synthetic_article import verify_synthetic_candidate

        temp = TemporaryDirectory(prefix="amkl-m6-m10-fixture-")
        self.addCleanup(temp.cleanup)
        fixture = SyntheticCycle(Path(temp.name) / "run")
        self.addCleanup(remove_fixture, fixture.root)
        verifier = LeanVerifier(Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"]))
        library = Library(fixture.root, "complete", verifier)
        o, run = fixture.orchestrator, fixture.run_id

        asyncio.run(o.run_cycle(run_id=run, plan=fixture.plan, allow_test_doubles=True))
        for department in DEPARTMENTS:
            asyncio.run(o.advance_department(run, department, adapter=fixture.manager(department)))
        m6 = asyncio.run(o.status(run))
        proof = Proof("AMKL.Synthetic", "∀ (x : Nat), x = 1 → x + x = 2", "by intro x h; rw [h]")
        extract = {
            "version": 1, "run_id": run, "cycle_id": 0, "role": "W31", "root": None,
            "environment": verifier.context_id, "task_hash": m6["children"]["W31"]["task_hash"],
            "base_hash": fixture.base_hash, "claim": fixture.claim_id, "locator": "page:1",
            "name": proof.name, "statement": proof.statement, "proof": proof.term, "dependencies": [],
        }
        review = {"version": 1, "extract": identity(extract),
                  "lemma": identity(proof.core(verifier.context_id, ())),
                  "claim": fixture.claim_id, "approved": True}
        review_locator = "amkl:review:" + identity(review)
        ws = fixture.root / "workspaces" / run / "cycle-0000"
        for department in DEPARTMENTS:
            for suffix in (1, 2, 3):
                role = f"W{department[1]}{suffix}"
                proposition = fixture.proposal(role)
                if role in ("W21", "W22", "W31"):
                    proposition["affected_claims"] = [fixture.claim_id]
                    proposition["evidence_locators"].append(
                        "amkl:extract:" + identity(extract) if role == "W31" else review_locator)
                task = json.loads((ws / role / "task.json").read_bytes())
                proposition["prompt_version"] = task["prompt_version"]
                path = ws / role / "receipt.json"
                path.write_bytes(canonical(proposition))
                asyncio.run(o.receipt(run, sender_role=role, parent_role=department,
                                      path=path, sha256=digest(path)))
            if department == "S20":
                roles = ("W21", "W22", "W23")
                packet = {
                    "schema_version": "1.1.0", "packet_id": "s20-amkl-fixture", "run_id": run,
                    "cycle_id": 0, "department_id": "S20", "base_hash": fixture.base_hash,
                    "proposal_ids": [f"p-{role}" for role in roles],
                    "specialist_task_ids": [m6["children"][role]["task_hash"] for role in roles],
                    "dependency_reviews": [{
                        "proposal_id": "p-W31", "reviewer_role_id": "S20", "status": "approved",
                        "cycle_id": 0, "base_hash": fixture.base_hash,
                        "evidence_locators": [review_locator],
                    }],
                    "status": "complete", "no_change_justification": None,
                    "evidence_locators": [review_locator], "created_at": "2026-12-07T00:00:00Z",
                }
                (ws / department / "department-packet.json").write_bytes(canonical(packet))
            asyncio.run(o.consolidate_department(run, department, adapter=fixture.manager(department)))

        fixture.m6 = asyncio.run(o.status(run))
        fixture.synthesis = fixture.pipe.synthesize(fixture.m6["receipts"], run_id=run)
        fixture.pipe.record_synthesis(fixture.store, fixture.synthesis)
        champion = fixture.root / "versions/champion/v0000"
        fixture.manifest = fixture.pipe.build(fixture.synthesis, champion)
        fixture.pipe.record_candidate(fixture.store, fixture.manifest)
        fixture.candidate_dir = fixture.root / "versions/challengers" / fixture.manifest["candidate_id"]
        verify_synthetic_candidate(fixture.candidate_dir)
        fixture.gates()
        fixture.evaluate(math_pass=False)
        fixture.diagnose()
        fixture.decide()
        outcome = fixture.finalize()
        self.assertEqual(outcome["action"], "REJECT")
        champion_before = digest(champion / "manifest.json")
        snapshot_before = fixture.store.read_events(run)
        audit_before = verify_delivery(fixture.root, run)
        candidate = bind_extract(o, run_id=run, cycle_id=0, base_root=None,
                                 environment=verifier.context_id, extract=extract, review=review)
        root = library.admit(base=None, candidates=[candidate], authority={"fixture": run},
                             wall_seconds=30, guard=lambda: None)
        self.assertEqual(root["accepted"], [review["lemma"]])
        self.assertEqual(digest(champion / "manifest.json"), champion_before)
        self.assertEqual(fixture.store.read_events(run), snapshot_before)
        self.assertEqual(verify_delivery(fixture.root, run), audit_before)
        self.assertEqual(rejected_cycle_yield(library, root=root["root"],
                                              eligible_cycles=[(run, 0)])["value"], 1)
        with self.assertRaises(AMKLError):
            bind_extract(o, run_id=run, cycle_id=0, base_root=None, environment=verifier.context_id,
                         extract={**extract, "statement": "True"}, review=review)
