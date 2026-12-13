"""Cycle monitoring reads existing journals and keeps its report outside the attempt."""
import fcntl
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import watch_loop_cycles as monitor

from article_loop.observability import StructuredLogger
from article_loop.store import DurableStore, State


class WatchLoopCyclesTests(TestCase):
    def test_follow_indexes_rotations_and_leaves_attempt_unchanged(self):
        with TemporaryDirectory() as sandbox:
            root = Path(sandbox)
            attempt = root / "runtime/local-full-cycle/attempt-12345678-1234-4123-8123-123456789abc"
            attempt.mkdir(parents=True)
            shutil.copytree(ROOT / "config", attempt / "config")
            digest = "a" * 64
            run_id = "ingest-" + digest
            (attempt / "run-plan.json").write_text(json.dumps({
                "attempt_id": attempt.name, "source": {"sha256": digest},
            }))
            store = DurableStore(attempt)
            store.create_run(run_id)
            for state in (State.INGESTED, State.SOURCE_READY, State.CYCLE_PLANNED):
                store.record(run_id, state, event_id=state.value, actor_id="test", idempotency_key=state.value)
            logger = StructuredLogger(attempt, run_id, max_bytes=1024)
            for _ in range(7):
                logger.emit("budget_alert", {"reason_code": "FIXTURE"})
            lock = attempt / "execution.lock"
            (attempt / "execution-started.json").write_text("{}")
            (attempt / ".env").write_text("FIXTURE_INVENTORY_EXCLUSION")
            (attempt / "symlink.log").symlink_to(attempt / ".env")

            def finish(_):
                self.assertEqual(monitor.collect(attempt)["execution_status"], "running")
                self.assertTrue((destination / "snapshot.json").is_file())
                (attempt / "outcome.json").write_text('{"status":"blocked"}')

            destination = root / "runtime/monitoramento" / attempt.name
            with lock.open("w+b") as handle:
                fcntl.flock(handle, fcntl.LOCK_EX)
                with (mock.patch.object(monitor.runner, "ROOT", root),
                      mock.patch.object(sys, "argv", ["monitor", "--attempt-id", attempt.name, "--follow"]),
                      mock.patch.object(monitor.time, "sleep", side_effect=finish) as sleep,
                      redirect_stdout(io.StringIO())):
                    self.assertEqual(monitor.main(), 0)
                sleep.assert_called_once()
            report = json.loads((destination / "snapshot.json").read_bytes())
            self.assertEqual(report["execution_status"], "finished")
            self.assertEqual(report["outcome"], "blocked")
            self.assertEqual(report["cycles"][0]["state"], State.CYCLE_PLANNED)
            self.assertEqual(len(report["log_timeline"]), 7)
            self.assertGreater(len([p for p in report["log_sources"] if p.startswith("logs/")]), 1)
            self.assertNotIn(".env", report["files"])
            self.assertNotIn("symlink.log", report["files"])
            self.assertFalse((attempt / "snapshot.json").exists())
