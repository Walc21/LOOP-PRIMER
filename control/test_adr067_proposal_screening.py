"""ADR-067: per-proposal target screening before synthesis admission."""
import unittest

from article_loop.store import DurableStore, IntegrityError
from article_loop.synthesis import M7Pipeline, SynthesisError

from control import test_m7_synthesis_gates as base

# Sanitized regression fixture: the real W41 proposal of attempt-9dcdf875
# (ADR-066 run) used a natural-language locator instead of a candidate path.
W41_NATURAL_LANGUAGE_TARGET = "página 1, seção 1: «Pelo teorema de Pitágoras, e pela definição de perímetro P e área A, valem»"
W41_VALUE = "Pelo teorema de Pitágoras e pelas definições de perímetro P e de área A, valem"


class ProposalScreeningTests(base.M7ReceiptIntegrationTests):
    overrides = {}

    def _proposal(self, role):
        proposal = super()._proposal(role)
        change = self.overrides.get(role)
        if change:
            proposal = change(proposal)
        return proposal

    @staticmethod
    def _operations(*operations, dependencies=()):
        def apply(proposal):
            proposal["patch_or_operations"] = {"kind": "operations", "operations": list(operations)}
            proposal["dependencies"] = list(dependencies)
            return proposal
        return apply

    _used = False

    def _screen(self, **overrides):
        if self._used:  # each scenario needs a fresh M6 run
            base.M7ReceiptIntegrationTests.tearDown(self)
            self.setUp()
        self._used = True
        type(self).overrides = overrides
        state = self._m6_state()
        pipe = M7Pipeline(self.root)
        champion = self.root / "versions/champion/v0000"
        return state, pipe, champion, pipe.screen_proposals(state["receipts"], run_id=self.run_id, champion=champion)

    def tearDown(self):
        type(self).overrides = {}
        super().tearDown()

    def test_w41_natural_language_target_is_rejected_and_the_run_continues(self):
        state, pipe, champion, rejected = self._screen(W41=self._operations(
            {"op": "replace", "target": W41_NATURAL_LANGUAGE_TARGET, "value": W41_VALUE}))
        self.assertEqual(set(rejected), {"p-W41"})
        self.assertIn("natural-language", rejected["p-W41"])
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        decision = synthesis["decision"]
        self.assertNotIn("p-W41", decision["application_order"])
        self.assertEqual(decision["rejected"], [{"proposal_id": "p-W41", "reason": rejected["p-W41"]}])
        self.assertIn("p-W41", decision["proposal_receipts"])  # evidence preserved
        self.assertIn("p-W41", decision["proposal_hashes"])
        store = DurableStore(self.root)
        pipe.record_synthesis(store, synthesis)
        manifest = pipe.build(synthesis, champion)
        pipe.record_candidate(store, manifest)
        candidate = self.root / "versions/challengers" / manifest["candidate_id"]
        self.assertTrue((candidate / "evidence/w11.txt").is_file())
        self.assertFalse((candidate / "evidence/w41.txt").exists())
        self.assertGreater(decision["effective_operation_count"], 0)

    def test_without_screening_the_same_proposal_still_fails_closed(self):
        type(self).overrides = {"W41": self._operations(
            {"op": "replace", "target": W41_NATURAL_LANGUAGE_TARGET, "value": W41_VALUE})}
        state = self._m6_state()
        pipe = M7Pipeline(self.root)
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id)
        with self.assertRaises(IntegrityError):
            pipe.build(synthesis, self.root / "versions/champion/v0000")

    def test_target_and_operation_compatibility(self):
        cases = {
            "replace_missing": {"op": "replace", "target": "latex-source/absent.tex", "value": "x"},
            "remove_missing": {"op": "remove", "target": "evidence/none.txt", "value": None},
            "add_existing": {"op": "add", "target": "latex-source/paper.tex", "value": "x"},
            "traversal": {"op": "replace", "target": "../outside.tex", "value": "x"},
            "absolute": {"op": "add", "target": "/etc/x", "value": "x"},
            "manifest": {"op": "add", "target": "manifest.json", "value": "{}"},
            "locator": {"op": "annotate", "target": "blackboard:clm-1", "value": "n"},
        }
        for name, operation in cases.items():
            with self.subTest(name):
                _, _, _, rejected = self._screen(W41=self._operations(operation))
                self.assertEqual(set(rejected), {"p-W41"}, rejected)

    def test_valid_replace_on_existing_file_is_admitted_unchanged(self):
        _, _, _, rejected = self._screen(W41=self._operations(
            {"op": "replace", "target": "latex-source/paper.tex", "value": "\\documentclass{article}\n"}))
        self.assertEqual(rejected, {})

    def test_replace_text_preserves_the_rest_of_the_manuscript(self):
        target = "latex-source/paper.tex"
        operation = {"op": "replace_text", "target": target,
                     "match": "Fixture $x=1$.", "value": "Example $x=1$."}
        state, pipe, champion, rejected = self._screen(W41=self._operations(operation))
        self.assertEqual(rejected, {})
        before = (champion / target).read_bytes()
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        manifest = pipe.build(synthesis, champion)
        candidate = self.root / "versions/challengers" / manifest["candidate_id"]
        self.assertEqual((candidate / target).read_bytes(),
                         before.replace(b"Fixture $x=1$.", b"Example $x=1$."))
        self.assertEqual((champion / target).read_bytes(), before)

    def test_replace_text_rejects_absent_or_ambiguous_match(self):
        for match in ("absent", "}"):
            with self.subTest(match=match):
                operation = {"op": "replace_text", "target": "latex-source/paper.tex",
                             "match": match, "value": ""}
                _, _, _, rejected = self._screen(W41=self._operations(operation))
                self.assertIn("exactly once", rejected["p-W41"])

    def test_disjoint_replace_text_ops_in_one_proposal_are_admitted_and_applied(self):
        target = "latex-source/paper.tex"
        op1 = {"op": "replace_text", "target": target,
               "match": "\\documentclass{article}",
               "value": "\\documentclass{article}\n\\newtheorem{theorem}{Theorem}"}
        op2 = {"op": "replace_text", "target": target,
               "match": "Fixture $x=1$.", "value": "Example $x=1$."}
        state, pipe, champion, rejected = self._screen(W41=self._operations(op1, op2))
        self.assertEqual(rejected, {})
        before = (champion / target).read_bytes()
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        manifest = pipe.build(synthesis, champion)
        candidate = self.root / "versions/challengers" / manifest["candidate_id"]
        expected = (before
                    .replace(b"\\documentclass{article}", b"\\documentclass{article}\n\\newtheorem{theorem}{Theorem}")
                    .replace(b"Fixture $x=1$.", b"Example $x=1$."))
        self.assertEqual((candidate / target).read_bytes(), expected)
        self.assertEqual((champion / target).read_bytes(), before)

    def test_overlapping_replace_text_ops_are_rejected(self):
        target = "latex-source/paper.tex"
        overlap1 = {"op": "replace_text", "target": target, "match": "Fixture $x=1$", "value": "A"}
        overlap2 = {"op": "replace_text", "target": target, "match": "$x=1$.", "value": "B"}
        whole = {"op": "replace", "target": target, "value": "\\documentclass{article}\n"}
        _, _, _, rejected = self._screen(W41=self._operations(overlap1, overlap2))
        self.assertEqual(set(rejected), {"p-W41"})
        self.assertIn("overlapping", rejected["p-W41"])
        # Between proposals the department decides, whatever the IDs say (ADR-137).
        for first, second in ((overlap1, overlap2), (overlap1, whole), (whole, overlap1)):
            with self.subTest(first=first["op"], second=second["op"]):
                _, _, _, rejected = self._screen(W11=self._operations(first), W31=self._operations(second))
                self.assertEqual(set(rejected), {"p-W11"})
                self.assertIn("overlapping operation on " + target, rejected["p-W11"])

    def test_disjoint_replace_text_ops_of_two_proposals_are_applied_together(self):
        target = "latex-source/paper.tex"
        # The second match also occurs in the first replacement: both refer to the base.
        first = {"op": "replace_text", "target": target, "match": "\\documentclass{article}",
                 "value": "\\documentclass{article}\n% Fixture $x=1$."}
        second = {"op": "replace_text", "target": target, "match": "Fixture $x=1$.", "value": "Example $x=1$."}
        for one, two in ((first, second), (second, first)):
            state, pipe, champion, rejected = self._screen(W41=self._operations(one), W42=self._operations(two))
            self.assertEqual(rejected, {})
            before = (champion / target).read_bytes()
            synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
            manifest = pipe.build(synthesis, champion)
            candidate = self.root / "versions/challengers" / manifest["candidate_id"]
            self.assertEqual((candidate / target).read_bytes(), before
                             .replace(b"Fixture $x=1$.", b"Example $x=1$.")
                             .replace(b"\\documentclass{article}", b"\\documentclass{article}\n% Fixture $x=1$."))

    def test_overlap_and_dependency_cascade(self):
        shared = {"op": "add", "target": "evidence/shared.txt", "value": "a"}
        _, _, _, rejected = self._screen(
            W41=self._operations(shared), W42=self._operations({**shared, "value": "b"}))
        self.assertEqual(set(rejected), {"p-W42"})
        self.assertIn("overlapping", rejected["p-W42"])
        _, _, _, rejected = self._screen(
            W41=self._operations({"op": "replace", "target": "nowhere.tex", "value": "x"}),
            W42=self._operations({"op": "add", "target": "evidence/ok.txt", "value": "x"}, dependencies=["p-W41"]))
        self.assertEqual(set(rejected), {"p-W41", "p-W42"})
        self.assertIn("depends on rejected", rejected["p-W42"])

    def test_s20_as_proposal_id_excludes_only_the_proposal_and_its_dependents(self):
        state, pipe, champion, rejected = self._screen(
            W11=self._operations(
                {"op": "add", "target": "evidence/w11.txt", "value": "invalid"}, dependencies=["S20"]),
            W12=self._operations(
                {"op": "add", "target": "evidence/w12.txt", "value": "dependent"}, dependencies=["p-W11"]),
        )
        self.assertEqual(rejected, {
            "p-W11": "unknown proposal dependency S20",
            "p-W12": "depends on rejected proposal p-W11",
        })
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        self.assertLessEqual(set(rejected), synthesis["decision"]["proposal_receipts"].keys())
        manifest = pipe.build(synthesis, champion)
        candidate = self.root / "versions/challengers" / manifest["candidate_id"]
        self.assertTrue((candidate / "evidence/w13.txt").is_file())
        for role in ("w11", "w12"):
            self.assertFalse((candidate / "evidence" / f"{role}.txt").exists())

    def test_cyclic_dependencies_leave_the_independent_application_order_intact(self):
        state, pipe, _, rejected = self._screen(
            W31=self._operations(
                {"op": "add", "target": "evidence/w31.txt", "value": "cycle"}, dependencies=["p-W32"]),
            W32=self._operations(
                {"op": "add", "target": "evidence/w32.txt", "value": "cycle"}, dependencies=["p-W31"]),
            W33=self._operations(
                {"op": "add", "target": "evidence/w33.txt", "value": "valid"}, dependencies=["p-W41"]),
        )
        self.assertEqual(set(rejected), {"p-W31", "p-W32"})
        self.assertTrue(all("cyclic" in reason for reason in rejected.values()))
        order = pipe.synthesize(state["receipts"], run_id=self.run_id)["decision"]["application_order"]
        self.assertLess(order.index("p-W41"), order.index("p-W33"))

    def test_empty_effective_synthesis_is_reported_as_no_effect(self):
        noop = {"kind": "no_op", "justification": "fixture: nothing to change"}
        def make_noop(proposal):
            proposal["patch_or_operations"] = noop
            return proposal
        roles = {f"W{i}{j}": make_noop for i in range(1, 6) for j in range(1, 4)}
        state, pipe, champion, rejected = self._screen(**roles)
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        self.assertEqual(synthesis["decision"]["effective_operation_count"], 0)

    def test_rejection_must_name_a_real_proposal_with_a_reason(self):
        state = self._m6_state()
        pipe = M7Pipeline(self.root)
        with self.assertRaises(SynthesisError):
            pipe.synthesize(state["receipts"], run_id=self.run_id, rejections={"p-ghost": "x"})
        with self.assertRaises(SynthesisError):
            pipe.synthesize(state["receipts"], run_id=self.run_id, rejections={"p-W41": ""})


# Inherited integration tests are covered by their own module; disable them here.
for _name in dir(base.M7ReceiptIntegrationTests):
    if _name.startswith("test_") and _name not in ProposalScreeningTests.__dict__:
        setattr(ProposalScreeningTests, _name, None)

if __name__ == "__main__":
    unittest.main()
