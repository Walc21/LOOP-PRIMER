"""Lean integration tests. Run explicitly with AMKL_TEST_LEAN_TOOLCHAIN."""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from article_loop.amkl.verification import LeanVerifier, Proof, ProofRejected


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

    def test_authorized_axioms_are_observed(self):
        result, = self.verifier.verify([
            Proof("AMKL.ExcludedMiddle", "∀ (p : Prop), p ∨ ¬ p", "Classical.em"),
        ])
        self.assertIn("Classical.choice", result.axioms)
        self.assertNotIn("sorryAx", result.axioms)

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
        statuses = [self.library._get("receipts", digest)["status"] for digest in root["receipts"]]
        self.assertCountEqual(statuses, ["rejected", "blocked", "blocked", "certified"])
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
