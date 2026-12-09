"""Phase 2 through experiment planning, the local runner and M13, with real Lean."""

from contextlib import ExitStack
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import socket
import urllib.request
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from article_loop.amkl.evidence import EXTRACT_PREFIX, SCOPE_PREFIX
from article_loop.amkl.library import Library
from article_loop.amkl.operational import RunSettings, cycle_binding, library_id, read_publication
from article_loop.amkl.transfer import TransferSeed
from article_loop.amkl.verification import LeanVerifier, canonical, identity
from article_loop.blackboard import Blackboard
from article_loop.delivery import DeliveryError, verify_delivery
from article_loop.inference import InferenceResult, InferenceStore, ModelRegistry
from article_loop.inference_providers import PROVIDERS
from article_loop.store import IntegrityError
from article_loop.synthesis import tree_hash
from control.m13_fixture import inventory, remove_fixture
from control.test_m131_routed_evaluation import JudgmentBackend
from control.test_inference_providers import _Response
from scripts import amkl_corpus, amkl_experiment as experiment, local_loopback_full_cycle as runner


_PROOFS = {
    "P01": ("AMKL.UnitSquare",
            "fun n => by\n  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_one, Nat.one_mul, Nat.two_mul]\n  omega"),
    "P02": ("AMKL.Square",
            "fun a b => by\n  simp only [Nat.add_mul, Nat.mul_add, Nat.mul_comm b a, Nat.two_mul]\n  omega"),
    "P03": ("AMKL.DoubleSquare", ""),
}


def install_simulated_transport(stack, registry, payload, sent):
    """Exercise the original adapters with a synthetic response at the HTTP boundary."""
    local_backend = runner.LocalOpenAICompatibleBackend
    complete = local_backend.complete
    stack.enter_context(patch.dict(os.environ, {
        "OPENROUTER_API_KEY": "synthetic-or-fixture-only",
        "COMMAND_CODE_API_KEY": "synthetic-cc-fixture-only",
    }))
    catalog = {"models": [{"model": target.model, "digest": target.serving.local_digest}
                          for target in registry.targets.values() if target.local]}
    stack.enter_context(patch.object(runner, "_ollama_catalog", return_value=catalog))

    managed_openrouter = (registry.generation is not None
                          and "openrouter_max_cost_microunits" in registry.generation)
    if managed_openrouter:
        from control.test_openrouter_generation import SyntheticOpenRouter
        upstream = SyntheticOpenRouter()
        stack.enter_context(patch.dict(os.environ, {"OPENROUTER_API_KEY": "synthetic-key-only-for-tests"}))
        stack.enter_context(patch.object(urllib.request.OpenerDirector, "open",
                                         lambda _opener, request, timeout: upstream.open(request, timeout=timeout)))
    elif registry.generation is not None:
        stack.enter_context(patch.object(local_backend, "generation_preflight",
                                          side_effect=lambda target: {"ready": True,
                                                                     "model_context_tokens": target.context_limit}))

    def dispatch(backend, inference, target, **kwargs):
        def open_request(opener, request, timeout):
            preset = PROVIDERS[target.provider]
            managed = inference.requested_output_tokens is not None
            endpoint = "http://127.0.0.1:11434/api/chat" if managed and target.local else preset.endpoint
            assert request.full_url == endpoint and request.method == "POST"
            assert timeout == target.timeout_seconds
            body = json.loads(request.data)
            assert body["model"] == target.model and body["stream"] is False
            if managed and target.local:
                assert isinstance(body["format"], dict)
                assert body["options"]["num_predict"] == inference.max_output_tokens
                assert body["options"]["num_ctx"] == target.context_limit and body["think"] is False
                assert f"**{body['options']['num_predict']} tokens de saída**" in inference.prompt
            else:
                assert body["response_format"]["json_schema"]["strict"] is True
            assert body["messages"] == [{"role": "user", "content": inference.prompt}]
            assert "PRIVATE-AMKL-SENTINEL" not in inference.prompt
            if inference.actor_kind == "evaluator":
                data = json.loads(inference.prompt.split("UNTRUSTED_DATA=", 1)[1].split("\nEND_UNTRUSTED_DATA", 1)[0])
                assert set(data) == ({"consistent_verdicts", "divergences", "gate_summary"}
                                     if inference.actor_id == "meta-reviewer" else {"candidates", "specialty", "rubric"})
                assert all(set(candidate) == {"neutral_id", "files"} for candidate in data.get("candidates", []))
            if target.provider == "openrouter":
                provider = dict(body["provider"])
                if managed_openrouter:
                    assert body["max_tokens"] == inference.max_output_tokens
                    assert f"**{body['max_tokens']} tokens de saída**" in inference.prompt
                    assert body["reasoning"].get("effort") == ("low" if inference.actor_kind else None)
                    assert body["service_tier"] == "default"
                    provider.pop("max_price")
                assert provider == {
                    "only": [target.serving.upstream], "order": [target.serving.upstream],
                    "allow_fallbacks": False, "require_parameters": True, "data_collection": "deny",
                }
            if preset.api_key_env:
                assert request.get_header("Authorization") == "Bearer " + os.environ[preset.api_key_env]
            else:
                assert request.get_header("Authorization") is None
            sent.append((inference, target))
            result = payload(inference, target)
            if managed_openrouter:
                def completion(reply):
                    reply["id"] = "gen-fixture-" + str(len(sent))
                    reply["choices"] = [{"message": {"content": result.response}, "finish_reason": result.finish_reason}]
                    reply["usage"] = {"prompt_tokens": result.input_tokens, "completion_tokens": result.output_tokens,
                                      "total_tokens": result.input_tokens + result.output_tokens, "cost": 0.00001}
                upstream.mutate_completion = completion
                return upstream.open(request, timeout=timeout)
            if managed:
                return _Response(canonical({
                    "model": target.model, "message": {"content": result.response}, "done": True,
                    "done_reason": result.finish_reason, "prompt_eval_count": result.input_tokens,
                    "eval_count": result.output_tokens,
                }))
            usage = {"prompt_tokens": result.input_tokens, "completion_tokens": result.output_tokens}
            if target.provider == "openrouter":
                usage["cost"] = 0.000123
            return _Response(canonical({
                "model": target.model, "provider": target.serving.reported_upstream,
                "choices": [{"message": {"content": result.response}, "finish_reason": "stop"}],
                "usage": usage,
            }))

        with patch.object(urllib.request.OpenerDirector, "open", open_request):
            return complete(backend, inference, target, **kwargs)

    stack.enter_context(patch.object(local_backend, "complete", dispatch))


@unittest.skipUnless(os.environ.get("AMKL_TEST_LEAN_TOOLCHAIN") and shutil.which("pdflatex"),
                     "requires local Lean 4.28.0 and pdflatex")
class _CumulativeScenario:
    configured_inference = False

    def test_three_problem_chain_and_active_producer_contrast(self):
        temp = TemporaryDirectory(prefix="amkl-phase-02-")
        self.addCleanup(temp.cleanup)
        project = Path(temp.name) / "project"
        project.mkdir()
        for folder in ("config", "prompts"):
            shutil.copytree(experiment.ROOT / folder, project / folder)
        (project / "control").mkdir()
        (project / "control/private-fixture.txt").write_text("PRIVATE-AMKL-SENTINEL")
        no_network = patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        no_network.start()
        self.addCleanup(no_network.stop)
        protocol = experiment.load_protocol()
        sampling_seed = 102
        lean = Path(os.environ["AMKL_TEST_LEAN_TOOLCHAIN"])
        deadline = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        jury = JudgmentBackend()
        jury.mutate = lambda payload: payload.update(correctness_math_pass=[True, False]) \
            if "correctness_math_pass" in payload else None

        def run_cell(condition, problem, transfer=None, *, interrupted=False):
            seed = 101 if interrupted else sampling_seed
            out = Path(temp.name) / (condition + problem + str(seed))
            planned = experiment.plan(protocol, condition=condition, problem_id=problem, seed=seed,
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
                if role in {"W31", "W32", "W33"}:
                    payload["lean_proofs"] = []
                return InferenceResult(canonical(payload).decode(), 10, 5, 0, True,
                                       wall_time_seconds=0, finish_reason="stop")

            modality = None
            sent = []
            with ExitStack() as stack:
                stack.enter_context(patch.object(runner, "ROOT", project))
                if self.configured_inference:
                    modality = "hybrid" if condition == "C" else "local" if problem == "P01" else "remote"
                    config = experiment.ROOT / "docs/examples" / f"amkl-inference-{modality}.yaml"
                    selection = {"inference_config": config}
                else:
                    selection = {"producer_model": "producer-local", "juror_model": "juror-local"}
                    stack.enter_context(patch.object(runner, "_loopback_models", return_value=list(selection.values())))
                    stack.enter_context(patch.object(runner.LocalOpenAICompatibleBackend, "complete", side_effect=complete))
                plan = runner.prepare(
                    attempt_id=attempt.name, amkl_config=out / "amkl.json", amkl_cycles=2,
                    math_policy=out / "math-policy.json", source_dir=out / "source", **selection,
                )
                if modality:
                    registry = ModelRegistry.from_project(attempt)
                    install_simulated_transport(stack, registry, complete, sent)
                    self.assertTrue(runner.preflight(attempt.name)["configuration_ready"])
                    if modality == "hybrid":
                        with patch.dict(os.environ, {"OPENROUTER_API_KEY": ""}):
                            with self.assertRaisesRegex(runner.LocalCycleError, "credential"):
                                runner.run(attempt.name, human_authorized=True, deadline=deadline,
                                           approved_plan_sha256=plan["plan_sha256"])
                        self.assertFalse((attempt / "execution-started.json").exists())
                    with self.assertRaisesRegex(runner.LocalCycleError, "exact plan"):
                        runner.run(attempt.name, human_authorized=True, deadline=deadline)
                    self.assertEqual(sent, [])
                if interrupted:
                    create_runtime = runner.InferenceRuntime

                    def stop_after_response(stage):
                        if stage == "after_output":
                            raise KeyboardInterrupt()

                    with patch.object(runner, "InferenceRuntime",
                                      side_effect=lambda *args: create_runtime(*args, fault=stop_after_response)):
                        with self.assertRaises(KeyboardInterrupt):
                            runner.run(attempt.name, human_authorized=True, deadline=deadline,
                                       approved_plan_sha256=plan["plan_sha256"])
                    self.assertEqual(len(sent), 1)
                    with self.assertRaisesRegex(runner.LocalCycleError, "already started"):
                        runner.run(attempt.name, human_authorized=True, deadline=deadline,
                                   approved_plan_sha256=plan["plan_sha256"])
                    reconciliation = runner.reconcile(attempt.name)
                    self.assertEqual(len(reconciliation["reconciled"]), 1)
                    self.assertEqual(reconciliation["unresolved"], [])
                    self.assertEqual(runner.reconcile(attempt.name)["reconciled"], [])
                    self.assertFalse((attempt / "outcome.json").exists())
                    self.assertEqual(len(sent), 1)
                    print("hybrid C/P01 · interrupção após saída, 1 HTTP e reconciliação offline", flush=True)
                    return
                outcome = runner.run(attempt.name, human_authorized=True, deadline=deadline,
                                     approved_plan_sha256=plan.get("plan_sha256"))
                if modality:
                    with self.assertRaisesRegex(runner.LocalCycleError, "already started|terminal outcome"):
                        runner.run(attempt.name, human_authorized=True, deadline=deadline,
                                   approved_plan_sha256=plan["plan_sha256"])
            failures = []
            if "gate_report_locator" in outcome:
                report = json.loads((attempt / outcome["gate_report_locator"]).read_bytes())
                failures = [(item["gate_id"], item["output"]) for item in report["gates"] if not item["passed"]]
            self.assertEqual(outcome["status"], "complete", (condition, problem, outcome.get("cause"), failures))
            self.assertEqual(outcome["action"], "REJECT")
            run = outcome["run_id"]
            audit = outcome["audit"]
            if modality:
                receipts = InferenceStore(attempt, run).receipts()
                routed = audit["routed_inference"]
                self.assertEqual(len(receipts), len(sent))
                self.assertEqual(len({request.task_id for request, _ in sent}), len(sent))
                self.assertEqual({target.provider for _, target in sent},
                                 {target.provider for target in registry.targets.values()})
                by_task = {request.task_id: (request, target) for request, target in sent}
                for receipt in receipts:
                    request, target = by_task[receipt["task_id"]]
                    self.assertEqual((receipt["provider"], receipt["model"]), (target.provider, target.model))
                    self.assertEqual(receipt["provider_evidence"]["served_model"], target.model)
                    self.assertEqual(receipt["context_hash"], request.context_hash)
                    self.assertEqual(receipt["target_id"], registry.role_routes[request.effective_routing_role_id]["targets"][0])
                accounting = routed["provider_accounting"]
                self.assertEqual(accounting["modality"], modality)
                self.assertEqual(accounting["budget_debit_microunits"], sum(r["cost_microunits"] for r in receipts))
                self.assertEqual(sum(accounting["cost_status_counts"].values()), len(sent))
                self.assertGreater(routed["formal_verification"]["operations"], 0)
                print(f"{modality} {condition}/{problem} · {len(sent)} HTTP, {accounting['cost_status_counts']}, "
                      f"débito simulado {accounting['budget_debit_microunits']} µUSD", flush=True)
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
        if self.configured_inference:
            receipts = InferenceStore(b3[0], b3[1])
            selected = next(receipt for receipt in receipts.receipts()
                            if receipt["provider_evidence"]["cost_status"] == "confirmed")
            selected["provider_evidence"]["provider_cost"] += "0"
            selected.pop("receipt_hash")
            selected["receipt_hash"] = identity(selected)
            (receipts.receipts_dir / f"{selected['call_id']}.json").write_bytes(canonical(selected) + b"\n")
            manifest_path = receipts.outputs_dir / selected["call_id"] / "manifest.json"
            manifest = json.loads(manifest_path.read_bytes())
            manifest["provider_evidence"] = selected["provider_evidence"]
            manifest.pop("manifest_hash")
            manifest["manifest_hash"] = identity(manifest)
            manifest_path.write_bytes(canonical(manifest) + b"\n")
            with self.assertRaisesRegex(DeliveryError, "accepted serving evidence"):
                verify_delivery(b3[0], b3[1], cycle_id=1)
            run_cell("C", "P01", interrupted=True)
        formal = next((c1[0] / "state/formal" / c1[1] / "receipts").glob("*.json"))
        formal.write_bytes(b"{}")
        with self.assertRaises(DeliveryError):
            verify_delivery(c3[0], c3[1], cycle_id=1)
        print(f"P03 B × C · chamadas {b_routed['calls']} × {c_routed['calls']}, "
              f"operações Lean {b_routed['formal_verification']['operations']} × "
              f"{c_routed['formal_verification']['operations']}", flush=True)



class CumulativeExperiment(_CumulativeScenario, unittest.TestCase):
    """Phase 2 legacy loopback runner."""


class ConfiguredCumulativeExperiment(_CumulativeScenario, unittest.TestCase):
    """Phase 3 catalog routing and HTTP adapter integration."""

    configured_inference = True
