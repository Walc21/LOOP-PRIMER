"""Read-only audit of a completed cycle, composed from canonical validators.

This verifies local evidence, not mathematical truth, model independence in a
live service, or authenticity against an attacker who can rewrite all evidence.
The project must be quiescent and retain its original M6 receipt locations.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import stat

from .diagnosis import CycleRecord
from .evaluation import EVALUATION_SCHEMA, META_VERDICT_SCHEMA
from .finalization import TransactionalFinalizer
from .ingestion import _verify_artifacts, _verify_champion
from .policy import _contained, _read_canonical_json, _validate_schema
from .store import DurableStore, StoreError
from .synthesis import M7Pipeline, SynthesisError, tree_hash


class DeliveryError(RuntimeError):
    """Missing or inconsistent durable delivery evidence."""


def _require(condition, message):
    if not condition:
        raise DeliveryError(message)


def _hash(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def _bounded_tree(root, relative, *, max_files=100000, max_bytes=2**30):
    """Reject links/special files and oversized input before any validator reads."""
    path = _contained(root, relative, exists=True)
    count = total = 0
    for base, dirs, files in os.walk(path, followlinks=False):
        for name in dirs + files:
            item = Path(base) / name
            info = item.lstat()
            _require(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode), "unsafe delivery tree entry")
            count += 1
            total += info.st_size if stat.S_ISREG(info.st_mode) else 0
            _require(count <= max_files and total <= max_bytes, "delivery tree exceeds audit bounds")


def _one(events, state, cycle_id=None):
    matched = [event for event in events if event["state_to"] == state and (cycle_id is None or event["cycle_id"] == cycle_id)]
    _require(len(matched) == 1, f"expected one {state} transition")
    return matched[0]


class _HistoricalStore:
    """Present a validated journal prefix to existing read-only revalidators."""

    def __init__(self, store, cycle_id):
        self.store = store
        self.cycle_id = cycle_id

    def read_events(self, run_id):
        events = self.store.read_events(run_id)
        matches = [event for event in events
                   if event["event_type"] == "FINALIZATION_APPLIED"
                   and event["state_to"] == "CYCLE_COMPLETE"
                   and event["cycle_id"] == self.cycle_id]
        _require(len(matches) == 1, "historical finalized cycle is missing or ambiguous")
        return events[:matches[0]["sequence"] + 1]


def _verify_input(root, events, run_id):
    ingested = _one(events, "INGESTED")
    ready = _one(events, "SOURCE_READY")
    identity = ingested["payload"]["source_identity"]
    digest = identity["input_sha256"]
    _require(run_id == f"ingest-{digest}" and ready["payload"]["source_identity"] == identity, "input event identity differs")
    from .latex_source import MODE, verify

    if identity["source_mode"] == MODE:
        evidence = verify(root, run_id, events)
        baseline = json.loads((Path(evidence["champion_path"]) / "manifest.json").read_bytes())
        _validate_schema(root, "candidate-manifest.schema.json", baseline)
        source_copies = evidence["source_identity"]["source_copies"]
        return {"kind": "latex", **source_copies["original"], "unchanged": True,
                "copies": source_copies}, baseline
    pdf = _contained(root, "input/inbox/artigo.pdf", exists=True)
    _require(_hash(pdf) == digest and pdf.stat().st_size == ingested["payload"]["input_size_bytes"], "original PDF was modified")
    original_locator = f"artifacts/original/{digest}/document.pdf"
    _require(ingested["payload"]["original_locator"] == original_locator, "original locator differs")
    zipped = _contained(root, "input/inbox/source.zip")
    _require(zipped.exists() == identity["source_zip_present"], "original source ZIP presence differs")
    if zipped.exists():
        _require(_hash(zipped) == identity["source_zip_sha256"] and zipped.stat().st_size == identity["source_zip_size_bytes"], "original source ZIP was modified")
    hashes = _verify_artifacts(root / f"artifacts/original/{digest}", root / f"artifacts/extracted/{digest}", root / f"artifacts/rendered/{digest}", digest)
    _require(ready["payload"]["artifacts"] == hashes and ready["artifact_hashes"] == sorted(hashes.values()) and ingested["artifact_hashes"] == [hashes["original"]], "ingestion event hashes differ")
    baseline = root / "versions/champion/v0000"
    _verify_champion(baseline, digest, hashes, identity)
    # M3 publishes indented JSON; M10's compact-byte contract does not apply.
    manifest = json.loads((baseline / "manifest.json").read_bytes())
    _validate_schema(root, "candidate-manifest.schema.json", manifest)
    _require(manifest["run_id"] == run_id and manifest["candidate_id"] == "v0000", "baseline identity differs")
    return {"sha256": digest, "size_bytes": pdf.stat().st_size, "unchanged": True, "original_locator": original_locator}, manifest


def _verify_routed(root, run_id, synthesis, record: CycleRecord | None, events):
    """Bind inference and budget evidence to the published M6 and M8 outputs."""
    from .budget import BudgetLedger
    from .execution import ExecutionPolicy
    from .inference import InferenceError, InferenceStore, ModelRegistry, canonical_bytes, sha256, validate_provider_receipt
    from .inference_providers import AMKL_REVIEW_ROLES, validate_amkl_scope
    from .raw_response import RawResponses
    from .amkl.timing import plan_digest
    from .amkl.formal_receipts import receipt_dir, read_receipt, validate_reservation
    from .amkl.metrics import audited_usage
    from .amkl.operational import RunSettings, locally_skipped_review, verify_publication
    from .synthesis import _m6_receipt

    directory = root / "state/inference" / run_id
    ledger_path = root / "state/budgets" / f"{run_id}.jsonl"
    execution = ExecutionPolicy.from_project(root)
    settings = RunSettings.from_project(root)
    cycle_id = synthesis["cycle_id"]
    _require(record is None or record.cycle_id == cycle_id, "routed synthesis cycle differs from the evaluation")
    expected_roles = {
        receipt["sender_role"]
        for receipt in synthesis["decision"]["proposal_receipts"].values()
        if execution.enabled and execution.departments.get(f"S{receipt['sender_role'][1]}0") == "routed"
    }
    formal_dir = receipt_dir(root, run_id)
    if not directory.exists() and not ledger_path.exists() and not formal_dir.exists():
        _require(not expected_roles and settings is None, "missing required routed or AMKL evidence")
        return {"calls": 0, "receipt_ids": [], "assurance": "no_routed_inference"}
    for relative in ("state/budgets", "logs"):
        _require(_contained(root, relative, exists=True).is_dir(), "missing routed evidence directory")
    _bounded_tree(root, "logs")
    ledger = BudgetLedger.from_project(root, run_id, read_only=True)
    budget_events = ledger.read_events()
    # status() emits threshold alerts. Audit uses the pure ledger projection.
    projected = ledger._state_locked(budget_events)
    reservations = projected["reservations"]
    ledger.logger.read_events()
    _require(not any(ledger._open(item) for item in reservations.values()), "unreconciled budget reservation")
    if record is None:
        _require(all(item["cycle_id"] <= cycle_id for item in reservations.values()),
                 "budget reservation is outside the gate checkpoint")
    items = [item for item in reservations.values() if item.get("operation_kind") == "lean"]
    formal = {}
    settled_formal = {}
    for item in items:
        if item["status"] == "RELEASED":
            _require(item.get("admitted") is False and bool(item.get("proof")),
                     "formal release lacks non-admission evidence")
            continue
        receipt_id = item["receipt_id"]
        _require(receipt_id not in settled_formal, "formal receipt covers multiple reservations")
        receipt = read_receipt(root, run_id, receipt_id)
        validate_reservation(receipt, item)
        _require(receipt["request"]["policy"] == projected["authorization"]["formal_policy_sha256"]
                 and receipt["sha256"] == item["formal_receipt_sha256"]
                 and receipt["wall_time_seconds"] == item["wall_time_seconds"]
                 and not item["over_wall_reserve"]
                 and item["wall_time_seconds"] <= item["estimated_wall_time_seconds"],
                 "formal usage differs from the reconciled reservation")
        settled_formal[receipt_id] = receipt
    entries = {entry.name for entry in formal_dir.iterdir()} if formal_dir.exists() else set()
    _require(entries == {receipt + ".json" for receipt in settled_formal},
             "budget/formal receipt coverage differs")
    if items or (projected["authorization"] or {}).get("formal_policy_sha256"):
        formal = {"formal_verification": {
            "operations": len(settled_formal), "released": len(items) - len(settled_formal),
            "receipt_ids": sorted(settled_formal),
            "receipt_hashes": sorted(item["sha256"] for item in settled_formal.values()),
            "wall_time_seconds": sum(item["wall_time_seconds"] for item in settled_formal.values()),
        }}
    if settings is not None or (projected["authorization"] or {}).get("formal_policy_sha256"):
        _require(settings is not None and projected["authorization"] is not None
                 and settings.fingerprint == projected["authorization"].get("formal_policy_sha256"),
                 "AMKL settings differ from the authorized formal policy")
        formal["amkl_condition"] = {"mode": settings.mode.value, "policy_sha256": settings.fingerprint,
                                    "environment_sha256": settings.environment}
        if settings.transfer is not None:
            seed = settings.transfer
            formal["amkl_condition"]["transfer"] = {
                "attempt": seed.attempt, "run": seed.run, "cycle": seed.cycle,
                "event_tip_sha256": seed.event_tip_sha256, "root": seed.root,
            }
        for cycle in range(cycle_id + 1):
            planned = _one(events, "CYCLE_PLANNED", cycle)
            frozen = _one(events, "SYNTHESIS_READY", cycle)
            publication, targets = verify_publication(
                root, run_id, cycle, plan_sha256=planned["payload"]["amkl_plan_sha256"],
                publication_sha256=frozen["payload"]["amkl_publication_sha256"], formal_items=items,
            )
            formal["amkl_cycle"] = publication
            if targets is not None:
                formal.setdefault("amkl_target_cycles", []).append({"cycle_id": cycle, "targets": targets})
    reservations = {key: value for key, value in reservations.items()
                    if value.get("operation_kind") != "lean"}
    if not directory.exists():
        _require(not expected_roles and not reservations and (items or not ledger_path.exists()),
                 "missing required routed inference evidence")
        if settings is not None:
            formal["amkl_operation_costs"] = audited_usage(cycle_id + 1, [], list(settled_formal.values()))
        return {"calls": 0, "receipt_ids": [], "assurance": "no_routed_inference", **formal}
    for location in ("routes", "receipts", "outputs"):
        _require(_contained(root, f"state/inference/{run_id}/{location}", exists=True).is_dir(),
                 "missing routed evidence directory")
    registry = ModelRegistry.from_project(root)
    strict = any(target.serving is not None for target in registry.targets.values())
    if registry.generation is not None:
        from .inference import load_generation_contract

        try:
            load_generation_contract(root, registry.generation["contract_sha256"],
                                     luna_local=registry.luna_local_generation)
        except InferenceError as error:
            raise DeliveryError("frozen generation contract is invalid") from error
    accounting = {}
    raw_plan_digest = None
    revision_limit = 0
    formal_cooperation = False
    manuscript_review = False
    if strict:
        from .gates import manuscript_review_enabled

        manuscript_review = manuscript_review_enabled(root)
        plan_path = _contained(root, "run-plan.json", exists=True)
        _require(plan_path.stat().st_size <= 1_048_576, "configured inference plan exceeds bounds")
        plan = json.loads(plan_path.read_bytes())
        scope = plan.get("inference_selection")
        revision_limit = plan.get("formal_revisions", 0)
        formal_cooperation = plan.get("formal_cooperation", False)
        from .amkl.proof_support import PROOF_SUPPORT, load_proof_support, support_digest_key

        for role in PROOF_SUPPORT:
            key = support_digest_key(role)
            if key in plan:
                _require(formal_cooperation is True, f"{role} proof support lacks frozen cooperation")
                load_proof_support(root, role, expected=plan[key])
        if plan.get("capture_raw_responses") is True:
            raw_plan_digest = plan_digest(root)
        try:
            validate_amkl_scope(registry, scope)
        except InferenceError as error:
            raise DeliveryError("configured inference scope differs from routing policy") from error
        roles = scope["roles"]
        authorization = projected["authorization"] or {}
        _require(
            (settings is not None or manuscript_review)
            and scope["max_run_cost_microunits"] == ledger.max_run_cost_microunits
            and ledger.currency == scope["currency"]
            and authorization.get("config_hash") == ledger.config_hash
            and authorization.get("routing_policy_hash") == registry.policy_hash
            and authorization.get("max_run_cost_microunits") == ledger.max_run_cost_microunits
            and plan.get("authorization_reference") == (
                f"run-command:{root.name}" if registry.observe_cost_only else f"human-authorized:{root.name}"
            )
            and authorization.get("approval_reference") == f"{plan['authorization_reference']}:{plan_digest(root)}",
            "configured inference scope differs from M12 authorization",
        )
        accounting = {"modality": scope["modality"], "currency": ledger.currency,
                      "budget_debit_microunits": None if registry.observe_cost_only else 0,
                      "provider_confirmed_cost_microunits": None if registry.observe_cost_only else 0,
                      "unconfirmed_debit_microunits": None if registry.observe_cost_only else 0,
                      "cost_status_counts": {}, "max_run_cost_microunits": ledger.max_run_cost_microunits}
    storage = InferenceStore(root, run_id)
    raw_responses = RawResponses(storage, raw_plan_digest) if raw_plan_digest is not None else None
    routes = {route["route_decision_hash"]: route for route in storage.routes()}
    receipts = storage.receipts()
    _require(bool(receipts), "routed evidence has no receipts")
    calls = {item["call_id"] for item in receipts}
    _require(len(calls) == len(receipts) == len(reservations), "budget/inference call coverage differs")
    from .prejury_feedback import audited_intermediates

    try:
        feedback_receipts = audited_intermediates(root, receipts, storage)
    except (InferenceError, StoreError, SynthesisError, OSError, TypeError, ValueError, KeyError) as error:
        raise DeliveryError("pre-jury feedback evidence differs") from error
    from .amkl.operational import (
        FORMAL_REPLACEMENT_COUNT, MAX_FORMAL_REVISIONS, formal_revision_chain, producer_assistance,
    )

    _require(type(revision_limit) is int and 0 <= revision_limit <= MAX_FORMAL_REVISIONS,
             "invalid formal revision limit")
    _require(type(formal_cooperation) is bool and (not formal_cooperation or revision_limit > 0 or registry.context_only),
             "invalid formal cooperation mode")
    batch_review = revision_limit == FORMAL_REPLACEMENT_COUNT
    _require(not batch_review or formal_cooperation, "formal replacement batches require verified cooperation")
    draft_receipts = set()
    duplicate_draft_receipts = set()
    if revision_limit:
        receipt_by_id = {item["receipt_id"]: item for item in receipts}
        settled_order = [receipt_by_id.get(event["payload"]["receipt_id"]) for event in budget_events
                         if event["event_type"] == "RECONCILED"]
        settled_order = [item for item in settled_order if item is not None
                         and item["receipt_hash"] not in feedback_receipts]
        frozen_plan = plan_digest(root)
        for cycle in range(cycle_id + 1):
            if formal_cooperation:
                workers = [item["role_id"] for item in settled_order if item is not None
                           and item["cycle_id"] == cycle and item["role_id"] in {"W31", "W32", "W33"}]
                _require(list(dict.fromkeys(workers)) == ["W32", "W33", "W31"]
                         and workers == sorted(workers, key=("W32", "W33", "W31").index)
                         and producer_assistance(root, run_id, cycle) is not None,
                         "formal producers did not follow the verified handoff order")
            for role in ("W31", "W32", "W33"):
                ordered = [item for item in settled_order if item is not None
                           and item["cycle_id"] == cycle and item["role_id"] == role]
                chain = formal_revision_chain(root, run_id, cycle, role)
                if chain is None:
                    _require(len(ordered) <= 1, "multiple formal deliveries have no revision chain")
                    continue
                _require(2 <= len(ordered) <= revision_limit + 1
                         and len({item["task_id"] for item in ordered}) == 1,
                         "formal revision chain exceeds its task or budget")
                hashes = [item["receipt_hash"] for item in ordered]
                if batch_review:
                    final = chain.get("final")
                    _require(len(ordered) == FORMAL_REPLACEMENT_COUNT + 1 and final in hashes[1:]
                             and chain == {"version": 2, "plan": frozen_plan, "role": role,
                                           "proposals": hashes, "final": final},
                             "formal replacement batch differs from settled inference")
                    selected = ordered[hashes.index(final)]
                    for item in ordered:
                        if item["receipt_hash"] != final:
                            draft_receipts.add(item["receipt_hash"])
                            if item["output_sha256"] == selected["output_sha256"]:
                                duplicate_draft_receipts.add(item["receipt_hash"])
                    continue
                _require(chain == {"version": 1, "plan": frozen_plan, "role": role,
                                   "drafts": hashes[:-1], "final": hashes[-1]},
                         "formal revision chain differs from settled inference")
                draft_receipts.update(hashes[:-1])
    discards = {}
    if registry.context_only:
        from .orchestrator import Orchestrator

        cycle = None
        for event in Orchestrator(root)._events(run_id):
            payload = event["payload"]
            if event["event_type"] == "PLAN":
                cycle = payload["cycle_id"]
            elif event["event_type"] == "FAILED":
                if match := re.fullmatch(r"discarded receipt=(\S+) call=(\S+) response_sha256=(\S+)", payload["reason"]):
                    discards[match[2]] = (cycle, payload["role_id"], match[1], match[3])
        discards = {call: value for call, value in discards.items() if value[0] <= cycle_id}
        _require(discards.keys() <= calls, "a discarded worker lacks a reconciled receipt")

    contexts = {cycle_id: (synthesis, record)}
    if (settings is not None or manuscript_review) and cycle_id:
        for relative in ("state/checkpoints", "state/decisions", "state/locks", "state/snapshots",
                         "versions/champion", "versions/pareto", "versions/rejected"):
            _require(_contained(root, relative, exists=True).is_dir(), "missing historical delivery directory")
        finalizer = TransactionalFinalizer(root)
        current_store = finalizer.store
        rejected = {event["cycle_id"]: event for event in events if event["state_to"] == "CYCLE_REJECTED"}
        for cycle in range(cycle_id):
            if cycle in rejected:
                from .gates import verify_cycle_rejection

                report = verify_cycle_rejection(root, rejected[cycle])
                candidate = _contained(root, f"versions/challengers/{report['candidate_id']}", exists=True)
                manifest = _read_canonical_json(candidate / "manifest.json", "rejected candidate manifest")
                path = _contained(root, manifest["merge_receipt_locator"], exists=True)
                prior = M7Pipeline(root)._validated_synthesis(
                    {"synthesis_hash": manifest["synthesis_hash"], "frozen_bytes": path.read_bytes()})
                contexts[cycle] = prior, None
                continue
            decision, decision_hash = finalizer._load_decision(run_id, cycle)
            finalizer.store = _HistoricalStore(current_store, cycle)
            future_pareto = {
                event["payload"]["destination"].removeprefix("versions/pareto/")
                for event in events
                if event.get("event_type") == "FINALIZATION_APPLIED"
                and event.get("cycle_id", -1) >= cycle
                and isinstance(event.get("payload", {}).get("destination"), str)
                and event["payload"]["destination"].startswith("versions/pareto/")
            }
            past, manifest, _ = finalizer._revalidate_evidence(
                decision, run_id, cycle, exclude_pareto_candidates=future_pareto,
            )
            decided = _one(events, "DECIDED", cycle)
            applied = _one(events, "CYCLE_COMPLETE", cycle)
            receipt = finalizer._read_receipt(run_id, cycle)
            _require(receipt is not None
                     and decided["payload"].get("decision_hash") == decision_hash
                     and decided["artifact_hashes"] == [decision_hash]
                     and applied["event_type"] == "FINALIZATION_APPLIED"
                     and applied["payload"].get("receipt_id") == receipt["receipt_id"]
                     and applied["artifact_hashes"] == [
                         _hash(root / f"state/decisions/{run_id}/c{cycle:04d}/finalization-receipt.json")]
                     and receipt == finalizer._receipt(
                         decision, past, receipt["applied_at"], receipt["destination"],
                         finalizer._target(decision["action"])),
                     "historical finalization evidence differs")
            path = _contained(root, manifest["merge_receipt_locator"], exists=True)
            prior = M7Pipeline(root)._validated_synthesis(
                {"synthesis_hash": manifest["synthesis_hash"], "frozen_bytes": path.read_bytes()})
            contexts[cycle] = prior, past
    proposals_by_cycle, judgments = {}, {}
    for cycle, (document, cycle_record) in contexts.items():
        proposal_receipts = document["decision"]["proposal_receipts"]
        proposals_by_cycle[cycle] = proposal_receipts
        expected = {receipt["sender_role"] for receipt in proposal_receipts.values()
                    if execution.enabled
                    and execution.departments.get(f"S{receipt['sender_role'][1]}0") == "routed"}
        if manuscript_review:
            from .cycle_extensions import locally_idle

            for envelope in proposal_receipts.values():
                proposal, _ = _m6_receipt(root, run_id, envelope, "agent-proposal.schema.json")
                if locally_idle(root, run_id, cycle, proposal):
                    expected.discard(envelope["sender_role"])
        if settings is not None or manuscript_review:
            for envelope in proposal_receipts.values():
                if envelope["sender_role"] in {"W21", "W22"}:
                    proposal, _ = _m6_receipt(root, run_id, envelope, "agent-proposal.schema.json")
                    if locally_skipped_review(root, run_id, cycle, proposal):
                        expected.discard(envelope["sender_role"])
        observed = {item["role_id"] for item in receipts if item.get("actor_kind") != "evaluator"
                    and item["call_id"] not in discards
                    and item["receipt_hash"] not in feedback_receipts
                    and item["cycle_id"] == cycle}
        _require(observed == expected, "routed role coverage differs")
        if cycle_record is None:
            _require(not any(item.get("actor_kind") == "evaluator" and item["cycle_id"] == cycle
                             for item in receipts), "gate checkpoint contains evaluator inference")
            continue
        if strict:
            families = {item["juror_id"]: item["model_family"]
                        for item in cycle_record.evaluation_report["juror_evaluations"]}
            _require(families == {actor: registry.targets[roles[actor]].independence_group
                                  for actor in AMKL_REVIEW_ROLES if actor != "meta-reviewer"},
                     "reported jury families differ from the authorized models")
        for verdict in cycle_record.verdicts:
            key = (cycle, EVALUATION_SCHEMA, sha256(canonical_bytes(verdict) + b"\n"))
            judgments[key] = verdict["juror_id"]
        meta = cycle_record.meta_verdict
        judgments[cycle, META_VERDICT_SCHEMA, sha256(canonical_bytes(meta) + b"\n")] = meta["meta_reviewer_id"]
        eval_parent = root / "state/evaluations" / run_id
        prior_dirs = sorted(eval_parent.glob(f"c{cycle:04d}-inconclusive-r*")) if eval_parent.is_dir() else []
        if prior_dirs:
            from .evaluation import EvaluationError, _revalidate_published_evaluation
            from .policy import load_policy as load_decision_policy

            decision_policy, _ = load_decision_policy(root)
            _require(len(prior_dirs) <= decision_policy["extra_judgment_limit"],
                     "extra judgment rounds exceed policy limit")
            primary_seed = cycle_record.evaluation_report["order_seed"]
            for idx, prior_dir in enumerate(prior_dirs):
                prior_rel = f"state/evaluations/{run_id}/c{cycle:04d}-inconclusive-r{idx}"
                _require(prior_dir.name == f"c{cycle:04d}-inconclusive-r{idx}",
                         "prior inconclusive evaluation sequence is not contiguous")
                try:
                    prior_report, _ = _revalidate_published_evaluation(
                        root,
                        prior_dir,
                        expected_run_id=run_id,
                        expected_cycle_id=cycle,
                        expected_candidate_id=cycle_record.candidate_id,
                        expected_gate_report_locator=cycle_record.evaluation_report["gate_report_locator"],
                        expected_relative_dir=prior_rel,
                    )
                except EvaluationError as error:
                    raise DeliveryError("prior inconclusive evaluation cannot be revalidated") from error
                _require(prior_report.get("overall_outcome") == "inconclusive",
                         "archived prior evaluation round was not inconclusive")
                _require(prior_report.get("order_seed") == primary_seed - (len(prior_dirs) - idx),
                         "archived prior evaluation seed sequence differs")
                if strict:
                    prior_families = {item["juror_id"]: item["model_family"]
                                      for item in prior_report["juror_evaluations"]}
                    _require(prior_families == {actor: registry.targets[roles[actor]].independence_group
                                                for actor in AMKL_REVIEW_ROLES if actor != "meta-reviewer"},
                             "prior inconclusive jury families differ from authorized models")
                for vid in prior_report["verdict_ids"]:
                    prior_verdict = _read_canonical_json(prior_dir / "verdicts" / f"{vid}.json", "prior verdict")
                    judgments[(cycle, EVALUATION_SCHEMA, sha256(canonical_bytes(prior_verdict) + b"\n"))] = prior_verdict["juror_id"]
                prior_meta = prior_report["meta_verdict"]
                judgments[(cycle, META_VERDICT_SCHEMA, sha256(canonical_bytes(prior_meta) + b"\n"))] = prior_meta["meta_reviewer_id"]
            formal["extra_judgment_rounds"] = formal.get("extra_judgment_rounds", 0) + len(prior_dirs)
    for receipt in receipts:
        discard = discards.get(receipt["call_id"])
        feedback = receipt["receipt_hash"] in feedback_receipts
        if discard is not None:
            _require(receipt.get("actor_kind") is None and discard == (
                receipt["cycle_id"], receipt["role_id"], receipt["receipt_id"], str(receipt.get("response_hash"))),
                "discarded worker receipt identity differs")
            _require(not any(proposal["sender_role"] == receipt["role_id"]
                             for proposal in proposals_by_cycle[receipt["cycle_id"]].values()),
                     "discarded worker still delivered an M6 proposal")
        route = routes.get(receipt["route_decision_hash"])
        _require(route is not None and route["routing_policy_hash"] == ledger.routing_policy_hash, "inference route binding differs")
        for field in ("target_id", "provider", "model", "routing_policy_hash", "backend_type", "context_hash", "privacy_mode", "attempt", "independence_group"):
            _require(receipt[field] == route[field], "inference route/receipt identity differs")
        output = storage.output_for_call(receipt["call_id"])
        if raw_responses is not None:
            try:
                raw_responses.verify(receipt)
            except InferenceError as error:
                raise DeliveryError("raw response receipt evidence differs") from error
        if output is None:
            _require(
                (discard is not None or (
                    (feedback or receipt.get("actor_kind") == "evaluator")
                    and receipt.get("finish_reason") == "schema_invalid"
                ))
                and receipt.get("output_sha256") is None
                and receipt.get("output_locator") is None,
                "inference output binding differs",
            )
        else:
            _require(output["manifest"]["output_sha256"] == receipt["output_sha256"]
                     and output["manifest"]["output_locator"] == receipt["output_locator"],
                     "inference output binding differs")
            _require(all(output["manifest"].get(key) == value for key, value in receipt.items() if key != "receipt_hash"), "inference output/receipt metadata differs")
            if receipt.get("actor_kind") == "evaluator":
                key = receipt["cycle_id"], receipt["requested_output_schema"], receipt["output_sha256"]
                actor = judgments.pop(key, None)
                _require(
                    actor == receipt["actor_id"] and receipt["cycle_id"] in contexts,
                    "routed evaluator output does not match a unique published M8 judgment",
                )
            else:
                m6 = proposals_by_cycle[receipt["cycle_id"]].get(output["document"].get("proposal_id"))
                if discard is not None:
                    _require(m6 is None, "discarded worker output entered M6")
                elif feedback:
                    _require(m6 is None or m6["sha256"] == receipt["output_sha256"],
                             "pre-jury feedback entered M6 as a different artifact")
                elif receipt["receipt_hash"] in draft_receipts:
                    _require(m6 is None or (receipt["receipt_hash"] in duplicate_draft_receipts
                                           and m6["sha256"] == receipt["output_sha256"]),
                             "a formal draft was published as an M6 proposal")
                else:
                    _require(m6 is not None and m6["sha256"] == receipt["output_sha256"], "routed output is not the accepted M6 receipt")
        reservation = reservations.get(receipt["reservation_id"])
        identity_fields = ("call_id", "cycle_id", "role_id", "routing_role_id", "provider", "model", "attempt")
        _require(
            reservation is not None and all(reservation.get(field) == receipt.get(field) for field in identity_fields),
            "inference reservation identity differs",
        )
        settled = [event for event in budget_events if event["event_type"] == "RECONCILED" and event["call_id"] == receipt["call_id"]]
        _require(
            len(settled) == 1 and settled[0]["payload"]["receipt_id"] == receipt["receipt_id"]
            and settled[0]["payload"]["reservation_id"] == receipt["reservation_id"],
            "inference receipt not reconciled by budget",
        )
        if strict:
            try:
                validate_provider_receipt(receipt, route, reservation, registry)
            except InferenceError as error:
                raise DeliveryError("provider receipt is invalid") from error
            evidence = receipt["provider_evidence"]
            from .inference import DISCARDABLE_PROVIDER_FAILURES

            serving_ok = (
                evidence["failure"] is None
                and (output is not None or feedback and receipt["finish_reason"] == "schema_invalid")
            ) if discard is None else (
                evidence["failure"] in DISCARDABLE_PROVIDER_FAILURES or
                (evidence["failure"] is None and receipt["finish_reason"] in {"stop", "schema_invalid"}))
            _require(serving_ok and receipt["usage_available"]
                     and settled[0]["payload"].get("inference_receipt_sha256") == receipt["receipt_hash"],
                     "inference output is not backed by accepted serving evidence")
            state = evidence["cost_status"]
            if registry.observe_cost_only:
                if state == "confirmed":
                    accounting["provider_confirmed_cost_microunits"] = (
                        (accounting["provider_confirmed_cost_microunits"] or 0) + receipt["cost_microunits"]
                    )
            else:
                accounting["budget_debit_microunits"] += receipt["cost_microunits"]
                metric = "provider_confirmed_cost_microunits" if state == "confirmed" else "unconfirmed_debit_microunits"
                accounting[metric] += receipt["cost_microunits"]
            counts = accounting["cost_status_counts"]
            counts[state] = counts.get(state, 0) + 1
        for field in ("input_tokens", "output_tokens", "cache_tokens", "wall_time_seconds", "cost_microunits", "currency"):
            _require(settled[0]["payload"].get(field) == receipt.get(field), "budget usage differs from inference receipt")
    if settings is not None:
        formal["amkl_operation_costs"] = audited_usage(cycle_id + 1, receipts, list(settled_formal.values()))
    if revision_limit:
        formal["formal_revision_drafts"] = len(draft_receipts)
    if strict:
        if not registry.observe_cost_only:
            _require(accounting["budget_debit_microunits"] <= ledger.max_run_cost_microunits,
                     "reconciled inference exceeds the authorized shared ceiling")
        formal["provider_accounting"] = accounting
    return {"calls": len(receipts), "receipt_ids": sorted(item["receipt_id"] for item in receipts),
            "assurance": "reported_usage", **formal}


def verify_delivery(root: str | Path, run_id: str, *, cycle_id: int = 0) -> dict:
    """Audit a scientific disposition without invoking any model or publisher."""
    from .amkl.transfer import transfer_audit_scope
    from .amkl.verification import VerificationUnavailable

    try:
        with transfer_audit_scope():
            return _verify_completed_cycle(root, run_id, cycle_id=cycle_id, judgment_checkpoint=False)
    except VerificationUnavailable as error:
        raise DeliveryError(str(error)) from error


def verify_extra_judgment_checkpoint(root: str | Path, run_id: str, *, cycle_id: int = 0) -> dict:
    """Audit an applied request for an extra judgment and its earlier evidence."""
    return _verify_completed_cycle(root, run_id, cycle_id=cycle_id, judgment_checkpoint=True)


def verify_amkl_gate_checkpoint(root: str | Path, run_id: str, *, cycle_id: int = 0) -> dict:
    """Audit AMKL evidence at a terminal gate failure without authorizing advancement."""
    from .amkl.timing import _read_attempt_measurement
    from .gates import _manifest, _synthesis

    supplied = Path(root)
    _require(supplied.is_dir() and supplied.absolute() == supplied.resolve(), "missing or unsafe project root")
    _require(type(cycle_id) is int and 0 <= cycle_id < 10, "invalid AMKL cycle_id")
    root = supplied.resolve()
    try:
        for relative in ("state", "versions", "artifacts", "input/inbox", "config", "prompts"):
            _bounded_tree(root, relative)
        for relative in ("state/synthesis", "versions/challengers", "workspaces"):
            _require(_contained(root, relative, exists=True).is_dir(), "missing gate evidence directory")
        store = DurableStore(root, read_only=True)
        events = store.read_events(run_id)
        _require(events and events[-1]["state_to"] == "CANDIDATE_BUILT"
                 and events[-1]["cycle_id"] == cycle_id, "gate checkpoint requires CANDIDATE_BUILT")
        timing, gate_report = _read_attempt_measurement(root, run_id)
        _require(gate_report is not None and gate_report["cycle_id"] == cycle_id
                 and timing["cycles"][-1]["event_tip_sha256"] == events[-1]["event_hash"],
                 "AMKL measurement is not bound to this gate checkpoint")
        input_identity, baseline = _verify_input(root, events, run_id)
        candidate = _contained(root, f"versions/challengers/{gate_report['candidate_id']}", exists=True)
        manifest = _manifest(root, candidate)
        synthesis = _synthesis(root, manifest)
        frozen = _one(events, "SYNTHESIS_READY", cycle_id)
        _require(frozen["payload"].get("synthesis_hash") == manifest["synthesis_hash"]
                 and frozen["artifact_hashes"] == [manifest["synthesis_hash"]],
                 "checkpoint synthesis event differs from the candidate")
        routed = _verify_routed(root, run_id, synthesis, None, events)
        _require("amkl_condition" in routed, "gate checkpoint has no authorized AMKL policy")
        _require(store.read_events(run_id) == events, "event log changed during gate checkpoint audit")
        return {
            "schema_version": "1.0.0", "milestone": "M13", "scope": "amkl_gate_checkpoint",
            "status": "pass", "run_id": run_id, "cycle_id": cycle_id,
            ("original_tex" if input_identity.get("kind") == "latex" else "original_pdf"): input_identity,
            "baseline": {"candidate_id": baseline["candidate_id"], "content_hash": baseline["content_hash"]},
            "candidate": {"candidate_id": manifest["candidate_id"], "content_hash": manifest["content_hash"],
                          "manifest_sha256": _hash(candidate / "manifest.json")},
            "state": events[-1]["state_to"], "event_tip_sha256": events[-1]["event_hash"],
            "gate_report_hash": gate_report["report_hash"], "gate_report_locator": gate_report["report_locator"],
            "failed_gates": [gate["gate_id"] for gate in gate_report["gates"] if not gate["passed"]],
            "routed_inference": routed, "amkl_timing": timing,
        }
    except DeliveryError:
        raise
    except Exception as exc:
        raise DeliveryError(f"gate checkpoint evidence failed verification: {type(exc).__name__}: {exc}") from exc


def _verify_completed_cycle(root: str | Path, run_id: str, *, cycle_id: int, judgment_checkpoint: bool) -> dict:
    """Revalidate a completed cycle and the effect of its decision.

    Inputs are bounded to 100000 entries / 1 GiB per managed tree. Missing
    evidence fails; there is no repair mode and no implicit execution.
    """
    _require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", run_id) is not None, "invalid run_id")
    _require(type(cycle_id) is int and 0 <= cycle_id <= 100000, "invalid cycle_id")
    supplied = Path(root)
    _require(supplied.is_dir() and not supplied.is_symlink(), "missing or unsafe project root")
    root = supplied.resolve()
    try:
        # Constructors below only mkdir existing directories; never create an audit input.
        for relative in ("state/events", "state/snapshots", "state/checkpoints", "state/locks", "state/decisions", "state/synthesis", f"state/blackboard/{run_id}", "versions/champion", "versions/challengers", "versions/pareto", "versions/rejected", "workspaces"):
            _require(_contained(root, relative, exists=True).is_dir(), "missing delivery directory")
        for relative in ("state", "versions", "artifacts", "input/inbox", "config", "prompts"):
            _bounded_tree(root, relative)
        finalizer = TransactionalFinalizer(root)
        events = finalizer.store.read_events(run_id)
        _require(bool(events) and events[-1]["event_type"] == "FINALIZATION_APPLIED" and events[-1]["cycle_id"] == cycle_id, "delivery requires the latest applied finalization")
        input_identity, baseline = _verify_input(root, events, run_id)
        decision, decision_hash = finalizer._load_decision(run_id, cycle_id)
        if judgment_checkpoint:
            _require(decision["action"] == "REQUEST_EXTRA_JUDGMENT", "cycle did not request an extra judgment")
        record, manifest, candidate = finalizer._revalidate_evidence(decision, run_id, cycle_id)
        synthesis_path = _contained(root, manifest["merge_receipt_locator"], exists=True)
        pipe = M7Pipeline(root)
        synthesis = pipe._validated_synthesis({"synthesis_hash": manifest["synthesis_hash"], "frozen_bytes": synthesis_path.read_bytes()})
        pipe._existing(candidate, manifest["candidate_id"], synthesis, manifest["proposal_hashes"])
        decided = _one(events, "DECIDED", cycle_id)
        _require(decided["payload"].get("decision_hash") == decision_hash and decided["artifact_hashes"] == [decision_hash] and decided["payload"].get("decision_id") == decision["decision_id"], "DECIDED event binding differs")
        receipt = finalizer._read_receipt(run_id, cycle_id)
        _require(receipt is not None, "finalization receipt is missing")
        target = finalizer._target(decision["action"])
        expected = finalizer._receipt(decision, record, receipt["applied_at"], receipt["destination"], target)
        _require(receipt == expected, "finalization receipt differs from verified evidence")
        applied = events[-1]
        receipt_path = root / f"state/decisions/{run_id}/c{cycle_id:04d}/finalization-receipt.json"
        _require(applied["artifact_hashes"] == [_hash(receipt_path)] and applied["payload"] == {"decision_id": decision["decision_id"], "receipt_id": receipt["receipt_id"], "action": decision["action"], "destination": receipt["destination"]} and applied["state_to"] == target.value, "finalization event binding differs")
        journal = finalizer._read_journal(run_id, cycle_id)
        _require(journal is not None and all(journal.get(key) == value for key, value in {"run_id": run_id, "cycle_id": cycle_id, "decision_id": decision["decision_id"], "decision_hash": decision_hash, "action": decision["action"], "destination": receipt["destination"], "applied_at": receipt["applied_at"]}.items()), "finalization journal binding differs")
        _require(journal["phase"] in {"EVENT_COMMITTED", "CHECKPOINTED", "COMPLETE"}, "finalization journal has no completed effect")
        chain = ["SOURCE_READY", "CYCLE_PLANNED", "DEPARTMENTS_RUNNING", "SYNTHESIS_READY", "CANDIDATE_BUILT", "GATES_PASSED", "EVALUATED", "DIAGNOSED", "DECIDED", "COMMITTING", target.value]
        positions = [_one(events, state, None if state == "SOURCE_READY" else cycle_id)["sequence"] for state in chain]
        _require(positions == sorted(set(positions)), "system publication order differs")
        destination = receipt["destination"]
        artifact = None
        if decision["action"] == "PROMOTE":
            version = finalizer._next_champion_id(manifest["base_candidate_id"])
            _require(destination == f"versions/champion/{version}", "promotion destination differs")
            promoted = _contained(root, destination, exists=True)
            promoted_manifest = _read_canonical_json(promoted / "manifest.json", "promoted manifest")
            _validate_schema(root, "candidate-manifest.schema.json", promoted_manifest)
            expected_manifest = {
                "schema_version": "1.1.0", "candidate_id": version,
                "candidate_kind": "baseline", "run_id": run_id, "cycle_id": cycle_id,
                "base_candidate_id": None, "built_at": receipt["applied_at"],
                "workspace_hash": record.candidate_content_hash,
                "content_hash": record.candidate_content_hash,
                "source_proposal_ids": [], "merge_receipt_locator": None, "immutable": True,
            }
            _require(promoted_manifest == expected_manifest and tree_hash(promoted, exclude={"manifest.json"}) == record.candidate_content_hash, "promoted content or manifest differs")
            _require(not any(path.stat().st_mode & 0o222 for path in [promoted, *promoted.rglob("*")]), "promoted artifact became writable")
            pointer = _read_canonical_json(root / "versions/champion/current.json", "champion pointer")
            _require(pointer == {"candidate_id": version, "source_candidate_id": record.candidate_id, "decision_id": decision["decision_id"], "content_hash": record.candidate_content_hash}, "champion pointer differs")
            artifact = {"locator": destination, "content_hash": record.candidate_content_hash, "manifest_sha256": _hash(promoted / "manifest.json")}
        elif decision["action"] in {"ARCHIVE_PARETO", "REJECT"}:
            category = "pareto" if decision["action"] == "ARCHIVE_PARETO" else "rejected"
            _require(destination == f"versions/{category}/{record.candidate_id}", "disposition destination differs")
            path = _contained(root, destination + "/reference.json", exists=True)
            reference = _read_canonical_json(path, "disposition reference")
            expected_reference = {"candidate_id": record.candidate_id, "candidate_content_hash": record.candidate_content_hash, "decision_id": decision["decision_id"], "action": decision["action"], "applied_at": receipt["applied_at"], "reason_code": decision.get("reason_code"), "scores": dict(record.dimension_scores_challenger), "correctness_math_pass": bool(record.correctness_math_pass), "pareto_relation": decision.get("pareto_relation")}
            _require(reference == expected_reference, "disposition reference differs")
            artifact = {"locator": destination + "/reference.json", "sha256": _hash(path), "content_hash": record.candidate_content_hash}
        elif decision["action"] in {"CONTINUE_UNCHANGED", "REFOCUS_AND_CONTINUE"}:
            from .amkl.operational import _champion

            expected = f"state/decisions/{run_id}/c{cycle_id:04d}/next-cycle.json"
            _require(destination == expected, "next-cycle locator differs")
            path = _contained(root, expected, exists=True)
            _require(_read_canonical_json(path, "next-cycle preparation") == {
                "decision_id": decision["decision_id"], "action": decision["action"],
                "candidate_id": record.candidate_id, "prepared_at": receipt["applied_at"],
            }, "next-cycle preparation differs from verified evidence")
            _require(_champion(root, run=run_id) == (manifest["base_candidate_id"], record.base_hash),
                     "next-cycle champion differs from the retained base")
            artifact = {"locator": destination, "sha256": _hash(path)}
        elif judgment_checkpoint:
            expected = f"state/decisions/{run_id}/c{cycle_id:04d}/extra-judgment.json"
            _require(destination == expected, "extra judgment locator differs")
            path = _contained(root, expected, exists=True)
            request = _read_canonical_json(path, "extra judgment request")
            _require(request == {
                "decision_id": decision["decision_id"],
                "evaluation_id": record.evaluation_report["evaluation_id"],
                "requested_at": receipt["applied_at"],
            }, "extra judgment request differs from verified evidence")
            artifact = {"locator": destination, "sha256": _hash(path)}
        else:
            # An operational checkpoint is not a scientific deliverable.
            raise DeliveryError("delivery audit supports PROMOTE, ARCHIVE_PARETO, REJECT and explicit continuation")
        if input_identity.get("kind") == "latex":
            manuscript_root = root / destination if decision["action"] == "PROMOTE" else candidate
            manuscript = _contained(root, (manuscript_root / "latex-source/paper.tex").relative_to(root).as_posix(),
                                    exists=True)
            artifact["tex"] = {"locator": manuscript.relative_to(root).as_posix(), "sha256": _hash(manuscript)}
        routed = _verify_routed(root, run_id, synthesis, record, events)
        _require(finalizer.store.read_events(run_id) == events, "event log changed during delivery audit")
        return {
            "schema_version": "1.0.0", "milestone": "M13", "status": "pass",
            **({"scope": "extra_judgment_checkpoint"} if judgment_checkpoint else {}),
            "run_id": run_id, "cycle_id": cycle_id,
            ("original_tex" if input_identity.get("kind") == "latex" else "original_pdf"): input_identity,
            "baseline": {
                "candidate_id": baseline["candidate_id"],
                "content_hash": baseline["content_hash"],
            },
            "candidate": {
                "candidate_id": manifest["candidate_id"],
                "content_hash": manifest["content_hash"],
                "manifest_sha256": _hash(candidate / "manifest.json"),
            },
            "proposal_ids": synthesis["decision"]["application_order"],
            "department_packet_hashes": synthesis["packet_hashes"],
            "synthesis_hash": manifest["synthesis_hash"],
            "gate_report_id": record.gate_report["report_id"],
            "gate_report_hash": record.gate_report_hash,
            "comparison_id": record.evaluation_report["comparison_id"],
            "verdict_ids": record.evaluation_report["verdict_ids"],
            "meta_verdict_id": record.meta_verdict["meta_verdict_id"],
            "evaluation_report_hash": record.evaluation_report_hash,
            "diagnosis_id": decision["diagnosis_id"],
            "decision_id": decision["decision_id"],
            "decision_sha256": decision_hash,
            "receipt_id": receipt["receipt_id"],
            "receipt_sha256": _hash(receipt_path),
            "event_tip_sha256": events[-1]["event_hash"],
            "action": decision["action"], "state": target.value,
            "artifact": artifact, "routed_inference": routed, "system_path": chain,
            "reproducibility": (
                "semantic bindings and exact-byte replay; "
                "fresh-run timestamps and tool metadata may vary"
            ),
        }
    except DeliveryError:
        raise
    except Exception as exc:
        raise DeliveryError(f"delivery evidence failed verification: {type(exc).__name__}: {exc}") from exc
