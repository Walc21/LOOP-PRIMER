"""ADR-068: objective propagation, target contract and non-destructive annotation."""
import re
import unittest
from pathlib import Path

from article_loop.activation import ActivationPlanner, PlanningLimits
from article_loop.amkl.operational import _PRODUCERS, _REVIEWERS
from article_loop.blackboard import Impact
from article_loop.math_attestation import write_policy
from article_loop.scientific_brief import compile_brief
from article_loop.store import DurableStore
from article_loop.synthesis import ANNOTATION_ROOT, M7Pipeline, annotation_path, candidate_edit_scope

from control import test_m7_synthesis_gates as base
from scripts import local_loopback_full_cycle as runner

# A deliberately unrelated problem: the mechanism must not depend on any one problem.
GENERIC_POLICY = {
    "version": 1, "mode": "attested", "environment_sha256": "a" * 64, "human_reviewers": [], "programs": [],
    "formalizations": [{
        "claim_text": "Show that the sum of the first n odd numbers equals n squared.",
        "claim_type": "theorem", "fidelity_reviewer": "human:fixture-reviewer",
        "statement": "∀ n : Nat, True",
    }],
}


class ScientificAlignmentTests(base.M7ReceiptIntegrationTests):
    def _task(self, role, cycle=0, mode="RUN"):
        return {"role_id": role, "run_id": self.run_id, "cycle_id": cycle,
                "base_hash": self.initial["base_hash"], "activation_mode": mode}

    def _brief(self, role):
        write_policy(self.root, GENERIC_POLICY) if not (self.root / "config/math-evidence-policy.json").exists() else None
        return compile_brief(self.root, self._task(role))

    def test_objective_and_responsibility_reach_every_worker_role(self):
        item = GENERIC_POLICY["formalizations"][0]
        for number in range(1, 6):
            for suffix in (1, 2, 3):
                role = f"W{number}{suffix}"
                with self.subTest(role):
                    text = self._brief(role)
                    self.assertIn(item["claim_text"], text)
                    self.assertIn(item["statement"], text)
                    self.assertIn(f"Role {role}:", text)
                    self.assertIn("Only a Lean kernel certification counts", text)
        self.assertIn("formal production role", self._brief("W31"))
        self.assertNotIn("formal production role", self._brief("W41"))
        self.assertIn("review formal", self._brief("W22"))

    def test_specialisation_is_preserved_for_editorial_roles(self):
        text = self._brief("W41")
        self.assertIn("limited to your specialty", text)
        self.assertNotIn("lean_proofs field", text)

    def test_brief_carries_no_result_only_frozen_inputs(self):
        with_policy = self._brief("W31")
        (self.root / "config/math-evidence-policy.json").unlink()
        empty = compile_brief(self.root, self._task("W31"))
        added = set(re.findall(r"\d+", with_policy)) - set(re.findall(r"\d+", empty))
        self.assertLessEqual(added, set(re.findall(r"\d+", str(GENERIC_POLICY))))
        added_text = with_policy.replace(empty, "")
        for item in GENERIC_POLICY["formalizations"]:
            for field in ("claim_text", "statement"):
                added_text = added_text.replace(item[field], "")
        # Everything the policy contributes is the policy's own statements.
        self.assertNotRegex(added_text, r"[=<>]\s*\d")

    def test_advertised_paths_are_exactly_the_admissible_ones(self):
        champion = self.root / "versions/champion/v0000"
        scope = candidate_edit_scope(champion)
        text = self._brief("W11")
        for path in scope["existing"]:
            self.assertIn(f"- {path}", text)
        self.assertIn("latex-source/paper.tex", scope["existing"])
        for excluded in ("baseline.pdf", "manifest.json", "ingestion-manifest.json"):
            self.assertNotIn(f"- {excluded}", text)
        pipe = M7Pipeline(self.root)
        for path in scope["existing"]:
            proposals = [{"proposal_id": "p-x", "dependencies": [], "patch_or_operations": {
                "kind": "operations", "operations": [{"op": "replace", "target": path, "value": "x"}]}}]
            self.assertEqual(pipe._screen(proposals, champion), {}, path)
        for path in ("baseline.pdf", "source/text.txt", "ingestion-manifest.json"):
            proposals = [{"proposal_id": "p-x", "dependencies": [], "patch_or_operations": {
                "kind": "operations", "operations": [{"op": "replace", "target": path, "value": "x"}]}}]
            self.assertIn("p-x", pipe._screen(proposals, champion), path)

    def test_target_contract_is_stated(self):
        text = self._brief("W41")
        for phrase in ("never a sentence", "claim identifier or blackboard locator",
                       "need an existing editable file", "needs a new path", "keeps it intact"):
            self.assertIn(phrase, text)

    def test_claim_ids_and_blackboard_references_are_rejected(self):
        champion = self.root / "versions/champion/v0000"
        pipe = M7Pipeline(self.root)
        for target in ("clm-15a9a575a42bf655af915f32", "blackboard:clm-1", "readonly:project:/x"):
            proposals = [{"proposal_id": "p-x", "dependencies": [], "patch_or_operations": {
                "kind": "operations", "operations": [{"op": "annotate", "target": target, "value": "n"}]}}]
            self.assertIn("p-x", pipe._screen(proposals, champion), target)

    def test_annotation_preserves_latex_and_is_traceable(self):
        type(self).overrides = {}
        champion = self.root / "versions/champion/v0000"
        original = (champion / "latex-source/paper.tex").read_bytes()
        note = "Check the second displayed equation."
        def annotate(proposal):
            proposal["patch_or_operations"] = {"kind": "operations", "operations": [
                {"op": "annotate", "target": "latex-source/paper.tex", "value": note}]}
            return proposal
        original_proposal = self._proposal
        self._proposal = lambda role: (annotate(original_proposal(role)) if role in {"W11", "W41"} else original_proposal(role))
        state = self._m6_state()
        pipe = M7Pipeline(self.root)
        rejected = pipe.screen_proposals(state["receipts"], run_id=self.run_id, champion=champion)
        self.assertEqual(rejected, {})
        synthesis = pipe.synthesize(state["receipts"], run_id=self.run_id, rejections=rejected)
        store = DurableStore(self.root)
        pipe.record_synthesis(store, synthesis)
        manifest = pipe.build(synthesis, champion)
        pipe.record_candidate(store, manifest)
        candidate = self.root / "versions/challengers" / manifest["candidate_id"]
        self.assertEqual((candidate / "latex-source/paper.tex").read_bytes(), original)
        record = (candidate / annotation_path("latex-source/paper.tex")).read_text(encoding="utf-8")
        self.assertEqual(record.count(note), 2)  # both annotations kept, appended in order
        self.assertIn("proposal=p-W11 role=W11", record)
        self.assertIn("proposal=p-W41 role=W41", record)
        self.assertTrue(any(item["path"] == annotation_path("latex-source/paper.tex") for item in manifest["inventory"]))

    def test_annotation_namespace_is_reserved(self):
        champion = self.root / "versions/champion/v0000"
        pipe = M7Pipeline(self.root)
        for op in ("add", "replace", "remove"):
            proposals = [{"proposal_id": "p-x", "dependencies": [], "patch_or_operations": {
                "kind": "operations", "operations": [{"op": op, "target": ANNOTATION_ROOT + "/latex-source/paper.tex.md", "value": "x"}]}}]
            self.assertIn("p-x", pipe._screen(proposals, champion), op)


class ActivationTests(unittest.TestCase):
    def _plan(self, roles):
        planner = ActivationPlanner(PlanningLimits(
            max_active_per_cycle=21, max_active_per_department=4, max_children_per_manager=3,
            max_active_per_role=1, max_wall_time_seconds=runner.MAX_WALL_SECONDS,
            max_estimated_tokens=20_000, freeze_dependency_cycles=2))
        impact = Impact(("claim",), ("source",), (), (), tuple(sorted({*roles, *_REVIEWERS})), 1)
        plan = planner.plan(cycle_id=0, impact=impact)
        self.assertFalse(plan.paused)
        return {entry["role_id"]: entry["mode"] for entry in plan.activation_map()["roles"]}

    def test_formal_production_roles_are_active_from_cycle_zero(self):
        modes = self._plan(runner._impact_roles(synthetic_article=False, amkl=True))
        for role in _PRODUCERS:
            self.assertEqual(modes[role], "RUN")
        self.assertIn(modes["W22"], {"CHECK", "RUN"})
        self.assertEqual(modes["W21"], "RUN")

    def test_other_roles_keep_their_single_focal_specialisation(self):
        modes = self._plan(runner._impact_roles(synthetic_article=False, amkl=True))
        active_editorial = [role for role in ("W11", "W12", "W13", "W41", "W42", "W43", "W51", "W52", "W53")
                            if modes[role] != "FREEZE"]
        self.assertEqual(sorted(active_editorial), ["W11", "W41", "W51"])

    def test_synthetic_fixture_and_non_amkl_roles_are_unchanged(self):
        self.assertEqual(runner._impact_roles(synthetic_article=True, amkl=True), ("W22",))
        self.assertEqual(runner._impact_roles(synthetic_article=False, amkl=False), runner.WORKER_ROLES)


for _name in dir(base.M7ReceiptIntegrationTests):
    if _name.startswith("test_") and _name not in ScientificAlignmentTests.__dict__:
        setattr(ScientificAlignmentTests, _name, None)

if __name__ == "__main__":
    unittest.main()
