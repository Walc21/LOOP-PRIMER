#!/usr/bin/env python3
"""Run an isolated article-loop attempt with local Lean.

AMKL accepts a frozen catalog selection for local, remote or hybrid inference.
The legacy loopback entry and its explicit local recovery retain their contract.
Each attempt has its own configuration and durable state under
``runtime/local-full-cycle``.
"""
from __future__ import annotations

import argparse
import asyncio
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
import hashlib
import fcntl
import http.client
from functools import partial
from itertools import count
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import sys
import tempfile
import time
from typing import Any, Mapping
from urllib.parse import urlsplit
from uuid import uuid4
from zipfile import BadZipFile, ZipFile

import yaml


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SRC = ROOT / ".prime" / "agent" / "skills" / "article-loop" / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from article_loop import albert
from article_loop.activation import ActivationPlanner, PlanningLimits
from article_loop.amkl.operational import (
    AMKLTargetSubmissionMissing, FORMAL_REPLACEMENT_COUNT, MAX_FORMAL_REVISIONS,
    OperationalAMKL, RunSettings, cycle_binding,
)
from article_loop.amkl.timing import PhaseClock, plan_digest
from article_loop.amkl.verification import canonical as amkl_canonical, identity
from article_loop.amkl.proof_support import (
    PROOF_SUPPORT, load_proof_support, material_statement, support_digest_key, support_path,
    validate_proof_support,
)
from article_loop.blackboard import Blackboard, Impact
from article_loop.claim_revalidation import require_claims, revalidate_claims
from article_loop.budget import BudgetError, BudgetLedger, MAX_EXPLICIT_WALL_EXTENSIONS, RunAuthorization
from article_loop.control_center import run_detail
from article_loop.cycle_extensions import CycleExtensions
from article_loop.cycle_progress import CyclePolicy, CycleProgress
from article_loop.delivery import verify_delivery
from article_loop.diagnosis import diagnose_cycle
from article_loop.evaluation import evaluate_candidate
from article_loop.execution import DualExecutionAdapter, DualExecutionController, ExecutionPolicy
from article_loop.prejury_feedback import PreJuryFeedback, pending as pending_prejury_returns, submit_reply
from article_loop.extensions import POLICY_PATH as EXTENSIONS_PATH, ExtensionPolicy, load as load_extensions
from article_loop.finalization import TransactionalFinalizer
from article_loop.gateway_evidence import LUNA_20128_ENDPOINT, luna_model_group, omniroute_reported_provider
from article_loop.inference import (
    GENERATION_CONTRACT, LUNA_GENERATION_CONTRACT, GENERATION_INPUT_OVERHEAD, InferenceBackendError,
    InferenceContextExceeded, InferenceError, InferenceOutputError, InferenceRuntime,
    InferenceSchemaRejected, ModelRegistry,
    backend_readiness, generation_reserve, load_generation_contract, model_output_schema, prompt_digest,
)
from article_loop.inference_providers import AMKL_REVIEW_ROLES, amkl_inference_policy, validate_amkl_scope
from article_loop.inference_backends import (
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, LocalOpenAICompatibleBackend, RemoteOpenAICompatibleBackend,
    build_openai_structured_request, inspect_luna_catalog, list_luna_models, luna_catalog_status,
)
from article_loop import maintenance_harness
from article_loop.lanes import Lanes
from article_loop.model_dispatch import wait_for_model
from article_loop.observability import StructuredLogger
from article_loop.m6_smoke import CONTEXT_OVERHEAD_TOKENS, REQUEST_BYTES_PER_TOKEN, REQUEST_TOKEN_SAFETY_MULTIPLIER
from article_loop.ingestion import IngestionError, ingest, ingest_legacy_pdf
from article_loop.latex_source import MAX_TEX_BYTES, TEX_INPUT, checked_text, copies, require_single_input
from article_loop.activation import ALL_CHILDREN, DEPARTMENTS, EXTENSION_CHILDREN, EXTENSION_ROLES, WORKER_ROLES
from article_loop.orchestrator import Orchestrator
from article_loop.policy import decide
from article_loop.role_harness import RoleHarness
from article_loop.routed_evaluation import RoutedJurorAdapter, RoutedMetaReviewerAdapter
from article_loop.store import DurableStore, IntegrityError, StoreError
from article_loop.synthesis import M7Pipeline, SynthesisError, _fsync_tree_dirs
from article_loop.technical_review import REVIEWERS, empty_review_proposal, freeze_requests
from article_loop.gates import REVIEW_GATE_VERSION, manuscript_review_enabled, run_gates
from article_loop.claim_source import single_file_source_hash
from article_loop.math_attestation import (
    POLICY_PATH as MATH_POLICY_PATH, attest_formal_claims, blind_lean_evidence, load_policy,
    validate_policy, write_policy,
)
from scripts.synthetic_article import (
    APPROVED_REVISIONS, BASE_SOURCE, CLAIM, CLAIM_ANCHOR, REVISED_SOURCE, verify_synthetic_candidate,
)


ENDPOINT = "http://127.0.0.1:11434/v1/chat/completions"
MODELS_ENDPOINT = "http://127.0.0.1:11434/v1/models"
PROFILE = "local_full_cycle"
PDF_RELATIVE = Path("input/inbox/artigo.pdf")
ZIP_RELATIVE = Path("input/inbox/source.zip")
RUNTIME_RELATIVE = Path("runtime/local-full-cycle")
MAX_WALL_SECONDS = 3_600
MAX_TOKENS = 120_000
MAX_CALLS = 12
MAX_CONCURRENCY = 1
# ADR-135: calls of one phase of the TeX review that may overlap; frozen in each plan.
REVIEW_CONCURRENCY = 4
MAX_REVIEW_CONCURRENCY = 8
CONTEXT_LIMIT = 16_384
SAFE_ATTEMPT = re.compile(r"attempt-[0-9a-f-]{36}\Z")
SAFE_MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
LUNA_PROFILE = Path("docs/examples/amkl-inference-omniroute-luna-direct.yaml")
LUNA_MODELS_FILE = Path("docs/examples/luna-models.json")
CYCLE_PROGRESS = Path("cycle-progress.json")


class LocalCycleError(RuntimeError):
    """A safe stop with an attempt-local diagnostic."""


class TerminalInputRejected(LocalCycleError):
    def __init__(self, field: str, *, models: tuple[str, ...] = (), sent: bool = False,
                 provider_unavailable: bool = False, structured_output: bool = False):
        message = ("OmniRoute credential is unavailable or rejected" if field == "credential"
                   else "OmniRoute rejected a configured model")
        super().__init__(message)
        self.correction = {"field": field, "models": list(models), "after_dispatch": sent,
                           **({"provider_unavailable": True} if provider_unavailable else {}),
                           **({"structured_output": True} if structured_output else {})}


def _terminal_gateway_rejection(detail, *, model=None, sent=False):
    if detail in {"credential_missing", "credential_rejected", "http_401_auth_rejected", "http_403_auth_rejected"}:
        return TerminalInputRejected("credential", sent=sent)
    if detail == "gateway_provider_unavailable" and model is not None:
        return TerminalInputRejected("models", models=(model,), sent=sent, provider_unavailable=True)
    if detail == "gateway_structured_output_refused" and model is not None:
        return TerminalInputRejected("models", models=(model,), sent=sent, structured_output=True)
    if detail in {"gateway_model_rejected", "missing_or_ambiguous_model"}:
        models = (model,) if model is not None and detail == "gateway_model_rejected" else ()
        return TerminalInputRejected("models", models=models, sent=sent)
    return None


def _context_correction(error: BaseException | None) -> tuple[str, dict[str, Any]] | None:
    """Readable cause for a request that no window estimate could fit, however deeply it was wrapped."""
    while error is not None and not isinstance(error, InferenceContextExceeded):
        error = error.__cause__
    if error is None or error.model is None:
        return None
    return (f"the request needs about {error.estimated_input} tokens and {error.model} accepts {error.context_limit}",
            {"field": "models", "models": [error.model], "after_dispatch": False,
             "context": {"needed": error.estimated_input, "limit": error.context_limit}})


def _blocked_cause(error: BaseException) -> tuple[str, dict[str, Any] | None]:
    """Readable cause and correction of a stop, even when the jury wrapped the original error (ADR-134)."""
    if context := _context_correction(error):
        return context
    chain: list[BaseException] = [error]
    while chain[-1].__cause__ is not None and chain[-1].__cause__ not in chain:
        chain.append(chain[-1].__cause__)
    for item in chain:
        if isinstance(item, TerminalInputRejected):
            return str(error) if item is error else f"{error}: {item}", item.correction
    for item in chain[1:]:
        if isinstance(item, InferenceBackendError):
            facts = [value for value in (getattr(item, "target_model", None), item.detail) if value]
            return f"{error}: {item}" + (f" ({', '.join(facts)})" if facts else ""), None
        if isinstance(item, InferenceOutputError):
            return f"{error}: {item}", None
    return str(error), None


class _RunClock:
    @staticmethod
    def now_utc() -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    monotonic = staticmethod(time.monotonic)


class _SyntheticOrchestrator(Orchestrator):
    def _task(self, state: Mapping[str, Any], role: str, workspace: Path) -> dict[str, Any]:
        task = super()._task(state, role, workspace)
        if role.startswith("W"):
            plan = cycle_binding(self.root, state["run_id"], state["cycle_id"])
            version = plan["champion"] if plan else "v0000"
            source = self.root / "versions/champion" / version / "latex-source/paper.tex"
            rubric = self.root / "config/rubrics/evaluation.yaml"
            task["input_locators"] = [
                f"readonly:{source}", f"readonly:{rubric}",
                *(locator for locator in task["input_locators"]
                  if locator.startswith(("blackboard:clm-", "readonly:amkl:"))),
            ]
        return task


def _synthetic_worker_prompt(request: Any, claim_id: str, *, formal: bool = False) -> Any:
    role = request.role_id
    if role == "W11":
        operation = ('Use one replace operation targeting latex-source/paper.tex. '
                     'The complete allowed replacement value, encoded as a JSON string, is '
                     + json.dumps(REVISED_SOURCE) + '.')
    else:
        operation = (f"Use one add operation targeting evidence/{role.lower()}.txt. "
                     "Write a short plain-text note on your role's finding for this article.")
    math_fields = ('Set requested_validations to ["correctness_math"] and affected_claims to '
                   + json.dumps([claim_id]) if role == "W22"
                   else "Set requested_validations and affected_claims to empty arrays.")
    evidence = 'evidence_locators to ["page:1"]'
    if formal and role in {"W21", "W22", "W31", "W32", "W33"}:
        evidence = ('include "page:1" in evidence_locators and follow the AMKL view for '
                    'its proofs or scope decisions')
        math_fields = ('Set affected_claims to ' + json.dumps([claim_id])
                       + (' and requested_validations to ["correctness_math"].' if role == "W22"
                          else " and requested_validations to []."))
    prompt = request.prompt + (
        f"\n# Synthetic article scope for {role}\n"
        f"For ordinary production, return only a proposal in the supplied JSON Schema. Set scope to [\"role:{role}\"], "
        f'{evidence}, dependencies to [], and risk.technical_effect_possible '
        f"to false. Set patch_or_operations.kind to operations. {operation} {math_fields}\n"
    )
    return replace(request, prompt=prompt, prompt_hash=prompt_digest(prompt, request.system_prompt))


def _check_synthetic_operations(proposals: list[dict[str, Any]]) -> None:
    for proposal in proposals:
        role = proposal["role_id"]
        change = proposal["patch_or_operations"]
        if change["kind"] == "no_op" and role in {"W21", "W22"}:
            continue
        operations = change.get("operations", [])
        if len(operations) != 1 or change["kind"] != "operations":
            raise LocalCycleError(f"{role} must submit one synthetic article operation")
        operation = operations[0]
        if role == "W11":
            allowed = (operation["op"] == "replace" and operation["target"] == "latex-source/paper.tex"
                       and operation["value"] in APPROVED_REVISIONS)
        else:
            allowed = (operation["op"] == "add" and operation["target"] == f"evidence/{role.lower()}.txt"
                       and isinstance(operation["value"], str))
        if not allowed:
            raise LocalCycleError(f"{role} proposed a change outside the synthetic article scope")


def _admit_structured_request(root: Path, request: Any, target: Any,
                              context_variants: tuple[Any, ...] = ()) -> Any:
    suffix = ".schema.json"
    raw_name = request.requested_output_schema
    schema_name = (raw_name[:-len(suffix)] if raw_name.endswith(suffix) else Path(raw_name).stem).replace("-", "_")
    candidates = (target, *context_variants)
    estimates: list[int] = []
    for candidate in candidates:
        if request.max_output_tokens > candidate.max_output_tokens:
            raise LocalCycleError("context variant output ceiling is below the frozen request")
        serving = getattr(candidate, "serving", None)
        body = build_openai_structured_request(
            dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA, endpoint=candidate.endpoint,
            model=candidate.model, prompt=request.prompt, max_output_tokens=request.max_output_tokens,
            target_max_output_tokens=candidate.max_output_tokens, schema_name=schema_name,
            schema=model_output_schema(root, request),
            openrouter_upstream=serving.upstream if serving else None,
        )
        estimates.append(max(1, (len(body.body_bytes) * REQUEST_TOKEN_SAFETY_MULTIPLIER
                                 + REQUEST_BYTES_PER_TOKEN - 1) // REQUEST_BYTES_PER_TOKEN))
    safe_input = max(estimates)
    required = safe_input + request.max_output_tokens + CONTEXT_OVERHEAD_TOKENS
    fitting = [candidate for candidate in candidates if required <= candidate.context_limit]
    if not fitting:
        actor = getattr(request, "actor_id", None) or getattr(request, "role_id", None) or target.model
        ceiling = max(candidate.context_limit for candidate in candidates)
        raise LocalCycleError(f"{actor}: structured request exceeds preauthorized context variants ({required} > {ceiling})")
    # Include the safety margin in estimate_tokens so ModelRouter selects the
    # smallest predeclared target whose context limit covers the same request.
    return replace(request, estimate_tokens=safe_input + CONTEXT_OVERHEAD_TOKENS)


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _hash_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _fsync_directory(directory: Path) -> None:
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _atomic_json(path: Path, value: Mapping[str, Any]) -> None:
    if path.exists() or path.is_symlink():
        raise LocalCycleError(f"refusing to overwrite {path.name}")
    encoded = _canonical(value) + b"\n"
    descriptor, temporary_name = tempfile.mkstemp(prefix=".tmp-local-cycle-", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        if temporary.exists():
            temporary.unlink()


def _regular(path: Path, *, label: str) -> os.stat_result:
    try:
        info = path.lstat()
    except OSError as error:
        raise LocalCycleError(f"{label} is unavailable") from error
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise LocalCycleError(f"{label} must be a regular non-symlink file")
    return info


def _contained(root: Path, relative: Path) -> Path:
    if relative.is_absolute() or ".." in relative.parts:
        raise LocalCycleError("unsafe internal path")
    path = root
    for component in relative.parts:
        path = path / component
        if path.is_symlink():
            raise LocalCycleError("symlink in managed path")
    return path


def _source_pdf(source_dir: Path | None = None) -> tuple[Path, int, str]:
    path = _contained(ROOT, PDF_RELATIVE) if source_dir is None else source_dir / PDF_RELATIVE.name
    info = _regular(path, label="input PDF")
    return path, info.st_size, _hash_bytes(path.read_bytes())


def _require_no_stop(root: Path) -> None:
    stop = _contained(root, Path("control/STOP"))
    if stop.exists() or stop.is_symlink():
        raise LocalCycleError("control/STOP is present")


def _attempt_dir(attempt_id: str) -> Path:
    if SAFE_ATTEMPT.fullmatch(attempt_id) is None:
        raise LocalCycleError("attempt id is invalid")
    parent = _contained(ROOT, RUNTIME_RELATIVE)
    parent.mkdir(parents=True, exist_ok=True)
    if parent.is_symlink() or not parent.is_dir():
        raise LocalCycleError("runtime parent is unsafe")
    return _contained(parent, Path(attempt_id))


def _read_plan(attempt: Path) -> dict[str, Any]:
    plan = _contained(attempt, Path("run-plan.json"))
    _regular(plan, label="run plan")
    try:
        value = json.loads(plan.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise LocalCycleError("run plan is invalid") from error
    if not isinstance(value, dict):
        raise LocalCycleError("run plan is invalid")
    return value


def _maintenance_return(attempt_id, plan):
    if not isinstance(attempt_id, str) or attempt_id == plan.get("attempt_id"):
        raise LocalCycleError("informe a tentativa anterior da devolução")
    try:
        return maintenance_harness.read_return(_attempt_dir(attempt_id), plan)
    except (OSError, ValueError, KeyError, StoreError, SynthesisError) as error:
        raise LocalCycleError("devolução indisponível ou incompatível com a tentativa") from error


def _ollama_catalog(endpoint: str) -> dict[str, Any]:
    parsed = urlsplit(endpoint)
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or parsed.port != 11434:
        raise LocalCycleError("local models endpoint is not literal loopback")
    connection = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=10)
    try:
        connection.request("GET", parsed.path)
        response = connection.getresponse()
        raw = response.read(1_048_577)
    except OSError as error:
        raise LocalCycleError("local OpenAI-compatible service is unavailable") from error
    finally:
        connection.close()
    if response.status != 200 or len(raw) > 1_048_576:
        raise LocalCycleError("local models endpoint did not return a bounded success")
    try:
        body = json.loads(raw.decode("utf-8"))
        if not isinstance(body, dict):
            raise TypeError("catalog must be an object")
    except (UnicodeError, TypeError, KeyError, json.JSONDecodeError) as error:
        raise LocalCycleError("local models endpoint returned an invalid catalog") from error
    return body


def _loopback_models() -> list[str]:
    try:
        names = [item["id"] for item in _ollama_catalog(MODELS_ENDPOINT)["data"]]
    except (TypeError, KeyError) as error:
        raise LocalCycleError("local OpenAI-compatible service returned an invalid model list") from error
    accepted = sorted({name for name in names if isinstance(name, str) and SAFE_MODEL.fullmatch(name)})
    if not accepted:
        raise LocalCycleError("local models endpoint returned no usable model identifiers")
    return accepted


def _check_ollama_digests(*targets) -> dict[str, str]:
    local = [target for target in targets if target.local]
    if not local:
        return {}
    models = _ollama_catalog("http://127.0.0.1:11434/api/tags").get("models")
    if not isinstance(models, list) or any(not isinstance(model, dict) for model in models):
        raise LocalCycleError("Ollama returned an invalid local digest catalog")
    observed = {}
    for target in local:
        selected = [row for row in models if row.get("model", row.get("name")) == target.model]
        if (len(selected) != 1 or selected[0].get("digest") != target.serving.local_digest
                or selected[0].get("remote_host") or selected[0].get("remote_model")):
            raise LocalCycleError("Ollama target lacks the pinned local digest")
        observed[target.target_id] = selected[0]["digest"]
    return observed


def _backends(root: Path, registry: ModelRegistry) -> dict[str, Any]:
    options = {"project_root": root, "structured_output_dialect": OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
               "luna_models": _luna_models(registry)}
    return {
        kind: cls(**options) for kind, cls in (
            ("local_openai_compatible", LocalOpenAICompatibleBackend),
            ("remote_openai_compatible", RemoteOpenAICompatibleBackend),
        ) if any(target.backend_type == kind for target in registry.targets.values())
    }


def _luna_models(registry: ModelRegistry) -> tuple[str, ...]:
    return tuple(sorted({target.model for target in registry.targets.values()
                         if target.endpoint == LUNA_20128_ENDPOINT}))


def _target(target_id: str, model: str, group: str, *, context_limit: int = CONTEXT_LIMIT) -> dict[str, Any]:
    return {
        "target_id": target_id,
        "provider": "ollama-loopback",
        "model": model,
        "backend_type": "local_openai_compatible",
        "enabled": True,
        "local": True,
        "paid": False,
        "tier": "mid",
        "capabilities": ["language", "structured_output", "math_high_assurance"],
        "context_limit": context_limit,
        "max_output_tokens": 4096 if target_id.startswith("juror") else 2048,
        "independence_group": group,
        "endpoint": ENDPOINT,
        "api_key_env": None,
        # Jury calls repeatedly used 553–590s at the 4096-token output cap.
        # Give new jury attempts 50% headroom; producer calls stay bounded at 600s.
        "timeout_seconds": 900 if target_id.startswith("juror") else 600,
        "fallback_target": None,
        "pricing": None,
    }


def _concurrency(scope) -> int:
    """Overlapping calls the frozen scope allows; plans without the field stay serial."""
    value = scope.get("concurrency", MAX_CONCURRENCY)
    if (type(value) is not int or not 1 <= value <= MAX_REVIEW_CONCURRENCY
            or value != MAX_CONCURRENCY and scope.get("context_only") is not True):
        raise LocalCycleError("invalid call concurrency for this attempt")
    return value


def _configured_limits(scope, max_calls: int, max_cycles: int | None) -> dict[str, int | None]:
    if scope.get("context_only"):
        return {
            **dict.fromkeys(("total_tokens", "per_cycle_tokens", "per_department_tokens",
                             "per_role_tokens", "per_model_tokens", "max_calls",
                             "max_wall_time_seconds", "max_retries")),
            "max_concurrent_children": _concurrency(scope), "max_cycles": max_cycles,
            "max_cycles_without_improvement": None, "max_extra_judgments": None,
        }
    operational = scope.get("operational_limits", {})
    limits = {
        "total_tokens": operational.get("max_tokens", MAX_TOKENS),
        "per_cycle_tokens": operational.get("max_tokens", MAX_TOKENS),
        "per_department_tokens": 300_000,
        "per_role_tokens": 120_000,
        "per_model_tokens": MAX_TOKENS,
        "max_calls": min(max_calls, operational.get("max_calls", max_calls)),
        "max_concurrent_children": MAX_CONCURRENCY,
        "max_retries": 0,
        "max_wall_time_seconds": operational.get("max_wall_seconds", MAX_WALL_SECONDS),
        "max_cycles": max_cycles,
        "max_cycles_without_improvement": 0,
        "max_extra_judgments": max(1, max_cycles) if isinstance(max_cycles, int) else 1,
    }
    overrides = scope.get("generation_budget", {})
    wall_limit = limits["max_wall_time_seconds"]
    if overrides.get("max_wall_time_seconds", wall_limit) > wall_limit:
        raise LocalCycleError("generation budget cannot increase the configured wall time")
    limits.update(overrides)
    return limits


def _cycle_policy_limits(scope, policy: CyclePolicy, revisions: int):
    if scope.get("context_only"):
        return _configured_limits(scope, 0, policy.max_completed_cycles)
    cycles = policy.max_completed_cycles or 3
    windows = (cycles + 2) // 3
    requested_calls = (len(WORKER_ROLES) + 7) * cycles
    if revisions == FORMAL_REPLACEMENT_COUNT:
        requested_calls += (len(PROOF_SUPPORT) * revisions + 7) * cycles
    limits = _configured_limits(scope, requested_calls, policy.max_completed_cycles)
    for key in ("total_tokens", "per_department_tokens", "per_role_tokens", "per_model_tokens", "max_wall_time_seconds"):
        limits[key] *= windows
    limits["max_calls"] = min(requested_calls, scope["operational_limits"]["max_calls"] * windows)
    if limits["max_wall_time_seconds"] > 2**31 - 1 or limits["total_tokens"] > 2**63 - 1:
        raise LocalCycleError("cycle limit exceeds the supported technical envelope")
    return limits


def _frozen_cycle_policy(plan):
    if "cycle_policy" not in plan:
        return None
    try:
        return CyclePolicy.from_document(plan["cycle_policy"])
    except ValueError as error:
        raise LocalCycleError(str(error)) from error


def _configure(attempt: Path, producer_model: str | None, juror_model: str | None, approval_reference: str,
               producer_context_32k: str | None = None,
               juror_context_32k: str | None = None, *,
               max_calls: int = MAX_CALLS, max_cycles: int | None = 1,
               cycle_limits: Mapping[str, int | None] | None = None,
               selection: tuple[dict[str, Any], dict[str, Any]] | None = None,
               departments: tuple[str, ...] = DEPARTMENTS) -> tuple[str, str]:
    config_path = _contained(attempt, Path("config/budgets.yaml"))
    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as error:
        raise LocalCycleError("base budget configuration is unreadable") from error
    if not isinstance(config, dict):
        raise LocalCycleError("base budget configuration is invalid")
    limits = (dict(cycle_limits) if cycle_limits is not None else
              _configured_limits(selection[1] if selection is not None else {}, max_calls, max_cycles))
    config["model_execution"] = {
        "enabled": True, "paid_apis_enabled": False,
        "provider": "local_openai_compatible", "currency": "USD",
        "total_cost_limit": 0, "per_cycle_cost_limit": 0,
        "max_model_calls": limits["max_calls"], "max_concurrent_children": limits["max_concurrent_children"],
    }
    config["execution"] = {
        "schema_version": "1.0.0", "enabled": True, "mode": "dual",
        "departments": {department: "routed" for department in departments},
    }
    config["privacy"] = {"schema_version": "1.0.0", "remote_content_mode": "deny_remote"}
    config["authorization"] = {
        "required_for_model_calls": True, "required_for_paid_apis": True,
        "approval_reference": approval_reference,
    }
    config["budget"] = {
        **dict(config["budget"]),
        "currency": "USD", "max_run_cost_microunits": 0,
        "limits": limits,
        "profiles": {PROFILE: {"enabled": True, "limits": limits}},
        "default_profile": PROFILE,
    }
    direct_start = approval_reference.startswith("run-command:")
    if selection is not None:
        routing, scope = selection
        if scope["max_run_cost_microunits"] is None and not direct_start:
            raise LocalCycleError("operator monetary ceiling is missing for the gateway")
        config["inference"] = routing
        config["privacy"]["remote_content_mode"] = scope["privacy"]
        config["budget"]["max_run_cost_microunits"] = scope["max_run_cost_microunits"]
        config["model_execution"].update(provider=scope["modality"], paid_apis_enabled=routing["allow_paid"])
        if not direct_start:
            limit_usd = scope["max_run_cost_microunits"] / 1_000_000
            config["model_execution"].update(total_cost_limit=limit_usd, per_cycle_cost_limit=limit_usd)
    else:
        config["inference"] = _legacy_routing(producer_model, juror_model, producer_context_32k, juror_context_32k)
    if direct_start:
        config["inference"]["observe_cost_only"] = True
        config["budget"]["max_run_cost_microunits"] = None
        config["model_execution"].update(total_cost_limit=None, per_cycle_cost_limit=None)
        config["authorization"].update(required_for_model_calls=False, required_for_paid_apis=False)
    encoded = yaml.safe_dump(config, allow_unicode=True, sort_keys=False).encode("utf-8")
    _atomic_config(config_path, encoded)
    return _hash_bytes(encoded), _hash_bytes(_canonical(config["inference"]))


def _legacy_routing(producer_model: str, juror_model: str,
                    producer_context_32k: str | None, juror_context_32k: str | None) -> dict[str, Any]:
    targets = {
        "producer": _target("producer", producer_model, "local-producer"),
        "juror": _target("juror", juror_model, "local-juror"),
    }
    producer_route = ["producer"]
    juror_route = ["juror"]
    if producer_context_32k is not None:
        targets["producer-32k"] = _target(
            "producer-32k", producer_context_32k, "local-producer", context_limit=32_768,
        )
        producer_route.append("producer-32k")
    if juror_context_32k is not None:
        targets["juror-32k"] = _target(
            "juror-32k", juror_context_32k, "local-juror", context_limit=32_768,
        )
        juror_route.append("juror-32k")
    return {
        "schema_version": "1.0.0", "enabled": True,
        "allow_local": True, "allow_remote": False, "allow_paid": False,
        "routing_mode": "deterministic",
        "targets": targets,
        "role_routes": {
            **{role: {"targets": producer_route, "required_capabilities": ["language", "structured_output"]} for role in WORKER_ROLES},
            "M00": {"targets": juror_route, "required_capabilities": ["language", "structured_output"]},
            "S10": {"targets": juror_route, "required_capabilities": ["language", "structured_output"]},
        },
        "escalation": {"enabled": True, "max_route_attempts": 2},
        "independence": {"jury_must_differ_from_producer_group": True, "mode": "model"},
    }


def _atomic_config(config_path: Path, encoded: bytes) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix=".tmp-budget-", dir=config_path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, config_path)
        _fsync_directory(config_path.parent)
    finally:
        if temporary.exists():
            temporary.unlink()


def _load_inference_selection(path: Path, *, direct_start: bool = False):
    try:
        if _regular(path, label="inference selection").st_size > 65_536:
            raise LocalCycleError("inference selection exceeds its file limit")
        document = yaml.safe_load(path.read_bytes())
        contract_hash = None
        if isinstance(document, dict) and "generation" in document:
            version = document.get("version")
            contract_hash = load_generation_contract(
                ROOT, luna_local=version in (4, 5, 6) or (direct_start and version == 3),
            )[1]
        return amkl_inference_policy(document, contract_sha256=contract_hash, direct_start=direct_start)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, InferenceError) as error:
        raise LocalCycleError("AMKL inference selection is invalid") from error


def _extension_departments(policy: ExtensionPolicy | None) -> tuple[str, ...]:
    if policy is None:
        return ()
    return (*(("S60",) if policy.related_research else ()), *(("S70",) if policy.dynamic_tasks else ()))


# ADR-138: a selection without the six optional roles uses the closest fixed role.
EXTENSION_MODEL_FALLBACK = {"W61": "W32", "W62": "W33", "W63": "W31", "W71": "W32", "W72": "W31", "W73": "W33"}


def _load_luna_models(path: Path, *, extensions: bool = False):
    def unique_roles(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("duplicate role")
        return fields

    try:
        path = Path(os.path.abspath(path))
        if path.resolve() != path.absolute():
            raise LocalCycleError("Luna models JSON cannot use symlinks")
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise LocalCycleError("Luna models JSON must be a regular file")
            content = stream.read(4097)
        if len(content) > 4096:
            raise LocalCycleError("Luna models JSON exceeds its file limit")
        selection = json.loads(content, object_pairs_hook=unique_roles)
    except (OSError, ValueError) as error:
        raise LocalCycleError("Luna models JSON is unreadable or invalid") from error
    required = {*WORKER_ROLES, *AMKL_REVIEW_ROLES}
    if not isinstance(selection, dict) or not required <= set(selection) <= {*required, *EXTENSION_ROLES}:
        raise LocalCycleError("Luna models JSON requires one model for each of the 19 roles; "
                              "W61-W63 and W71-W73 are optional")

    try:
        profile = yaml.safe_load((ROOT / LUNA_PROFILE).read_bytes())
        templates, original_roles = profile["targets"], profile["roles"]
        if extensions:
            original_roles = {**original_roles, **{role: original_roles[other]
                                                   for role, other in EXTENSION_MODEL_FALLBACK.items()}}
            profile["remote_context_roles"] = sorted({*profile["remote_context_roles"], *EXTENSION_ROLES})
        targets, routes, target_by_model = {}, {}, {}
        for role in original_roles:
            model = selection.get(role) or selection[EXTENSION_MODEL_FALLBACK[role]]
            try:
                group = luna_model_group(model)
            except ValueError as error:
                raise LocalCycleError(f"invalid Luna model for {role}: {error}") from error
            target_id = target_by_model.setdefault(model, role.lower())
            targets.setdefault(target_id, {**templates[original_roles[role]],
                                           "model": model, "independence_group": group,
                                           "reported_upstream": omniroute_reported_provider(model)})
            routes[role] = target_id
        profile.update(targets=targets, roles=routes)
        contract = load_generation_contract(ROOT, luna_local=True)[1]
        return amkl_inference_policy(profile, contract_sha256=contract, direct_start=True)
    except (OSError, yaml.YAMLError, InferenceError) as error:
        raise LocalCycleError(f"invalid Luna inference selection: {error}") from error


MAX_CONTEXT_ONLY_LIMIT = 2_000_000


def _catalog_context_limits(models: tuple[str, ...], *, terminal: bool) -> dict[str, int]:
    """ADR-133: window of each selected model, read from the gateway before the plan is frozen."""
    # The gateway builds the catalog on the first read, which can take seconds.
    report = inspect_luna_catalog(models, timeout=15)
    status = luna_catalog_status(report)
    if status == "listed":
        return report.get("context_limits", {})
    if status == "credential_missing":
        return {}  # The readiness check that follows reports the credential.
    if terminal and status == "missing_or_ambiguous_model":
        raise TerminalInputRejected("models", models=tuple(sorted(set(models) - set(report["listed_models"]))))
    if terminal and (rejection := _terminal_gateway_rejection(status)):
        raise rejection
    raise LocalCycleError(f"the gateway did not report the model context windows ({status}); "
                          "try again or pass --context-limit")


def _context_only_selection(selection, *, context_limit: int | None = None, reported: Mapping[str, int] | None = None):
    routing, prior = selection
    if not routing.get("observe_cost_only") or "generation" not in routing:
        raise LocalCycleError("context-only execution requires a direct generation profile")
    if context_limit is not None and (type(context_limit) is not int or not 1 <= context_limit <= MAX_CONTEXT_ONLY_LIMIT):
        raise LocalCycleError("context-only context limit must be a bounded positive integer")

    def window(target):
        if context_limit is not None:
            return context_limit
        return min((reported or {}).get(target["model"], target["context_limit"]), MAX_CONTEXT_ONLY_LIMIT)

    routing = {
        **routing, "context_only": True,
        "targets": {
            key: {
                **target,
                "context_limit": window(target),
                "max_output_tokens": window(target),
            }
            for key, target in routing["targets"].items()
        },
    }
    scope = {key: value for key, value in prior.items()
             if key not in {"generation_budget", "operational_limits"}}
    scope["context_only"] = True
    validate_amkl_scope(ModelRegistry(routing, privacy_mode=scope["privacy"]), scope)
    return routing, scope


def validate_luna_models(path: Path, cycles: int) -> dict[str, Any]:
    if type(cycles) is not int or cycles not in (1, 2, 3):
        raise LocalCycleError("OmniRoute 20128 supports one to three cycles per attempt")
    routing, scope = _load_luna_models(path)
    registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
    max_calls = (len(WORKER_ROLES) + 7) * cycles
    limits = _configured_limits(scope, max_calls, cycles)
    schedule = _generation_schedule(registry, scope, {"max_cycles": cycles}, limits)
    return {"status": "valid", "models": {role: registry.target(key).model for role, key in scope["roles"].items()},
            "generation_schedule": schedule, "routing_policy_sha256": registry.policy_hash}


def _validate_formal_cooperation(enabled, revisions, settings, *, context_only=False):
    if type(enabled) is not bool:
        raise LocalCycleError("formal cooperation must be boolean")
    if revisions == FORMAL_REPLACEMENT_COUNT and not enabled:
        raise LocalCycleError("formal replacement batches require verified cooperation")
    if enabled and ((not revisions and not context_only) or settings is None or not settings.mode.library
                    or sorted(target["worker"] for target in settings.targets) != ["W31", "W32", "W33"]
                    or len({target["claim"] for target in settings.targets}) != 1):
        raise LocalCycleError("formal cooperation requires a target for each formal worker on one claim")


def _validate_appendix_input(policy, settings, *, formal_cooperation, supports, cycles, source_zip, latex=None):
    if not policy or not policy.get("certified_appendix"):
        return
    from article_loop.certified_appendix import validate_baseline

    registered, = policy["formalizations"]
    if (not formal_cooperation or supports or cycles != 1 or settings is None or not settings.source_claim
            or settings.source_claim["text"] != registered["claim_text"]
            or settings.source_claim["type"] != registered["claim_type"]
            or settings.source_claim["location"].get("source_anchor") != registered["source_anchor"]
            or not any(target["worker"] == "W31" and target["statement"] == registered["statement"]
                       for target in settings.targets)):
        raise LocalCycleError("certified appendix requires a registered cooperative cycle without frozen proof support")
    try:
        if latex is not None:
            if latex.stat().st_size > 131_072:
                raise LocalCycleError("certified appendix requires a bounded paper.tex")
            validate_baseline(latex.read_bytes(), registered)
        else:
            with ZipFile(source_zip) as archive:
                if archive.namelist() != ["paper.tex"] or archive.getinfo("paper.tex").file_size > 131_072:
                    raise LocalCycleError("certified appendix requires a bounded single-file source ZIP")
                validate_baseline(archive.read("paper.tex"), registered)
    except (OSError, UnicodeError, BadZipFile, IntegrityError) as exc:
        raise LocalCycleError("invalid baseline ZIP or appendix source registration") from exc


def prepare(*, producer_model: str | None = None, juror_model: str | None = None, attempt_id: str | None = None,
            producer_context_32k: str | None = None,
            juror_context_32k: str | None = None,
            amkl_config: Path | None = None, amkl_cycles: int = 1,
            math_policy: Path | None = None,
            source_dir: Path | None = None, inference_config: Path | None = None,
            luna_models: Path | None = None,
            cycle_policy: CyclePolicy | None = None,
            experiment_registration: str | None = None, capture_raw_responses: bool = False,
            formal_revisions: int = 0, formal_cooperation: bool = False,
            w31_proof_support: Path | None = None,
            w32_proof_support: Path | None = None,
            w33_proof_support: Path | None = None,
            skip_luna_catalog: bool = False, context_only: bool = False, context_limit: int | None = None,
            concurrency: int | None = None,
            extensions: ExtensionPolicy | None = None,
            maintenance: bool = False,
            maintenance_model: str | None = None,
            maintenance_from: str | None = None, _legacy_pdf: bool = False) -> dict[str, Any]:
    models = [producer_model, juror_model, producer_context_32k, juror_context_32k]
    selection = None
    if inference_config is not None and luna_models is not None:
        raise LocalCycleError("select exactly one inference YAML or Luna models JSON")
    if cycle_policy is not None and (luna_models is None or amkl_cycles != 1 or experiment_registration is not None):
        raise LocalCycleError("terminal cycle policy requires a Luna models JSON and a standalone attempt")
    configured_input = inference_config is not None or luna_models is not None
    if type(context_only) is not bool or context_only and (
            not configured_input or experiment_registration is not None or formal_revisions):
        raise LocalCycleError("context-only execution requires a standalone generation attempt without formal retries")
    if extensions is not None and (type(extensions) is not ExtensionPolicy or not extensions.enabled
                                   or not context_only or luna_models is None or amkl_config is not None):
        raise LocalCycleError("dynamic tasks and related research require a --context-only TeX review "
                              "with a Luna models JSON")
    if context_limit is not None and not context_only:
        raise LocalCycleError("explicit context limit requires --context-only")
    overlaps = context_only and amkl_config is None and not capture_raw_responses
    if concurrency is None:
        concurrency = REVIEW_CONCURRENCY if overlaps else MAX_CONCURRENCY
    if (type(concurrency) is not int or not 1 <= concurrency <= MAX_REVIEW_CONCURRENCY
            or concurrency != MAX_CONCURRENCY and not overlaps):
        raise LocalCycleError(f"concurrency accepts 1 to {MAX_REVIEW_CONCURRENCY} calls in a --context-only TeX review")
    if (type(maintenance) is not bool or (maintenance or maintenance_from is not None)
            and (not context_only or luna_models is None)):
        raise LocalCycleError("maintenance requires a standalone context-only OmniRoute model selection")
    if maintenance_model is not None and not maintenance:
        raise LocalCycleError("a maintenance model requires maintenance")
    try:
        maintenance_policy = maintenance_harness.policy(maintenance_model or maintenance_harness.MODEL)
    except ValueError as error:
        raise LocalCycleError(f"invalid maintenance model: {error}") from error
    if type(skip_luna_catalog) is not bool or skip_luna_catalog and not configured_input:
        raise LocalCycleError("skipping the catalog requires direct-start OmniRoute Luna")
    if configured_input:
        if ((amkl_config is None) != (math_policy is None)
                or any(model is not None for model in models)):
            raise LocalCycleError("configured inference accepts either standalone LaTeX review or explicit AMKL and math policies")
        selection = (_load_luna_models(luna_models, extensions=extensions is not None) if luna_models is not None
                     else _load_inference_selection(inference_config, direct_start=True))
        if context_only:
            reported = {}
            if luna_models is not None and context_limit is None and not skip_luna_catalog:
                planned = tuple(sorted({target["model"] for target in selection[0]["targets"].values()}))
                reported = _catalog_context_limits(planned, terminal=cycle_policy is not None)
            selection = _context_only_selection(selection, context_limit=context_limit, reported=reported)
            if concurrency != MAX_CONCURRENCY:
                selection[1]["concurrency"] = concurrency
        routing, scope = selection
        registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
        if skip_luna_catalog and not registry.uses_luna_messages:
            raise LocalCycleError("skipping the catalog requires direct-start OmniRoute Luna")
        if scope.get("generation_control"):
            _require_no_stop(ROOT)
            backends = _backends(ROOT, registry)
            blockers = sorted({
                blocker for target in registry.targets.values()
                for blocker in backend_readiness(backends[target.backend_type], target, True)["blockers"]
            })
            if blockers:
                if cycle_policy is not None and blockers == ["credential_missing"]:
                    raise TerminalInputRejected("credential")
                raise LocalCycleError(f"Luna preparation blocked ({', '.join(blockers)})")
    elif (producer_model is None or juror_model is None or producer_model == juror_model or (producer_context_32k is None) != (juror_context_32k is None)
            or len([model for model in models if model is not None]) != len(set(model for model in models if model is not None))):
        raise LocalCycleError("producer and juror must be distinct local models")
    if type(capture_raw_responses) is not bool or (capture_raw_responses and (
        selection is None or selection[1]["modality"] != "local" or experiment_registration is not None
    )):
        raise LocalCycleError("raw response capture requires a configured local pilot")
    if any(SAFE_MODEL.fullmatch(model) is None for model in models if model is not None):
        raise LocalCycleError("model identifier is invalid")
    _require_no_stop(ROOT)
    if source_dir is not None:
        # An experiment stages one manuscript per attempt from an explicit
        # directory; the shared input/inbox is left untouched.
        if source_dir.is_symlink() or not source_dir.is_dir():
            raise LocalCycleError("manuscript source directory is unsafe")
        source_dir = source_dir.resolve()
    inbox = ROOT / TEX_INPUT.parent if source_dir is None else source_dir
    latex = inbox / TEX_INPUT.name
    pdf_candidate = inbox / PDF_RELATIVE.name
    legacy_pdf = (_legacy_pdf or experiment_registration is not None or pdf_candidate.exists()) and not latex.exists()
    if legacy_pdf:
        source, size, digest = _source_pdf(source_dir)
        source_relative = PDF_RELATIVE
    else:
        try:
            require_single_input(inbox)
            source = _contained(ROOT, TEX_INPUT) if source_dir is None else latex
            info = _regular(source, label="paper.tex")
            if info.st_size > MAX_TEX_BYTES:
                raise LocalCycleError("paper.tex excede o limite de entrada")
            data = source.read_bytes()
            checked_text(data)
            size, digest = len(data), _hash_bytes(data)
        except IngestionError as error:
            raise LocalCycleError(str(error)) from error
        source_relative = TEX_INPUT
    manuscript_review = configured_input and amkl_config is None
    if manuscript_review and legacy_pdf:
        candidate_zip = _contained(ROOT, ZIP_RELATIVE) if source_dir is None else source_dir / ZIP_RELATIVE.name
        if not candidate_zip.exists() and not candidate_zip.is_symlink():
            raise LocalCycleError("manuscript review with PDF input requires source.zip")
    if (type(amkl_cycles) is not int or not 1 <= amkl_cycles <= 10
            or (amkl_config is None and not manuscript_review and amkl_cycles != 1)):
        raise LocalCycleError("invalid configured AMKL cycle ceiling")
    if selection is not None and selection[1].get("gateway_endpoint") == LUNA_20128_ENDPOINT and amkl_cycles > 3:
        raise LocalCycleError("OmniRoute 20128 supports up to three cycles per attempt")
    cycle_limits = None
    if cycle_policy is not None:
        amkl_cycles = cycle_policy.max_completed_cycles
        cycle_limits = _cycle_policy_limits(scope, cycle_policy, formal_revisions)
    if selection is not None and selection[1].get("generation_control"):
        planned_calls = (len(WORKER_ROLES) + 7) * (amkl_cycles or 1)
        _generation_schedule(registry, scope, {"max_cycles": amkl_cycles}, cycle_limits or
                             _configured_limits(scope, planned_calls, amkl_cycles))
    settings_doc = None
    settings = None
    if amkl_config is not None:
        try:
            info = _regular(amkl_config, label="AMKL policy")
            if info.st_size > 524288:
                raise LocalCycleError("AMKL policy exceeds its file limit")
            settings_doc = json.loads(amkl_config.read_bytes())
            settings = RunSettings.from_document(settings_doc)
            settings.verifier()
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise LocalCycleError("AMKL policy or pinned Lean environment is invalid") from error
        if settings.experiment is not None:
            if (amkl_cycles != settings.experiment.cycles
                    or attempt_id != settings.experiment.attempt_id(settings.experiment.problem)):
                raise LocalCycleError("AMKL attempt or cycle ceiling differs from its experiment cell")
        if settings.transfer is not None and settings.experiment is None and amkl_cycles != 1:
            raise LocalCycleError("AMKL transfer uses exactly one cycle per new attempt")
    if type(formal_revisions) is not int or not 0 <= formal_revisions <= MAX_FORMAL_REVISIONS:
        raise LocalCycleError("formal revision limit is invalid")
    if formal_revisions and (settings is None or not settings.targets or settings.experiment is not None
                             or math_policy is None or selection is None
                             or selection[1].get("gateway_endpoint") != LUNA_20128_ENDPOINT):
        raise LocalCycleError("formal revisions require standalone OmniRoute Luna AMKL with registered targets")
    _validate_formal_cooperation(formal_cooperation, formal_revisions, settings, context_only=context_only)
    supports = {}
    for role, path in (("W31", w31_proof_support), ("W32", w32_proof_support), ("W33", w33_proof_support)):
        if path is None:
            continue
        if not formal_cooperation or _regular(path, label=f"{role} proof support").st_size > 131_072:
            raise LocalCycleError(f"{role} support requires a bounded cooperative proof input")
        supports[role] = validate_proof_support(role, json.loads(path.read_bytes()))
    policy_doc = None
    if math_policy is not None:
        if settings is None:
            raise LocalCycleError("an attested mathematical policy requires AMKL settings")
        try:
            info = _regular(math_policy, label="mathematical evidence policy")
            if info.st_size > 524288:
                raise LocalCycleError("mathematical evidence policy exceeds its file limit")
            policy_doc = validate_policy(json.loads(math_policy.read_bytes()))
        except (OSError, ValueError, TypeError, KeyError, IntegrityError) as error:
            raise LocalCycleError("mathematical evidence policy is invalid") from error
        if (policy_doc["mode"] != "attested" or not policy_doc["formalizations"]
                or policy_doc["environment_sha256"] != settings.environment):
            raise LocalCycleError("mathematical evidence policy must be attested for the AMKL environment")
    lead_support = supports.get("W31", {})
    if "manuscript" in lead_support:
        statement = material_statement(lead_support)
        source_hash = single_file_source_hash("paper.tex", lead_support["manuscript"].encode("utf-8"))
        if (amkl_cycles != 1 or settings is None or settings.experiment is not None or policy_doc is None
                or not any(t["worker"] == "W31" and t["statement"] == statement for t in settings.targets)
                or not any(f["statement"] == statement and source_hash in f.get("source_sha256", ())
                           for f in policy_doc["formalizations"])):
            raise LocalCycleError("material W31 support requires the exact registered target and manuscript binding")
    if experiment_registration is not None and (
        selection is None or settings is None or settings.experiment is None
        or selection[1]["modality"] != "local" or source_dir is None
        or re.fullmatch(r"[a-f0-9]{64}", experiment_registration) is None
    ):
        raise LocalCycleError("invalid material experiment registration")
    max_calls = cycle_limits["max_calls"] if cycle_limits else (
        (len(WORKER_ROLES) + 7) * amkl_cycles if settings or manuscript_review else MAX_CALLS)
    if formal_revisions == FORMAL_REPLACEMENT_COUNT and cycle_limits is None:
        max_calls += (len(PROOF_SUPPORT) * formal_revisions + 7) * amkl_cycles
    source_zip = _contained(ROOT, ZIP_RELATIVE) if source_dir is None else source_dir / ZIP_RELATIVE.name
    zip_identity = None
    if legacy_pdf and (source_zip.exists() or source_zip.is_symlink()):
        zip_info = _regular(source_zip, label="source ZIP")
        zip_identity = {"relative_path": ZIP_RELATIVE.as_posix(), "size_bytes": zip_info.st_size,
                        "sha256": _hash_bytes(source_zip.read_bytes())}
    _validate_appendix_input(policy_doc, settings, formal_cooperation=formal_cooperation, supports=supports,
                             cycles=amkl_cycles, source_zip=source_zip, latex=None if legacy_pdf else source)
    attempt_id = attempt_id or "attempt-" + str(uuid4())
    attempt = _attempt_dir(attempt_id)
    if attempt.exists():
        raise LocalCycleError("attempt destination already exists")
    staging = Path(tempfile.mkdtemp(prefix=".staging-", dir=attempt.parent))
    try:
        shutil.copytree(ROOT / "config", staging / "config")
        frozen_amkl = staging / "config/amkl.json"
        if frozen_amkl.exists() or frozen_amkl.is_symlink():
            raise LocalCycleError("pass AMKL settings explicitly for an isolated attempt")
        if settings is not None:
            _atomic_json(frozen_amkl, settings_doc)
        frozen_policy = staging / MATH_POLICY_PATH
        if frozen_policy.exists() or frozen_policy.is_symlink():
            raise LocalCycleError("pass the mathematical evidence policy explicitly for an isolated attempt")
        policy_sha256 = write_policy(staging, policy_doc) if policy_doc is not None else None
        if manuscript_review:
            gate_config = staging / "config/gates.yaml"
            document = yaml.safe_load(gate_config.read_bytes())
            for gate in document["m7_gates"]:
                if gate["id"] == "correctness_math":
                    gate["verifier_version"] = REVIEW_GATE_VERSION
            gate_bytes = yaml.safe_dump(document, allow_unicode=True, sort_keys=False).encode()
            _atomic_config(gate_config, gate_bytes)
        frozen_extensions = staging / EXTENSIONS_PATH
        if frozen_extensions.exists() or frozen_extensions.is_symlink():
            raise LocalCycleError("pass the extension policy explicitly for an isolated attempt")
        if extensions is not None:
            _atomic_json(frozen_extensions, extensions.document())
        shutil.copytree(ROOT / "prompts", staging / "prompts")
        if selection is not None and "generation" in selection[0]:
            routing, scope = selection
            registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
            luna_local = registry.luna_local_generation
            frozen_contract = staging / (LUNA_GENERATION_CONTRACT if luna_local else GENERATION_CONTRACT)
            frozen_contract.parent.mkdir(parents=True)
            content, _ = load_generation_contract(ROOT, routing["generation"]["contract_sha256"],
                                                  luna_local=luna_local)
            _atomic_config(frozen_contract, content.encode("utf-8"))
            _fsync_directory(frozen_contract.parent.parent)
        (staging / "input/inbox").mkdir(parents=True)
        shutil.copy2(source, staging / source_relative)
        if zip_identity is not None:
            shutil.copy2(source_zip, staging / ZIP_RELATIVE)
            if _hash_bytes((staging / ZIP_RELATIVE).read_bytes()) != zip_identity["sha256"]:
                raise LocalCycleError("source ZIP changed during preparation")
        if _hash_bytes((staging / source_relative).read_bytes()) != digest:
            raise LocalCycleError("source changed during preparation")
        for relative in ("artifacts", "versions", "workspaces", "state", "reports", "control"):
            (staging / relative).mkdir()
        approval_reference = f"run-command:{attempt_id}"
        config_hash, routing_hash = _configure(
            staging, producer_model, juror_model, approval_reference,
            producer_context_32k, juror_context_32k,
            max_calls=max_calls, max_cycles=amkl_cycles, selection=selection, cycle_limits=cycle_limits,
            departments=(*DEPARTMENTS, *_extension_departments(extensions)),
        )
        planned_models = {"producer": producer_model, "juror_meta": juror_model}
        if producer_context_32k is not None:
            planned_models["producer_context_32k"] = producer_context_32k
            planned_models["juror_context_32k"] = juror_context_32k
        plan = {
            "schema_version": "1.0.0",
            "attempt_id": attempt_id,
            "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "source": {"relative_path": source_relative.as_posix(), "size_bytes": size, "sha256": digest},
            "source_zip": zip_identity,
            "authorization_reference": approval_reference,
            "endpoint": ENDPOINT,
            "models": planned_models,
            "config_sha256": config_hash,
            "routing_policy_sha256": routing_hash,
            "limits": {"max_wall_seconds": MAX_WALL_SECONDS, "max_tokens": MAX_TOKENS, "max_calls": max_calls, "max_concurrency": concurrency, "max_retries": 0, "max_cycles": amkl_cycles, "external_cost_microunits": None},
            "execution": {"departments": {department: "routed" for department in DEPARTMENTS}, "backend": "local_openai_compatible", "remote_allowed": False, "paid_allowed": False, "fallback": None},
        }
        if not legacy_pdf:
            plan["source_copies"] = copies(digest, size)
            (staging / TEX_INPUT).chmod(0o444)
        if manuscript_review:
            plan["manuscript_review_gates_sha256"] = _hash_bytes(gate_bytes)
        if selection is not None:
            scope = selection[1]
            plan["inference_selection"] = scope
            plan["models"] = {key: value["model"] for key, value in selection[0]["targets"].items()}
            plan.pop("endpoint")
            plan["execution"].update(backend="catalog", remote_allowed=scope["modality"] != "local",
                                     paid_allowed=selection[0]["allow_paid"])
            plan["limits"]["external_cost_microunits"] = scope["max_run_cost_microunits"]
            if operational := scope.get("operational_limits"):
                for key, limit in operational.items():
                    # v3 time and token budgets are explicit; v2 retains the previous bounds.
                    explicit = scope.get("gateway_endpoint") == LUNA_20128_ENDPOINT and key != "max_calls"
                    plan["limits"][key] = limit if explicit else min(plan["limits"][key], limit)
            if "generation" in selection[0]:
                limits = yaml.safe_load((staging / "config/budgets.yaml").read_bytes())["budget"]["limits"]
                plan["limits"]["max_tokens"] = limits["total_tokens"]
                plan["limits"]["max_wall_seconds"] = limits["max_wall_time_seconds"]
                if context_only:
                    plan["limits"]["max_calls"] = limits["max_calls"]
                    plan["limits"]["max_retries"] = limits["max_retries"]
        if cycle_policy is not None:
            plan["cycle_policy"] = asdict(cycle_policy)
            plan["limits"]["max_calls"] = cycle_limits["max_calls"]
        plan["prejury_returns"] = True
        if extensions is not None:
            plan["extensions_sha256"] = _hash_bytes(frozen_extensions.read_bytes())
            plan["execution"]["departments"].update(dict.fromkeys(_extension_departments(extensions), "routed"))
        if maintenance:
            plan["maintenance"] = maintenance_policy
        if selection is not None:
            plan["implementation_sha256"] = _implementation_sha256()
        if settings is not None:
            plan["amkl_policy_sha256"] = settings.fingerprint
        if policy_sha256 is not None:
            plan["math_evidence_policy_sha256"] = policy_sha256
        if maintenance_from is not None:
            plan["maintenance_handoff"] = _maintenance_return(maintenance_from, plan)
        if experiment_registration is not None:
            from amkl_study_inputs import attempt_inputs, implementation

            plan["experiment"] = {"registration": experiment_registration,
                                  "inputs": attempt_inputs(staging),
                                  "implementation": _hash_bytes(_canonical(implementation(ROOT)))}
        if capture_raw_responses:
            plan["capture_raw_responses"] = True
        if skip_luna_catalog:
            plan["skip_luna_catalog"] = True
        if formal_revisions:
            plan["formal_revisions"] = formal_revisions
        if formal_cooperation:
            plan["formal_cooperation"] = True
        for role, support in supports.items():
            frozen_support = staging / support_path(role)
            if frozen_support.exists() or frozen_support.is_symlink():
                raise LocalCycleError(f"pass {role} proof support explicitly for an isolated attempt")
            _atomic_config(frozen_support, amkl_canonical(support))
            plan[support_digest_key(role)] = identity(support)
        _atomic_json(staging / "run-plan.json", plan)
        _fsync_directory(staging)
        os.replace(staging, attempt)
        _fsync_directory(attempt.parent)
    except Exception:
        if staging.exists():
            shutil.rmtree(staging)
        raise
    return plan if selection is None else {**plan, "plan_sha256": plan_digest(attempt)}


def _generation_schedule(registry: ModelRegistry, scope, plan_limits, budget_limits):
    """Upper bound on M12 reservations assuming each planned role runs each cycle."""
    cycles = plan_limits["max_cycles"]
    checked_cycles = cycles if cycles is not None else 1
    if registry.context_only:
        calls = sum(2 if actor in AMKL_REVIEW_ROLES and actor != "meta-reviewer" else 1
                    for actor in scope["roles"])
        return {"cycles": cycles, "calls": calls * checked_cycles, "tokens": None}
    inputs = registry.generation["max_input_tokens"]
    per_cycle = 0
    calls_per_cycle = 0
    cost = 0
    timeout_per_cycle = 0
    luna = scope.get("gateway_endpoint") == LUNA_20128_ENDPOINT
    per_department: dict[str, int] = {}
    per_model: dict[str, int] = {}

    def require_fit(name, needed):
        if needed > budget_limits[name]:
            raise LocalCycleError(f"generation preflight: {name} needs {needed}, configured {budget_limits[name]}")

    if inputs <= GENERATION_INPUT_OVERHEAD:
        raise LocalCycleError("generation preflight: input allowance cannot fit the transport overhead")
    for actor, target_id in scope["roles"].items():
        role = AMKL_REVIEW_ROLES.get(actor, actor)
        target = registry.target(target_id)
        # M8 sends each juror both blind orders, then calls the meta-reviewer once.
        calls = 2 if actor in AMKL_REVIEW_ROLES and actor != "meta-reviewer" else 1
        calls_per_cycle += calls
        timeout_per_cycle += calls * target.timeout_seconds
        output = min(registry.output_limit(role, target), target.context_limit - 1)
        input_limit = min(inputs, target.context_limit - 1)
        if luna and inputs + registry.output_limit(role, target) > target.context_limit:
            raise LocalCycleError(f"generation preflight: {actor} input plus output exceeds its declared context")
        total = min(target.context_limit, input_limit + output)
        reserved = calls * generation_reserve(input_limit, total - input_limit, target)
        if role == actor:
            require_fit("per_role_tokens", reserved * checked_cycles)
        department = f"S{role[1]}0" if role.startswith("W") else role
        per_department[department] = per_department.get(department, 0) + reserved
        per_model[target.model] = per_model.get(target.model, 0) + reserved
        per_cycle += reserved
        if not registry.observe_cost_only and target.paid and (target.billing is None or target.charge_cap is not None):
            cost += calls * target.reservation_cost(output)
    for reserved in per_department.values():
        require_fit("per_department_tokens", reserved * checked_cycles)
    for reserved in per_model.values():
        require_fit("per_model_tokens", reserved * checked_cycles)
    require_fit("per_cycle_tokens", per_cycle)
    require_fit("total_tokens", per_cycle * checked_cycles)
    require_fit("max_calls", calls_per_cycle * checked_cycles)
    if (scope["max_run_cost_microunits"] is not None
            and cost * checked_cycles > scope["max_run_cost_microunits"]):
        raise LocalCycleError("generation preflight: planned calls exceed the frozen monetary limit")
    summary = {"cycles": cycles, "calls": calls_per_cycle * checked_cycles, "tokens": per_cycle * checked_cycles}
    if cycles is None:
        summary["checked_cycles"] = checked_cycles
    if luna or "max_wall_time_seconds" in scope.get("generation_budget", {}):
        require_fit("max_wall_time_seconds", timeout_per_cycle * checked_cycles)
        summary["inference_timeout_seconds"] = timeout_per_cycle * checked_cycles
    if registry.luna_local_generation:
        summary["max_reserved_cost_microunits"] = None if registry.observe_cost_only else cost * checked_cycles
    return summary


def inspect_luna(path: Path, *, catalog: bool = False) -> dict[str, Any]:
    """Validate a three-cycle Luna selection without preparing a scientific attempt."""
    routing, scope = _load_inference_selection(path)
    if scope.get("gateway_endpoint") != LUNA_20128_ENDPOINT:
        raise LocalCycleError("inspection requires the OmniRoute 20128 selection")
    registry = ModelRegistry(routing, privacy_mode=scope["privacy"])
    limits = _configured_limits(scope, (len(WORKER_ROLES) + 7) * 3, 3)
    backends = _backends(ROOT, registry)
    targets = {key: backend_readiness(backends[target.backend_type], target, True)
               for key, target in registry.targets.items()}
    return {
        "status": "ready" if all(target["ready"] for target in targets.values()) else "blocked",
        "endpoint": LUNA_20128_ENDPOINT,
        "targets": targets,
        "generation_schedule": _generation_schedule(registry, scope, {"max_cycles": 3}, limits),
        "operator_cost_ceiling_microunits": scope["max_run_cost_microunits"],
        "catalog": inspect_luna_catalog(_luna_models(registry)) if catalog else {"catalog_status": "not_requested"},
    }


def _implementation_sha256() -> str:
    """ADR-071: identity of the code that executes a configured plan (not only its inputs)."""
    try:
        from amkl_study_inputs import digest, implementation
    except ModuleNotFoundError:  # imported as a package member rather than run as a script
        from scripts.amkl_study_inputs import digest, implementation

    files = implementation(ROOT)
    for extra in ("scripts/amkl_gateway_isolation.py", "bin/run-omniroute-luna.sh"):
        files[extra] = digest(ROOT / extra)
    return _hash_bytes(_canonical(files))


def _validate_frozen_generation_budget(plan_limits, budget, overrides, *, unbounded_cycles=False) -> None:
    limits = budget["limits"]
    profiles = budget.get("profiles")
    profile = profiles.get(PROFILE) if isinstance(profiles, Mapping) else None
    fields = {
        "max_tokens": "total_tokens",
        "max_wall_seconds": "max_wall_time_seconds",
        "max_calls": "max_calls",
        "max_cycles": "max_cycles",
    }
    if unbounded_cycles and limits.get("max_cycles") is None and plan_limits.get("max_cycles") is None:
        fields.pop("max_cycles")
    if (not isinstance(profile, Mapping) or profile.get("enabled") is not True
            or profile.get("limits") != limits
            or any(type(limits.get(name)) is not int or type(plan_limits.get(key)) is not int
                   or plan_limits[key] != limits[name]
                   for key, name in fields.items())
            or any(limits.get(name) != value for name, value in overrides.items())):
        raise LocalCycleError("generation budget differs from the frozen plan")


def _frozen_extensions(attempt: Path, plan: Mapping[str, Any]) -> ExtensionPolicy | None:
    path = _contained(attempt, EXTENSIONS_PATH)
    if (path.exists() or path.is_symlink()) != ("extensions_sha256" in plan):
        raise LocalCycleError("extension policy presence differs from the frozen plan")
    if "extensions_sha256" not in plan:
        return None
    _regular(path, label="extension policy")
    if _hash_bytes(path.read_bytes()) != plan["extensions_sha256"]:
        raise LocalCycleError("extension policy differs from the frozen plan")
    try:
        return load_extensions(attempt)
    except IntegrityError as error:
        raise LocalCycleError(str(error)) from error


def preflight(attempt_id: str) -> dict[str, Any]:
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    if "editorial_first" in plan:
        raise LocalCycleError("the historical editorial-first schedule is no longer executable")
    authorization_reference = plan.get("authorization_reference")
    direct_start = authorization_reference == f"run-command:{attempt_id}"
    if not direct_start and authorization_reference != f"human-authorized:{attempt_id}":
        raise LocalCycleError("attempt uses an outdated authorization reference")
    _require_no_stop(ROOT)
    _require_no_stop(attempt)
    settings = _amkl_settings(attempt, plan)
    scope = plan.get("inference_selection")
    if "maintenance" in plan and (not maintenance_harness.authorized(plan)
            or not scope or scope.get("context_only") is not True
            or scope.get("gateway_endpoint") != LUNA_20128_ENDPOINT):
        raise LocalCycleError("invalid frozen maintenance authorization")
    if "maintenance_handoff" in plan:
        handoff = plan["maintenance_handoff"]
        if not isinstance(handoff, dict) or handoff != _maintenance_return(handoff.get("attempt"), plan):
            raise LocalCycleError("maintenance handoff differs from its original task")
    if ({"albert_sha256", "translation", "translation_repair", "translation_parent"} & plan.keys()
            or (attempt / albert.CONFIG).exists() or (attempt / albert.CONFIG).is_symlink()):
        raise LocalCycleError("historical ALBERT and translation plans are available for inspection only")
    manuscript_review = manuscript_review_enabled(attempt)
    if manuscript_review != (scope is not None and settings is None):
        raise LocalCycleError("missing or inconsistent manuscript review policy")
    cycle_policy = _frozen_cycle_policy(plan)
    if cycle_policy is not None and (not direct_start or (settings is not None and settings.experiment is not None)
                                    or "experiment" in plan or not isinstance(scope, dict)
                                    or scope.get("gateway_endpoint") != LUNA_20128_ENDPOINT
                                    or plan["limits"]["max_cycles"] != cycle_policy.max_completed_cycles):
        raise LocalCycleError("terminal cycle policy differs from the frozen attempt")
    revisions = plan.get("formal_revisions", 0)
    if (type(revisions) is not int or not 0 <= revisions <= MAX_FORMAL_REVISIONS
            or revisions and (not direct_start or not isinstance(scope, dict)
                              or scope.get("gateway_endpoint") != LUNA_20128_ENDPOINT
                              or "math_evidence_policy_sha256" not in plan
                              or settings is None or not settings.targets or settings.experiment is not None)):
        raise LocalCycleError("invalid frozen formal revision policy")
    context_only = isinstance(scope, dict) and scope.get("context_only") is True
    if isinstance(scope, dict) and _concurrency(scope) != MAX_CONCURRENCY and (
            settings is not None or plan.get("capture_raw_responses") is True):
        raise LocalCycleError("overlapping calls apply only to the TeX review")
    _validate_formal_cooperation(plan.get("formal_cooperation", False), revisions, settings,
                                 context_only=context_only)
    supports = {}
    for role in PROOF_SUPPORT:
        support = load_proof_support(attempt, role, expected=plan.get(support_digest_key(role)))
        if support is not None:
            if not plan.get("formal_cooperation"):
                raise LocalCycleError(f"{role} proof support requires frozen formal cooperation")
            supports[role] = support
    extensions = _frozen_extensions(attempt, plan)
    if extensions is not None and (not manuscript_review or not context_only):
        raise LocalCycleError("extensions apply only to a context-only TeX review")
    if "implementation_sha256" in plan and plan["implementation_sha256"] != _implementation_sha256():
        raise LocalCycleError("executed code differs from the code bound to the plan")
    config = _contained(attempt, Path("config/budgets.yaml"))
    _regular(config, label="attempt configuration")
    if _hash_bytes(config.read_bytes()) != plan.get("config_sha256"):
        raise LocalCycleError("attempt configuration hash differs from plan")
    latex_source = plan.get("source_copies") is not None
    source_relative = TEX_INPUT if latex_source else PDF_RELATIVE
    if latex_source:
        try:
            require_single_input(attempt / TEX_INPUT.parent)
            expected_copies = copies(plan["source"]["sha256"], plan["source"]["size_bytes"])
            if plan["source_copies"] != expected_copies or plan.get("source_zip") is not None:
                raise IngestionError("LaTeX copy identities differ from plan")
        except (IngestionError, KeyError, TypeError) as error:
            raise LocalCycleError("invalid frozen LaTeX input") from error
    for relative, identity in ((source_relative, plan.get("source")), (ZIP_RELATIVE, plan.get("source_zip"))):
        path = _contained(attempt, relative)
        if identity is None and relative == ZIP_RELATIVE:
            if path.exists() or path.is_symlink():
                raise LocalCycleError("unexpected source ZIP")
            continue
        if not isinstance(identity, Mapping) or identity.get("relative_path") != relative.as_posix():
            raise LocalCycleError("source identity is invalid")
        info = _regular(path, label="attempt input")
        if info.st_size != identity.get("size_bytes") or _hash_bytes(path.read_bytes()) != identity.get("sha256"):
            raise LocalCycleError("attempt input differs from plan")
    _validate_appendix_input(load_policy(attempt), settings, formal_cooperation=plan.get("formal_cooperation", False),
                             supports=supports,
                             cycles=plan["limits"]["max_cycles"], source_zip=_contained(attempt, ZIP_RELATIVE),
                             latex=_contained(attempt, TEX_INPUT) if latex_source else None)
    registry = ModelRegistry.from_project(attempt)
    skip_luna_catalog = plan.get("skip_luna_catalog", False)
    if type(skip_luna_catalog) is not bool or skip_luna_catalog and (
        not direct_start or scope is None or not registry.uses_luna_messages
    ):
        raise LocalCycleError("invalid frozen Luna catalog policy")
    policy = ExecutionPolicy.from_project(attempt)
    if (registry.policy_hash != plan.get("routing_policy_sha256") or not registry.enabled
            or any(policy.layer(department) != "routed"
                   for department in (*DEPARTMENTS, *_extension_departments(extensions)))
            or registry.observe_cost_only != direct_start):
        raise LocalCycleError("attempt routing differs from plan")
    budget = yaml.safe_load(config.read_bytes())["budget"]
    if direct_start and (
        plan["limits"].get("external_cost_microunits") is not None
        or budget.get("max_run_cost_microunits") is not None
    ):
        raise LocalCycleError("observation-only attempt must have no financial ceiling")
    if "capture_raw_responses" in plan and (
        plan["capture_raw_responses"] is not True or not isinstance(scope, dict)
        or scope.get("modality") != "local" or "experiment" in plan
    ):
        raise LocalCycleError("invalid local raw response capture policy")
    if scope is not None:
        validate_amkl_scope(registry, scope)
        limits = budget["limits"]
        if registry.luna_local_generation and not direct_start and (
            type(plan["limits"]["external_cost_microunits"]) is not int
            or plan["limits"]["external_cost_microunits"] != scope["max_run_cost_microunits"]
            or type(budget.get("max_run_cost_microunits")) is not int
            or budget["max_run_cost_microunits"] != scope["max_run_cost_microunits"]
            or budget.get("currency") != "USD"
        ):
            raise LocalCycleError("Luna budget and plan must bind the same authorized USD ceiling")
        if cycle_policy is not None:
            if limits != _cycle_policy_limits(scope, cycle_policy, revisions):
                raise LocalCycleError("technical envelope differs from the frozen terminal cycle policy")
            if (plan["limits"]["max_concurrency"] != limits["max_concurrent_children"]
                    or plan["limits"]["max_retries"] != limits["max_retries"]):
                raise LocalCycleError("terminal plan concurrency or retry policy differs from its budget")
        elif operational := scope.get("operational_limits"):
            effective = plan["limits"]
            keys = {"max_calls": "max_calls", "max_tokens": "total_tokens",
                    "max_wall_seconds": "max_wall_time_seconds",
                    "max_concurrency": "max_concurrent_children", "max_retries": "max_retries"}
            if any(type(effective.get(key)) is not int or effective[key] > cap
                   or limits.get(keys[key]) != effective[key] for key, cap in operational.items()):
                raise LocalCycleError("gateway operational budget differs from the operating plan")
        schedule = None
        if registry.generation is not None:
            load_generation_contract(attempt, registry.generation["contract_sha256"],
                                     luna_local=registry.luna_local_generation)
            if context_only:
                expected = _configured_limits(scope, 0, plan["limits"]["max_cycles"])
                profile = budget.get("profiles", {}).get(PROFILE)
                if (limits != expected or profile != {"enabled": True, "limits": expected}
                        or any(plan["limits"].get(key) is not None for key in
                               ("max_calls", "max_retries", "max_tokens", "max_wall_seconds"))
                        or plan["limits"].get("max_concurrency") != limits["max_concurrent_children"]):
                    raise LocalCycleError("context-only limits differ from the frozen plan")
            else:
                _validate_frozen_generation_budget(
                    plan["limits"], budget, {} if cycle_policy is not None else scope.get("generation_budget", {}),
                    unbounded_cycles=cycle_policy is not None and cycle_policy.max_completed_cycles is None,
                )
            schedule = _generation_schedule(registry, scope, plan["limits"], limits)
        backends = _backends(attempt, registry)
        targets = {target_id: backend_readiness(backends[target.backend_type], target, registry.generation is not None)
                   for target_id, target in registry.targets.items()}
        checked_local = [targets[target_id].get("model_context_tokens") is not None
                         for target_id, target in registry.targets.items() if target.local]
        # ADR-072: an authenticated catalog check; it never sends an inference.
        gateway = (inspect_luna_catalog(_luna_models(registry))
                   if not skip_luna_catalog and scope.get("gateway_endpoint") == LUNA_20128_ENDPOINT
                   else None)
        return {
            **({"generation_schedule": schedule} if schedule is not None else {}),
            **({"gateway_catalog": gateway} if gateway is not None else {}),
            **({"gateway_catalog_check": "skipped_by_plan"} if skip_luna_catalog else {}),
            "attempt_id": attempt_id, "plan_sha256": plan_digest(attempt),
            "inference_selection": scope, "targets": targets,
            "configuration_ready": (all(value["ready"] for value in targets.values())
                                    and (gateway is None or gateway["catalog_status"] == "listed")),
            "local_digests_checked": bool(checked_local) and all(checked_local),
        }
    names = _loopback_models()
    selected = plan.get("models", {})
    if not isinstance(selected, dict) or any(model not in names for model in selected.values()):
        raise LocalCycleError("selected local models are not available from loopback service")
    expected_targets = {"producer": "producer", "juror": "juror_meta",
                        "producer-32k": "producer_context_32k", "juror-32k": "juror_context_32k"}
    if (registry.policy_hash != plan.get("routing_policy_sha256")
            or any(registry.target(target_id).model != selected[model_key]
                   for target_id, model_key in expected_targets.items() if model_key in selected)
            or any(target_id in registry.targets for target_id, model_key in expected_targets.items() if model_key not in selected)):
        raise LocalCycleError("attempt routing differs from plan")
    if (registry.allow_remote or registry.allow_paid
            or any(not target.local or target.paid or target.backend_type != "local_openai_compatible" for target in registry.targets.values())):
        raise LocalCycleError("attempt configuration does not satisfy local-only policy")
    backend = LocalOpenAICompatibleBackend(
        project_root=attempt,
        structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
        native_ollama_chat=True,
    )
    backend_status = {target_id: dict(backend.preflight(target)) for target_id, target in registry.targets.items()}
    return {"attempt_id": attempt_id, "models_detected": names, "selected_models": selected, "endpoint": ENDPOINT, "config_sha256": plan["config_sha256"], "routing_policy_sha256": plan["routing_policy_sha256"], "backend": backend_status, "local_only": True}


def _amkl_settings(attempt: Path, plan: Mapping[str, Any]) -> RunSettings | None:
    settings = RunSettings.from_project(attempt)
    if (settings.fingerprint if settings else None) != plan.get("amkl_policy_sha256"):
        raise LocalCycleError("AMKL policy identity differs from the isolated attempt plan")
    if settings is not None and settings.experiment is not None:
        cell = settings.experiment
        if attempt.name != cell.attempt_id(cell.problem) or plan["limits"]["max_cycles"] != cell.cycles:
            raise LocalCycleError("AMKL execution plan differs from the experiment cell")
    path = _contained(attempt, Path(MATH_POLICY_PATH))
    recorded = plan.get("math_evidence_policy_sha256")
    present = path.exists() or path.is_symlink()
    if present != (recorded is not None):
        raise LocalCycleError("mathematical evidence policy presence differs from the attempt plan")
    if present:
        _regular(path, label="mathematical evidence policy")
        if _hash_bytes(path.read_bytes()) != recorded or load_policy(attempt) is None:
            raise LocalCycleError("mathematical evidence policy differs from the attempt plan")
    return settings


def _activation_inputs(root: Path, run_id: str, base_hash: str, *, synthetic_article: bool,
                       amkl: bool = False, source_claim: Mapping[str, Any] | None = None):
    if not isinstance(base_hash, str) or len(base_hash) != 64:
        raise LocalCycleError("M3 source state has no canonical base hash")
    board = Blackboard(root)
    claim_fields = (dict(source_claim) if source_claim else {
        "text": CLAIM if synthetic_article else "Local-only full-cycle authorization bound to the frozen input; this is provenance, not a mathematical assertion.",
        "type": "theorem" if synthetic_article else "provenance",
        "location": {"page": 1, "section": "source", **({"source_anchor": CLAIM_ANCHOR} if synthetic_article else {})},
        "evidence": ["page:1"],
    })
    claim = board.append(run_id, "claims", {
        **claim_fields, "dependencies": [], "status": "active",
        "severity": 1, "source_hash": base_hash, "last_validated_cycle": 0,
    })
    if amkl and not synthetic_article:
        impact = board.impact(run_id, [claim["claim_id"]])
    else:
        impact = Impact(
            claims=(claim["claim_id"],), sections=("source",), equations=(), references=(),
            roles=("W22",) if synthetic_article else WORKER_ROLES, severity=1,
        )
    planner = ActivationPlanner(PlanningLimits(
        # 21 base roles and at most one extension department of four.
        max_active_per_cycle=25, max_active_per_department=4,
        max_children_per_manager=3, max_active_per_role=1,
        max_wall_time_seconds=MAX_WALL_SECONDS, max_estimated_tokens=20_000,
        freeze_dependency_cycles=2,
    ))
    return claim, impact, planner


def _persist_activation(root: Path, run_id: str, base_hash: str, *, synthetic_article: bool = False) -> dict[str, Any]:
    _, impact, planner = _activation_inputs(root, run_id, base_hash, synthetic_article=synthetic_article)
    plan = planner.plan(cycle_id=0, impact=impact)
    if plan.paused:
        raise LocalCycleError("M5 activation plan is paused")
    directory = root / "state" / "blackboard" / run_id
    plan.write_activation_map(directory / "activation_map.json")
    plan.write_activation_map(directory / "activation-c0000.json")
    return plan.activation_map()


def _authorize(ledger: BudgetLedger, approval_reference: str, *, amkl_policy_sha256: str | None = None,
               token_limit: int | None = None) -> None:
    if token_limit is None and not ledger.context_only:
        total = ledger.limits.total_tokens
        token_limit = MAX_TOKENS if total is None else min(MAX_TOKENS, total)
    authorization = RunAuthorization(
        ledger.run_id, PROFILE, ledger.config_hash, None, None, token_limit,
        ledger.clock.now_utc(),
        approval_reference, ledger.routing_policy_hash, ledger.max_run_cost_microunits, ledger.currency,
        formal_policy_sha256=amkl_policy_sha256,
    )
    ledger.authorize(authorization)


def _checkpoint(orchestrator: Orchestrator, run_id: str, *, reason: str, attempt: Path) -> None:
    result: dict[str, Any] = {"reason": reason, "run_id": run_id}
    try:
        result["orchestration"] = asyncio.run(orchestrator.pause(run_id))
    except Exception as error:
        result["pause_error"] = f"{type(error).__name__}: {error}"
    _atomic_json(attempt / "outcome.json", result)


class _GuardedJuror:
    def __init__(self, adapter: Any, guard: Any):
        self.adapter = adapter
        self.guard = guard
        self.requires_test_mode = getattr(adapter, "requires_test_mode", False)
        self.is_test_double = getattr(adapter, "is_test_double", False)

    def evaluate(self, presentation: Mapping[str, Any]) -> dict[str, Any]:
        self.guard()
        return self.adapter.evaluate(presentation)


class _GuardedMetaReviewer:
    def __init__(self, adapter: Any, guard: Any):
        self.adapter = adapter
        self.guard = guard
        self.requires_test_mode = getattr(adapter, "requires_test_mode", False)
        self.is_test_double = getattr(adapter, "is_test_double", False)

    def review(self, **kwargs: Any) -> dict[str, Any]:
        self.guard()
        return self.adapter.review(**kwargs)


def _complete_cycle(attempt: Path, run_id: str, candidate_id: str, report_locator: str,
                    jurors: Mapping[str, Any], meta: Any, model_family: str | Mapping[str, str],
                    guard: Any, *, allow_test_doubles: bool = False,
                    cycle_id: int = 0, phase=nullcontext,
                    extra_judgment_limit: int = 0,
                    extra_jurors: Mapping[str, Any] | None = None,
                    extra_meta: Any = None,
                    can_extra_judge: Any = None, after_jury=None, run_jurors=None) -> dict[str, Any]:
    from article_loop.delivery import verify_extra_judgment_checkpoint

    guard()
    evaluate_candidate(
        attempt, run_id, cycle_id=cycle_id, candidate_id=candidate_id,
        gate_report_locator=report_locator,
        juror_adapters={name: _GuardedJuror(adapter, guard) for name, adapter in jurors.items()},
        meta_adapter=_GuardedMetaReviewer(meta, guard),
        model_families={name: model_family for name in jurors} if isinstance(model_family, str) else model_family,
        allow_test_doubles=allow_test_doubles,
        extra_judgment_limit=extra_judgment_limit,
        extra_juror_adapters=(
            {name: _GuardedJuror(adapter, guard) for name, adapter in extra_jurors.items()}
            if extra_jurors is not None else None
        ),
        extra_meta_adapter=_GuardedMetaReviewer(extra_meta, guard) if extra_meta is not None else None,
        can_extra_judge=can_extra_judge,
        run_jurors=run_jurors,
    )
    if after_jury is not None:
        after_jury()
    guard()
    diagnose_cycle(attempt, run_id, cycle_id=cycle_id, candidate_id=candidate_id, window_size=1)
    guard()
    decision = decide(attempt, run_id, cycle_id=cycle_id)
    guard()
    receipt = TransactionalFinalizer(attempt).finalize(run_id, cycle_id=cycle_id)
    if receipt["action"] == "REQUEST_EXTRA_JUDGMENT":
        guard()
        with phase("verification"):
            checkpoint_audit = verify_extra_judgment_checkpoint(attempt, run_id, cycle_id=cycle_id)
        return {"status": "stopped", "run_id": run_id, "action": receipt["action"],
                "state": receipt["state_after"], "audit": checkpoint_audit}
    if receipt["action"] not in {
        "PROMOTE", "ARCHIVE_PARETO", "REJECT", "CONTINUE_UNCHANGED", "REFOCUS_AND_CONTINUE",
    }:
        return {"status": "stopped", "run_id": run_id, "action": receipt["action"],
                "state": receipt["state_after"]}
    guard()
    with phase("verification"):
        audit = verify_delivery(attempt, run_id, cycle_id=cycle_id)
    guard()
    return {"status": "complete", "run_id": run_id, "candidate_id": candidate_id,
            "action": decision["action"], "state": audit["state"], "audit": audit}


def _bound_attempt_deadline(attempt: Path, run_id: str) -> str:
    ledger_path = _contained(attempt, Path("state/budgets") / f"{run_id}.jsonl")
    _regular(ledger_path, label="budget ledger")
    values = []
    for line in ledger_path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("event_type") == "RESERVED":
            deadline = event.get("payload", {}).get("deadline_at")
            if isinstance(deadline, str):
                values.append(deadline)
    if not values:
        raise LocalCycleError("recovery requires the original run deadline")
    return values[0]


def _eligible_schema_failure(attempt: Path, run_id: str, registry: ModelRegistry,
                             ledger_status: Mapping[str, Any], already_used: set[str]) -> dict[str, Any] | None:
    receipts_dir = _contained(attempt, Path("state/inference") / run_id / "receipts")
    if receipts_dir.exists() and (receipts_dir.is_symlink() or not receipts_dir.is_dir()):
        raise LocalCycleError("inference receipts directory is unsafe")
    reservations = {item.get("reservation_id"): item for item in ledger_status.get("reservations", [])
                    if isinstance(item, Mapping)}
    candidates = []
    if not receipts_dir.exists():
        return None
    for path in receipts_dir.glob("*.json"):
        _regular(path, label="inference receipt")
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise LocalCycleError("recovery found an unreadable inference receipt") from error
        if (receipt.get("run_id") != run_id or receipt.get("target_id") not in {"juror", "juror-32k"}
                or receipt.get("finish_reason") != "schema_invalid"
                or receipt.get("actor_id") not in {"juror-math", "juror-contrib", "juror-clarity", "meta-reviewer"}
                or receipt.get("receipt_id") in already_used):
            continue
        target = registry.target(receipt["target_id"])
        reservation = reservations.get(receipt.get("reservation_id"))
        if (type(receipt.get("output_tokens")) is not int
                or receipt["output_tokens"] != target.max_output_tokens
                or reservation is None or reservation.get("status") != "RECONCILED"
                or reservation.get("receipt_id") != receipt.get("receipt_id")):
            continue
        candidates.append(receipt)
    return max(candidates, key=lambda item: item.get("created_at", "")) if candidates else None


def recover(attempt_id: str, *, human_authorized: bool = False) -> dict[str, Any]:
    """Continue a gated local run after a reconciled structured-output ceiling failure."""
    if human_authorized is not True:
        raise LocalCycleError("recovery requires current explicit human authorization")
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    plan_path = _contained(attempt, Path("run-plan.json"))
    if _amkl_settings(attempt, plan) is not None:
        raise LocalCycleError("model recovery extension is unavailable for AMKL attempts")
    original_plan_hash = _hash_bytes(plan_path.read_bytes())
    original_outcome_path = _contained(attempt, Path("outcome.json"))
    _regular(original_outcome_path, label="original terminal outcome")
    original_outcome_bytes = original_outcome_path.read_bytes()
    original_outcome = json.loads(original_outcome_bytes)
    if original_outcome.get("status") != "blocked":
        raise LocalCycleError("recovery is only valid for a blocked original outcome")
    run_id = original_outcome.get("run_id")
    expected_run_id = "ingest-" + str(plan.get("source", {}).get("sha256", ""))
    if run_id != expected_run_id:
        raise LocalCycleError("recovery run identity differs from the frozen source")
    if not (attempt / "versions/champion/v0000/latex-source/paper.tex").is_file():
        raise LocalCycleError("recovery requires the synthetic-article attempt")
    baseline = _contained(attempt, Path("versions/champion/v0000/latex-source/paper.tex"))
    if baseline.read_text(encoding="utf-8") != BASE_SOURCE:
        raise LocalCycleError("recovery source differs from the fixed synthetic article")

    events = DurableStore(attempt).read_events(run_id)
    if (not events or events[-1].get("event_type") != "M7_ARTIFACT"
            or events[-1].get("state_to") != "GATES_PASSED"):
        raise LocalCycleError("recovery requires the unchanged canonical GATES_PASSED state")
    event_payload = events[-1].get("payload", {})
    candidate_id, report_locator = event_payload.get("candidate_id"), event_payload.get("report_locator")
    if not isinstance(candidate_id, str) or not isinstance(report_locator, str):
        raise LocalCycleError("GATES_PASSED event lacks candidate or gate-report binding")
    evaluation_report = _contained(attempt, Path("state/evaluations") / run_id / "c0000/evaluation.json")
    if evaluation_report.exists() or evaluation_report.is_symlink():
        raise LocalCycleError("an evaluation artifact already exists; recovery would duplicate M8")

    deadline = _bound_attempt_deadline(attempt, run_id)
    created_dt = datetime.fromisoformat(plan["created_at"].replace("Z", "+00:00"))
    limits = plan.get("limits")
    original_max_wall = limits.get("max_wall_seconds") if isinstance(limits, Mapping) else None
    max_calls = limits.get("max_calls") if isinstance(limits, Mapping) else None
    if type(original_max_wall) is not int or type(max_calls) is not int:
        raise LocalCycleError("original run limits are invalid")

    _require_no_stop(ROOT)
    _require_no_stop(attempt)
    preflight(attempt_id)
    registry = ModelRegistry.from_project(attempt)
    ledger = BudgetLedger.from_project(
        attempt, run_id, profile=PROFILE, deadline_at=deadline, clock=_RunClock(),
    )
    budget_status = ledger.status(current_cycle=0, read_only=True)
    if (budget_status["open_reservations"] != 0
            or not budget_status["authorization"]["present"]):
        raise LocalCycleError("recovery requires authorization and closed reservations")
    if budget_status["calls"] >= max_calls + 7:
        raise LocalCycleError("the original call limit plus seven explicit M8 recoveries is exhausted")

    recovery_root = _contained(attempt, Path("recoveries"))
    plans_dir, results_dir = recovery_root / "plans", recovery_root / "results"
    for directory in (recovery_root, plans_dir, results_dir):
        if directory.exists() and (directory.is_symlink() or not directory.is_dir()):
            raise LocalCycleError("recovery evidence path is unsafe")
        directory.mkdir(parents=True, exist_ok=True)
    plan_files = sorted(plans_dir.glob("recovery-*.json"))
    result_files = sorted(results_dir.glob("recovery-*.json"))
    if any(path.is_symlink() or not path.is_file() for path in (*plan_files, *result_files)):
        raise LocalCycleError("recovery evidence contains an unsafe entry")
    if result_files and json.loads(result_files[-1].read_text(encoding="utf-8")).get("status") == "complete":
        raise LocalCycleError("the recovery chain already completed")
    used_receipts = {
        json.loads(path.read_text(encoding="utf-8")).get("failed_receipt_id")
        for path in plan_files
    }
    # A new schema-bound repair may reuse the latest failed receipt once when
    # its preceding v2 compact-prompt recovery was blocked. The request hash
    # changes with the bounded v3 payload schema; the old receipt stays immutable.
    reusable_failed_receipt = None
    if plan_files and result_files:
        prior_plan = json.loads(plan_files[-1].read_text(encoding="utf-8"))
        prior_result = json.loads(result_files[-1].read_text(encoding="utf-8"))
        if (prior_plan.get("repair") == "compact-routed-m8-prompt-v2"
                and prior_result.get("status") == "blocked"):
            reusable_failed_receipt = prior_plan.get("failed_receipt_id")
    failure = _eligible_schema_failure(
        attempt, run_id, registry, budget_status,
        used_receipts - ({reusable_failed_receipt} if reusable_failed_receipt else set()),
    )
    if failure is None:
        raise LocalCycleError("no new reconciled schema-invalid receipt exactly at the output ceiling")

    backend = LocalOpenAICompatibleBackend(
        project_root=attempt,
        structured_output_dialect=OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
    )
    runtime = InferenceRuntime(attempt, ledger, registry, {"local_openai_compatible": backend})
    preflight_report = runtime.preflight()
    if any(not item.get("ready") for item in preflight_report.get("targets", {}).values()):
        raise LocalCycleError("local backends are not ready for the bound recovery route")

    original_outcome_hash = _hash_bytes(original_outcome_bytes)
    recovery_number = len(plan_files) + 1
    pending_extension = None
    wall_extensions = sum(
        1 for event in ledger.read_events()
        if event.get("event_type") == "LIMITS_EXTENDED"
        and "deadline_at" in event.get("payload", {})
    )
    if wall_extensions < MAX_EXPLICIT_WALL_EXTENSIONS:
        pending_extension = ledger.extend_recovery_runtime(
            approval_reference=f"human-authorized-recovery:{attempt_id}",
        )
    deadline_dt = datetime.fromisoformat(ledger.deadline_at.replace("Z", "+00:00"))
    max_wall = ledger.limits.max_wall_time_seconds
    if (type(max_wall) is not int or datetime.now(timezone.utc) >= deadline_dt
            or (datetime.now(timezone.utc) - created_dt).total_seconds() >= max_wall):
        raise LocalCycleError("bounded recovery deadline or wall-time limit is exhausted")
    runtime_start = time.monotonic()
    current_failure = failure

    def guard() -> None:
        _require_no_stop(ROOT)
        _require_no_stop(attempt)
        now = datetime.now(timezone.utc)
        if now >= deadline_dt or (now - created_dt).total_seconds() >= max_wall:
            raise LocalCycleError("original run deadline or wall-time limit reached")
        if time.monotonic() - runtime_start >= max_wall:
            raise LocalCycleError("recovery wall-time limit reached")

    while True:
        guard()
        if recovery_number > 7:
            raise LocalCycleError("the recovery-call extension ceiling is exhausted")
        approval_reference = f"human-authorized-recovery:{attempt_id}"
        extension_event = pending_extension or ledger.extend_call_limit(approval_reference=approval_reference)
        pending_extension = None
        recovery_id = f"recovery-{recovery_number:04d}"
        recovery_plan = {
            "schema_version": "1.0.0",
            "recovery_id": recovery_id,
            "attempt_id": attempt_id,
            "run_id": run_id,
            "original_plan_sha256": original_plan_hash,
            "original_outcome_sha256": original_outcome_hash,
            "failed_receipt_id": current_failure["receipt_id"],
            "failed_receipt_hash": current_failure["receipt_hash"],
            "failed_task_id": current_failure["task_id"],
            "failed_prompt_hash": current_failure["prompt_hash"],
            "model": current_failure["model"],
            "repair": "routed-m8-v6-native-ollama-think-off",
            "api_mode": "ollama_native_chat",
            "effective_endpoint": ENDPOINT.replace("/v1/chat/completions", "/api/chat"),
            "think": False,
            "budget_extension_event_hash": extension_event["event_hash"],
            "effective_deadline_at": ledger.deadline_at,
            "effective_max_wall_time_seconds": ledger.limits.max_wall_time_seconds,
            "runtime_extension_seconds": 3600 if "deadline_at" in extension_event["payload"] else 0,
            "calls_before": budget_status["calls"],
            "calls_after_limit_extension": ledger.limits.max_calls,
            "limits_unchanged": ["total_tokens", "per_cycle_tokens", "per_department_tokens",
                "per_role_tokens", "per_model_tokens", "max_concurrent_children",
                "max_retries", "max_cycles", "max_extra_judgments",
                "external_cost_microunits", "provider", "remote", "paid",
                "loopback_host", "model"],
            "authorization_reference": approval_reference,
            "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        recovery_plan_path = plans_dir / f"{recovery_id}.json"
        recovery_result_path = results_dir / f"{recovery_id}.json"
        if recovery_plan_path.exists() or recovery_result_path.exists():
            raise LocalCycleError("recovery identity already exists")
        _atomic_json(recovery_plan_path, recovery_plan)
        used_receipts.add(current_failure["receipt_id"])
        if (not events or events[-1].get("event_hash") != DurableStore(attempt).read_events(run_id)[-1].get("event_hash")):
            raise LocalCycleError("canonical gate evidence changed before recovery")

        judge = registry.target("juror")
        jury_context_variants = ((registry.target("juror-32k"),)
                                 if "juror-32k" in registry.targets else ())
        repair_state = {
            "prompt_hash": current_failure["prompt_hash"], "number": recovery_number,
            "attempted_prompt_hashes": set(),
        }

        def prepare_request(request: Any) -> Any:
            # A prompt-version repair naturally creates a new identity. If the
            # compact prompt itself later hits the cap, change only that failed
            # task identity so valid prior M8 receipts remain replayable.
            if request.prompt_hash == repair_state["prompt_hash"]:
                request = replace(request, task_id=f"{request.task_id}-recovery-{repair_state['number']:04d}")
            repair_state["attempted_prompt_hashes"].add(request.prompt_hash)
            return _admit_structured_request(attempt, request, judge, jury_context_variants)

        options = {
            "run_id": run_id, "cycle_id": 0, "producer_target": "producer", "live": True,
            "max_output_tokens": judge.max_output_tokens,
            "prepare_request": prepare_request,
        }
        jurors = {name: RoutedJurorAdapter(attempt, runtime, juror_id=name, **options)
                  for name in ("juror-math", "juror-contrib", "juror-clarity")}
        meta = RoutedMetaReviewerAdapter(attempt, runtime, routing_role_id="S10", **options)
        try:
            outcome = _complete_cycle(attempt, run_id, candidate_id, report_locator,
                                      jurors, meta, judge.model, guard)
        except Exception as error:
            result = {"status": "blocked", "recovery_id": recovery_id,
                      "run_id": run_id, "stage": type(error).__name__, "cause": str(error),
                      "inspection": f"python3 scripts/local_loopback_full_cycle.py status --attempt-id {attempt_id}"}
            _atomic_json(recovery_result_path, result)
            current_status = ledger.status(current_cycle=0, read_only=True)
            next_failure = _eligible_schema_failure(attempt, run_id, registry, current_status, used_receipts)
            if (next_failure is None or next_failure["receipt_id"] == current_failure["receipt_id"]
                    or next_failure["prompt_hash"] in repair_state["attempted_prompt_hashes"]
                    or recovery_number >= 7 or current_status["open_reservations"] != 0):
                return result
            used_receipts.add(current_failure["receipt_id"])
            current_failure = next_failure
            recovery_number += 1
            budget_status = current_status
            continue
        outcome = {**outcome, "recovery_id": recovery_id,
                   "original_plan_sha256": original_plan_hash,
                   "original_outcome_sha256": original_outcome_hash}
        _atomic_json(recovery_result_path, outcome)
        return outcome


@contextmanager
def _execution_lock(attempt: Path):
    path = _contained(attempt, Path("execution.lock"))
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(descriptor, "r+b") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise LocalCycleError("attempt execution lock is unsafe")
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise LocalCycleError("attempt execution is already active") from error
        yield


def run(attempt_id: str, *, human_authorized: bool = False, deadline: str | None = None,
        synthetic_article: bool = False, approved_plan_sha256: str | None = None,
        experiment_directory: Path | None = None, registration_sha256: str | None = None) -> dict[str, Any]:
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    direct_start = plan.get("authorization_reference") == f"run-command:{attempt_id}"
    if not direct_start and (human_authorized is not True or not deadline):
        raise LocalCycleError("run requires explicit human authorization and UTC deadline")
    auto_deadline = deadline is None
    context_only = plan.get("inference_selection", {}).get("context_only") is True
    if auto_deadline and not context_only:
        seconds = plan["limits"]["max_wall_seconds"]
        if type(seconds) is not int or not 0 < seconds <= 2**31 - 1:
            raise LocalCycleError("plan wall-time allowance is invalid")
        deadline = (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat()
    try:
        parsed_deadline = None if deadline is None else datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        if parsed_deadline is not None and (parsed_deadline.utcoffset() is None
                or parsed_deadline.utcoffset().total_seconds() != 0 or parsed_deadline <= datetime.now(timezone.utc)):
            raise ValueError("deadline must be future UTC")
    except (ValueError, OverflowError) as error:
        raise LocalCycleError("deadline must be a future UTC timestamp") from error
    if "experiment" in plan or experiment_directory is not None or registration_sha256 is not None:
        from amkl_study import Study
        from amkl_study_inputs import StudyError, safe

        if experiment_directory is None or registration_sha256 is None or synthetic_article:
            raise LocalCycleError("material AMKL run needs the externally sealed registration")
        try:
            with _execution_lock(safe(experiment_directory)):
                study = Study(experiment_directory, registration_sha256, attempt.parent)
                study.check(attempt, study.cells[attempt_id])
                order = study.doc["execution_order"]
                if any(_contained(attempt.parent, Path(item) / "execution-started.json").exists()
                       for item in order[order.index(attempt_id) + 1:]):
                    raise LocalCycleError("material AMKL run violates the registered order")
                journal = _contained(study.admissions, Path(attempt_id + ".json"))
                if journal.exists():
                    raise LocalCycleError("a material admission already exists")
                return _admitted_run(attempt, plan, parsed_deadline, deadline, False, approved_plan_sha256,
                                     journal, auto_deadline=auto_deadline)
        except (StudyError, KeyError, OSError) as error:
            raise LocalCycleError(f"material AMKL admission failed: {error}") from error
    return _admitted_run(attempt, plan, parsed_deadline, deadline, synthetic_article, approved_plan_sha256,
                         auto_deadline=auto_deadline)


def _admitted_run(attempt, plan, parsed_deadline, deadline, synthetic_article, approved_plan_sha256,
                  journal=None, *, auto_deadline=False):
    attempt_id = attempt.name
    settings = _amkl_settings(attempt, plan)
    direct_start = plan.get("authorization_reference") == f"run-command:{attempt_id}"
    configured = "inference_selection" in plan
    if (attempt / "outcome.json").exists():
        raise LocalCycleError("attempt already has a terminal outcome record; inspect status")
    if not configured and not direct_start:
        if approved_plan_sha256 is not None:
            raise LocalCycleError("plan hash approval applies to configured AMKL inference")
        preflight(attempt_id)
        return _run(attempt, plan, settings, parsed_deadline, deadline, synthetic_article)
    with _execution_lock(attempt):
        started_path = _contained(attempt, Path("execution-started.json"))
        if started_path.exists() or (attempt / "outcome.json").exists():
            raise LocalCycleError("configured attempt already started; inspect or reconcile its ledger")
        frozen = plan_digest(attempt)
        if approved_plan_sha256 != frozen and (not direct_start or approved_plan_sha256 is not None):
            raise LocalCycleError("configured AMKL inference requires approval of the exact plan SHA-256")
        if "experiment" in plan:
            from amkl_study_inputs import attempt_inputs, implementation, pristine

            if (synthetic_article or plan["experiment"]["inputs"] != attempt_inputs(attempt)
                    or plan["experiment"]["implementation"] != _hash_bytes(_canonical(implementation(ROOT)))):
                raise LocalCycleError("material AMKL inputs or implementation changed before execution")
            pristine(attempt)
        if plan.get("capture_raw_responses") is True and synthetic_article:
            raise LocalCycleError("pilot raw response capture requires the registered source")
        readiness = preflight(attempt_id)
        if configured and not readiness["configuration_ready"]:
            blockers = sorted({blocker for target in readiness["targets"].values()
                               for blocker in target.get("blockers", ())})
            if blockers:
                if "cycle_policy" in plan and blockers == ["credential_missing"]:
                    raise TerminalInputRejected("credential")
                raise LocalCycleError(f"configured inference preflight blocked ({', '.join(blockers)})")
            catalog = readiness.get("gateway_catalog")
            if "cycle_policy" in plan and catalog:
                status = luna_catalog_status(catalog)
                if status == "missing_or_ambiguous_model":
                    planned = set(plan["models"].values())
                    missing = tuple(sorted(planned - set(catalog["listed_models"])))
                    raise TerminalInputRejected("models", models=missing)
                if rejection := _terminal_gateway_rejection(status):
                    raise rejection
                raise LocalCycleError(f"configured gateway catalog is unavailable ({status})")
            raise LocalCycleError("a configured inference credential is unavailable")
        if (readiness.get("plan_sha256", frozen) != frozen or plan_digest(attempt) != frozen
                or _read_plan(attempt) != plan):
            raise LocalCycleError("configured attempt plan changed before start")
        if configured:
            _check_ollama_digests(*ModelRegistry.from_project(attempt).targets.values())
        stamp = datetime.now(timezone.utc)
        if parsed_deadline is not None and parsed_deadline <= stamp:
            raise LocalCycleError("authorization deadline reached before attempt start")
        if plan["limits"]["max_wall_seconds"] is not None:
            registered_deadline = stamp + timedelta(seconds=plan["limits"]["max_wall_seconds"])
            if "experiment" in plan and not auto_deadline and registered_deadline > parsed_deadline:
                raise LocalCycleError("authorization window is shorter than the registered attempt budget")
            if auto_deadline or registered_deadline < parsed_deadline:
                parsed_deadline = registered_deadline
                deadline = registered_deadline.isoformat()
        admission = {"plan_sha256": frozen, "deadline": deadline}
        if "experiment" in plan:
            admission["started_at"] = stamp.isoformat()
        _atomic_json(started_path, admission)
        if journal is not None:
            _atomic_json(journal, admission)
        return _run(attempt, plan, settings, parsed_deadline, deadline, synthetic_article)


def _run(attempt, plan, settings, parsed_deadline, deadline, synthetic_article):
    attempt_id = attempt.name
    configured = "inference_selection" in plan
    manuscript_review = manuscript_review_enabled(attempt)
    started = time.monotonic()
    material = "experiment" in plan
    timing = PhaseClock(reactivation=material) if settings is not None else None
    phase = timing.phase if timing is not None else nullcontext
    frozen_plan = plan_digest(attempt) if configured or timing is not None else None
    cycle_policy = _frozen_cycle_policy(plan)
    if cycle_policy is None and manuscript_review:
        cycle_policy = CyclePolicy(plan["limits"]["max_cycles"])
    progress = CycleProgress(cycle_policy) if cycle_policy is not None else None
    interrupted = {"value": False}

    def on_sigint(_signum: int, _frame: Any) -> None:
        interrupted["value"] = True

    def guard() -> None:
        _require_no_stop(ROOT)
        _require_no_stop(attempt)
        wall_limit = plan["limits"]["max_wall_seconds"]
        if (interrupted["value"] or (wall_limit is not None and time.monotonic() - started >= wall_limit)
                or (parsed_deadline is not None and datetime.now(timezone.utc) >= parsed_deadline)):
            raise LocalCycleError("execution interrupted or deadline reached")

    source = plan.get("source")
    source_hash = source.get("sha256") if isinstance(source, Mapping) else None
    if not isinstance(source_hash, str) or re.fullmatch(r"[a-f0-9]{64}", source_hash) is None:
        raise LocalCycleError("run plan source hash is invalid")
    previous = signal.signal(signal.SIGINT, on_sigint)
    # M3 binds the run identifier to immutable input bytes, so the identity is
    # known even when SOURCE_READY cannot form.
    run_id: str | None = "ingest-" + source_hash
    dispatch_directory = _contained(ROOT, Path("runtime/model-dispatch"))

    # ADR-135: a width of 1 (every plan without the field) keeps the serial schedule.
    lanes = Lanes(_concurrency(plan.get("inference_selection") or {}))

    @contextmanager
    def dispatch(model, *, role=None):
        def log_wait():
            StructuredLogger(attempt, run_id).emit("inference_waiting_model", {
                "model": model, "role_id": role, "cycle_id": cycle,
            })

        with ExitStack() as stack:
            with lanes.waiting():
                stack.enter_context(wait_for_model(dispatch_directory, model, guard, on_wait=log_wait,
                                                   slots=lanes.width))
            yield
    orchestrator: Orchestrator | None = None
    cycle = 0
    timings: list[dict[str, Any]] = []
    publication_timing = None
    monitor = maintenance_harness.Maintenance(attempt, plan) if maintenance_harness.authorized(plan) else None
    ledger = champion_path = challenger = report = synthesis = state = None
    pipe = None
    def mark(stage, status="started", *, role=None):
        if monitor is not None:
            monitor.tick(stage, cycle, status, role=role)

    def record_timing(result):
        if timing is None or len(timings) != cycle:
            return
        phases = timing.finish_cycle()
        tip = result.get("audit", {}).get("event_tip_sha256")
        if tip is None:
            try:
                events = DurableStore(attempt, read_only=True).read_events(run_id)
                tip = events[-1]["event_hash"] if events else None
            except (OSError, StoreError):
                # A failed integrity read must not replace the original failure.
                tip = None
        timings.append({"cycle_id": cycle, "status": result["status"],
                        "event_tip_sha256": tip, "phase_ns": phases,
                        "formal_publication": publication_timing})

    def publish_cycle_progress(result, metrics):
        snapshot = {"version": 1, "run_id": run_id, "plan_sha256": frozen_plan, **metrics}
        snapshot["sha256"] = _hash_bytes(_canonical(snapshot))
        _atomic_config(_contained(attempt, CYCLE_PROGRESS), _canonical(snapshot) + b"\n")
        result["cycle_progress"] = snapshot

    def publish_outcome(result):
        record_timing(result)
        if timing is not None:
            measured = {"version": 3 if material else 2, "run_id": run_id, "plan_sha256": frozen_plan,
                        "policy_sha256": settings.fingerprint, "cycles": timings}
            result["amkl_timing"] = {**measured, "sha256": identity(measured)}
        _atomic_json(attempt / "outcome.json", result)
        return result

    try:
        mark("ingestion")
        _require_no_stop(ROOT)
        _require_no_stop(attempt)
        latex_source = plan.get("source_copies") is not None
        m3 = ingest(attempt) if latex_source else ingest_legacy_pdf(attempt)
        if m3["run_id"] != run_id:
            raise LocalCycleError("M3 run identity differs from the frozen input")
        if latex_source and any(m3["source_copies"].get(name) != descriptor
                               for name, descriptor in plan["source_copies"].items()):
            raise LocalCycleError("M3 LaTeX copies differ from the frozen plan")
        policy = ExecutionPolicy.from_project(attempt)
        adapter = DualExecutionAdapter(attempt, run_id, policy)
        if synthetic_article:
            baseline = _contained(attempt, Path("versions/champion/v0000/latex-source/paper.tex"))
            _regular(baseline, label="synthetic article source")
            if baseline.read_text(encoding="utf-8") != BASE_SOURCE:
                raise LocalCycleError("synthetic article source differs from fixed fixture")
        orchestrator_type = _SyntheticOrchestrator if synthetic_article else Orchestrator
        orchestrator = orchestrator_type(attempt, adapter=adapter)
        asyncio.run(orchestrator.bootstrap(attempt / (TEX_INPUT if latex_source else PDF_RELATIVE)))
        state = asyncio.run(orchestrator.status(run_id))
        if manuscript_review:
            review_claim, review_impact, review_planner = _activation_inputs(
                attempt, run_id, state.get("base_hash"), synthetic_article=False,
            )
            review_impact = replace(review_impact, roles=("W11", "W21", "W22", "W31", "W41", "W51"), severity=100)
        elif settings is None:
            _persist_activation(attempt, run_id, state.get("base_hash"), synthetic_article=synthetic_article)
        else:
            if (not synthetic_article and (settings.targets or settings.reductions)
                    and settings.source_claim is None):
                raise LocalCycleError("AMKL targets require a declared scientific source claim")
            amkl_claim, amkl_impact, amkl_planner = _activation_inputs(
                attempt, run_id, state.get("base_hash"), synthetic_article=synthetic_article,
                amkl=True, source_claim=settings.source_claim)
        claim_id = None
        if synthetic_article:
            (claim_id,) = Blackboard(attempt).claims(run_id)
        ledger = BudgetLedger.from_project(
            attempt, run_id, profile=PROFILE, deadline_at=deadline, clock=_RunClock(),
        )
        approval = plan["authorization_reference"] + (f":{frozen_plan}" if configured else "")
        scope = plan.get("inference_selection", {})
        token_limit = plan["limits"]["max_tokens"] if scope.get("gateway_endpoint") == LUNA_20128_ENDPOINT else None
        _authorize(ledger, approval, token_limit=token_limit,
                   amkl_policy_sha256=settings.fingerprint if settings else None)
        registry = ModelRegistry.from_project(attempt)
        runtime = InferenceRuntime(
            attempt, ledger, registry, _backends(attempt, registry),
            raw_response_plan_sha256=frozen_plan if plan.get("capture_raw_responses") is True else None,
            skip_luna_catalog=plan.get("skip_luna_catalog", False),
        )
        execute = runtime.execute
        runtime.awaiting_response = lanes.sending

        def guarded_execute(request: Any, **kwargs: Any) -> dict[str, Any]:
            guard()
            if configured:
                target_id, = registry.role_routes[request.effective_routing_role_id]["targets"]
                target = registry.target(target_id)
                before = _check_ollama_digests(target)
            if request.actor_kind != "evaluator":
                if claim_id is not None:
                    request = _synthetic_worker_prompt(request, claim_id, formal=settings is not None)
                if configured and registry.generation is None:
                    request = _admit_structured_request(attempt, request, registry.target(target_id))
                elif not configured:
                    variants = ((registry.target("producer-32k"),)
                                if "producer-32k" in registry.targets else ())
                    request = _admit_structured_request(attempt, request, registry.target("producer"), variants)
            try:
                role = request.role_id if request.actor_kind != "evaluator" else None
                if role:
                    mark("workers", role=role)
                result = execute(request, **kwargs, wait_for_dispatch=lambda model: dispatch(model, role=role))
            except InferenceBackendError as error:
                if role:
                    mark("workers", "failed", role=role)
                if progress is not None:
                    rejection = _terminal_gateway_rejection(error.detail, model=target.model, sent=error.sent)
                    if rejection is not None:
                        raise rejection from error
                if configured:
                    error.target_model = target.model
                raise
            except InferenceSchemaRejected:
                # The role loses its answer, the run goes on: deliver this in the serial order too.
                if role:
                    lanes.settle()
                raise
            if role:
                mark("workers", "finished", role=role)
                lanes.settle()
            if material and result["receipt"] is not None:
                after = _check_ollama_digests(target)
                receipt = result["receipt"]
                observations = _contained(attempt, Path("state/model-observations"))
                if not observations.exists():
                    observations.mkdir()
                    _fsync_directory(observations.parent)
                _atomic_json(observations / (receipt["call_id"] + ".json"), {
                    "plan_sha256": frozen_plan, "receipt_sha256": receipt["receipt_hash"],
                    "before": before, "after": after,
                })
            return result

        runtime.execute = guarded_execute
        runtime_preflight = runtime.preflight()
        if configured and not all(item["ready"] for item in runtime_preflight["targets"].values()):
            raise LocalCycleError("configured inference targets are unavailable")
        _atomic_json(attempt / "runtime-preflight.json", runtime_preflight)
        def feedback_guard():
            guard()
            lanes.check()

        feedback = PreJuryFeedback(attempt, feedback_guard) if plan.get("prejury_returns") is True else None
        handoff = plan.get("maintenance_handoff")
        controller = DualExecutionController(attempt, policy, registry, feedback=feedback, maintenance_handoff=handoff)
        extensions = CycleExtensions.from_project(attempt, run_id) if _frozen_extensions(attempt, plan) else None
        harness = RoleHarness(attempt, tasks=extensions and extensions.tasks,
                              saturation=extensions and extensions.saturation) if manuscript_review else None
        prior_rejected_gates: tuple[str, ...] = ()
        cycle_ceiling = plan["limits"]["max_cycles"] if settings or manuscript_review else 1
        for cycle in (count() if cycle_ceiling is None else range(cycle_ceiling)):
            mark("cycle")
            guard()
            challenger = report = synthesis = None
            publication_timing = None
            champion = "v0000"
            mark("workers")
            corrective_roles = {
                "latex_compile_safe": "W51", "references_labels": "W51",
                "render": "W52", "pdf_valid": "W53", "correctness_math": "W31",
            }
            if settings is None:
                if manuscript_review:
                    current_base_hash = state.get("base_hash")
                    if cycle:
                        from article_loop.amkl.operational import _champion

                        _, current_base_hash = _champion(attempt, run=run_id)
                        board = Blackboard(attempt)
                        updated = {key: value for key, value in review_claim.items() if key != "claim_id"}
                        updated["last_validated_cycle"] = cycle
                        if updated["source_hash"] != current_base_hash:
                            updated["source_hash"] = current_base_hash
                            updated["supersedes"] = review_claim["claim_id"]
                        review_claim = board.append(run_id, "claims", updated)
                        review_impact = replace(review_impact, claims=(review_claim["claim_id"],))
                    roles = {*review_impact.roles, *(corrective_roles[gate] for gate in prior_rejected_gates)}
                    if cycle:
                        prior_children = state["children_by_cycle"].get(str(cycle - 1), {})
                        roles.update(role for role, child in prior_children.items()
                                     if role.startswith("W") and child["status"] == "FAILED")
                    extra_roles = {}
                    if extensions is not None:
                        roles, extra_roles = extensions.plan(current_base_hash, roles)
                    activation = review_planner.plan(cycle_id=cycle, extensions=extra_roles,
                                                     impact=replace(review_impact, roles=tuple(sorted(roles))))
                    activation.write_activation_map(attempt / "state/blackboard" / run_id / f"activation-c{cycle:04d}.json")
                state = asyncio.run(orchestrator.run_cycle(run_id=run_id, cycle_id=cycle, allow_test_doubles=False))
                if state["paused"]:
                    raise LocalCycleError("M5 paused the cycle")
                orchestrator.begin_worker_phase(run_id)
                champion = state.get("champion", "v0000")
                champion_path = attempt / "versions/champion" / champion
                if cycle == 0 and handoff:
                    maintenance_harness.check_source(handoff, champion_path)
                producers = ("S30", "S10", "S40", "S50") if manuscript_review else (
                    department for department in DEPARTMENTS if department != "S20"
                )
                schedule = [(department, None) for department in producers]
                schedule.extend([("S20", ("W23",)), ("S20", REVIEWERS)])

                def skip_empty_review(role, task):
                    return empty_review_proposal(role, cycle, task["base_hash"], task["prompt_version"])

                def run_workers(department, workers, local_output=None):
                    manager = adapter.department_adapter(state["children"][department])
                    asyncio.run(controller.execute_routed_department(
                        orchestrator, run_id, department, manager, runtime, live=True,
                        allow_test_doubles=False, consolidate=False, worker_order=workers, local_output=local_output,
                        extra_context=harness.context if harness is not None else None))

                overlap = manuscript_review and lanes.width > 1
                worker_status = lambda: asyncio.run(orchestrator.status(run_id))  # noqa: E731
                assigned = None
                if extensions is not None:
                    assigned = extensions.idle
                    if "S70" in state["activation"]:
                        guard()
                        lanes.run([partial(run_workers, "S70", (role,)) for role in EXTENSION_CHILDREN["S70"]
                                   if state["activation"][role] != "FREEZE"])
                    extensions.assign(orchestrator, worker_status(), champion)
                    if extensions.expanding:
                        guard()
                        extensions.expand(orchestrator, worker_status, champion,
                                          lambda role, output: run_workers("S60", (role,), output))
                if overlap:
                    # No worker of a phase reads another's answer, so only their waits overlap.
                    guard()
                    state = asyncio.run(orchestrator.status(run_id))
                    lanes.run([partial(run_workers, department, (role,), assigned) for department in producers
                               if state["activation"][department] != "FREEZE"
                               for role in ALL_CHILDREN[department] if state["activation"].get(role) != "FREEZE"])
                    del schedule[:len(producers)]

                for department, workers in schedule:
                    if not manuscript_review and (interrupted["value"] or time.monotonic() - started >= MAX_WALL_SECONDS):
                        _checkpoint(orchestrator, run_id, reason="SIGINT" if interrupted["value"] else "wall_time_limit", attempt=attempt)
                        return _read_plan(attempt) | {"run_id": run_id, "status": "paused"}
                    guard()
                    state = asyncio.run(orchestrator.status(run_id))
                    local_output = assigned
                    if workers == REVIEWERS:
                        local_output = None
                        view = freeze_requests(orchestrator, state, champion_path)
                        if manuscript_review and not view["requests"]:
                            local_output = skip_empty_review
                    if state["activation"][department] == "FREEZE":
                        continue
                    if overlap and workers == REVIEWERS and local_output is None:
                        lanes.run([partial(run_workers, department, (role,)) for role in REVIEWERS])
                    else:
                        run_workers(department, workers, local_output)
                state = asyncio.run(controller.close_routed_departments(
                    orchestrator, run_id, champion_path, guard=guard))
            else:
                if cycle:
                    # A PROMOTE rebinds claims to the new champion from M10/M7
                    # evidence; a blocked source claim stops the attempt.
                    revalidation = revalidate_claims(attempt, run_id, cycle)
                    try:
                        (source_claim_id,) = require_claims(revalidation, [amkl_claim["claim_id"]]).values()
                    except IntegrityError as error:
                        raise LocalCycleError("source claim cannot be reused after the promotion") from error
                    board = Blackboard(attempt)
                    amkl_claim = board.claims(run_id)[source_claim_id]
                    amkl_impact = (replace(amkl_impact, claims=(source_claim_id,)) if synthetic_article
                                   else board.impact(run_id, [source_claim_id]))
                formal = OperationalAMKL(ledger, settings, cycle, guard, phase=phase, material_timing=material)
                cycle_impact = amkl_impact
                if prior_rejected_gates:
                    roles = {*cycle_impact.roles, *(corrective_roles[gate] for gate in prior_rejected_gates)}
                    cycle_impact = replace(cycle_impact, roles=tuple(sorted(roles)))
                bound = formal.prepare(orchestrator, impact=cycle_impact, planner=amkl_planner)
                champion = bound["champion"]
                if cycle == 0 and handoff:
                    maintenance_harness.check_source(handoff, attempt / "versions/champion" / champion)
                if cycle:
                    board = Blackboard(attempt)
                    claim = board.claims(run_id)[amkl_claim["claim_id"]]
                    if bound["base_hash"] != claim["source_hash"]:
                        raise LocalCycleError("source claim is not bound to the planned champion")
                    board.append(run_id, "claims", {**claim, "last_validated_cycle": cycle})
                timing.switch("generation")
                require_target_submission = (ledger.observe_cost_only and settings.experiment is None
                                             and not scope.get("context_only")
                                             and plan.get("math_evidence_policy_sha256") is not None)
                state, _ = asyncio.run(formal.dispatch(
                    orchestrator, controller, runtime, live=True,
                    require_target_submission=require_target_submission,
                    formal_revisions=plan.get("formal_revisions", 0),
                    formal_cooperation=plan.get("formal_cooperation", False),
                ))
            guard()
            mark("synthesis")
            champion_path = attempt / "versions/champion" / champion
            if cycle == 0 and handoff is not None and handoff["role"] not in state["receipts"]:
                raise LocalCycleError("o worker da devolução não entregou outra proposta")
            pipe = M7Pipeline(attempt)
            # ADR-067: a proposal whose target is not an admissible champion path
            # is rejected and kept as evidence; it does not end the attempt.
            screened = pipe.screen_proposals(state["receipts"], run_id=run_id, champion=attempt / "versions/champion" / champion)
            synthesis = pipe.synthesize(state["receipts"], run_id=run_id, rejections=screened)
            if cycle == 0 and handoff is not None and not any(
                    proposal["role_id"] == handoff["role"]
                    and proposal["patch_or_operations"]["kind"] != "no_op"
                    for proposal in pipe._frozen_proposals(synthesis)):
                raise LocalCycleError("a nova contribuição do worker devolvido não entrou na síntese")
            if synthetic_article:
                _check_synthetic_operations(pipe._frozen_proposals(synthesis))
            store = DurableStore(attempt)
            synthesis_event = pipe.record_synthesis(store, synthesis)
            if timing is not None:
                publication_timing = {
                    "event_sha256": synthesis_event["event_hash"],
                    "publication_sha256": synthesis_event["payload"]["amkl_publication_sha256"],
                    "phase_ns": timing.sample(),
                }
            candidate = pipe.build(synthesis, attempt / "versions/champion" / champion)
            pipe.record_candidate(store, candidate)
            if timing is not None:
                timing.switch("verification")
            mark("gates")
            if synthetic_article:
                guard()
                verify_synthetic_candidate(attempt / "versions/challengers" / candidate["candidate_id"])
            if settings is not None and plan.get("math_evidence_policy_sha256") is not None:
                # ADR-049: certified registered targets become Lean-kernel
                # evidence; uncertified claims keep the hard gate closed.
                attest_formal_claims(attempt / "versions/challengers" / candidate["candidate_id"])
            challenger = attempt / "versions/challengers" / candidate["candidate_id"]
            report = run_gates(challenger)
            try:
                pipe.record_gates(store, report["report_locator"])
            except SynthesisError as error:
                # A failed hard scientific gate is canonical evidence.  It cannot
                # advance to jury/decision without fabricated math verification.
                outcome = {"status": "gates_failed", "run_id": run_id, "candidate_id": candidate["candidate_id"], "gate_report_locator": report["report_locator"], "gate_report_hash": report["report_hash"], "cause": str(error), "state": DurableStore(attempt).snapshot(run_id)["state"], "inspection": "python3 scripts/local_loopback_full_cycle.py status --attempt-id " + attempt_id}
                if not (manuscript_review and progress is not None and ledger.context_only):
                    break
                guard()
                ledger.assert_new_inference_permitted()
                if ledger.status(read_only=True, current_cycle=cycle)["open_reservations"]:
                    break
                try:
                    rejection = pipe.record_rejected_cycle(store, report["report_locator"])
                except SynthesisError:
                    break
                outcome["state"] = rejection["state_to"]
                outcome["rejection_event_sha256"] = rejection["event_hash"]
                prior_rejected_gates = tuple(
                    gate["gate_id"] for gate in report["gates"] if not gate["passed"]
                )
                controller.prior_rejected_gates = prior_rejected_gates
                record_timing(outcome)
                metrics = progress.reject(cycle, rejection)
                if extensions is not None:
                    metrics["stop_reasons"] += extensions.finish(orchestrator, state, "CANDIDATE_REJECTED", champion)
                publish_cycle_progress(outcome, metrics)
                if metrics["stop_reasons"]:
                    break
                continue
            if timing is not None:
                timing.switch("review")
            mark("jury")
            if configured:
                support = (load_proof_support(attempt, "W31")
                           if support_digest_key("W31") in plan else None)
                appendix_enabled = (load_policy(attempt) or {}).get("certified_appendix", False)
                formal_evidence = (blind_lean_evidence(attempt, report["report_locator"])
                                   if appendix_enabled or (support and "manuscript" in support) else None)
                from article_loop.policy import load_policy as load_decision_policy

                jurors, meta, families = _configured_review(
                    attempt, runtime, cycle, plan["inference_selection"], formal_evidence=formal_evidence,
                )
                decision_policy, _ = load_decision_policy(attempt)
                extra_limit = (
                    decision_policy["extra_judgment_limit"]
                    if ledger.limits.max_extra_judgments is None
                    else min(decision_policy["extra_judgment_limit"], ledger.limits.max_extra_judgments)
                )
                extra_jurors, extra_meta = None, None
                if extra_limit > 0:
                    extra_jurors, extra_meta, _ = _configured_review(
                        attempt, runtime, cycle, plan["inference_selection"],
                        formal_evidence=formal_evidence, extra_judgment=True,
                    )

                def _can_extra_judge() -> bool:
                    try:
                        ledger.assert_new_inference_permitted()
                        status = ledger.status(read_only=True, current_cycle=cycle)
                    except Exception:
                        return False
                    if status.get("open_reservations"):
                        return False
                    balance = status.get("balance", {})
                    remaining_calls = balance.get("max_calls")
                    if remaining_calls is not None and remaining_calls < 7:
                        return False
                    remaining_extra = balance.get("max_extra_judgments")
                    if remaining_extra is not None and remaining_extra < 1:
                        return False
                    return True

                outcome = _complete_cycle(
                    attempt, run_id, candidate["candidate_id"], report["report_locator"],
                    jurors, meta, families, guard, cycle_id=cycle, phase=phase,
                    extra_judgment_limit=extra_limit,
                    extra_jurors=extra_jurors,
                    extra_meta=extra_meta,
                    can_extra_judge=_can_extra_judge if extra_limit > 0 else None,
                    after_jury=lambda: mark("post_jury"),
                    run_jurors=lanes.run if lanes.width > 1 else None,
                )
            else:
                outcome = _legacy_review(attempt, runtime, cycle, candidate, report, guard, phase)
            record_timing(outcome)
            if outcome["status"] != "complete":
                break
            mark("complete", "finished")
            prior_rejected_gates = controller.prior_rejected_gates = ()
            if progress is not None:
                metrics = progress.finish(cycle, outcome)
                if extensions is not None:
                    metrics["stop_reasons"] += extensions.finish(orchestrator, state, outcome["action"], champion)
                publish_cycle_progress(outcome, metrics)
                if metrics["stop_reasons"]:
                    break
    except Exception as error:
        recoverable = not configured and not isinstance(error, AMKLTargetSubmissionMissing)
        cause, correction = _blocked_cause(error)
        outcome = {"status": "blocked", "run_id": run_id, "stage": type(error).__name__, "cause": cause, "recoverable": recoverable, "inspection": "python3 scripts/local_loopback_full_cycle.py status --attempt-id " + attempt_id}
        if correction is not None:
            outcome["terminal_correction"] = correction
        if orchestrator is not None and run_id is not None:
            try:
                outcome["orchestration"] = asyncio.run(orchestrator.status(run_id))
            except Exception as status_error:
                outcome["status_error"] = f"{type(status_error).__name__}: {status_error}"
    finally:
        signal.signal(signal.SIGINT, previous)
    normal_cycle_limit = bool((outcome.get("cycle_progress") or {}).get("stop_reasons"))
    if monitor is not None and outcome["status"] != "complete" and not normal_cycle_limit:
        try:
            proposals = pipe._frozen_proposals(synthesis) if synthesis and report is not None else ()
            maintenance = monitor.stop(outcome, cycle=cycle, guard=guard, ledger=ledger,
                                       champion=champion_path, candidate=challenger, report=report,
                                       wait_for_dispatch=dispatch,
                                       synthesis=synthesis, proposals=proposals, worker_state=state)
            if maintenance is not None:
                outcome["maintenance"] = maintenance
        except Exception as error:
            outcome["maintenance"] = {"status": "unavailable", "error": type(error).__name__}
    return publish_outcome(outcome)


def _configured_review(attempt, runtime, cycle, scope, *, formal_evidence=None, extra_judgment: bool = False):
    registry = runtime.registry
    producers = tuple(sorted({target for role, target in scope["roles"].items() if role not in AMKL_REVIEW_ROLES}))
    producer_scope = ({"producer_target": producers[0]} if len(producers) == 1
                      else {"producer_targets": producers})
    adapters, families = {}, {}
    for actor, role in AMKL_REVIEW_ROLES.items():
        target = registry.target(scope["roles"][actor])
        options = {
            "run_id": runtime.ledger.run_id, "cycle_id": cycle, **producer_scope,
            "routing_role_id": role, "privacy_mode": scope["privacy"], "live": True,
            "max_output_tokens": target.max_output_tokens,
            "prepare_request": (lambda request, selected=target: _admit_structured_request(
                attempt, request, selected,
            )) if registry.generation is None else None,
            "extra_judgment": extra_judgment and actor == "juror-math",
            "extra_judgment_first_only": extra_judgment and actor == "juror-math",
        }
        if actor == "meta-reviewer":
            meta = RoutedMetaReviewerAdapter(attempt, runtime, **options)
        else:
            adapters[actor] = RoutedJurorAdapter(
                attempt, runtime, juror_id=actor, formal_evidence=formal_evidence, **options,
            )
            families[actor] = target.independence_group
    return adapters, meta, families


def _legacy_review(attempt, runtime, cycle, candidate, report, guard, phase):
    registry, run_id = runtime.registry, runtime.ledger.run_id
    judge = registry.target("juror")
    jury_context_variants = ((registry.target("juror-32k"),)
                             if "juror-32k" in registry.targets else ())
    options = {
        "run_id": run_id, "cycle_id": cycle, "producer_target": "producer", "live": True,
        "max_output_tokens": judge.max_output_tokens,
        "prepare_request": lambda request: _admit_structured_request(
            attempt, request, judge, jury_context_variants,
        ),
    }
    jurors = {name: RoutedJurorAdapter(attempt, runtime, juror_id=name, **options)
              for name in ("juror-math", "juror-contrib", "juror-clarity")}
    meta = RoutedMetaReviewerAdapter(attempt, runtime, routing_role_id="S10", **options)
    return _complete_cycle(attempt, run_id, candidate["candidate_id"], report["report_locator"],
                              jurors, meta, judge.model, guard, cycle_id=cycle, phase=phase)


def reconcile(attempt_id: str) -> dict[str, Any]:
    """Account for already dispatched calls without reopening the run."""
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    if "inference_selection" not in plan:
        raise LocalCycleError("offline reconciliation applies to configured AMKL inference")
    with _execution_lock(attempt):
        started = _contained(attempt, Path("execution-started.json"))
        _regular(started, label="configured attempt start")
        admission = json.loads(started.read_bytes())
        frozen = plan_digest(attempt)
        config = _contained(attempt, Path("config/budgets.yaml"))
        _regular(config, label="attempt configuration")
        if admission["plan_sha256"] != frozen or _hash_bytes(config.read_bytes()) != plan["config_sha256"]:
            raise LocalCycleError("interrupted attempt differs from its authorized configuration")
        run_id = "ingest-" + plan["source"]["sha256"]
        if not _contained(attempt, Path("state/budgets") / f"{run_id}.jsonl").exists():
            return {"run_id": run_id, "reconciled": [], "unresolved": []}
        ledger = BudgetLedger.from_project(attempt, run_id, profile=PROFILE, deadline_at=admission["deadline"])
        registry = ModelRegistry.from_project(attempt)
        validate_amkl_scope(registry, plan["inference_selection"])
        authority = ledger._state_locked()["authorization"] or {}
        if authority.get("approval_reference") != f"{plan['authorization_reference']}:{frozen}":
            raise LocalCycleError("interrupted attempt lacks matching M12 authorization")
        runtime = InferenceRuntime(
            attempt, ledger, registry, {},
            raw_response_plan_sha256=frozen if plan.get("capture_raw_responses") is True else None,
        )
        return {"run_id": run_id, **runtime.reconcile_interrupted()}


def status(attempt_id: str) -> dict[str, Any]:
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    result: dict[str, Any] = {"attempt_id": attempt_id, "plan": plan}
    outcome = attempt / "outcome.json"
    if "inference_selection" in plan:
        result["plan_sha256"] = plan_digest(attempt)
        started_path = _contained(attempt, Path("execution-started.json"))
        result["execution_started"] = started_path.exists()
    if outcome.exists():
        _regular(outcome, label="outcome")
        result["outcome"] = json.loads(outcome.read_text(encoding="utf-8"))
    recovery_root = attempt / "recoveries"
    if recovery_root.exists():
        recovery_plans = recovery_root / "plans"
        recovery_results = recovery_root / "results"
        items = []
        if recovery_plans.exists() and recovery_results.exists():
            for plan_path in sorted(recovery_plans.glob("recovery-*.json")):
                _regular(plan_path, label="recovery plan")
                item = {"plan": json.loads(plan_path.read_text(encoding="utf-8"))}
                result_path = recovery_results / plan_path.name
                if result_path.exists():
                    _regular(result_path, label="recovery result")
                    item["result"] = json.loads(result_path.read_text(encoding="utf-8"))
                items.append(item)
        result["recoveries"] = items
        if items and isinstance(items[-1].get("result"), Mapping):
            result["effective_outcome"] = items[-1]["result"]
        elif "outcome" in result:
            result["effective_outcome"] = result["outcome"]
    events = attempt / "state/events"
    if events.exists():
        ids = sorted(item.stem for item in events.glob("*.jsonl") if item.is_file() and not item.is_symlink())
        if ids:
            result["canonical_run_ids"] = ids
            if len(ids) == 1:
                result["canonical_run_id"] = ids[0]
        result["canonical_runs"] = {run_id: run_detail(attempt, run_id) for run_id in ids}
    return result


def cycle_status(attempt_id: str) -> dict[str, Any]:
    attempt = _attempt_dir(attempt_id)
    plan = _read_plan(attempt)
    if _frozen_cycle_policy(plan) is None:
        raise LocalCycleError("attempt has no terminal cycle policy")
    path = _contained(attempt, CYCLE_PROGRESS)
    if not path.exists():
        return {}
    if _regular(path, label="cycle progress").st_size > 4096:
        raise LocalCycleError("cycle progress exceeds its file limit")
    progress = json.loads(path.read_bytes())
    if not isinstance(progress, dict) or progress.get("plan_sha256") != plan_digest(attempt):
        raise LocalCycleError("cycle progress differs from the frozen plan")
    unsigned = {key: value for key, value in progress.items() if key != "sha256"}
    if (progress.get("version") != 1 or progress.get("run_id") != "ingest-" + plan["source"]["sha256"]
            or progress.get("sha256") != _hash_bytes(_canonical(unsigned))):
        raise LocalCycleError("cycle progress integrity differs")
    return progress


def pending_inputs(attempt_id: str) -> list[dict]:
    attempt = _attempt_dir(attempt_id)
    return [] if _contained(attempt, Path("outcome.json")).exists() else pending_prejury_returns(attempt)


def reply_to_input(attempt_id: str, identifier: str, message: str | None) -> None:
    try:
        submit_reply(_attempt_dir(attempt_id), identifier, message)
    except ValueError as error:
        raise LocalCycleError(str(error)) from error
    except OSError as error:
        raise LocalCycleError("devolução indisponível") from error


def _positive_cycle_count(value):
    if not re.fullmatch(r"[0-9]{1,10}", value) or not 1 <= int(value) <= 2**31 - 1:
        raise argparse.ArgumentTypeError("expected a positive cycle count")
    return int(value)


def _parse_cycle_limit(value):
    return value if value == "unlimited" else _positive_cycle_count(value)


def formalize_albert(tex: Path, output: Path, location: Path, *, certify: bool) -> dict[str, Any]:
    """Generate a standalone copy of ALBERT's output without opening an attempt."""
    _require_no_stop(ROOT)
    try:
        tex = albert._absolute(tex)
        data = albert._read(tex, albert.MAX_TEX)
        policy = albert.installation(location, certify=certify)
        artifacts, result = albert.convert(data, policy, certify=certify)
    except (OSError, UnicodeError) as error:
        raise LocalCycleError("ALBERT needs a readable standalone UTF-8 .tex and a local Lean environment") from error
    output = output.absolute()
    if output.parent.resolve(strict=True) != output.parent or output.exists() or output.is_symlink():
        raise LocalCycleError("ALBERT output must be a new directory with a regular parent")
    output.mkdir(mode=0o700)
    for name, content in artifacts.items():
        path = _contained(output, Path(name))
        path.parent.mkdir(parents=True, exist_ok=True)
        _atomic_config(path, content)
    receipt = {"status": result, "source_sha256": _hash_bytes(data), "installation": policy,
               "artifacts": {name: _hash_bytes(content) for name, content in artifacts.items()}}
    _atomic_json(output / "receipt.json", receipt)
    _fsync_tree_dirs(output)
    _fsync_directory(output.parent)
    return {"status": result, "directory": str(output), "artifacts": sorted(artifacts)}


def extension_policy(dynamic_tasks: bool, related_research: bool, saturation_cycles: int | None = None,
                     max_expansions: int | None = None) -> ExtensionPolicy | None:
    limits = {name: value for name, value in (("saturation_cycles", saturation_cycles),
                                              ("max_expansions", max_expansions)) if value is not None}
    if limits and not related_research:
        raise LocalCycleError("saturation limits require related research")
    if not dynamic_tasks and not related_research:
        return None
    try:
        return ExtensionPolicy(dynamic_tasks=dynamic_tasks, related_research=related_research, **limits)
    except ValueError as error:
        raise LocalCycleError(str(error)) from error


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect-luna", help="Inspect the three-cycle candidate without inference.")
    inspect.add_argument("--inference-config", type=Path, required=True)
    inspect.add_argument("--catalog", action="store_true", help="Send only an authenticated GET to the fixed local catalog.")
    models = commands.add_parser("validate-luna-models", help="Validate a Luna JSON selection offline.")
    models.add_argument("--luna-models", type=Path, default=ROOT / LUNA_MODELS_FILE)
    models.add_argument("--amkl-cycles", type=int, choices=(1, 2, 3), default=1)
    commands.add_parser("list-models", help="List every model OmniRoute offers now, with an authenticated GET.")
    formalize = commands.add_parser("formalize-albert", help="generate Lean locally from a standalone .tex")
    formalize.add_argument("--tex", type=Path, required=True)
    formalize.add_argument("--output", type=Path, required=True)
    formalize.add_argument("--albert-root", type=Path, default=albert.DEFAULT_ROOT)
    formalize.add_argument("--certify", action="store_true")
    prepared = commands.add_parser("prepare")
    prepared.add_argument("--producer-model")
    prepared.add_argument("--juror-model")
    selection = prepared.add_mutually_exclusive_group()
    selection.add_argument("--inference-config", type=Path)
    selection.add_argument("--luna-models", type=Path)
    prepared.add_argument("--producer-context-32k-model")
    prepared.add_argument("--juror-context-32k-model")
    prepared.add_argument("--attempt-id")
    prepared.add_argument("--amkl-config", type=Path)
    prepared.add_argument("--amkl-cycles", type=int, default=1)
    prepared.add_argument("--cycle-limit", type=_parse_cycle_limit, help="audited cycles or unlimited (Luna JSON)")
    prepared.add_argument("--championless-limit", type=_positive_cycle_count,
                          help="stop after this many completed cycles in a row without promotion")
    prepared.add_argument("--math-policy", type=Path)
    prepared.add_argument("--source-dir", type=Path)
    prepared.add_argument("--pdf-input", action="store_true",
                          help="Accept artigo.pdf (+ optional source.zip) from the source directory.")
    prepared.add_argument("--capture-raw-responses", action="store_true")
    prepared.add_argument("--skip-luna-catalog", action="store_true",
                          help="Freeze direct Luna model dispatch without GET /v1/models.")
    prepared.add_argument("--context-only", action="store_true",
                          help="Size generation by context without inference quotas or formal retries.")
    prepared.add_argument("--context-limit", type=_positive_cycle_count,
                          help="Override declared model context window (requires --context-only).")
    prepared.add_argument("--concurrency", type=_positive_cycle_count,
                          help="Calls that may overlap in a --context-only TeX review "
                               f"(default {REVIEW_CONCURRENCY}; 1 runs them one by one).")
    prepared.add_argument("--dynamic-tasks", action="store_true",
                          help="S70 reads each new text and agents may ask others for work (ADR-138).")
    prepared.add_argument("--related-research", action="store_true",
                          help="When the text is saturated, S60 searches related subjects through OmniRoute "
                               "and proposes the closest ones; short queries leave the machine.")
    prepared.add_argument("--saturation-cycles", type=_positive_cycle_count,
                          help="quiet cycles in a row that saturate the text (default 2; requires --related-research)")
    prepared.add_argument("--max-expansions", type=_positive_cycle_count,
                          help="expansion cycles per run before stopping (default 2; requires --related-research)")
    prepared.add_argument("--maintenance", action="store_true", help="autorizar um diagnóstico se o ciclo bloquear")
    prepared.add_argument("--maintenance-model", help="modelo do diagnóstico (padrão: GPT-6.1 Terra)")
    prepared.add_argument("--maintenance-from", help="retomar uma devolução em uma nova tentativa com a mesma fonte")
    prepared.add_argument("--formal-revisions", type=int, default=0)
    prepared.add_argument("--formal-cooperation", action="store_true")
    prepared.add_argument("--w31-proof-support", type=Path)
    prepared.add_argument("--w32-proof-support", type=Path)
    prepared.add_argument("--w33-proof-support", type=Path)
    for name in ("preflight", "run", "recover", "reconcile", "status", "cycle-status", "input-returns", "reply-input"):
        command = commands.add_parser(name)
        command.add_argument("--attempt-id", required=True)
        if name == "run":
            command.add_argument("--human-authorized", action="store_true")
            command.add_argument("--deadline-utc")
            command.add_argument("--plan-sha256")
            command.add_argument("--experiment-directory", type=Path)
            command.add_argument("--registration-sha256")
            command.add_argument("--synthetic-article", action="store_true")
        elif name == "recover":
            command.add_argument("--human-authorized", action="store_true")
        elif name == "reply-input":
            command.add_argument("--return-id", required=True)
            command.add_argument("--decline", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect-luna":
            value = inspect_luna(args.inference_config, catalog=args.catalog)
        elif args.command == "validate-luna-models":
            value = validate_luna_models(args.luna_models, args.amkl_cycles)
        elif args.command == "list-models":
            value = list_luna_models()
        elif args.command == "formalize-albert":
            value = formalize_albert(args.tex, args.output, args.albert_root, certify=args.certify)
        elif args.command == "prepare":
            cycle_policy = None
            if args.cycle_limit is not None or args.championless_limit is not None:
                ceiling = args.cycle_limit if isinstance(args.cycle_limit, int) else None
                cycle_policy = CyclePolicy(ceiling, args.championless_limit)
            value = prepare(
                producer_model=args.producer_model, juror_model=args.juror_model,
                producer_context_32k=args.producer_context_32k_model,
                juror_context_32k=args.juror_context_32k_model,
                attempt_id=args.attempt_id, amkl_config=args.amkl_config,
                amkl_cycles=args.amkl_cycles, math_policy=args.math_policy,
                source_dir=args.source_dir, inference_config=args.inference_config,
                luna_models=args.luna_models,
                cycle_policy=cycle_policy,
                capture_raw_responses=args.capture_raw_responses,
                skip_luna_catalog=args.skip_luna_catalog,
                context_only=args.context_only,
                context_limit=args.context_limit,
                concurrency=args.concurrency,
                extensions=extension_policy(args.dynamic_tasks, args.related_research,
                                            args.saturation_cycles, args.max_expansions),
                maintenance=args.maintenance,
                maintenance_model=args.maintenance_model,
                maintenance_from=args.maintenance_from,
                formal_revisions=args.formal_revisions,
                formal_cooperation=args.formal_cooperation,
                w31_proof_support=args.w31_proof_support,
                w32_proof_support=args.w32_proof_support,
                w33_proof_support=args.w33_proof_support,
                _legacy_pdf=args.pdf_input,
            )
        elif args.command == "preflight":
            value = preflight(args.attempt_id)
        elif args.command == "run":
            value = run(args.attempt_id, human_authorized=args.human_authorized,
                        deadline=args.deadline_utc, synthetic_article=args.synthetic_article,
                        approved_plan_sha256=args.plan_sha256, experiment_directory=args.experiment_directory,
                        registration_sha256=args.registration_sha256)
        elif args.command == "recover":
            value = recover(args.attempt_id, human_authorized=args.human_authorized)
        elif args.command == "reconcile":
            value = reconcile(args.attempt_id)
        elif args.command == "cycle-status":
            value = cycle_status(args.attempt_id)
        elif args.command == "input-returns":
            value = {"pending": pending_inputs(args.attempt_id)}
        elif args.command == "reply-input":
            reply_to_input(args.attempt_id, args.return_id, None if args.decline else sys.stdin.read(4097))
            value = {"status": "received"}
        else:
            value = status(args.attempt_id)
    except (LocalCycleError, InferenceError, BudgetError, albert.AlbertError) as error:
        value = {"status": "blocked", "cause": str(error)}
        if isinstance(error, TerminalInputRejected):
            value["terminal_correction"] = error.correction
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    incomplete = (
        (args.command in {"run", "recover"} and value.get("status") != "complete")
        or (args.command == "reconcile" and bool(value["unresolved"]))
        or (args.command == "list-models" and value["catalog_status"] != "listed")
        or (args.command == "formalize-albert" and value["status"] not in {"compiled", "verified"})
    )
    return 2 if incomplete else 0


if __name__ == "__main__":
    raise SystemExit(main())
