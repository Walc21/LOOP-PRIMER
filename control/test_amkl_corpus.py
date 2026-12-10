"""Offline checks of the frozen AMKL corpus and of its public/reserved split."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import amkl_corpus  # noqa: E402
from amkl_corpus import CorpusError  # noqa: E402


class AMKLCorpusTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.corpus = Path(self.temp.name) / "corpus"
        shutil.copytree(amkl_corpus.CORPUS, self.corpus)

    def tearDown(self):
        self.temp.cleanup()

    def edit(self, relative: str, change) -> None:
        path = self.corpus / relative
        value = json.loads(path.read_text(encoding="utf-8"))
        change(value)
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def test_frozen_corpus_is_consistent_certified_and_bound(self):
        summary = amkl_corpus.check()
        self.assertEqual(summary["problems"], summary["eligible"])
        self.assertGreaterEqual(summary["problems"], 12)
        validation = json.loads((amkl_corpus.CORPUS / amkl_corpus.VALIDATION).read_text())
        public = json.loads((amkl_corpus.CORPUS / amkl_corpus.PUBLIC).read_text())
        self.assertEqual(validation["environment_sha256"],
                         public["problems"][0]["logical_environment"]["environment_sha256"])
        structures = {tag for problem in public["problems"] for tag in problem["structure"]}
        self.assertEqual(structures, {"direct", "decomposable", "shared_dependency",
                                      "transfer", "alternative_routes"})
        self.assertEqual({p["difficulty"] for p in public["problems"]}, {1, 2, 3})

    def test_public_file_has_no_proof_material(self):
        public = (amkl_corpus.CORPUS / amkl_corpus.PUBLIC).read_text(encoding="utf-8")
        self.assertNotIn('"term"', public)
        self.assertNotIn("Nat.rec", public)
        reserved = json.loads((amkl_corpus.CORPUS / amkl_corpus.RESERVED).read_text())
        for solution in reserved["solutions"]:
            for route in solution["routes"]:
                for item in route["declarations"]:
                    self.assertNotIn(item["term"], public)

    def test_leaked_reference_term_is_refused(self):
        term = json.loads((self.corpus / amkl_corpus.RESERVED).read_text())["solutions"][8]["routes"][0]["declarations"][0]["term"]
        self.edit(amkl_corpus.PUBLIC, lambda v: v["problems"][0].__setitem__("title", term))
        public, reserved = amkl_corpus.load(self.corpus)
        with self.assertRaisesRegex(CorpusError, "reference proof term"):
            amkl_corpus.check_structure(public, reserved,
                                        public_text=(self.corpus / amkl_corpus.PUBLIC).read_text())

    def test_changed_bytes_break_the_manifest_and_validation_binding(self):
        self.edit(amkl_corpus.PUBLIC, lambda v: v["problems"][0].__setitem__(
            "lean_statement", "∀ (n : Nat), (n + 1) * (n + 1) = n * n + 2 * n + 2"))
        with self.assertRaises(CorpusError):
            amkl_corpus.check(self.corpus)

    def test_dependency_order_and_route_lemmas_are_enforced(self):
        def forward(value):
            value["problems"][0]["dependencies"] = ["P02"]
        self.edit(amkl_corpus.PUBLIC, forward)
        public, reserved = amkl_corpus.load(self.corpus)
        with self.assertRaisesRegex(CorpusError, "unknown or later"):
            amkl_corpus.check_structure(public, reserved)

        shutil.copy(amkl_corpus.CORPUS / amkl_corpus.PUBLIC, self.corpus / amkl_corpus.PUBLIC)
        def wrong_lemma(value):
            for solution in value["solutions"]:
                if solution["problem"] == "P03":
                    solution["routes"][1]["declarations"][0]["statement"] = "∀ (n : Nat), n = n"
        self.edit(amkl_corpus.RESERVED, wrong_lemma)
        public, reserved = amkl_corpus.load(self.corpus)
        with self.assertRaisesRegex(CorpusError, "route lemmas"):
            amkl_corpus.check_structure(public, reserved)

    def test_route_must_prove_the_registered_statement(self):
        def swap(value):
            value["solutions"][0]["routes"][0]["declarations"][0]["statement"] = "∀ (n : Nat), n + 0 = n"
        self.edit(amkl_corpus.RESERVED, swap)
        public, reserved = amkl_corpus.load(self.corpus)
        with self.assertRaisesRegex(CorpusError, "registered statement"):
            amkl_corpus.check_structure(public, reserved)

    def test_producer_view_never_reads_reserved_material(self):
        (self.corpus / amkl_corpus.RESERVED).unlink()
        view = amkl_corpus.producer_view("P09", self.corpus)
        self.assertEqual(view["declaration"], "AMKL.Gauss")
        self.assertNotIn("routes", view)
        with self.assertRaises(CorpusError):
            amkl_corpus.producer_view("P99", self.corpus)


if __name__ == "__main__":
    unittest.main()
