"""ADR-137: roles get the facts their contract needs, and disjoint edits share the manuscript."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPOSITORY), str(REPOSITORY / "scripts"),
                str(REPOSITORY / ".prime/agent/skills/article-loop/src")]

import amkl_gateway_isolation as isolation  # noqa: E402
from article_loop import role_harness as harness  # noqa: E402
from article_loop.store import IntegrityError  # noqa: E402
from article_loop.synthesis import _conflict_order  # noqa: E402
from control import test_adr135_cycle_latency as latency  # noqa: E402

SOURCE = r"""\documentclass{article}
\newtheorem{teorema}{Teorema}
\begin{document}
\begin{abstract}Resumo.\end{abstract}
\section{Modelo}\label{sec:modelo}
% \section{Comentada}
\begin{teorema}
\label{thm:a}
Para todo $x$, vale \eqref{eq:falta} e \cite{ausente}.
\end{teorema}
\begin{proof}Direta.\end{proof}
\begin{equation}\label{eq:a}x=1\end{equation}
\[ y = 2 \]
\begin{table}\caption{T}\end{table}
Ver \ref{sec:modelo} e \cite{usada}.
\begin{thebibliography}{9}\bibitem{usada} A.\bibitem{sobra} B.\end{thebibliography}
\end{document}
"""


def verdict(hashes, math, outcome="A", locators=("trecho",), scores=({}, {})):
    dimensions = dict.fromkeys(harness._DIMENSION_LABELS, 5)
    return {"content_hashes": list(hashes), "correctness_math_pass": list(math),
            "outcome": "tie" if outcome == "tie" else "winner",
            "winner_neutral_id": None if outcome == "tie" else outcome,
            "dimension_scores": [{**dimensions, **side} for side in scores], "evidence_locators": list(locators)}


class FactTests(unittest.TestCase):
    def test_facts_point_to_the_lines_of_the_manuscript(self):
        self.assertEqual(harness.outline(SOURCE), [
            "Estrutura do manuscrito:", "- line:4 resumo", "- line:5 section: Modelo"])
        self.assertEqual(harness.statements(SOURCE), [
            "Enunciados e provas:", "- line:7 teorema (thm:a)", "- line:11 proof (sem label)"])
        self.assertEqual(harness.equations(SOURCE), [
            "Equações em destaque:", "- line:12 equation (eq:a)", "- line:13 equação \\[ (sem label)"])
        self.assertEqual(harness.floats(SOURCE), ["Figuras e tabelas:", "- line:14 table (sem label)"])
        self.assertEqual(harness.references(SOURCE), [
            "Referências sem label:", "- line:9 eq:falta", "Labels repetidos: nenhum.",
            "Labels sem referência:", "- line:8 thm:a", "- line:12 eq:a",
            "Citações sem entrada:", "- line:9 ausente", "Entradas não citadas:", "- sobra"])

    def test_lists_and_text_are_bounded_and_carry_no_control_characters(self):
        lines = harness._listed("X", ["a\x1b[0m\n# b" + "c" * 500] * 100)
        self.assertEqual(len(lines), harness.MAX_ITEMS + 2)
        self.assertIn("60 omitidos", lines[-1])
        self.assertTrue(all(line.isprintable() and len(line) <= harness.MAX_TEXT + 2 for line in lines))

    def test_jury_defects_follow_the_text_and_not_the_side(self):
        found = harness.jury([
            ("c0002", verdict(("base", "nova"), (False, True), locators=("falta χ₀",))),
            ("c0001", verdict(("velha", "base"), (True, False), locators=("falta χ₀",))),
            ("c0001", verdict(("base", "outra"), (True, False), locators=("erro da outra",))),
            ("c0000", verdict(("velha", "outra"), (False, False), locators=("erro da velha",))),
        ], "base")
        self.assertIn("2 citações em 3 avaliações", found[0])
        self.assertEqual(found[1:], ['- ciclo 2, base atual = A: "falta χ₀"', '- ciclo 1, base atual = B: "falta χ₀"'])
        self.assertEqual(harness.jury([("c0000", verdict(("base", "x"), (True, False)))], "base"), [])

    def test_last_result_reports_only_a_tie_of_the_latest_candidate_on_this_text(self):
        tie = verdict(("base", "nova"), (True, True), "tie", ("igual",))
        won = verdict(("base", "nova"), (True, True), "A")
        found = harness.last_result([("c0003", tie), ("c0003", tie), ("c0003", won)], "base")
        self.assertIn("2 de 3 avaliações", found[0])
        self.assertEqual(found[1:], ['- "igual"'])
        for verdicts in ([], [("c0003", won), ("c0002", tie)],
                         [("c0003", verdict(("outra", "nova"), (True, True), "tie"))]):
            self.assertEqual(harness.last_result(verdicts, "base"), [])

    def test_a_preferred_candidate_that_was_not_promoted_says_where_it_lost(self):
        preferred = verdict(("base", "nova"), (True, True), "B", ("prova o máximo",),
                            ({"proof_completeness": 0}, {"format_integrity": 4}))
        tie = verdict(("base", "nova"), (True, True), "tie", ("igual",))
        found = harness.last_result([("c0002", preferred), ("c0002", preferred), ("c0002", tie)], "base")
        self.assertIn("2 de 3 avaliações", found[0])
        self.assertTrue(found[0].endswith("porque ficou pior em: integridade de formato."), found[0])
        self.assertEqual(found[2:], ['- "prova o máximo"'])
        self.assertFalse(any(char.isdigit() and char not in "23" for char in found[0]))  # No scores.


class RoleHarnessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        champion = self.root / "versions/champion/v0000"
        (champion / "latex-source").mkdir(parents=True)
        (champion / harness.PAPER).write_text(SOURCE, encoding="utf-8")
        (champion / "manifest.json").write_text('{"content_hash": "base"}')
        verdicts = self.root / "state/evaluations/run/c0000-x/verdicts"
        verdicts.mkdir(parents=True)
        (verdicts / "a.json").write_text(json.dumps(verdict(("base", "nova"), (False, False), "tie", ("falta χ₀",))))
        self.state = {"base_hash": "base", "run_id": "run"}

    def test_each_role_gets_what_its_contract_needs(self):
        compiled = {"compiler": ["COMPILADOR"], "pdf": ["PDF"]}
        with patch.object(harness, "_compiled", return_value=compiled) as run:
            box = harness.RoleHarness(self.root)
            texts = {role: box.context(self.state, role) for role in harness.SUPPLIES}
        run.assert_called_once()  # One compilation serves the three S50 roles.
        self.assertEqual(texts["W41"], "")
        for role, text in texts.items():
            with self.subTest(role=role):
                self.assertEqual("falta χ₀" in text and "Erros matemáticos" in text, role[:2] in {"W2", "W3"} or role in {"W71", "W72"})
                self.assertEqual("deram empate" in text, role in {"W11", "W13"})
                self.assertEqual("COMPILADOR" in text, role[:2] == "W5")
                self.assertEqual("PDF" in text.splitlines(), role == "W53")

    def test_a_different_champion_is_refused(self):
        with self.assertRaises(IntegrityError):
            harness.RoleHarness(self.root).context({**self.state, "base_hash": "outra"}, "W11")

    @unittest.skipUnless(latency.HAS_LATEX and shutil.which("pdffonts"), "requires LaTeX and Poppler")
    def test_compiler_and_pdf_facts_come_from_a_real_build(self):
        (self.root / "config").mkdir()
        shutil.copyfile(REPOSITORY / "config/gates.yaml", self.root / "config/gates.yaml")
        paper = self.root / "versions/champion/v0000" / harness.PAPER
        source = SOURCE.replace("{article}\n", "{article}\\usepackage{amsmath,amsthm}\n")
        paper.write_text(source, encoding="utf-8")
        text = harness.RoleHarness(self.root).context(self.state, "W53")
        self.assertIn("Compilação da base atual: concluída.", text)
        self.assertRegex(text, r"LaTeX Warning: .*eq:falta")
        self.assertRegex(text, r"Pages: 1")
        self.assertIn("Fontes não incorporadas: nenhum.", text)
        self.assertNotIn(str(self.root), text)
        paper.write_text(source.replace("Direta.", r"\naoexiste"), encoding="utf-8")
        text = harness.RoleHarness(self.root).context(self.state, "W53")
        self.assertIn("Compilação da base atual: falhou.", text)
        self.assertRegex(text, r"- ! Undefined control sequence\.\n- l\.11 .*naoexiste")
        self.assertIn("PDF da base atual: indisponível.", text)


class ConflictOrderTests(unittest.TestCase):
    def test_department_decides_before_the_id_and_dependencies_come_first(self):
        def item(name, role, *dependencies):
            return {"proposal_id": name, "role_id": role, "dependencies": list(dependencies)}

        proposals = [item("a", "W51"), item("b", "W41"), item("c", "W11"), item("e", "W31"), item("d", "W32"),
                     item("f", "W21", "b")]
        self.assertEqual([p["proposal_id"] for p in _conflict_order(proposals)], ["d", "e", "c", "b", "f", "a"])


@unittest.skipUnless(latency.HAS_LATEX, "requires LaTeX and Poppler")
class HarnessCycleTests(latency.OverlappingCycleTests):
    def test_a_cycle_delivers_the_facts_and_joins_edits_of_two_departments(self):
        original = self.answer

        def answer(attempt, request):
            result = original(attempt, request)
            if request.role_id == "W51" and request.cycle_id == 0:
                payload = json.loads(result.response)
                payload["patch_or_operations"] = {"kind": "operations", "operations": [{
                    "op": "replace_text", "target": "latex-source/paper.tex", "match": "$1+1=2$.", "value": "$1+1=2$!"}]}
                result = type(result)(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")
            self.attempt = attempt
            return result

        with patch.object(self, "answer", answer):
            _, result = self.cycle(None)
        self.assertEqual(result["status"], "complete", result.get("cause"))
        built = list(self.attempt.glob("versions/challengers/*/latex-source/paper.tex"))
        self.assertEqual(len(built), 1)
        self.assertIn("Em aritmética elementar, temos $1+1=2$!", built[0].read_text(encoding="utf-8"))
        prompts = {who: system + prompt for _, who, system, prompt in self.calls}
        self.assertIn("Compilação da base atual: concluída.", prompts["W51"])
        self.assertIn("Estrutura do manuscrito", prompts["W11"])
        for who, prompt in prompts.items():
            if who == "W41" or not who.startswith("W"):  # The jury stays blind to the harness.
                self.assertNotIn("Fatos locais para o seu contrato", prompt, who)


for _name in dir(latency.OverlappingCycleTests):
    if _name.startswith("test_") and _name not in HarnessCycleTests.__dict__:
        setattr(HarnessCycleTests, _name, None)


class RelayInterruptTests(unittest.TestCase):
    CLIENT = """
import signal, socket, sys
stopped = []
signal.signal(signal.SIGINT, lambda *_: stopped.append(1))
with socket.create_connection(("127.0.0.1", 20128)) as link:
    link.sendall(b"pergunta")
    answer = link.recv(100)
print(answer.decode(), len(stopped))
"""

    def interrupted(self, *, bwrap):
        """Ctrl+C while a call waits for its answer, through the real namespace."""
        with socket_server() as server:
            port = server.getsockname()[1]
            launcher = ("import sys, amkl_gateway_isolation as relay\n"
                        + ("relay._unshare_supported = lambda: False\n" if bwrap else "")
                        + "sys.exit(relay.main(sys.argv[1:]))")
            process = subprocess.Popen(
                [sys.executable, "-c", launcher, "--host-port", str(port), "--", sys.executable, "-c", self.CLIENT],
                cwd=REPOSITORY / "scripts", start_new_session=True, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                link, _ = server.accept()
                with link:
                    self.assertEqual(link.recv(100), b"pergunta")
                    os.killpg(process.pid, signal.SIGINT)
                    time.sleep(0.5)
                    link.sendall(b"resposta")
                    output, errors = process.communicate(timeout=20)
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.communicate()
        self.assertEqual((process.returncode, output), (0, "resposta 1\n"), errors)

    @unittest.skipUnless(isolation._unshare_supported() and shutil.which("setpriv"), "requires user namespaces")
    def test_the_answer_in_flight_survives_ctrl_c(self):
        self.interrupted(bwrap=False)

    @unittest.skipUnless(shutil.which("bwrap") and subprocess.run(
        ["bwrap", "--dev-bind", "/", "/", "--unshare-user", "--unshare-net", "true"],
        capture_output=True).returncode == 0, "requires bwrap")
    def test_the_answer_in_flight_survives_ctrl_c_with_bwrap(self):
        self.interrupted(bwrap=True)


def socket_server():
    server = socket.create_server(("127.0.0.1", 0))
    server.settimeout(20)
    return server


if __name__ == "__main__":
    unittest.main()
