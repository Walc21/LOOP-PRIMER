"""Bind scientific claims to a champion promoted by the M10 finalizer.

A claim identifier includes the hash of the champion it was extracted from.
After a legitimate ``PROMOTE`` every claim of the previous champion is stale.
This module derives the next claim set only from durable evidence:

* the champion pointer and the bytes of the promoted version;
* the M10 finalization receipt of the preceding cycle;
* the challenger manifest, its frozen synthesis and its verified M7 report.

A claim untouched by the promoted proposals is ``carried``.  A claim that the
promoted challenger affected is ``revalidated`` only when the M7
``correctness_math`` gate approved it for those exact bytes.  Any other
affected claim, a claim declared obsolete, and every claim depending on one of
them is ``blocked``; it receives no new identifier and cannot be reused.

The immutable record is written after the idempotent claim appends, so an
interrupted revalidation can be repeated and resolves to the same bytes.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping

from .blackboard import Blackboard
from .state_machine import State
from .store import DurableStore, IntegrityError
from .synthesis import _contained, _regular

_LIMIT = 1_048_576


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def _identity(value: Any) -> str:
    from hashlib import sha256

    return sha256(_canonical(value)).hexdigest()


def _read(path: Path) -> dict[str, Any]:
    _regular(path)
    data = path.read_bytes()
    if len(data) > _LIMIT:
        raise IntegrityError("claim revalidation input exceeds its limit")
    value = json.loads(data)
    if not isinstance(value, dict):
        raise IntegrityError("claim revalidation input is not an object")
    return value


def record_path(root: Path, run_id: str, cycle_id: int) -> Path:
    if type(cycle_id) is not int or cycle_id < 1:
        raise IntegrityError("claim revalidation applies to a later cycle")
    Blackboard(root)._run_id(run_id)
    return _contained(Path(root), f"state/claims/{run_id}/revalidation-c{cycle_id:04d}.json")


def _finalization(root: Path, run_id: str, cycle_id: int) -> dict[str, Any] | None:
    from .finalization import FinalizationError, TransactionalFinalizer

    try:
        return TransactionalFinalizer(root)._read_receipt(run_id, cycle_id - 1)
    except FinalizationError as exc:
        raise IntegrityError("finalization receipt of the preceding cycle is invalid") from exc


def _champion_at(root: Path, run_id: str, cycle_id: int, *, live: bool) -> tuple[str, str]:
    """The champion entering ``cycle_id``: the live pointer, or the version M10 published."""
    from .amkl.operational import _champion
    from .synthesis import tree_hash

    receipt = _finalization(root, run_id, cycle_id)
    if live or receipt is None or receipt["action"] != "PROMOTE":
        return _champion(root, run=run_id)
    directory = _contained(root, receipt["destination"], True)
    manifest = _read(directory / "manifest.json")
    name = directory.name
    if (manifest.get("candidate_id") != name or manifest.get("run_id") != run_id
            or manifest.get("content_hash") != receipt["content_hash_after"]
            or tree_hash(directory, exclude={"manifest.json"}) != receipt["content_hash_after"]):
        raise IntegrityError("historical promoted champion bytes differ from the M10 receipt")
    return name, receipt["content_hash_after"]


def _promotion(root: Path, run_id: str, cycle_id: int, champion: str, content_hash: str,
               *, live: bool) -> dict[str, Any]:
    from .gates import _math_approvals, _manifest, _proposals, _synthesis, verify_gate_report

    receipt = _finalization(root, run_id, cycle_id)
    pointer = _read(_contained(root, "versions/champion/current.json", True)) if live else None
    if (receipt is None or receipt["action"] != "PROMOTE"
            or receipt["destination"] != f"versions/champion/{champion}"
            or receipt["content_hash_after"] != content_hash
            or pointer is not None and (
                receipt["candidate_id"] != pointer.get("source_candidate_id")
                or receipt["decision_id"] != pointer.get("decision_id")
                or pointer.get("candidate_id") != champion or pointer.get("content_hash") != content_hash)):
        raise IntegrityError("the current champion was not promoted by the preceding M10 cycle")
    candidate = _contained(root, f"versions/challengers/{receipt['candidate_id']}", True)
    manifest = _manifest(root, candidate)
    if (manifest["run_id"] != run_id or manifest["cycle_id"] != cycle_id - 1
            or manifest["content_hash"] != content_hash):
        raise IntegrityError("promoted challenger differs from the champion")
    events = DurableStore(root, read_only=True).read_events(run_id)
    passed = [event for event in events if event["state_to"] == State.GATES_PASSED.value
              and event["cycle_id"] == cycle_id - 1]
    if len(passed) != 1 or passed[0]["payload"]["candidate_id"] != manifest["candidate_id"]:
        raise IntegrityError("promoted challenger has no unique M7 pass")
    report = verify_gate_report(root, passed[0]["payload"]["report_locator"])
    if report["overall_pass"] is not True or report["correctness_math_pass"] is not True:
        raise IntegrityError("promoted challenger did not pass every M7 gate")
    synthesis = _synthesis(root, manifest)
    proposals = _proposals(root, manifest, synthesis)
    approved = set()
    try:
        locators = _math_approvals(root, manifest, synthesis, proposals)
    except IntegrityError:
        # The report was verified above; a request-free synthesis approves nothing.
        locators = []
    for locator in locators:
        if locator.startswith("state/math-verifications/"):
            approved.add(_read(_contained(root, locator, True))["claim_id"])
    affected = {claim for proposal in proposals.values() for claim in proposal.get("affected_claims", [])}
    return {
        "finalization_receipt_id": receipt["receipt_id"], "decision_id": receipt["decision_id"],
        "challenger_id": manifest["candidate_id"], "previous_hash": manifest["base_hash"],
        "gate_report_hash": report["report_hash"], "affected": sorted(affected),
        "approved": sorted(approved), "obsolete": sorted(synthesis["decision"].get("obsolete_claims", [])),
    }


def _plan(root: Path, run_id: str, cycle_id: int, *, live: bool) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    champion, content_hash = _champion_at(root, run_id, cycle_id, live=live)
    claims = Blackboard(root).claims(run_id)
    retired = set()
    for earlier in range(1, cycle_id):
        path = record_path(root, run_id, earlier)
        if path.exists() or path.is_symlink():
            retired.update(_read(path)["claims"])
    stale = {key: value for key, value in claims.items()
             if value["source_hash"] != content_hash and key not in retired}
    current = sorted(key for key, value in claims.items() if value["source_hash"] == content_hash)
    if not stale:
        return {"version": 1, "run": run_id, "cycle": cycle_id, "status": "current",
                "champion": {"candidate_id": champion, "content_hash": content_hash},
                "current": current}, []
    evidence = _promotion(root, run_id, cycle_id, champion, content_hash, live=live)
    if not live:
        # Claims bound to later champions belong to later revalidations.
        stale = {key: value for key, value in stale.items()
                 if value["source_hash"] == evidence["previous_hash"]}
    if any(value["source_hash"] != evidence["previous_hash"] for value in stale.values()):
        raise IntegrityError("stale claims do not belong to the champion replaced by the promotion")
    status: dict[str, dict[str, Any]] = {}
    for key, value in stale.items():
        if key in evidence["obsolete"]:
            status[key] = {"status": "blocked", "reason": "obsolete"}
        elif key in evidence["affected"] and key not in evidence["approved"]:
            status[key] = {"status": "blocked", "reason": "changed_without_m7_approval"}
        elif key in evidence["affected"]:
            status[key] = {"status": "revalidated", "reason": "m7_correctness_approved"}
        else:
            status[key] = {"status": "carried", "reason": "not_affected"}
    changed = True
    while changed:
        changed = False
        for key, value in stale.items():
            if status[key]["status"] == "blocked":
                continue
            dependencies = value.get("dependencies", [])
            if any(dependency not in stale or status[dependency]["status"] == "blocked"
                   for dependency in dependencies):
                status[key] = {"status": "blocked", "reason": "dependency_blocked_or_unknown"}
                changed = True
    renamed = {}
    records = []
    for key in sorted(stale):
        if status[key]["status"] == "blocked":
            continue
        value = {field: item for field, item in stale[key].items() if field != "claim_id"}
        value.update(source_hash=content_hash, last_validated_cycle=cycle_id, supersedes=key)
        renamed[key] = value
    from .blackboard import stable_claim_id

    identifiers = {key: stable_claim_id(text=value["text"], claim_type=value["type"],
                                        location=value["location"], source_hash=content_hash)
                   for key, value in renamed.items()}
    for key, value in renamed.items():
        value["dependencies"] = [identifiers[dependency] for dependency in value.get("dependencies", [])]
        records.append(value)
        status[key]["new_claim_id"] = identifiers[key]
    for key in status:
        status[key].setdefault("new_claim_id", None)
    document = {
        "version": 1, "run": run_id, "cycle": cycle_id, "status": "revalidated",
        "champion": {"candidate_id": champion, "content_hash": content_hash},
        **{field: evidence[field] for field in (
            "finalization_receipt_id", "decision_id", "challenger_id", "previous_hash",
            "gate_report_hash")},
        "claims": status,
    }
    return document, records


def revalidate_claims(root: str | Path, run_id: str, cycle_id: int) -> dict[str, Any]:
    """Revalidate claims before planning ``cycle_id``; repeatable after interruption."""
    root = Path(root).resolve()
    snapshot = DurableStore(root, read_only=True).snapshot(run_id)
    path = record_path(root, run_id, cycle_id)
    if not (snapshot["state"] == State.CYCLE_COMPLETE.value and snapshot["cycle_id"] == cycle_id - 1
            or snapshot["cycle_id"] == cycle_id and (path.exists() or path.is_symlink())):
        raise IntegrityError("claim revalidation requires the completed preceding cycle")
    live = not path.exists() and not path.is_symlink()
    document, records = _plan(root, run_id, cycle_id, live=live)
    if document["status"] == "current":
        return document
    board = Blackboard(root)
    for record in records:
        board.append(run_id, "claims", record)
    document["sha256"] = _identity(document)
    data = _canonical(document)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or path.read_bytes() != data:
            raise IntegrityError("immutable claim revalidation record differs from the evidence")
        return document
    durable = DurableStore(root, read_only=True)
    for directory in (path.parent.parent, path.parent):
        try:
            directory.mkdir(mode=0o700)
        except FileExistsError:
            if directory.is_symlink() or not directory.is_dir():
                raise IntegrityError("claim revalidation directory is unsafe")
        else:
            durable._fsync_directory(directory.parent)
    durable._atomic_bytes(path, data)
    os.chmod(path, 0o444)
    return document


def read_revalidation(root: str | Path, run_id: str, cycle_id: int) -> dict[str, Any] | None:
    """Re-derive a stored record from the evidence; ``None`` when no record exists."""
    root = Path(root).resolve()
    path = record_path(root, run_id, cycle_id)
    if not path.exists() and not path.is_symlink():
        return None
    stored = _read(path)
    expected, records = _plan(root, run_id, cycle_id, live=False)
    expected["sha256"] = _identity(expected)
    if expected["status"] == "current" or path.read_bytes() != _canonical(expected):
        raise IntegrityError("claim revalidation record differs from the durable evidence")
    claims = Blackboard(root).claims(run_id)
    for record in records:
        identifier = stored["claims"][record["supersedes"]]["new_claim_id"]
        if claims.get(identifier, {}).get("supersedes") != record["supersedes"]:
            raise IntegrityError("revalidated claim lineage differs from the record")
    return stored


def require_claims(record: Mapping[str, Any], claim_ids: list[str]) -> dict[str, str]:
    """Map previous claim identifiers to reusable ones or refuse a blocked claim."""
    if record.get("status") == "current":
        return {claim: claim for claim in claim_ids}
    mapping = {}
    for claim in claim_ids:
        entry = record["claims"].get(claim)
        if entry is None or entry["status"] == "blocked" or not entry.get("new_claim_id"):
            raise IntegrityError(f"claim {claim} cannot be reused after the promotion")
        mapping[claim] = entry["new_claim_id"]
    return mapping
