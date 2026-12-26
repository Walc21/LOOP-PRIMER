"""ADR-070: full operational rehearsal on a fictional, independent problem.

Simulated model answers travel the real path: ingestion, compiled prompts, structural
validation, cross-field provenance, formal extraction, Lean certification, independent
reviewers, library admission (disposable project), candidate synthesis, LaTeX, render,
PDF validation and gate evaluation.  The producer is simulated from the compiled prompt
alone: it may only use identifiers and the target statement the prompt itself carries.
Nothing here touches the real experimental library."""
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import socket
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from article_loop.amkl.evidence import EXTRACT_PREFIX, LINKED_FIELDS
from article_loop.amkl.operational import RunSettings, library_id, read_publication
from article_loop.amkl.library import Library
from article_loop.amkl.verification import canonical
from article_loop.blackboard import Blackboard
from article_loop.delivery import verify_delivery
from article_loop.inference import InferenceResult
from control.m13_fixture import remove_fixture
from control.test_m131_routed_evaluation import JudgmentBackend
from scripts import amkl_corpus, amkl_experiment as experiment, local_loopback_full_cycle as runner

PROOF = {"name": "AMKL.UnitSquare",
         "proof": "fun n => by\n  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_one, Nat.one_mul, Nat.two_mul]\n  omega"}


def _brief(prompt):
    return prompt.split("# Scientific brief (deterministic; contains no results)", 1)[1]


def _prompt_facts(prompt):
    """Only what the compiled prompt states: claim ids, reusable locators, target statement."""
    brief = _brief(prompt)
    claims = re.findall(r"^- (clm-[0-9a-f]+)$", brief, re.M)
    form = re.search(r"reusable locator form `([a-z]+):<identifier>`", brief)
    locators = [f"{form.group(1)}:{claim}" for claim in claims] if form else []
    target = re.search(r"Approved formal specification \(Lean\):\n(.+?)(?:\nOnly a Lean|\n\n#|\Z)", brief, re.S)
    return claims, locators, target.group(1) if target else None


@unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN") and shutil.which("pdflatex"),
                     "requires local Lean 4.28.0 and pdflatex")
class OperationalRehearsal(unittest.TestCase):
    edits = False  # editorial roles propose a file operation (outside the reviewed source tree)
    mismatch = False  # the active producer also submits a proof outside its evidence
    verdicts = {}  # ADR-075: reviewer -> "approve" (default), "reject", "abstain" or "missing"
    target_shape = "registered"

    def rehearse(self, *, complete_expected=True):
        temp = TemporaryDirectory(prefix="adr070-rehearsal-")
        self.addCleanup(temp.cleanup)
        project = Path(temp.name) / "project"
        project.mkdir()
        for folder in ("config", "prompts"):
            shutil.copytree(experiment.ROOT / folder, project / folder)
        (project / "control").mkdir()
        no_network = patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        no_network.start()
        self.addCleanup(no_network.stop)
        protocol = experiment.load_protocol()
        lean = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        out = Path(temp.name) / "plan"
        planned = experiment.plan(protocol, condition="C", problem_id="P01", seed=102,
                                  reviewer="human:fixture", lean_toolchain=lean, out=out)
        if self.target_shape != "registered":
            # The early gate applies to standalone attempts, outside the study protocol.
            settings_path = out / "amkl.json"
            settings = json.loads(settings_path.read_bytes())
            del settings["experiment"]
            settings_path.write_bytes(canonical(settings))
        attempt = project / runner.RUNTIME_RELATIVE / planned["attempt_id"]
        self.addCleanup(lambda: attempt.exists() and remove_fixture(attempt))
        jury = JudgmentBackend()
        jury.mutate = lambda payload: payload.update(correctness_math_pass=[True, False]) \
            if "correctness_math_pass" in payload else None
        prompts, answers, seen = {}, [], {}

        def complete(request, target):
            if request.actor_kind == "evaluator":
                return jury.complete(request, target)
            role = request.role_id
            prompts.setdefault(role, request.prompt)
            claims, locators, statement = _prompt_facts(request.prompt)
            context = request.prompt.split("# Materialized authorized context\n", 1)[1]
            context = json.loads(context.split("\n\n# Routed model output contract", 1)[0])
            # Several items share this prefix and their order follows content hashes.
            views = [json.loads(item["text"]) for item in context["items"]
                     if item["locator"].startswith("readonly:amkl:") and item["text"].startswith("{")]
            formal = next((view for view in views if "extracts" in view), views[0] if views else {})
            claim = claims[0] if claims else Blackboard(attempt).claims(request.run_id).popitem()[0]
            evidence, proofs = ["page:1"], []
            if role == "W31":
                self.assertTrue(claims and locators and statement, "prompt lacks reusable identifiers")
                evidence = [locators[0]]
                proofs = [{"claim": claims[0], "locator": locators[0], "name": PROOF["name"],
                           "statement": statement, "proof": PROOF["proof"], "dependencies": []}]
                if self.target_shape == "partial":
                    proofs[0].update(name="AMKL.Auxiliary", statement="True", proof="True.intro")
                elif self.target_shape == "equivalent":
                    proofs[0]["statement"] = f"({statement})"
                if self.mismatch:
                    proofs.append({"claim": claims[0], "locator": "texto livre fora das evidencias",
                                   "name": "AMKL.Mismatch", "statement": "True", "proof": "True.intro",
                                   "dependencies": []})
            if role in {"W21", "W22"}:
                seen.setdefault(role, formal)
                self.assertIn("# Scope decisions", request.prompt)
            payload = {
                "scope": [f"role:{role}"], "evidence_locators": evidence,
                "patch_or_operations": ({"kind": "operations", "operations": [
                    {"op": "add", "target": f"evidence/{role.lower()}.txt", "value": "Reviewed."}]} if self.edits and role in {"W31", "W32"}
                    else {"kind": "no_op", "justification": "No change to the manuscript is proposed."}),
                "affected_claims": [claim] if role in {"W21", "W22", "W31", "W32"} else [],
                "dependencies": [], "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else [],
            }
            if role in {"W31", "W32", "W33"}:
                payload["lean_proofs"] = proofs
            verdict = self.verdicts.get(role, "approve")
            if role in {"W21", "W22"} and verdict != "missing":
                payload["scope_reviews"] = {item["id"]: {"verdict": verdict, "reason": "fixture"}
                                            for item in formal["extracts"]}
            answers.append((role, payload))
            return InferenceResult(canonical(payload).decode(), 10, 5, 0, True,
                                   wall_time_seconds=0, finish_reason="stop")

        deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        with ExitStack() as stack:
            stack.enter_context(patch.object(runner, "ROOT", project))
            stack.enter_context(patch.object(runner, "_loopback_models",
                                             return_value=["producer-local", "juror-local", "producer-local:32k", "juror-local:32k"]))
            stack.enter_context(patch.object(runner.LocalOpenAICompatibleBackend, "complete",
                                             side_effect=complete))
            runner.prepare(_legacy_pdf=True, attempt_id=attempt.name, amkl_config=out / "amkl.json", amkl_cycles=2,
                           math_policy=out / "math-policy.json", source_dir=out / "source",
                           producer_model="producer-local", juror_model="juror-local",
                           producer_context_32k="producer-local:32k", juror_context_32k="juror-local:32k")
            outcome = runner.run(attempt.name, human_authorized=True, deadline=deadline)
        failures = []
        if "gate_report_locator" in outcome:
            report = json.loads((attempt / outcome["gate_report_locator"]).read_bytes())
            failures = [(item["gate_id"], item["output"]) for item in report["gates"] if not item["passed"]]
        trace = {"seen": {r: {"extracts": [e.get("name") for e in v["extracts"]], "ineligible": v["ineligible_extracts"]}
                          for r, v in seen.items()},
                 "answers": [(r, p.get("lean_proofs"), p["affected_claims"], p["evidence_locators"][:2]) for r, p in answers]}
        if complete_expected:
            self.assertEqual(outcome["status"], "complete", (outcome.get("cause"), failures, trace))
        return attempt, outcome, prompts, answers, seen

    def test_full_path_is_reachable_and_admits_a_lemma_in_a_disposable_library(self):
        attempt, outcome, prompts, answers, seen = self.rehearse()
        run = outcome["run_id"]
        # Every dispatched role got the brief, and only the assigned producer was dispatched.
        self.assertTrue(all("# Scientific brief" in text for text in prompts.values()))
        self.assertEqual({"W31", "W32", "W33"} & prompts.keys(), {"W31"})
        self.assertIn("Assigned target: your principal objective", prompts["W31"])
        self.assertIn("if one route stalls, try a different", prompts["W31"])
        self.assertIn("a checkable next step", prompts["W31"])
        for field, target in LINKED_FIELDS:
            self.assertIn(f"`{field}` exactly equal to one element of `{target}`", prompts["W31"])
        self.assertIn("hard limit in characters", prompts["W31"])
        self.assertTrue(all("Certification binding" in text for text in prompts.values()))
        # structural validity and provenance of every simulated answer
        for role, payload in answers:
            for proof in payload.get("lean_proofs", ()):
                for field, target in LINKED_FIELDS:
                    self.assertIn(proof[field], payload[target])
        # the gates: technical (latex, render, pdf) and mathematical all passed
        reports = sorted((attempt / "state/gates").glob("*/*.json"))
        self.assertTrue(reports)
        for path in reports:
            passed = {item["gate_id"]: item["passed"] for item in json.loads(path.read_bytes())["gates"]}
            for gate in ("latex_compile_safe", "render", "pdf_valid", "correctness_math"):
                self.assertTrue(passed[gate], gate)
            self.assertTrue(all(passed.values()))
        # reviewers were activated after the producers and saw the eligible extract
        self.assertEqual({role for role in seen}, {"W21", "W22"})
        self.assertEqual(len(seen["W21"]["extracts"]), 1)
        self.assertEqual(seen["W21"]["ineligible_extracts"], [])
        for view in seen.values():
            extract, = view["extracts"]
            self.assertEqual(set(extract), {"id", "role", "claim", "locator", "name", "statement"})
            self.assertEqual(extract["name"], PROOF["name"])
        # the lemma was admitted to the disposable library
        publication = read_publication(attempt, run, 0)
        self.assertEqual(len(publication["admitted"]), 1)
        settings = RunSettings.from_project(attempt)
        library = Library(attempt, library_id(run, settings), settings.verifier())
        self.assertEqual({e["core"]["name"] for e in library.active_view().lemmas.values()}, {PROOF["name"]})
        self.assertEqual(verify_delivery(attempt, run, cycle_id=1)["cycle_id"], 1)

    def test_partial_submission_stops_before_scope_review_and_preserves_proposal(self):
        self.target_shape = "partial"
        attempt, outcome, _, answers, _ = self.rehearse(complete_expected=False)
        self.assertEqual(outcome["stage"], "AMKLTargetSubmissionMissing")
        self.assertFalse(outcome["recoverable"])
        self.assertTrue(answers)
        self.assertTrue({role for role, _ in answers} <= {"W31", "W32", "W33"})
        root = attempt / "state/formal" / outcome["run_id"] / "cycles/c0000"
        checks = json.loads((root / "target-submissions.json").read_bytes())["targets"]
        self.assertEqual([(item["worker"], item["extract_sha256"]) for item in checks], [("W31", None)])
        proposal = attempt / "workspaces" / outcome["run_id"] / "cycle-0000/W31/agent-proposal.json"
        self.assertEqual(json.loads(proposal.read_bytes())["lean_proofs"][0]["name"], "AMKL.Auxiliary")
        self.assertFalse((root / "publication.json").exists())

    def test_equivalent_statement_is_checked_by_lean_and_reaches_scope_review(self):
        self.target_shape = "equivalent"
        attempt, outcome, _, _, seen = self.rehearse()
        root = attempt / "state/formal" / outcome["run_id"] / "cycles/c0000"
        checks = json.loads((root / "target-submissions.json").read_bytes())["targets"]
        self.assertIsNotNone(checks[0]["extract_sha256"])
        self.assertEqual({role for role in seen}, {"W21", "W22"})

    def test_mismatched_locator_is_ineligible_not_corrected_and_does_not_stop_the_run(self):
        self.mismatch = True
        attempt, outcome, prompts, answers, seen = self.rehearse()
        reasons = [item["reason"] for item in seen["W21"]["ineligible_extracts"]]
        self.assertEqual(reasons, ["formal extract falls outside proposal evidence"])
        self.assertEqual(len(seen["W21"]["extracts"]), 1)  # W31's valid extract still reaches review
        self.assertEqual(len(read_publication(attempt, outcome["run_id"], 0)["admitted"]), 1)

    def refused(self, role, verdict):
        self.verdicts = {role: verdict}
        attempt, outcome, *_ = self.rehearse(complete_expected=False)
        publication = read_publication(attempt, outcome["run_id"], 0)
        self.assertEqual(publication["admitted"], [])
        self.assertNotEqual(outcome["status"], "complete")
        return publication

    def test_a_rejection_blocks_admission(self):
        self.refused("W22", "reject")

    def test_an_abstention_leaves_the_extract_unreviewed(self):
        self.assertEqual(len(self.refused("W21", "abstain")["unreviewed"]), 1)

    def test_a_missing_decision_is_refused_and_admits_nothing(self):
        self.refused("W21", "missing")

    def test_edits_outside_the_reviewed_tree_keep_correctness_math_fail_closed(self):
        self.edits = True
        with self.assertRaises(AssertionError) as raised:
            self.rehearse()
        self.assertIn("correctness_math", str(raised.exception))
        self.assertIn("gates_failed", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
