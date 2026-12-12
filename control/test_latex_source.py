from hashlib import sha256
import asyncio
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from article_loop import IngestionError, Orchestrator, ingest, validate_source_ready
from article_loop.execution import ContextMaterializer, ExecutionError
from article_loop.policy import PolicyError, _canonical, _content_addressed_id, verify_finalization_evidence
from article_loop.synthesis import candidate_edit_scope


class LatexSourceTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.inbox = self.root / "input/inbox"
        self.inbox.mkdir(parents=True)
        self.data = (b"\\documentclass{article}\r\n\\begin{document}\r\n"
                     b"\\section{Example}\r\n$1+1=2$ \\cite{ref}\r\n\\end{document}\r\n")

    def test_ingest_binds_three_exact_copies_and_exposes_only_context(self):
        (self.inbox / "paper.tex").write_bytes(self.data)
        with patch("article_loop.ingestion._tool", side_effect=AssertionError("M3 invoked PDF extraction")):
            result = ingest(self.root)
        copies = result["source_copies"]
        self.assertEqual(set(copies), {"original", "context", "editable"})
        paths = {role: self.root / item["relative_path"] for role, item in copies.items()}
        self.assertEqual(len({p.stat().st_ino for p in paths.values()}), 3)
        for role, path in paths.items():
            self.assertEqual(path.read_bytes(), self.data)
            self.assertEqual(copies[role]["sha256"], sha256(self.data).hexdigest())
            self.assertFalse(path.stat().st_mode & 0o222)
        snapshot = asyncio.run(Orchestrator(self.root).bootstrap(self.inbox / "paper.tex"))
        self.assertEqual(snapshot["source_copies"], copies)
        index = json.loads((paths["context"].parent / "normalized.json").read_text())
        self.assertEqual(index["sections"], [3])
        self.assertEqual(index["equations"], [4])
        self.assertEqual(index["references"], [4])
        info, _ = ContextMaterializer(self.root)._path_items(
            f"readonly:{paths['context']}", str(paths["context"]), maximum_bytes=4096)
        self.assertEqual(info[0].sha256, copies["context"]["sha256"])
        editable = candidate_edit_scope(paths["editable"].parents[1])
        self.assertIn("latex-source/paper.tex", editable["existing"])
        self.assertFalse(any(self.root.rglob("*.pdf")))
        self.assertEqual(ingest(self.root)["status"], "idempotent")
        self.assertEqual(validate_source_ready(self.root, result["run_id"])["source_identity"]["source_copies"], copies)

    def test_rejects_pdf_or_zip_as_manuscript_input(self):
        (self.inbox / "artigo.pdf").write_bytes(b"%PDF-")
        with self.assertRaises(IngestionError):
            ingest(self.root)
        (self.inbox / "paper.tex").write_bytes(self.data)
        with self.assertRaisesRegex(IngestionError, "only paper.tex"):
            ingest(self.root)

    def test_changed_context_is_rejected_before_materialization(self):
        (self.inbox / "paper.tex").write_bytes(self.data)
        result = ingest(self.root)
        path = self.root / result["source_copies"]["context"]["relative_path"]
        path.chmod(0o644)
        path.write_bytes(self.data.replace(b"1+1=2", b"1+1=3"))
        path.chmod(0o444)
        with self.assertRaises(IngestionError):
            validate_source_ready(self.root, result["run_id"])
        with self.assertRaisesRegex(ExecutionError, "frozen SHA-256"):
            ContextMaterializer(self.root)._path_items(f"readonly:{path}", str(path), maximum_bytes=4096)

    def test_recovers_publication_at_the_same_hash_after_interruption(self):
        (self.inbox / "paper.tex").write_bytes(self.data)

        def interrupt(boundary):
            if boundary == "before_champion_publish":
                raise RuntimeError("simulated interruption")

        with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
            ingest(self.root, fault=interrupt)
        result = ingest(self.root)
        self.assertEqual(result["status"], "created")
        self.assertEqual(result["source_copies"], validate_source_ready(
            self.root, result["run_id"])["source_identity"]["source_copies"])

    def test_final_package_binds_the_published_tex(self):
        schema_path = self.root / "config/schemas"
        schema_path.parent.mkdir()
        repository = Path(__file__).resolve().parents[1]
        shutil.copytree(repository / "config/schemas", schema_path)

        def artifact(relative, data):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o444)
            return {"locator": relative, "sha256": sha256(data).hexdigest()}

        candidate_id = "c-" + "0" * 32
        tree = f"versions/challengers/{candidate_id}"
        candidate = artifact(f"{tree}/manifest.json", b"{}")
        artifact(f"{tree}/ingestion-manifest.json", b'{"source_mode":"LATEX"}')
        tex = artifact(f"{tree}/latex-source/paper.tex", self.data)
        base = {"schema_version": "1.0.0", "run_id": "run", "cycle_id": 0, "candidate_id": candidate_id,
                "candidate_content_hash": "a" * 64, "gate_report_id": "g-" + "0" * 32, "overall_pass": True}
        roles = {"W22": "correctness_math", "W51": "manifest_integrity", "W53": "pdf_valid"}
        summary = {**base, "required_roles": sorted(roles), "candidate_manifest_hash": candidate["sha256"],
                   "source_tex_hash": tex["sha256"]}
        summary["final_report_id"] = _content_addressed_id("fr", "final_report_id", summary)
        final = artifact("reports/run/c0000/final.json", _canonical(summary))
        for role, gate in roles.items():
            report = {**base, "role_id": role, "gate_id": gate, "candidate_manifest": candidate,
                      "source_tex": tex, "final_report": final}
            report["report_id"] = _content_addressed_id("fg", "report_id", report)
            artifact(f"state/final-gates/run/c0000/{role}.json", _canonical(report))
        record = SimpleNamespace(candidate_id=candidate_id, candidate_content_hash=base["candidate_content_hash"],
                                 gate_report={"report_id": base["gate_report_id"], "overall_pass": True,
                                              "gates": [{"gate_id": gate, "passed": True} for gate in roles.values()]})
        self.assertEqual(len(verify_finalization_evidence(self.root, "run", 0, record, list(roles))), 3)
        path = self.root / tex["locator"]
        path.chmod(0o644)
        path.write_bytes(self.data + b"changed")
        path.chmod(0o444)
        with self.assertRaisesRegex(PolicyError, "hash differs"):
            verify_finalization_evidence(self.root, "run", 0, record, list(roles))
