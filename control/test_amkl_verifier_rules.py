"""ADR-058: the producer-facing rules cannot drift from the Lean grammar."""

from pathlib import Path
import re
import sys
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))
from article_loop.amkl.verification import (
    EXTRA_TERM_FORMS, STANDARD_AXIOMS, TACTIC_FORMS, TERM_FORMS, verifier_rules,
)

HARNESS = ROOT / ".prime/agent/skills/article-loop/src/article_loop/amkl/Verify.lean"


def kinds(name):
    body = re.search(rf"private def {name} : List Name :=\n\s*\[(.*?)\]\n\n", HARNESS.read_text(), re.S)[1]
    # A literal bracket occurs inside «term[_]», so split on the quoting backtick.
    return {item.strip().rstrip(",").strip() for item in body.split("`")[1:]}


class VerifierRulesTests(TestCase):
    def test_every_grammar_kind_is_described_and_nothing_else(self):
        self.assertEqual(kinds("termKinds"), set(TERM_FORMS))
        self.assertEqual(kinds("tacticKinds"), set(TACTIC_FORMS))
        harness = HARNESS.read_text()
        for token in ("«term∃_,_»", "«term_%_»", "«term_∣_»"):
            self.assertIn(token, harness)
        self.assertEqual(len(EXTRA_TERM_FORMS), 3)

    def test_rules_state_environment_limits_without_problem_hints(self):
        rules = verifier_rules(Path("/x/leanprover--lean4---v4.28.0"))
        self.assertEqual(rules["lean"], "v4.28.0")
        self.assertIn("no Mathlib", rules["libraries"])
        self.assertEqual(rules["axioms"], sorted(STANDARD_AXIOMS))
        self.assertIn("omega", rules["tactics"])
        for absent in ("ring", "induction", "cases", "calc", "match", "linarith"):
            self.assertNotIn(absent, rules["tactics"])
        joined_rules = " ".join(rules["rules"])
        self.assertIn("rw ... at ...", joined_rules)
        self.assertIn("maxRecDepth" if "maxRecDepth" in joined_rules else "recursion depth", joined_rules)
        self.assertIn("linter.unusedSimpArgs", joined_rules)
        self.assertNotRegex(str(rules), r"Nat\.|mul_add|sum_|square")
        self.assertEqual(verifier_rules(Path("/x/v"), ("Local.Lemmas",))["imports"], ["Local.Lemmas"])
