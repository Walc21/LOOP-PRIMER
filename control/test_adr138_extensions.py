"""ADR-138: agents may ask for work, and a saturated text grows with related subjects."""
from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPOSITORY), str(REPOSITORY / ".prime/agent/skills/article-loop/src")]

from article_loop import related_research as research  # noqa: E402
from article_loop.arithmetic import equalities, evaluate  # noqa: E402
from article_loop.dynamic_tasks import MAX_OPEN, TaskRegister  # noqa: E402
from article_loop.extensions import ExtensionPolicy, load, model_fields  # noqa: E402
from article_loop.inference import (  # noqa: E402
    InferenceResult, _normalize_worker_payload, generation_parameter, model_output_schema,
)
from article_loop.saturation import Saturation, unfinished, word_change  # noqa: E402
from article_loop.store import IntegrityError  # noqa: E402
from control import test_local_loopback_full_cycle as full_cycle  # noqa: E402
from control.m13_fixture import remove_fixture  # noqa: E402
from control.test_m131_routed_evaluation import JudgmentBackend  # noqa: E402

from scripts import loop_primer_terminal as terminal  # noqa: E402
from scripts import loop_primer_visualizer as visualizer  # noqa: E402

runner = full_cycle.runner
HAS_LATEX = all(shutil.which(tool) for tool in ("pdflatex", "pdftoppm", "pdfinfo"))
RUN = "ingest-" + "a" * 64
SOURCE = ("\\documentclass{article}\n\\begin{document}\n"
          "Em aritmética, temos $1+1=2$ para números inteiros.\n\\end{document}\n")
FOUND = {"url": "https://example.org/peano/", "title": "Peano axioms & arithmetic",
         "snippet": "The Peano axioms define the arithmetic of natural numbers."}


class ArithmeticTests(unittest.TestCase):
    def test_numeric_chains_are_decided_exactly(self):
        source = ("$20^2+21^2=400+441=841=29^2$\n\\[ 2(3)(4) = 25 \\] % $1+1=3$\n"
                  "\\begin{align} \\frac{2520}{2} &= 1260 \\\\ m(m+n) &= 1260 \\end{align}")
        self.assertEqual(equalities(source), [
            (1, "20^2+21^2 = 400+441", True), (1, "400+441 = 841", True), (1, "841 = 29^2", True),
            (2, "2(3)(4) = 25", False), (3, "\\frac{2520}{2} & = 1260", True)])

    def test_what_is_not_plainly_numeric_is_left_alone(self):
        for text in ("x+1", "2^10", "1.260", "1/0", "2^{1000}", "10^{64}^{9}", "9^{9^{9}}", "", "2 3", "1" * 500):
            self.assertIsNone(evaluate(text), text)
        self.assertEqual(equalities("$x \\neq 3+1 = 4$ e $a \\le 2+2$ e $3 = 5$"), [])


class TaskRegisterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        (Path(self.temp.name) / "state").mkdir()
        self.tasks = TaskRegister(self.temp.name, RUN)

    @staticmethod
    def request(role="W31", quote="temos $1+1=2$", goal="Justifique a soma."):
        return {"role_id": role, "quote": quote, "goal": goal, "acceptance": "A soma tem justificativa."}

    @staticmethod
    def proposal(kind="operations", **fields):
        return {"patch_or_operations": {"kind": kind, "justification": "Não procede."}, **fields}

    def test_only_tasks_bound_to_the_text_and_to_a_valid_role_exist(self):
        document = self.tasks.begin(0, "b" * 64, SOURCE, {"W71": {"task_requests": [
            self.request(), self.request(goal="Outra redação"), self.request(quote="não existe"), self.request("W21")]}})
        self.assertEqual([task["role_id"] for task in document["open"]], ["W31"])
        self.assertEqual([item["reason"] for item in document["dropped"]], [
            "já existe tarefa para este papel e trecho", "o trecho citado não está no manuscrito",
            "o papel não recebe tarefas"])
        self.assertEqual(self.tasks.analysts("b" * 64), ())
        self.assertEqual(self.tasks.analysts("c" * 64), ("W71", "W72"))

    def test_open_tasks_are_bounded(self):
        source = " ".join(f"trecho{index}." for index in range(40))
        roles = ("W11", "W12", "W13", "W23", "W31", "W32")
        document = self.tasks.begin(0, "b" * 64, source, {"W71": {"task_requests": [
            self.request(roles[index % 6], f"trecho{index}.") for index in range(40)]}})
        self.assertEqual(len(document["open"]), MAX_OPEN)
        self.assertTrue(all(len(self.tasks.orders(role)) <= 3 for role in roles))

    def test_every_task_ends(self):
        base = "b" * 64
        self.tasks.begin(0, base, SOURCE, {"W72": {"task_requests": [
            self.request(), self.request("W23"), self.request("W51", "\\end{document}")]}})
        self.tasks.finish(0, base, "REJECT", {"W31": self.proposal(), "W23": self.proposal("no_op")})
        self.assertEqual([task["status"] for task in self.tasks.closed], ["declined"])
        self.tasks.begin(1, base, SOURCE, {})
        self.tasks.finish(1, base, "CANDIDATE_REJECTED", {"W31": self.proposal()})
        self.assertEqual({task["deliveries"] for task in self.tasks.open}, {1})
        self.tasks.begin(2, base, SOURCE, {})
        self.tasks.finish(2, base, "REJECT", {"W31": self.proposal()})
        self.assertEqual([task["status"] for task in self.tasks.closed], ["declined", "exhausted", "exhausted"])
        self.assertFalse(self.tasks.outstanding)

    def test_closing_needs_a_literal_passage_of_the_new_text(self):
        base, new = "b" * 64, SOURCE.replace("inteiros", "inteiros, por definição")
        self.tasks.begin(0, base, SOURCE, {"W71": {"task_requests": [
            self.request(), self.request("W32", "para números inteiros")]}})
        first, second = (task["id"] for task in self.tasks.open)
        self.tasks.finish(0, base, "PROMOTE", {"W31": self.proposal()})
        self.assertEqual(self.tasks.analysts("c" * 64), ("W71", "W72", "W73"))
        document = self.tasks.begin(1, "c" * 64, new, {"W73": {"task_closures": [
            {"task_id": first, "status": "resolved", "quote": "inventado"},
            {"task_id": second, "status": "resolved", "quote": "inteiros, por definição"}]}})
        self.assertEqual([task["id"] for task in document["open"]], [first])
        self.assertEqual(document["closed"][0]["evidence"], "inteiros, por definição")

    def test_producers_ask_once_per_text(self):
        base = "b" * 64
        self.tasks.begin(0, base, SOURCE, {})
        self.tasks.finish(0, base, "REJECT", {"W11": self.proposal(task_requests=[self.request()])})
        self.assertTrue(self.tasks.outstanding)
        self.assertEqual([task["author"] for task in self.tasks.begin(1, base, SOURCE, {})["open"]], ["W11"])
        self.tasks.finish(1, base, "REJECT", {
            "W31": self.proposal("no_op", task_requests=[self.request("W23")])})
        self.assertFalse(self.tasks.outstanding)


class ResearchTests(unittest.TestCase):
    def test_queries_never_carry_private_or_verbatim_text(self):
        self.assertEqual(research.safe_query("integer right triangles\nperimeter", SOURCE),
                         "integer right triangles perimeter")
        for query in ("a", "pythagorean", "mail person@example.org now", "see https://example.org page",
                      "file /home/person/paper notes", "account 12345678 number", "x" * 161,
                      "Em aritmética, temos $1+1=2$ para números inteiros"):
            self.assertIsNone(research.safe_query(query, SOURCE), query)
        copied = "um dois tres quatro cinco seis sete oito nove"
        self.assertIsNone(research.safe_query(copied, "antes " + copied + " depois"))

    def test_sources_are_deduplicated_ranked_and_kept_https(self):
        answers = {"keenable-search": [], "duckduckgo-free": [
            {"url": "https://example.org/cooking", "title": "Bread", "snippet": "Flour and water."},
            {**FOUND, "snippet": "aritmética dos números inteiros"}, {**FOUND, "url": "https://EXAMPLE.org/peano#x"},
            {**FOUND, "url": "http://example.org/insecure"}, {**FOUND, "url": "https://u:p@example.org/x"}]}
        evidence = research.collect([{"query": "peano arithmetic axioms", "topic": "Peano", "relation": "method"}],
                                    SOURCE, search=lambda query, provider: answers[provider])
        self.assertEqual([item["url"] for item in evidence["sources"]],
                         ["https://example.org/peano", "https://example.org/cooking"])
        self.assertEqual(evidence["queries"][0]["provider"], "duckduckgo-free")

    def test_an_unavailable_search_is_recorded_and_finds_nothing(self):
        def down(query, provider):
            raise research.SearchUnavailable("http_503")

        evidence = research.collect([{"query": "peano arithmetic axioms", "topic": "Peano", "relation": "method"}],
                                    SOURCE, search=down)
        self.assertEqual(evidence["sources"], [])
        self.assertEqual(evidence["queries"][0]["errors"], ["keenable-search: http_503", "duckduckgo-free: http_503"])

    def test_the_closest_subjects_with_sources_are_chosen(self):
        evidence = research.collect([{"query": "peano arithmetic axioms", "topic": "Peano", "relation": "method"}],
                                    SOURCE, search=lambda query, provider: [FOUND])
        source, = evidence["sources"]

        def topic(title, proximity, **changes):
            return {"title": title, "relation": "method", "proximity": proximity, "reason": "Fundamenta a soma.",
                    "anchor": "números inteiros", "source_ids": [source["id"]], **changes}

        chosen, dropped = research.select(
            [topic("Anéis comutativos", 2), topic("Axiomas de Peano", 5), topic("Grupos abelianos", 3),
             topic("Sem fonte", 5, source_ids=["s-" + "0" * 12]), topic("Já tentado antes", 5)],
            evidence, SOURCE, limit=2, known=["antes, já tentado"])
        self.assertEqual([item["title"] for item in chosen], ["Axiomas de Peano", "Grupos abelianos"])
        self.assertEqual([item["title"] for item in dropped], ["Sem fonte", "Já tentado antes", "Anéis comutativos"])

    def test_an_insertion_keeps_the_text_and_cites_only_frozen_entries(self):
        sources = [{"id": "s-0123456789ab", "title": "Peano axioms & arithmetic", "url": "https://example.org/a_b"}]
        (key, entry), = research.references(sources).items()
        self.assertEqual(entry, "\\bibitem{rel-0123456789ab} Peano axioms \\& arithmetic. "
                                "\\texttt{https://example.org/a\\_b}.")

        address = [{"id": "s-1", "title": "example.org/a_b.pdf", "url": "https://example.org/a_b.pdf"}]
        self.assertEqual(research.references(address)["rel-1"],
                         "\\bibitem{rel-1} \\texttt{https://example.org/a\\_b.pdf}.")

        def proposal(value, *, match="\\end{document}", technical=True, op="replace_text"):
            return {"patch_or_operations": {"kind": "operations", "operations": [
                {"op": op, "target": research.PAPER, "match": match, "value": value}]},
                "risk": {"technical_effect_possible": technical}}

        text = f"Veja \\cite{{{key}}}.\n\\begin{{thebibliography}}{{1}}\n{entry}\n\\end{{thebibliography}}\n"
        self.assertIsNone(research.insertion_defect(proposal(text + "\\end{document}"), SOURCE, sources))
        for value, options in (
                (text, {}), (text + "\\end{document}", {"technical": False}), (text + "\\end{document}", {"op": "replace"}),
                ("Sem fonte.\n\\end{document}", {}),
                (text.replace("Peano axioms", "Outra obra") + "\\end{document}", {}),
                (text + "Ver https://example.org/outro\n\\end{document}", {}),
                (text + "Ver \\cite{inventada}.\n\\end{document}", {})):
            self.assertIsNotNone(research.insertion_defect(proposal(value, **options), SOURCE, sources), (value, options))
        self.assertIsNotNone(research.insertion_defect(proposal(text + "\\end{document}"), SOURCE, []))


class SaturationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        (Path(self.temp.name) / "state").mkdir()
        self.saturation = Saturation(self.temp.name, RUN, ExtensionPolicy(related_research=True, max_expansions=1))

    def finish(self, cycle, action, *, change=None, jury=(), outstanding=False, **options):
        self.saturation.finish(cycle, action, change=change, jury=jury, outstanding=outstanding, **options)
        return self.saturation.quiet

    def test_only_quiet_cycles_in_a_row_saturate_the_text(self):
        self.assertEqual(self.finish(0, "REJECT"), 1)
        self.assertEqual(self.finish(1, "PROMOTE", change=0.2), 0)
        self.assertEqual(self.finish(2, "PROMOTE", change=0.01), 1)
        self.assertEqual(self.finish(3, "CANDIDATE_REJECTED"), 0)
        self.assertEqual(self.finish(4, "REJECT", jury=["jury_reproved_text"]), 0)
        self.assertEqual(self.finish(5, "REJECT", outstanding=True), 0)
        self.finish(6, "REJECT")
        self.assertEqual(self.saturation.next_cycle, "improvement")
        self.finish(7, "CONTINUE_UNCHANGED")
        self.assertEqual(self.saturation.next_cycle, "expansion")

    def test_an_expansion_restarts_the_count_or_ends_the_run(self):
        expansion = {"topics": ["Axiomas de Peano"], "sources": ["https://example.org/peano"]}
        self.finish(0, "REJECT"), self.finish(1, "REJECT")
        self.finish(2, "PROMOTE", change=0.01, expansion=expansion)
        self.assertEqual((self.saturation.next_cycle, self.saturation.tried), ("improvement", ["Axiomas de Peano"]))
        self.finish(3, "REJECT"), self.finish(4, "REJECT")
        self.assertEqual(self.saturation.next_cycle, "stop")

    def test_votes_and_word_change(self):
        def verdict(math=(True, True), proof=(5, 5), winner=None):
            return {"content_hashes": ["b", "c"], "correctness_math_pass": list(math), "winner_neutral_id": winner,
                    "dimension_scores": [{"proof_completeness": score} for score in proof]}

        def labels(*verdicts, promoted=False):
            return unfinished([("c0001", item) for item in verdicts] + [("c0000", verdict((False, False)))] * 9,
                              1, "b", promoted)

        self.assertEqual(labels(), [])
        self.assertEqual(labels(verdict(), verdict()), [])
        wrong, open_problem = verdict(math=(False, True)), verdict(proof=(0, 5), winner="B")
        self.assertEqual(labels(wrong, wrong, verdict()), ["jury_reproved_text"])
        self.assertEqual(labels(wrong, verdict()), [])  # Half of the jury is not a majority.
        self.assertEqual(labels(open_problem, open_problem, verdict()),
                         ["jury_found_text_incomplete", "jury_preferred_candidate"])
        self.assertEqual(labels(open_problem, open_problem, promoted=True), [])  # The answer is now in the text.
        self.assertEqual(labels(verdict(proof=(0, 1), winner="B"), promoted=True), ["jury_found_text_incomplete"])
        self.assertEqual(word_change("a b c", "a  b\nc"), 0)
        self.assertGreater(word_change("a b c", "a b c d e f"), 0.3)


class PolicyTests(unittest.TestCase):
    def test_policy_is_strict_and_absent_by_default(self):
        self.assertIsNone(load(REPOSITORY))
        with self.assertRaises(ValueError):
            ExtensionPolicy(dynamic_tasks=1)
        with self.assertRaises(ValueError):
            ExtensionPolicy.from_document(ExtensionPolicy().document())
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "config").mkdir()
            (Path(folder) / "config/extensions.json").write_text('{"version": 1}')
            with self.assertRaises(IntegrityError):
                load(folder)

    def test_each_role_fills_only_its_own_fields(self):
        policy = ExtensionPolicy(dynamic_tasks=True, related_research=True)
        self.assertEqual({role: model_fields(policy, role) for role in ("W21", "W31", "W41", "W61", "W62", "W63", "W73")}, {
            "W21": (), "W31": ("task_requests",), "W41": (), "W61": ("research_queries",),
            "W62": ("related_topics",), "W63": (), "W73": ("task_closures",)})
        self.assertEqual(model_fields(ExtensionPolicy(related_research=True), "W31"), ())

    def test_a_long_explanation_does_not_discard_a_review_or_a_task(self):
        text = {"type": "string", "maxLength": 20}
        schema = {"properties": {
            "patch_or_operations": {},
            "technical_reviews": {"properties": {"r1": {"properties": {"verdict": {}, "reason": text}}}},
            "task_requests": {"items": {"properties": {"quote": text, "goal": text, "acceptance": text}}}}}
        payload = {"technical_reviews": {"r1": {"verdict": "approve", "reason": "a" * 30}},
                   "task_requests": [{"quote": "q" * 30, "goal": "curto", "acceptance": "b" * 30}, "solto"]}
        notes = []
        _normalize_worker_payload(payload, schema, "W22", notes)
        self.assertEqual(notes, ["technical_reviews", "task_requests"])
        self.assertEqual(payload["technical_reviews"], {"r1": {"verdict": "approve", "reason": "a" * 19 + "…"}})
        # A quotation is evidence: it is never cut, so the validator still refuses it.
        self.assertEqual(payload["task_requests"],
                         [{"quote": "q" * 30, "goal": "curto", "acceptance": "b" * 19 + "…"}, "solto"])
        notes.clear()
        _normalize_worker_payload(payload, schema, "W22", notes)
        self.assertEqual(notes, [])

    def test_command_line_builds_the_policy(self):
        self.assertIsNone(runner.extension_policy(False, False))
        self.assertEqual(runner.extension_policy(True, True, 1, 3),
                         ExtensionPolicy(dynamic_tasks=True, related_research=True, saturation_cycles=1, max_expansions=3))
        with self.assertRaisesRegex(runner.LocalCycleError, "related research"):
            runner.extension_policy(True, False, 1)
        with self.assertRaisesRegex(runner.LocalCycleError, "context-only"):
            runner.prepare(luna_models=Path("models.json"), extensions=ExtensionPolicy(dynamic_tasks=True))


class TerminalTests(unittest.TestCase):
    def test_the_terminal_turns_both_extensions_on_unless_told_otherwise(self):
        def arguments(**options):
            return terminal.extension_arguments(SimpleNamespace(**options))

        self.assertEqual(arguments(), ["--dynamic-tasks", "--related-research"])
        self.assertEqual(arguments(no_dynamic_tasks=True, saturation_cycles=1, max_expansions=3),
                         ["--related-research", "--saturation-cycles", "1", "--max-expansions", "3"])
        self.assertEqual(arguments(no_dynamic_tasks=True, no_related_research=True, saturation_cycles=1), [])

    def test_a_selection_of_nineteen_roles_still_serves(self):
        base = {role: "agy/" + role for role in set(terminal.ROLE_IDS) - set(runner.EXTENSION_ROLES)}
        models = terminal.with_extension_models(base)
        self.assertEqual((len(base), set(models)), (19, set(terminal.ROLE_IDS)))
        self.assertEqual(models["W63"], models[runner.EXTENSION_MODEL_FALLBACK["W63"]])
        self.assertEqual(terminal.with_extension_models({**base, "W63": "agy/x"})["W63"], "agy/x")

    def test_the_panel_shows_an_extension_only_in_its_cycle(self):
        cycle = visualizer.CycleRecord(cycle_index=0, cycle_number=1)
        self.assertEqual(visualizer._extension_summary(cycle, "*"), "")
        cycle.activation.update({"S60": "RUN", "W61": "RUN", "W62": "RUN", "W63": "RUN"})
        shown = visualizer._extension_summary(cycle, "*")
        self.assertTrue(all(text in shown for text in ("S60", "W61", "W62", "W63")), shown)
        self.assertNotIn("S70", shown)
        self.assertEqual(visualizer._packages(visualizer.CycleRecord(cycle_index=0, cycle_number=1)), 5)
        cycle.activation.update({"S20": "RUN", "S10": "FREEZE"})
        self.assertEqual(visualizer._packages(cycle), 2)


@unittest.skipUnless(HAS_LATEX, "requires a LaTeX installation")
class ExtendedCycleTests(unittest.TestCase):
    """Complete runs with a scripted gateway and a scripted search."""

    def run_loop(self, policy, *, cycles, answers, prefers, found=(FOUND,)):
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
        jury, mutex = JudgmentBackend(), threading.Lock()
        self.calls, self.searches = [], []

        def judge(payload):
            """Vote for the text that carries the preferred mark, wherever it is shown."""
            if "outcome" not in payload:
                return
            shown = jury.calls[-1].prompt.split("UNTRUSTED_DATA=", 1)[1].rsplit("\nEND_UNTRUSTED_DATA", 1)[0]
            files = {item["neutral_id"]: str(item["files"]) for item in json.loads(shown)["candidates"]}
            marked = [prefers in files[side] for side in "AB"]
            payload.update(evidence_locators=["A/document_0000.tex"])
            if marked[0] == marked[1]:
                payload.update(outcome="tie", winner_neutral_id=None)
                payload["dimension_scores"] = [payload["dimension_scores"][0]] * 2
            elif marked[0]:
                payload.update(winner_neutral_id="A", dimension_scores=payload["dimension_scores"][::-1])
            for scores in payload["dimension_scores"]:
                scores["correctness_math"] = 5

        jury.mutate = judge

        def complete(request, target):
            with mutex:
                self.calls.append(request)
                if request.actor_kind == "evaluator":
                    result = jury.complete(request, target)
                else:
                    result = self.answer(attempt, request, answers)
            return replace(result, served_model=target.model.removeprefix("chatgpt/"), provider_cost="0",
                           provider_currency="USD", wire_output_parameter=generation_parameter(target))

        def search(query, provider):
            self.searches.append((query, provider))
            return list(found)

        backend = runner.RemoteOpenAICompatibleBackend
        with (patch.dict(os.environ, {"OMNIROUTE_API_KEY": "fixture-only-no-provider"}),
              patch.object(runner, "_implementation_sha256", return_value="b" * 64),
              patch.object(runner, "inspect_luna_catalog", return_value={"catalog_status": "listed"}),
              patch.object(backend, "preflight", return_value={"ready": True, "blockers": []}),
              patch.object(backend, "gateway_status", return_value="listed"),
              patch.object(research, "gateway_search", side_effect=search),
              patch.object(backend, "complete", side_effect=complete)):
            self.plan = runner.prepare(luna_models=selection, source_dir=staging, context_only=True,
                                       cycle_policy=runner.CyclePolicy(cycles), extensions=policy)
            attempt = self.attempt = runner._attempt_dir(self.plan["attempt_id"])
            result = runner.run(self.plan["attempt_id"], approved_plan_sha256=self.plan["plan_sha256"])
        self.assertEqual(result["status"], "complete", result.get("cause"))
        return result

    @staticmethod
    def answer(attempt, request, answers):
        schema = model_output_schema(attempt, request)["properties"]
        payload = {
            "scope": ["source"], "evidence_locators": ["line:3"], "confidence": 1, "requested_validations": [],
            "patch_or_operations": {"kind": "no_op", "justification": "Sem outro ajuste necessário."},
            "risk": {"level": "low", "factors": [], "technical_effect_possible": False}, "affected_claims": [],
            **{field: [] for field in ("task_requests", "task_closures", "research_queries", "related_topics")
               if field in schema},
        }
        if "technical_reviews" in schema:
            payload["technical_reviews"] = {key: {"verdict": "approve", "reason": "Preserva o enunciado."}
                                            for key in schema["technical_reviews"]["required"]}
        payload.update(answers.get(request.role_id, lambda request: {})(request))
        if request.role_id in {"W31", "W32", "W33"} and payload["patch_or_operations"]["kind"] != "no_op":
            payload["affected_claims"] = list(schema["affected_claims"]["items"]["enum"])
        return InferenceResult(json.dumps(payload), 50, 10, 0, True, finish_reason="stop")

    @staticmethod
    def edit(match, value):
        return {"patch_or_operations": {"kind": "operations", "operations": [
            {"op": "replace_text", "target": "latex-source/paper.tex", "match": match, "value": value}]}}

    def documents(self, name):
        paths = sorted((self.attempt / "state/formal").glob(f"*/cycles/c*/{name}"))
        return [json.loads(path.read_bytes()) for path in paths]

    def called(self, cycle):
        return {request.role_id for request in self.calls if request.cycle_id == cycle and request.role_id}

    def champion(self):
        name = json.loads((self.attempt / "versions/champion/current.json").read_bytes())["candidate_id"]
        return (self.attempt / "versions/champion" / name / "latex-source/paper.tex").read_text(encoding="utf-8")

    def test_a_requested_task_reaches_its_role_and_is_closed_on_the_new_text(self):
        quote = "para números inteiros"

        def closes(request):
            identifier = request.prompt.split('"id": "')[1].split('"')[0]
            return {"task_closures": [{"task_id": identifier, "status": "resolved", "quote": "MARCA"}]}

        result = self.run_loop(ExtensionPolicy(dynamic_tasks=True), cycles=2, prefers="MARCA", answers={
            "W71": lambda request: {"task_requests": [
                {"role_id": "W13", "quote": quote, "goal": "Diga onde a conta vale.", "acceptance": "Há a marca."},
                {"role_id": "W13", "quote": "trecho inventado", "goal": "Nada", "acceptance": "Nada"}]}
            if request.cycle_id == 0 else {},
            "W13": lambda request: self.edit(quote, quote + " MARCA") if "Há a marca." in request.prompt else {},
            "W73": closes})
        self.assertEqual(result["cycle_progress"]["champion_promotions"], 1)
        self.assertIn("MARCA", self.champion())
        self.assertEqual(self.called(0), {"W71", "W72", "W13", "W11", "W31", "W41", "W51"})
        self.assertEqual(self.called(1), {"W71", "W72", "W73", "W11", "W31", "W41", "W51"})
        first, second = self.documents("dynamic-tasks.json")
        self.assertEqual([len(first["open"]), len(first["dropped"])], [1, 1])
        self.assertEqual([(task["status"], task["evidence"]) for task in second["closed"]], [("resolved", "MARCA")])
        self.assertEqual(self.documents("saturation.json"), [])

    def test_a_saturated_text_grows_with_a_cited_subject_and_then_stops(self):
        def topics(request):
            identifier = request.prompt.split('"id": "s-')[1].split('"')[0]
            return {"related_topics": [{"title": "Axiomas de Peano", "relation": "method", "proximity": 5,
                                        "reason": "Fundamenta a soma.", "anchor": "números inteiros",
                                        "source_ids": ["s-" + identifier]}]}

        def inserts(request):
            entry = next(line for line in request.prompt.splitlines() if line.startswith("\\bibitem{rel-"))
            key = entry.split("{")[1].split("}")[0]
            return self.edit("\\end{document}",
                             f"\\section{{Assuntos relacionados}}\nOs axiomas de Peano fundamentam a soma "
                             f"\\cite{{{key}}}.\n\\begin{{thebibliography}}{{1}}\n{entry}\n\\end{{thebibliography}}\n"
                             "\\end{document}")

        policy = ExtensionPolicy(related_research=True, saturation_cycles=1, max_expansions=1)
        result = self.run_loop(policy, cycles=6, prefers="Peano", answers={
            "W61": lambda request: {"research_queries": [
                {"query": "peano arithmetic axioms", "topic": "Peano", "relation": "method"},
                {"query": "write to person@example.org", "topic": "Endereço", "relation": "method"}]},
            "W62": topics, "W63": inserts})
        self.assertEqual(result["cycle_progress"]["stop_reasons"], ["document_saturated"])
        self.assertEqual(result["cycle_progress"]["completed_cycles"], 3)
        self.assertEqual(self.searches, [("peano arithmetic axioms", "keenable-search")])
        self.assertEqual(self.called(1), {"W61", "W62", "W63", "W21", "W22"})
        reviewer = next(request for request in self.calls if request.cycle_id == 1 and request.role_id == "W22")
        self.assertIn("The Peano axioms define", reviewer.prompt)
        champion = self.champion()
        self.assertIn("Em aritmética, temos $1+1=2$ para números inteiros.", champion)
        self.assertIn("\\texttt{https://example.org/peano}", champion)
        self.assertEqual([item["next"] for item in self.documents("saturation.json")],
                         ["expansion", "improvement", "stop"])
        evidence, = self.documents("related-evidence.json")
        self.assertEqual(evidence["sources"][0]["title"], FOUND["title"])

    def test_nothing_found_asks_no_other_model_and_changes_nothing(self):
        policy = ExtensionPolicy(related_research=True, saturation_cycles=1, max_expansions=1)
        result = self.run_loop(policy, cycles=6, prefers="Peano", found=(), answers={
            "W61": lambda request: {"research_queries": [
                {"query": "peano arithmetic axioms", "topic": "Peano", "relation": "method"}]}})
        self.assertEqual(result["cycle_progress"]["stop_reasons"], ["document_saturated"])
        self.assertEqual(self.called(1), {"W61"})
        self.assertFalse((self.attempt / "versions/champion/current.json").exists())


if __name__ == "__main__":
    unittest.main()
