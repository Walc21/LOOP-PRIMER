"""Focused tests for the local journal readers recovered from PR 55."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))

from article_loop.orchestrator import OrchestrationError, Orchestrator
from article_loop.store import DurableStore, IntegrityError, StoreError


class JournalReaderTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.store = DurableStore(self.root)
        self.orchestrator = Orchestrator(self.root)
        self.events = self.root / "state/events/sample.jsonl"
        self.journal = self.root / "state/orchestration/sample/journal.jsonl"

    def test_absent_journal_remains_empty_without_materializing_m6(self):
        self.assertEqual(self.store.read_events("sample"), [])
        self.assertEqual(self.orchestrator._events("sample"), [])
        self.assertFalse(self.journal.parent.exists())

    def test_existing_canonical_records_replay(self):
        expected = self.store.create_run("sample", actor_id="test")
        self.assertEqual(self.store.read_events("sample"), [expected])
        event = self.orchestrator._append("sample", "DEPARTMENTS_RUNNING", "departments", {})
        self.assertEqual(self.orchestrator._events("sample"), [event])

    def test_readers_reject_nonregular_journals(self):
        self.events.mkdir()
        self.journal.mkdir(parents=True)
        with self.assertRaisesRegex(StoreError, "regular file"):
            self.store.read_events("sample")
        with self.assertRaisesRegex(OrchestrationError, "regular file"):
            self.orchestrator._events("sample")

    def test_m2_rejects_a_link_even_inside_the_project(self):
        self.store.create_run("canonical", actor_id="test")
        self.events.symlink_to(self.events.with_name("canonical.jsonl"))
        with self.assertRaises(StoreError):
            self.store.read_events("sample")

    def test_m6_rejects_symlinked_managed_directories(self):
        other = self.root / "other"
        other.mkdir()
        self.journal.parent.parent.symlink_to(other, target_is_directory=True)
        with self.assertRaises(OrchestrationError):
            self.orchestrator._events("sample")

    def test_invalid_utf8_is_reported_by_each_reader(self):
        self.journal.parent.mkdir(parents=True)
        self.events.write_bytes(b"\xff\n")
        self.journal.write_bytes(b"\xff\n")
        with self.assertRaisesRegex(IntegrityError, "invalid event JSON"):
            self.store.read_events("sample")
        with self.assertRaisesRegex(OrchestrationError, "invalid orchestration journal"):
            self.orchestrator._events("sample")

    def test_m6_reports_nonstr_hash_as_orchestration_error(self):
        event = self.orchestrator._append("sample", "DEPARTMENTS_RUNNING", "departments", {})
        self.journal.write_text(json.dumps({**event, "event_hash": None}) + "\n")
        with self.assertRaisesRegex(OrchestrationError, "journal chain"):
            self.orchestrator._events("sample")
