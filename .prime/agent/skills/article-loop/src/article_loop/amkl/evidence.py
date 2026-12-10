"""Read-only binding of formal extracts to frozen M6 receipts."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, Mapping, Sequence

import jsonschema

from ..inference import load_requested_output_schema
from ..orchestrator import Orchestrator
from ..prompts import validate_output
from ..schema_validation import validator
from .library import Candidate
from .verification import AMKLError, Proof, identity, require_hash


_PRODUCER = re.compile(r"W3[1-3]")
EXTRACT_PREFIX = "amkl:extract-json:"
SCOPE_PREFIX = "amkl:scope-json:"


# ADR-070: the relational rule of formal admission, single source for the check below and
# for the contract shown to producers: each `lean_proofs[]` field must equal an element of
# the listed proposal field.
LINKED_FIELDS = (("claim", "affected_claims"), ("locator", "evidence_locators"))


def _unique_object(entries):
    result = {}
    for key, value in entries:
        if key in result:
            raise AMKLError("duplicate AMKL inline evidence field")
        result[key] = value
    return result


def _inline(document: Mapping[str, Any], prefix: str) -> list[dict[str, Any]]:
    parsed = []
    for locator in document["evidence_locators"]:
        if not locator.startswith(prefix):
            continue
        data = locator[len(prefix):]
        if len(data.encode("utf-8")) > 36_000:
            raise AMKLError("AMKL inline evidence exceeds its byte limit")
        value = json.loads(data, object_pairs_hook=_unique_object)
        if not isinstance(value, dict):
            raise AMKLError("AMKL inline evidence must be an object")
        parsed.append(value)
    if len(parsed) > 8:
        raise AMKLError("too many AMKL inline evidence objects in one receipt")
    return parsed


def producer_extracts(proposal: Mapping[str, Any], state: Mapping[str, Any],
                      root: str | None, environment: str,
                      rejected: list[dict[str, str]] | None = None) -> list[dict[str, Any]]:
    """Extracts of one proposal. With `rejected`, an ineligible one is recorded and left out."""
    role = proposal["role_id"]
    if not _PRODUCER.fullmatch(role):
        raise AMKLError("role cannot supply AMKL extracts")
    material = []
    # The dedicated field and the earlier inline encoding yield the same extract.
    wires = _inline(proposal, EXTRACT_PREFIX)
    for item in proposal.get("lean_proofs", ()):
        if item not in wires:
            wires.append(dict(item))
    if len(wires) > 8:
        raise AMKLError("too many AMKL extracts in one receipt")
    for wire in wires:
        try:
            if set(wire) != {"claim", "locator", "name", "statement", "proof", "dependencies"}:
                raise AMKLError("invalid formal extract")
            if (any(wire[field] not in proposal[target] for field, target in LINKED_FIELDS)
                    or not isinstance(wire["dependencies"], list)):
                raise AMKLError("formal extract falls outside proposal evidence")
            proof = Proof(wire["name"], wire["statement"], wire["proof"])
            proof.core(environment, wire["dependencies"])
        except AMKLError as error:
            if rejected is None:
                raise
            rejected.append({"role": role, "reason": str(error), "sha256": identity(wire)})
            continue
        material.append({
            **wire, "version": 1, "run_id": state["run_id"], "cycle_id": state["cycle_id"],
            "role": role, "base_hash": state["base_hash"], "root": root,
            "environment": environment, "task_hash": state["children"][role]["task_hash"],
        })
    return material


def scope_decisions(proposal: Mapping[str, Any], *, root: str | Path) -> dict[str, bool]:
    if "scope_reviews" in proposal:
        # ADR-075: the typed field is authoritative, including an empty review.
        structured = proposal["scope_reviews"]
        schema = load_requested_output_schema(root, "agent-proposal.schema.json")
        try:
            validator(schema["properties"]["scope_reviews"]).validate(structured)
        except jsonschema.ValidationError as error:
            raise AMKLError("invalid structured scope review") from error
        results = {}
        for extract, review in structured.items():
            require_hash(extract)
            if review["verdict"] != "abstain":
                results[extract] = review["verdict"] == "approve"
        return results

    results = {}
    for item in _inline(proposal, SCOPE_PREFIX):
        if set(item) != {"extract", "approved"} or type(item["approved"]) is not bool:
            raise AMKLError("invalid inline scope decision")
        require_hash(item["extract"])
        if item["extract"] in results:
            raise AMKLError("duplicate scope decision")
        results[item["extract"]] = item["approved"]
    return results


def no_review_proposal(role: str, cycle_id: int, base_hash: str, prompt_version: str,
                       claims: Sequence[str] = ()) -> dict[str, Any]:
    """The only outcome recorded for a scope reviewer with nothing eligible to review.

    W22 owns the canonical request for independent mathematical verification. The
    request is kept for the cycle's claims; it adds an obligation and approves nothing.
    """
    request = list(claims) if role == "W22" else []
    document = {
        "schema_version": "1.1.0", "role_id": role, "cycle_id": cycle_id, "base_hash": base_hash,
        "prompt_version": prompt_version, "scope": ["amkl:no-review"],
        "evidence_locators": ["amkl:no-eligible-extract"],
        "patch_or_operations": {"kind": "no_op", "justification": (
            "No eligible formal extract in this cycle; no inference ran and nothing was approved.")},
        "affected_claims": request, "dependencies": [],
        "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
        "confidence": 0, "requested_validations": ["correctness_math"] if request else [],
    }
    return {**document, "proposal_id": "noop-" + identity(document)[:48]}


def make_review(extract: Mapping[str, Any], approved: bool) -> dict[str, Any]:
    proof = Proof(extract["name"], extract["statement"], extract["proof"])
    core = proof.core(extract["environment"], extract["dependencies"])
    return {"version": 1, "extract": identity(extract), "lemma": identity(core),
            "claim": extract["claim"], "approved": approved}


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
    inline = any(identity(item) == extract_hash
                 for item in producer_extracts(proposal, state, base_root, environment, []))
    if (extract["claim"] not in proposal["affected_claims"]
            or extract["locator"] not in proposal["evidence_locators"]
            or not (inline or f"amkl:extract:{extract_hash}" in proposal["evidence_locators"])):
        raise AMKLError("formal extract is outside the proposal evidence")

    scope, reviewer_ids, task_hashes = {}, [], []
    for reviewer in ("W21", "W22"):
        item, digest = _receipt(orchestrator, state, reviewer)
        matches = (("scope_reviews" not in item and review_locator in item["evidence_locators"])
                   or scope_decisions(item, root=orchestrator.root).get(extract_hash) is review["approved"])
        if not matches or extract["claim"] not in item["affected_claims"]:
            raise AMKLError("AMKL scope review does not cover the extract")
        scope[reviewer] = digest
        reviewer_ids.append(item["proposal_id"])
        task_hashes.append(state["children"][reviewer]["task_hash"])
    packet, scope["S20"] = _receipt(orchestrator, state, "S20")
    status = "approved" if review["approved"] else "changes_requested"
    if (packet["status"] != "complete" or not set(reviewer_ids) <= set(packet["proposal_ids"])
            or not set(task_hashes) <= set(packet["specialist_task_ids"])
            or not (review_locator in packet["evidence_locators"] or any(
                   item["proposal_id"] == proposal["proposal_id"]
                   and item["cycle_id"] == cycle_id and item["base_hash"] == state["base_hash"]
                   and item["status"] == status and review_locator in item["evidence_locators"]
                   for item in packet["dependency_reviews"]))):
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
