"""Read-only binding of formal extracts to frozen M6 receipts."""

from __future__ import annotations

from hashlib import sha256
import json
import re
from typing import Any, Mapping

from ..orchestrator import Orchestrator
from ..prompts import validate_output
from .library import Candidate
from .verification import AMKLError, Proof, identity, require_hash


_PRODUCER = re.compile(r"W3[1-3]")


def _receipt(orchestrator: Orchestrator, state: Mapping[str, Any],
             role: str) -> tuple[dict[str, Any], str]:
    envelope = state["receipts"].get(role)
    if not envelope or envelope.get("sender_role") != role:
        raise AMKLError(f"missing frozen receipt for {role}")
    raw = orchestrator._frozen_receipt(state["run_id"], envelope)
    document = json.loads(raw)
    manager = role.startswith("S")
    schema = "department-packet.schema.json" if manager else "agent-proposal.schema.json"
    validate_output(orchestrator.root, schema, document)
    if (document["cycle_id"] != state["cycle_id"] or document["base_hash"] != state["base_hash"]
            or document["department_id" if manager else "role_id"] != role
            or (manager and document["run_id"] != state["run_id"])):
        raise AMKLError("AMKL evidence does not belong to the designated M6 cycle")
    return document, sha256(raw).hexdigest()


def bind_extract(orchestrator: Orchestrator, *, run_id: str, cycle_id: int,
                 base_root: str | None, environment: str, extract: Mapping[str, Any],
                 review: Mapping[str, Any]) -> Candidate:
    """Bind exact sidecar bytes to producer and independent review evidence.

    The bindings use existing evidence locators. This reader does not dispatch roles,
    stage the companion records, or authorize publication.
    """
    require_hash(environment)
    if base_root is not None:
        require_hash(base_root)
    if set(extract) != {
        "version", "run_id", "cycle_id", "role", "task_hash", "base_hash", "root",
        "environment", "claim", "locator", "name", "statement", "proof", "dependencies",
    } or extract["version"] != 1:
        raise AMKLError("invalid AMKL extract fields")
    role = extract["role"]
    if (not isinstance(role, str) or not _PRODUCER.fullmatch(role)
            or extract["run_id"] != run_id or extract["cycle_id"] != cycle_id
            or extract["environment"] != environment or extract["root"] != base_root
            or not isinstance(extract["locator"], str) or not extract["locator"]
            or extract["locator"].startswith("amkl:")):
        raise AMKLError("invalid AMKL extract identity")
    for field in ("task_hash", "base_hash"):
        require_hash(extract[field])
    if not isinstance(extract["dependencies"], list):
        raise AMKLError("AMKL dependencies must be a list")
    proof = Proof(extract["name"], extract["statement"], extract["proof"])
    core = proof.core(environment, extract["dependencies"])
    extract_hash = identity(extract)
    if (set(review) != {"version", "extract", "lemma", "claim", "approved"}
            or review["version"] != 1 or review["extract"] != extract_hash
            or review["lemma"] != identity(core) or review["claim"] != extract["claim"]
            or type(review["approved"]) is not bool):
        raise AMKLError("scope decision does not bind the exact AMKL extract")
    review_hash = identity(review)
    review_locator = f"amkl:review:{review_hash}"

    run = orchestrator._run(run_id)
    state = orchestrator._state(run)
    if (type(cycle_id) is not int or state["cycle_id"] != cycle_id
            or extract["base_hash"] != state["base_hash"]
            or state["children"].get(role, {}).get("task_hash") != extract["task_hash"]):
        raise AMKLError("AMKL extract differs from the frozen task")
    proposal, proposal_digest = _receipt(orchestrator, state, role)
    if (extract["claim"] not in proposal["affected_claims"]
            or extract["locator"] not in proposal["evidence_locators"]
            or f"amkl:extract:{extract_hash}" not in proposal["evidence_locators"]):
        raise AMKLError("formal extract is outside the proposal evidence")

    scope, reviewer_ids, task_hashes = {}, [], []
    for reviewer in ("W21", "W22"):
        item, digest = _receipt(orchestrator, state, reviewer)
        if review_locator not in item["evidence_locators"] or extract["claim"] not in item["affected_claims"]:
            raise AMKLError("AMKL scope review does not cover the extract")
        scope[reviewer] = digest
        reviewer_ids.append(item["proposal_id"])
        task_hashes.append(state["children"][reviewer]["task_hash"])
    packet, scope["S20"] = _receipt(orchestrator, state, "S20")
    status = "approved" if review["approved"] else "changes_requested"
    if (packet["status"] != "complete" or not set(reviewer_ids) <= set(packet["proposal_ids"])
            or not set(task_hashes) <= set(packet["specialist_task_ids"])
            or not any(item["proposal_id"] == proposal["proposal_id"]
                   and item["cycle_id"] == cycle_id and item["base_hash"] == state["base_hash"]
                   and item["status"] == status and review_locator in item["evidence_locators"]
                   for item in packet["dependency_reviews"])):
        raise AMKLError("S20 has no compatible scope disposition")
    return Candidate(
        proof, tuple(core["dependencies"]),
        {
            "run": run, "cycle": cycle_id, "role": role, "task": extract["task_hash"],
            "base_hash": state["base_hash"], "library_root": base_root,
            "proposal": proposal["proposal_id"], "proposal_receipt": proposal_digest,
            "claim": extract["claim"], "locator": extract["locator"], "extract": extract_hash,
        },
        {"approved": review["approved"], "decision": review_hash, "reviewers": scope},
    )
