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
  and carry a signed, candidate-specific execution receipt.

No kind represents a language-model judgment.  Identities of routed models,
targets, providers and roles are refused as verifiers in every mode.
"""

from __future__ import annotations

from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from typing import Any, Mapping

from .blackboard import stable_claim_id
from .claim_source import anchor_present, reviewed_sources, valid_anchor, version_pair
from .synthesis import IntegrityError, SynthesisError, _contained, _regular

POLICY_PATH = "config/math-evidence-policy.json"
LEAN_VERIFIER_ID = "amkl-lean-kernel"
METHOD_KINDS = {
    "formal": {"lean_kernel"},
    "manual-proof-check": {"human_review"},
    "symbolic": {"symbolic_engine"},
    "independent-recalculation": {"recalculation_program"},
}
PROGRAM_METHODS = {"symbolic", "independent-recalculation"}
_ROLE = re.compile(r"(?:M00|S[1-5]0|W[1-5][1-3])\Z")
_HUMAN = re.compile(r"human:[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")
_PROGRAM = re.compile(r"program:[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_MAX_POLICY_BYTES = 262_144
_ED25519_SPKI = bytes.fromhex("302a300506032b6570032100")
_OPENSSL = "/usr/bin/openssl"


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
    if not isinstance(policy, Mapping) or set(policy) - {"certified_appendix"} != {
            "version", "mode", "environment_sha256", "formalizations", "human_reviewers", "programs"}:
        raise IntegrityError("mathematical evidence policy fields are invalid")
    from .certified_appendix import ANCHOR_VERIFIER, PAPER, statement_anchor

    appendix = policy.get("certified_appendix", False)
    if type(appendix) is not bool or (appendix and policy["mode"] != "attested"):
        raise IntegrityError("invalid certified appendix policy")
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
                or set(item) - {"source_anchor", "source_sha256"} != {
                    "claim_text", "claim_type", "statement", "fidelity_reviewer"}
                or not all(isinstance(item[key], str) and item[key].strip()
                           for key in ("claim_text", "claim_type", "statement"))
                or len(item["statement"].encode("utf-8")) > 16_384
                or not isinstance(item["fidelity_reviewer"], str)
                or (not _HUMAN.fullmatch(item["fidelity_reviewer"])
                    and not (appendix and item["fidelity_reviewer"] == ANCHOR_VERIFIER))):
            raise IntegrityError("claim formalization is invalid")
        if "source_anchor" in item or "source_sha256" in item:
            hashes = item.get("source_sha256")
            if (not valid_anchor(item.get("source_anchor")) or not isinstance(hashes, list)
                    or not 1 <= len(hashes) <= 16 or not all(_sha(value) for value in hashes)
                    or len(set(hashes)) != len(hashes)):
                raise IntegrityError("formalization source binding is invalid")
        key = (text_digest(item["claim_text"]), item["claim_type"])
        if key in seen:
            raise IntegrityError("a claim has more than one registered formalization")
        seen.add(key)
    if appendix:
        if len(formalizations) != 1:
            raise IntegrityError("appendix requires one exactly registered formalization")
        item = formalizations[0]
        anchor = item.get("source_anchor", {})
        if (len(item.get("source_sha256", ())) != 1 or anchor.get("path") != PAPER
                or item["fidelity_reviewer"] != ANCHOR_VERIFIER
                or item["claim_text"] != anchor.get("excerpt")
                or item["claim_text"] != statement_anchor(item["statement"])):
            raise IntegrityError("appendix claim must be the literal formal statement in the baseline")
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
        if (not isinstance(item, Mapping)
                or set(item) != {"program_id", "kind", "locator", "sha256", "execution_public_key"}
                or not isinstance(item["program_id"], str) or not _PROGRAM.fullmatch(item["program_id"])
                or item["kind"] not in {"symbolic_engine", "recalculation_program"}
                or not isinstance(item["locator"], str) or not item["locator"].startswith("config/verifiers/")
                or not _sha(item["sha256"]) or not _sha(item["execution_public_key"])
                or item["program_id"] in names):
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


def _audited_targets(root: Path, run: str, cycle: int):
    from .amkl.operational import verify_publication
    from .budget import BudgetLedger
    from .store import DurableStore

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
    return targets or [], items


def _checked_declarations(receipt, proposals):
    from .amkl.verification import LeanVerifier, identity

    declared = {}
    for proposal in proposals:
        for proof in proposal.get("lean_proofs", ()):
            record = {key: proof[key] for key in ("name", "statement", "proof")}
            declared.setdefault(proof["name"], []).append(record)
    names = receipt["request"]["declarations"]
    if any(len(declared.get(name, ())) != 1 for name in names):
        raise IntegrityError("verified Lean declarations have no unique admitted proof text")
    proofs = [declared[name][0] for name in names]
    commands = [LeanVerifier._command("amkl_verify", row["name"], row["statement"], row["proof"])
                for row in proofs]
    if identity(commands) != receipt["request"]["input_sha256"]:
        raise IntegrityError("Lean proof text differs from the verified input")
    return proofs


def certified_appendix_source(root, run, cycle, previous, policy, proposals, *, targets=None):
    """Reproduce the exact source for the audited, cooperative proof closure."""
    from .amkl.formal_receipts import read_receipt
    from .certified_appendix import expanded_manuscript, original_manuscript

    if cycle != 0 or any(p["patch_or_operations"]["kind"] != "no_op" for p in proposals):
        raise IntegrityError("appendix requires the first cycle and no arbitrary file operations")
    registered, = policy["formalizations"]
    source = original_manuscript(previous, registered)
    if targets is None:
        targets, _ = _audited_targets(root, run, cycle)
    by_role = {target["worker"]: target for target in targets}
    if (len(targets) != 3 or set(by_role) != {"W31", "W32", "W33"}
            or by_role["W31"]["statement"] != registered["statement"]
            or len({target["claim"] for target in targets}) != 1):
        raise IntegrityError("appendix targets differ from the registered cooperation")
    lead = by_role["W31"]["certificates"]
    if not lead or any(not by_role[worker]["certificates"] for worker in ("W32", "W33")):
        raise IntegrityError("appendix requires certified deliveries from W32, W33 and W31")
    helper_sets = [
        {certificate["lemma"] for certificate in by_role[worker]["certificates"]}
        for worker in ("W32", "W33")
    ]
    certificate = lead[0]
    dependencies = set(certificate["dependencies"])
    if len(dependencies) != 2 or any(len(dependencies & helpers) != 1 for helpers in helper_sets):
        raise IntegrityError("appendix certificate must depend on both certified helpers")
    receipt = read_receipt(root, run, certificate["lean"])
    if receipt["outcome"] != "verified" or receipt["request"]["purpose"] != "verify":
        raise IntegrityError("appendix requires a verified Lean proof receipt")
    return expanded_manuscript(source, _checked_declarations(receipt, proposals))


def _reviewed_lean_sources(root, manifest, registered, policy, targets):
    anchor = registered.get("source_anchor")
    if not policy.get("certified_appendix"):
        return reviewed_sources(root, manifest, anchor, registered["source_sha256"])
    from .certified_appendix import PAPER
    from .claim_source import version_pair
    from .gates import _proposals, _synthesis
    from .synthesis import tree_hash

    previous, candidate = version_pair(root, manifest)
    proposals = _proposals(root, manifest, _synthesis(root, manifest))
    expected = certified_appendix_source(root, manifest["run_id"], manifest["cycle_id"], previous,
                                         policy, proposals.values(), targets=targets)
    excluded = {"manifest.json", PAPER}
    return (anchor_present(candidate, anchor)
            and _contained(candidate, PAPER, True).read_bytes() == expected
            and tree_hash(previous, exclude=excluded) == tree_hash(candidate, exclude=excluded))


def blind_lean_evidence(root: Path, report_locator: str) -> tuple[str, dict[str, Any]]:
    """Recover a checked proof closure for the one certified manuscript claim."""
    from .amkl.formal_receipts import read_receipt
    from .evaluation import sanitize_text
    from .gates import _manifest, _proposals, _read_json, _synthesis, verify_gate_report

    report = verify_gate_report(root, report_locator)
    if not report["overall_pass"] or not report["correctness_math_pass"]:
        raise IntegrityError("blind proof projection requires a passing gate")
    gate = next(row for row in report["gates"] if row["gate_id"] == "correctness_math")
    candidate_id = report["candidate_id"]
    evidence_prefix = f"state/math-evidence/{candidate_id}/"
    formal = []
    for locator in gate["evidence_locators"]:
        if locator.startswith(evidence_prefix):
            evidence, _ = _read_json(_contained(root, locator, True))
            attestation = evidence.get("attestation", {})
            if attestation.get("kind") == "lean_kernel":
                formal.append(attestation)
    if len(formal) != 1:
        raise IntegrityError("blind proof projection requires one verified Lean attestation")
    receipt = read_receipt(root, report["run_id"], formal[0]["proof_receipt_id"])
    manifest = _manifest(root, _contained(root, f"versions/challengers/{candidate_id}", True))
    proposals = _proposals(root, manifest, _synthesis(root, manifest))
    proofs = _checked_declarations(receipt, proposals.values())
    if any(sanitize_text(value) != value for record in proofs for value in record.values()):
        raise IntegrityError("verified proof text includes non-neutral content")
    return report["candidate_content_hash"], {
        "declarations": proofs,
        "certificate": {
            "verifier": "Lean kernel",
            "outcome": receipt["outcome"],
            "receipt_sha256": receipt["sha256"],
            "input_sha256": receipt["request"]["input_sha256"],
            "environment_sha256": receipt["request"]["environment"],
            "results": receipt["results"],
        },
    }


def program_execution_input(evidence: Mapping[str, Any], payload: str) -> bytes:
    """Canonical input bytes supplied to the external executor, including the W22 binding."""
    binding = {key: evidence[key] for key in (
        "run_id", "cycle_id", "base_hash", "candidate_id", "candidate_content_hash",
        "claim_id", "claim_binding", "proposal_id", "request_receipt_sha256", "policy_sha256",
    )}
    return canonical({"binding": binding, "payload": payload})


def program_execution_message(attestation: Mapping[str, Any], verifier_version: str) -> bytes:
    """Domain-separated Ed25519 message for the independently executed program."""
    fields = {key: attestation[key] for key in (
        "kind", "program_id", "program_sha256", "input_sha256", "output_sha256", "exit_code",
    )}
    return canonical({"protocol": "amkl-m7-program-execution-v1",
                      "verifier_version": verifier_version, **fields})


def _verify_program(root: Path, evidence: Mapping[str, Any], verification: Mapping[str, Any],
                    policy: Mapping[str, Any]) -> None:
    attestation = evidence["attestation"]
    registered = {item["program_id"]: item for item in policy["programs"]}
    program = registered.get(attestation["program_id"])
    if (program is None or program["kind"] != attestation["kind"]
            or program["sha256"] != attestation["program_sha256"]
            or verification.get("verifier_id") != attestation["program_id"]):
        raise IntegrityError("verification program is not registered")
    output = attestation["output"]
    if (attestation["exit_code"] != 0 or output["valid"] is not True
            or not attestation["input"].strip() or not output["result"].strip()):
        raise IntegrityError("verification program did not return a successful mathematical result")
    program_input = program_execution_input(evidence, attestation["input"])
    if (sha256(program_input).hexdigest() != attestation["input_sha256"]
            or digest(output) != attestation["output_sha256"]):
        raise IntegrityError("program execution input/output differs from its receipt")
    try:
        path = _contained(root, program["locator"], True)
        _regular(path)
        with path.open("rb") as stream:
            observed = file_digest(stream, "sha256").hexdigest()
    except (SynthesisError, OSError) as exc:
        raise IntegrityError("registered verification program is unavailable") from exc
    if observed != program["sha256"]:
        raise IntegrityError("registered verification program bytes changed")
    try:
        with TemporaryDirectory(prefix="amkl-program-signature-") as directory:
            public, message, signature = (Path(directory) / name for name in ("key", "message", "signature"))
            public.write_bytes(_ED25519_SPKI + bytes.fromhex(program["execution_public_key"]))
            message.write_bytes(program_execution_message(attestation, verification["verifier_version"]))
            signature.write_bytes(bytes.fromhex(attestation["signature"]))
            result = subprocess.run(
                [_OPENSSL, "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", str(public),
                 "-rawin", "-in", str(message), "-sigfile", str(signature)],
                env={}, stdin=subprocess.DEVNULL, capture_output=True, timeout=5, check=False,
            )
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        raise IntegrityError("program execution signature verification is unavailable") from exc
    if result.returncode != 0:
        raise IntegrityError("program execution receipt lacks a valid independent signature")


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
            or claim.get("type") != evidence["claim_binding"]["type"]
            or claim.get("source_hash") != manifest["base_hash"]
            or stable_claim_id(text=claim["text"], claim_type=claim["type"], location=claim["location"],
                               source_hash=claim["source_hash"]) != evidence["claim_id"]):
        raise IntegrityError("attested evidence is bound to a different claim")
    kind = attestation["kind"]
    if kind == "lean_kernel":
        _verify_lean(root, manifest, evidence, verification, claim, policy)
    elif kind == "human_review":
        if (attestation["reviewer_id"] not in policy["human_reviewers"]
                or verification.get("verifier_id") != attestation["reviewer_id"]
                or attestation["reviewed_content_hash"] != manifest.get("content_hash")):
            raise IntegrityError("human review is unregistered or bound to other bytes")
        if "continuity" in attestation:
            previous, candidate = version_pair(root, manifest)
            base_anchor = claim["location"].get("source_anchor")
            candidate_anchor = attestation["continuity"]["candidate_anchor"]
            if not (anchor_present(previous, base_anchor) and anchor_present(candidate, candidate_anchor)):
                raise IntegrityError("human continuity review has no matching source anchors")
    else:
        _verify_program(root, evidence, verification, policy)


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
    anchor = claim["location"].get("source_anchor")
    if anchor is None or registered.get("source_anchor") != anchor:
        raise IntegrityError("Lean formalization lacks a matching source anchor")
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
                or receipt["cycle_id"] != cycle):
            raise IntegrityError("Lean receipt does not certify within the authorized environment")
    if (index >= len(inspection["results"])
            or inspection["request"]["input_sha256"] != _inspection_input(statements)
            or inspection["results"][index]["type_sha256"] != attestation["type_sha256"]):
        raise IntegrityError("registered statement has no elaborated type evidence")
    final = proof["results"][-1]
    if (final["name"] != attestation["proof_declaration"]
            or final["type_sha256"] != attestation["type_sha256"]):
        raise IntegrityError("Lean certificate proves a different proposition than the claim")
    targets, _ = _audited_targets(root, run, cycle)
    if not _reviewed_lean_sources(root, manifest, registered, policy, targets):
        raise IntegrityError("Lean formalization lacks matching reviewed champion and challenger source")
    if (statements != [target["statement"] for target in targets]
            or targets[index]["claim"] != evidence["claim_id"]
            or not any(certificate["lean"] == proof["receipt_id"]
                       for certificate in targets[index]["certificates"])):
        raise IntegrityError("Lean receipt is not the audited certificate of the requested claim")


def attest_formal_claims(candidate: str | Path, *, summary: str | None = None) -> list[dict[str, Any]]:
    """Record Lean-kernel evidence for each W22 claim whose registered target is certified.

    The function reuses the M13 publication audit to find target certificates.
    Requests without a certified registered formalization receive no evidence,
    so the hard gate stays closed for them.
    """
    from .amkl.formal_receipts import read_receipt
    from .amkl.operational import RunSettings
    from .blackboard import Blackboard
    from .gates import _manifest, _math_requests, _proposals, _synthesis, record_math_verification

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
    targets, items = _audited_targets(root, run, cycle)
    statements = [target["statement"] for target in targets]
    commands = _inspection_input(statements)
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
        anchor = claim["location"].get("source_anchor")
        if (anchor is None or registered.get("source_anchor") != anchor
                or not _reviewed_lean_sources(root, manifest, registered, policy, targets)):
            continue
        for index, target in enumerate(targets):
            if (target["claim"] != claim_id or target["statement"] != registered["statement"]
                    or not target["certificates"]):
                continue
            certificate = target["certificates"][0]
            proof = read_receipt(root, run, certificate["lean"])
            declaration = proof["results"][-1]
            if declaration["type_sha256"] != target["type_sha256"]:
                raise IntegrityError("final Lean declaration differs from the audited target")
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
                    "proof_receipt_id": certificate["lean"], "proof_declaration": declaration["name"],
                }))
            break
    return recorded
