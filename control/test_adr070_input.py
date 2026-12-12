"""ADR-070: the normalized experimental input, checked with the effective gate mechanisms."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from article_loop import gates
from article_loop.claim_source import anchor_present, single_file_source_hash
from article_loop.schema_contract import example_skeleton
from scripts import local_loopback_full_cycle as runner

REPOSITORY = Path(__file__).resolve().parents[1]
BASE = REPOSITORY.parent
ORIGINAL = BASE / "triangulos-p2520-entrada"
NORMALIZED = BASE / "triangulos-p2520-entrada-adr070"
CONFIG = BASE / "triangulos-p2520-config"


class SkeletonTests(unittest.TestCase):
    def test_skeleton_is_structural_and_carries_no_content(self):
        schema = {"type": "object", "additionalProperties": False, "required": ["a", "b"], "properties": {
            "a": {"type": "string", "maxLength": 12}, "b": {"type": "array", "items": {"type": "string"}},
            "c": {"type": "string"}}}
        self.assertEqual(example_skeleton(schema), {"a": "<text ≤12 chars>", "b": []})


@unittest.skipUnless(NORMALIZED.is_dir(), "the experimental input directory is external to the repository")
class NormalizedInputTests(unittest.TestCase):
    def test_content_is_unchanged_and_only_the_name_differs(self):
        with ZipFile(ORIGINAL / "source.zip") as before, ZipFile(NORMALIZED / "source.zip") as after:
            (old,), (new,) = before.namelist(), after.namelist()
            self.assertEqual((old, new), ("triangulos_inteiros_artigo_base.tex", "paper.tex"))
            self.assertEqual(before.read(old), after.read(new))
        self.assertEqual((ORIGINAL / "artigo.pdf").read_bytes(), (NORMALIZED / "artigo.pdf").read_bytes())

    def test_policy_and_settings_follow_the_new_name_and_keep_the_approved_statements(self):
        raw = ZipFile(NORMALIZED / "source.zip").read("paper.tex")
        old = json.loads((CONFIG / "math-policy.json").read_text(encoding="utf-8"))["formalizations"][0]
        new = json.loads((CONFIG / "math-policy-adr070.json").read_text(encoding="utf-8"))["formalizations"][0]
        self.assertEqual(new["source_sha256"], [single_file_source_hash("paper.tex", raw)])
        self.assertEqual(old["source_sha256"], [single_file_source_hash("triangulos_inteiros_artigo_base.tex", raw)])
        self.assertEqual(new["source_anchor"]["path"], "latex-source/paper.tex")
        for key in ("claim_text", "claim_type", "statement", "fidelity_reviewer"):
            self.assertEqual(new[key], old[key])
        self.assertEqual({k: v for k, v in new["source_anchor"].items() if k != "path"},
                         {k: v for k, v in old["source_anchor"].items() if k != "path"})
        before = json.loads((CONFIG / "amkl-adr068.json").read_text(encoding="utf-8"))
        after = json.loads((CONFIG / "amkl-adr070.json").read_text(encoding="utf-8"))
        before["source_claim"]["location"]["source_anchor"]["path"] = "latex-source/paper.tex"
        self.assertEqual(before, after)

    def test_effective_gate_mechanisms_accept_the_ingested_input(self):
        project = Path(tempfile.mkdtemp(prefix="adr070-input-"))
        self.addCleanup(shutil.rmtree, project, True)
        for folder in ("config", "prompts"):
            shutil.copytree(REPOSITORY / folder, project / folder)
        (project / "input/inbox").mkdir(parents=True)
        (project / "control").mkdir()
        for name in ("artigo.pdf", "source.zip"):
            shutil.copy2(NORMALIZED / name, project / "input/inbox" / name)
        with patch.object(runner, "ROOT", project):
            plan = runner.prepare(_legacy_pdf=True, producer_model="producer-local", juror_model="juror-local",
                                  attempt_id="attempt-" + str(uuid4()),
                                  amkl_config=CONFIG / "amkl-adr070.json", amkl_cycles=3,
                                  math_policy=CONFIG / "math-policy-adr070.json")
            attempt = project / runner.RUNTIME_RELATIVE / plan["attempt_id"]
            runner.ingest_legacy_pdf(attempt)
        candidate = attempt / "versions/champion/v0000"
        anchor = json.loads((CONFIG / "math-policy-adr070.json").read_text(encoding="utf-8"))[
            "formalizations"][0]["source_anchor"]
        self.assertTrue(anchor_present(candidate, anchor))
        context = {}
        for gate in ("latex_compile_safe", "render", "pdf_valid"):
            passed, _, output, code, _, _ = gates._check(gate, candidate, attempt, {}, context, 120)
            self.assertTrue(passed, (gate, output))
        # input budget: the real W31 request was estimated at 32213 of 32768 input tokens
        # (bytes) with a 7139-byte brief; keep the brief from growing past that.
        from article_loop.scientific_brief import compile_brief
        base_hash = json.loads((candidate / "manifest.json").read_text())["content_hash"]
        task = {"role_id": "W31", "run_id": "ingest-" + hashlib.sha256((NORMALIZED / "artigo.pdf").read_bytes()).hexdigest(),
                "base_hash": base_hash, "cycle_id": 0, "activation_mode": "RUN"}
        brief = compile_brief(attempt, task)
        self.assertLessEqual(len(brief.encode("utf-8")), 7_300)
        # control: the earlier name is rejected by the same mechanism
        old = project / "old"
        shutil.copytree(candidate, old)
        (old / "latex-source/paper.tex").rename(old / "latex-source/triangulos_inteiros_artigo_base.tex")
        with self.assertRaisesRegex(Exception, "exactly one validated LaTeX entrypoint"):
            gates._check("latex_compile_safe", old, attempt, {}, {}, 120)


if __name__ == "__main__":
    unittest.main()
