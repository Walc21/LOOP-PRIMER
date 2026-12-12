from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from ai_context import _bounded_excerpt, _normalize_diff_preview, _truncate_diff_preview, main as context_main, render_context
from ai_handoff_common import (
    CONTEXT_RELATIVE, ORIENTATION_DIR, PLANS_RELATIVE, SNAPSHOT_RELATIVE,
    build_inventory, inventory_delta, inventory_fingerprint,
)
from ai_history import infer_milestone, load_entries, update_history


class AIHandoffTests(unittest.TestCase):
    GENERATED = (
        CONTEXT_RELATIVE.as_posix(),
        "docs/AI_HISTORY.md",
        "docs/ai_sessions.jsonl",
        SNAPSHOT_RELATIVE.as_posix(),
    )

    def _context_command(self, root: Path, *args: str) -> tuple[int, dict[str, object], str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "stdout", stdout), patch.object(sys, "stderr", stderr):
            code = context_main(["--root", str(root), *args])
        return code, json.loads(stdout.getvalue()), stderr.getvalue()

    def _checkpoint_root(self, temporary: str) -> Path:
        root = Path(temporary)
        (root / "docs").mkdir()
        (root / "config").mkdir()
        (root / "README.md").write_text("# Demo\n", encoding="utf-8")
        (root / ORIENTATION_DIR).mkdir(parents=True)
        (root / PLANS_RELATIVE).write_text(
            "# Plano\n\n| Marco | Entrega | Estado | Critério |\n|---|---|---|---|\n| M1 | base | concluído | ok |\n",
            encoding="utf-8",
        )
        (root / "AGENTS.md").write_text("# Regras\n", encoding="utf-8")
        (root / "config/system.yaml").write_text("states:\n  - NEW\nactions:\n  - STOP\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.name", "AI Handoff Test"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.email", "handoff@example.invalid"], cwd=root, check=True)
        subprocess.run(["git", "add", "."], cwd=root, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "baseline"], cwd=root, check=True)
        update_history(
            root,
            {"summary": "Checkpoint de fixture.", "changes": [], "decisions": [], "validations": [], "risks": [], "next_steps": []},
            timestamp="2026-09-05T12:00:00Z",
            session_id="session-fixture-0001",
        )
        code, result, stderr = self._context_command(root)
        self.assertEqual(code, 0, stderr)
        self.assertEqual(result["status"], "updated")
        return root

    def _generated_bytes(self, root: Path) -> dict[str, bytes]:
        return {relative: (root / relative).read_bytes() for relative in self.GENERATED}

    def test_embedded_previews_are_bounded_and_have_no_trailing_whitespace(self) -> None:
        normalized = _normalize_diff_preview("+line with spaces  \n+\t\n context\t\n")
        self.assertEqual(normalized, "+line with spaces\n+\n context")
        self.assertFalse(any(line.endswith((" ", "\t")) for line in normalized.splitlines()))

        excerpt = _bounded_excerpt("first\n" + "x" * 100, limit=20, label="fixture")
        self.assertTrue(excerpt.startswith("first\n"))
        self.assertIn("fixture truncado em 20 caracteres", excerpt)
        self.assertNotIn("x" * 100, excerpt)

        truncated_diff = _truncate_diff_preview("header\n+linha com espaços internos\n+final", limit=22)
        self.assertFalse(any(line.endswith((" ", "\t")) for line in truncated_diff.splitlines()))
        self.assertNotIn("+linha com ", truncated_diff)
        self.assertIn("diff truncado", truncated_diff)

    def test_explicit_publication_is_portable_and_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / ORIENTATION_DIR).mkdir(parents=True)
            (root / PLANS_RELATIVE).write_text("# Plano\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Regras\n", encoding="utf-8")
            (root / CONTEXT_RELATIVE).write_text("placeholder\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "AI Handoff Test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "handoff@example.invalid"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "baseline"], cwd=root, check=True)

            code, first_result, stderr = self._context_command(root, "--diff-limit", "5000")
            self.assertEqual(code, 0, stderr)
            first = (root / CONTEXT_RELATIVE).read_text(encoding="utf-8")
            code, second_result, stderr = self._context_command(root, "--diff-limit", "5000")
            self.assertEqual(code, 0, stderr)
            second = (root / CONTEXT_RELATIVE).read_text(encoding="utf-8")

            self.assertEqual(first, second)
            self.assertEqual(first_result["status"], "updated")
            self.assertEqual(second_result["status"], "current")
            self.assertNotIn("diff --git", second)
            self.assertNotIn(str(root), second)
            self.assertNotRegex(second, r"HEAD `[0-9a-f]{7,40}`")

    def test_repository_trigger_surfaces_are_thin_and_preserve_checkpoint_policy(self) -> None:
        required = {
            "AGENTS.md": (CONTEXT_RELATIVE.as_posix(), "ai_context.py --check", "ai_history.py", "checkpoint", "read-only"),
            ".prime/agent/APPEND_SYSTEM.md": (
                "AGENTS.md",
                "docs/runbook.md",
                "article-loop",
                "dry-run",
                "M14",
            ),
            ".github/copilot-instructions.md": ("AGENTS.md", "docs/runbook.md", "read-only", "checkpoint", "modelo"),
        }
        for relative, markers in required.items():
            with self.subTest(path=relative):
                text = (ROOT / relative).read_text(encoding="utf-8")
                for marker in markers:
                    self.assertIn(marker, text)

        self.assertFalse((ROOT / "CLAUDE.md").exists())
        self.assertFalse((ROOT / "GEMINI.md").exists())

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("Entrada obrigatória para IAs", readme)
        self.assertNotIn("leia `AI_CONTEXT.md` integralmente", readme)
        self.assertIn("M10", readme)
        self.assertIn("canonical, content-addressed `Decision`", readme)
        self.assertIn("M10 CLIs are operational", readme)

    def test_read_only_check_is_byte_preserving_current_and_never_creates_lock(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._checkpoint_root(temporary)
            before = self._generated_bytes(root)
            lock = root / "docs/ai_history.lock"
            lock.unlink()

            code, result, stderr = self._context_command(root, "--check")

            self.assertEqual(code, 0, stderr)
            self.assertEqual(result["status"], "current")
            self.assertFalse(result["stale"])
            self.assertEqual(result["current_fingerprint"], result["stored_fingerprint"])
            self.assertEqual(result["current_fingerprint"], result["checkpoint_fingerprint"])
            self.assertEqual(result["changed_inputs"], {"added": 0, "modified": 0, "deleted": 0})
            self.assertEqual(before, self._generated_bytes(root))
            self.assertFalse(lock.exists())

    def test_read_only_check_reports_source_staleness_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._checkpoint_root(temporary)
            (root / "README.md").write_text("# Changed\n", encoding="utf-8")
            before = self._generated_bytes(root)
            (root / "docs/ai_history.lock").unlink()

            code, result, stderr = self._context_command(root, "--check")

            self.assertEqual(code, 1, stderr)
            self.assertEqual(result["status"], "stale")
            self.assertTrue(result["stale"])
            self.assertNotEqual(result["current_fingerprint"], result["stored_fingerprint"])
            self.assertNotEqual(result["current_fingerprint"], result["checkpoint_fingerprint"])
            self.assertEqual(result["changed_inputs"], {"added": 0, "modified": 1, "deleted": 0})
            self.assertEqual(before, self._generated_bytes(root))
            self.assertFalse((root / "docs/ai_history.lock").exists())

    def test_generated_artifact_change_is_not_a_functional_source_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._checkpoint_root(temporary)
            (root / "docs/AI_HISTORY.md").write_text("externally changed generated history\n", encoding="utf-8")
            before = self._generated_bytes(root)

            code, result, stderr = self._context_command(root, "--check")

            self.assertEqual(code, 1, stderr)
            self.assertTrue(result["stale"])
            self.assertEqual(result["current_fingerprint"], result["checkpoint_fingerprint"])
            self.assertEqual(result["changed_inputs"], {"added": 0, "modified": 0, "deleted": 0})
            self.assertEqual(before, self._generated_bytes(root))

    def test_completed_checkpoint_stays_current_after_git_commit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = self._checkpoint_root(temporary)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "checkpoint"], cwd=root, check=True)
            before = self._generated_bytes(root)

            code, result, stderr = self._context_command(root, "--check")

            self.assertEqual(code, 0, stderr)
            self.assertEqual(result["status"], "current")
            self.assertFalse(result["stale"])
            self.assertEqual(before, self._generated_bytes(root))
            self.assertEqual(subprocess.run(["git", "status", "--porcelain"], cwd=root, text=True, stdout=subprocess.PIPE, check=True).stdout, "")

    def test_context_is_compact_and_routes_to_authoritative_sources(self) -> None:
        context = render_context(ROOT, diff_limit=0)

        self.assertIn("# AI_CONTEXT — estado operacional compacto", context)
        self.assertIn("## Estado e limites atuais", context)
        self.assertIn("## Roteamento obrigatório por escopo", context)
        self.assertIn(f"`docs/AI_HISTORY.md` e `{SNAPSHOT_RELATIVE}`", context)
        self.assertNotIn("<agents_md>", context)
        self.assertNotIn("## Componentes Python", context)
        self.assertNotIn("## Contratos JSON Schema", context)
        self.assertNotIn("## Cobertura estrutural de testes", context)
        self.assertNotIn("<latest_handoff>", context)
        self.assertNotIn("| Caminho | Tipo | Bytes |", context)
        self.assertLess(len(context.encode("utf-8")), 12_000)

    def test_short_skill_routes_to_preserved_detailed_contract(self) -> None:
        skill = (ROOT / ".prime/agent/skills/article-loop/SKILL.md").read_text(encoding="utf-8")
        reference = ROOT / ".prime/agent/skills/article-loop/references/api-contracts.md"

        self.assertLess(len(skill.encode("utf-8")), 6_000)
        self.assertIn("references/api-contracts.md", skill)
        self.assertTrue(reference.is_file())
        detailed = reference.read_text(encoding="utf-8")
        self.assertIn("DurableStore", detailed)
        self.assertIn("M12.5", detailed)

    def test_inventory_is_content_addressed_and_excludes_generated_and_caches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "src").mkdir()
            (root / "src/app.py").write_text("def run():\n    return 1\n", encoding="utf-8")
            (root / ORIENTATION_DIR).mkdir(parents=True)
            (root / CONTEXT_RELATIVE).write_text("recursive", encoding="utf-8")
            (root / ".venv").mkdir()
            (root / ".venv/ignored.py").write_text("secret = 1", encoding="utf-8")
            (root / ".env").write_text("TOKEN=never-read", encoding="utf-8")
            (root / "state/events").mkdir(parents=True)
            (root / "state/events/run.jsonl").write_text('{"event":"NEW"}\n', encoding="utf-8")

            inventory = build_inventory(root)

            self.assertIn("src/app.py", inventory)
            self.assertNotIn(CONTEXT_RELATIVE.as_posix(), inventory)
            self.assertNotIn(".venv/ignored.py", inventory)
            self.assertEqual(inventory[".env"]["kind"], "sensitive")
            self.assertIsNone(inventory[".env"]["sha256"])
            self.assertEqual(inventory["state/events/run.jsonl"]["kind"], "runtime")
            self.assertEqual(inventory["state/events/run.jsonl"]["lines"], None)
            self.assertIn("conteúdo não incorporado", inventory["state/events/run.jsonl"]["summary"])
            self.assertRegex(inventory_fingerprint(inventory), r"^[0-9a-f]{64}$")

    def test_real_m3_evidence_is_ignored_and_inventory_only_records_runtime_metadata(self) -> None:
        ignored_path = "runtime/m3-real-attempts/example/source/text.txt"
        check = subprocess.run(
            ["git", "check-ignore", "--quiet", "--no-index", ignored_path],
            cwd=ROOT,
            check=False,
        )
        self.assertEqual(check.returncode, 0)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = root / ignored_path
            evidence.parent.mkdir(parents=True)
            evidence.write_text("conteúdo local do artigo", encoding="utf-8")

            inventory = build_inventory(root)

            self.assertIn(ignored_path, inventory)
            self.assertEqual(inventory[ignored_path]["kind"], "runtime")
            self.assertIsNone(inventory[ignored_path]["lines"])
            self.assertEqual(
                inventory[ignored_path]["summary"],
                "estado/artefato local identificado por hash; conteúdo não incorporado",
            )

    def test_delta_reports_add_modify_delete(self) -> None:
        previous = {
            "gone": {"kind": "text", "bytes": 1, "sha256": "a"},
            "same": {"kind": "text", "bytes": 1, "sha256": "b"},
            "changed": {"kind": "text", "bytes": 1, "sha256": "c"},
        }
        current = {
            "same": {"kind": "text", "bytes": 1, "sha256": "b"},
            "changed": {"kind": "text", "bytes": 2, "sha256": "d"},
            "new": {"kind": "text", "bytes": 1, "sha256": "e"},
        }
        delta = inventory_delta(previous, current)
        self.assertEqual([item["path"] for item in delta["added"]], ["new"])
        self.assertEqual([item["path"] for item in delta["modified"]], ["changed"])
        self.assertEqual([item["path"] for item in delta["deleted"]], ["gone"])

    def test_milestone_inference_covers_historical_subjects(self) -> None:
        self.assertEqual(infer_milestone("docs: checkpoint Marco 0 e 0.5"), "M0/M0.5")
        self.assertEqual(infer_milestone("docs: checkpoint Marco 0.6"), "M0.6")
        self.assertEqual(infer_milestone("feat: checkpoint M1 and M1.1"), "M1/M1.1")
        self.assertEqual(infer_milestone("fix(m9): semantic verification"), "M9")
        self.assertEqual(infer_milestone("Add local environment bootstrap"), "M3")

    def test_history_update_is_idempotent_and_context_consumes_it(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "docs").mkdir()
            (root / "docs/decisions.md").write_text("# ADRs\n\n## ADR-001 — Teste\n", encoding="utf-8")
            (root / "README.md").write_text("# Demo\n\nProjeto mínimo.\n", encoding="utf-8")
            (root / ORIENTATION_DIR).mkdir(parents=True)
            (root / PLANS_RELATIVE).write_text(
                "# Plano\n\n| Marco | Entrega | Estado | Critério |\n|---|---|---|---|\n| M1 | base | concluído | ok |\n| M2 | próximo | pendente | ok |\n",
                encoding="utf-8",
            )
            (root / "AGENTS.md").write_text("# Regras\n\nSem rede.\n", encoding="utf-8")
            (root / "config").mkdir()
            (root / "config/system.yaml").write_text("states:\n  - NEW\nactions:\n  - STOP\n", encoding="utf-8")
            payload = {
                "summary": "Criado handoff mínimo.",
                "changes": ["Adicionado contexto."],
                "decisions": [],
                "validations": ["Teste local aprovado."],
                "risks": [],
                "next_steps": ["Continuar M2."],
            }

            first = update_history(
                root,
                payload,
                timestamp="2026-09-01T12:00:00Z",
                session_id="session-test-0001",
            )
            second = update_history(
                root,
                payload,
                timestamp="2026-09-01T13:00:00Z",
                session_id="session-test-0001",
            )

            self.assertEqual(first["status"], "recorded")
            self.assertEqual(second["status"], "idempotent")
            entries = load_entries(root / "docs/ai_sessions.jsonl")
            self.assertEqual(len(entries), 1)
            self.assertTrue(entries[0]["baseline_initialized"])
            self.assertEqual(entries[0]["file_delta"], {"added": [], "modified": [], "deleted": []})
            snapshot = json.loads((root / SNAPSHOT_RELATIVE).read_text("utf-8"))
            self.assertNotIn("docs/AI_HISTORY.md", snapshot["files"])
            context = render_context(root, diff_limit=0)
            self.assertIn("Criado handoff mínimo.", context)
            self.assertIn("M2", context)
            self.assertNotIn("| Marco | Intervalo", context)


if __name__ == "__main__":
    unittest.main()
