"""Record progress and publish a bounded, evidence-bound incident diagnosis."""
from __future__ import annotations

from collections import deque
from contextlib import nullcontext
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
import json
from pathlib import Path
import re
import time

from ..amkl.operational import _freeze, _read
from ..amkl.verification import identity
from ..blackboard import Blackboard
from ..gateway_evidence import omniroute_model_parts
from ..inference import InferenceError
from ..ingestion import _latex_structurally_valid
from ..state_machine import State
from ..synthesis import _contained, _regular, tree_hash
from .transport import MODEL, diagnose


_WINDOW = 300
_DIRECTORY = "state/maintenance"
_WORKER = re.compile(r"W[1-7][1-3]")
_HASH = re.compile(r"[a-f0-9]{64}")
_TEX = "latex-source/paper.tex"
_GATE_IDS = frozenset({"latex_compile_safe", "render", "pdf_valid", "correctness_math",
                       "contracts_state", "source_provenance", "references_labels", "asset_inventory",
                       "claim_dependencies", "math_critical_issues", "forbidden_metatext",
                       "local_budget", "manifest_integrity"})
_PHASES = frozenset({"ingestion", "cycle", "workers", "synthesis", "gates", "jury", "post_jury", "complete"})
_FAULTS = frozenset({"IngestionError", "SynthesisError", "AlbertError", "EvaluationError",
                     "DiagnosisError", "FinalizationError", "PolicyError", "DeliveryError",
                     "OrchestrationError", "LocalCycleError", "OSError", "TimeoutError", "IntegrityError"})
_STATUSES = frozenset({"started", "finished", "failed"})
_DECISIONS = frozenset({"REQUEST_EXTRA_JUDGMENT", "PAUSE", "ABORT_TECHNICAL"})
_STATES = frozenset(state.value for state in State)


class MaintenanceError(ValueError):
    """Invalid maintenance input or evidence."""


def policy(model=MODEL):
    """The single-call authorization frozen in a plan, for one explicit model (ADR-128)."""
    omniroute_model_parts(model)
    return {"model": model, "window_seconds": _WINDOW, "calls_per_attempt": 1}


def authorized(plan):
    frozen = plan.get("maintenance")
    try:
        return isinstance(frozen, dict) and frozen == policy(frozen.get("model"))
    except ValueError:
        return False


def _main_tex(path):
    path = _contained(path, _TEX)
    if not path.exists() and not path.is_symlink():
        return None
    if _regular(path).st_size > 1_048_576:
        return None
    return path.read_bytes()


def _attribution(champion, candidate, proposals, synthesis):
    """Only attribute a broken TeX structure to an exact, reproducible write."""
    if not all((champion, candidate, synthesis)):
        return None
    before, after = _main_tex(champion), _main_tex(candidate)
    if before is None or before == after or not _latex_structurally_valid(before.decode("utf-8")):
        return None
    if after is not None and _latex_structurally_valid(after.decode("utf-8")):
        return None
    writers = [(proposal, operation) for proposal in proposals
               for operation in proposal["patch_or_operations"].get("operations", ())
               if operation["target"] == _TEX and operation["op"] in {"add", "replace", "remove"}]
    if len(writers) != 1:
        return None
    proposal, operation = writers[0]
    expected = None if operation["op"] == "remove" else operation["value"].encode("utf-8")
    role = proposal["role_id"]
    if after != expected or not _WORKER.fullmatch(role):
        return None
    receipt = synthesis["decision"]["proposal_receipts"][proposal["proposal_id"]]
    result = {"kind": "invalid_main_tex", "role": role, "proposal_sha256": receipt["sha256"],
              "source_before_sha256": sha256(before).hexdigest(),
              "source_after_sha256": sha256(after).hexdigest() if after is not None else None}
    return {"id": identity(result), **result}


class Maintenance:
    def __init__(self, root: Path, plan, *, clock=time.monotonic):
        self.root = root
        self.plan = plan
        self.clock = clock
        self.phase = "ingestion"
        self.events = deque(maxlen=1024)
        self.sequence = 0

    def tick(self, phase, cycle, status="started", *, role=None):
        if phase not in _PHASES or status not in _STATUSES or (role is not None and not _WORKER.fullmatch(role)):
            raise MaintenanceError("invalid maintenance progress event")
        if role is None:
            self.phase = phase
        self.sequence += 1
        self.events.append((self.clock(), {"sequence": self.sequence, "cycle": cycle, "phase": phase,
                                          "status": status, **({"role": role} if role else {})}))

    def stop(self, outcome, *, cycle, guard, ledger, champion=None, candidate=None, report=None,
             synthesis=None, proposals=(), worker_state=None, wait_for_dispatch=None):
        status = outcome["status"]
        if status not in {"blocked", "gates_failed", "stopped"} or "terminal_correction" in outcome:
            return None
        if status == "stopped" and (self.phase not in {"jury", "post_jury"}
                                    or outcome.get("action") not in _DECISIONS):
            return None
        if status == "blocked" and self.phase == "workers" and outcome.get("stage") not in _FAULTS:
            return None
        now = self.clock()
        failed = sorted({gate["gate_id"] for gate in (report or {}).get("gates", ())
                         if gate["gate_id"] in _GATE_IDS and gate["passed"] is False})
        attribution = _attribution(champion, candidate, proposals, synthesis) if set(failed) & {
            "latex_compile_safe", "correctness_math"} else None
        fault = outcome.get("stage")
        state = outcome.get("state")
        action = outcome.get("action")
        context = {
            "version": 1, "cycle": cycle, "phase": self.phase, "stop": status, "window_seconds": _WINDOW,
            "state": state if state in _STATES else None,
            "decision": action if action in _DECISIONS else None,
            "fault": fault if fault in _FAULTS else None, "failed_gates": failed, "attribution": attribution,
            "events": [dict(event, seconds_before=round(now - at, 3))
                       for at, event in self.events if 0 <= now - at <= _WINDOW],
        }
        model = self.plan["maintenance"]["model"]
        incident = {"model": model, "context": context, "attempt": self.root.name,
                    "started_at": datetime.now(timezone.utc).isoformat(), "plan_sha256": identity(self.plan)}
        descriptor = self._write("incident", incident)
        try:
            guard()
            if ledger is not None:
                ledger.assert_new_inference_permitted()
                if ledger.status(read_only=True)["open_reservations"]:
                    raise MaintenanceError("open reservations")
        except (ValueError, RuntimeError):
            return self._finish(descriptor, {"status": "held"})
        try:
            with wait_for_dispatch(model) if wait_for_dispatch is not None else nullcontext():
                guard()
                if ledger is not None:
                    ledger.assert_new_inference_permitted()
                self._write("dispatch", {"incident_sha256": descriptor, "model": model})
                diagnosis, usage = diagnose(context, model)
        except (OSError, HTTPException, InferenceError, ValueError) as error:
            return self._finish(descriptor, {"status": "unavailable", "error": type(error).__name__})
        result = {"status": "diagnosed", "diagnosis": diagnosis, "usage": usage}
        if diagnosis["action"] in {"return", "discard"}:
            role = attribution["role"]
            result["disposition"] = {"role": role, "proposal_sha256": attribution["proposal_sha256"],
                                     "kind": attribution["kind"], "action": diagnosis["action"],
                                     "reviewer": ("latex_compile_safe" if "latex_compile_safe" in failed
                                                  else "correctness_math")}
            if diagnosis["action"] == "return":
                task = worker_state["children"][role]
                result["disposition"].update(cycle=cycle, task_sha256=task["task_hash"], champion=champion.name,
                                             latex_sha256=tree_hash(_contained(champion, "latex-source", True)))
        return self._finish(descriptor, result)

    def _write(self, name, value):
        return _freeze(self.root, _contained(self.root, f"{_DIRECTORY}/{name}.json"), value)

    def _finish(self, incident, result):
        self._write("result", {"incident_sha256": incident, **result})
        return {"locator": f"{_DIRECTORY}/result.json", **result}


def read_return(root, plan):
    from ..orchestrator import Orchestrator

    previous = _read(_contained(root, "run-plan.json"))
    if any(previous.get(name) != plan.get(name) for name in
           ("source", "source_zip", "manuscript_review_gates_sha256", "albert_sha256",
            "albert_gates_sha256", "math_evidence_policy_sha256")):
        raise MaintenanceError("a fonte ou o verificador diverge da tentativa devolvida")
    result = _read(_contained(root, f"{_DIRECTORY}/result.json"), sealed=True)
    incident = _read(_contained(root, f"{_DIRECTORY}/incident.json"), sealed=True)
    outcome = _read(_contained(root, "outcome.json"))
    if (not authorized(previous) or result["incident_sha256"] != identity(incident)
            or incident["plan_sha256"] != identity(previous) or incident["attempt"] != root.name
            or outcome.get("maintenance") != {"locator": f"{_DIRECTORY}/result.json",
                                              **{key: value for key, value in result.items() if key != "incident_sha256"}}):
        raise MaintenanceError("a devolução de manutenção diverge do incidente")
    disposition = result.get("disposition") or {}
    if (disposition.get("action") != "return" or disposition.get("kind") != "invalid_main_tex"
            or not _WORKER.fullmatch(disposition.get("role", ""))
            or not _HASH.fullmatch(disposition.get("proposal_sha256", ""))
            or not _HASH.fullmatch(disposition.get("task_sha256", ""))
            or not re.fullmatch(r"v[0-9]+", disposition.get("champion", ""))
            or type(disposition.get("cycle")) is not int or disposition["cycle"] < 0):
        raise MaintenanceError("essa tentativa não tem uma devolução para um worker")
    run = "ingest-" + previous["source"]["sha256"]
    task_path = _contained(root, f"workspaces/{run}/cycle-{disposition['cycle']:04d}/{disposition['role']}/task.json")
    raw = task_path.read_bytes() if _regular(task_path).st_size <= 65_536 else b""
    task = json.loads(raw)
    orchestration = Orchestrator(root)._state(run)
    champion = _contained(root, f"versions/champion/{disposition['champion']}", True)
    _regular(_contained(champion, "manifest.json", True))
    base = _read(_contained(champion, "manifest.json", True))
    check_source(disposition, champion)
    if (sha256(raw).hexdigest() != disposition["task_sha256"]
            or orchestration["children"][disposition["role"]]["task_hash"] != disposition["task_sha256"]
            or orchestration["receipts"][disposition["role"]]["sha256"] != disposition["proposal_sha256"]
            or task["run_id"] != run or task["role_id"] != disposition["role"]
            or task["cycle_id"] != disposition["cycle"] or task["base_hash"] != base["content_hash"]):
        raise MaintenanceError("a tarefa original diverge do recibo do worker")
    return {"attempt": root.name, "incident_sha256": result["incident_sha256"], **disposition,
            "original_base_hash": task["base_hash"],
            "task": _task_contract(root, task)}


def check_source(handoff, champion):
    if tree_hash(_contained(champion, "latex-source", True)) != handoff["latex_sha256"]:
        raise MaintenanceError("os arquivos LaTeX mudaram desde a tarefa devolvida")


def _task_contract(root, task):
    # M3 timestamps can change the base hash and therefore the ID of the
    # same provenance claim. Compare its content while preserving new task IDs.
    scope = task["scope"]
    if any(item.startswith("clm-") for item in scope):
        claims = Blackboard(root).claims(task["run_id"])
        scope = [
            "provenance:" + identity({key: claims[item][key] for key in ("text", "type", "location", "evidence")})
            if claims.get(item, {}).get("type") == "provenance" and not claims[item]["dependencies"] else item
            for item in scope
        ]
    return {"scope": sorted(scope), **{key: task[key] for key in (
        "activation_mode", "prompt_version", "requested_output_schema", "constraints",
    )}}


def worker_context(root, handoff, task):
    if handoff is None or task["role_id"] != handoff["role"] or task["cycle_id"] != 0:
        return ""
    if _task_contract(root, task) != handoff["task"]:
        raise MaintenanceError("a tarefa atual diverge da tarefa original da devolução")
    return (
        "# Devolução da manutenção do LOOP\n"
        "A substituição anterior de latex-source/paper.tex deixou o documento principal incompleto. "
        "Use a fonte autorizada nesta tarefa. Se propuser uma substituição, entregue o documento "
        "LaTeX completo com preâmbulo e ambiente document. Para uma observação, use annotate. "
        "A nova candidata seguirá para a mesma validação."
    )
