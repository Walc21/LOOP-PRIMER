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


class WizardNavigationTests(unittest.TestCase):
    """ADR-131: pages, going back and the menu that replaces the end of the program."""
    LUNA, OTHER, REVIEW = "chatgpt/gpt-6-luna", "chatgpt/gpt-6.3-astra", "chatgpt/gpt-5.6-luna"

    def setUp(self):
        self.catalog = [self.LUNA, self.REVIEW, self.OTHER, runner.maintenance_harness.MODEL]
        self.visits, self.commands, self.menus, self.picks = [], [], [], []
        self.outcomes, self.answers = [], []
        self.back = {}  # page -> how many times Esc is pressed there
        self.pick = lambda choices: None
        self.options = SimpleNamespace(amkl_config=None, math_policy=None, formal_cooperation=False, manual_lean=False)

    def visit(self, page, value):
        self.visits.append(page)
        if self.back.get(page):
            self.back[page] -= 1
            raise terminal.Cancelled()
        return value

    def child(self, _screen, _title, arguments, key, *, attempt=None):
        self.commands.append((arguments, key, attempt))
        if arguments[0] == "prepare":
            choices = json.loads(Path(arguments[arguments.index("--luna-models") + 1]).read_bytes())
            self.picks.append(choices)
            return 0, {"attempt_id": f"attempt-{len(self.picks)}", "plan_sha256": "b" * 64,
                       "limits": {"max_calls": 88, "max_tokens": 1000, "max_wall_seconds": 50}}
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def choose(self, _screen, title, lines, options, selected=0):
        self.menus.append((title, lines, options, options[selected]))
        answer = self.answers.pop(0) if self.answers else "Sair"
        return selected if answer is None else next(i for i, label in enumerate(options) if label.startswith(answer))

    def wizard(self, **replacements):
        def pick(_screen, models, choices, **state):
            self.visit("models", None)
            self.shown = (list(models), dict(state["replaced"]), state["rejected"])
            self.pick(choices)
        self.files = []

        def path(_screen, _title, label, suffix, **state):
            self.files.append((label, state["current"], state["change"]))
            return self.visit(label.split()[-1], Path(f"/fixture/{len(self.files)}{suffix}"))
        self.limits = []

        def limit(_screen, label, *, total=False, previous=None):
            self.limits.append(previous)
            return self.visit("total" if total else "without", previous)
        mocks = {
            "configured_key": Mock(return_value="fixture-first-key"),
            "ask_key": lambda _screen, existing=None, **_: self.visit("key", existing),
            "load_preset": Mock(return_value=({}, runner.CyclePolicy(4, 2))), "save_preset": Mock(),
            "stage_latex": Mock(), "ask_path": path, "ask_limit": limit, "pick_models": pick,
            "load_catalog": lambda _screen, _root, key: (list(self.catalog), {}, True, key),
            "run_child": self.child, "choose": self.choose, "show_progress": Mock(return_value=[]), "notice": Mock(),
            "field": lambda *_args, **_kwargs: self.visit("confirm", "INICIAR"), **replacements}
        with ExitStack() as stack:
            for name in ("noecho", "curs_set", "set_escdelay", "flushinp"):
                stack.enter_context(patch.object(terminal.curses, name))
            for name, value in mocks.items():
                stack.enter_context(patch.object(terminal, name, value))
            return terminal.wizard(Mock(), self.options)

    FORWARD = ["key", "models", "manuscrito", "total", "without", "confirm"]

    def test_escape_goes_back_one_page_and_keeps_every_answer(self):
        self.outcomes = [(0, {"status": "complete"})]
        self.back = dict.fromkeys(("models", "manuscrito", "total", "without", "confirm"), 1)
        self.assertEqual(self.wizard(), 0)
        self.assertEqual(self.visits, ["key", "models", "key", "models", "manuscrito", "models", "manuscrito", "total",
                                       "manuscrito", "total", "without", "total", "without", "confirm", "without",
                                       "confirm"])
        self.assertEqual(self.files[-1][1:], (Path("/fixture/2.tex"), False))
        self.assertEqual(set(self.limits), {4, 2})
        self.assertEqual([attempt for arguments, _, attempt in self.commands if arguments[0] == "run"], ["attempt-2"])

    def test_escape_on_the_first_page_leaves_and_names_the_prepared_attempt(self):
        # Forward to the confirmation, then Esc on every page down to the first.
        def visit(page, value):
            self.visits.append(page)
            if "confirm" in self.visits:
                raise terminal.Cancelled()
            return value
        self.visit = visit
        with self.assertRaisesRegex(terminal.Cancelled, "attempt-1"):
            self.wizard()
        self.assertEqual(self.visits, [*self.FORWARD, *reversed(self.FORWARD[:-1])])
        self.assertFalse([1 for arguments, _, _ in self.commands if arguments[0] == "run"])

    def test_every_menu_entry_opens_its_page_and_then_a_new_attempt(self):
        self.outcomes = [(0, {"status": "complete", "action": "PROMOTE"})] * 6
        self.answers = ["Trocar os modelos", "Trocar os documentos", "Reiniciar", "Mudar os limites", "Trocar a chave"]
        self.assertEqual(self.wizard(), 0)
        self.assertEqual(self.visits, [*self.FORWARD, "models", "confirm", "manuscrito", "confirm", "confirm",
                                       "total", "without", "confirm", "key", "models", "confirm"])
        self.assertEqual(self.menus[0][1][0], "Run concluída · decisão PROMOTE")
        self.assertEqual(self.files[-1], ("Arquivo .tex do manuscrito", Path("/fixture/1.tex"), True))
        self.assertEqual([attempt for arguments, _, attempt in self.commands if arguments[0] == "run"],
                         [f"attempt-{number}" for number in range(1, 7)])

    def test_escape_from_a_menu_page_returns_to_the_menu(self):
        self.outcomes = [(2, {"status": "blocked", "cause": "timeout"})]
        self.answers = ["Trocar os modelos", "Reiniciar"]
        original = self.visit

        def visit(page, value):
            if len(self.menus) >= 1:
                self.visits.append(page)
                raise terminal.Cancelled()
            return original(page, value)
        self.visit = visit
        self.assertEqual(self.wizard(), 2)
        self.assertEqual(self.visits, [*self.FORWARD, "models", "confirm"])
        self.assertEqual(len(self.menus), 3)
        self.assertEqual(self.menus[0][3], "Reiniciar a run do zero")
        self.assertIn("timeout", self.menus[0][1][0])

    def test_refusals_suggest_the_page_that_fixes_them(self):
        self.outcomes = [
            (2, {"terminal_correction": {"field": "models", "models": [self.LUNA], "after_dispatch": True}}),
            (2, {"terminal_correction": {"field": "credential", "models": [], "after_dispatch": False}}),
            (0, {"status": "complete"})]
        self.answers = [None, None]
        self.pick = lambda choices: (choices.update(dict.fromkeys(runner.WORKER_ROLES, self.OTHER))
                                     if len(self.picks) == 1 else None)
        self.assertEqual(self.wizard(), 0)
        self.assertEqual([menu[3] for menu in self.menus],
                         ["Trocar os modelos", "Trocar a chave do OmniRoute", "Trocar os modelos"])
        self.assertIn("A chamada anterior pode ter sido contabilizada.", self.menus[0][1])
        # The refused model left the list and was replaced before the page opened (ADR-128).
        self.assertNotIn(self.LUNA, self.picks[1].values())
        self.assertEqual([choices["W11"] for choices in self.picks], [self.LUNA, self.OTHER, self.OTHER])

    def test_a_text_larger_than_the_window_names_the_model_and_the_sizes(self):
        self.outcomes = [(2, {"cause": "x", "terminal_correction": {
            "field": "models", "models": [self.REVIEW], "after_dispatch": False,
            "context": {"needed": 150000, "limit": 128000}}}), (0, {"status": "complete"})]
        self.answers = ["Sair"]
        self.assertEqual(self.wizard(), 2)
        title, lines, _, suggested = self.menus[0]
        self.assertEqual((title, suggested), ("O texto não cabe na janela do modelo", "Trocar os modelos"))
        self.assertIn(f"{self.REVIEW} aceita 128000 tokens e a chamada precisa de cerca de 150000.", lines)

    def test_errors_open_the_menu_instead_of_closing_the_program(self):
        self.outcomes = [terminal.TerminalError("O runner terminou sem relatório."), (0, {"status": "complete"})]
        self.answers = [None, None]
        stage = Mock(side_effect=[None, terminal.IngestionError("codificação inválida"), None])
        self.assertEqual(self.wizard(stage_latex=stage), 0)
        self.assertEqual([menu[3] for menu in self.menus],
                         ["Reiniciar a run do zero", "Trocar os documentos", "Trocar os modelos"])
        self.assertIn("attempt-1", self.menus[0][1][0])
        self.assertIn("codificação inválida", self.menus[1][1][0])

    def test_an_error_on_a_page_opened_by_the_menu_returns_to_the_menu(self):
        self.outcomes = [(0, {"status": "complete"})]
        self.answers = ["Mudar os limites"]
        saves = Mock(side_effect=[None, None, OSError("disco cheio")])
        self.assertEqual(self.wizard(save_preset=saves), 2)
        self.assertEqual(len(self.menus), 2)
        self.assertIn("disco cheio", self.menus[1][1][0])

    def test_maintenance_return_is_a_menu_entry_and_a_fresh_restart_drops_it(self):
        blocked = (2, {"status": "blocked", "maintenance": {
            "status": "diagnosed", "diagnosis": {"reason": "proposta incompleta"},
            "disposition": {"action": "return", "role": "W11", "reviewer": "W21"}}})
        self.outcomes = [blocked, blocked, (0, {"status": "complete"})]
        self.answers = [None, "Reiniciar"]
        self.wizard()
        self.assertTrue(self.menus[0][3].startswith("Refazer a tarefa de W11"))
        self.assertFalse(self.menus[1][3].startswith("Refazer"))
        prepared = [arguments for arguments, _, _ in self.commands if arguments[0] == "prepare"]
        self.assertEqual([arguments[arguments.index("--maintenance-from") + 1] if "--maintenance-from" in arguments
                          else None for arguments in prepared], [None, "attempt-1", None])

    def test_manual_documents_are_pages_too(self):
        self.options.manual_lean = True
        self.outcomes = [(0, {"status": "complete"})] * 2
        self.answers = ["Trocar os documentos"]
        self.wizard()
        self.assertEqual(self.visits[-4:], ["manuscrito", "AMKL", "atestada", "confirm"])
        self.assertTrue(all(change for _, _, change in self.files[-3:]))

    def test_menu_keys_never_leave_with_a_single_stroke(self):
        screen = Mock()
        screen.getmaxyx.return_value = (12, 60)
        options = ["um", "dois", "três", "Sair"]
        with patch.object(terminal, "draw") as draw:
            for keys, expected in ((["\n"], 1), (["\x1b", "\n"], 3), (["3", "\n"], 2),
                                   ([terminal.curses.KEY_DOWN, "\n"], 2), (["9", "x", "\n"], 1)):
                screen.get_wch.side_effect = list(keys)
                self.assertEqual(terminal.choose(screen, "t", ["linha " * 80], options, 1), expected)
            shown = draw.call_args_list[0]
            self.assertIn("> 2. dois", shown.args[2])
            self.assertEqual(shown.args[2][shown.kwargs["highlight"]], "> 2. dois")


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

    def test_enter_keeps_the_file_and_change_opens_the_window(self):
        with self.dialog("exit 1"), patch.object(terminal, "browse_file", return_value="") as browse:
            self.screen.get_wch.side_effect = ["\n"]
            self.assertEqual(self.ask(current=self.tex), self.tex)
            browse.assert_not_called()
            self.screen.get_wch.side_effect = ["\n"]
            self.assertEqual(self.ask(current=self.tex, change=True), self.tex)
            browse.assert_called_once()

    def test_escape_while_typing_returns_to_the_file_menu(self):
        with self.dialog("exit 1"), patch.object(terminal, "field", side_effect=terminal.Cancelled) as field:
            self.screen.get_wch.side_effect = ["d", "\n"]
            self.assertEqual(self.ask(current=self.tex), self.tex)
            field.assert_called_once()


class ModelCatalogAndPickerTests(unittest.TestCase):
    def search(self, models, current, keys, size=(16, 60)):
        screen = Mock()
        screen.getmaxyx.return_value = size
        screen.get_wch.side_effect = list(keys)
        with patch.object(terminal, "draw") as draw:
            chosen = terminal.choose_model_from_catalog(screen, "W11", models, current)
        return chosen, [call.args[2] for call in draw.call_args_list], draw

    def test_search_reaches_the_last_of_a_thousand_models_without_scrolling(self):
        models = [f"p{number}/modelo-{number}" for number in range(999)] + ["zz/claude-opus-5-high"]
        chosen, frames, draw = self.search(models, models[0], [*"OPUS hi", "\n"])
        self.assertEqual(chosen, "zz/claude-opus-5-high")
        self.assertTrue(frames[-1][0].startswith("Buscar: OPUS hi_"))
        self.assertEqual(frames[-1][1], "1 de 1000 modelos")
        self.assertIn("claude-opus-5-high", frames[-1][draw.call_args.kwargs["highlight"]])

    def test_scroll_bar_follows_the_list_and_disappears_when_it_fits(self):
        models = [f"p/m{number}" for number in range(100)]
        curses = terminal.curses
        chosen, frames, _ = self.search(models, models[0], [curses.KEY_END, curses.KEY_HOME, curses.KEY_NPAGE, "\n"])
        self.assertEqual(chosen, "p/m9")
        bars = ["".join(row[-1] for row in frame[2:]) for frame in frames]
        self.assertEqual(bars[0], "█" + "│" * 8)
        self.assertEqual(bars[1], "│" * 8 + "█")
        self.assertEqual({len(row) for row in frames[0][2:]}, {59})
        self.assertEqual(terminal.scrollbar(3, 9, 0), [" "] * 9)

    def test_search_empty_result_clear_and_escape(self):
        models = ["a/um", "a/dois"]
        chosen, frames, _ = self.search(models, "a/dois", [*"xyz", "\n", "\x15", "\n"])
        self.assertEqual(chosen, "a/dois")
        self.assertIn("Nenhum modelo", frames[3][2])
        self.assertIsNone(self.search(models, "a/dois", ["\x1b"])[0])

    def test_mouse_wheel_click_and_bar(self):
        models = [f"p/m{number}" for number in range(100)]
        curses = terminal.curses
        for event, expected in (((0, 5, 7, 0, curses.BUTTON5_PRESSED), "p/m3"),
                                ((0, 5, 7, 0, curses.BUTTON1_PRESSED), "p/m2"),
                                ((0, 58, 13, 0, curses.BUTTON1_PRESSED), "p/m99")):
            with patch.object(curses, "getmouse", return_value=event):
                self.assertEqual(self.search(models, models[0], [curses.KEY_MOUSE, "\n"])[0], expected)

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
