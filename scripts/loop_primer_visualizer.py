#!/usr/bin/env python3
"""Read-only real-time animated CLI schematic for LOOP-PRIMER execution."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import json
import os
from pathlib import Path
import re
import stat
import sys
import time
from typing import Any

if __package__:
    from . import local_loopback_full_cycle as runner
    from . import watch_loop_cycles as watcher
else:
    import local_loopback_full_cycle as runner
    import watch_loop_cycles as watcher
from article_loop.observability import ObservabilityError, StructuredLogger
from article_loop.store import DurableStore, StoreError


SPINNER = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")
FWD_FRAMES = ("▶··", "·▶·", "··▶", "══▶")
REV_FRAMES = ("··◀", "·◀·", "◀··", "◀══")
LOOP_FRAMES = (
    "◀═══════ [DOC] ═══════╝",
    "◀═════ [DOC] ═════════╝",
    "◀═══ [DOC] ═══════════╝",
    "◀═ [DOC] ═════════════╝",
    "◀═════════ [DOC] ═════╝",
    "◀═══════════ [DOC] ═══╝",
)

STAGE_ORDER = (
    "ingest",
    "plan",
    "departments",
    "synthesis",
    "merge",
    "gates",
    "jury",
    "diagnosis",
    "decision",
    "finalize",
)

STAGE_LABELS = {
    "ingest": "M3 INGESTÃO",
    "plan": "M00 PLANO",
    "departments": "DEPARTAMENTOS",
    "synthesis": "SÍNTESE S10..S50",
    "merge": "MERGE CANÔNICO",
    "gates": "GATES LOCAIS",
    "jury": "JÚRI CEGO M8",
    "diagnosis": "DIAGNÓSTICO M9",
    "decision": "DECISÃO M10",
    "finalize": "FINALIZADOR",
}

DEPARTMENTS = (
    ("S10", "Estrutural", ("W11", "W12", "W13")),
    ("S20", "Verif.Mat.", ("W23", "W21", "W22")),
    ("S30", "Fortalec.", ("W31", "W32", "W33")),
    ("S40", "Textual", ("W41", "W42", "W43")),
    ("S50", "Formatação", ("W51", "W52", "W53")),
)

# ADR-138: shown only in the cycles that use them.
EXTENSION_DEPARTMENTS = (
    ("S70", "análise do documento", ("W71", "W72", "W73")),
    ("S60", "assuntos relacionados", ("W61", "W62", "W63")),
)

ROLE_SHORT_DESC = {
    "W11": "Resumo/Intro",
    "W12": "Arq. Lógica",
    "W13": "Contrib/Concl",
    "W21": "Def/Hipóteses",
    "W22": "Teor./Provas",
    "W23": "Cálc./Reprod",
    "W31": "Enunc./Const",
    "W32": "Generaliz.",
    "W33": "Aplic./Exemp",
    "W41": "Ort./Gramát.",
    "W42": "Semântica",
    "W43": "Coesão/Estilo",
    "W51": "LaTeX/Refs",
    "W52": "Eq./Fig./Tab",
    "W53": "Conf. PDF",
    "W61": "Cartografia",
    "W62": "Curadoria",
    "W63": "Integração",
    "W71": "Lacunas",
    "W72": "Obrigações",
    "W73": "Fechamento",
    "juror-math": "Jurado Mat.",
    "juror-contrib": "Jurado Contr.",
    "juror-clarity": "Jurado Clar.",
    "meta-reviewer": "Meta-Revisor",
}

JURY_ROLES = (
    ("juror-math", "J-Math", 2),
    ("juror-contrib", "J-Contrib", 2),
    ("juror-clarity", "J-Clarity", 2),
    ("meta-reviewer", "Meta-Rev", 1),
)

ACTION_LABELS = {
    "PROMOTE": "PROMOTE",
    "ARCHIVE_PARETO": "PARETO",
    "REJECT": "REJECT",
    "REFOCUS_AND_CONTINUE": "REFOCUS",
    "CONTINUE_UNCHANGED": "CONTINUE",
    "REQUEST_EXTRA_JUDGMENT": "EXTRA-JÚRI",
    "PAUSE": "PAUSE",
    "FINALIZE": "FINALIZE",
    "ABORT_TECHNICAL": "ABORT",
}

# Semantic style tokens mapped to curses color pairs or ANSI SGR codes.
ANSI_STYLES = {
    "default": "",
    "bold": "\x1b[1m",
    "dim": "\x1b[2m",
    "header": "\x1b[1;36m",
    "active": "\x1b[1;96m",
    "doc": "\x1b[1;93m",
    "done": "\x1b[32m",
    "done_bold": "\x1b[1;32m",
    "warn": "\x1b[33m",
    "error": "\x1b[1;31m",
    "jury": "\x1b[1;35m",
    "frozen": "\x1b[90m",
    "border": "\x1b[36m",
}
ANSI_RESET = "\x1b[0m"


@dataclass
class CycleRecord:
    cycle_index: int  # 0-based
    cycle_number: int  # 1-based
    state: str | None = None
    states: list[str] = field(default_factory=list)
    decision: str | None = None
    champion_before: str = "v0000"
    champion_after: str = "v0000"
    activation: dict[str, str] = field(default_factory=dict)
    departments: dict[str, dict[str, Any]] = field(default_factory=dict)
    worker_status: dict[str, str] = field(default_factory=dict)
    worker_models: dict[str, str] = field(default_factory=dict)
    jury_counts: dict[str, int] = field(default_factory=dict)
    jury_rejected: dict[str, int] = field(default_factory=dict)
    gate_passed: bool | None = None
    gate_failed_names: list[str] = field(default_factory=list)
    gate_total: int = 0
    calls_done: int = 0
    calls_rejected: int = 0
    tokens_total: int = 0
    wall_seconds: float = 0.0
    in_flight_role: str | None = None
    in_flight_model: str | None = None
    waiting_role: str | None = None
    waiting_model: str | None = None
    in_flight_evaluator_slot: int | None = None


@dataclass
class LiveState:
    attempt_id: str
    run_id: str = ""
    source_label: str = "paper.tex"
    execution_status: str = "waiting"  # waiting, running, finished, interrupted
    outcome_status: str | None = None
    outcome_cause: str = ""
    elapsed_seconds: int = 0
    cycle_limit: int | None = None
    championless_limit: int | None = None
    completed_cycles: int = 0
    rejected_cycles: int = 0
    champion_promotions: int = 0
    cycles_without_champion: int = 0
    stop_reasons: list[str] = field(default_factory=list)
    current_champion: str = "v0000"
    cycles: list[CycleRecord] = field(default_factory=list)
    active_cycle_index: int = 0
    active_stage: str = "ingest"
    stage_states: dict[str, str] = field(default_factory=dict)
    doc_location: str = "M3 INGESTÃO"
    doc_detail: str = "Aguardando início do ciclo"
    loop_returning: bool = False
    maintenance_active: bool = False
    pending_return_role: str | None = None
    recent_steps: list[tuple[str, str]] = field(default_factory=list)  # (text, style)
    total_calls: int = 0
    total_rejected_calls: int = 0
    total_tokens: int = 0
    role_models: dict[str, str] = field(default_factory=dict)


@dataclass
class StyledLine:
    text: str
    style: str = "default"


def _fmt_duration(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def _fmt_tokens(tokens: int) -> str:
    if tokens >= 1_000_000:
        return f"{tokens / 1_000_000:.2f}M"
    if tokens >= 1_000:
        return f"{tokens / 1_000:.1f}k"
    return str(tokens)


def _short_model(model: str | None, limit: int = 24) -> str:
    if not model:
        return ""
    value = model.split("/", 1)[-1]
    if len(value) <= limit:
        return value
    return value[: max(1, limit - 1)] + "…"


def _time_hms(iso_ts: str | None) -> str:
    if not iso_ts or not isinstance(iso_ts, str):
        return "--:--:--"
    try:
        parsed = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
        return parsed.astimezone().strftime("%H:%M:%S")
    except ValueError:
        return iso_ts[11:19] if len(iso_ts) >= 19 else "--:--:--"


def _read_small_json(path: Path, limit: int = 1_048_576) -> dict[str, Any] | None:
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                return None
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            return None
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else None
    except (OSError, ValueError):
        return None


def _read_champion_id(attempt_root: Path) -> str | None:
    pointer = _read_small_json(attempt_root / "versions/champion/current.json", 65_536)
    if pointer and isinstance(pointer.get("version_id"), str):
        return pointer["version_id"]
    if pointer and isinstance(pointer.get("champion_id"), str):
        return pointer["champion_id"]
    return None


def _stage_map_for_cycle(record: CycleRecord, *, is_running: bool, cycle_limit: int | None,
                         execution_status: str) -> tuple[dict[str, str], str, bool]:
    """Compute per-stage status ('done', 'active', 'error', 'pending') and loop_returning."""
    states = set(record.states)
    current = record.state
    stages = {stage: "pending" for stage in STAGE_ORDER}
    loop_returning = False

    # Cycle > 0 inherits completed M3 ingestion from cycle 0.
    if record.cycle_index > 0 or "SOURCE_READY" in states:
        stages["ingest"] = "done"
    elif current in ("NEW", "INGESTED"):
        stages["ingest"] = "active"
    else:
        stages["ingest"] = "active" if is_running else "pending"

    if "CYCLE_PLANNED" in states:
        stages["plan"] = "done"
    if "DEPARTMENTS_RUNNING" in states:
        stages["departments"] = "active"
    if "SYNTHESIS_READY" in states:
        stages["departments"] = "done"
        stages["synthesis"] = "done"
    if "CANDIDATE_BUILT" in states:
        stages["departments"] = "done"
        stages["synthesis"] = "done"
        stages["merge"] = "done"
    if "CYCLE_REJECTED" in states:
        stages["gates"] = "error"
    elif "GATES_PASSED" in states:
        stages["gates"] = "done"
    if "EVALUATED" in states:
        stages["jury"] = "done"
    if "DIAGNOSED" in states:
        stages["diagnosis"] = "done"
    if "DECIDED" in states:
        stages["decision"] = "done"
    if "COMMITTING" in states:
        stages["finalize"] = "active"
    if "CYCLE_COMPLETE" in states:
        stages["finalize"] = "done"

    # Determine the live active stage based on the latest durable state.
    if current is None or current in ("NEW", "INGESTED"):
        active = "ingest"
        stages["ingest"] = "active"
    elif current == "SOURCE_READY":
        active = "plan"
        stages["plan"] = "active"
    elif current == "CYCLE_PLANNED":
        active = "departments"
        stages["departments"] = "active"
    elif current == "DEPARTMENTS_RUNNING":
        if len(record.departments) >= _packages(record) and record.in_flight_role is None:
            active = "synthesis"
            stages["synthesis"] = "active"
        else:
            active = "departments"
            stages["departments"] = "active"
    elif current == "SYNTHESIS_READY":
        active = "merge"
        stages["merge"] = "active"
    elif current == "CANDIDATE_BUILT":
        active = "gates"
        stages["gates"] = "active"
    elif current == "GATES_PASSED":
        active = "jury"
        stages["jury"] = "active"
    elif current == "EVALUATED":
        active = "diagnosis"
        stages["diagnosis"] = "active"
    elif current == "DIAGNOSED":
        active = "decision"
        stages["decision"] = "active"
    elif current in ("DECIDED", "COMMITTING"):
        active = "finalize"
        stages["finalize"] = "active"
    elif current in ("CYCLE_COMPLETE", "CYCLE_REJECTED"):
        active = "finalize" if current == "CYCLE_COMPLETE" else "gates"
        if execution_status == "running" and (cycle_limit is None or record.cycle_number < cycle_limit):
            loop_returning = True
    elif current == "TECHNICAL_FAILURE":
        active = next((s for s in reversed(STAGE_ORDER) if stages[s] != "pending"), "ingest")
        stages[active] = "error"
    else:
        active = "finalize"

    if execution_status in ("finished", "interrupted") and current not in ("CYCLE_COMPLETE",):
        if stages.get(active) == "active":
            stages[active] = "error"

    return stages, active, loop_returning


def collect_live_state(attempt_id: str, *, elapsed_seconds: int = 0,
                       previous: LiveState | None = None) -> LiveState:
    """Collect a read-only live projection of one attempt for animated CLI rendering."""
    try:
        attempt_root = runner._attempt_dir(attempt_id)
        if not attempt_root.is_dir():
            return previous or LiveState(attempt_id=attempt_id, elapsed_seconds=elapsed_seconds)
        plan = runner._read_plan(attempt_root)
    except (OSError, ValueError, runner.LocalCycleError):
        if previous is not None:
            previous.elapsed_seconds = elapsed_seconds
            return previous
        return LiveState(attempt_id=attempt_id, elapsed_seconds=elapsed_seconds)

    source = plan.get("source") or {}
    source_rel = str(source.get("relative_path") or "paper.tex")
    source_label = Path(source_rel).name
    source_hash = str(source.get("sha256") or "")
    run_id = "ingest-" + source_hash if re.fullmatch(r"[a-f0-9]{64}", source_hash) else ""
    cycle_policy = plan.get("cycle_policy") or {}
    cycle_limit = cycle_policy.get("max_completed_cycles")
    if cycle_limit is None:
        cycle_limit = (plan.get("limits") or {}).get("max_cycles")
    championless_limit = cycle_policy.get("max_cycles_without_champion")

    role_models: dict[str, str] = {}
    inference_sel = plan.get("inference_selection") or {}
    if isinstance(inference_sel, dict):
        roles_map = inference_sel.get("roles") or {}
        targets_map = inference_sel.get("targets") or {}
        if isinstance(roles_map, dict) and isinstance(targets_map, dict):
            for role, target_id in roles_map.items():
                target = targets_map.get(target_id)
                if isinstance(target, dict) and isinstance(target.get("model"), str):
                    role_models[role] = target["model"]

    try:
        files = watcher.inventory(attempt_root)
        exec_status = watcher._execution_status(attempt_root, files)
    except OSError:
        if previous is not None:
            previous.elapsed_seconds = elapsed_seconds
            return previous
        return LiveState(attempt_id=attempt_id, run_id=run_id, source_label=source_label,
                         elapsed_seconds=elapsed_seconds, cycle_limit=cycle_limit,
                         championless_limit=championless_limit, role_models=role_models)

    events: list[dict[str, Any]] = []
    logs: list[dict[str, Any]] = []
    if run_id:
        try:
            events = DurableStore(attempt_root, read_only=True).read_events(run_id)
        except (OSError, StoreError, ValueError):
            if previous is not None:
                previous.elapsed_seconds = elapsed_seconds
                return previous
        try:
            logs = StructuredLogger(attempt_root, run_id, read_only=True).read_events()
        except (OSError, ObservabilityError, ValueError):
            if previous is not None:
                previous.elapsed_seconds = elapsed_seconds
                return previous

    progress: dict[str, Any] = {}
    try:
        progress = runner.cycle_status(attempt_id)
    except (OSError, ValueError, runner.LocalCycleError):
        progress = {}

    outcome_doc = _read_small_json(attempt_root / "outcome.json") if "outcome.json" in files else {}
    outcome_doc = outcome_doc or {}
    maintenance_active = "state/maintenance/incident.json" in files and exec_status == "running"
    pending_return_role = None
    try:
        pending = runner.pending_inputs(attempt_id)
        if pending:
            pending_return_role = str(pending[0].get("from_role") or "")
    except (OSError, ValueError, runner.LocalCycleError):
        pending_return_role = None

    cycles_by_id: dict[int, CycleRecord] = {}

    def get_cycle(cid: int) -> CycleRecord:
        if cid not in cycles_by_id:
            cycles_by_id[cid] = CycleRecord(cycle_index=cid, cycle_number=cid + 1)
        return cycles_by_id[cid]

    step_entries: list[tuple[str, str, str]] = []  # (iso_ts, text, style)
    champion_tracker = "v0000"
    promo_count = 0

    for ev in events:
        cid = int(ev.get("cycle_id", 0))
        rec = get_cycle(cid)
        if not rec.states:
            rec.champion_before = champion_tracker
            rec.champion_after = champion_tracker
        state_to = str(ev.get("state_to") or "")
        rec.state = state_to
        rec.states.append(state_to)
        ev_type = str(ev.get("event_type") or "")
        ts = str(ev.get("occurred_at") or "")
        payload = ev.get("payload") or {}
        if ev_type == "FINALIZATION_APPLIED":
            action = str(payload.get("action") or "")
            rec.decision = action
            if action == "PROMOTE":
                promo_count += 1
                champion_tracker = f"v{promo_count:04d}"
            rec.champion_after = champion_tracker
            step_entries.append((
                ts,
                f"{_time_hms(ts)} [C{cid + 1}] Decisão final: {action} (champion {rec.champion_after})",
                "done_bold" if action == "PROMOTE" else "warn",
            ))
        elif state_to in ("SOURCE_READY", "CYCLE_PLANNED", "SYNTHESIS_READY",
                          "CANDIDATE_BUILT", "GATES_PASSED", "CYCLE_REJECTED",
                          "EVALUATED", "DIAGNOSED", "DECIDED"):
            style = "error" if state_to == "CYCLE_REJECTED" else "done" if state_to == "GATES_PASSED" else "default"
            step_entries.append((ts, f"{_time_hms(ts)} [C{cid + 1}] Estado → {state_to}", style))

    # Index activation, department packets, gate reports, and receipts directly from inventory.
    receipt_prefix = f"state/inference/{run_id}/receipts/" if run_id else ""
    workspace_prefix = f"workspaces/{run_id}/" if run_id else ""
    activation_re = re.compile(rf"state/blackboard/{re.escape(run_id)}/activation-c(\d+)\.json\Z") if run_id else None
    dept_re = re.compile(rf"{re.escape(workspace_prefix)}cycle-(\d+)/([A-Z]\d+)/department-packet\.json\Z") if run_id else None

    receipt_by_call: dict[str, dict[str, Any]] = {}
    for locator in files:
        if activation_re and (m := activation_re.fullmatch(locator)):
            doc = _read_small_json(attempt_root / locator)
            if doc and isinstance(doc.get("roles"), list):
                cid = int(doc.get("cycle_id", int(m.group(1))))
                rec = get_cycle(cid)
                for item in doc["roles"]:
                    rid = item.get("role_id")
                    mode = item.get("mode")
                    if isinstance(rid, str) and isinstance(mode, str):
                        rec.activation[rid] = mode
        elif dept_re and (m := dept_re.fullmatch(locator)):
            doc = _read_small_json(attempt_root / locator)
            if doc and isinstance(doc.get("department_id"), str):
                cid = int(doc.get("cycle_id", int(m.group(1))))
                dept_id = doc["department_id"]
                rec = get_cycle(cid)
                rec.departments[dept_id] = {
                    "status": doc.get("status", "ok"),
                    "proposals": len(doc.get("proposal_ids") or ()),
                }
        elif locator.startswith("state/gates/") and locator.endswith(".json"):
            doc = _read_small_json(attempt_root / locator)
            if doc and doc.get("run_id") == run_id and isinstance(doc.get("gates"), list):
                cid = int(doc.get("cycle_id", 0))
                rec = get_cycle(cid)
                gates_list = doc["gates"]
                rec.gate_passed = bool(doc.get("overall_pass"))
                rec.gate_total = len(gates_list)
                rec.gate_failed_names = [
                    str(g.get("gate_id")) for g in gates_list if not g.get("passed")
                ]
        elif receipt_prefix and locator.startswith(receipt_prefix) and locator.endswith(".json"):
            doc = _read_small_json(attempt_root / locator)
            if doc and doc.get("run_id") == run_id and isinstance(doc.get("call_id"), str):
                receipt_by_call[doc["call_id"]] = doc

    total_calls = 0
    total_rejected_calls = 0
    total_tokens = 0

    for call_id, receipt in sorted(receipt_by_call.items(), key=lambda pair: str(pair[1].get("created_at") or pair[0])):
        cid = int(receipt.get("cycle_id", 0))
        rec = get_cycle(cid)
        rec.calls_done += 1
        total_calls += 1
        in_tok = int(receipt.get("input_tokens") or 0)
        out_tok = int(receipt.get("output_tokens") or 0)
        rec.tokens_total += in_tok + out_tok
        total_tokens += in_tok + out_tok
        wall = float(receipt.get("wall_time_seconds") or 0.0)
        rec.wall_seconds += wall
        finish = str(receipt.get("finish_reason") or "")
        rejected = finish == "schema_invalid"
        if rejected:
            rec.calls_rejected += 1
            total_rejected_calls += 1
        role_id = receipt.get("role_id")
        actor_id = receipt.get("actor_id")
        model = str(receipt.get("model") or "")
        if isinstance(role_id, str) and role_id:
            rec.worker_status[role_id] = "rejected" if rejected else "done"
            rec.worker_models[role_id] = model
        elif isinstance(actor_id, str) and actor_id:
            rec.jury_counts[actor_id] = rec.jury_counts.get(actor_id, 0) + 1
            if rejected:
                rec.jury_rejected[actor_id] = rec.jury_rejected.get(actor_id, 0) + 1

    # Track real-time in-flight and waiting calls from structured logs!
    completed_calls = set(receipt_by_call.keys())
    in_flight_by_cycle: dict[int, list[dict[str, Any]]] = {}
    waiting_by_cycle: dict[int, dict[str, Any]] = {}
    call_meta: dict[str, dict[str, Any]] = {}

    for ev in logs:
        etype = ev.get("event_type")
        ts = str(ev.get("occurred_at") or "")
        p = ev.get("payload") or {}
        cid = int(p.get("cycle_id", 0)) if "cycle_id" in p else None
        call_id = p.get("call_id")
        if etype == "inference_waiting_model":
            target_cid = cid if cid is not None else (max(cycles_by_id) if cycles_by_id else 0)
            waiting_by_cycle[target_cid] = p
            role_txt = p.get("role_id") or p.get("target_id") or "modelo"
            step_entries.append((
                ts,
                f"{_time_hms(ts)} [C{target_cid + 1}] Aguardando modelo livre ({role_txt} · {_short_model(p.get('model'))})",
                "warn",
            ))
        elif etype == "inference_routed" and isinstance(call_id, str):
            target_cid = cid if cid is not None else (max(cycles_by_id) if cycles_by_id else 0)
            call_meta[call_id] = {"cycle_id": target_cid, **p}
            waiting_by_cycle.pop(target_cid, None)
            if call_id not in completed_calls:
                in_flight_by_cycle.setdefault(target_cid, []).append(p)
            role_label = p.get("role_id") or "Júri/Avaliação"
            step_entries.append((
                ts,
                f"{_time_hms(ts)} [C{target_cid + 1}] Despachado {role_label} ({_short_model(p.get('model'))})",
                "active",
            ))
        elif etype == "inference_receipt" and isinstance(call_id, str):
            meta = call_meta.get(call_id, {})
            rec_doc = receipt_by_call.get(call_id, {})
            target_cid = int(rec_doc.get("cycle_id", meta.get("cycle_id", 0)))
            actor = rec_doc.get("role_id") or rec_doc.get("actor_id") or meta.get("role_id") or "avaliação"
            wall = float(rec_doc.get("wall_time_seconds") or 0.0)
            finish = rec_doc.get("finish_reason") or p.get("reason_code") or "ok"
            step_entries.append((
                ts,
                f"{_time_hms(ts)} [C{target_cid + 1}] Recibo {actor} ({wall:.1f}s · {finish})",
                "error" if finish == "schema_invalid" else "done",
            ))
        elif etype in ("inference_context_blocked", "inference_uncertain", "gateway_unavailable"):
            target_cid = cid if cid is not None else (max(cycles_by_id) if cycles_by_id else 0)
            step_entries.append((
                ts,
                f"{_time_hms(ts)} [C{target_cid + 1}] Alerta: {etype}",
                "error",
            ))

    if not cycles_by_id:
        cycles_by_id[0] = CycleRecord(cycle_index=0, cycle_number=1)

    for cid, rec in sorted(cycles_by_id.items()):
        open_calls = in_flight_by_cycle.get(cid, [])
        if open_calls:
            for call in open_calls:  # Independent workers may be in flight together (ADR-135).
                if isinstance(call.get("role_id"), str) and call["role_id"]:
                    rec.worker_status[call["role_id"]] = "active"
                    rec.worker_models[call["role_id"]] = str(call.get("model") or "")
            latest = open_calls[-1]
            role_id = latest.get("role_id")
            model = str(latest.get("model") or "")
            if isinstance(role_id, str) and role_id:
                rec.in_flight_role = role_id
                rec.in_flight_model = model
            else:
                # Evaluator call in-flight (slot = completed jury calls + 1).
                done_jury = sum(rec.jury_counts.values())
                rec.in_flight_evaluator_slot = done_jury + 1
                rec.in_flight_model = model
                rec.in_flight_role = _infer_active_jury_role(rec.jury_counts)
        elif cid in waiting_by_cycle and exec_status == "running":
            w_info = waiting_by_cycle[cid]
            w_role = w_info.get("role_id")
            w_model = str(w_info.get("model") or "")
            if isinstance(w_role, str) and w_role:
                rec.waiting_role = w_role
                rec.waiting_model = w_model
                if rec.worker_status.get(w_role) not in ("done", "rejected"):
                    rec.worker_status[w_role] = "waiting"

    ordered_cycles = [cycles_by_id[cid] for cid in sorted(cycles_by_id)]
    active_cycle = ordered_cycles[-1]

    # When previous cycle finished and runner is still running, reflect champion accurately.
    disk_champ = _read_champion_id(attempt_root)
    current_champion = disk_champ or champion_tracker

    stage_states, active_stage, loop_returning = _stage_map_for_cycle(
        active_cycle,
        is_running=(exec_status == "running"),
        cycle_limit=cycle_limit,
        execution_status=exec_status,
    )

    doc_location, doc_detail = _describe_doc_location(
        active_cycle, active_stage, loop_returning, exec_status,
        maintenance_active, pending_return_role, current_champion,
    )

    # Sort recent steps chronologically by ISO timestamp and keep the latest 8.
    step_entries.sort(key=lambda item: item[0])
    recent_steps = [(text, style) for _, text, style in step_entries[-8:]]

    return LiveState(
        attempt_id=attempt_id,
        run_id=run_id,
        source_label=source_label,
        execution_status=exec_status,
        outcome_status=outcome_doc.get("status"),
        outcome_cause=str(outcome_doc.get("cause") or ""),
        elapsed_seconds=elapsed_seconds,
        cycle_limit=cycle_limit,
        championless_limit=championless_limit,
        completed_cycles=int(progress.get("completed_cycles", sum(c.state == "CYCLE_COMPLETE" for c in ordered_cycles))),
        rejected_cycles=int(progress.get("rejected_cycles", sum(c.state == "CYCLE_REJECTED" for c in ordered_cycles))),
        champion_promotions=int(progress.get("champion_promotions", promo_count)),
        cycles_without_champion=int(progress.get("cycles_without_champion", 0)),
        stop_reasons=list(progress.get("stop_reasons") or ()),
        current_champion=current_champion,
        cycles=ordered_cycles,
        active_cycle_index=active_cycle.cycle_index,
        active_stage=active_stage,
        stage_states=stage_states,
        doc_location=doc_location,
        doc_detail=doc_detail,
        loop_returning=loop_returning,
        maintenance_active=maintenance_active,
        pending_return_role=pending_return_role,
        recent_steps=recent_steps,
        total_calls=total_calls,
        total_rejected_calls=total_rejected_calls,
        total_tokens=total_tokens,
        role_models=role_models,
    )


def _infer_active_jury_role(jury_counts: dict[str, int]) -> str:
    for role_id, _, target_calls in JURY_ROLES:
        if jury_counts.get(role_id, 0) < target_calls:
            return role_id
    return "meta-reviewer"


def _describe_doc_location(cycle: CycleRecord, active_stage: str, loop_returning: bool,
                           exec_status: str, maintenance_active: bool,
                           pending_return_role: str | None, champion: str) -> tuple[str, str]:
    if maintenance_active:
        return "MANUTENÇÃO", "Agente de manutenção diagnosticando parada"
    if pending_return_role:
        return f"DEVOLUÇÃO {pending_return_role}", f"{pending_return_role} aguarda esclarecimento"
    if loop_returning:
        return (
            f"RETORNO → CICLO {cycle.cycle_number + 1}",
            f"Champion {champion} voltando ao M00 para próximo loop",
        )
    if exec_status == "finished":
        action = cycle.decision or cycle.state or "concluído"
        return f"ENCERRADO ({action})", f"Champion vigente: {champion}"
    if active_stage == "departments":
        if cycle.in_flight_role:
            desc = ROLE_SHORT_DESC.get(cycle.in_flight_role, cycle.in_flight_role)
            model = _short_model(cycle.in_flight_model, 22)
            return f"{cycle.in_flight_role} ({desc})", f"Inferência ativa · {model}" if model else "Inferência ativa"
        if cycle.waiting_role:
            return f"FILA {cycle.waiting_role}", f"Aguardando modelo {_short_model(cycle.waiting_model, 22)}"
        return "DEPARTAMENTOS", f"{len(cycle.departments)}/{_packages(cycle)} pacotes departamentais"
    if active_stage == "jury":
        done_jury = sum(cycle.jury_counts.values())
        role = cycle.in_flight_role or _infer_active_jury_role(cycle.jury_counts)
        desc = ROLE_SHORT_DESC.get(role, role)
        model = _short_model(cycle.in_flight_model, 22)
        return f"{desc} ({done_jury}/7)", f"Avaliação cega A/B·B/A · {model}" if model else "Avaliação cega A/B·B/A"
    return STAGE_LABELS.get(active_stage, active_stage), f"Ciclo {cycle.cycle_number} · estado {cycle.state or 'iniciando'}"


def _stage_badge(stage_id: str, status: str, spin: str, *, short: bool = False) -> str:
    short_names = {
        "ingest": "M3 ING",
        "plan": "M00 PLAN",
        "departments": "5S/15W",
        "synthesis": "SÍNTESE",
        "merge": "MERGE",
        "gates": "GATES",
        "jury": "JÚRI M8",
        "diagnosis": "DIAG M9",
        "decision": "DEC M10",
        "finalize": "FINAL M10",
    }
    label = short_names[stage_id] if short else STAGE_LABELS[stage_id]
    icon = {"done": "✓", "active": spin, "error": "✗", "pending": "·"}.get(status, "·")
    if status == "active":
        return f"▶[{icon} {label}]"
    return f"[{icon} {label}]"


def _arrow_fwd(left_status: str, right_status: str, tick: int) -> str:
    if right_status == "active" or (left_status == "active" and right_status == "pending"):
        return FWD_FRAMES[tick % len(FWD_FRAMES)]
    if left_status == "done" and right_status in ("done", "active", "error"):
        return "══▶"
    return "···"


def _arrow_rev(right_status: str, left_status: str, tick: int) -> str:
    if left_status == "active" or (right_status == "active" and left_status == "pending"):
        return REV_FRAMES[tick % len(REV_FRAMES)]
    if right_status == "done" and left_status in ("done", "active", "error"):
        return "◀══"
    return "···"


def _worker_token(cycle: CycleRecord, role_id: str, spin: str) -> str:
    status = cycle.worker_status.get(role_id)
    if status == "active":
        return f"{spin}{role_id}"
    if status == "waiting":
        return f"⏳{role_id}"
    if status == "done":
        return f"✓{role_id}"
    if status == "rejected":
        return f"✗{role_id}"
    mode = cycle.activation.get(role_id)
    if mode == "FREEZE":
        return f"❄{role_id}"
    if mode in ("RUN", "CHECK", "SHIFT"):
        return f"·{role_id}"
    return f"·{role_id}"


def _extensions(cycle: CycleRecord) -> tuple:
    return tuple(item for item in EXTENSION_DEPARTMENTS if item[0] in cycle.activation)


def _packages(cycle: CycleRecord) -> int:
    """Department packets that the cycle delivers; an expansion freezes the other departments."""
    if not _extensions(cycle):
        return 5
    return sum(role.startswith("S") and mode != "FREEZE" for role, mode in cycle.activation.items())


def _extension_summary(cycle: CycleRecord, spin: str) -> str:
    return "   ".join(f"{department} {title}: " + " ".join(_worker_token(cycle, role, spin) for role in roles)
                      for department, title, roles in _extensions(cycle))


def _dept_box_lines(dept_id: str, title: str, workers: tuple[str, ...],
                    cycle: CycleRecord, spin: str, box_w: int) -> list[str]:
    inner = box_w - 2
    head = f"─ {dept_id} {title} "
    top = "┌" + head[:inner] + "─" * max(0, inner - len(head)) + "┐"
    w_tokens = " ".join(_worker_token(cycle, w, spin) for w in workers)
    pkt = cycle.departments.get(dept_id)
    if pkt is not None:
        s_tag = f"✓{pkt['proposals']}p"
    elif cycle.activation.get(dept_id) == "FREEZE":
        s_tag = "❄"
    elif any(cycle.worker_status.get(w) == "active" for w in workers):
        s_tag = f"{spin}"
    else:
        s_tag = "·"
    body = f" {w_tokens} {s_tag}"
    body = body[:inner].ljust(inner)
    mid = "│" + body + "│"
    bot = "└" + "─" * inner + "┘"
    return [top, mid, bot]


def _jury_summary(cycle: CycleRecord, active_stage: str, spin: str) -> str:
    parts = []
    done_total = sum(cycle.jury_counts.values())
    for role_id, label, needed in JURY_ROLES:
        count = cycle.jury_counts.get(role_id, 0)
        rej = cycle.jury_rejected.get(role_id, 0)
        if active_stage == "jury" and cycle.in_flight_role == role_id:
            marks = "✓" * min(count, needed) + spin + "·" * max(0, needed - count - 1)
        elif count >= needed:
            marks = "✗" * needed if rej >= needed else "✓" * needed
        else:
            marks = "✓" * count + "·" * (needed - count)
        parts.append(f"{label}[{marks}]")
    header_count = f"{done_total}/7" if done_total <= 7 else f"7/7 +{done_total - 7} extra"
    return f"JÚRI CEGO ({header_count}):  " + "  ".join(parts)


def _gates_summary(cycle: CycleRecord, active_stage: str, spin: str) -> str:
    if cycle.gate_passed is True:
        return f"GATES LOCAIS: ✓ {cycle.gate_total}/{cycle.gate_total} aprovados (LaTeX · PDF · Refs · Integridade · Claims · Math)"
    if cycle.gate_passed is False:
        failed = ", ".join(cycle.gate_failed_names[:4]) or "falha"
        return f"GATES LOCAIS: ✗ Rejeitado ({failed})"
    if active_stage == "gates":
        return f"GATES LOCAIS: {spin} executando compilação LaTeX, PDF, referências, integridade e claims..."
    return "GATES LOCAIS: aguardando challenger do Merge Canônico"


def _cycle_trail_line(rec: CycleRecord, *, is_active: bool, exec_status: str, spin: str) -> StyledLine:
    if rec.state == "CYCLE_COMPLETE":
        action = ACTION_LABELS.get(rec.decision or "", rec.decision or "OK")
        champ_str = f"{rec.champion_before}→{rec.champion_after}" if rec.champion_after != rec.champion_before else rec.champion_after
        icon = "★" if rec.decision == "PROMOTE" else "✓"
        style = "done_bold" if rec.decision == "PROMOTE" else "done"
        gate_txt = "Gates OK" if rec.gate_passed else "Gates"
        text = (f" {icon} C{rec.cycle_number:<2d} {action:<9} ({champ_str:<11})  "
                f"{rec.calls_done:>2d} chamadas  {len(rec.departments)}/{_packages(rec)} S  {gate_txt:<8}  {_fmt_duration(rec.wall_seconds)}")
        return StyledLine(text, style)
    if rec.state == "CYCLE_REJECTED":
        failed = ",".join(rec.gate_failed_names[:2]) or "gate"
        text = (f" ✗ C{rec.cycle_number:<2d} {'REJEITADO':<9} ({rec.champion_before:<11})  "
                f"{rec.calls_done:>2d} chamadas  {len(rec.departments)}/{_packages(rec)} S  falha: {failed}")
        return StyledLine(text, "error")
    marker = spin if (is_active and exec_status == "running") else "●"
    st_label = rec.state or "INICIANDO"
    extra = ""
    if rec.in_flight_role:
        extra = f"Ativo: {rec.in_flight_role}"
    elif rec.waiting_role:
        extra = f"Fila: {rec.waiting_role}"
    elif rec.gate_passed:
        extra = f"Júri {sum(rec.jury_counts.values())}/7"
    tag = "  ◄ DOC AQUI" if is_active and exec_status == "running" else ""
    text = (f" {marker} C{rec.cycle_number:<2d} {st_label:<19}  "
            f"{rec.calls_done:>2d} chamadas  {len(rec.departments)}/{_packages(rec)} S  {extra:<14}{tag}")
    return StyledLine(text, "active" if is_active else "default")


def _fit(text: str, inner_w: int) -> str:
    if len(text) > inner_w:
        return text[: max(0, inner_w - 1)] + "…" if inner_w >= 1 else ""
    return text.ljust(inner_w)


def render_lines(state: LiveState, width: int, height: int, tick: int) -> list[StyledLine]:
    """Render responsive, animated architectural schematic lines for curses or ANSI."""
    spin = SPINNER[tick % len(SPINNER)]
    cycle = state.cycles[-1] if state.cycles else CycleRecord(0, 1)
    total_str = f"{cycle.cycle_number}/{state.cycle_limit}" if state.cycle_limit is not None else f"{cycle.cycle_number}/∞"

    if width < 60 or height < 16:
        # Ultra-compact fallback for tiny terminals.
        lines = [
            StyledLine(f"LOOP-PRIMER · Ciclo {total_str} · {_fmt_duration(state.elapsed_seconds)}", "header"),
            StyledLine(f"Doc: {spin} {state.doc_location}  |  Champ: {state.current_champion}", "doc"),
            StyledLine(f"Concluídos: {state.completed_cycles}  Rej: {state.rejected_cycles}  Cham: {state.total_calls}", "default"),
        ]
        for rec in state.cycles[-3:]:
            lines.append(_cycle_trail_line(rec, is_active=(rec is cycle), exec_status=state.execution_status, spin=spin))
        return lines[: max(1, height - 1)]

    if width < 96 or height < 24:
        return _render_compact(state, cycle, width, height, tick, spin, total_str)

    return _render_wide(state, cycle, width, height, tick, spin, total_str)


def _render_compact(state: LiveState, cycle: CycleRecord, width: int, height: int,
                    tick: int, spin: str, total_str: str) -> list[StyledLine]:
    inner = width - 4
    top = "╔" + "═" * (width - 2) + "╗"
    sep = "╠" + "═" * (width - 2) + "╣"
    bot = "╚" + "═" * (width - 2) + "╝"
    st = state.stage_states
    doc_icon = spin if state.execution_status == "running" else ("✓" if state.outcome_status == "complete" else "■")
    out: list[StyledLine] = [
        StyledLine(top, "border"),
        StyledLine("║ " + _fit(f"LOOP-PRIMER AO VIVO · Ciclo {total_str} · Champ {state.current_champion} · {_fmt_duration(state.elapsed_seconds)}", inner) + " ║", "header"),
        StyledLine("║ " + _fit(f"DOC {doc_icon} [{state.doc_location}] · {state.doc_detail}", inner) + " ║", "doc"),
        StyledLine(sep, "border"),
    ]
    row1 = (
        f"{_stage_badge('ingest', st.get('ingest', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('ingest', 'pending'), st.get('plan', 'pending'), tick)} "
        f"{_stage_badge('plan', st.get('plan', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('plan', 'pending'), st.get('departments', 'pending'), tick)} "
        f"{_stage_badge('departments', st.get('departments', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('departments', 'pending'), st.get('synthesis', 'pending'), tick)} "
        f"{_stage_badge('synthesis', st.get('synthesis', 'pending'), spin, short=True)}"
    )
    row2 = (
        f"{_stage_badge('finalize', st.get('finalize', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('decision', 'pending'), st.get('finalize', 'pending'), tick)} "
        f"{_stage_badge('decision', st.get('decision', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('jury', 'pending'), st.get('decision', 'pending'), tick)} "
        f"{_stage_badge('jury', st.get('jury', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('gates', 'pending'), st.get('jury', 'pending'), tick)} "
        f"{_stage_badge('gates', st.get('gates', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('merge', 'pending'), st.get('gates', 'pending'), tick)} "
        f"{_stage_badge('merge', st.get('merge', 'pending'), spin, short=True)}"
    )
    out.append(StyledLine("║ " + _fit(row1, inner) + " ║", "active" if state.active_stage in ("ingest", "plan", "departments", "synthesis") else "default"))
    out.append(StyledLine("║ " + _fit(row2, inner) + " ║", "jury" if state.active_stage == "jury" else "default"))

    w_summary = "  ".join(
        f"{d}:" + ",".join(_worker_token(cycle, w, spin) for w in ws)
        for d, _, ws in DEPARTMENTS[:3]
    )
    w_summary2 = "  ".join(
        f"{d}:" + ",".join(_worker_token(cycle, w, spin) for w in ws)
        for d, _, ws in DEPARTMENTS[3:]
    )
    out.append(StyledLine("║ " + _fit(w_summary, inner) + " ║", "default"))
    out.append(StyledLine("║ " + _fit(w_summary2, inner) + " ║", "default"))
    if extension := _extension_summary(cycle, spin):
        out.append(StyledLine("║ " + _fit(extension, inner) + " ║", "default"))
    out.append(StyledLine("║ " + _fit(_jury_summary(cycle, state.active_stage, spin), inner) + " ║", "jury" if state.active_stage == "jury" else "default"))
    loop_banner = LOOP_FRAMES[tick % len(LOOP_FRAMES)] if state.loop_returning else "└──── retorno de loop (ciclo → próximo ciclo) ────┘"
    out.append(StyledLine("║ " + _fit(loop_banner, inner) + " ║", "doc" if state.loop_returning else "dim"))
    out.append(StyledLine(sep, "border"))
    out.append(StyledLine("║ " + _fit(f"TRILHA DE CICLOS (Concl: {state.completed_cycles}  Rej: {state.rejected_cycles}  Cham: {state.total_calls}  Tok: {_fmt_tokens(state.total_tokens)})", inner) + " ║", "bold"))
    room = max(1, height - len(out) - 2)
    for rec in state.cycles[-room:]:
        tl = _cycle_trail_line(rec, is_active=(rec is cycle), exec_status=state.execution_status, spin=spin)
        out.append(StyledLine("║ " + _fit(tl.text, inner) + " ║", tl.style))
    out.append(StyledLine(bot, "border"))
    return out[: max(1, height - 1)]


def _render_wide(state: LiveState, cycle: CycleRecord, width: int, height: int,
                 tick: int, spin: str, total_str: str) -> list[StyledLine]:
    box_w = min(width, 118)
    inner = box_w - 4
    top = "╔" + "═" * (box_w - 2) + "╗"
    sep = "╠" + "═" * (box_w - 2) + "╣"
    bot = "╚" + "═" * (box_w - 2) + "╝"
    st = state.stage_states

    status_badge = {
        "running": f"{spin} EM EXECUÇÃO",
        "waiting": "○ AGUARDANDO",
        "finished": "✓ ENCERRADO" if state.outcome_status == "complete" else f"■ {str(state.outcome_status or 'FIM').upper()}",
        "interrupted": "✗ INTERROMPIDO",
    }.get(state.execution_status, state.execution_status)

    hdr_left = f"LOOP-PRIMER · CENTRO DE CONTROLE AO VIVO   {status_badge}"
    hdr_right = f"Ciclo {total_str} · {_fmt_duration(state.elapsed_seconds)}"
    gap = max(1, inner - len(hdr_left) - len(hdr_right))
    hdr_line = hdr_left + " " * gap + hdr_right

    doc_icon = spin if state.execution_status == "running" else ("✓" if state.outcome_status == "complete" else "■")
    doc_pill = f"[DOC {doc_icon} {state.doc_location}]"
    sub_line = (
        f"Fonte: {state.source_label}   Champion: {state.current_champion} "
        f"(+{state.champion_promotions} prom.)   Estado: {cycle.state or 'INICIANDO'}   {doc_pill}"
    )

    # Top horizontal pipeline row: M3 -> M00 -> DEPARTMENTS -> SYNTHESIS -> MERGE
    top_flow = (
        f" {_stage_badge('ingest', st.get('ingest', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('ingest', 'pending'), st.get('plan', 'pending'), tick)} "
        f"{_stage_badge('plan', st.get('plan', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('plan', 'pending'), st.get('departments', 'pending'), tick)} "
        f"{_stage_badge('departments', st.get('departments', 'pending'), spin, short=False)} "
        f"{_arrow_fwd(st.get('departments', 'pending'), st.get('synthesis', 'pending'), tick)} "
        f"{_stage_badge('synthesis', st.get('synthesis', 'pending'), spin, short=True)} "
        f"{_arrow_fwd(st.get('synthesis', 'pending'), st.get('merge', 'pending'), tick)} "
        f"{_stage_badge('merge', st.get('merge', 'pending'), spin, short=True)}"
    )

    # 5 Department boxes (3 on top row, 2 + live Document Tracker card on second row)
    dw = max(24, min(28, (inner - 6) // 3))
    d1 = _dept_box_lines(*DEPARTMENTS[0], cycle, spin, dw)
    d2 = _dept_box_lines(*DEPARTMENTS[1], cycle, spin, dw)
    d3 = _dept_box_lines(*DEPARTMENTS[2], cycle, spin, dw)
    d4 = _dept_box_lines(*DEPARTMENTS[3], cycle, spin, dw)
    d5 = _dept_box_lines(*DEPARTMENTS[4], cycle, spin, dw)

    tracker_w = max(26, inner - (dw * 2) - 4)
    t_in = tracker_w - 2
    t_head = "─ POSIÇÃO DO DOCUMENTO "
    t_top = "┌" + t_head[:t_in] + "─" * max(0, t_in - len(t_head)) + "┐"
    t_l1 = f" {spin} {state.doc_location}" if state.execution_status == "running" else f" ● {state.doc_location}"
    t_l2 = f" {state.doc_detail}"
    t_mid1 = "│" + _fit(t_l1, t_in) + "│"
    t_mid2 = "│" + _fit(t_l2, t_in) + "│"
    t_bot = "└" + "─" * t_in + "┘"

    # Bottom horizontal pipeline row (right-to-left flow: MERGE -> GATES -> JURY -> DIAG -> DEC -> FINAL)
    bot_flow = (
        f" {_stage_badge('finalize', st.get('finalize', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('decision', 'pending'), st.get('finalize', 'pending'), tick)} "
        f"{_stage_badge('decision', st.get('decision', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('diagnosis', 'pending'), st.get('decision', 'pending'), tick)} "
        f"{_stage_badge('diagnosis', st.get('diagnosis', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('jury', 'pending'), st.get('diagnosis', 'pending'), tick)} "
        f"{_stage_badge('jury', st.get('jury', 'pending'), spin, short=True)} "
        f"{_arrow_rev(st.get('gates', 'pending'), st.get('jury', 'pending'), tick)} "
        f"{_stage_badge('gates', st.get('gates', 'pending'), spin, short=True)} ◀┘"
    )

    # Loop-back animated return track
    if state.loop_returning:
        track = LOOP_FRAMES[tick % len(LOOP_FRAMES)]
        loop_line = f" ┌══ {track} ══ PRÓXIMO CICLO (C{cycle.cycle_number + 1}) ═══╝"
        loop_style = "doc"
    else:
        pulse = "·" if tick % 2 == 0 else "─"
        loop_line = f" └{pulse * 12} retorno contínuo de loop (Finalizador → M00 · próximo ciclo) {pulse * 12}┘"
        loop_style = "dim"

    out: list[StyledLine] = [
        StyledLine(top, "border"),
        StyledLine("║ " + _fit(hdr_line, inner) + " ║", "header"),
        StyledLine("║ " + _fit(sub_line, inner) + " ║", "doc"),
        StyledLine(sep, "border"),
        StyledLine("║ " + _fit(top_flow, inner) + " ║", "active" if state.active_stage in ("ingest", "plan", "departments", "synthesis", "merge") else "default"),
        StyledLine("║ " + _fit(" " + d1[0] + " " + d2[0] + " " + d3[0], inner) + " ║", "default"),
        StyledLine("║ " + _fit(" " + d1[1] + " " + d2[1] + " " + d3[1], inner) + " ║", "active" if state.active_stage == "departments" else "default"),
        StyledLine("║ " + _fit(" " + d1[2] + " " + d2[2] + " " + d3[2], inner) + " ║", "default"),
        StyledLine("║ " + _fit(" " + d4[0] + " " + d5[0] + " " + t_top, inner) + " ║", "default"),
        StyledLine("║ " + _fit(" " + d4[1] + " " + d5[1] + " " + t_mid1, inner) + " ║", "doc" if state.execution_status == "running" else "default"),
        StyledLine("║ " + _fit(" " + d4[2] + " " + d5[2] + " " + t_bot, inner) + " ║", "default"),
        StyledLine("║ " + _fit("   ↳ " + (_extension_summary(cycle, spin) or "S30/S40 técnicos retornam p/ S20 · 5 pacotes S10..S50 ─▶ Síntese ─▶ Merge") + "   " + t_l2.strip(), inner) + " ║", "dim"),
        StyledLine("║ " + _fit(bot_flow, inner) + " ║", "jury" if state.active_stage == "jury" else "active" if state.active_stage in ("gates", "diagnosis", "decision", "finalize") else "default"),
        StyledLine("║ " + _fit(" " + _jury_summary(cycle, state.active_stage, spin), inner) + " ║", "jury" if state.active_stage == "jury" else "default"),
        StyledLine("║ " + _fit(" " + _gates_summary(cycle, state.active_stage, spin), inner) + " ║", "error" if cycle.gate_passed is False else "done" if cycle.gate_passed else "default"),
        StyledLine("║ " + _fit(loop_line, inner) + " ║", loop_style),
        StyledLine(sep, "border"),
    ]

    # Persistent loop-to-loop trail
    trail_hdr_l = "TRILHA PERSISTENTE DE CICLOS (loop a loop)"
    trail_hdr_r = (f"Concl: {state.completed_cycles}  Rej: {state.rejected_cycles}  "
                   f"SemChamp: {state.cycles_without_champion}  Cham: {state.total_calls}  Tok: {_fmt_tokens(state.total_tokens)}")
    tgap = max(1, inner - len(trail_hdr_l) - len(trail_hdr_r))
    out.append(StyledLine("║ " + _fit(trail_hdr_l + " " * tgap + trail_hdr_r, inner) + " ║", "bold"))

    # Allocate remaining vertical space between persistent cycle trail and live event feed.
    remaining = max(2, height - len(out) - 4)
    feed_budget = min(4, max(0, remaining - min(len(state.cycles), 6) - 2)) if remaining >= 5 else 0
    trail_budget = max(1, remaining - (feed_budget + 2 if feed_budget else 0))

    visible_cycles = state.cycles[-trail_budget:]
    if len(state.cycles) > len(visible_cycles):
        skipped = len(state.cycles) - len(visible_cycles)
        out.append(StyledLine("║ " + _fit(f" … +{skipped} ciclo(s) anterior(es) concluído(s)", inner) + " ║", "dim"))
        visible_cycles = state.cycles[-(max(1, trail_budget - 1)):]

    for rec in visible_cycles:
        tl = _cycle_trail_line(rec, is_active=(rec is cycle), exec_status=state.execution_status, spin=spin)
        out.append(StyledLine("║ " + _fit(tl.text, inner) + " ║", tl.style))

    if feed_budget > 0 and state.recent_steps:
        out.append(StyledLine(sep, "border"))
        out.append(StyledLine("║ " + _fit("ÚLTIMOS PASSOS EM TEMPO REAL", inner) + " ║", "bold"))
        for step_text, step_style in state.recent_steps[-feed_budget:]:
            out.append(StyledLine("║ " + _fit(" " + step_text, inner) + " ║", step_style))

    out.append(StyledLine(bot, "border"))
    return out[: max(1, height - 1)]


def render_plain(state: LiveState, *, width: int = 108, height: int = 30, tick: int = 0) -> str:
    """Render the animated schematic frame as plain UTF-8 text (for tests and logs)."""
    return "\n".join(line.text for line in render_lines(state, width, height, tick))


def render_ansi(state: LiveState, *, width: int = 108, height: int = 30, tick: int = 0) -> str:
    """Render the animated schematic frame with ANSI color escape sequences."""
    rendered = []
    for line in render_lines(state, width, height, tick):
        prefix = ANSI_STYLES.get(line.style, "")
        rendered.append(f"{prefix}{line.text}{ANSI_RESET}" if prefix else line.text)
    return "\n".join(rendered)


def init_curses_colors() -> dict[str, int]:
    """Initialize safe curses color pairs and return style -> attribute map."""
    import curses

    attrs = {
        "default": curses.A_NORMAL,
        "bold": curses.A_BOLD,
        "dim": curses.A_DIM,
        "header": curses.A_BOLD,
        "active": curses.A_BOLD,
        "doc": curses.A_BOLD,
        "done": curses.A_NORMAL,
        "done_bold": curses.A_BOLD,
        "warn": curses.A_BOLD,
        "error": curses.A_BOLD,
        "jury": curses.A_BOLD,
        "frozen": curses.A_DIM,
        "border": curses.A_DIM,
    }
    if not curses.has_colors():
        return attrs
    try:
        curses.start_color()
        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_CYAN, -1)
        curses.init_pair(2, curses.COLOR_YELLOW, -1)
        curses.init_pair(3, curses.COLOR_GREEN, -1)
        curses.init_pair(4, curses.COLOR_RED, -1)
        curses.init_pair(5, curses.COLOR_MAGENTA, -1)
        curses.init_pair(6, curses.COLOR_WHITE, -1)
        attrs.update({
            "header": curses.color_pair(1) | curses.A_BOLD,
            "active": curses.color_pair(1) | curses.A_BOLD,
            "doc": curses.color_pair(2) | curses.A_BOLD,
            "done": curses.color_pair(3),
            "done_bold": curses.color_pair(3) | curses.A_BOLD,
            "warn": curses.color_pair(2),
            "error": curses.color_pair(4) | curses.A_BOLD,
            "jury": curses.color_pair(5) | curses.A_BOLD,
            "frozen": curses.A_DIM,
            "border": curses.color_pair(1),
        })
    except curses.error:
        pass
    return attrs


def draw_curses(screen, state: LiveState, tick: int, *,
                attrs: dict[str, int] | None = None,
                footer: str = "Ctrl+C solicita interrupção") -> None:
    """Draw one frame of the live animated schematic on a curses screen."""
    import curses

    screen.erase()
    height, width = screen.getmaxyx()
    if height < 5 or width < 10:
        return
    style_map = attrs or {}
    lines = render_lines(state, width - 1, height - 1, tick)
    for row, line in enumerate(lines[: height - 1]):
        attr = style_map.get(line.style, curses.A_NORMAL)
        try:
            screen.addnstr(row, 0, line.text, width - 1, attr)
        except curses.error:
            pass
    try:
        screen.addnstr(height - 1, 0, footer, width - 1, curses.A_DIM)
    except curses.error:
        pass
    screen.refresh()


def watch_curses(attempt_id: str, *, poll_interval: float = 0.45, frame_interval: float = 0.15) -> int:
    """Attach a live animated curses schematic to an existing attempt (read-only)."""
    import curses

    def _loop(screen):
        curses.noecho()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        screen.keypad(True)
        screen.nodelay(True)
        attrs = init_curses_colors()
        started = time.monotonic()
        last_poll = 0.0
        state: LiveState | None = None
        tick = 0
        while True:
            now = time.monotonic()
            if state is None or (now - last_poll) >= poll_interval:
                state = collect_live_state(attempt_id, elapsed_seconds=int(now - started), previous=state)
                last_poll = now
            else:
                state.elapsed_seconds = int(now - started)
            footer = ("Execução encerrada · Pressione Q ou Enter para sair"
                      if state.execution_status in ("finished", "interrupted")
                      else "Modo acompanhamento (somente leitura) · Q sai")
            draw_curses(screen, state, tick, attrs=attrs, footer=footer)
            tick += 1
            ch = screen.getch()
            if ch in (ord("q"), ord("Q"), 27):
                return 0
            if state.execution_status in ("finished", "interrupted") and ch in (10, 13, curses.KEY_ENTER):
                return 0
            time.sleep(frame_interval)

    return curses.wrapper(_loop)


def watch_ansi(attempt_id: str, *, poll_interval: float = 0.5, frame_interval: float = 0.2,
               follow: bool = True, max_frames: int | None = None) -> int:
    """Stream animated ANSI frames to stdout without curses (read-only)."""
    started = time.monotonic()
    last_poll = 0.0
    state: LiveState | None = None
    tick = 0
    is_tty = sys.stdout.isatty()
    while True:
        now = time.monotonic()
        if state is None or (now - last_poll) >= poll_interval:
            state = collect_live_state(attempt_id, elapsed_seconds=int(now - started), previous=state)
            last_poll = now
        else:
            state.elapsed_seconds = int(now - started)
        try:
            size = os.get_terminal_size()
            width, height = size.columns, size.lines
        except OSError:
            width, height = 112, 32
        frame = render_ansi(state, width=width, height=height, tick=tick) if is_tty else render_plain(state, width=width, height=height, tick=tick)
        if is_tty:
            sys.stdout.write("\x1b[H\x1b[2J" + frame + "\n")
        else:
            sys.stdout.write(frame + "\n")
        sys.stdout.flush()
        tick += 1
        if not follow or (max_frames is not None and tick >= max_frames):
            return 0
        if state.execution_status in ("finished", "interrupted"):
            return 0
        time.sleep(frame_interval)
