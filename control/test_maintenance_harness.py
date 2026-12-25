"""Offline regressions for the diagnostic agent and its deferred handoff."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, patch

from article_loop.budget import BudgetLedger
from article_loop.maintenance_harness import Maintenance, MaintenanceError, check_source, read_return, worker_context
from article_loop.maintenance_harness import monitor, transport


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.plan = {"maintenance": {"model": transport.MODEL, "window_seconds": 300, "calls_per_attempt": 1},
                     "source": {"sha256": "a" * 64}, "source_zip": None}
        self.ledger = Mock(spec=BudgetLedger)
        self.ledger.status.return_value = {"open_reservations": 0}
        self.clock = Mock(return_value=1.0)
        self.monitor = Maintenance(self.root, self.plan, clock=self.clock)

    def test_only_five_minutes_of_structured_events_reach_the_single_agent(self):
        self.monitor.tick("ingestion", 0)
        self.clock.return_value = 100
        self.monitor.tick("workers", 0, role="W31")
        self.clock.return_value = 400
        self.monitor.tick("post_jury", 0)
        with patch.object(monitor, "diagnose", return_value=(
                {"action": "inconclusive", "reason": "Faltam evidências.", "evidence_id": None}, None)) as send:
            result = self.monitor.stop(
                {"status": "stopped", "action": "REQUEST_EXTRA_JUDGMENT", "cause": "private text"},
                cycle=0, guard=lambda: None, ledger=self.ledger,
            )
        context = send.call_args.args[0]
        self.assertEqual([event["seconds_before"] for event in context["events"]], [300, 0])
        self.assertEqual(context["decision"], "REQUEST_EXTRA_JUDGMENT")
        self.assertNotIn("private text", str(context))
        self.assertEqual(send.call_count, 1)
        self.assertEqual(result["status"], "diagnosed")

    def test_stop_or_open_reservation_prevents_dispatch(self):
        self.ledger.status.return_value["open_reservations"] = 1
        self.monitor.tick("gates", 0)
        with patch.object(monitor, "diagnose") as send:
            self.assertIsNone(self.monitor.stop({"status": "complete"}, cycle=0, guard=lambda: None,
                                                ledger=self.ledger))
            result = self.monitor.stop({"status": "gates_failed"}, cycle=0, guard=lambda: None,
                                       ledger=self.ledger)
            send.assert_not_called()
        self.assertEqual(result["status"], "held")
        self.assertFalse((self.root / "state/maintenance/dispatch.json").exists())

    def test_return_reuses_the_task_of_the_worker_whose_write_caused_the_failure(self):
        broken = b"Only a fragment."
        champion, candidate = (self.root / "versions/champion/v0000", self.root / "candidate")
        for path in (champion, candidate):
            (path / "latex-source").mkdir(parents=True)
        (champion / "latex-source/paper.tex").write_bytes(
            b"\\documentclass{article}\n\\begin{document}\nText.\n\\end{document}\n")
        (candidate / "latex-source/paper.tex").write_bytes(broken)
        task = {"base_hash": "b" * 64, "scope": ["role:W31"], "activation_mode": "RUN",
                "prompt_version": "fixture", "requested_output_schema": "agent-proposal.schema.json",
                "constraints": ["receipt_only"], "role_id": "W31", "cycle_id": 0, "run_id": "ingest-" + "a" * 64}
        (champion / "manifest.json").write_text(json.dumps({"content_hash": task["base_hash"]}))
        path = self.root / "workspaces" / task["run_id"] / "cycle-0000/W31/task.json"
        path.parent.mkdir(parents=True)
        raw = json.dumps(task).encode()
        path.write_bytes(raw)
        worker_state = {"children": {"W31": {"task_hash": sha256(raw).hexdigest()}},
                        "receipts": {"W31": {"sha256": "c" * 64}}}
        proposals = [{"role_id": "W31", "proposal_id": "p-31", "patch_or_operations": {
            "operations": [{"target": "latex-source/paper.tex", "op": "replace", "value": broken.decode()}]}}]
        synthesis = {"decision": {"proposal_receipts": {"p-31": worker_state["receipts"]["W31"]}}}
        report = {"gates": [{"gate_id": "latex_compile_safe", "passed": False, "output": "private details"}]}
        self.monitor.tick("gates", 0)

        def reply(context, model):
            self.assertEqual(model, transport.MODEL)
            evidence = context["attribution"]
            self.assertEqual(evidence["role"], "W31")
            self.assertEqual(evidence["source_after_sha256"], sha256(broken).hexdigest())
            self.assertNotIn(broken.decode(), str(context))
            self.assertNotIn("private details", str(context))
            return {"action": "return", "reason": "Documento incompleto.", "evidence_id": evidence["id"]}, None

        with patch.object(monitor, "diagnose", side_effect=reply):
            result = self.monitor.stop({"status": "gates_failed", "state": "CANDIDATE_BUILT"},
                                       cycle=0, guard=lambda: None, ledger=self.ledger, champion=champion,
                                       candidate=candidate, report=report, proposals=proposals, synthesis=synthesis,
                                       worker_state=worker_state)
        (self.root / "run-plan.json").write_text(json.dumps(self.plan))
        (self.root / "outcome.json").write_text(json.dumps({"status": "gates_failed", "maintenance": result}))
        with patch("article_loop.orchestrator.Orchestrator._state", return_value=worker_state):
            handoff = read_return(self.root, {"source": self.plan["source"], "source_zip": None})
            self.assertEqual(handoff["reviewer"], "latex_compile_safe")
            check_source(handoff, champion)
            with self.assertRaises(MaintenanceError):
                check_source(handoff, candidate)
            self.assertIn("A nova candidata seguirá para a mesma validação", worker_context(self.root, handoff, task))
            self.assertEqual(worker_context(self.root, handoff, {**task, "role_id": "W11"}), "")
            with self.assertRaises(MaintenanceError):
                worker_context(self.root, handoff, {**task, "scope": []})
            path.write_text(json.dumps({**task, "scope": []}))
            with self.assertRaises(MaintenanceError):
                read_return(self.root, self.plan)

    def test_transport_uses_only_pinned_model_and_checks_attribution(self):
        evidence = {"id": "a" * 64}
        choice = {"action": "discard", "evidence_id": evidence["id"], "reason": "Arquivo incompleto."}
        response = {"model": transport.MODEL, "choices": [{"finish_reason": "stop", "message": {
            "content": json.dumps(choice)}}], "usage": {"prompt_tokens": 10, "completion_tokens": 4}}
        connection = MagicMock()
        active = connection.getresponse.return_value.__enter__.return_value
        active.status = 200
        active.read.return_value = json.dumps(response).encode()
        with (patch.object(transport, "gateway_network_isolated", return_value=True),
              patch.dict(transport.os.environ, {"OMNIROUTE_API_KEY": "fixture-gateway-secret"}),
              patch.object(transport.http.client, "HTTPConnection", return_value=connection) as connect):
            self.assertEqual(transport.diagnose({"attribution": evidence}), (choice, response["usage"]))
            connect.assert_called_once_with("127.0.0.1", 20128, timeout=60)
            method, path = connection.request.call_args.args
            self.assertEqual((method, path), ("POST", "/v1/chat/completions"))
            wire = json.loads(connection.request.call_args.kwargs["body"])
            self.assertEqual(wire["model"], transport.MODEL)
            self.assertNotIn("tools", wire)
            with self.assertRaisesRegex(ValueError, "lacks evidence"):
                transport.diagnose({"attribution": None})


if __name__ == "__main__":
    unittest.main()
