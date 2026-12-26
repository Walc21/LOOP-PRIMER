#!/usr/bin/env python3
"""Observe one local LOOP-PRIMER attempt without writing to its evidence tree."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import sys
import time

import local_loopback_full_cycle as runner
from article_loop.gates import _report_body_hash
from article_loop.inference import canonical_bytes, sha256
from article_loop.observability import ObservabilityError, StructuredLogger
from article_loop.store import DurableStore, StoreError


_LOG_NAME = re.compile(r"(?:\.jsonl|\.log|\.stdout|\.stderr)(?:\.\d+)?$", re.I)
_DEPARTMENT = re.compile(r"S[1-7]0\Z")
_MAX_JSON_BYTES = 16 * 1024 * 1024
_SECRET_NAMES = {".env", ".aws", "auth.json", "credentials", "credentials.json"}


def _read_json(root: Path, relative: str) -> dict:
    path = runner._contained(root, Path(relative))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > _MAX_JSON_BYTES:
            raise ValueError(f"arquivo de diagnóstico fora do limite: {relative}")
        raw = stream.read(_MAX_JSON_BYTES + 1)
    if len(raw) > _MAX_JSON_BYTES:
        raise ValueError(f"arquivo de diagnóstico fora do limite: {relative}")
    document = json.loads(raw)
    if not isinstance(document, dict):
        raise ValueError(f"objeto JSON inválido: {relative}")
    return document


def inventory(attempt: Path) -> dict[str, dict]:
    """Index all regular artifacts and rotated log files by relative locator."""
    files = {}
    for parent, directories, names in os.walk(attempt, followlinks=False):
        directory = Path(parent)
        directories[:] = sorted(
            name for name in directories
            if name not in _SECRET_NAMES and not (directory / name).is_symlink()
        )
        for name in sorted(names):
            if name in _SECRET_NAMES or name.startswith((".env.", ".tmp-")):
                continue
            path = directory / name
            try:
                info = path.lstat()
            except FileNotFoundError:
                continue  # A live writer may have moved a rotation or staging file.
            if stat.S_ISREG(info.st_mode):
                files[path.relative_to(attempt).as_posix()] = {
                    "bytes": info.st_size, "mtime_ns": info.st_mtime_ns,
                }
    return files


def _execution_status(attempt: Path, files: dict) -> str:
    if "outcome.json" in files:
        return "finished"
    if "execution.lock" not in files:
        return "waiting"
    fd = os.open(attempt / "execution.lock", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return "running"
        if (attempt / "outcome.json").is_file():
            return "finished"
        return "interrupted" if "execution-started.json" in files else "waiting"
    finally:
        os.close(fd)


def _cycle_row() -> dict:
    return {"state": None, "states": [], "calls": [], "departments": {},
            "activation": {}, "gate_reports": []}


def collect(attempt: Path) -> dict:
    files = inventory(attempt)
    phase = _execution_status(attempt, files)
    if phase == "finished" and "outcome.json" not in files:
        files = inventory(attempt)
    plan = runner._read_plan(attempt)
    source_hash = plan["source"]["sha256"]
    if plan["attempt_id"] != attempt.name or not re.fullmatch(r"[a-f0-9]{64}", source_hash):
        raise ValueError("identidade do plano de execução inválida")
    run_id = "ingest-" + source_hash
    events = DurableStore(attempt, read_only=True).read_events(run_id)
    logs = StructuredLogger(attempt, run_id, read_only=True).read_events()
    cycles = defaultdict(_cycle_row)
    for event in events:
        row = cycles[event["cycle_id"]]
        transition = {key: event[key] for key in ("state_to", "event_type", "occurred_at", "event_hash")}
        row["state"] = event["state_to"]
        row["states"].append(transition)
        if event["event_type"] == "FINALIZATION_APPLIED":
            row["decision"] = event["payload"]["action"]

    receipt_diagnostics = {
        event["payload"]["call_id"]: event["payload"]
        for event in logs if event["event_type"] == "inference_receipt"
    }
    rejections = {
        event["payload"]["call_id"]: event["payload"]
        for event in logs if event["event_type"] == "inference_rejected_output"
    }
    receipt_prefix = f"state/inference/{run_id}/receipts/"
    workspace_prefix = f"workspaces/{run_id}/"
    activation_pattern = re.compile(rf"state/blackboard/{run_id}/activation-c\d+\.json\Z")
    for locator in files:
        if locator.startswith(receipt_prefix) and locator.endswith(".json"):
            receipt = _read_json(attempt, locator)
            body = {key: value for key, value in receipt.items() if key != "receipt_hash"}
            if (receipt["receipt_hash"] != sha256(canonical_bytes(body)) or receipt["run_id"] != run_id
                    or receipt["call_id"] != Path(locator).stem):
                raise ValueError(f"recibo de inferência inválido: {locator}")
            call = {key: receipt.get(key) for key in (
                "call_id", "role_id", "actor_kind", "actor_id", "model", "finish_reason",
                "input_tokens", "output_tokens", "usage_available", "wall_time_seconds",
            )}
            diagnostic = receipt_diagnostics.get(call["call_id"], {})
            detail = diagnostic.get("detail")
            if not isinstance(detail, str) or not re.fullmatch(r"[A-Za-z_]+(?::[A-Za-z_]+)?", detail):
                detail = None
            call.update(locator=locator, reason=diagnostic.get("reason_code"), detail=detail)
            rejection = rejections.get(call["call_id"])
            if rejection is not None:
                rejected_path = f'state/inference/{run_id}/rejected/{call["call_id"]}.txt'
                call["rejected_artifact"] = {
                    "locator": rejected_path, "present": rejected_path in files,
                    **{key: rejection[key] for key in ("sha256", "bytes", "truncated")},
                }
            cycles[receipt["cycle_id"]]["calls"].append(call)
        elif locator.startswith(workspace_prefix) and locator.endswith("/department-packet.json"):
            packet = _read_json(attempt, locator)
            role, cycle = packet["department_id"], packet["cycle_id"]
            if (packet["run_id"] != run_id or not _DEPARTMENT.fullmatch(role)
                    or locator != f"{workspace_prefix}cycle-{cycle:04d}/{role}/department-packet.json"):
                raise ValueError(f"pacote departamental inválido: {locator}")
            cycles[cycle]["departments"][role] = {
                "status": packet["status"], "proposals": len(packet["proposal_ids"]), "locator": locator,
            }
        elif activation_pattern.fullmatch(locator):
            activation = _read_json(attempt, locator)
            cycles[activation["cycle_id"]]["activation"] = {
                item["role_id"]: item["mode"] for item in activation["roles"]
            }
        elif locator.startswith("state/gates/") and locator.endswith(".json"):
            report = _read_json(attempt, locator)
            candidate = report["candidate_id"]
            expected = f'state/gates/{candidate}/{report["report_hash"]}.json'
            if (report["run_id"] != run_id or report["report_locator"] != locator or expected != locator
                    or report["report_hash"] != _report_body_hash(report)):
                raise ValueError(f"relatório de gates inválido: {locator}")
            summary = {
                "candidate_id": candidate, "locator": locator,
                "failed": [gate["gate_id"] for gate in report["gates"] if not gate["passed"]],
                "passed": report["overall_pass"],
            }
            albert_path = f"state/albert/{candidate}/receipt.json"
            if albert_path in files:
                receipt = _read_json(attempt, albert_path)
                if (receipt["candidate_id"] != candidate
                        or receipt["candidate_hash"] != report["candidate_content_hash"]):
                    raise ValueError(f"recibo do ALBERT inválido: {albert_path}")
                summary["albert"] = {"outcome": receipt["outcome"], "locator": albert_path}
            cycles[report["cycle_id"]]["gate_reports"].append(summary)

    result = _read_json(attempt, "outcome.json") if "outcome.json" in files else {}
    for timing in (result.get("amkl_timing") or {}).get("cycles", []):
        cycles[timing["cycle_id"]]["phase_ns"] = timing["phase_ns"]
    rows = []
    for cycle, row in sorted(cycles.items()):
        row["calls"].sort(key=lambda call: call["call_id"])
        row["gate_reports"].sort(key=lambda report: report["locator"])
        rows.append({"cycle": cycle + 1, **row})
    return {
        "attempt": attempt.name, "run_id": run_id, "execution_status": phase,
        "outcome": result.get("status"), "cycles": rows,
        **({"translation": (
            "published" if "state/latex-translation/receipt.json" in files else
            "unfinished" if "state/latex-translation/dispatch.json" in files and phase in {"finished", "interrupted"} else
            "dispatched" if "state/latex-translation/dispatch.json" in files else "waiting"
        )} if plan.get("translation") else {}),
        "log_records": dict(Counter(event["event_type"] for event in logs)),
        "log_timeline": [{
            **{key: event[key] for key in ("sequence", "occurred_at", "event_type", "level", "event_hash")},
            **{key: event["payload"][key] for key in ("cycle_id", "role_id", "call_id", "reason_code",
                                                     "estimate_tokens", "limit", "model")
               if key in event["payload"]},
        } for event in logs],
        "log_sources": sorted(path for path in files if path.startswith("logs/") or _LOG_NAME.search(path)),
        "files": dict(sorted(files.items())),
    }


def print_progress(snapshot: dict) -> None:
    counts = Counter(row["state"] for row in snapshot["cycles"])
    phase = {"finished": "encerrada", "running": "em execução",
             "waiting": "aguardando início", "interrupted": "interrompida"}[snapshot["execution_status"]]
    print(f'{snapshot["attempt"]} · {phase} · '
          f'{counts["CYCLE_COMPLETE"]} concluídos, {counts["CYCLE_REJECTED"]} rejeitados', flush=True)
    if status := snapshot.get("translation"):
        print(f'Tradução LaTeX · {status}', flush=True)
    for row in snapshot["cycles"]:
        failures = sorted({gate for report in row["gate_reports"] for gate in report["failed"]})
        rejected = sum(call["finish_reason"] == "schema_invalid" for call in row["calls"])
        suffix = f' · gates: {", ".join(failures)}' if failures else ""
        if row.get("decision"):
            suffix += f' · {row["decision"]}'
        print(f'Ciclo {row["cycle"]} · {row["state"] or "observado"} · {len(row["calls"])} chamadas '
              f'({rejected} incompatíveis com schema) · {len(row["departments"])} pacotes S{suffix}', flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--follow", action="store_true", help="atualizar até o desfecho da execução")
    parser.add_argument("--animate", action="store_true", help="exibir o esquema animado em tempo real no terminal")
    parser.add_argument("--interval", type=float, default=3.0)
    args = parser.parse_args()
    if not 0.25 <= args.interval <= 60:
        parser.error("--interval deve estar entre 0,25 e 60 segundos")
    try:
        if runner.SAFE_ATTEMPT.fullmatch(args.attempt_id) is None:
            raise ValueError("identificador de tentativa inválido")
        attempt = runner._contained(runner.ROOT, runner.RUNTIME_RELATIVE / args.attempt_id)
        if not attempt.is_dir():
            raise ValueError("a tentativa ainda não existe")
        if args.animate:
            import loop_primer_visualizer as visualizer
            return visualizer.watch_ansi(args.attempt_id, poll_interval=args.interval, follow=args.follow)
        destination = runner._contained(runner.ROOT, Path("runtime/monitoramento") / args.attempt_id / "snapshot.json")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with runner._execution_lock(destination.parent):
            last = summary = None
            read_failures = 0
            while True:
                try:
                    snapshot = collect(attempt)
                except (FileNotFoundError, ObservabilityError):
                    # Atomic log rotation can race a read. Retain the last verified
                    # projection and try again while a writer owns the attempt.
                    files = inventory(attempt)
                    read_failures += 1
                    if not args.follow or read_failures >= 3 or _execution_status(attempt, files) not in {
                        "running", "waiting"
                    }:
                        raise
                    time.sleep(args.interval)
                    continue
                read_failures = 0
                encoded = canonical_bytes(snapshot)
                if encoded != last:
                    observed = datetime.now(timezone.utc).isoformat()
                    runner._atomic_config(destination, canonical_bytes({"observed_at": observed, **snapshot}) + b"\n")
                    current_summary = (snapshot["execution_status"], snapshot.get("translation"), snapshot["cycles"])
                    if current_summary != summary:
                        print_progress(snapshot)
                        summary = current_summary
                    last = encoded
                if not args.follow or snapshot["execution_status"] in {"finished", "interrupted"}:
                    print(f"Relatório: {destination}")
                    return 0
                time.sleep(args.interval)
    except KeyboardInterrupt:
        return 130
    except (OSError, StoreError, ObservabilityError, ValueError, KeyError, runner.LocalCycleError) as error:
        print(f"Monitoramento indisponível ({type(error).__name__}).", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
