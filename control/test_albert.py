"""Check source coverage, trust boundaries, and the ALBERT evidence replay."""
from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import time
from unittest import TestCase, mock, skipUnless
from control.m13_fixture import SyntheticCycle, remove_fixture
from control.test_local_loopback_full_cycle import REPOSITORY, runner
from control.test_m131_routed_evaluation import JudgmentBackend
from article_loop.blackboard import Blackboard
from article_loop import latex_translation
from article_loop.claim_revalidation import require_claims, revalidate_claims
from article_loop.inference import InferenceResult, generation_parameter, model_output_schema
from article_loop.maintenance_harness import monitor
from article_loop.technical_review import _latex_preview
from scripts.loop_primer_terminal import stage_latex

albert = runner.albert
REAL_ALBERT_ROOT = os.environ.get("LOOP_PRIMER_TEST_ALBERT_ROOT")


class AlbertVerificationTests(TestCase):
    def test_luna_translates_only_prose_and_preserves_math_and_references(self):
        source = r"""\documentclass{article}
\newtheorem{teorema}{Teorema}
\begin{document}
\begin{teorema}[Identidade]
Temos $x^2-1=(x-1)(x+1)$.
\label{eq:identity}
\begin{equation*}
  x=x \quad\text{para todo } x
\end{equation*}
\end{teorema}
\end{document}
"""
        wire, prose, protected = latex_translation._request(source)
        template = json.loads(json.loads(wire)["messages"][1]["content"])["template"]
        template = template.replace("Teorema", "Theorem").replace("Identidade", "Identity").replace("Temos", "We have")
        output = latex_translation._restore(template, prose, protected).decode("utf-8")
        self.assertEqual(output, source.replace("Teorema", "Theorem").replace(
            "Identidade", "Identity").replace("Temos", "We have"))
        for invalid in (template.replace("⟦LPT0⟧", ""), template + "⟦LPT0⟧",
                        template.replace("We have", r"\input{new.tex}")):
            with self.assertRaises(latex_translation.TranslationError):
                latex_translation._restore(invalid, prose, protected)

    def test_ambiguous_translator_dispatch_cannot_be_repeated_or_enter_m3(self):
        source = b"\\documentclass{article}\n\\begin{document}Texto.\\end{document}\n"
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            (root / "state").mkdir()
            inbox = root / "input/inbox"
            inbox.mkdir(parents=True)
            (inbox / "paper.tex").write_bytes(source)
            plan = {"translation": latex_translation.policy(), "source": {"sha256": albert._digest(source)}}
            (root / "run-plan.json").write_text(json.dumps(plan), encoding="utf-8")
            with (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
                  mock.patch.object(latex_translation, "gateway_network_isolated", return_value=True),
                  mock.patch.object(latex_translation, "_exchange", side_effect=TimeoutError) as exchange):
                for _ in range(2):
                    with self.assertRaises(latex_translation.TranslationError):
                        latex_translation.translate(root, plan, source, "f" * 64, lambda: None, timeout=1)
                exchange.assert_called_once()
            self.assertTrue((root / latex_translation.DISPATCH).is_file())
            self.assertFalse((root / latex_translation.RECEIPT).exists())
            with self.assertRaises(FileNotFoundError):
                runner.ingest(root)
            self.assertFalse((root / "versions/champion/v0000").exists())

    @skipUnless(shutil.which("pdflatex"), "requires pdflatex")
    def test_s20_preview_distinguishes_proof_collision_from_valid_edit(self):
        with TemporaryDirectory() as workspace:
            champion = Path(workspace)
            path = champion / "latex-source/paper.tex"
            path.parent.mkdir()
            source = (r"\documentclass{article}" "\n" r"\usepackage{amsthm}" "\n"
                      r"\begin{document}\begin{proof}Original.\end{proof}\end{document}")
            path.write_text(source, encoding="utf-8")
            operations = [{"op": "replace_text", "target": "latex-source/paper.tex",
                           "match": "Original.", "value": "We have $1+1=2$."}]
            valid = _latex_preview(REPOSITORY, champion, operations, source)
            self.assertTrue(valid["latex_compile_safe"])
            self.assertTrue(valid["body_changed"])
            duplicate = [{"op": "replace_text", "target": "latex-source/paper.tex",
                          "match": r"\usepackage{amsthm}",
                          "value": r"\usepackage{amsthm}\newtheorem{proof}{Proof}"}]
            invalid = _latex_preview(REPOSITORY, champion, duplicate, source)
            self.assertFalse(invalid["latex_compile_safe"])
            self.assertFalse(invalid["body_changed"])
            self.assertNotEqual(valid["paper_sha256"], invalid["paper_sha256"])
            self.assertEqual(path.read_text(encoding="utf-8"), source)

    def test_vocab_is_read_from_the_source_without_rewriting_it(self):
        self.assertEqual(albert._vocabulary(r"\usepackage[vocab={analysis,numbers}]{leanify}"), "analysis,numbers")
        self.assertIsNone(albert._vocabulary(r"%\usepackage[vocab=core]{leanify}"))

    def test_kernel_report_requires_coverage_proofs_and_the_same_source(self):
        source = b"The exact manuscript text.\n"
        report = {
            "sourceHash": albert._source_pin(source), "namespace": albert.NAMESPACE,
            "axioms": ["propext"], "notDefined": [], "verified": [0], "definitions": [],
            "claims": [{"index": 0, "role": "statement", "status": "text", "rests": [], "after": [], "hypotheses": "shown"}],
        }
        self.assertTrue(albert._certified(report, source))
        self.assertFalse(albert._certified(report, source + b"Changed."))
        for changes in ({"status": "unverified"}, {"status": "companion"}, {"status": "refuted"},
                        {"after": [5]}, {"rests": [1]}, {"hypotheses": "open"}):
            altered = deepcopy(report)
            altered["claims"][0].update(changes)
            self.assertFalse(albert._certified(altered, source), changes)
        self.assertFalse(albert._certified({**report, "axioms": ["sorryAx"]}, source))

    def test_external_inputs_are_refused_before_launching_the_converter(self):
        with mock.patch.object(albert, "_run") as launch:
            with self.assertRaisesRegex(albert.AlbertError, "standalone"):
                albert._produce(br"\input{/outside/example}", {}, certify=False, timeout=1)
        launch.assert_not_called()

    def test_lean_memory_failure_is_distinguished_from_unproved_claims(self):
        with TemporaryDirectory() as workspace:
            code = "raise SystemExit('excessive memory consumption detected')"
            with self.assertRaisesRegex(albert.AlbertError, "memory_limit"):
                albert._run([sys.executable, "-c", code], Path(workspace), {}, time.monotonic() + 5)

    def test_deadline_failure_is_distinguished_from_unproved_claims(self):
        with self.assertRaisesRegex(albert.AlbertError, "verification_timeout"):
            albert._run([sys.executable], Path("."), {}, time.monotonic() - 1)

    def test_resident_memory_limit_stops_a_running_process(self):
        with (TemporaryDirectory() as workspace,
              mock.patch.object(albert, "_working_resident_bytes", return_value=albert._MAX_WORKING_RESIDENT_BYTES)):
            with self.assertRaisesRegex(albert.AlbertError, "memory_limit"):
                albert._run([sys.executable, "-c", "import time; time.sleep(30)"],
                            Path(workspace), {}, time.monotonic() + 5)

    def test_evidence_is_bound_to_candidate_bytes_and_checked_on_replay(self):
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            candidate = root / "versions/challengers/candidate"
            source = candidate / "latex-source/paper.tex"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"exact .tex")
            manifest = {"candidate_id": candidate.name, "content_hash": "a" * 64}
            artifacts = {"paper.tex": source.read_bytes(), "reading.json": b"checked reading"}
            with (mock.patch.object(albert, "configured", return_value={"root": str(root)}),
                  mock.patch.object(albert, "_verify_source", return_value=(artifacts, "verified")) as verify):
                locators = albert.verify_candidate(root, candidate, manifest, publish=True)
                self.assertEqual(albert.verify_candidate(root, candidate, manifest, publish=False), locators)
                verify.assert_called_with(source.read_bytes(), albert._json({"root": str(root)}))
                self.assertEqual(verify.call_count, 2)
                source.write_bytes(b"different .tex")
                with self.assertRaisesRegex(albert.AlbertError, "differs"):
                    albert.verify_candidate(root, candidate, manifest, publish=False)

    def test_open_proofs_publish_diagnostics_without_approving_the_gate(self):
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            source = root / "candidate/latex-source/paper.tex"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"exact .tex")
            manifest = {"candidate_id": "candidate", "content_hash": "a" * 64}
            with (mock.patch.object(albert, "configured", return_value={"root": str(root)}),
                  mock.patch.object(albert, "_verify_source", return_value=({"reading.json": b"reading"}, "incomplete_reading"))):
                with self.assertRaisesRegex(albert.AlbertError, "incomplete_reading"):
                    albert.verify_candidate(root, source.parents[1], manifest, publish=True)
            self.assertTrue((root / "state/albert/candidate/receipt.json").is_file())

    def test_reading_feedback_projects_categories_without_copying_prose(self):
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            cand = "c-" + "a" * 32
            tex = root / f"versions/challengers/{cand}/latex-source/paper.tex"
            tex.parent.mkdir(parents=True)
            tex.write_bytes(b"\\documentclass{article}\\begin{document}secret prose\\end{document}")
            reading = {
                "coverage": {"results": {"compiled": 1, "failed": 1, "prose": 0},
                             "proofs": {"compiled": 0, "failed": 1, "prose": 2},
                             "proofsComplete": 0, "proofsTotal": 2},
                "findings": [
                    {"line": 10, "message": "unknown noun: an accumulation point"},
                    {"line": 12, "message": "\\varepsilon is not defined"},
                    {"line": 14, "message": "proof sentence not read: secret prose"},
                ],
            }
            reading_bytes = albert._json(reading)
            alb_dir = root / f"state/albert/{cand}"
            alb_dir.mkdir(parents=True)
            (alb_dir / "reading.json").write_bytes(reading_bytes)
            receipt = {
                "candidate_id": cand, "outcome": "incomplete_reading",
                "source_sha256": albert._digest(tex.read_bytes()),
                "artifacts": {"reading.json": albert._digest(reading_bytes)},
            }
            (alb_dir / "receipt.json").write_bytes(albert._json(receipt))
            feedback = albert.reading_feedback(root, cand)
            self.assertIn("L10 (substantivo não reconhecido)", feedback)
            self.assertIn("L12 (símbolo não definido)", feedback)
            self.assertIn("L14 (sentença de prova não lida)", feedback)
            self.assertNotIn("secret prose", feedback)
            receipt["outcome"] = "open_or_rejected_proof"
            (alb_dir / "receipt.json").write_bytes(albert._json(receipt))
            open_feedback = albert.reading_feedback(root, cand)
            self.assertIn("kernel Lean", open_feedback)

    def test_audited_gate_allows_promotion_and_rebinds_only_the_source_scope(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        fixture = SyntheticCycle(Path(workspace.name) / "run")
        self.addCleanup(remove_fixture, fixture.root)
        original_claim = fixture.claim_id
        claim = Blackboard(fixture.root).append(fixture.run_id, "claims", {
            "text": albert.SOURCE_CLAIM, "type": "provenance", "location": {"page": 1, "section": "source"},
            "dependencies": [], "evidence": ["page:1"], "status": "active", "severity": 10,
            "source_hash": fixture.base_hash, "last_validated_cycle": 0,
        })
        fixture.claim_id = claim["claim_id"]
        fixture.candidate(approve_math=False)
        config = albert._json({"root": str(fixture.root)})
        (fixture.root / albert.CONFIG).write_bytes(config)
        (fixture.root / "run-plan.json").write_bytes(albert._json({
            "albert_sha256": albert._digest(config),
            "albert_gates_sha256": albert._digest((fixture.root / "config/gates.yaml").read_bytes()),
        }))

        def kernel_result(source, *_args, **_kwargs):
            return {"paper.tex": source, "certificate.json": b"synthetic kernel result"}, "verified"

        with (mock.patch.object(albert, "convert", side_effect=kernel_result),
              mock.patch.object(albert, "_verify_source", side_effect=kernel_result)):
            self.assertTrue(fixture.gates()["correctness_math_pass"])
            fixture.evaluate()
            fixture.diagnose()
            fixture.decide()
            self.assertEqual(fixture.finalize()["action"], "PROMOTE")
            record = revalidate_claims(fixture.root, fixture.run_id, 1)
            renewed = require_claims(record, [fixture.claim_id])[fixture.claim_id]
            self.assertEqual(Blackboard(fixture.root).claims(fixture.run_id)[renewed]["type"], "provenance")
            self.assertEqual(record["claims"][original_claim]["status"], "blocked")


@skipUnless(REAL_ALBERT_ROOT, "set LOOP_PRIMER_TEST_ALBERT_ROOT to run with the local Leanifier")
class AlbertFullCycleTests(TestCase):
    def test_terminal_cycle_with_real_converter_and_kernel(self):
        self._exercise_terminal_cycle()

    def test_maintenance_returns_the_original_task_and_retests_real_albert(self):
        self._exercise_terminal_cycle(with_maintenance=True)

    def test_rejected_first_cycle_keeps_champion_and_second_cycle_can_complete(self):
        self._exercise_terminal_cycle(reject_first=True)

    def _exercise_terminal_cycle(self, *, with_maintenance=False, reject_first=False):
        workspace = TemporaryDirectory(prefix="loop-primer-albert-smoke-")
        self.addCleanup(workspace.cleanup)
        root = Path(workspace.name) / "project"
        root.mkdir()
        self.addCleanup(remove_fixture, root)
        for directory in ("config", "prompts"):
            shutil.copytree(REPOSITORY / directory, root / directory)
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, path)
        selection = root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        source = r"""\documentclass{article}
\usepackage{amsthm}
\usepackage[vocab=core]{leanify}
\newtheorem{theorem}{Theorem}
\begin{document}
\begin{theorem}
$1+1=2$.
\end{theorem}
\begin{proof}
$1+1=2$.
\end{proof}
\end{document}
"""
        source = source.replace(r"\begin{document}", r"\begin{document}" "\n" r"\section{Introdução}")
        translated_source = source.replace("Introdução", "Introduction")
        test_repair = not with_maintenance and not reject_first
        if test_repair:
            source = source.replace("{theorem}", "{teorema}")
            translated_source = translated_source.replace("{theorem}", "{teorema}")
            old_declaration = r"\newtheorem{teorema}{Theorem}"
            new_declaration = old_declaration + "\n" + r"\newtheorem{theorem}[teorema]{Theorem}"
            formal_block = source[source.index(r"\begin{teorema}"):source.index(r"\end{document}")].rstrip()
            english_block = formal_block.replace("{teorema}", "{theorem}").replace(
                "$1+1=2$.", "We have $1+1=2$."
            )
            revision = translated_source.replace(old_declaration, new_declaration).replace(formal_block, english_block)
        else:
            revision = translated_source.replace(r"\begin{theorem}", "An arithmetic identity.\n" + r"\begin{theorem}")
        latex, stage = (root / name for name in ("fixture.tex", "input-stage"))
        latex.write_text(source, encoding="utf-8")
        stage.mkdir()
        stage_latex(stage, latex)
        jury = JudgmentBackend()
        revised_requests = []
        broken = with_maintenance

        def complete(request, target):
            if request.actor_kind == "evaluator":
                result = jury.complete(request, target)
            else:
                role = request.role_id
                self.assertNotIn("# Output payload contract", request.prompt)
                operation = None
                preamble_operation = None
                technical_reviews = {}
                if role == "W41":
                    self.assertIn("Revise somente ortografia e gramática neste trecho", request.prompt)
                    self.assertIn("Linhas 1–", request.prompt)
                    self.assertNotIn("Materialized authorized context", request.prompt)
                    self.assertIn("# W41", request.system_prompt)
                    if reject_first and request.cycle_id == 0:
                        match = r"\begin{theorem}"
                        operation = {"op": "replace_text", "target": "latex-source/paper.tex",
                                     "match": match, "value": r"See \ref{missing}." + "\n" + match}
                elif role == "W31":
                    self.assertIn("Introduction", request.prompt)
                    self.assertNotIn("Introdu\\u00e7\\u00e3o", request.prompt)
                    self.assertIn("Correção verificável pelo ALBERT", request.prompt)
                    self.assertIn("o ALBERT deriva a obrigação formal do LaTeX", request.prompt)
                    self.assertIn("controlled English", request.system_prompt)
                    self.assertIn("every edited mathematical statement", request.system_prompt)
                    self.assertIn("every proof step", request.system_prompt)
                    self.assertIn("the exact editable base", request.prompt)
                    self.assertNotIn("/context.tex", request.prompt)
                    self.assertNotIn("submitted as Lean proof terms", request.prompt)
                    self.assertIn("requested_validations: []", request.system_prompt)
                    self.assertIn("never redeclare proof", request.prompt)
                    self.assertLessEqual(request.requested_output_tokens, 6_000)
                    if test_repair:
                        preamble_operation = {"op": "replace_text", "target": "latex-source/paper.tex",
                                              "match": old_declaration, "value": new_declaration}
                        operation = {"op": "replace_text", "target": "latex-source/paper.tex",
                                     "match": formal_block, "value": english_block}
                elif role in {"W21", "W22"}:
                    schema = model_output_schema(attempt, request)
                    technical = schema["properties"].get("technical_reviews", {})
                    if technical:
                        raw_context = request.prompt.split("# Materialized authorized context\n", 1)[1]
                        context, _ = json.JSONDecoder().raw_decode(raw_context)
                        view, = [json.loads(item["text"]) for item in context["items"]
                                 if item["source"].endswith("/technical-requests.json")]
                        preview, = [item["latex_preview"] for item in view["requests"]]
                        self.assertEqual(len(view["requests"][0]["operations"]), 2)
                        self.assertTrue(preview["latex_compile_safe"])
                        self.assertTrue(preview["body_changed"])
                        self.assertIn("ALBERT gate on the merged manuscript", request.prompt)
                        self.assertIn("Preserving a valid original proof is required", request.prompt)
                        technical_reviews = {
                            key: {"verdict": "approve", "reason": "Preview compiles and the original identity is preserved."}
                            for key in technical["required"]
                        }
                elif role == "W51" and with_maintenance:
                    revised_requests.append("Devolução da manutenção do LOOP" in request.prompt)
                    operation = {"op": "remove" if broken else "replace", "target": "latex-source/paper.tex",
                                 "value": None if broken else revision}
                elif reject_first and role == "W51" and request.cycle_id == 1:
                    self.assertIn("references_labels", request.prompt)
                    operation = {"op": "replace", "target": "latex-source/paper.tex", "value": revision}
                else:
                    operation = {"op": "add", "target": f"evidence/{role.lower()}.txt", "value": "Source reviewed.\n"}
                proposal = {
                    "scope": ["source"], "evidence_locators": ["page:1"],
                    "patch_or_operations": {"kind": "operations",
                                            "operations": [op for op in (preamble_operation, operation) if op]},
                    "affected_claims": [], "dependencies": [],
                    "risk": {"level": "low", "factors": [], "technical_effect_possible": role == "W31" and operation is not None},
                    "confidence": 1,
                    "requested_validations": [],
                }
                if technical_reviews:
                    proposal["patch_or_operations"] = {"kind": "no_op", "justification": "Technical review only."}
                    proposal["technical_reviews"] = technical_reviews
                    if role == "W22":
                        claim, = Blackboard(attempt).claims(request.run_id)
                        proposal.update(affected_claims=[claim], requested_validations=["correctness_math"])
                else:
                    self.assertNotEqual(role, "W22", "W22 without technical requests is generated locally")
                    if role == "W11" and test_repair:
                        proposal["requested_validations"] = ["correctness_math"]
                result = InferenceResult(json.dumps(proposal), 50, 10, 0, True, finish_reason="stop")
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        ready = {"ready": True, "blockers": []}
        implementation = runner._implementation_sha256()

        def diagnose(context):
            self.assertEqual(context["phase"], "gates")
            self.assertIn("correctness_math", context["failed_gates"])
            self.assertEqual(context["attribution"]["role"], "W51")
            return {"action": "return", "reason": "O documento perdeu a estrutura LaTeX.",
                    "evidence_id": context["attribution"]["id"]}, {"prompt_tokens": 123, "completion_tokens": 32}

        def translate(wire, _credential, _request_id, _timeout):
            request = json.loads(wire)
            self.assertEqual(request["model"], "chatgpt/gpt-6-luna")
            payload = json.loads(request["messages"][1]["content"])
            self.assertIn("Introdução", payload["template"])
            return payload["template"].replace("Introdução", "Introduction"), {
                "prompt_tokens": 100, "completion_tokens": 20,
            }

        with (mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              mock.patch.object(latex_translation, "gateway_network_isolated", return_value=True),
              mock.patch.object(latex_translation, "_exchange", side_effect=translate) as translator,
              mock.patch.object(runner, "ROOT", root),
              mock.patch.object(runner, "_implementation_sha256", return_value=implementation),
              mock.patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              mock.patch.object(runner.RemoteOpenAICompatibleBackend, "preflight", return_value=ready),
              mock.patch.object(runner.RemoteOpenAICompatibleBackend, "gateway_status", return_value="listed"),
              mock.patch.object(runner.RemoteOpenAICompatibleBackend, "complete", side_effect=complete),
              mock.patch.object(monitor, "diagnose", side_effect=diagnose) as maintenance):
            options = {"luna_models": selection, "source_dir": stage, "albert_root": Path(REAL_ALBERT_ROOT),
                       "cycle_policy": runner.CyclePolicy(2 if reject_first else 1),
                       "context_only": True,
                       "maintenance": with_maintenance}
            plan = runner.prepare(**options)
            attempt = runner._attempt_dir(plan["attempt_id"])
            result = runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])
            if with_maintenance:
                self.assertEqual(result["status"], "gates_failed", result)
                self.assertEqual(result["maintenance"]["disposition"]["role"], "W51")
                self.assertEqual(jury.calls, [])
                original_outcome = (attempt / "outcome.json").read_bytes()
                broken = False
                retry = runner.prepare(**options, maintenance_from=plan["attempt_id"])
                result = runner.run(retry["attempt_id"], approved_plan_sha256=retry["plan_sha256"])
                self.assertEqual(original_outcome, (attempt / "outcome.json").read_bytes())
                self.assertEqual(revised_requests, [False, True], result.get("cause"))
                maintenance.assert_called_once()
                attempt = runner._attempt_dir(retry["attempt_id"])
            translator.assert_called_once()

        self.assertEqual(result["status"], "complete", result.get("cause"))
        self.assertEqual(result["audit"]["state"], "CYCLE_COMPLETE")
        reported = result["audit"]["original_tex"]["copies"]
        for name, item in reported.items():
            expected_source = source if name == "original" else translated_source
            self.assertEqual(item["sha256"], albert._digest(expected_source.encode()))
            self.assertEqual((attempt / item["relative_path"]).read_bytes(), expected_source.encode())
        published = result["audit"]["artifact"]["tex"]
        self.assertEqual((attempt / published["locator"]).read_bytes(), revision.encode())
        self.assertEqual(published["sha256"], albert._digest(revision.encode()))
        self.assertEqual(result["cycle_progress"]["completed_cycles"], 1)
        self.assertEqual(len(jury.calls), 7)
        dossiers = list((attempt / "state/albert").iterdir())
        if reject_first:
            from article_loop.store import DurableStore

            events = DurableStore(attempt, read_only=True).read_events(result["run_id"])
            rejected, = [event for event in events if event["state_to"] == "CYCLE_REJECTED"]
            self.assertEqual(rejected["cycle_id"], 0)
            self.assertEqual(result["cycle_progress"]["rejected_cycles"], 1)
            planned = [event for event in events if event["event_type"] == "M6_CYCLE_PLANNED"]
            self.assertEqual([event["payload"]["base_hash"] for event in planned],
                             [planned[0]["payload"]["base_hash"]] * 2)
            self.assertFalse(any(event["cycle_id"] == 0 and event["state_to"] == "GATES_PASSED"
                                 for event in events))
            dossiers = [path for path in dossiers if path.name != rejected["payload"]["candidate_id"]]
        dossier, = dossiers
        candidate = attempt / "versions/challengers" / dossier.name / "latex-source/paper.tex"
        self.assertEqual(candidate.read_bytes(), (dossier / "paper.tex").read_bytes())
        expected = b"We have $1+1=2$." if not with_maintenance and not reject_first else b"An arithmetic identity."
        self.assertIn(expected, candidate.read_bytes())
        self.assertEqual(json.loads((dossier / "receipt.json").read_bytes())["outcome"], "verified")
        certificate = json.loads((dossier / "certificate.json").read_bytes())
        self.assertTrue(albert._certified(certificate, candidate.read_bytes()))
