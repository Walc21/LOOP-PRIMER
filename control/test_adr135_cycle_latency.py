"""ADR-135: overlapping calls and cheaper messages must not change what a cycle does."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPOSITORY), str(REPOSITORY / ".prime/agent/skills/article-loop/src")]

from article_loop import gates, pure_cache  # noqa: E402
from article_loop.budget import BudgetIntegrityError, BudgetLedger  # noqa: E402
from article_loop.inference import (  # noqa: E402
    InferenceBackendError, InferenceResult, canonical_bytes, generation_parameter, model_output_schema, visible_json,
)
from article_loop.lanes import LaneCancelled, Lanes  # noqa: E402
from article_loop.model_dispatch import wait_for_model  # noqa: E402
from article_loop.observability import ObservabilityError, StructuredLogger  # noqa: E402
from control import test_local_loopback_full_cycle as full_cycle  # noqa: E402
from control.m13_fixture import remove_fixture  # noqa: E402
from control.test_m131_routed_evaluation import JudgmentBackend  # noqa: E402

runner = full_cycle.runner
HAS_LATEX = all(shutil.which(tool) for tool in ("pdflatex", "pdftoppm", "pdfinfo"))
SOURCE = ("\\documentclass{article}\n\\begin{document}\n"
          "Em aritmética, temos $1+1=2$.\n\\end{document}\n")


class LaneTests(unittest.TestCase):
    def test_waits_overlap_while_local_work_and_delivery_stay_serial(self):
        lanes = Lanes(4)
        together = threading.Barrier(3, timeout=10)
        local, log = [], []

        def task(index):
            def work():
                local.append(index)
                self.assertEqual(local, [index])
                log.append(("prepare", index))
                local.remove(index)
                with lanes.sending():
                    together.wait()
                    time.sleep(0.05 * (3 - index))
                local.append(index)
                self.assertEqual(local, [index])
                local.remove(index)
                lanes.settle()
                log.append(("deliver", index))
                return index * 10
            return work

        self.assertEqual(lanes.run([task(0), task(1), task(2)]), [0, 10, 20])
        self.assertEqual(log, [("prepare", 0), ("prepare", 1), ("prepare", 2),
                               ("deliver", 0), ("deliver", 1), ("deliver", 2)])

    def test_failure_keeps_answers_in_flight_and_stops_later_deliveries(self):
        lanes = Lanes(4)
        sent = threading.Barrier(3, timeout=10)
        failed = threading.Event()
        persisted, delivered = [], []

        def lane(index, error=None):
            def work():
                with lanes.sending():
                    sent.wait()
                    if error is not None:
                        failed.set()
                        raise error
                    self.assertTrue(failed.wait(10))
                    time.sleep(0.05)
                persisted.append(index)
                lanes.settle()
                delivered.append(index)
            return work

        with self.assertRaisesRegex(ValueError, "primeira"):
            lanes.run([lane(0), lane(1, ValueError("primeira")), lane(2)])
        self.assertCountEqual(persisted, [0, 2])
        self.assertEqual(delivered, [0])

    def test_a_lane_that_sent_nothing_is_cancelled(self):
        lanes = Lanes(2)
        waiting = threading.Event()

        def fails():
            with lanes.sending():
                waiting.wait(10)
                raise ValueError("falhou")

        def queued():
            with lanes.waiting():
                waiting.set()
                time.sleep(0.1)
            self.fail("a lane started a call after the failure")

        with self.assertRaisesRegex(ValueError, "falhou"):
            lanes.run([fails, queued])
        self.assertFalse(issubclass(LaneCancelled, Exception))

    def test_width_bounds_each_batch_and_one_lane_uses_the_calling_thread(self):
        lanes = Lanes(2)
        active, peak, threads = [], [], []

        def work():
            with lanes.sending():
                active.append(1)
                peak.append(len(active))
                time.sleep(0.02)
                active.pop()

        lanes.run([work] * 5)
        self.assertEqual(max(peak), 2)
        Lanes(1).run([lambda: threads.append(threading.current_thread())] * 2)
        self.assertEqual(set(threads), {threading.current_thread()})


class ModelSlotTests(unittest.TestCase):
    def test_slots_bound_overlap_and_share_the_serial_queue(self):
        with tempfile.TemporaryDirectory() as sandbox:
            directory = Path(sandbox) / "dispatch"
            busy = []

            def stop_when_waiting():
                if busy:
                    raise ValueError("ocupado")

            def blocked(slots):
                busy.clear()
                with self.assertRaisesRegex(ValueError, "ocupado"):
                    with wait_for_model(directory, "m", stop_when_waiting, on_wait=lambda: busy.append(1), slots=slots):
                        self.fail("model limit ignored")

            with wait_for_model(directory, "m", lambda: None):
                blocked(1)
                with wait_for_model(directory, "chatgpt/m", lambda: None, slots=2):
                    blocked(2)
            with wait_for_model(directory, "m", lambda: None):
                pass


class VisibleTextTests(unittest.TestCase):
    def test_literal_text_is_the_same_value_and_hides_nothing(self):
        value = {"texto": "É ∀ε>0, “ção” 𝔸 \n\t\"\\ \\u00e9", "invisível": "a\u200bb\u202ec\u00a0d\x85\u2028\ud800\U000e0041"}
        text = visible_json(value)
        self.assertEqual(json.loads(text), value)
        self.assertEqual(json.loads(text), json.loads(canonical_bytes(value)))
        self.assertIn("É ∀ε>0, “ção” 𝔸", text)
        for hidden in (r"\u200b", r"\u202e", r"\u00a0", r"\u0085", r"\u2028", r"\ud800", r"\udb40\udc41"):
            self.assertIn(hidden, text)
        self.assertTrue(text.isprintable())
        text.encode("utf-8")


class RememberedCheckTests(unittest.TestCase):
    def test_yaml_and_schema_results_follow_content_and_are_not_shared(self):
        first = pure_cache.yaml_load("a: [1]")
        first["a"].append(2)
        self.assertEqual(pure_cache.yaml_load("a: [1]"), {"a": [1]})
        self.assertEqual(pure_cache.yaml_load("a: [3]"), {"a": [3]})
        pure_cache.check_schema({"type": "string"})
        for _ in range(2):  # A failure is never remembered as a pass.
            with self.assertRaises(pure_cache.jsonschema.SchemaError):
                pure_cache.check_schema({"type": 7})
        calls = []

        def fails():
            calls.append(1)
            raise ValueError

        for _ in range(2):
            with self.assertRaises(ValueError):
                pure_cache.once("adr135-test", fails)
        self.assertEqual(len(calls), 2)

    def test_journals_still_detect_a_change_in_lines_already_checked(self):
        with tempfile.TemporaryDirectory() as sandbox:
            root = Path(sandbox)
            logger = StructuredLogger(root, "run-1")
            ledger = BudgetLedger(root, "run-1", logger=logger)
            for index in range(3):
                with ledger._lock():
                    ledger._append_locked("PROGRESS", idempotency_key=f"p{index}", payload={"improved": True})
            for read, path, error in ((ledger.read_events, ledger.ledger_path, BudgetIntegrityError),
                                      (logger.read_events, logger.path, ObservabilityError)):
                with self.subTest(path=path.name):
                    original = path.read_bytes()
                    events = read()
                    self.assertEqual(len(events), 3)
                    events[0]["payload"]["improved"] = "alterado pelo chamador"
                    self.assertNotEqual(read()[0], events[0])
                    lines = original.splitlines(keepends=True)
                    for changed in (original.replace(b'"sequence":0', b'"sequence":9', 1),
                                    lines[0] + lines[2], b"".join(lines[1:]),
                                    original[:-1]):
                        path.write_bytes(changed)
                        with self.assertRaises(error):
                            read()
                    path.write_bytes(original)
                    self.assertEqual(len(read()), 3)

    def test_font_cache_is_not_used_by_a_source_with_its_own_fonts(self):
        with tempfile.TemporaryDirectory() as sandbox:
            source = Path(sandbox)
            (source / "paper.tex").write_text("x")
            shared = gates._font_cache(source)
            self.assertEqual(shared, gates._font_cache(source))
            self.assertTrue(Path(shared["TEXMFVAR"]).is_dir())
            (source / "sub").mkdir()
            (source / "sub/tcrm1095.MF").write_text("x")
            self.assertEqual(gates._font_cache(source), {})

    @unittest.skipUnless(HAS_LATEX, "requires LaTeX and Poppler")
    def test_a_build_that_writes_fonts_drops_the_shared_cache(self):
        body = "\\documentclass{article}\\begin{document}x\\end{document}\n"
        written = "\\begin{filecontents}[noheader]{other.mf}\nend\n\\end{filecontents}\n"
        with tempfile.TemporaryDirectory() as sandbox:
            candidate = Path(sandbox)
            (candidate / "latex-source").mkdir()
            shared = gates._font_cache(candidate)["TEXMFVAR"]
            for text, kept in ((body, True), (written + body, False)):
                (candidate / "latex-source/paper.tex").write_text(text)
                context = {}
                try:
                    self.assertTrue(gates._check("latex_compile_safe", candidate, candidate, {}, context, 60)[0])
                finally:
                    shutil.rmtree(context["work"])
                self.assertEqual(Path(shared).is_dir(), kept)


@unittest.skipUnless(HAS_LATEX, "requires LaTeX and Poppler")
class OverlappingCycleTests(unittest.TestCase):
    def cycle(self, concurrency, *, cycles=1, fault=None):
        case = full_cycle.LocalLoopbackEntryTests("test_stop_blocks_prepare_before_writing_an_attempt")
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.addCleanup(remove_fixture, case.root)
        for relative in (runner.LUNA_PROFILE, runner.LUNA_GENERATION_CONTRACT):
            (case.root / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / relative, case.root / relative)
        selection = case.root / "models.json"
        shutil.copyfile(REPOSITORY / runner.LUNA_MODELS_FILE, selection)
        staging = case.root / "tex"
        staging.mkdir()
        (staging / "paper.tex").write_text(SOURCE, encoding="utf-8")
        jury, mutex, active = JudgmentBackend(), threading.Lock(), []
        self.calls, self.peak = [], 0
        # No answer arrives before the whole phase was sent, however loaded the machine is.
        together = {} if concurrency == 1 else {"W": threading.Barrier(4, timeout=60),
                                                "j": threading.Barrier(3, timeout=60)}

        def complete(request, target):
            who = request.role_id or request.actor_id
            with mutex:
                active.append(who)
                self.calls.append((request.cycle_id, who, request.system_prompt, request.prompt))
                self.peak = max(self.peak, len(active))
            try:
                if who[0] in together and who not in {"W21", "W22"}:
                    together[who[0]].wait()
                if fault is not None:
                    fault(who)
                if request.actor_kind == "evaluator":
                    with mutex:
                        result = jury.complete(request, target)
                else:
                    result = self.answer(attempt, request)
            finally:
                with mutex:
                    active.remove(who)
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        backend = runner.RemoteOpenAICompatibleBackend
        with (patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              patch.object(runner, "_implementation_sha256", return_value="b" * 64),
              patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              patch.object(backend, "preflight", return_value={"ready": True, "blockers": []}),
              patch.object(backend, "gateway_status", return_value="listed"),
              patch.object(backend, "complete", side_effect=complete)):
            plan = runner.prepare(luna_models=selection, source_dir=staging, context_only=True,
                                  cycle_policy=runner.CyclePolicy(cycles), concurrency=concurrency)
            attempt = runner._attempt_dir(plan["attempt_id"])
            result = runner.run(plan["attempt_id"], approved_plan_sha256=plan["plan_sha256"])
        run_id = "ingest-" + plan["source"]["sha256"]
        self.statuses = [item["status"] for item in BudgetLedger.from_project(
            attempt, run_id, profile=runner.PROFILE, read_only=True)._state_locked()["reservations"].values()]
        journal = (attempt / "state/orchestration" / run_id / "journal.jsonl").read_text().splitlines()
        self.delivered = [event["payload"]["sender_role"] for event in map(json.loads, journal)
                          if event["event_type"] == "RECEIPT" and event["payload"]["sender_role"].startswith("W")]
        return plan, result

    @staticmethod
    def answer(attempt, request):
        schema = model_output_schema(attempt, request)["properties"]
        edit = request.role_id == "W31" and request.cycle_id == 0
        payload = {
            "scope": ["source"], "evidence_locators": ["line:3"], "confidence": 1, "requested_validations": [],
            "patch_or_operations": {"kind": "operations", "operations": [{
                "op": "replace_text", "target": "latex-source/paper.tex",
                "match": "Em aritmética, temos", "value": "Em aritmética elementar, temos",
            }]} if edit else {"kind": "no_op", "justification": "Sem outro ajuste necessário."},
            "risk": {"level": "low", "factors": [], "technical_effect_possible": edit},
            "affected_claims": (list(schema["affected_claims"]["items"]["enum"]) if request.role_id == "W31" else []),
        }
        if "technical_reviews" in schema:
            payload["technical_reviews"] = {key: {"verdict": "approve", "reason": "Preserva o enunciado."}
                                            for key in schema["technical_reviews"]["required"]}
        return InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")

    def messages(self):
        grouped = defaultdict(list)
        for cycle, who, system, prompt in self.calls:
            text = re.sub(r'"context_hash":"[0-9a-f]{64}"|\d{4}-\d\d-\d\dT[\d:.]+Z', "_", system + "\n" + prompt)
            # The published manifest carries its own timestamp, so its hash changes in every attempt.
            text = re.sub(r'(v0001/manifest\.json","sha256":")[0-9a-f]{64}', r"\1_", text)
            grouped[cycle, who].append(text)
        return grouped

    def test_overlapping_cycle_sends_the_same_messages_and_reaches_the_same_decision(self):
        plan, serial = self.cycle(1, cycles=2)
        self.assertEqual((plan["limits"]["max_concurrency"], self.peak), (1, 1))
        self.assertNotIn("concurrency", plan["inference_selection"])
        messages, delivered = self.messages(), self.delivered
        plan, overlapping = self.cycle(None, cycles=2)
        self.assertEqual((plan["limits"]["max_concurrency"], self.peak), (4, 4))
        self.assertEqual(self.messages(), messages)
        self.assertEqual(self.delivered, delivered)
        self.assertEqual(delivered[:4], ["W31", "W11", "W41", "W51"])
        self.assertEqual(set(self.statuses), {"RECONCILED"})
        for result in (serial, overlapping):
            self.assertEqual(result["status"], "complete", result.get("cause"))
            self.assertEqual(result["cycle_progress"]["completed_cycles"], 2)
        self.assertEqual(serial["action"], overlapping["action"])

    def test_a_failed_producer_keeps_the_receipts_of_calls_in_flight(self):
        def fault(who):
            if who == "W11":
                raise InferenceBackendError("BACKEND_FAILURE", "local backend closed the connection", sent=True)
            time.sleep(0.2)

        _, result = self.cycle(None, fault=fault)
        self.assertEqual((result["status"], result["stage"]), ("blocked", "InferenceBackendError"))
        self.assertIn("closed the connection", result["cause"])
        self.assertCountEqual(self.statuses, ["UNCERTAIN", *["RECONCILED"] * 3])
        self.assertEqual(self.delivered, ["W31"])  # What a serial run delivers before W11 fails.

    def test_a_failed_juror_stops_the_second_presentations(self):
        def fault(who):
            if who == "juror-math":
                raise InferenceBackendError("BACKEND_FAILURE", "local backend closed the connection", sent=True)
            if who.startswith("juror"):
                time.sleep(0.2)

        _, result = self.cycle(None, fault=fault)
        self.assertEqual(result["status"], "blocked")
        self.assertIn("closed the connection", result["cause"])
        jurors = [who for _, who, _, _ in self.calls if who.startswith(("juror", "meta"))]
        self.assertCountEqual(jurors, ["juror-math", "juror-contrib", "juror-clarity"])
        self.assertEqual(self.statuses.count("UNCERTAIN"), 1)
        self.assertNotIn("ADMITTED", self.statuses)

    def test_interrupt_waits_for_answers_in_flight_and_starts_nothing_else(self):
        def fault(who):
            if who == "W51":
                os.kill(os.getpid(), signal.SIGINT)
                time.sleep(0.4)

        _, result = self.cycle(None, fault=fault)
        self.assertEqual(result["status"], "blocked")
        self.assertIn("interrupted", result["cause"])
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(self.statuses, ["RECONCILED"] * 4)

    def test_concurrency_is_bounded_and_limited_to_the_tex_review(self):
        for options in ({"concurrency": 0}, {"concurrency": 9}, {"concurrency": True}):
            with self.assertRaisesRegex(runner.LocalCycleError, "concurrency"):
                runner.prepare(context_only=True, luna_models=Path("models.json"), **options)
        with self.assertRaisesRegex(runner.LocalCycleError, "concurrency"):
            runner.prepare(luna_models=Path("models.json"), concurrency=2)
        self.assertEqual(runner._concurrency({}), 1)
        with self.assertRaises(runner.LocalCycleError):
            runner._concurrency({"concurrency": 4})


if __name__ == "__main__":
    unittest.main()
