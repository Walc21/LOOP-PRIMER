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
