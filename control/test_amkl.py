"""Pure AMKL contracts that run in the standard regression suite."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))

from article_loop.activation import ActivationPlanner, PlanningLimits
from article_loop.amkl.library import View
from article_loop.amkl.metrics import Observation, _ratio
from article_loop.amkl.operational import RunSettings
from article_loop.amkl.search import Mode, Reduction, plan_cycle, retrieve
from article_loop.amkl.timing import PhaseClock
from article_loop.amkl.verification import AMKLError, Proof, identity
from article_loop.blackboard import Impact


class AMKLContracts(unittest.TestCase):
    def test_proof_identity_is_canonical_and_bindings_are_material(self):
        proof = Proof("AMKL.Q", "True", "True.intro")
        self.assertEqual(proof.core("a" * 64, ("c" * 64, "b" * 64)),
                         proof.core("a" * 64, ("b" * 64, "c" * 64)))
        self.assertNotEqual(identity(proof.core("a" * 64, ())),
                            identity(proof.core("b" * 64, ())))
        with self.assertRaises(AMKLError):
            proof.core("a" * 64, ("b" * 64, "b" * 64))
        for name, term in [("Base.Wrong", "True.intro"), ("AMKL.Q", "\0"), ("AMKL.Q", "Z" * 16385)]:
            with self.subTest(name=name), self.assertRaises(AMKLError):
                Proof(name, "True", term)

    def test_digest_cache_invalidates_when_bytes_change_with_preserved_mtime(self):
        import os
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from article_loop.amkl.verification import _digest, _file_version

        with TemporaryDirectory() as directory:
            path = Path(directory) / "module.olean"
            path.write_bytes(b"original")
            original = path.stat()
            first = _digest(path, _file_version(path))
            path.write_bytes(b"modified")
            os.utime(path, ns=(original.st_atime_ns, original.st_mtime_ns))
            self.assertNotEqual(first, _digest(path, _file_version(path)))

    def test_inventory_scope_reopens_and_rechecks_the_harness(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from article_loop.amkl import verification

        with TemporaryDirectory() as directory:
            path = Path(directory) / "harness.lean"
            path.write_text("first", encoding="utf-8")
            with patch.object(verification, "_HARNESS", path), patch.object(verification, "LeanVerifier") as build:
                build.return_value._source = "first"
                with self.assertRaisesRegex(verification.VerificationUnavailable, "harness changed"):
                    with verification.verifier_audit_scope():
                        original = verification.audit_verifier(path.parent, (), (), 30)
                        self.assertIs(verification.audit_verifier(path.parent, (), (), 30), original)
                        path.write_text("second", encoding="utf-8")
                self.assertEqual(build.call_count, 1)
                build.return_value._source = "second"
                with verification.verifier_audit_scope():
                    verification.audit_verifier(path.parent, (), (), 30)
                self.assertEqual(build.call_count, 2)

    def test_explicit_modes_keep_original_m5_and_respect_budgets(self):
        impact = Impact((), (), (), (), (), 0)
        planner = ActivationPlanner()
        event = {"worker": "W31", "family": "arith", "claim": "claim:example", "pending": [],
                 "estimate_seconds": 120}
        plans = {}
        for mode in Mode:
            plans[mode], decisions = plan_cycle(mode, planner, cycle_id=1, impact=impact,
                                                events=[event], available_seconds=180)
            self.assertEqual(bool(decisions), mode.adaptive)
        original = planner.plan(cycle_id=1, impact=impact)
        self.assertEqual(plans[Mode.BASELINE], original)
        self.assertEqual(plans[Mode.PARTIAL], original)
        self.assertEqual(next(entry.mode for entry in plans[Mode.COMPLETE].entries
                              if entry.role_id == "W31"), "RUN")
        for limit, available in [(PlanningLimits(), 179),
                                 (PlanningLimits(max_active_per_cycle=2), 1000)]:
            plan, decisions = plan_cycle(Mode.COMPLETE, ActivationPlanner(limit), cycle_id=1,
                                        impact=impact, events=[event], available_seconds=available)
            self.assertEqual(decisions, [])
            self.assertFalse(plan.paused)
        _, decisions = plan_cycle(Mode.COMPLETE, planner, cycle_id=1, impact=impact,
                                  events=[dict(event, pending=[0])], available_seconds=360)
        self.assertEqual(decisions, [])

    def test_retrieval_prefers_type_and_control_is_seeded(self):
        view = View(None, {
            "a" * 64: {"type_sha256": "1" * 64, "core": {"statement": "True"}},
            "b" * 64: {"type_sha256": "2" * 64, "core": {"statement": "∀ (n : Nat), n = n"}},
            "c" * 64: {"type_sha256": "3" * 64, "core": {"statement": "False"}},
        })
        actual = retrieve(view, statement="wording", type_sha256="2" * 64, limit=1)
        self.assertEqual(actual, ("b" * 64,))
        control = retrieve(view, statement="wording", type_sha256="2" * 64, limit=2, seed=42)
        self.assertEqual(control, retrieve(view, statement="another", type_sha256="3" * 64,
                                          limit=2, seed=42))

    def test_real_cost_and_zero_denominator_are_explicit(self):
        costs = dict(planning=1, retrieval=2, generation=3, review=4, verification=5)
        self.assertIsNone(_ratio(0, 0)["value"])
        observation = Observation("T1", "logic", 1, Mode.BASELINE, 20, costs,
                                  "b" * 64, None, None, None)
        self.assertEqual(sum(observation.costs_ms.values()), 15)
        with self.assertRaises(AMKLError):
            Observation("T1", "logic", 1, Mode.BASELINE, 20, costs,
                        "b" * 64, "a" * 64, None, None)

    def test_monotonic_phases_are_exclusive_across_nesting_and_cycles(self):
        clock = PhaseClock(iter([0, 20, 50, 60, 70, 90, 95, 100, 110]).__next__)
        clock.switch("generation")
        with clock.phase("review"), self.assertRaises(RuntimeError):
            with clock.phase("verification"):
                raise RuntimeError("interruption")
        subtotal = clock.sample()
        first, second = clock.finish_cycle(), clock.finish_cycle()
        self.assertEqual(subtotal, dict(planning=20, retrieval=0, generation=35, review=30, verification=10))
        self.assertEqual(first, dict(planning=20, retrieval=0, generation=40, review=30, verification=10))
        self.assertEqual(second, dict(planning=10, retrieval=0, generation=0, review=0, verification=0))

    def test_reductions_have_conjunctive_antecedents_and_closed_budget(self):
        reduction = Reduction("True", ("True", "1 = 1"), "fun _ _ => True.intro",
                              "C1", "W31", "logic")
        self.assertEqual(reduction.conditional_type(), "(True) → (1 = 1) → (True)")
        with self.assertRaises(AMKLError):
            Reduction("True", ("True",), "fun _ => True.intro", "C1", "W11", "logic")

    def test_scientific_source_claim_is_explicit_and_hash_bound(self):
        settings = {
            "version": 1, "mode": "partial", "lean_toolchain": "/opt/lean",
            "environment_sha256": "a" * 64, "timeout_seconds": 20,
            "imports": [], "import_roots": [],
            "targets": [{"worker": "W31", "claim": "$source", "statement": "True"}],
            "reductions": [], "source_claim": {
                "text": "Every item satisfies the claimed property", "type": "theorem",
                "location": {"page": 2}, "evidence": ["page:2"],
            },
        }
        first = RunSettings.from_document(settings)
        modified = {**settings, "source_claim": {**settings["source_claim"], "text": "Other"}}
        self.assertNotEqual(first.fingerprint, RunSettings.from_document(modified).fingerprint)
        modified["source_claim"]["evidence"] = []
        with self.assertRaises(AMKLError):
            RunSettings.from_document(modified)

    def test_source_claim_is_bound_to_actual_champion(self):
        from scripts.local_loopback_full_cycle import _activation_inputs

        source_claim = {
            "text": "A mathematical claim", "type": "theorem",
            "location": {"page": 2}, "evidence": ["page:2"],
        }
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "state").mkdir()
            claim, impact, _ = _activation_inputs(root, "run-test", "a" * 64,
                                                   synthetic_article=False, amkl=True,
                                                   source_claim=source_claim)
        self.assertEqual(claim["source_hash"], "a" * 64)
        self.assertEqual(claim["text"], source_claim["text"])
        self.assertEqual(impact.claims, (claim["claim_id"],))

    def test_lean_diagnostic_classification_is_bounded_and_sanitized(self):
        from article_loop.amkl.operational import OperationalAMKL
        from article_loop.amkl.verification import _extract_lean_diagnostics

        messages = [
            {"severity": "information", "data": "amkl-verifier-ready-v1"},
            {"severity": "warning", "kind": "linter.unusedSimpArgs", "data": "unused simp arg"},
            {"severity": "warning", "kind": "[anonymous]",
             "data": "Possibly looping simp theorem: `Nat.add_mod`"},
            {"severity": "error", "kind": "nested.runtime.maxRecDepth",
             "data": "maximum recursion depth has been reached"},
            {"severity": "error", "kind": "[anonymous]",
             "data": "unsupported Lean syntax: Lean.Parser.Tactic.location"},
            {"severity": "error", "kind": "[anonymous]",
             "data": "unknown identifier 'Nat.fake_lemma'"},
            {"severity": "error", "kind": "[anonymous]",
             "data": "Application type mismatch\n  False.elim True.intro\nhas type False"},
            {"severity": "error", "kind": "[anonymous]",
             "data": "term is incomplete or contains a provisional proof or free variable"},
        ]
        diagnostics = _extract_lean_diagnostics(messages, ("linter.unusedSimpArgs",))
        self.assertEqual(diagnostics, (
            {"category": "resource_limit", "detail": "looping_simp_theorem"},
            {"category": "resource_limit", "detail": "max_recursion_depth"},
            {"category": "unsupported_syntax", "detail": "Lean.Parser.Tactic.location"},
            {"category": "unknown_identifier", "detail": "Nat.fake_lemma"},
            {"category": "type_mismatch", "detail": "type_mismatch"},
        ))
        guidance = OperationalAMKL._format_diagnostic_guidance(diagnostics)
        self.assertIn("rw ... at ...", guidance)
        self.assertIn("max_recursion_depth", guidance)
        self.assertIn("Nat.fake_lemma", guidance)
        self.assertNotIn("False.elim True.intro", guidance)
