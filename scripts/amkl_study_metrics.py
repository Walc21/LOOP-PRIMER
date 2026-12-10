"""Reconstruct experimental observations from canonical M12/M13 evidence."""
from __future__ import annotations

from collections import Counter
from datetime import datetime
import os
import stat

import amkl_experiment as exp
import local_loopback_full_cycle as runner
from amkl_study_inputs import require, safe
from article_loop.amkl.formal_receipts import read_receipt, receipt_dir, validate_reservation
from article_loop.amkl.library import Library
from article_loop.amkl.metrics import audited_usage
from article_loop.amkl.operational import _location, _read, cycle_binding, library_id, verify_publication
from article_loop.amkl.timing import MATERIAL_PHASES, plan_digest, read_timing
from article_loop.amkl.verification import Proof
from article_loop.budget import BudgetLedger
from article_loop.delivery import _bounded_tree, _verify_input, verify_amkl_gate_checkpoint, verify_delivery
from article_loop.inference import InferenceStore, ModelRegistry, validate_provider_receipt
from article_loop.store import DurableStore

UNITS = (*exp._UNITS, "cache_tokens", "lean_budget_seconds", "lean_operations",
         "budget_debit_usd_microunits", "provider_cost_usd_microunits",
         *(f"{phase}_ns" for phase in MATERIAL_PHASES))


def attempt_evidence(root, run, settings):
    for relative in ("state", "versions", "artifacts", "reports", "workspaces"):
        _bounded_tree(root, relative)
        for parent, _, files in os.walk(root / relative):
            require(all((os.lstat(os.path.join(parent, name)).st_nlink == 1
                         and stat.S_ISREG(os.lstat(os.path.join(parent, name)).st_mode)) for name in files),
                    "shared or unsafe attempt evidence")
    for relative in ("state/formal", "state/inference", "state/blackboard"):
        directory = safe(root / relative)
        require(not directory.exists() or {p.name for p in directory.iterdir()} <= {run},
                "attempt contains evidence from another run")
    library = safe(root / "state/amkl")
    require(not library.exists() or {p.name for p in library.iterdir()} <= {library_id(run, settings)},
            "attempt contains a different AMKL library")


def m12(root, run, plan, settings, deadline):
    path = safe(root / "state/budgets" / f"{run}.jsonl")
    if not path.exists():
        require(not safe(root / "state/inference" / run).exists()
                and not safe(receipt_dir(root, run)).exists(), "operation evidence has no M12 ledger")
        require(not safe(root / "state/model-observations").exists(), "model observations lack a ledger")
        return [], [], {}, None, []
    ledger = BudgetLedger.from_project(root, run, profile=runner.PROFILE, deadline_at=deadline, read_only=True)
    events = ledger.read_events()
    projected = ledger._state_locked(events)
    auth = projected["authorization"] or {}
    require(not projected["limit_extensions"] and auth.get("config_hash") == ledger.config_hash
            and auth.get("routing_policy_hash") == plan["routing_policy_sha256"]
            and auth.get("formal_policy_sha256") == settings.fingerprint
            and auth.get("approval_reference") == f"{plan['authorization_reference']}:{plan_digest(root)}"
            and auth.get("token_limit") == plan["limits"]["max_tokens"]
            and auth.get("max_run_cost_microunits") == plan["limits"]["external_cost_microunits"],
            "M12 initiation differs from registered limits")
    items = projected["reservations"]
    require(all(0 <= item["cycle_id"] < plan["limits"]["max_cycles"] for item in items.values()),
            "operation outside registered cycles")
    by_limit = ledger.status(read_only=True)["usage_by_limit"]
    for name, metric in by_limit.items():
        if name == "max_cycles_without_improvement":
            continue  # Zero disables the early-stopping rule in this profile.
        amounts = [metric] if "limit" in metric else metric.values()
        require(all(item["limit"] is None or item["committed"] <= item["limit"] for item in amounts),
                f"M12 usage exceeds {name}")
    registry = ModelRegistry.from_project(root)
    directory = safe(root / "state/inference" / run)
    storage = None
    receipts = {}
    routes = {}
    if directory.exists():
        for sub in ("routes", "receipts", "outputs"):
            require(safe(directory / sub).is_dir(), "incomplete inference evidence directory")
        require(safe(root / "state/locks").is_dir(), "inference evidence lacks lock directory")
        storage = InferenceStore(root, run)
        receipts = {item["call_id"]: item for item in storage.receipts()}
        routes = {item["route_decision_hash"]: item for item in storage.routes()}
    formal_path = safe(receipt_dir(root, run))
    formal_files = {p.name for p in formal_path.iterdir()} if formal_path.exists() else set()
    from amkl_study import read

    observation_dir = safe(root / "state/model-observations")
    observations = {p.stem: read(p) for p in observation_dir.iterdir()} if observation_dir.exists() else {}
    used_receipts = set()
    used_formal = set()
    inference, formal = [], []
    for item in items.values():
        if item["status"] == "RELEASED":
            require(item.get("admitted") is False and item.get("proof"), "released operation lacks evidence")
        settled = item["status"] == "RECONCILED"
        if item.get("operation_kind") == "lean":
            filename = str(item.get("receipt_id")) + ".json"
            if filename in formal_files:
                receipt = read_receipt(root, run, item["receipt_id"])
                validate_reservation(receipt, item)
                require(receipt["request"]["policy"] == settings.fingerprint
                        and receipt["request"]["environment"] == settings.environment,
                        "formal operation differs from policy or Lean environment")
                used_formal.add(filename)
                if settled:
                    require(receipt["sha256"] == item["formal_receipt_sha256"]
                            and receipt["wall_time_seconds"] == item["wall_time_seconds"]
                            and not item["over_wall_reserve"], "formal reconciliation differs")
                    formal.append(receipt)
            else:
                require(not settled, "reconciled formal receipt missing")
            continue
        receipt = receipts.get(item["call_id"])
        if receipt is None:
            require(not settled, "reconciled inference receipt missing")
            continue
        validate_provider_receipt(receipt, routes[receipt["route_decision_hash"]], item, registry)
        output = storage.output_for_call(receipt["call_id"])
        if receipt["output_sha256"] is not None:
            require(output is not None and all(output["manifest"].get(key) == value
                    for key, value in receipt.items() if key != "receipt_hash"), "inference output differs")
        else:
            require(output is None, "unexpected inference output")
        used_receipts.add(receipt["call_id"])
        if settled:
            require(item.get("inference_receipt_sha256") == receipt["receipt_hash"]
                    and all(item.get(field) == receipt[field] for field in (
                        "input_tokens", "output_tokens", "cache_tokens", "currency",
                        "wall_time_seconds", "cost_microunits")), "inference reconciliation differs")
            inference.append(receipt)
    require(used_formal == formal_files and used_receipts == receipts.keys(), "unbound operation evidence")
    for call, observed in observations.items():
        receipt = receipts[call]
        expected = {receipt["target_id"]: registry.target(receipt["target_id"]).serving.local_digest}
        require(observed == {"plan_sha256": plan_digest(root), "receipt_sha256": receipt["receipt_hash"],
                             "before": expected, "after": expected}, "observed local model digest differs")
    require(ledger.read_events() == events, "M12 evidence changed while reading")
    return inference, formal, items, events[-1]["event_hash"], sorted(receipts.keys() - observations.keys())


def dependency_observation(direct, closure, cycle_input, attempt_input):
    """The Lean term's constants are observed even if a subterm is dispensable."""
    closure = set(closure)
    return {"term_direct": sorted(direct),
            "same_batch": sorted(closure - cycle_input),
            "earlier_cycle": sorted((closure & cycle_input) - attempt_input),
            "earlier_problem": sorted(closure & attempt_input),
            "causal_contribution": None}


def publication_observations(root, run, settings, cycle, publication, targets):
    plan = cycle_binding(root, run, cycle)
    library = Library(root, library_id(run, settings), settings.verifier())
    cycle_input = set(library.view(plan["input_root"]).lemmas)
    initial = set(library.view(settings.transfer.root if settings.transfer else None).lemmas)
    result = library.view(publication["publication_root"]).lemmas
    certificates = []
    for target in targets or []:
        for certificate in target["certificates"]:
            receipt = library._get("receipts", certificate["receipt"])
            submission = library._get("submissions", receipt["submission"])
            direct = submission["core"]["dependencies"]
            require(set(direct) <= result.keys(), "certificate dependencies are absent from publication")
            view = _read(_location(root, run, cycle, target["worker"] + ".json"), sealed=True)
            adopted = []
            for route in view["ready_reductions"]:
                item = route["candidate"]
                assigned = Proof(item["name"], item["statement"], item["proof"])
                if assigned.core(settings.environment, item["dependencies"]) == submission["core"]:
                    adopted.append({"route": route["route"],
                                    "checked_premises": sorted(set(route["matching"]))})
            certificates.append({
                "cycle": cycle, "statement_sha256": exp.sha256(target["statement"].encode("utf-8")),
                "lean_receipt": certificate["lean"], "type_sha256": target["type_sha256"],
                "lemma": certificate["lemma"], "adopted_checked_routes": adopted,
                **dependency_observation(direct, certificate["dependencies"], cycle_input, initial),
            })
    return {"cycle": cycle, "initial_root": plan["input_root"], "published_root": publication["publication_root"],
            "admitted": publication["admitted"], "certificates": certificates,
            "checked_premise_applications": Counter(plan.get("application_probes", {}).values()),
            "adaptive_assignments": plan["adaptive"]}


def usage_projection(cycles, inference, formal, reservations, timing, *, started):
    observed = dict.fromkeys(UNITS, 0)
    reported = Counter()
    unknown = Counter()
    operation_rows = audited_usage(cycles, inference, formal)
    for cycle in operation_rows:
        for key in ("inference_calls", "lean_budget_seconds", "lean_inspection_ms", "lean_verification_ms",
                    "inference_generation_seconds", "inference_review_seconds"):
            observed[key] += cycle[key]
        observed["lean_operations"] += sum(cycle["lean_operations"].values())
        observed["budget_debit_usd_microunits"] += cycle["cost_microunits_by_currency"].get("USD", 0)
        for field, counts in cycle["tokens"].items():
            observed[field] += counts["reported"]
            unknown[field] += counts["unreported_calls"]
    for receipt in inference:
        if receipt["provider_evidence"]["cost_status"] == "confirmed":
            observed["provider_cost_usd_microunits"] += receipt["cost_microunits"]
        elif receipt["provider_evidence"]["cost_status"] != "local_zero":
            unknown["provider_cost_usd_microunits"] += 1
    open_items = [item for item in reservations.values() if item["status"] not in {"RECONCILED", "RELEASED"}]
    for item in open_items:
        relevant = ("lean_operations", "lean_budget_seconds", "lean_inspection_ms", "lean_verification_ms"
                    ) if item.get("operation_kind") == "lean" else (
                        "inference_calls", "input_tokens", "output_tokens", "cache_tokens",
                        "inference_generation_seconds", "inference_review_seconds",
                        "budget_debit_usd_microunits", "provider_cost_usd_microunits")
        unknown.update(relevant)
    if timing:
        for row in timing["cycles"]:
            for phase, ns in row["phase_ns"].items():
                observed[f"{phase}_ns"] += ns
    elif started:
        unknown.update(f"{phase}_ns" for phase in MATERIAL_PHASES)
    for key, value in observed.items():
        if value or not unknown[key]:
            reported[key] = value
    return ({key: None if unknown[key] else observed[key] for key in UNITS},
            {key: reported.get(key) for key in UNITS}, dict(unknown), operation_rows)


def observe(root, plan, settings, journal=None):
    from amkl_study import read

    row = {"status": "not_started", "started_at": None, "materially_checked": root is not None,
           "m13": None, "certified_under_cap": False, "formal_publications": [],
           "observed_dispositions": [], "timing": None, "m12_tip": None, "event_tip": None,
           "calls_without_model_observation": [], "terminal_pin": None}
    if root is None or not safe(root / "execution-started.json").exists():
        if root is not None:
            from amkl_study_inputs import pristine

            pristine(root)
            require(journal is None or not journal.exists(), "attempt start receipt is missing")
        row["usage"], row["observed_usage"], row["unknown_usage"], row["operations"] = usage_projection(
            0, [], [], {}, None, started=False)
        return row
    admission = read(root / "execution-started.json")
    require(journal is not None and read(journal) == admission, "start differs from the registration journal")
    require(admission["plan_sha256"] == plan_digest(root), "start differs from approved runner plan")
    started_at = datetime.fromisoformat(admission["started_at"])
    deadline = datetime.fromisoformat(admission["deadline"].replace("Z", "+00:00"))
    require(started_at.utcoffset() is not None and deadline.utcoffset() is not None
            and (deadline - started_at).total_seconds() == plan["limits"]["max_wall_seconds"],
            "attempt deadline differs from registered budget")
    row.update(status="interrupted", started_at=started_at)
    run = "ingest-" + plan["source"]["sha256"]
    attempt_evidence(root, run, settings)
    store = DurableStore(root, read_only=True)
    directory = safe(root / "state/events")
    require(not directory.exists() or {p.stem for p in directory.glob("*.jsonl")} <= {run},
            "attempt contains foreign run events")
    events = store.read_events(run) if directory.exists() else []
    require(all(0 <= item["cycle_id"] < plan["limits"]["max_cycles"] for item in events),
            "event outside scheduled cycles")
    if events:
        row["event_tip"] = events[-1]["event_hash"]
    if any(event["state_to"] == "SOURCE_READY" for event in events):
        _verify_input(root, events, run)
    inference, formal, reservations, row["m12_tip"], unobserved_calls = m12(
        root, run, plan, settings, admission["deadline"],
    )
    row["calls_without_model_observation"] = unobserved_calls
    budget_items = [item for item in reservations.values() if item.get("operation_kind") == "lean"]
    outcome = safe(root / "outcome.json")
    finished = outcome.exists()
    audit = None
    if finished:
        timing = read_timing(root, run)
        require(timing["version"] == 3 and len(timing["cycles"]) <= plan["limits"]["max_cycles"],
                "measurement differs from the material protocol")
        row["timing"] = timing["cycles"]
        terminal = timing["cycles"][-1]
        if terminal["status"] == "gates_failed":
            audit = verify_amkl_gate_checkpoint(root, run, cycle_id=terminal["cycle_id"])
            row["status"] = "gates_failed"
        elif terminal["status"] == "complete":
            audit = verify_delivery(root, run, cycle_id=terminal["cycle_id"])
            row["status"] = {"PROMOTE": "promoted", "REJECT": "rejected",
                             "ARCHIVE_PARETO": "archived"}[audit["action"]]
        elif terminal["status"] == "stopped":
            row["status"] = "stopped"
    if audit:
        require(not unobserved_calls, "completed M13 lacks model catalog observations")
        row["m13"] = {"event_tip_sha256": audit["event_tip_sha256"], "scope": audit.get("scope", "delivery")}
        if row["m13"]["scope"] == "delivery" and audit["cycle_id"] == plan["limits"]["max_cycles"] - 1:
            formal_cycle = audit["routed_inference"]["amkl_cycle"]
            row["terminal_pin"] = {"attempt": root.name, "run": run, "cycle": audit["cycle_id"],
                                   "event_tip_sha256": audit["event_tip_sha256"],
                                   "root": formal_cycle["publication_root"] or formal_cycle["input_root"]}
    planned = {item["cycle_id"]: item for item in events if item["state_to"] == "CYCLE_PLANNED"}
    for event in events:
        cycle = event["cycle_id"]
        if event["event_type"] == "FINALIZATION_APPLIED":
            row["observed_dispositions"].append({"cycle": cycle, "action": event["payload"]["action"]})
        if event["state_to"] != "SYNTHESIS_READY":
            continue
        plan_hash = planned[cycle]["payload"]["amkl_plan_sha256"]
        pub_hash = event["payload"]["amkl_publication_sha256"]
        publication, targets = verify_publication(root, run, cycle, plan_sha256=plan_hash,
                                                  publication_sha256=pub_hash, formal_items=budget_items)
        observed = publication_observations(root, run, settings, cycle, publication, targets)
        row["formal_publications"].append(observed)
        if observed["certificates"]:
            # The durable publication must be tied to a measured instant inside the registered window.
            measurement = next((entry["formal_publication"] for entry in row["timing"] or []
                                if entry["cycle_id"] == cycle), None)
            if measurement is None or unobserved_calls:
                if row["certified_under_cap"] is False:
                    row["certified_under_cap"] = None
                continue
            elapsed = sum(sum(entry["phase_ns"].values()) for entry in row["timing"][:cycle])
            elapsed += sum(measurement["phase_ns"].values())
            published_at = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
            within = (elapsed <= plan["limits"]["max_wall_seconds"] * 10**9
                      and started_at <= published_at <= deadline)
            if within:
                row["certified_under_cap"] = True
    row["usage"], row["observed_usage"], row["unknown_usage"], row["operations"] = usage_projection(
        plan["limits"]["max_cycles"], inference, formal, reservations,
        {"cycles": row["timing"]} if row["timing"] else None, started=True)
    row["started_at"] = started_at.isoformat()
    require(not events or store.read_events(run) == events, "run events changed during the audit")
    return row


def summarize_census(rows, census):
    index = {row["attempt_id"]: (row["condition"], row["problem"], row["seed"]) for row in rows}
    require(len(index) == len(rows) and index == census, "rows do not cover the registered census")
    conditions = ("A", "B", "C")
    by_cell = {(row["condition"], row["problem"], row["seed"]): row for row in rows}
    flows = sorted({row["seed"] for row in rows})
    statuses = {arm: Counter(row["status"] for row in rows if row["condition"] == arm) for arm in conditions}
    per_condition = {}
    for arm in conditions:
        selected = [row for row in rows if row["condition"] == arm]
        successes = sum(row["certified_under_cap"] is True for row in selected)
        missing = sum(row["certified_under_cap"] is None for row in selected)
        grouped = {}
        for family in sorted({row["family"] for row in selected}):
            family_rows = [row for row in selected if row["family"] == family]
            grouped[family] = {"planned": len(family_rows),
                               "certified": sum(row["certified_under_cap"] is True for row in family_rows),
                               "unknown": sum(row["certified_under_cap"] is None for row in family_rows)}
        units = {}
        for unit in UNITS:
            values = [row["usage"][unit] for row in selected if row["usage"][unit] is not None]
            total = sum(values) if len(values) == len(selected) else None
            units[unit] = {"cells_with_total": len(values), "total": total,
                           "per_certified": total / successes if total is not None and successes and not missing else None}
        per_condition[arm] = {"known_successes": successes, "unknown_primary": missing,
                              "planned": len(selected), "success_rate_bounds": [
                                  successes / len(selected), (successes + missing) / len(selected)],
                              "usage": units, "by_family": grouped}
    contrasts = {}
    for left, right in (("B", "A"), ("C", "B"), ("C", "A")):
        differences = []
        for flow in flows:
            pairs = [(row, by_cell[right, row["problem"], flow]) for row in rows
                     if row["condition"] == left and row["seed"] == flow]
            def bounds(a, b):
                return (int(a is True) - int(b is not False), int(a is not False) - int(b is True))
            pairs_bounds = [bounds(a["certified_under_cap"], b["certified_under_cap"]) for a, b in pairs]
            delta = {}
            for unit in UNITS:
                comparable = [(a["usage"][unit], b["usage"][unit]) for a, b in pairs
                              if a["usage"][unit] is not None and b["usage"][unit] is not None]
                delta[unit] = {"paired_observations": len(comparable),
                               "total_difference": sum(a - b for a, b in comparable)
                               if len(comparable) == len(pairs) else None}
            differences.append({"flow": flow, "planned_pairs": len(pairs), "success_rate_difference_bounds": [
                sum(pair[i] for pair in pairs_bounds) / len(pairs) for i in (0, 1)
            ], "cost_difference": delta})
        contrasts[f"{left}-{right}"] = {
            "flows": differences,
            "mean_flow_success_rate_difference_bounds": [
                sum(row["success_rate_difference_bounds"][i] for row in differences) / len(differences)
                for i in (0, 1)
            ],
        }
    coverage = Counter((row["problem"], row["seed"]) for row in rows if row["materially_checked"])
    return {"cells": len(rows), "flows": len(flows), "materially_checked": sum(row["materially_checked"] for row in rows),
            "material_triplets": sum(size == 3 for size in coverage.values()),
            "status_counts": statuses, "per_condition": per_condition, "contrasts": contrasts, "rows": rows}
