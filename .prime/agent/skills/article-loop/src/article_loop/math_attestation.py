"""Attested independent mathematical evidence for the M7 ``correctness_math`` gate.

The gate never trusts a free-text summary for an attested approval.  Version
1.1.0 evidence names one of four verifier kinds and the gate recomputes every
binding it can check locally:

* ``lean_kernel`` binds the claim to a formalization registered before the run
  and to Lean receipts that elaborated that statement and certified a
  declaration of the same elaborated type.  A certified intermediate lemma has a
  different type and cannot approve the claim.
* ``human_review`` names a reviewer registered in the attempt policy and the
  exact challenger content hash that was reviewed.
* ``symbolic_engine`` and ``recalculation_program`` name a registered program
  whose bytes are hashed again by the gate.

No kind represents a language-model judgment.  Identities of routed models,
targets, providers and roles are refused as verifiers in every mode.
"""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, Mapping

from .synthesis import IntegrityError, SynthesisError, _contained, _regular

POLICY_PATH = "config/math-evidence-policy.json"
LEAN_VERIFIER_ID = "amkl-lean-kernel"
METHOD_KINDS = {
    "formal": {"lean_kernel"},
    "manual-proof-check": {"human_review"},
    "symbolic": {"symbolic_engine"},
    "independent-recalculation": {"recalculation_program"},
}
_ROLE = re.compile(r"(?:M00|S[1-5]0|W[1-5][1-3])\Z")
_HUMAN = re.compile(r"human:[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")
_PROGRAM = re.compile(r"program:[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_MAX_POLICY_BYTES = 262_144


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def digest(value: Any) -> str:
    return sha256(canonical(value)).hexdigest()


def text_digest(text: str) -> str:
    return sha256(text.strip().encode("utf-8")).hexdigest()


def _sha(value: Any) -> bool:
    return isinstance(value, str) and _SHA.fullmatch(value) is not None


def validate_policy(policy: Any) -> dict[str, Any]:
    """Validate the closed attempt policy; it never grants model approval."""
    if not isinstance(policy, Mapping) or set(policy) != {
            "version", "mode", "environment_sha256", "formalizations", "human_reviewers", "programs"}:
        raise IntegrityError("mathematical evidence policy fields are invalid")
    if policy["version"] != 1 or policy["mode"] not in {"attested", "legacy"}:
        raise IntegrityError("mathematical evidence policy version or mode is invalid")
    if policy["environment_sha256"] is not None and not _sha(policy["environment_sha256"]):
        raise IntegrityError("mathematical evidence policy environment is invalid")
    formalizations = policy["formalizations"]
    if not isinstance(formalizations, list) or len(formalizations) > 64:
        raise IntegrityError("claim formalizations are invalid")
    seen = set()
    for item in formalizations:
        if (not isinstance(item, Mapping)
                or set(item) != {"claim_text", "claim_type", "statement", "fidelity_reviewer"}
                or not all(isinstance(item[key], str) and item[key].strip()
                           for key in ("claim_text", "claim_type", "statement"))
                or len(item["statement"].encode("utf-8")) > 16_384
                or not isinstance(item["fidelity_reviewer"], str)
                or not _HUMAN.fullmatch(item["fidelity_reviewer"])):
            raise IntegrityError("claim formalization is invalid")
        key = (text_digest(item["claim_text"]), item["claim_type"])
        if key in seen:
            raise IntegrityError("a claim has more than one registered formalization")
        seen.add(key)
    if formalizations and policy["environment_sha256"] is None:
        raise IntegrityError("formalizations require a pinned Lean environment")
    reviewers = policy["human_reviewers"]
    if (not isinstance(reviewers, list) or len(reviewers) > 64 or len(set(reviewers)) != len(reviewers)
            or any(not isinstance(item, str) or not _HUMAN.fullmatch(item) for item in reviewers)):
        raise IntegrityError("registered human reviewers are invalid")
    programs = policy["programs"]
    if not isinstance(programs, list) or len(programs) > 32:
        raise IntegrityError("registered verification programs are invalid")
    names = set()
    for item in programs:
        if (not isinstance(item, Mapping) or set(item) != {"program_id", "kind", "locator", "sha256"}
                or not isinstance(item["program_id"], str) or not _PROGRAM.fullmatch(item["program_id"])
                or item["kind"] not in {"symbolic_engine", "recalculation_program"}
                or not isinstance(item["locator"], str) or not item["locator"].startswith("config/verifiers/")
                or not _sha(item["sha256"]) or item["program_id"] in names):
            raise IntegrityError("registered verification program is invalid")
        names.add(item["program_id"])
    return dict(policy)


def load_policy(root: Path) -> dict[str, Any] | None:
    try:
        path = _contained(Path(root), POLICY_PATH)
    except SynthesisError as exc:
        raise IntegrityError("mathematical evidence policy path is unsafe") from exc
    if not path.exists() and not path.is_symlink():
        return None
    try:
        info = _regular(path)
    except SynthesisError as exc:
        raise IntegrityError("mathematical evidence policy is not a regular file") from exc
    if info.st_size > _MAX_POLICY_BYTES:
        raise IntegrityError("mathematical evidence policy exceeds its limit")
    try:
        value = json.loads(path.read_bytes())
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise IntegrityError("mathematical evidence policy is unreadable") from exc
    return validate_policy(value)


def write_policy(root: Path, policy: Mapping[str, Any]) -> str:
    """Write the attempt policy before any run; existing bytes are never replaced."""
    value = validate_policy(dict(policy))
    path = _contained(Path(root), POLICY_PATH)
    data = canonical(value)
    if path.exists() or path.is_symlink():
        if path.is_symlink() or path.read_bytes() != data:
            raise IntegrityError("a different mathematical evidence policy is already frozen")
        return digest(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name("." + path.name + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)
    return digest(value)


def model_identities(root: Path, run_id: str) -> set[str]:
    """Identities used by routed inference in the run, plus every role identifier."""
    values: set[str] = set()
    directory = Path(root) / "state/inference" / run_id / "receipts"
    if directory.is_dir() and not directory.is_symlink():
        for path in sorted(directory.glob("*.json")):
            try:
                _regular(path)
                receipt = json.loads(path.read_bytes())
            except (SynthesisError, OSError, UnicodeError, json.JSONDecodeError) as exc:
                raise IntegrityError("inference receipt is unreadable during verifier separation") from exc
            if isinstance(receipt, Mapping):
                for key in ("model", "target_id", "provider", "actor_id"):
                    if isinstance(receipt.get(key), str) and receipt[key]:
                        values.add(receipt[key].lower())
    return values


def require_independent_verifier(root: Path, run_id: str, verifier_id: str) -> None:
    lowered = str(verifier_id).lower()
    if (not isinstance(verifier_id, str) or _ROLE.fullmatch(verifier_id) or lowered.startswith(("llm", "model:"))
            or lowered in model_identities(root, run_id)):
        raise IntegrityError("a producer role or routed model cannot approve mathematical correctness")


def _formalization(policy: Mapping[str, Any], claim: Mapping[str, Any]) -> tuple[int, Mapping[str, Any]] | None:
    key = (text_digest(str(claim.get("text", ""))), claim.get("type"))
    for index, item in enumerate(policy["formalizations"]):
        if (text_digest(item["claim_text"]), item["claim_type"]) == key:
            return index, item
    return None


def _inspection_input(statements: list[str]) -> str:
    from .amkl.verification import LeanVerifier, identity

    return identity([LeanVerifier._command("amkl_inspect", f"AMKL.Inspect{index}", statement)
                     for index, statement in enumerate(statements)])


def verify_attested(root: Path, manifest: Mapping[str, Any], evidence: Mapping[str, Any],
                    verification: Mapping[str, Any], claims: Mapping[str, Mapping[str, Any]],
                    policy: Mapping[str, Any] | None) -> None:
    """Recompute every local binding of version 1.1.0 evidence or raise."""
    if policy is None:
        raise IntegrityError("attested evidence requires the attempt evidence policy")
    if evidence.get("policy_sha256") != digest(policy):
        raise IntegrityError("attested evidence names a different evidence policy")
    attestation = evidence["attestation"]
    if attestation["kind"] not in METHOD_KINDS[evidence["method"]]:
        raise IntegrityError("attested evidence method and verifier kind differ")
    claim = claims.get(evidence["claim_id"])
    if (claim is None or text_digest(str(claim.get("text", ""))) != evidence["claim_binding"]["text_sha256"]
            or claim.get("type") != evidence["claim_binding"]["type"]):
        raise IntegrityError("attested evidence is bound to a different claim")
    kind = attestation["kind"]
    if kind == "lean_kernel":
        _verify_lean(root, manifest, evidence, verification, claim, policy)
    elif kind == "human_review":
        if (attestation["reviewer_id"] not in policy["human_reviewers"]
                or verification.get("verifier_id") != attestation["reviewer_id"]
                or attestation["reviewed_content_hash"] != manifest.get("content_hash")):
            raise IntegrityError("human review is unregistered or bound to other bytes")
    else:
        registered = {item["program_id"]: item for item in policy["programs"]}
        program = registered.get(attestation["program_id"])
        if (program is None or program["kind"] != kind or program["sha256"] != attestation["program_sha256"]
                or verification.get("verifier_id") != attestation["program_id"]):
            raise IntegrityError("verification program is not registered")
        try:
            path = _contained(Path(root), program["locator"], True)
            _regular(path)
            observed = sha256(path.read_bytes()).hexdigest()
        except (SynthesisError, OSError) as exc:
            raise IntegrityError("registered verification program is unavailable") from exc
        if observed != program["sha256"]:
            raise IntegrityError("registered verification program bytes changed")


def _verify_lean(root: Path, manifest: Mapping[str, Any], evidence: Mapping[str, Any],
                 verification: Mapping[str, Any], claim: Mapping[str, Any],
                 policy: Mapping[str, Any]) -> None:
    from .amkl.formal_receipts import read_receipt
    from .amkl.operational import RunSettings
    from .amkl.verification import AMKLError

    attestation = evidence["attestation"]
    found = _formalization(policy, claim)
    environment = policy["environment_sha256"]
    if found is None or found[0] != attestation["formalization_index"]:
        raise IntegrityError("claim has no registered formalization")
    _, registered = found
    statements = attestation["inspection_statements"]
    index = attestation["inspection_index"]
    if (attestation["statement_sha256"] != text_digest(registered["statement"])
            or index >= len(statements) or statements[index] != registered["statement"]
            or attestation["environment_sha256"] != environment
            or verification.get("verifier_id") != LEAN_VERIFIER_ID
            or verification.get("verifier_version") != environment):
        raise IntegrityError("Lean attestation differs from the registered formalization")
    settings = RunSettings.from_project(Path(root))
    if settings is None or settings.environment != environment:
        raise IntegrityError("Lean attestation requires the authorized AMKL environment")
    run, cycle = manifest["run_id"], manifest["cycle_id"]
    try:
        inspection = read_receipt(Path(root), run, attestation["inspection_receipt_id"])
        proof = read_receipt(Path(root), run, attestation["proof_receipt_id"])
    except (AMKLError, OSError, ValueError) as exc:
        raise IntegrityError("Lean receipt for the attestation is absent or altered") from exc
    for receipt, purpose in ((inspection, "inspect"), (proof, "verify")):
        request = receipt["request"]
        if (receipt["outcome"] != "verified" or request["purpose"] != purpose
                or request["environment"] != environment or request["policy"] != settings.fingerprint
                or receipt["cycle_id"] > cycle):
            raise IntegrityError("Lean receipt does not certify within the authorized environment")
    if (inspection["request"]["input_sha256"] != _inspection_input(statements)
            or inspection["results"][index]["type_sha256"] != attestation["type_sha256"]):
        raise IntegrityError("registered statement has no elaborated type evidence")
    certified = [item for item in proof["results"] if item["name"] == attestation["proof_declaration"]]
    if len(certified) != 1 or certified[0]["type_sha256"] != attestation["type_sha256"]:
        raise IntegrityError("Lean certificate proves a different proposition than the claim")


def attest_formal_claims(candidate: str | Path, *, summary: str | None = None) -> list[dict[str, Any]]:
    """Record Lean-kernel evidence for each W22 claim whose registered target is certified.

    The function reuses the M13 publication audit to find target certificates.
    Requests without a certified registered formalization receive no evidence,
    so the hard gate stays closed for them.
    """
    from .amkl.formal_receipts import read_receipt
    from .amkl.operational import RunSettings, cycle_binding, verify_publication
    from .amkl.verification import LeanVerifier, identity
    from .blackboard import Blackboard
    from .budget import BudgetLedger
    from .gates import _manifest, _math_requests, _proposals, _synthesis, record_math_verification
    from .store import DurableStore

    candidate = Path(candidate).resolve()
    root = candidate.parents[2]
    policy = load_policy(root)
    if policy is None or policy["mode"] != "attested" or not policy["formalizations"]:
        raise IntegrityError("formal attestation requires an attested policy with formalizations")
    settings = RunSettings.from_project(root)
    if settings is None or settings.environment != policy["environment_sha256"]:
        raise IntegrityError("formal attestation requires the authorized AMKL environment")
    manifest = _manifest(root, candidate)
    synthesis = _synthesis(root, manifest)
    proposals = _proposals(root, manifest, synthesis)
    requests = _math_requests(proposals)
    run, cycle = manifest["run_id"], manifest["cycle_id"]
    events = DurableStore(root, read_only=True).read_events(run)

    def payload(state: str) -> Mapping[str, Any]:
        matched = [event for event in events if event["state_to"] == state and event["cycle_id"] == cycle]
        if len(matched) != 1:
            raise IntegrityError(f"formal attestation requires one {state} transition")
        return matched[0]["payload"]

    ledger = BudgetLedger.from_project(root, run, read_only=True)
    reservations = ledger._state_locked(ledger.read_events())["reservations"]
    items = [item for item in reservations.values() if item.get("operation_kind") == "lean"]
    _, targets = verify_publication(
        root, run, cycle, plan_sha256=payload("CYCLE_PLANNED")["amkl_plan_sha256"],
        publication_sha256=payload("SYNTHESIS_READY")["amkl_publication_sha256"], formal_items=items)
    plan = cycle_binding(root, run, cycle)
    statements = [target["statement"] for target in plan["targets"]]
    commands = identity([LeanVerifier._command("amkl_inspect", f"AMKL.Inspect{i}", statement)
                         for i, statement in enumerate(statements)])
    inspections = [read_receipt(root, run, item["receipt_id"]) for item in items
                   if item["status"] == "RECONCILED" and item["cycle_id"] == cycle]
    inspections = [receipt for receipt in inspections if receipt["outcome"] == "verified"
                   and receipt["request"]["purpose"] == "inspect"
                   and receipt["request"]["input_sha256"] == commands]
    claims = Blackboard(root).claims(run)
    recorded = []
    for proposal_id, claim_id in sorted(requests):
        claim = claims.get(claim_id)
        found = _formalization(policy, claim) if claim else None
        if found is None or len(inspections) != 1:
            continue
        position, registered = found
        for index, target in enumerate(targets or ()):
            if (target["claim"] != claim_id or target["statement"] != registered["statement"]
                    or not target["certificates"]):
                continue
            certificate = target["certificates"][0]
            proof = read_receipt(root, run, certificate["lean"])
            declaration = next(item["name"] for item in proof["results"]
                               if item["type_sha256"] == target["type_sha256"])
            recorded.append(record_math_verification(
                candidate, claim_id=claim_id, proposal_id=proposal_id,
                verifier_id=LEAN_VERIFIER_ID, verifier_version=policy["environment_sha256"],
                method="formal",
                summary=summary or "Lean kernel certified the registered formalization of the claim.",
                attestation={
                    "kind": "lean_kernel", "formalization_index": position,
                    "statement_sha256": text_digest(registered["statement"]),
                    "environment_sha256": policy["environment_sha256"],
                    "type_sha256": target["type_sha256"],
                    "inspection_receipt_id": inspections[0]["receipt_id"],
                    "inspection_statements": statements, "inspection_index": index,
                    "proof_receipt_id": certificate["lean"], "proof_declaration": declaration,
                }))
            break
    return recorded
