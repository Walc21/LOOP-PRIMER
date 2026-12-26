"""M10 deterministic decision policy.

The policy has no authority over ``versions/``.  It only revalidates published
M7--M9 evidence, derives a closed decision, publishes that immutable decision,
and records ``DIAGNOSED -> DECIDED`` in the existing durable event log.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import stat
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from .pure_cache import yaml_load
from .schema_validation import validator
from .diagnosis import DiagnosisError, load_history_series, verify_published_diagnosis
from .evaluation import DIMENSIONS
from .state_machine import State
from .store import DurableStore, StoreError
from .synthesis import _inventory, _json, _sha, _walk, tree_hash


POLICY_CONFIG = "config/decision-policy.yaml"
DECISION_SCHEMA = "decision.schema.json"
FINAL_GATE_SCHEMA = "final-gate-report.schema.json"
FINAL_REPORT_SCHEMA = "final-report.schema.json"
_ACTIONS = frozenset({
    "PROMOTE", "ARCHIVE_PARETO", "REJECT", "REFOCUS_AND_CONTINUE",
    "CONTINUE_UNCHANGED", "REQUEST_EXTRA_JUDGMENT", "PAUSE", "FINALIZE",
    "ABORT_TECHNICAL",
})
_CLASSIFICATIONS = frozenset({
    "EVOLVING", "LOCAL_PLATEAU", "GLOBAL_PLATEAU", "OSCILLATING",
    "REGRESSING", "INCONCLUSIVE", "TECHNICAL_FAILURE",
})
_FINAL_ROLE_GATES = {
    "W22": "correctness_math",
    "W51": "manifest_integrity",
    "W53": "pdf_valid",
}


class PolicyError(RuntimeError):
    """The decision cannot be derived safely from immutable evidence."""


def _canonical(value: Mapping[str, Any]) -> bytes:
    return _json(value)



def _contained(root: Path, relative: str, *, exists: bool = False) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise PolicyError("managed path is invalid")
    path = root.joinpath(*Path(relative).parts)
    try:
        path.resolve(strict=False).relative_to(root)
    except ValueError as exc:
        raise PolicyError("managed path escapes project root") from exc
    current = root
    for part in Path(relative).parts:
        current = current / part
        if current.exists() and current.is_symlink():
            raise PolicyError("managed path contains a symlink")
    if exists and not path.exists():
        raise PolicyError("managed path is missing")
    return path


def _read_canonical_json(path: Path, label: str) -> dict[str, Any]:
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
            raise PolicyError(f"{label} is not a regular file")
        raw = path.read_bytes()
        value = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyError(f"{label} is unreadable") from exc
    if not isinstance(value, dict) or raw != _canonical(value):
        raise PolicyError(f"{label} bytes are not canonical")
    return value


def _validate_schema(root: Path, schema_name: str, value: Mapping[str, Any]) -> None:
    try:
        schema = json.loads((root / "config" / "schemas" / schema_name).read_text(encoding="utf-8"))
        validator(schema).validate(value)
    except (OSError, json.JSONDecodeError, jsonschema.ValidationError) as exc:
        raise PolicyError(f"{schema_name} validation failed") from exc


def load_policy(root: str | Path) -> tuple[dict[str, Any], str]:
    """Load the exact, closed M10 table and its cryptographic identity."""
    root_path = Path(root).resolve()
    path = _contained(root_path, POLICY_CONFIG, exists=True)
    try:
        raw = path.read_bytes()
        value = yaml_load(raw)
    except (OSError, yaml.YAMLError) as exc:
        raise PolicyError("decision policy cannot be parsed") from exc
    expected_keys = {
        "schema_version", "extra_judgment_limit", "technical_retry_limit",
        "precedence", "classification_actions", "finalization_required_roles",
    }
    optional_keys = {"promotion_presentation_tolerance"}
    if (
        not isinstance(value, dict)
        or not expected_keys <= set(value)
        or not set(value) <= (expected_keys | optional_keys)
        or value.get("schema_version") != "1.0.0"
    ):
        raise PolicyError("decision policy shape is not canonical")
    for name in ("extra_judgment_limit", "technical_retry_limit"):
        number = value.get(name)
        if isinstance(number, bool) or not isinstance(number, int) or number < 0:
            raise PolicyError("decision policy limit is invalid")
    if "promotion_presentation_tolerance" in value:
        tol = value["promotion_presentation_tolerance"]
        if isinstance(tol, bool) or not isinstance(tol, (int, float)) or not math.isfinite(float(tol)) or not 0.0 <= float(tol) <= 0.35:
            raise PolicyError("decision policy promotion presentation tolerance is invalid")
    precedence = value.get("precedence")
    expected_precedence = [
        "TECHNICAL_FAILURE", "MATH_HARD_GATE_FAILED", "REGRESSING", "INCONCLUSIVE",
        "LOCAL_PLATEAU", "GLOBAL_PLATEAU", "OSCILLATING", "EVALUATED_CANDIDATE",
    ]
    if precedence != expected_precedence:
        raise PolicyError("decision policy precedence is not canonical")
    mapping = value.get("classification_actions")
    if not isinstance(mapping, dict) or set(mapping) != _CLASSIFICATIONS:
        raise PolicyError("decision policy classifications are incomplete")
    if any(action not in _ACTIONS for action in mapping.values()):
        raise PolicyError("decision policy has an unknown action")
    if mapping != {
        "TECHNICAL_FAILURE": "ABORT_TECHNICAL", "REGRESSING": "REJECT",
        "INCONCLUSIVE": "REQUEST_EXTRA_JUDGMENT", "LOCAL_PLATEAU": "REFOCUS_AND_CONTINUE",
        "GLOBAL_PLATEAU": "PAUSE", "OSCILLATING": "REFOCUS_AND_CONTINUE",
        "EVOLVING": "CONTINUE_UNCHANGED",
    }:
        raise PolicyError("decision policy action table is not canonical")
    if value.get("finalization_required_roles") != ["W22", "W51", "W53"]:
        raise PolicyError("finalization role policy is not canonical")
    return value, hashlib.sha256(raw).hexdigest()


def _candidate(root: Path, candidate_id: str, expected_hash: str) -> tuple[dict[str, Any], Path]:
    candidate_dir = _contained(root, f"versions/challengers/{candidate_id}", exists=True)
    if not candidate_dir.is_dir() or candidate_dir.is_symlink():
        raise PolicyError("challenger directory is unsafe")
    manifest = _read_canonical_json(candidate_dir / "manifest.json", "challenger manifest")
    _validate_schema(root, "candidate-manifest.schema.json", manifest)
    if (
        manifest.get("candidate_kind") != "challenger"
        or manifest.get("candidate_id") != candidate_id
        or manifest.get("content_hash") != expected_hash
        or tree_hash(candidate_dir, exclude={"manifest.json"}) != expected_hash
        or manifest.get("inventory") != _inventory(candidate_dir, {"manifest.json"})
    ):
        raise PolicyError("challenger content binding differs")
    for _, path, info in _walk(candidate_dir):
        if stat.S_IMODE(info.st_mode) & 0o222:
            raise PolicyError("challenger became writable")
        if path.is_symlink():
            raise PolicyError("challenger contains a symlink")
    return manifest, candidate_dir


def _prior_extra_judgments(root: Path, run_id: str, *, before_cycle_id: int | None = None) -> int:
    count = 0
    base = _contained(root, f"state/decisions/{run_id}")
    if base.exists():
        if not base.is_dir() or base.is_symlink():
            raise PolicyError("decision history directory is unsafe")
        for path in sorted(base.glob("c*/decision.json")):
            decision = _read_canonical_json(path, "prior decision")
            if (
                decision.get("run_id") == run_id and decision.get("action") == "REQUEST_EXTRA_JUDGMENT"
                and (before_cycle_id is None or decision.get("cycle_id") < before_cycle_id)
            ):
                count += 1
    eval_base = _contained(root, f"state/evaluations/{run_id}")
    if eval_base.exists():
        if not eval_base.is_dir() or eval_base.is_symlink():
            raise PolicyError("evaluation history directory is unsafe")
        pattern = f"c{before_cycle_id:04d}-inconclusive-r*" if before_cycle_id is not None else "c*-inconclusive-r*"
        for directory in sorted(eval_base.glob(pattern)):
            if not directory.is_dir() or directory.is_symlink():
                raise PolicyError("prior inconclusive evaluation directory is unsafe")
            count += 1
    return count


def _prior_technical_failures(root: Path, run_id: str, *, before_cycle_id: int | None = None) -> int:
    """Count immutable technical checkpoints already requested for this run."""
    base = _contained(root, f"state/decisions/{run_id}")
    if not base.exists():
        return 0
    if not base.is_dir() or base.is_symlink():
        raise PolicyError("decision history directory is unsafe")
    count = 0
    for path in sorted(base.glob("c*/decision.json")):
        decision = _read_canonical_json(path, "prior decision")
        if (
            decision.get("run_id") == run_id and decision.get("action") == "ABORT_TECHNICAL"
            and (before_cycle_id is None or decision.get("cycle_id") < before_cycle_id)
        ):
            count += 1
    return count


def _content_addressed_id(prefix: str, field: str, value: Mapping[str, Any]) -> str:
    body = dict(value)
    body.pop(field, None)
    return f"{prefix}-{_sha(_canonical(body))[:32]}"


def _artifact_bytes(root: Path, value: Mapping[str, Any], *, expected_locator: str | None = None,
                    required_prefix: str | None = None, suffix: str | None = None, label: str) -> tuple[Path, bytes]:
    locator = value.get("locator")
    expected_hash = value.get("sha256")
    if not isinstance(locator, str) or not isinstance(expected_hash, str):
        raise PolicyError(f"{label} reference is invalid")
    if expected_locator is not None and locator != expected_locator:
        raise PolicyError(f"{label} locator is not canonical")
    if required_prefix is not None and not locator.startswith(required_prefix):
        raise PolicyError(f"{label} locator is outside its managed directory")
    if suffix is not None and not locator.endswith(suffix):
        raise PolicyError(f"{label} locator has the wrong type")
    path = _contained(root, locator, exists=True)
    try:
        info = path.lstat()
    except OSError as exc:
        raise PolicyError(f"{label} is unavailable") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) & 0o222:
        raise PolicyError(f"{label} is not a regular file")
    raw = path.read_bytes()
    if _sha(raw) != expected_hash:
        raise PolicyError(f"{label} hash differs")
    return path, raw


def _verify_final_report(
    root: Path, reference: Mapping[str, Any], *, run_id: str, cycle_id: int,
    candidate_id: str, candidate_content_hash: str, gate_report_id: str,
    required_roles: list[str], manifest_hash: str, artifact_hash_key: str, artifact_hash: str,
) -> None:
    _, raw = _artifact_bytes(
        root, reference,
        required_prefix=f"reports/{run_id}/c{cycle_id:04d}/", suffix=".json",
        label="final report",
    )
    try:
        report = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise PolicyError("final report is not JSON") from exc
    if not isinstance(report, dict) or raw != _canonical(report):
        raise PolicyError("final report bytes are not canonical")
    _validate_schema(root, FINAL_REPORT_SCHEMA, report)
    if report.get("final_report_id") != _content_addressed_id("fr", "final_report_id", report):
        raise PolicyError("final report content address differs")
    if (
        report.get("run_id") != run_id or report.get("cycle_id") != cycle_id
        or report.get("candidate_id") != candidate_id
        or report.get("candidate_content_hash") != candidate_content_hash
        or report.get("gate_report_id") != gate_report_id
        or report.get("required_roles") != sorted(required_roles)
        or report.get("candidate_manifest_hash") != manifest_hash
        or report.get(artifact_hash_key) != artifact_hash
        or report.get("overall_pass") is not True
    ):
        raise PolicyError("final report binding differs")


def verify_finalization_evidence(
    root: str | Path, run_id: str, cycle_id: int, record: Any,
    required_roles: list[str], *, expected_report_ids: list[str] | None = None,
) -> list[str]:
    """Validate the complete, content-addressed local package required by FINALIZE.

    This operation is verification only: it never reruns a gate, renders a PDF,
    or creates a final report.  Missing packages are distinguishable from a
    malformed package so policy can pause for absent evidence but reject forged
    evidence closed.
    """
    if sorted(required_roles) != sorted(_FINAL_ROLE_GATES) or len(set(required_roles)) != len(required_roles):
        raise PolicyError("finalization roles are not canonical")
    root_path = Path(root).resolve()
    base = _contained(root_path, f"state/final-gates/{run_id}/c{cycle_id:04d}")
    if not base.exists() or not base.is_dir() or base.is_symlink():
        return []
    files = sorted(base.glob("*.json"))
    if not files:
        return []
    reports: list[str] = []
    observed_roles: set[str] = set()
    artifact_bindings: tuple[Mapping[str, Any], Mapping[str, Any], Mapping[str, Any]] | None = None
    gate_id_by_role = dict(_FINAL_ROLE_GATES)
    gate_results = {gate.get("gate_id"): gate for gate in record.gate_report.get("gates", []) if isinstance(gate, Mapping)}
    from .latex_source import MODE

    version = f"versions/challengers/{record.candidate_id}"
    provenance_path = _contained(root_path, f"{version}/ingestion-manifest.json")
    # M3 writes non-canonical formatting and its bytes are in the bound candidate manifest.
    latex = provenance_path.is_file() and json.loads(provenance_path.read_bytes()).get("source_mode") == MODE
    for path in sorted(base.glob("*.json")):
        if stat.S_IMODE(path.lstat().st_mode) & 0o222:
            raise PolicyError("final gate report is not immutable")
        report = _read_canonical_json(path, "final gate report")
        _validate_schema(root_path, FINAL_GATE_SCHEMA, report)
        if report.get("report_id") != _content_addressed_id("fg", "report_id", report):
            raise PolicyError("final gate report content address differs")
        if (
            report.get("run_id") != run_id or report.get("cycle_id") != cycle_id
            or report.get("candidate_id") != record.candidate_id
            or report.get("candidate_content_hash") != record.candidate_content_hash
            or report.get("gate_report_id") != record.gate_report.get("report_id")
            or report.get("overall_pass") is not True
        ):
            raise PolicyError("final gate report is invalid")
        role = report.get("role_id")
        if role not in gate_id_by_role or report.get("gate_id") != gate_id_by_role[role]:
            raise PolicyError("final gate role does not attest its required gate")
        gate = gate_results.get(report["gate_id"])
        if not isinstance(gate, Mapping) or gate.get("passed") is not True:
            raise PolicyError("required final gate is not currently passing")
        manifest_reference = report["candidate_manifest"]
        artifact_key = "source_tex" if latex else "rendered_pdf"
        reference = report.get(artifact_key)
        if reference is None:
            raise PolicyError("final evidence format differs from the source")
        final_reference = report["final_report"]
        _, manifest_raw = _artifact_bytes(
            root_path, manifest_reference,
            expected_locator=f"versions/challengers/{record.candidate_id}/manifest.json",
            label="candidate manifest",
        )
        if latex:
            _, artifact_raw = _artifact_bytes(root_path, reference,
                                              expected_locator=f"{version}/latex-source/paper.tex", label="final TeX")
        else:
            _, artifact_raw = _artifact_bytes(root_path, reference,
                                              required_prefix=f"artifacts/rendered/{run_id}/c{cycle_id:04d}/",
                                              suffix=".pdf", label="rendered PDF")
            if not artifact_raw.startswith(b"%PDF-"):
                raise PolicyError("rendered PDF is invalid")
        _verify_final_report(
            root_path, final_reference, run_id=run_id, cycle_id=cycle_id,
            candidate_id=record.candidate_id,
            candidate_content_hash=record.candidate_content_hash,
            gate_report_id=record.gate_report["report_id"], required_roles=required_roles,
            manifest_hash=_sha(manifest_raw), artifact_hash_key=f"{artifact_key}_hash",
            artifact_hash=_sha(artifact_raw),
        )
        binding = (dict(manifest_reference), dict(reference), dict(final_reference))
        if artifact_bindings is None:
            artifact_bindings = binding
        elif artifact_bindings != binding:
            raise PolicyError("final gate reports attest different artifacts")
        observed_roles.add(role)
        reports.append(report["report_id"])
    if observed_roles != set(required_roles) or len(reports) != len(set(reports)):
        raise PolicyError("final gate reports are incomplete or duplicated")
    reports.sort()
    if expected_report_ids is not None and reports != sorted(expected_report_ids):
        raise PolicyError("Decision final gate report binding differs")
    if not record.gate_report.get("overall_pass"):
        return []
    return reports


def _finalization_ready(root: Path, run_id: str, cycle_id: int, record: Any, required_roles: list[str]) -> list[str]:
    return verify_finalization_evidence(root, run_id, cycle_id, record, required_roles)


def _budget_exhausted(record: Any) -> bool:
    """Recheck the M5 activation budget before authorizing more work or finality."""
    activation = record.activation_map
    if activation is None:
        return False
    if not isinstance(activation, Mapping) or type(activation.get("paused")) is not bool:
        raise PolicyError("activation budget is invalid")
    budget = activation.get("budget")
    if not isinstance(budget, Mapping) or set(budget) != {"limits", "estimated_tokens", "wall_time_seconds"}:
        raise PolicyError("activation budget is invalid")
    limits = budget.get("limits")
    if not isinstance(limits, Mapping):
        raise PolicyError("activation budget limits are invalid")
    token_limit = limits.get("max_estimated_tokens")
    wall_limit = limits.get("max_wall_time_seconds")
    estimated = budget.get("estimated_tokens")
    wall = budget.get("wall_time_seconds")
    if any(type(value) is not int or value < 0 for value in (token_limit, wall_limit, estimated, wall)):
        raise PolicyError("activation budget values are invalid")
    return activation["paused"] or estimated > token_limit or wall > wall_limit


_PRESENTATION_DIMENSIONS = frozenset({"clarity", "format_integrity"})
_PRESENTATION_FLOOR = 4.0


def _dominates(record: Any, *, presentation_tolerance: float = 0.0) -> bool:
    dimensions = sorted(record.dimension_scores_challenger)
    if not dimensions or not record.correctness_math_pass:
        return False
    deltas = {d: record.dimension_scores_challenger[d] - record.dimension_scores_champion[d] for d in dimensions}
    if presentation_tolerance <= 0.0:
        return all(delta >= 0 for delta in deltas.values()) and any(delta > 0 for delta in deltas.values())
    technical = [d for d in dimensions if d not in _PRESENTATION_DIMENSIONS]
    presentation = [d for d in dimensions if d in _PRESENTATION_DIMENSIONS]
    if not technical:
        return all(delta >= 0 for delta in deltas.values()) and any(delta > 0 for delta in deltas.values())
    if any(deltas[d] < 0.0 for d in technical) or not any(deltas[d] > 0.0 for d in technical):
        return False
    for d in presentation:
        if deltas[d] < -(presentation_tolerance + 1e-9):
            return False
        if deltas[d] < 0.0 and record.dimension_scores_challenger[d] < _PRESENTATION_FLOOR:
            return False
    return sum(deltas.values()) > 0.0


def _non_dominated(record: Any) -> bool:
    dimensions = sorted(record.dimension_scores_challenger)
    if not dimensions or not record.correctness_math_pass:
        return False
    deltas = [record.dimension_scores_challenger[d] - record.dimension_scores_champion[d] for d in dimensions]
    return any(delta >= 0 for delta in deltas)


def _score_vector(scores: Mapping[str, Any], label: str) -> dict[str, float]:
    if not isinstance(scores, Mapping) or set(scores) != set(DIMENSIONS):
        raise PolicyError(f"{label} does not contain the eight canonical dimensions")
    result: dict[str, float] = {}
    for dimension in DIMENSIONS:
        value = scores[dimension]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) or not 0 <= value <= 5:
            raise PolicyError(f"{label} has an invalid score")
        result[dimension] = float(value)
    return result


def _dominates_scores(left: Mapping[str, float], right: Mapping[str, float]) -> bool:
    return all(left[key] >= right[key] for key in DIMENSIONS) and any(left[key] > right[key] for key in DIMENSIONS)


def pareto_relation(
    root: str | Path, record: Any, *, exclude_candidates: set[str] | frozenset[str] | None = None,
) -> dict[str, list[str]]:
    """Compare an eligible challenger with every immutable Pareto reference.

    References are retained even when a later challenger dominates them.  The
    returned relation makes that fact explicit instead of silently deleting
    historical evidence.
    """
    if record.correctness_math_pass is not True:
        raise PolicyError("Pareto comparison requires the mathematical hard gate")
    root_path = Path(root).resolve()
    candidate_scores = _score_vector(record.dimension_scores_challenger, "challenger scores")
    base = _contained(root_path, "versions/pareto")
    if not base.exists():
        return {"dominated_by": [], "dominates": []}
    if not base.is_dir() or base.is_symlink():
        raise PolicyError("Pareto frontier directory is unsafe")
    dominated_by: list[str] = []
    dominates: list[str] = []
    for directory in sorted(base.iterdir(), key=lambda item: item.name):
        if directory.name.startswith("."):
            continue
        if not directory.is_dir() or directory.is_symlink():
            raise PolicyError("Pareto frontier entry is unsafe")
        reference = _read_canonical_json(directory / "reference.json", "Pareto reference")
        identifier = reference.get("candidate_id")
        if not isinstance(identifier, str) or not identifier:
            raise PolicyError("Pareto reference identity is invalid")
        if identifier == record.candidate_id or (exclude_candidates and identifier in exclude_candidates):
            continue
        if reference.get("correctness_math_pass") is not True:
            raise PolicyError("Pareto reference lacks the mathematical hard gate")
        reference_scores = _score_vector(reference.get("scores"), "Pareto reference scores")
        if _dominates_scores(reference_scores, candidate_scores):
            dominated_by.append(identifier)
        if _dominates_scores(candidate_scores, reference_scores):
            dominates.append(identifier)
    return {"dominated_by": dominated_by, "dominates": dominates}


def choose_action(
    record: Any,
    diagnosis: Mapping[str, Any],
    policy: Mapping[str, Any],
    *,
    prior_extra_judgments: int,
    final_gate_report_ids: list[str],
    frontier_relation: Mapping[str, Any] | None = None,
    budget_exhausted: bool = False,
) -> tuple[str, str | None]:
    """Pure closed disposition table over already revalidated evidence."""
    classification = diagnosis.get("classification")
    if classification not in _CLASSIFICATIONS and classification != "OBSERVING":
        raise PolicyError("diagnosis classification is not canonical")
    if type(budget_exhausted) is not bool:
        raise PolicyError("budget exhaustion flag is invalid")
    if budget_exhausted:
        return "PAUSE", "BUDGET_EXHAUSTED"
    if classification == "TECHNICAL_FAILURE":
        return "ABORT_TECHNICAL", "TECHNICAL_FAILURE"
    if not record.gate_report.get("correctness_math_pass") or not record.correctness_math_pass:
        return "REJECT", "GATE_FAILED"
    if classification == "REGRESSING":
        return "REJECT", "JURY_UNFAVORABLE"
    if classification == "INCONCLUSIVE":
        if prior_extra_judgments < policy["extra_judgment_limit"]:
            return "REQUEST_EXTRA_JUDGMENT", "INCONCLUSIVE_EVALUATION"
        return "PAUSE", "INCONCLUSIVE_LIMIT_REACHED"
    if classification == "LOCAL_PLATEAU":
        return "REFOCUS_AND_CONTINUE", "LOCAL_PLATEAU"
    if classification == "GLOBAL_PLATEAU":
        if final_gate_report_ids:
            return "FINALIZE", "POLICY_SATISFIED"
        return "PAUSE", "TECHNICAL_BLOCK"
    if classification == "OSCILLATING":
        return "REFOCUS_AND_CONTINUE", "OSCILLATING"
    # OBSERVING has a valid evaluation and uses the ordinary candidate disposition.
    if not record.gate_report.get("overall_pass"):
        return "ABORT_TECHNICAL", "TECHNICAL_FAILURE"
    if (
        record.challenger_eligible
        and record.overall_outcome == "challenger_favored"
        and _dominates(record, presentation_tolerance=float(policy.get("promotion_presentation_tolerance", 0.0)))
    ):
        return "PROMOTE", None
    if record.candidate_content_hash == record.base_hash:
        return "CONTINUE_UNCHANGED", "NO_MATERIAL_CHANGE"
    if _non_dominated(record):
        if frontier_relation is not None:
            if set(frontier_relation) != {"dominated_by", "dominates"} or any(
                not isinstance(frontier_relation[key], list) or any(not isinstance(value, str) or not value for value in frontier_relation[key])
                for key in frontier_relation
            ):
                raise PolicyError("Pareto relation is invalid")
            if frontier_relation["dominated_by"]:
                return "REJECT", "PARETO_DOMINATED"
        return "ARCHIVE_PARETO", None
    return "REJECT", "JURY_UNFAVORABLE"


def _decision_id(value: Mapping[str, Any]) -> str:
    payload = dict(value)
    payload.pop("decision_id", None)
    return f"dec-{_sha(_canonical(payload))[:32]}"


def _decision_for(
    *,
    run_id: str,
    cycle_id: int,
    record: Any,
    diagnosis: Mapping[str, Any],
    policy_hash: str,
    action: str,
    reason_code: str | None,
    final_gate_report_ids: list[str],
    pareto_relation: Mapping[str, Any] | None,
    technical_checkpoint: Mapping[str, Any] | None,
) -> dict[str, Any]:
    candidate_id: str | None = record.candidate_id
    candidate_hash: str | None = record.candidate_content_hash
    gate_id: str | None = record.gate_report.get("report_id")
    verdict_ids: list[str] = list(record.evaluation_report.get("verdict_ids", []))
    diagnosis_id: str | None = diagnosis.get("diagnosis_id")
    if action == "REJECT" and reason_code == "GATE_FAILED":
        verdict_ids = []
    if action in {"PAUSE", "ABORT_TECHNICAL"}:
        candidate_id = candidate_hash = gate_id = diagnosis_id = None
        verdict_ids = []
    value: dict[str, Any] = {
        "schema_version": "1.1.0", "run_id": run_id, "cycle_id": cycle_id,
        "candidate_id": candidate_id, "candidate_content_hash": candidate_hash,
        # The latest DIAGNOSED event is immutable, so this timestamp is stable
        # across retries and participates in the content address.
        "decided_at": diagnosis["created_at"], "action": action,
        "gate_report_id": gate_id, "verdict_ids": verdict_ids,
        "diagnosis_id": diagnosis_id,
        "basis_locators": [
            f"config/decision-policy.yaml",
            f"state/diagnosis/{run_id}/c{cycle_id:04d}/diagnosis.json",
            f"state/evaluations/{run_id}/c{cycle_id:04d}/evaluation.json",
            record.gate_report["report_locator"],
            f"versions/challengers/{record.candidate_id}/manifest.json",
        ],
        "reason_code": reason_code,
        "inconclusive_evaluation_id": (
            record.evaluation_report["evaluation_id"] if action == "REQUEST_EXTRA_JUDGMENT" else None
        ),
        "final_gate_report_ids": final_gate_report_ids if action == "FINALIZE" else [],
        "content_modification_allowed": False, "authorized_by": "M00",
        "policy_config_hash": policy_hash,
        "pareto_relation": dict(pareto_relation) if pareto_relation is not None else None,
        "technical_checkpoint": dict(technical_checkpoint) if technical_checkpoint is not None else None,
    }
    value["decision_id"] = _decision_id(value)
    return value


def _expected_disposition(
    root: Path, run_id: str, cycle_id: int, record: Any, diagnosis: Mapping[str, Any],
    policy: Mapping[str, Any], *, exclude_pareto_candidates: set[str] | frozenset[str] | None = None,
) -> tuple[str, str | None, list[str], dict[str, list[str]] | None, dict[str, Any] | None]:
    """Derive the only M10 disposition permitted by the revalidated evidence."""
    final_gates = _finalization_ready(root, run_id, cycle_id, record, policy["finalization_required_roles"])
    budget_exhausted = _budget_exhausted(record)
    action, reason = choose_action(
        record, diagnosis, policy,
        prior_extra_judgments=_prior_extra_judgments(root, run_id, before_cycle_id=cycle_id),
        final_gate_report_ids=final_gates, budget_exhausted=budget_exhausted,
    )
    relation: dict[str, list[str]] | None = None
    if action == "ARCHIVE_PARETO":
        relation = pareto_relation(root, record, exclude_candidates=exclude_pareto_candidates)
        action, reason = choose_action(
            record, diagnosis, policy,
            prior_extra_judgments=_prior_extra_judgments(root, run_id, before_cycle_id=cycle_id),
            final_gate_report_ids=final_gates, frontier_relation=relation,
            budget_exhausted=budget_exhausted,
        )
    technical_checkpoint: dict[str, Any] | None = None
    if action == "ABORT_TECHNICAL":
        prior = _prior_technical_failures(root, run_id, before_cycle_id=cycle_id)
        technical_checkpoint = {
            "attempt": prior + 1,
            "limit": policy["technical_retry_limit"],
            "retry_allowed": prior < policy["technical_retry_limit"],
            "backoff_seconds": 0,
        }
    return action, reason, final_gates, relation, technical_checkpoint


def validate_decision_disposition(
    root: str | Path, decision: Mapping[str, Any], record: Any, diagnosis: Mapping[str, Any], *,
    exclude_pareto_candidates: set[str] | frozenset[str] | None = None,
) -> None:
    """Prove that an already published Decision still equals the closed policy."""
    root_path = Path(root).resolve()
    policy, policy_hash = load_policy(root_path)
    if decision.get("policy_config_hash") != policy_hash:
        raise PolicyError("Decision policy binding differs")
    action, reason, final_gates, relation, checkpoint = _expected_disposition(
        root_path, decision["run_id"], decision["cycle_id"], record, diagnosis, policy,
        exclude_pareto_candidates=exclude_pareto_candidates,
    )
    if (
        decision.get("action") != action or decision.get("reason_code") != reason
        or decision.get("final_gate_report_ids") != (final_gates if action == "FINALIZE" else [])
        or decision.get("pareto_relation") != relation
        or decision.get("technical_checkpoint") != checkpoint
    ):
        raise PolicyError("Decision disposition differs from current evidence")


def _atomic_write(path: Path, data: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix=".m10-", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    finally:
        if temporary.exists():
            temporary.unlink()


def _publish_decision(root: Path, decision: Mapping[str, Any]) -> tuple[str, str]:
    run_id, cycle_id = decision["run_id"], decision["cycle_id"]
    directory = _contained(root, f"state/decisions/{run_id}/c{cycle_id:04d}")
    directory.mkdir(parents=True, exist_ok=True)
    if directory.is_symlink():
        raise PolicyError("decision publication directory is unsafe")
    path = directory / "decision.json"
    raw = _canonical(decision)
    if path.exists():
        current = _read_canonical_json(path, "published decision")
        if current != dict(decision):
            raise PolicyError("conflicting decision is already published")
    else:
        _atomic_write(path, raw)
        os.chmod(path, 0o444)
        if path.read_bytes() != raw or stat.S_IMODE(path.stat().st_mode) & 0o222:
            raise PolicyError("published decision did not become immutable")
    return f"state/decisions/{run_id}/c{cycle_id:04d}/decision.json", _sha(raw)


def decide(root: str | Path, run_id: str, *, cycle_id: int | None = None) -> dict[str, Any]:
    """Revalidate M7--M9 and publish exactly one M10 Decision."""
    root_path = Path(root).resolve()
    store = DurableStore(root_path)
    events = store.read_events(run_id)
    if not events:
        raise PolicyError("policy requires active state DIAGNOSED")
    if events[-1].get("state_to") == State.DECIDED.value:
        active_cycle = events[-1].get("cycle_id")
        if cycle_id is not None and cycle_id != active_cycle:
            raise PolicyError("policy cycle does not match the active DECIDED state")
        decision, _, _ = load_published_decision(root_path, run_id, active_cycle)
        return decision
    if events[-1].get("state_to") != State.DIAGNOSED.value:
        raise PolicyError("policy requires active state DIAGNOSED")
    active_cycle = events[-1].get("cycle_id")
    if cycle_id is None:
        cycle_id = active_cycle
    if isinstance(cycle_id, bool) or not isinstance(cycle_id, int) or cycle_id != active_cycle:
        raise PolicyError("policy cycle does not match the active DIAGNOSED state")
    try:
        diagnosis, _ = verify_published_diagnosis(root_path, run_id, cycle_id, store=store)
        series = load_history_series(root_path, run_id, cycle_id, store=store)
    except (DiagnosisError, StoreError) as exc:
        raise PolicyError("published M7--M9 evidence is invalid") from exc
    record = series[-1]
    if diagnosis.get("candidate_id") != record.candidate_id or diagnosis.get("candidate_content_hash") != record.candidate_content_hash:
        raise PolicyError("diagnosis candidate binding differs")
    _candidate(root_path, record.candidate_id, record.candidate_content_hash)
    policy, policy_hash = load_policy(root_path)
    action, reason, final_gates, relation, technical_checkpoint = _expected_disposition(
        root_path, run_id, cycle_id, record, diagnosis, policy,
    )
    decision = _decision_for(
        run_id=run_id, cycle_id=cycle_id, record=record, diagnosis=diagnosis,
        policy_hash=policy_hash, action=action, reason_code=reason,
        final_gate_report_ids=final_gates,
        pareto_relation=relation, technical_checkpoint=technical_checkpoint,
    )
    _validate_schema(root_path, DECISION_SCHEMA, decision)
    locator, decision_hash = _publish_decision(root_path, decision)
    event = store.record(
        run_id, State.DECIDED, event_id=f"decision:{decision['decision_id']}",
        idempotency_key=f"decision:{run_id}:c{cycle_id:04d}", actor_id="M00",
        event_type="DECIDED", payload={
            "decision_id": decision["decision_id"], "decision_locator": locator,
            "decision_hash": decision_hash, "action": action,
            "candidate_id": decision["candidate_id"],
            "candidate_content_hash": decision["candidate_content_hash"],
        }, artifact_hashes=[decision_hash],
    )
    if event["payload"].get("decision_hash") != decision_hash:
        raise PolicyError("DECIDED event binding differs from the decision")
    return decision


def load_published_decision(root: str | Path, run_id: str, cycle_id: int) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Load a Decision and prove that the active DECIDED event binds its bytes."""
    root_path = Path(root).resolve()
    store = DurableStore(root_path)
    events = store.read_events(run_id)
    if not events or events[-1].get("state_to") != State.DECIDED.value or events[-1].get("cycle_id") != cycle_id:
        raise PolicyError("finalizer requires active state DECIDED")
    event = events[-1]
    locator = f"state/decisions/{run_id}/c{cycle_id:04d}/decision.json"
    if event.get("payload", {}).get("decision_locator") != locator:
        raise PolicyError("DECIDED event locator is not canonical")
    decision = _read_canonical_json(_contained(root_path, locator, exists=True), "published decision")
    _validate_schema(root_path, DECISION_SCHEMA, decision)
    digest = _sha(_canonical(decision))
    if (
        event["payload"].get("decision_id") != decision.get("decision_id")
        or event["payload"].get("decision_hash") != digest
        or event.get("artifact_hashes") != [digest]
        or decision.get("run_id") != run_id or decision.get("cycle_id") != cycle_id
        or decision.get("policy_config_hash") != load_policy(root_path)[1]
        or decision.get("decision_id") != _decision_id(decision)
    ):
        raise PolicyError("DECIDED event or policy binding differs")
    return decision, digest, event


__all__ = [
    "PolicyError", "choose_action", "decide", "load_policy", "load_published_decision", "pareto_relation",
    "validate_decision_disposition", "verify_finalization_evidence",
]
