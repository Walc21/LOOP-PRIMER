"""Offline tests for AMKL condition planning, isolation and metrics (ADR-052).

No test runs a model. The manuscript test compiles LaTeX locally and stages
the attempt with the real preparation command under a temporary root.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT / "scripts", ROOT / ".prime/agent/skills/article-loop/src"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import amkl_experiment as experiment  # noqa: E402
from amkl_experiment import ExperimentError  # noqa: E402
import local_loopback_full_cycle as runner  # noqa: E402

LEAN = Path("/nonexistent-lean-toolchain")
REVIEWER = "human:operator-fixture"


def target(statement: str, *, certified: bool, dependencies=()):
    return {"worker": "W31", "claim": "c", "statement": statement, "type_sha256": "a" * 64,
            "certificates": [{"receipt": "r", "lean": "l", "lemma": "m", "dependencies": list(dependencies)}]
            if certified else []}


def audit(statement: str, *, certified: bool, calls: int, inspect_ms: int = 10,
          verify_ms: int = 20, dependencies=(), cost: int | None = None):
    cycle = {
        "cycle_id": 0, "inference_calls": calls, "lean_operations": {},
        "inference_generation_seconds": 3 * calls, "inference_review_seconds": calls,
        "lean_inspection_ms": inspect_ms, "lean_verification_ms": verify_ms, "lean_budget_seconds": 1,
        "tokens": {field: {"reported": 100 * calls, "unreported_calls": 0}
                   for field in ("input_tokens", "output_tokens", "cache_tokens")},
        "cost_microunits_by_currency": {} if cost is None else {"USD": cost},
        "calls_without_reported_cost": 0,
    }
    return {"routed_inference": {"amkl_operation_costs": [cycle], "amkl_target_cycles": [
        {"cycle_id": 0, "targets": [target(statement, certified=certified, dependencies=dependencies)]}]}}


class ExperimentPlanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.out = Path(self.temp.name)
        self.protocol = experiment.load_protocol()

    def tearDown(self):
        self.temp.cleanup()

    def plan(self, condition, problem="P03", seed=101, **kwargs):
        name = f"{condition}-{problem}-{seed}-{len(list(self.out.iterdir()))}"
        return experiment.plan(self.protocol, condition=condition, problem_id=problem, seed=seed,
                               reviewer=kwargs.pop("reviewer", REVIEWER), lean_toolchain=LEAN,
                               out=self.out / name, compile_pdf=False, **kwargs)

    def test_three_conditions_share_controls_and_differ_only_in_mode(self):
        plans = [self.plan(condition) for condition in ("A", "B", "C")]
        self.assertEqual(experiment.check_isolation(plans, self.protocol),
                         {"plans": 3, "pairs": 1, "complete_pairs": 1})
        self.assertEqual([item["mode"] for item in plans], ["baseline", "partial", "complete"])
        self.assertEqual(len({item["attempt_id"] for item in plans}), 3)
        for item in plans:
            self.assertRegex(item["attempt_id"], runner.SAFE_ATTEMPT)
        self.assertEqual(len({item["math_policy_sha256"] for item in plans}), 1)
        self.assertEqual(len({item["amkl_settings_sha256"] for item in plans}), 3)
        self.assertEqual(plans[0]["chain_sources"], [])
        self.assertNotEqual(plans[0]["seed"], plans[0]["jury_order_seed"])
        settings = json.loads((self.out / sorted(p.name for p in self.out.iterdir())[2] / "amkl.json").read_text())
        self.assertEqual(settings["targets"][0]["claim"], "$source")
        self.assertNotIn("transfer", settings)

    def test_chains_import_only_earlier_attempts_of_the_same_condition_and_seed(self):
        source = experiment.attempt_id(self.protocol, "C", "P02", 101)
        seed = {"attempt": source, "run": "run-x", "cycle": 1,
                "event_tip_sha256": "b" * 64, "root": "c" * 64}
        accepted = self.plan("C", transfer=seed)
        self.assertEqual(accepted["transfer"]["attempt"], source)
        for condition, problem, seed_value, origin in (
            ("A", "P03", 101, experiment.attempt_id(self.protocol, "A", "P02", 101)),
            ("B", "P03", 101, source),
            ("C", "P03", 102, source),
            ("C", "P01", 101, source),
        ):
            with self.subTest(condition=condition, problem=problem, seed=seed_value):
                with self.assertRaises(ExperimentError):
                    self.plan(condition, problem=problem, seed=seed_value,
                              transfer=dict(seed, attempt=origin))

    def test_reviewer_must_be_an_identified_human_and_cells_are_declared(self):
        for reviewer in ("model:any", "W22", "juror-math", "human:"):
            with self.subTest(reviewer=reviewer), self.assertRaises(ExperimentError):
                self.plan("A", reviewer=reviewer)
        with self.assertRaises(ExperimentError):
            self.plan("A", seed=999)
        with self.assertRaises(Exception):
            self.plan("A", problem="P99")

    def test_isolation_rejects_changed_controls_identities_and_inputs(self):
        plans = [self.plan(condition) for condition in ("A", "B", "C")]
        for mutate in (
            lambda p: p["controlled"].__setitem__("lean_timeout_seconds", 90),
            lambda p: p.__setitem__("attempt_id", "attempt-" + "0" * 8 + "-0000-0000-0000-" + "0" * 12),
            lambda p: p.__setitem__("mode", "complete"),
            lambda p: p.__setitem__("math_policy_sha256", "d" * 64),
            lambda p: p.__setitem__("transfer", {"attempt": plans[2]["attempt_id"]}),
        ):
            changed = copy.deepcopy(plans)
            mutate(changed[1])
            with self.assertRaises(ExperimentError):
                experiment.check_isolation(changed, self.protocol)
        baseline = copy.deepcopy(plans)
        baseline[0]["transfer"] = {"attempt": experiment.attempt_id(self.protocol, "A", "P02", 101)}
        with self.assertRaisesRegex(ExperimentError, "baseline"):
            experiment.check_isolation(baseline, self.protocol)

    def test_protocol_is_bound_to_the_frozen_corpus(self):
        changed = json.loads(experiment.PROTOCOL.read_text())
        changed["corpus"]["manifest_sha256"] = "0" * 64
        path = self.out / "protocol.json"
        path.write_text(json.dumps(changed))
        with self.assertRaisesRegex(ExperimentError, "corpus manifest"):
            experiment.load_protocol(path)

    def test_manuscript_and_policy_carry_no_reference_proof(self):
        self.plan("C", problem="P09")
        directory = next(self.out.iterdir())
        reserved = json.loads((ROOT / "experiments/amkl-corpus-v1/reserved/reference-solutions.json").read_text())
        terms = [item["term"] for solution in reserved["solutions"] for route in solution["routes"]
                 for item in route["declarations"]]
        for name in ("paper.tex", "amkl.json", "math-policy.json", "plan.json"):
            text = (directory / name).read_text(encoding="utf-8")
            for term in terms:
                self.assertNotIn(term, text)

    @unittest.skipUnless(shutil.which("pdflatex"), "pdflatex is unavailable")
    def test_compiled_manuscript_is_staged_by_the_real_prepare_command(self):
        produced = experiment.plan(self.protocol, condition="B", problem_id="P10", seed=101,
                                   reviewer=REVIEWER, lean_toolchain=LEAN, out=self.out / "cell")
        again = experiment.plan(self.protocol, condition="B", problem_id="P10", seed=101,
                                reviewer=REVIEWER, lean_toolchain=LEAN, out=self.out / "cell-again")
        self.assertEqual(produced["manuscript_files"], again["manuscript_files"])
        project = self.out / "project"
        project.mkdir()
        shutil.copytree(ROOT / "config", project / "config")
        shutil.copytree(ROOT / "prompts", project / "prompts")
        (project / "control").mkdir()
        with patch.object(runner, "ROOT", project), \
                patch.object(runner.RunSettings, "verifier", lambda self: None):
            prepared = runner.prepare(
                _legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                attempt_id=produced["attempt_id"], amkl_config=self.out / "cell/amkl.json",
                amkl_cycles=2, math_policy=self.out / "cell/math-policy.json",
                source_dir=self.out / "cell/source",
            )
        attempt = project / "runtime/local-full-cycle" / produced["attempt_id"]
        self.assertEqual(prepared["source"]["sha256"], produced["manuscript_files"]["artigo.pdf"])
        self.assertEqual(prepared["source_zip"]["sha256"], produced["manuscript_files"]["source.zip"])
        self.assertEqual(prepared["math_evidence_policy_sha256"], produced["math_policy_sha256"])
        self.assertEqual(json.loads((attempt / "config/amkl.json").read_text())["mode"], "partial")
        self.assertFalse((project / "input").exists())


class ExperimentMetricsTests(unittest.TestCase):
    def setUp(self):
        self.protocol = experiment.load_protocol()

    def plan_doc(self, condition, problem, seed=101):
        statement = experiment.amkl_corpus.producer_view(problem)["lean_statement"]
        return {"attempt_id": experiment.attempt_id(self.protocol, condition, problem, seed),
                "condition": condition, "problem": problem, "seed": seed,
                "position": self.protocol["corpus"]["problem_order"].index(problem),
                "statement_sha256": experiment.sha256(statement.encode("utf-8")), "_statement": statement}

    def row(self, condition, problem, status, **kwargs):
        plan = self.plan_doc(condition, problem)
        value = audit(plan["_statement"], **kwargs) if kwargs else None
        return experiment.row_from_audit(plan, status, value,
                                         ledger_usage={"calls": 4, "input_tokens": 50, "output_tokens": 5}
                                         if value is None else None)

    def test_rows_count_certification_reuse_and_original_units(self):
        certified = self.row("C", "P10", "promoted", certified=True, calls=9, dependencies=["lemma-x"], cost=12)
        self.assertTrue(certified["certified"])
        self.assertTrue(certified["reused_library_lemma"])
        self.assertEqual(certified["usage"]["inference_calls"], 9)
        self.assertEqual(certified["usage"]["lean_verification_ms"], 20)
        self.assertEqual(certified["cost_microunits_by_currency"], {"USD": 12})
        other = self.plan_doc("C", "P09")
        wrong = experiment.row_from_audit(other, "promoted", audit("∀ (n : Nat), n = n", certified=True, calls=1))
        self.assertFalse(wrong["certified"])
        interrupted = self.row("C", "P11", "interrupted")
        self.assertFalse(interrupted["audited"])
        self.assertEqual(interrupted["usage"]["inference_calls"], 4)
        with self.assertRaises(ExperimentError):
            experiment.row_from_audit(other, "finished", None)

    def test_summary_includes_every_attempt_and_pairs_contrasts(self):
        rows = [
            self.row("A", "P09", "gates_failed", certified=False, calls=9),
            self.row("A", "P10", "interrupted"),
            self.row("B", "P09", "promoted", certified=True, calls=9),
            self.row("B", "P10", "rejected", certified=True, calls=7, dependencies=["g"]),
            self.row("C", "P09", "promoted", certified=True, calls=8),
            self.row("C", "P10", "promoted", certified=True, calls=6, dependencies=["g"]),
            self.row("C", "P11", "gates_failed", certified=False, calls=5),
        ]
        summary = experiment.summarize(rows)
        a, b, c = (summary["conditions"][key] for key in "ABC")
        self.assertEqual(a["certified_rate"], {"numerator": 0, "denominator": 2, "value": 0.0})
        self.assertEqual(a["status_counts"]["interrupted"], 1)
        self.assertEqual(a["unaudited_attempts"], 1)
        self.assertEqual(b["certified_rate"]["value"], 1.0)
        self.assertEqual(c["certified_rate"], {"numerator": 2, "denominator": 3, "value": 2 / 3})
        self.assertEqual(c["usage_totals"]["inference_calls"], 19)
        self.assertEqual(c["usage_per_certified_objective"]["inference_calls"]["value"], 9.5)
        self.assertEqual(c["certified_with_library_reuse"]["numerator"], 1)
        self.assertEqual(c["amortization"][-1]["usage_so_far"]["inference_calls"], 19)
        self.assertEqual(summary["contrasts"]["C-A"]["pairs"], 2)
        self.assertEqual(summary["contrasts"]["C-A"]["certified_difference"]["numerator"], 2)
        self.assertEqual(summary["contrasts"]["C-B"]["usage_difference_totals"]["inference_calls"], -2)
        self.assertEqual(summary["contrasts"]["B-A"]["pairs"], 2)
        with self.assertRaisesRegex(ExperimentError, "counted twice"):
            experiment.summarize(rows + [rows[0]])


if __name__ == "__main__":
    unittest.main()
