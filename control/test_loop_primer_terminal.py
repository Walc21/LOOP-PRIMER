"""Offline acceptance of the terminal's source preparation and stop policy."""
from pathlib import Path
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
import os
import shutil
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

from control.test_local_loopback_full_cycle import REPOSITORY, runner
from article_loop.gateway_evidence import luna_model_group, omniroute_served_models
from scripts import loop_primer_terminal as terminal
from scripts import loop_primer_visualizer as visualizer


def completed(action):
    return {"status": "complete", "state": "CYCLE_COMPLETE", "action": action,
            "audit": {"action": action, "event_tip_sha256": "a" * 64}}


class CycleProgressTests(unittest.TestCase):
    def test_both_limits_only_count_audited_cycles_and_promote_resets_streak(self):
        progress = runner.CycleProgress(runner.CyclePolicy(4, 2))
        first = progress.finish(0, completed("ARCHIVE_PARETO"))
        self.assertEqual(first["cycles_without_champion"], 1)
        promotion = progress.finish(1, completed("PROMOTE"))
        self.assertEqual(promotion["cycles_without_champion"], 0)
        self.assertEqual(promotion["champion_promotions"], 1)
        with self.assertRaisesRegex(ValueError, "audited finalization"):
            progress.finish(2, {"status": "blocked"})
        after = progress.finish(2, completed("CONTINUE_UNCHANGED"))
        self.assertEqual(after["stop_reasons"], [])
        final = progress.finish(3, completed("REJECT"))
        self.assertEqual(final["stop_reasons"], ["max_completed_cycles", "max_cycles_without_champion"])

    def test_rejected_cycle_consumes_a_slot_without_counting_as_a_completion(self):
        progress = runner.CycleProgress(runner.CyclePolicy(2))
        rejected = progress.reject(0, {
            "event_hash": "a" * 64, "cycle_id": 0, "state_to": "CYCLE_REJECTED",
        })
        self.assertEqual(rejected["completed_cycles"], 0)
        self.assertEqual(rejected["stop_reasons"], [])
        final = progress.finish(1, completed("PROMOTE"))
        self.assertEqual(final["rejected_cycles"], 1)
        self.assertEqual(final["completed_cycles"], 1)
        self.assertEqual(final["stop_reasons"], ["max_started_cycles"])

    def test_unlimited_total_can_stop_for_lack_of_champion(self):
        progress = runner.CycleProgress(runner.CyclePolicy(None, 1))
        for cycle_id in range(4):
            self.assertEqual(progress.finish(cycle_id, completed("PROMOTE"))["stop_reasons"], [])
        final = progress.finish(4, completed("REFOCUS_AND_CONTINUE"))
        self.assertEqual(final["completed_cycles"], 5)
        self.assertEqual(final["stop_reasons"], ["max_cycles_without_champion"])

    def test_runner_publishes_the_threshold_and_does_not_dispatch_another_cycle(self):
        source_hash = "c" * 64
        run_id = "ingest-" + source_hash
        plan = {"source": {"sha256": source_hash}, "authorization_reference": "fixture",
                "inference_selection": {}, "limits": {"max_wall_seconds": 60, "max_cycles": None},
                "cycle_policy": {"max_completed_cycles": None, "max_cycles_without_champion": 2}}
        settings = SimpleNamespace(fingerprint="d" * 64, experiment=None, source_claim=None,
                                   targets=(), reductions=())
        orchestrator = SimpleNamespace(bootstrap=AsyncMock(), status=AsyncMock(return_value={"base_hash": "base"}))
        formal = SimpleNamespace(prepare=Mock(return_value={"champion": "v0000", "base_hash": "base"}),
                                 dispatch=AsyncMock(return_value=({"receipts": []}, {})))
        claim = {"claim_id": "claim-fixture", "source_hash": "base"}
        board = Mock()
        board.claims.return_value = {claim["claim_id"]: claim}
        pipeline = Mock()
        pipeline.record_synthesis.return_value = {"event_hash": "a" * 64,
                                                  "payload": {"amkl_publication_sha256": "b" * 64}}
        pipeline.build.return_value = {"candidate_id": "candidate"}
        runtime = Mock()
        runtime.preflight.return_value = {"targets": {}}
        ledger = SimpleNamespace(observe_cost_only=True, limits=SimpleNamespace(max_extra_judgments=0))
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            attempt = Path(directory) / "attempt"
            attempt.mkdir()
            mocks = {
                "ROOT": Path(directory), "plan_digest": Mock(return_value="b" * 64),
                "ingest_legacy_pdf": Mock(return_value={"run_id": run_id}), "ExecutionPolicy": Mock(),
                "DualExecutionAdapter": Mock(), "Orchestrator": Mock(return_value=orchestrator),
                "_activation_inputs": Mock(return_value=(claim, None, None)),
                "BudgetLedger": SimpleNamespace(from_project=Mock(return_value=ledger)),
                "_authorize": Mock(), "ModelRegistry": Mock(), "_backends": Mock(return_value={}),
                "InferenceRuntime": Mock(return_value=runtime), "DualExecutionController": Mock(),
                "OperationalAMKL": Mock(return_value=formal), "M7Pipeline": Mock(return_value=pipeline),
                "DurableStore": Mock(return_value=SimpleNamespace(read_events=Mock(return_value=[]))),
                "revalidate_claims": Mock(), "require_claims": Mock(return_value={"source": claim["claim_id"]}),
                "Blackboard": Mock(return_value=board),
                "run_gates": Mock(return_value={"report_locator": "gates"}),
                "load_policy": Mock(return_value=None), "load_proof_support": Mock(return_value=None),
                "_configured_review": Mock(return_value=({}, None, {})),
                "_complete_cycle": Mock(side_effect=[completed("ARCHIVE_PARETO"), completed("ARCHIVE_PARETO")]),
            }
            for name, value in mocks.items():
                stack.enter_context(patch.object(runner, name, value))
            stack.enter_context(patch("article_loop.policy.load_policy", return_value=({"extra_judgment_limit": 0}, "")))
            deadline = datetime.now(timezone.utc) + timedelta(seconds=60)
            result = runner._run(attempt, plan, settings, deadline, deadline.isoformat(), False)
            self.assertEqual(result["status"], "complete", result)
            self.assertEqual(formal.dispatch.await_count, 2)
            snapshot = json.loads((attempt / runner.CYCLE_PROGRESS).read_bytes())
            self.assertEqual(snapshot, result["cycle_progress"])
            self.assertEqual(snapshot["completed_cycles"], 2)
            self.assertEqual(snapshot["stop_reasons"], ["max_cycles_without_champion"])


class TerminalSettingsTests(unittest.TestCase):
    def test_configured_key_can_be_kept_without_displaying_its_value(self):
        token = "fixture-environment-credential"
        with patch.dict(os.environ, {terminal.API_KEY_ENV: token}), patch.object(terminal, "field", return_value="") as field:
            self.assertEqual(terminal.ask_key(Mock(), terminal.configured_key()), token)
        self.assertNotIn(token, repr(field.call_args))
        self.assertTrue(field.call_args.kwargs["secret"])

    def test_literal_dotenv_key_is_supported_without_shell_expansion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            local = root / ".env"
            with patch.dict(os.environ, clear=True), patch.object(terminal.runner, "ROOT", root):
                local.write_text("export OMNIROUTE_API_KEY='fixture-literal-credential' # comment\n", encoding="utf-8")
                local.chmod(0o600)
                self.assertEqual(terminal.configured_key(), "fixture-literal-credential")
                local.write_text("OMNIROUTE_API_KEY=$(echo unrelated)\n", encoding="utf-8")
                self.assertIsNone(terminal.configured_key())

    def test_preset_round_trips_only_models_and_limits(self):
        choices = json.loads((REPOSITORY / runner.LUNA_MODELS_FILE).read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            terminal.save_preset(root, choices, 3, None)
            terminal.save_preset(root, choices, None, 2)
            path = root / terminal.PRESET
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertEqual(set(json.loads(path.read_bytes())), {"models", "cycle_policy"})
            models, cycles = terminal.load_preset(root)
            self.assertEqual(models, choices)
            self.assertIsNone(cycles.max_completed_cycles)
            self.assertEqual(cycles.max_cycles_without_champion, 2)

    def test_rejections_reopen_only_the_affected_screen_and_require_a_new_start(self):
        first_model = "chatgpt/gpt-6-luna"
        other_model = "chatgpt/gpt-6.3-astra"
        commands = []
        screen = Mock()

        catalog = [first_model, "chatgpt/gpt-5.6-luna", other_model, runner.maintenance_harness.MODEL]
        picks = []

        def pick(_screen, models, choices, **state):
            picks.append((list(models), state["replaced"], state["rejected"]))
            if len(picks) == 2:
                self.assertNotIn(first_model, choices.values())
                choices.update(dict.fromkeys(runner.WORKER_ROLES, other_model))

        def child(_screen, _title, arguments, key, *, attempt=None):
            commands.append((arguments[0], key, attempt))
            if arguments[0] == "prepare":
                self.assertTrue({"--albert-root", "--amkl-config", "--math-policy"}.isdisjoint(arguments))
                self.assertEqual(arguments[arguments.index("--cycle-limit") + 1], "4")
                choices = json.loads(Path(arguments[arguments.index("--luna-models") + 1]).read_bytes())
                self.assertEqual(choices["W11"], first_model if len(commands) == 1 else other_model)
                return 0, {"attempt_id": f"attempt-{len(commands)}", "plan_sha256": "b" * 64,
                           "limits": {"max_calls": 88, "max_tokens": 1000, "max_wall_seconds": 50}}
            if attempt == "attempt-1":
                return 2, {"terminal_correction": {"field": "models", "models": [first_model], "after_dispatch": True}}
            if attempt == "attempt-3":
                return 2, {"terminal_correction": {"field": "credential", "models": [], "after_dispatch": False}}
            return 0, {"status": "complete"}

        with (
            patch.object(terminal.curses, "noecho"), patch.object(terminal.curses, "curs_set"),
            patch.object(terminal, "configured_key", return_value="fixture-first-key"),
            patch.object(terminal, "ask_key", side_effect=["fixture-first-key", "fixture-replacement-key"]) as ask_key,
            patch.object(terminal, "load_preset", return_value=({}, runner.CyclePolicy(4, 2))),
            patch.object(terminal, "save_preset"), patch.object(terminal, "stage_latex"),
            patch.object(terminal, "ask_path", return_value=None),
            patch.object(terminal, "ask_limit", side_effect=[4, 2]) as limits,
            patch.object(terminal, "load_catalog",
                         side_effect=lambda _screen, _root, key: (list(catalog), {}, True, key)),
            patch.object(terminal, "pick_models", side_effect=pick) as picker,
            patch.object(terminal, "run_child", side_effect=child),
            patch.object(terminal, "field", return_value="INICIAR") as confirm,
            patch.object(terminal, "notice"), patch.object(terminal, "show_progress", return_value=[]),
        ):
            self.assertEqual(terminal.wizard(screen, SimpleNamespace(amkl_config=None, math_policy=None,
                                                                     formal_cooperation=False, manual_lean=False)), 0)
        self.assertEqual([call.kwargs["previous"] for call in limits.call_args_list], [4, 2])
        self.assertEqual(picker.call_count, 2)
        # The refused model leaves the list and every worker that used it is replaced (ADR-128).
        self.assertEqual(picks[0], (catalog, {}, ()))
        self.assertEqual(picks[1], (catalog[1:], dict.fromkeys(runner.WORKER_ROLES, first_model), ()))
        self.assertEqual(ask_key.call_count, 2)
        self.assertEqual(confirm.call_count, 3)
        self.assertEqual([attempt for action, _, attempt in commands if action == "run"],
                         ["attempt-1", "attempt-3", "attempt-5"])
        self.assertEqual(commands[-1][1], "fixture-replacement-key")


class SourcePreparationTests(unittest.TestCase):
    def test_stages_only_the_selected_tex(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            stage = root / "stage"
            stage.mkdir()
            pdf, latex = (root / name for name in ("Input manuscript.pdf", "original.tex"))
            pdf.write_bytes(b"%PDF-1.4\n%%EOF\n")
            shutil.copyfile(REPOSITORY / "control/fixtures/artigo-sintetico.tex", latex)
            with self.assertRaisesRegex(terminal.TerminalError, "\\.tex"):
                terminal.stage_latex(stage, pdf)
            terminal.stage_latex(stage, latex)
            self.assertEqual(list(stage.iterdir()), [stage / "paper.tex"])
            self.assertEqual((stage / "paper.tex").read_bytes(), latex.read_bytes())


class FileDialogTests(unittest.TestCase):
    """ADR-129: the real child process, with a stand-in for the desktop window."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.tex = self.root / "meu artigo é este.tex"
        self.tex.write_text("x", encoding="utf-8")
        self.screen = Mock()
        self.screen.getmaxyx.return_value = (30, 110)
        self.keys = []
        self.screen.get_wch.side_effect = lambda: self.keys.pop(0) if self.keys else self.idle()
        for mock in (patch.object(terminal, "draw"), patch.dict(os.environ, {terminal.API_KEY_ENV: "fixture-secret"})):
            mock.start()
            self.addCleanup(mock.stop)

    @staticmethod
    def idle():
        time.sleep(0.01)
        raise terminal.curses.error("no input")

    def dialog(self, script):
        program = self.root / "zenity"
        program.write_text("#!/bin/sh\n" + script, encoding="utf-8")
        program.chmod(0o700)
        return patch.object(terminal, "file_dialog", return_value=str(program))

    def ask(self, **options):
        return terminal.ask_path(self.screen, "t", "Arquivo", ".tex", folder=self.root, strict=True, **options)

    def test_choice_is_returned_and_the_window_never_receives_the_key(self):
        with self.dialog(f"env > '{self.root}/env'; printf '%s\\n' \"$@\" > '{self.root}/args'; echo '{self.tex}'"):
            self.assertEqual(self.ask(), self.tex)
        self.assertNotIn("fixture-secret", (self.root / "env").read_text())
        arguments = (self.root / "args").read_text().splitlines()
        self.assertIn(f"--filename={self.root}/", arguments)
        self.assertIn("--file-filter=Arquivos .tex | *.tex *.TEX", arguments)
        self.screen.timeout.assert_called_with(-1)

    def test_closed_window_can_be_reopened_typed_or_left(self):
        once = f"[ -e '{self.root}/seen' ] && echo '{self.tex}' && exit 0; touch '{self.root}/seen'; exit 1"
        with self.dialog(once), patch.object(terminal, "browse_file", wraps=terminal.browse_file) as browse:
            self.screen.get_wch.side_effect = self.menu("\n")
            self.assertEqual(self.ask(), self.tex)
            self.assertEqual(browse.call_count, 2)
        with self.dialog("exit 1"), patch.object(terminal, "field", return_value=str(self.tex)):
            self.screen.get_wch.side_effect = self.menu("d")
            self.assertEqual(self.ask(), self.tex)
        with self.dialog("exit 1"), self.assertRaises(terminal.Cancelled):
            self.screen.get_wch.side_effect = self.menu("\x1b")
            self.ask()

    def menu(self, key):
        """Answer only the menu: the window poll uses a positive timeout."""
        def read():
            if self.screen.timeout.call_args.args[0] == -1:
                return key
            return self.idle()
        return read

    def test_escape_closes_a_window_left_open(self):
        with self.dialog("exec sleep 30"):
            self.keys = ["\x1b"]
            started = time.monotonic()
            self.assertEqual(terminal.browse_file(self.screen, "t", "Arquivo", ".tex", self.root), "")
        self.assertLess(time.monotonic() - started, 5)

    def test_broken_or_missing_window_falls_back_to_typing(self):
        with self.dialog("exit 255"), patch.object(terminal, "field", return_value=str(self.tex)) as field:
            self.assertEqual(self.ask(), self.tex)
            self.assertIn("não abriu", str(field.call_args))
        with patch.dict(os.environ, {"DISPLAY": "", "WAYLAND_DISPLAY": ""}):
            self.assertIsNone(terminal.file_dialog())
            with patch.object(terminal, "field", return_value=str(self.tex)):
                self.assertEqual(self.ask(), self.tex)

    def test_wrong_extension_and_symlink_are_refused(self):
        link = self.root / "link.tex"
        link.symlink_to(self.tex)
        for name in (self.root / "zenity", link):
            with self.subTest(name=name), self.dialog(f"echo '{name}'"), self.assertRaises(terminal.Cancelled):
                self.screen.get_wch.side_effect = self.menu("\x1b")
                self.ask()


class ModelCatalogAndPickerTests(unittest.TestCase):
    def test_terminal_catalog_contains_all_62_unique_valid_models(self):
        catalog = json.loads((REPOSITORY / terminal.CATALOG).read_bytes())
        self.assertEqual(len(catalog), 62)
        self.assertEqual(len(set(catalog)), 62)
        for model in catalog:
            self.assertTrue(luna_model_group(model))
        for required in (
            "chatgpt/gpt-6-luna-xhigh",
            "chatgpt/gpt-6.1-terra-medium",
            "chatgpt/gpt-6.3-astra-persistent",
            "chatgpt/gpt-5.6-luna-max",
        ):
            self.assertIn(required, catalog)
        self.assertEqual(
            omniroute_served_models("chatgpt/gpt-6.3-astra-persistent"),
            frozenset({"gpt-6.3-astra-persistent", "gpt-6.3-astra"}),
        )

    def test_filter_models_and_catalog_picker_selects_and_applies_groups(self):
        catalog = json.loads((REPOSITORY / terminal.CATALOG).read_bytes())
        luna_xhigh = terminal.filter_models(catalog, "gpt-6-luna xhigh")
        self.assertEqual(luna_xhigh, ["chatgpt/gpt-6-luna-xhigh"])
        terra_med = terminal.filter_models(catalog, "6.1-terra medium")
        self.assertEqual(terra_med, ["chatgpt/gpt-6.1-terra-medium"])

        screen = Mock()
        screen.getmaxyx.return_value = (30, 110)
        # Open catalog ('l'), filter 'gpt-6-luna xhigh', Enter, press 'p' (all workers),
        # move up to meta-reviewer, open catalog (' '), filter '6.1-terra medium', Enter,
        # press 'a' (all evaluation), then Enter to confirm.
        keys = [
            "l", *"gpt-6-luna xhigh", "\n",
            "p",
            terminal.curses.KEY_UP,
            " ", *"6.1-terra medium", "\n",
            "a",
            "\n",
        ]
        screen.get_wch.side_effect = keys
        choices = dict.fromkeys(terminal.ROLE_IDS, catalog[0])
        with patch.object(terminal, "draw"):
            result = terminal.pick_models(screen, catalog, choices)
        for worker in runner.WORKER_ROLES:
            self.assertEqual(result[worker], "chatgpt/gpt-6-luna-xhigh")
        for reviewer in runner.AMKL_REVIEW_ROLES:
            self.assertEqual(result[reviewer], "chatgpt/gpt-6.1-terra-medium")


class AnimatedVisualizerTests(unittest.TestCase):
    def _sample_multicycle_state(self, *, loop_returning=False):
        c1 = visualizer.CycleRecord(
            cycle_index=0, cycle_number=1, state="CYCLE_COMPLETE",
            states=["NEW", "INGESTED", "SOURCE_READY", "CYCLE_PLANNED", "DEPARTMENTS_RUNNING",
                    "SYNTHESIS_READY", "CANDIDATE_BUILT", "GATES_PASSED", "EVALUATED",
                    "DIAGNOSED", "DECIDED", "COMMITTING", "CYCLE_COMPLETE"],
            decision="PROMOTE", champion_before="v0000", champion_after="v0001",
            departments={f"S{i}0": {"status": "ok", "proposals": 1} for i in range(1, 6)},
            gate_passed=True, gate_total=13, calls_done=13, wall_seconds=95.0,
        )
        c2 = visualizer.CycleRecord(
            cycle_index=1, cycle_number=2, state="CYCLE_COMPLETE",
            states=["CYCLE_PLANNED", "DEPARTMENTS_RUNNING", "SYNTHESIS_READY", "CANDIDATE_BUILT",
                    "GATES_PASSED", "EVALUATED", "DIAGNOSED", "DECIDED", "COMMITTING", "CYCLE_COMPLETE"],
            decision="ARCHIVE_PARETO", champion_before="v0001", champion_after="v0001",
            departments={f"S{i}0": {"status": "ok", "proposals": 1} for i in range(1, 6)},
            gate_passed=True, gate_total=13, calls_done=13, wall_seconds=84.0,
        )
        c3 = visualizer.CycleRecord(
            cycle_index=2, cycle_number=3,
            state="CYCLE_COMPLETE" if loop_returning else "DEPARTMENTS_RUNNING",
            states=["CYCLE_PLANNED", "DEPARTMENTS_RUNNING"],
            champion_before="v0001", champion_after="v0001",
            activation={"W11": "RUN", "W12": "FREEZE", "W21": "RUN", "W22": "CHECK", "W31": "RUN"},
            worker_status={"W11": "done", "W21": "done", "W22": "active"},
            departments={"S10": {"status": "ok", "proposals": 1}},
            calls_done=2, in_flight_role="W22", in_flight_model="chatgpt/gpt-6-luna-xhigh",
        )
        stage_states, active_stage, returning = visualizer._stage_map_for_cycle(
            c3, is_running=True, cycle_limit=3 if not loop_returning else 4, execution_status="running",
        )
        return visualizer.LiveState(
            attempt_id="attempt-fixture-001", source_label="paper.tex",
            execution_status="running", elapsed_seconds=215, cycle_limit=3,
            completed_cycles=2, rejected_cycles=0, champion_promotions=1,
            cycles_without_champion=1, current_champion="v0001",
            cycles=[c1, c2, c3], active_cycle_index=2, active_stage=active_stage,
            stage_states=stage_states, doc_location="W22 (Teor./Provas)",
            doc_detail="Inferência ativa · gpt-6-luna-xhigh",
            loop_returning=loop_returning or returning,
            recent_steps=[("12:00:01 [C3] Despachado W22 (gpt-6-luna-xhigh)", "active")],
            total_calls=28, total_tokens=420_000,
        )

    def test_wide_render_shows_full_architecture_animation_and_persistent_cycles(self):
        state = self._sample_multicycle_state()
        frame0 = visualizer.render_plain(state, width=114, height=34, tick=0)
        frame1 = visualizer.render_plain(state, width=114, height=34, tick=1)
        self.assertNotEqual(frame0, frame1)
        for token in (
            "M3 ING", "M00 PLAN", "DEPARTAMENTOS", "SÍNTESE", "MERGE",
            "GATES", "JÚRI M8", "DIAG M9", "DEC M10", "FINAL M10",
            "S10 Estrutural", "S20 Verif.Mat.", "S30 Fortalec.", "S40 Textual", "S50 Formatação",
            "W11", "W22", "W31", "W41", "W51", "J-Math", "Meta-Rev",
            "TRILHA PERSISTENTE DE CICLOS", "C1", "PROMOTE", "C2", "PARETO", "C3", "DOC AQUI",
        ):
            self.assertIn(token, frame0)

    def test_loop_back_and_responsive_sizes_render_cleanly(self):
        state = self._sample_multicycle_state(loop_returning=True)
        wide = visualizer.render_plain(state, width=114, height=30, tick=2)
        self.assertIn("PRÓXIMO CICLO", wide)
        compact = visualizer.render_plain(state, width=78, height=20, tick=3)
        self.assertIn("TRILHA DE CICLOS", compact)
        tiny = visualizer.render_plain(state, width=48, height=10, tick=1)
        self.assertIn("LOOP-PRIMER", tiny)
        ansi = visualizer.render_ansi(state, width=114, height=30, tick=0)
        self.assertIn("\x1b[", ansi)
