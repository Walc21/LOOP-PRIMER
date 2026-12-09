"""Targeted tests for the material census, with no connection to model servers."""
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import shutil
import socket
import tempfile
import unittest
from unittest.mock import patch

from control.test_amkl_experiment import experiment as exp, runner

import amkl_study as study_module
from amkl_study_inputs import StudyError, digest
from amkl_study_metrics import dependency_observation, summarize_census, usage_projection
from article_loop.amkl.evidence import EXTRACT_PREFIX, SCOPE_PREFIX
from article_loop.amkl.transfer import transfer_audit_scope
from article_loop.amkl.verification import Proof, canonical, identity
from article_loop.blackboard import Blackboard
from article_loop.delivery import DeliveryError, verify_delivery
from article_loop.inference import InferenceIntegrityError, InferenceResult, ModelRegistry
from article_loop.synthesis import tree_hash
from control.amkl_cumulative_integration import _PROOFS, install_simulated_transport
from control.m13_fixture import remove_fixture
from control.test_m131_routed_evaluation import JudgmentBackend
import yaml


class MetricTests(unittest.TestCase):
    def test_dependency_provenance_and_causal_unknown(self):
        report = dependency_observation(["same", "old"], ["same", "cycle", "old"],
                                        {"cycle", "old", "unused"}, {"old", "unused"})
        self.assertEqual(report, {"term_direct": ["old", "same"], "same_batch": ["same"],
                                  "earlier_cycle": ["cycle"], "earlier_problem": ["old"],
                                  "causal_contribution": None})

    def test_open_usage_and_real_zero_are_distinct(self):
        usage, observed, missing, _ = usage_projection(2, [], [], {
            "1": {"status": "UNCERTAIN"}, "2": {"status": "ADMITTED", "operation_kind": "lean"},
        }, None, started=True)
        self.assertIsNone(usage["input_tokens"])
        self.assertIsNone(observed["lean_inspection_ms"])
        self.assertEqual(missing["inference_calls"], 1)
        self.assertIsNone(usage["reactivation_ns"])
        empty, _, _, _ = usage_projection(2, [], [], {}, None, started=False)
        self.assertEqual(empty["input_tokens"], 0)
        self.assertEqual(empty["reactivation_ns"], 0)

    def test_elapsed_time_is_exclusive_and_reactivation_has_its_own_unit(self):
        from article_loop.amkl.timing import PhaseClock

        clock = iter([0, 10, 30, 70, 90, 100])
        timer = PhaseClock(clock.__next__, reactivation=True)
        with timer.phase("reactivation"):
            with timer.phase("verification"):
                pass
        phases = timer.finish_cycle()
        self.assertEqual(phases["reactivation"], 40)
        self.assertEqual(phases["verification"], 40)
        self.assertEqual(sum(phases.values()), 100)


@unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN") and shutil.which("pdflatex"),
                     "requires Lean 4.28 and pdflatex")
class MaterialStudyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="amkl-material-")
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / "repo"
        self.project.mkdir()
        for folder in ("config", "prompts", "scripts", ".prime/agent/skills/article-loop/src/article_loop"):
            shutil.copytree(exp.ROOT / folder, self.project / folder,
                            ignore=shutil.ignore_patterns("__pycache__"))
        self.out = self.base / "study"
        self.attempts = self.project / runner.RUNTIME_RELATIVE
        self.addCleanup(remove_fixture, self.attempts)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(runner, "ROOT", self.project))
        self.stack.enter_context(patch.object(socket.socket, "connect", side_effect=AssertionError("no network")))
        self.stack.enter_context(transfer_audit_scope())
        self.lean = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        self.selection = yaml.safe_load((exp.ROOT / "docs/examples/amkl-inference-local.yaml").read_bytes())
        self.model_store = self.base / "models"
        (self.model_store / "manifests").mkdir(parents=True)
        (self.model_store / "blobs").mkdir()

        def blob(data):
            sha = exp.sha256(data)
            (self.model_store / "blobs" / f"sha256-{sha}").write_bytes(data)
            return {"digest": f"sha256:{sha}", "size": len(data)}

        manifests = {}
        common = blob(b"simulated model config")
        for name, target in self.selection["targets"].items():
            manifests[name] = f"manifests/{name}"
            payload = exp.canonical({"config": common, "layers": [blob(name.encode())]})
            (self.model_store / manifests[name]).write_bytes(payload)
            target["local_digest"] = exp.sha256(payload)
        protocol = study_module.protocol_for("reduced", "fixture", [102])
        fidelity = {}
        for pid in ("P01", "P02"):
            with tempfile.TemporaryDirectory() as folder:
                source = Path(folder)
                (source / "paper.tex").write_text(exp.manuscript(exp.amkl_corpus.producer_view(pid)), encoding="utf-8")
                fidelity[pid] = []
                for roles in (("W21", "W22", "W31"), ("W11", "W41", "W51")):
                    for role in roles:
                        (source / f"{role.lower()}.txt").write_text("Reviewed.", encoding="utf-8")
                    digest_value = tree_hash(source)
                    fidelity[pid].append(digest_value)
        registration = study_module.register(self.out, study_id="fixture", tier="reduced", seeds=[102],
                                               inference=self.selection, reviewer="human:fixture",
                                               lean=self.lean, fidelity_sources=fidelity,
                                               model_store=self.model_store, model_manifests=manifests)
        self.assertEqual(registration["cells"], len(study_module.cells(protocol)))
        self.seal = registration["registration_sha256"]
        self.s = self.reopen()

    def reopen(self):
        return study_module.Study(self.out, self.seal, self.attempts)

    def prep(self, condition, problem="P01"):
        prepared = self.s.prepare((condition, problem, 102))
        return self.attempts / prepared["attempt_id"], prepared["plan_sha256"]

    def test_reopens_actual_files_and_rejects_self_consistent_tampering(self):
        prepared = [self.prep(arm)[0] for arm in "ABC"]
        rows = self.s.collect()
        self.assertEqual(sum(row["materially_checked"] for row in rows), 3)
        result = summarize_census(rows, self.s.cells)
        self.assertEqual((result["cells"], result["flows"]), (15, 1))
        self.assertEqual(set(result["contrasts"]), {"B-A", "C-B", "C-A"})
        self.assertEqual(result["contrasts"]["B-A"]["flows"][0]["planned_pairs"], 5)
        with self.assertRaisesRegex(StudyError, "census"):
            summarize_census(rows[1:], self.s.cells)
        attempt = prepared[-1]
        for path in ("input/inbox/artigo.pdf", "input/inbox/source.zip", "config/amkl.json",
                     "config/gates.yaml", "config/budgets.yaml", "prompts/immutable/W31.md"):
            with self.subTest(path):
                changed = attempt / path
                previous = changed.read_bytes()
                plan_file = attempt / "run-plan.json"
                original_plan = plan_file.read_bytes()
                changed.write_bytes(previous + b" ")
                edited = json.loads(original_plan)
                edited["experiment"]["inputs"][path] = digest(changed)
                if path == "config/budgets.yaml":
                    edited["config_sha256"] = digest(changed)
                plan_file.write_bytes(runner._canonical(edited) + b"\n")
                with self.assertRaisesRegex(StudyError, "files differ"):
                    self.s.collect()
                changed.write_bytes(previous)
                plan_file.write_bytes(original_plan)
        plan_file = attempt / "run-plan.json"
        original = plan_file.read_bytes()
        for field, key, value in (("models", "producer", "forged:model"), ("limits", "max_calls", 45)):
            edited = json.loads(original)
            edited[field][key] = value
            plan_file.write_bytes(runner._canonical(edited) + b"\n")
            with self.assertRaisesRegex(StudyError, "controls differ"):
                self.s.collect()
            plan_file.write_bytes(original)
        settings_path = attempt / "config/amkl.json"
        original_settings = settings_path.read_bytes()
        for kind in ("seed", "cross-arm transfer"):
            with self.subTest(kind):
                document = json.loads(original_settings)
                if kind == "seed":
                    document["experiment"]["seed"] = 103
                else:
                    document["transfer"] = {"attempt": prepared[0].name, "run": "foreign", "cycle": 1,
                                            "event_tip_sha256": "a" * 64, "root": "b" * 64}
                settings_path.write_bytes(runner._canonical(document) + b"\n")
                altered_plan = json.loads(original)
                altered_plan["experiment"]["inputs"]["config/amkl.json"] = digest(settings_path)
                altered_plan["amkl_policy_sha256"] = identity(document)
                plan_file.write_bytes(runner._canonical(altered_plan) + b"\n")
                with self.assertRaisesRegex(StudyError, "files differ"):
                    self.s.collect()
                settings_path.write_bytes(original_settings)
                plan_file.write_bytes(original)
        with self.assertRaisesRegex(StudyError, "predecessor"):
            self.s.prepare(("C", "P02", 102))
        (attempt / "state/contamination").mkdir()
        with self.assertRaisesRegex(StudyError, "pre-existing"):
            self.s.collect()
        (attempt / "state/contamination").rmdir()
        model_blob = next((self.model_store / "blobs").iterdir())
        original_blob = model_blob.read_bytes()
        model_blob.write_bytes(b"z" * len(original_blob))
        with self.assertRaisesRegex(StudyError, "model blob digest"):
            self.reopen()
        model_blob.write_bytes(original_blob)
        public = self.out / "sources/P01/artigo.pdf"
        public.write_bytes(public.read_bytes() + b" ")
        with self.assertRaisesRegex(StudyError, "sources changed"):
            self.reopen()

    def run_fixture(self, attempt, plan_hash, problem, *, interrupted=False, standalone=False):
        jury = JudgmentBackend()
        jury.mutate = lambda payload: payload.update(correctness_math_pass=[True, False]) \
            if "correctness_math_pass" in payload else None

        def reply(request, target):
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
                name, proof = _PROOFS[problem]
                statement = exp.amkl_corpus.producer_view(problem)["lean_statement"]
                dependencies = []
                if problem == "P02":
                    prior, = [item["id"] for item in formal["library_lemmas"] if item["name"] == "AMKL.UnitSquare"]
                    aux = Proof("AMKL.SameBatch", "True", "True.intro")
                    batch = identity(aux.core(formal["environment"], ()))
                    evidence.append(EXTRACT_PREFIX + canonical({"claim": claim, "locator": "page:1",
                        "name": aux.name, "proof": aux.term, "statement": aux.statement, "dependencies": []}).decode())
                    dependencies = sorted([prior, batch])
                    proof = proof.replace("fun a b => by", "fun a b =>\n  let unused := AMKL.UnitSquare\n"
                                          "  let unusedSame := AMKL.SameBatch\n  by")
                    proof = proof.replace("\n  simp", "\n    simp").replace("\n  omega", "\n    omega")
                evidence.append(EXTRACT_PREFIX + canonical({"claim": claim, "locator": "page:1",
                    "name": name, "proof": proof, "statement": statement, "dependencies": dependencies}).decode())
            if role in {"W21", "W22"}:
                evidence.extend(SCOPE_PREFIX + canonical({"extract": item["id"], "approved": True}).decode()
                                for item in formal["extracts"])
            body = {"scope": [f"role:{role}"], "evidence_locators": evidence,
                    "patch_or_operations": {"kind": "operations", "operations": [
                        {"op": "add", "target": f"latex-source/{role.lower()}.txt", "value": "Reviewed."}]},
                    "affected_claims": [claim] if role in {"W21", "W22", "W31"} else [],
                    "dependencies": [], "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
                    "confidence": 1, "requested_validations": ["correctness_math"] if role == "W22" else []}
            if role in {"W31", "W32", "W33"}:
                body["lean_proofs"] = []
            return InferenceResult(canonical(body).decode(), 10, 5, 0, True,
                                   wall_time_seconds=0, finish_reason="stop")

        registry = ModelRegistry.from_project(attempt)
        sent = []
        with ExitStack() as stack:
            catalog = {"models": [{"model": target.model, "digest": target.serving.local_digest}
                                  for target in registry.targets.values()]}
            stack.enter_context(patch.object(runner, "_ollama_catalog", return_value=catalog))
            install_simulated_transport(stack, registry, reply, sent)
            args = {"human_authorized": True, "deadline": (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat(),
                    "approved_plan_sha256": plan_hash}
            if registry.generation and "openrouter_max_cost_microunits" in registry.generation:
                args["deadline"] = (datetime.now(timezone.utc) + timedelta(hours=8)).isoformat()
            if not standalone:
                args.update(experiment_directory=self.out, registration_sha256=self.seal)
            if interrupted:
                create = runner.InferenceRuntime

                def stop(stage):
                    if stage == "after_output":
                        raise KeyboardInterrupt()

                with patch.object(runner, "InferenceRuntime",
                                  side_effect=lambda *args, **kwargs: create(*args, **kwargs, fault=stop)):
                    with self.assertRaises(KeyboardInterrupt):
                        runner.run(attempt.name, **args)
                self.assertEqual(len(sent), 1)
                return None
            return runner.run(attempt.name, **args)

    def test_local_raw_response_custody_is_verified_by_m13(self):
        settings, math = self.s.documents(("B", "P01", 102))
        settings.pop("experiment")
        inputs = self.base / "pilot-inputs"
        inputs.mkdir()
        for name, document in (("amkl.json", settings), ("math.json", math), ("local.json", self.selection)):
            (inputs / name).write_bytes(canonical(document))
        plan = runner.prepare(amkl_config=inputs / "amkl.json", math_policy=inputs / "math.json",
                              inference_config=inputs / "local.json", source_dir=self.out / "sources/P01",
                              capture_raw_responses=True)
        self.assertTrue(plan["capture_raw_responses"])
        attempt = self.attempts / plan["attempt_id"]
        preflight = runner.preflight(attempt.name)
        self.assertTrue(preflight["configuration_ready"])
        self.assertFalse(preflight["local_digests_checked"])
        outcome = self.run_fixture(attempt, plan["plan_sha256"], "P01", standalone=True)
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        audit = verify_delivery(attempt, outcome["run_id"])
        captures = sorted((attempt / "state/inference" / outcome["run_id"] / "raw-responses").glob("*.body.json"))
        self.assertEqual(len(captures), audit["routed_inference"]["calls"])
        self.assertGreater(len(captures), 7)
        captured = captures[0]
        previous = captured.read_bytes()
        corrupted = json.loads(previous)
        corrupted["body_sha256"] = "0" * 64
        captured.write_bytes(canonical(corrupted) + b"\n")
        with self.assertRaisesRegex(DeliveryError, "raw response receipt evidence differs"):
            verify_delivery(attempt, outcome["run_id"])
        captured.write_bytes(previous)
        self.assertEqual(verify_delivery(attempt, outcome["run_id"]), audit)

    def test_generation_contract_reaches_workers_jurors_meta_and_m13(self):
        contract = self.project / runner.GENERATION_CONTRACT
        contract.parent.mkdir(parents=True)
        shutil.copy(exp.ROOT / runner.GENERATION_CONTRACT, contract)
        settings, math = self.s.documents(("B", "P01", 102))
        settings.pop("experiment")
        for target in self.selection["targets"].values():
            target["context_limit"] = 65_536
        self.selection["generation"] = {
            "max_input_tokens": 32_000, "max_output_tokens": 1000,
            "role_max_output_tokens": {"W31": 800, "juror-math": 600, "meta-reviewer": 500},
        }
        self.selection["generation_budget"] = {
            name: 750_000 for name in ("total_tokens", "per_cycle_tokens", "per_model_tokens",
                                      "per_department_tokens", "per_role_tokens")
        }
        paths = []
        for name, document in (("amkl.json", settings), ("math.json", math), ("local.json", self.selection)):
            path = self.base / name
            path.write_bytes(canonical(document))
            paths.append(path)
        plan = runner.prepare(amkl_config=paths[0], math_policy=paths[1], inference_config=paths[2],
                              source_dir=self.out / "sources/P01")
        attempt = self.attempts / plan["attempt_id"]
        outcome = self.run_fixture(attempt, plan["plan_sha256"], "P01", standalone=True)
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        audit = verify_delivery(attempt, outcome["run_id"])
        from article_loop.inference import InferenceStore

        receipts = InferenceStore(attempt, outcome["run_id"]).receipts()
        by_actor = {item["role_id"] or item["actor_id"]: item for item in receipts}
        for actor, cap in (("W31", 800), ("juror-math", 600), ("meta-reviewer", 500)):
            self.assertEqual(by_actor[actor]["generation"]["wire_output_tokens"], cap)
        self.assertEqual(audit["routed_inference"]["calls"], len(receipts))
        frozen = attempt / runner.GENERATION_CONTRACT
        frozen.write_bytes(frozen.read_bytes() + b"changed")
        with self.assertRaisesRegex(DeliveryError, "frozen generation contract"):
            verify_delivery(attempt, outcome["run_id"])

    def test_openrouter_condition_c_reaches_m13_with_lean_and_synthetic_transport(self):
        from article_loop.inference import InferenceStore
        from control.test_openrouter_generation import PROFILE

        contract = self.project / runner.GENERATION_CONTRACT
        contract.parent.mkdir(parents=True)
        shutil.copy(exp.ROOT / runner.GENERATION_CONTRACT, contract)
        settings, math = self.s.documents(("C", "P01", 102))
        settings.pop("experiment")
        paths = []
        for name, document in (("amkl.json", settings), ("math.json", math)):
            path = self.base / name
            path.write_bytes(canonical(document))
            paths.append(path)
        plan = runner.prepare(amkl_config=paths[0], math_policy=paths[1], inference_config=PROFILE,
                              source_dir=self.out / "sources/P01", amkl_cycles=3)
        attempt = self.attempts / plan["attempt_id"]
        self.assertEqual(plan["limits"]["max_wall_seconds"], 23400)
        self.assertEqual(plan["limits"]["max_tokens"], 5453376)
        self.assertEqual(runner.preflight(attempt.name)["generation_schedule"]["calls"], 66)
        outcome = self.run_fixture(attempt, plan["plan_sha256"], "P01", standalone=True)
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        audit = verify_delivery(attempt, outcome["run_id"], cycle_id=2)
        receipts = InferenceStore(attempt, outcome["run_id"]).receipts()
        self.assertEqual(audit["routed_inference"]["calls"], len(receipts))
        self.assertEqual({item["cycle_id"] for item in receipts}, {0, 1, 2})
        for item in receipts:
            evidence = item["generation"]["openrouter"]
            self.assertEqual(evidence["reasoning_effort"], "low" if item.get("actor_kind") else None)
            self.assertEqual(evidence["reported_attempt"], 1)

    def test_m12_m13_and_interrupted_census_with_real_lean(self):
        first, plan_hash = self.prep("B")
        outcome = self.run_fixture(first, plan_hash, "P01")
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        second, plan_hash = self.prep("B", "P02")
        outcome = self.run_fixture(second, plan_hash, "P02")
        self.assertEqual(outcome["status"], "complete", outcome.get("cause"))
        interrupted, plan_hash = self.prep("C")
        self.run_fixture(interrupted, plan_hash, "P01", interrupted=True)
        rows = {row["attempt_id"]: row for row in self.reopen().collect()}
        row = rows[second.name]
        self.assertEqual(row["status"], "rejected")
        self.assertIsNotNone(row["m13"])
        target, = row["formal_publications"][0]["certificates"]
        self.assertEqual(set(target["term_direct"]), set(target["earlier_problem"] + target["same_batch"]))
        self.assertEqual(len(target["earlier_problem"]), 1)
        self.assertEqual(len(target["same_batch"]), 1)
        self.assertIsNone(target["causal_contribution"])
        self.assertIs(row["certified_under_cap"], True)
        self.assertGreater(row["usage"]["retrieval_ns"], 0)
        self.assertEqual(rows[interrupted.name]["status"], "interrupted")
        self.assertIsNone(rows[interrupted.name]["usage"]["input_tokens"])
        reconciliation = runner.reconcile(interrupted.name)
        self.assertEqual(len(reconciliation["reconciled"]), 1)
        after = {row["attempt_id"]: row for row in self.reopen().collect()}[interrupted.name]
        self.assertEqual(after["observed_usage"]["input_tokens"], 10)
        self.assertEqual(after["usage"]["input_tokens"], 10)
        self.assertIsNone(after["usage"]["reactivation_ns"])
        self.assertEqual(len(after["calls_without_model_observation"]), 1)
        receipt = next((interrupted / "state/inference").glob("*/receipts/*.json"))
        original_receipt = receipt.read_bytes()
        changed_cost = json.loads(original_receipt)
        changed_cost["cost_microunits"] = 1
        changed_cost.pop("receipt_hash")
        changed_cost["receipt_hash"] = identity(changed_cost)
        receipt.write_bytes(runner._canonical(changed_cost) + b"\n")
        with self.assertRaisesRegex(InferenceIntegrityError, "monetary"):
            self.reopen().collect()
        receipt.write_bytes(original_receipt)
        observed = next((second / "state/model-observations").glob("*.json"))
        original_observed = observed.read_bytes()
        model_record = json.loads(observed.read_bytes())
        model_record["after"] = {"producer": "f" * 64}
        observed.write_bytes(runner._canonical(model_record) + b"\n")
        with self.assertRaisesRegex(StudyError, "model digest differs"):
            self.reopen().collect()
        observed.write_bytes(original_observed)
        output = next(path for path in (second / "state/inference").glob("*/outputs/*/*.json")
                      if path.name != "manifest.json")
        original_output = output.read_bytes()
        output.chmod(0o600)
        output.write_bytes(original_output + b" ")
        with self.assertRaises(InferenceIntegrityError):
            self.reopen().collect()
