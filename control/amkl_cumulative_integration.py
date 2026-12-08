"""Phase 2 through experiment planning, the local runner and M13, with real Lean."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from article_loop.amkl.evidence import EXTRACT_PREFIX, SCOPE_PREFIX
from article_loop.amkl.library import Library
from article_loop.amkl.operational import RunSettings, cycle_binding, library_id, read_publication
from article_loop.amkl.transfer import TransferSeed
from article_loop.amkl.verification import LeanVerifier, canonical
from article_loop.blackboard import Blackboard
from article_loop.delivery import DeliveryError, verify_delivery
from article_loop.inference import InferenceResult
from article_loop.store import IntegrityError
from article_loop.synthesis import tree_hash
from control.m13_fixture import inventory, remove_fixture
from control.test_m131_routed_evaluation import JudgmentBackend
from scripts import amkl_corpus, amkl_experiment as experiment, local_loopback_full_cycle as runner


_PROOFS = {
    "P01": ("AMKL.UnitSquare",
            "fun n => by\n  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_one, Nat.one_mul, Nat.two_mul]\n  omega"),
    "P02": ("AMKL.Square",
            "fun a b => by\n  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_comm b a, Nat.two_mul]\n  omega"),
    "P03": ("AMKL.DoubleSquare", ""),
}


@unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN") and shutil.which("pdflatex"),
                     "requires local Lean 4.28.0 and pdflatex")
class CumulativeExperiment(unittest.TestCase):
    def test_three_problem_chain_and_active_producer_contrast(self):
        temp = TemporaryDirectory(prefix="amkl-phase-02-")
        self.addCleanup(temp.cleanup)
        project = Path(temp.name) / "project"
        project.mkdir()
        for folder in ("config", "prompts"):
            shutil.copytree(experiment.ROOT / folder, project / folder)
        (project / "control").mkdir()
        protocol = experiment.load_protocol()
        sampling_seed = 102
        lean = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        jury = JudgmentBackend()
        jury.mutate = lambda payload: payload.update(correctness_math_pass=[True, False]) \
            if "correctness_math_pass" in payload else None

        def run_cell(condition, problem, transfer=None):
            out = Path(temp.name) / (condition + problem)
            planned = experiment.plan(protocol, condition=condition, problem_id=problem, seed=sampling_seed,
                                      reviewer="human:fixture", lean_toolchain=lean, out=out,
                                      transfer=transfer)
            attempt = project / runner.RUNTIME_RELATIVE / planned["attempt_id"]
            self.addCleanup(remove_fixture, attempt)
            seen = {}
            # The fixture reviews the exact two source trees produced by its
            # editorial operations before prepare freezes the math policy.
            policy_path = out / "math-policy.json"
            policy = json.loads(policy_path.read_bytes())
            with TemporaryDirectory() as directory:
                reviewed = Path(directory)
                shutil.copyfile(out / "paper.tex", reviewed / "paper.tex")
                for roles in (("W21", "W22", "W31"), ("W11", "W41", "W51")):
                    for role in roles:
                        (reviewed / f"{role.lower()}.txt").write_text("Reviewed.", encoding="utf-8")
                    policy["formalizations"][0]["source_sha256"].append(tree_hash(reviewed))
            policy_path.write_bytes(canonical(policy))

            def complete(request, target):
                if request.actor_kind == "evaluator":
                    return jury.complete(request, target)
                role = request.role_id
                claim, = Blackboard(attempt).claims(request.run_id)
                context = request.prompt.split("# Materialized authorized context\n", 1)[1]
                context = json.loads(context.split("\n\n# Routed model output contract", 1)[0])
                formal = next((json.loads(item["text"]) for item in context["items"]
                               if item["locator"].startswith("readonly:amkl:")), {})
                evidence = ["page:1"]
                if role == "W31":
                    seen[request.cycle_id] = formal
                    name, proof = _PROOFS[problem]
                    statement = amkl_corpus.producer_view(problem)["lean_statement"]
                    candidate = {"name": name, "proof": proof, "statement": statement, "dependencies": []}
                    if formal["ready_reductions"]:
                        candidate = formal["ready_reductions"][0]["candidate"]
                    elif problem == "P03":
                        # A producer in B can use cross-problem knowledge on
                        # its own. It gets no scheduled proof composition.
                        square, = [item for item in formal["library_lemmas"]
                                   if item["name"] == "AMKL.Square"]
                        candidate.update(
                            dependencies=[square["id"]],
                            proof="fun n => Eq.trans (AMKL.Square n 2) (by\n  rw [Nat.mul_comm n 2, ← Nat.mul_assoc])",
                        )
                    evidence.append(EXTRACT_PREFIX + canonical(
                        {"claim": claim, "locator": "page:1", **candidate}
                    ).decode())
                    if problem == "P02" and request.cycle_id == 0:
                        evidence.extend(EXTRACT_PREFIX + canonical({
                            "claim": claim, "locator": "page:1", "name": "AMKL." + name,
                            "statement": statement, "proof": proof, "dependencies": dependencies,
                        }).decode() for name, statement, proof, dependencies in (
                            ("FalseTry", "False", "True.intro", []),
                            ("MissingTry", "True", "True.intro", ["a" * 64]),
                            ("OpenTry", "True", "True.intro", []),
                            ("Refutation", "¬ (1 = 0)", "by decide", []),
                        ))
                if role in {"W21", "W22"}:
                    evidence.extend(SCOPE_PREFIX + canonical({"extract": item["id"], "approved": True}).decode()
                                    for item in formal["extracts"] if item["name"] != "AMKL.OpenTry")
                payload = {
                    "scope": [f"role:{role}"], "evidence_locators": evidence,
                    "patch_or_operations": {"kind": "operations", "operations": [
                        {"op": "add", "target": f"latex-source/{role.lower()}.txt", "value": "Reviewed."}
                    ]},
                    "affected_claims": [claim] if role in {"W21", "W22", "W31"} else [],
                    "dependencies": [], "risk": {"level": "low", "factors": [],
                                                  "technical_effect_possible": False},
                    "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else [],
                }
                return InferenceResult(canonical(payload).decode(), 10, 5, 0, True,
                                       wall_time_seconds=0, finish_reason="stop")

            with patch.object(runner, "ROOT", project), patch.object(
                    runner, "_loopback_models", return_value=["producer-local", "juror-local"]), patch.object(
                    runner.LocalOpenAICompatibleBackend, "complete", side_effect=complete):
                runner.prepare(producer_model="producer-local", juror_model="juror-local",
                               attempt_id=attempt.name, amkl_config=out / "amkl.json",
                               amkl_cycles=2, math_policy=out / "math-policy.json", source_dir=out / "source")
                outcome = runner.run(attempt.name, human_authorized=True, deadline=deadline, synthetic_article=False)
            failures = []
            if "gate_report_locator" in outcome:
                report = json.loads((attempt / outcome["gate_report_locator"]).read_bytes())
                failures = [(item["gate_id"], item["output"]) for item in report["gates"] if not item["passed"]]
            self.assertEqual(outcome["status"], "complete", (condition, problem, outcome.get("cause"), failures))
            self.assertEqual(outcome["action"], "REJECT")
            run = outcome["run_id"]
            audit = outcome["audit"]
            with patch.object(LeanVerifier, "_execute", side_effect=AssertionError("M13 reran Lean")):
                seed = experiment.transfer_seed(attempt, run, 1)
            self.assertEqual(audit["cycle_id"], 1)
            print(f"{condition}/{problem} · 2 ciclos, REJECT, M13 {audit['status']}", flush=True)
            return attempt, run, audit, seed, seen

        c1 = run_cell("C", "P01")
        c1_before = inventory(c1[0])
        c2 = run_cell("C", "P02", c1[3])
        c2_before = inventory(c2[0])
        c3 = run_cell("C", "P03", c2[3])
        b1 = run_cell("B", "P01")
        b1_before = inventory(b1[0])
        b2 = run_cell("B", "P02", b1[3])
        b2_before = inventory(b2[0])
        b3 = run_cell("B", "P03", b2[3])
        self.assertEqual(inventory(c1[0]), c1_before)
        self.assertEqual(inventory(c2[0]), c2_before)
        self.assertEqual(inventory(b1[0]), b1_before)
        self.assertEqual(inventory(b2[0]), b2_before)

        _, _, c3_audit, _, c_views = c3
        c_plan = cycle_binding(c3[0], c3[1], 0)
        b_plan = cycle_binding(b3[0], b3[1], 0)
        for plan in (c_plan, b_plan):
            w31, = [item for item in plan["activation_map"]["roles"] if item["role_id"] == "W31"]
            self.assertEqual(w31["mode"], "RUN")
        choice, = c_plan["adaptive"]
        self.assertEqual(choice["reason"], "all_checked_premises_available")
        self.assertIn("AMKL.Square n 2", choice["applications"][0])
        self.assertEqual(b_plan["adaptive"], [])
        self.assertEqual(b3[4][0]["ready_reductions"], [])
        self.assertTrue(c_views[0]["ready_reductions"])
        periodic, = cycle_binding(c3[0], c3[1], 1)["adaptive"]
        self.assertEqual(periodic["reason"], "periodic_coverage")
        self.assertEqual(c_plan["input_root"], c2[3]["root"])
        self.assertEqual(cycle_binding(c2[0], c2[1], 0)["input_root"], c1[3]["root"])
        self.assertEqual(b_plan["input_root"], b2[3]["root"])
        self.assertEqual(cycle_binding(b2[0], b2[1], 0)["input_root"], b1[3]["root"])
        self.assertEqual({item["id"] for item in c_views[0]["library_lemmas"]},
                         {item["id"] for item in b3[4][0]["library_lemmas"]})
        b_routed = b3[2]["routed_inference"]
        c_routed = c3_audit["routed_inference"]
        for routed in (b_routed, c_routed):
            for cycle in routed["amkl_target_cycles"]:
                certificate, = cycle["targets"][0]["certificates"]
                self.assertEqual(certificate["dependencies"], choice["matching"])
        self.assertEqual(b_routed["calls"], c_routed["calls"])
        middle = RunSettings.from_project(c2[0])
        library = Library(c2[0], library_id(c2[1], middle), middle.verifier())
        self.assertEqual({entry["core"]["name"] for entry in library.active_view().lemmas.values()},
                         {"AMKL.UnitSquare", "AMKL.Square", "AMKL.Refutation"})
        notes = [library._get("investigations", key)
                 for key in read_publication(c2[0], c2[1], 0)["investigations"]]
        self.assertCountEqual([note["outcome"] for note in notes],
                              ["verified", "failed", "blocked", "open", "refuted"])
        self.assertTrue(c2[4][1]["investigation_history"])
        self.assertEqual({item["core"]["name"] for item in library.view(c1[3]["root"]).lemmas.values()},
                         {"AMKL.UnitSquare"})

        settings = RunSettings.from_project(c3[0])
        with self.assertRaisesRegex(IntegrityError, "incompatible"):
            TransferSeed.from_document(b2[3]).verified_library(c3[0], settings)
        with self.assertRaisesRegex(IntegrityError, "cell boundary"):
            settings.transfer.verified_library(c3[0], replace(settings, experiment=replace(
                settings.experiment, seed=101
            )))
        for field in ("root", "event_tip_sha256"):
            with self.subTest(field=field), self.assertRaisesRegex(IntegrityError, "original finalization"):
                TransferSeed.from_document({**c2[3], field: "0" * 64}).verified_library(c3[0], settings)
        formal = next((c1[0] / "state/formal" / c1[1] / "receipts").glob("*.json"))
        formal.write_bytes(b"{}")
        with self.assertRaises(DeliveryError):
            verify_delivery(c3[0], c3[1], cycle_id=1)
        print(f"P03 B × C · chamadas {b_routed['calls']} × {c_routed['calls']}, "
              f"operações Lean {b_routed['formal_verification']['operations']} × "
              f"{c_routed['formal_verification']['operations']}", flush=True)
