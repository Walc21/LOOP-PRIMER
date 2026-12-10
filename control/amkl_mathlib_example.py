"""Offline AMKL check of the scalar and finite sum bounds in section 8."""

from dataclasses import asdict
import json
import os
from pathlib import Path
import unittest

from article_loop.amkl.verification import LeanVerifier, Proof


class MathlibExample(unittest.TestCase):
    def test_finite_sum_has_a_transitive_scalar_dependency(self):
        packages = Path(os.environ["AMKL_TEST_MATHLIB_PACKAGES"])
        roots = sorted(path.resolve() for path in packages.glob("*/.lake/build/lib/lean"))
        verifier = LeanVerifier(Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"]), imports=(
            "Mathlib.Data.Real.Basic",
            "Mathlib.Algebra.Order.Ring.Basic",
            "Mathlib.Algebra.Order.BigOperators.Group.Finset",
            "Mathlib.Algebra.BigOperators.Ring.Finset",
        ), import_roots=roots, timeout=90)
        scalar = Proof("AMKL.Scalar", "∀ (u v : Real), 2 * u * v ≤ u ^ 2 + v ^ 2",
                       "fun u v => two_mul_le_add_sq u v")
        pointwise = Proof("AMKL.Pointwise", "∀ (u v : Real), (u + v) ^ 2 ≤ 2 * (u ^ 2 + v ^ 2)", """
by
  intro u v
  have rearranged : (u ^ 2 + v ^ 2) + (u ^ 2 + v ^ 2) = (u ^ 2 + (u ^ 2 + v ^ 2)) + v ^ 2 := by
    rw [add_assoc (u ^ 2) (v ^ 2) (u ^ 2 + v ^ 2),
        add_assoc (u ^ 2) (u ^ 2 + v ^ 2) (v ^ 2), add_comm (v ^ 2) (u ^ 2 + v ^ 2)]
  rw [add_sq, two_mul (u ^ 2 + v ^ 2), rearranged]
  apply add_le_add_left
  apply add_le_add_right
  exact AMKL.Scalar u v""")
        finite = Proof("AMKL.Finite", """
∀ (n : Nat), 1 ≤ n → ∀ (a b : Fin n → Real),
  Finset.sum Finset.univ (fun i => (a i + b i) ^ 2) ≤
  2 * Finset.sum Finset.univ (fun i => a i ^ 2 + b i ^ 2)""", """
by
  intro n hn a b
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i hi
  exact AMKL.Pointwise (a i) (b i)""")
        records = verifier.verify([scalar, pointwise, finite])
        self.assertEqual([item.dependencies for item in records],
                         [(), ("AMKL.Scalar",), ("AMKL.Pointwise",)])
        print(json.dumps({"environment": verifier.context_id,
                          "results": [asdict(item) for item in records]}, indent=2))
