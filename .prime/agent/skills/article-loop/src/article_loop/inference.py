"""Deterministic, fail-closed inference routing for M12.5.

This module does not replace M6 or execute a role as an RLM child.  It turns a
validated AgentTask into a bounded inference operation and is the only layer
which joins routing, M12 admission, one backend call, an operational receipt,
and reconciliation.
"""

from __future__ import annotations

from contextlib import contextmanager, nullcontext
from copy import deepcopy
from dataclasses import dataclass, replace
from datetime import date, datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from typing import Any, Mapping, Protocol, Sequence
from urllib.parse import urlsplit

import jsonschema

from .pure_cache import check_schema
from .raw_response import RawResponses, capture_call
from .schema_validation import is_rfc3339_datetime, validator
from .budget import BudgetLedger
from .extensions import FIELDS as EXTENSION_FIELDS
from .gateway_evidence import (
    GATEWAY_ENDPOINT, GATEWAY_MODELS,
    LUNA_20128_ENDPOINT, LUNA_CONTROLS, LUNA_EXPLORATORY_CONTROL, LUNA_LOCAL_CONTROL,
    luna_run_cost_authorized, omniroute_identities,
    omniroute_collapses_unions, omniroute_schema_in_prompt, omniroute_served_models, policy_pin, verify_receipt,
)


SCHEMA_VERSION = "1.0.0"
MAX_OUTPUT_TOKENS = 50_000
GENERATION_CONTRACT = Path("docs/contracts/model-generation-budget.md")
LUNA_GENERATION_CONTRACT = Path("docs/contracts/luna-local-generation.md")
_OUTPUT_PLACEHOLDER = "{{max_output_tokens}}"
# Allowance for the transport envelope and model-side prompt framing.
GENERATION_INPUT_OVERHEAD = 512
# ADR-133: one token per byte is the safe bound. When it does not fit the window, two bytes per
# token is still above every measured call (at least 2.9 bytes per token).
DENSE_BYTES_PER_TOKEN = 2
RECEIPT_SCHEMA_VERSION = "1.1.0"
PRIME_PER_CHILD_MODEL_SELECTION = "unknown_on_current_version"
PAID_RUNTIME_READY = True
PRIVACY_MODES = frozenset({"deny_remote", "scoped_remote", "full_remote"})
ROLE_IDS = frozenset({
    "M00",
    *{f"S{department}0" for department in range(1, 8)},
    *{f"W{department}{worker}" for department in range(1, 8) for worker in range(1, 4)},
})
CAPABILITIES = frozenset({
    "language", "latex", "math_verification", "math_high_assurance",
    "long_context", "vision", "structured_output",
})
ESCALATION_REASONS = frozenset({
    "BACKEND_FAILURE", "TIMEOUT", "OUTPUT_SCHEMA_INVALID",
    "MANDATORY_EVIDENCE_MISSING", "DETERMINISTIC_GATE_FAILED",
    "CROSS_REVIEW_DISAGREEMENT", "INDEPENDENT_JUDGMENT_REQUIRED",
    "ROUTE_CAPABILITY_INSUFFICIENT",
})
BACKEND_TYPES = frozenset({"fake", "local_openai_compatible", "remote_openai_compatible"})
TIERS = frozenset({"low", "mid", "high", "high_assurance"})
FINISH_REASONS = frozenset({"stop", "length", "tool_call", "error", "unknown", "schema_invalid"})
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
# Model identifiers may carry a vendor namespace (``vendor/model``); they are
# never used to build paths.
_MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,63}(/[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,63})?\Z")
# ADR-128: only the OmniRoute 20128 route publishes native names with their own namespace.
_NESTED_MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,63}(/[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,63}){0,4}\Z")
_SHA = re.compile(r"[a-f0-9]{64}\Z")
_UPSTREAM = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._:/-]{0,127}\Z")
_ENV = re.compile(r"[A-Z_][A-Z0-9_]{0,127}\Z")
_BEARER = re.compile(r"[A-Za-z0-9._~+/-]+={0,8}\Z")
_DECIMAL = re.compile(r"(0|[1-9][0-9]{0,17})(\.[0-9]{1,18})?\Z")


class InferenceError(RuntimeError):
    """Base error for M12.5."""


class InferenceConfigError(InferenceError):
    """The project-local inference policy is invalid."""


class InferenceRoutingError(InferenceError):
    """No authorized deterministic route exists."""


class InferenceContextExceeded(InferenceRoutingError):
    """The compiled messages cannot fit the model's declared context."""

    def __init__(self, message, *, estimated_input=None, context_limit=None, model=None):
        super().__init__(message)
        self.model = model
        self.estimated_input = estimated_input
        self.context_limit = context_limit


class InferenceIntegrityError(InferenceError):
    """A route or receipt is unsafe, corrupt, or conflicting."""


class InferenceBackendError(InferenceError):
    """A backend failed; ``sent`` indicates whether consumption is possible."""

    def __init__(self, reason_code: str, message: str, *, sent: bool,
                 detail: str | None = None, rejected_body: bytes | None = None,
                 gateway_evidence: Mapping[str, str] | None = None):
        if reason_code not in ESCALATION_REASONS:
            raise ValueError("invalid backend reason code")
        if detail is not None and (not isinstance(detail, str) or _ID.fullmatch(detail) is None):
            raise ValueError("invalid backend failure detail")
        super().__init__(message)
        self.reason_code = reason_code
        self.sent = sent
        # Provider-level classification (for example ``http_429``); it is
        # logged for diagnosis and never relaxes the fail-closed accounting.
        self.detail = detail
        self.rejected_body = rejected_body
        self.gateway_evidence = gateway_evidence


class InferenceOutputError(InferenceError):
    """The backend responded, but the requested output contract did not pass."""

    reason_code = "OUTPUT_SCHEMA_INVALID"


class InferenceSchemaRejected(InferenceOutputError):
    """ADR-069: one answer failed its schema after its receipt was durably reconciled.

    The consumption is accounted, the bytes and hash are kept, and no retry or
    repair follows.  It is an individual failure of one role, not a system fault."""

    def __init__(self, message: str, *, call_id: str, receipt_id: str, response_hash: str | None):
        super().__init__(message)
        self.call_id, self.receipt_id, self.response_hash = call_id, receipt_id, response_hash


DISCARDABLE_PROVIDER_FAILURES = frozenset({"PROVIDER_COMPLETION_INCOMPLETE", "PROVIDER_TOKEN_OVERRUN"})


def credential_usable(value: str | None) -> bool:
    return bool(value and len(value) <= 4096 and _BEARER.fullmatch(value))


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def visible_json(value: Any) -> str:
    """The same JSON value as ``canonical_bytes``, written for a model to read (ADR-135).

    Accented letters and symbols go as themselves instead of ``\\uXXXX``, which costs
    several tokens per letter. Invisible characters stay escaped, so the model still sees
    them. Hashes and identities always use ``canonical_bytes``.
    """
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "".join(char if char.isprintable() else json.dumps(char)[1:-1] for char in text)


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def routing_policy_hash(policy: Mapping[str, Any]) -> str:
    if not isinstance(policy, Mapping):
        raise InferenceConfigError("inference policy must be an object")
    return sha256(canonical_bytes(policy))


def load_generation_contract(root: str | Path, expected: str | None = None, *,
                             luna_local: bool = False) -> tuple[str, str]:
    path = Path(root)
    contract = LUNA_GENERATION_CONTRACT if luna_local else GENERATION_CONTRACT
    for part in contract.parts:
        path = path / part
        if path.is_symlink():
            raise InferenceIntegrityError("generation contract path is unsafe")
    try:
        if not path.is_file() or not 0 < path.stat().st_size <= 8192:
            raise ValueError("invalid contract size")
        data = path.read_bytes()
        content = data.decode("utf-8")
        digest = sha256(data)
        if (content.count(_OUTPUT_PLACEHOLDER) != 1 or "\x00" in content
                or (expected is not None and expected != digest)):
            raise ValueError("invalid contract content or digest")
    except (OSError, ValueError) as error:
        raise InferenceIntegrityError("generation contract differs from the declared source") from error
    return content, digest


def generation_reserve(estimate: int, output: int, target: "InferenceTarget") -> int:
    # M12 historically counts cache separately. Remote usage may include a
    # cache count up to the entire prompt. Native Ollama reports no such debit.
    return estimate * (1 if target.local else 2) + output


def load_requested_output_schema(
    root: str | Path, schema_name: str,
) -> dict[str, Any]:
    """Load one canonical project-local output schema, failing closed."""
    if (
        not isinstance(schema_name, str)
        or not schema_name
        or Path(schema_name).is_absolute()
        or Path(schema_name).name != schema_name
    ):
        raise InferenceIntegrityError("requested output schema name is unsafe")
    raw_root = Path(root)
    schema_dir = raw_root / "config" / "schemas"
    if schema_dir.is_symlink() or not schema_dir.is_dir():
        raise InferenceIntegrityError("canonical schema directory is missing or unsafe")
    canonical_dir = schema_dir.resolve()
    candidate = schema_dir / schema_name
    if candidate.is_symlink() or not candidate.is_file():
        raise InferenceIntegrityError("requested output schema is missing or unsafe")
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise InferenceIntegrityError("requested output schema is missing or unsafe") from error
    if resolved.parent != canonical_dir:
        raise InferenceIntegrityError("requested output schema escapes canonical directory")
    try:
        schema = json.loads(resolved.read_text(encoding="utf-8"))
        if not isinstance(schema, dict):
            raise InferenceIntegrityError("requested output schema must be an object")
        if schema.get("$id") != schema_name:
            raise InferenceIntegrityError("requested output schema identity differs from task contract")
        check_schema(schema)
    except (OSError, json.JSONDecodeError, jsonschema.SchemaError) as error:
        raise InferenceIntegrityError("requested output schema is malformed") from error
    return schema


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def route_model_valid(model: Any, endpoint: Any) -> bool:
    pattern = _NESTED_MODEL_ID if endpoint == LUNA_20128_ENDPOINT else _MODEL_ID
    return isinstance(model, str) and len(model) <= 128 and pattern.fullmatch(model) is not None


def _safe_id(value: Any, label: str, *, allow_none: bool = False) -> str | None:
    if value is None and allow_none:
        return None
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise InferenceConfigError(f"{label} is invalid")
    return value


def _bounded_int(value: Any, label: str, *, positive: bool = False) -> int:
    if type(value) is not int or value < (1 if positive else 0) or value > 2**63 - 1:
        raise InferenceConfigError(f"{label} is invalid")
    return value


def _timestamp(value: Any) -> str:
    if not isinstance(value, str):
        raise InferenceIntegrityError("timestamp is invalid")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise InferenceIntegrityError("timestamp is invalid") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise InferenceIntegrityError("timestamp lacks timezone")
    return value


# ADR-062: the exact OmniRoute loopback authorities are remote for privacy.
GATEWAY_PROVIDER = "omniroute"


def _safe_endpoint(endpoint: str, *, local: bool, gateway: bool = False) -> None:
    try:
        parsed = urlsplit(endpoint)
        port = parsed.port
    except ValueError as error:
        raise InferenceConfigError("target endpoint is invalid") from error
    if parsed.username is not None or parsed.password is not None or parsed.fragment:
        raise InferenceConfigError("target endpoint contains unsupported authority data")
    if not parsed.hostname or parsed.query or port == 0:
        raise InferenceConfigError("target endpoint is incomplete")
    if local:
        if parsed.scheme not in {"http", "https"} or parsed.hostname.lower() not in {"127.0.0.1", "localhost", "::1"}:
            raise InferenceConfigError("local endpoint must use an explicit loopback host")
    elif gateway:
        if endpoint not in (GATEWAY_ENDPOINT, LUNA_20128_ENDPOINT):
            raise InferenceConfigError("gateway endpoint differs from the authorized loopback address")
    elif parsed.scheme != "https":
        raise InferenceConfigError("remote endpoint must use HTTPS")


# What each provider can be told about retention of the prompt.
DATA_POLICIES = {"openrouter": ("deny", "allow"), "command_code": ("provider_default",),
                 GATEWAY_PROVIDER: ("provider_default",)}


@dataclass(frozen=True)
class TargetPricing:
    """Integer microunits per one million tokens."""

    currency: str
    input_microunits_per_million: int
    output_microunits_per_million: int
    cached_input_microunits_per_million: int = 0

    @property
    def free(self) -> bool:
        return not (self.input_microunits_per_million or self.output_microunits_per_million
                    or self.cached_input_microunits_per_million)

    def ceiling(self, context_limit: int, output_limit: int) -> int:
        input_price = max(self.input_microunits_per_million, self.cached_input_microunits_per_million)
        return (context_limit * input_price + output_limit * self.output_microunits_per_million + 999_999) // 1_000_000

    def cost(self, input_tokens: int, output_tokens: int, cache_tokens: int = 0) -> int:
        values = (input_tokens, output_tokens, cache_tokens)
        if any(type(value) is not int or value < 0 for value in values):
            raise InferenceConfigError("token usage is invalid for pricing")
        uncached = max(0, input_tokens - cache_tokens)
        numerator = (
            uncached * self.input_microunits_per_million
            + cache_tokens * self.cached_input_microunits_per_million
            + output_tokens * self.output_microunits_per_million
        )
        return (numerator + 999_999) // 1_000_000


@dataclass(frozen=True)
class ServingIdentity:
    local_digest: str | None
    upstream: str | None
    reported_upstream: str | None

    def matches(self, requested: str, served: str | None, upstream: str | None) -> bool:
        return requested == served and (
            self.reported_upstream is None or
            (upstream is not None and self.reported_upstream.casefold() == upstream.casefold())
        )


@dataclass(frozen=True)
class InferenceTarget:
    target_id: str
    provider: str
    model: str
    backend_type: str
    enabled: bool
    local: bool
    paid: bool
    tier: str
    capabilities: tuple[str, ...]
    context_limit: int
    max_output_tokens: int
    independence_group: str
    endpoint: str | None
    api_key_env: str | None
    timeout_seconds: int
    fallback_target: str | None = None
    pricing: TargetPricing | None = None
    serving: ServingIdentity | None = None
    schema_dialect: str | None = None
    data_policy: str | None = None
    valid_until: str | None = None
    billing: Mapping[str, Any] | None = None
    gateway_policy: Mapping[str, Any] | None = None
    generation_control: str | None = None

    @property
    def luna_local_generation(self) -> bool:
        return self.generation_control in LUNA_CONTROLS

    @property
    def luna_exploratory(self) -> bool:
        """ADR-066: reported identity only, with an operator-declared account state."""
        return self.generation_control == LUNA_EXPLORATORY_CONTROL

    @property
    def charge_cap(self) -> int | None:
        return self.billing.get("max_extra_cost_per_call_microunits") if self.billing is not None else None

    @property
    def luna_unattested_cost(self) -> bool:
        return self.luna_exploratory and self.gateway_unattested

    @property
    def gateway_unattested(self) -> bool:
        return self.billing is not None and self.gateway_policy is None

    @property
    def billing_regime(self) -> str:
        if self.billing is not None:
            return self.billing["regime"]
        if self.local:
            return "local"
        return "usage_based" if self.pricing is not None else "unknown"

    def reservation_cost(self, output_limit: int) -> int:
        if self.billing is not None:
            if self.charge_cap is None:
                raise InferenceRoutingError("gateway additional charge ceiling is unavailable")
            return self.charge_cap
        return self.pricing.ceiling(self.context_limit, output_limit) if self.pricing else 0

    def public(self) -> dict[str, Any]:
        return {
            "target_id": self.target_id, "provider": self.provider,
            "model": self.model, "backend_type": self.backend_type,
            "enabled": self.enabled, "local": self.local, "paid": self.paid,
            "tier": self.tier, "capabilities": list(self.capabilities),
            "context_limit": self.context_limit,
            "max_output_tokens": self.max_output_tokens,
            "independence_group": self.independence_group,
            "endpoint": self.endpoint, "api_key_env": self.api_key_env,
            "timeout_seconds": self.timeout_seconds,
            "fallback_target": self.fallback_target,
            **({"serving": dict(vars(self.serving))} if self.serving else {}),
            **({"schema_dialect": self.schema_dialect} if self.schema_dialect else {}),
            **({"data_policy": self.data_policy} if self.data_policy else {}),
            **({"valid_until": self.valid_until} if self.valid_until else {}),
            **({"billing": dict(self.billing)} if self.billing is not None else {}),
            **({"gateway_policy": dict(self.gateway_policy)} if self.gateway_policy is not None else {}),
            **({"generation_control": self.generation_control} if self.luna_local_generation else {}),
            "pricing": None if self.pricing is None else {
                "currency": self.pricing.currency,
                "input_microunits_per_million": self.pricing.input_microunits_per_million,
                "output_microunits_per_million": self.pricing.output_microunits_per_million,
                "cached_input_microunits_per_million": self.pricing.cached_input_microunits_per_million,
            },
        }


class ModelRegistry:
    """Validated declarations of inference targets; it never performs calls."""

    _POLICY_FIELDS = {
        "schema_version", "enabled", "allow_local", "allow_remote", "allow_paid",
        "routing_mode", "targets", "role_routes", "escalation", "independence",
    }
    _TARGET_FIELDS = {
        "target_id", "provider", "model", "backend_type", "enabled", "local",
        "paid", "tier", "capabilities", "context_limit", "max_output_tokens",
        "independence_group", "endpoint", "api_key_env", "timeout_seconds",
        "fallback_target", "pricing",
    }

    def __init__(self, policy: Mapping[str, Any], *, privacy_mode: str | None = None):
        if not isinstance(policy, Mapping) or set(policy) - {"generation", "observe_cost_only", "context_only"} != self._POLICY_FIELDS:
            raise InferenceConfigError("inference policy fields are invalid")
        self.observe_cost_only = policy.get("observe_cost_only", False)
        if type(self.observe_cost_only) is not bool:
            raise InferenceConfigError("inference.observe_cost_only must be boolean")
        self.context_only = policy.get("context_only", False)
        if type(self.context_only) is not bool or self.context_only and (
                not self.observe_cost_only or "generation" not in policy):
            raise InferenceConfigError("context-only admission requires observation-only generation")
        if policy.get("schema_version") != SCHEMA_VERSION or policy.get("routing_mode") != "deterministic":
            raise InferenceConfigError("inference policy version/mode is invalid")
        for field in ("enabled", "allow_local", "allow_remote", "allow_paid"):
            if type(policy.get(field)) is not bool:
                raise InferenceConfigError(f"inference.{field} must be boolean")
        escalation = policy.get("escalation")
        independence = policy.get("independence")
        if not isinstance(escalation, Mapping) or set(escalation) != {"enabled", "max_route_attempts"}:
            raise InferenceConfigError("inference escalation policy is invalid")
        if type(escalation.get("enabled")) is not bool:
            raise InferenceConfigError("inference escalation.enabled must be boolean")
        _bounded_int(escalation.get("max_route_attempts"), "max_route_attempts", positive=True)
        if not isinstance(independence, Mapping) or set(independence) not in (
            {"jury_must_differ_from_producer_group"},
            {"jury_must_differ_from_producer_group", "mode"},
        ) or type(independence.get("jury_must_differ_from_producer_group")) is not bool:
            raise InferenceConfigError("inference independence policy is invalid")
        if independence.get("mode", "independence_group") not in {"model", "independence_group"}:
            raise InferenceConfigError("inference independence mode is invalid")

        self.enabled = policy["enabled"]
        self.allow_local = policy["allow_local"]
        self.allow_remote = policy["allow_remote"]
        self.allow_paid = policy["allow_paid"]
        if privacy_mode is not None and privacy_mode not in PRIVACY_MODES:
            raise InferenceConfigError("registry privacy mode is invalid")
        self.privacy_mode = privacy_mode

        raw_targets = policy.get("targets")
        pairs: list[tuple[str, Mapping[str, Any]]] = []
        if isinstance(raw_targets, Mapping):
            if any(not isinstance(key, str) for key in raw_targets):
                raise InferenceConfigError("inference target keys must be strings")
            pairs = list(raw_targets.items())
        elif isinstance(raw_targets, Sequence) and not isinstance(raw_targets, (str, bytes)):
            for value in raw_targets:
                if not isinstance(value, Mapping):
                    raise InferenceConfigError("inference target must be an object")
                pairs.append((str(value.get("target_id", "")), value))
        else:
            raise InferenceConfigError("inference targets must be an object or list")
        if len({key for key, _ in pairs}) != len(pairs):
            raise InferenceConfigError("duplicate inference target_id")
        self.targets: dict[str, InferenceTarget] = {}
        for target_id, raw in pairs:
            self.targets[target_id] = self._target(target_id, raw)
        if any(target.gateway_unattested for target in self.targets.values()) and not self.observe_cost_only:
            raise InferenceConfigError("unsigned gateway routing requires observation-only accounting")
        if policy["enabled"] is False and any(target.enabled for target in self.targets.values()):
            raise InferenceConfigError("no target may be enabled while inference is disabled")
        self._validate_fallbacks()
        self.role_routes = self._routes(policy.get("role_routes"))
        self.policy = dict(policy)
        self.policy_hash = routing_policy_hash(policy)
        self.generation = policy.get("generation")
        if "generation" in policy:
            config = self.generation
            if (not isinstance(config, Mapping)
                    or set(config) != {"max_output_tokens", "max_input_tokens", "role_max_output_tokens", "contract_sha256"}
                    or not isinstance(config["contract_sha256"], str)
                    or not _SHA.fullmatch(config["contract_sha256"])
                    or not isinstance(config["role_max_output_tokens"], Mapping)
                    or set(config["role_max_output_tokens"]) - set(self.role_routes)
                    or escalation != {"enabled": False, "max_route_attempts": 1}
                    or any(len(route["targets"]) != 1 for route in self.role_routes.values())
                    or any(target.fallback_target is not None or target.serving is None
                           or "structured_output" not in target.capabilities for target in self.targets.values())):
                raise InferenceConfigError("invalid generation policy or non-fixed structured route")
            _bounded_int(config["max_input_tokens"], "generation.max_input_tokens", positive=True)
            limit = _bounded_int(config["max_output_tokens"], "generation.max_output_tokens", positive=True)
            if limit > MAX_OUTPUT_TOKENS or any(
                _bounded_int(value, "role max_output_tokens", positive=True) > limit
                for value in config["role_max_output_tokens"].values()
            ):
                raise InferenceConfigError("generation output limit exceeds its ceiling")
        self.luna_local_generation = any(target.luna_local_generation for target in self.targets.values())
        self.luna_producer_targets: tuple[str, ...] = ()
        if self.luna_local_generation:
            from .inference_providers import AMKL_REVIEW_ROLES, producer_roles

            workers = producer_roles(self.role_routes)
            roles = {*workers, *AMKL_REVIEW_ROLES.values()}
            if (self.generation is None or self.generation["max_output_tokens"] != MAX_OUTPUT_TOKENS
                    or set(self.role_routes) != roles
                    or not all(target.enabled and target.luna_local_generation for target in self.targets.values())
                    or len({target.generation_control for target in self.targets.values()}) != 1
                    or {route["targets"][0] for route in self.role_routes.values()} != set(self.targets)
                    or privacy_mode not in (None, "scoped_remote")
                    or independence.get("mode", "independence_group") != "independence_group"
                    or not independence["jury_must_differ_from_producer_group"]):
                raise InferenceConfigError("local generation control requires fixed Luna role routes and privacy scope")
            producers = {self.role_routes[role]["targets"][0] for role in workers}
            reviews = {self.role_routes[role]["targets"][0] for role in AMKL_REVIEW_ROLES.values()}
            if ({self.targets[key].independence_group for key in producers}
                    & {self.targets[key].independence_group for key in reviews}):
                raise InferenceConfigError("Luna evaluator models must be independent of all producers")
            self.luna_producer_targets = tuple(sorted(producers))
        self.max_route_attempts = escalation["max_route_attempts"]
        self.escalation_enabled = escalation["enabled"]
        self.jury_independence = independence["jury_must_differ_from_producer_group"]
        self.jury_independence_mode = independence.get("mode", "independence_group")
        self.validate_enabled_policy()

    @classmethod
    def from_project(cls, root: str | Path) -> "ModelRegistry":
        from .budget import load_budget_config
        config = load_budget_config(root)
        policy = config.get("inference")
        if not isinstance(policy, Mapping):
            raise InferenceConfigError("config/budgets.yaml lacks inference policy")
        privacy = config.get("privacy")
        privacy_mode = privacy.get("remote_content_mode") if isinstance(privacy, Mapping) else None
        return cls(policy, privacy_mode=privacy_mode)

    def _target(self, key: str, raw: Mapping[str, Any]) -> InferenceTarget:
        if not isinstance(raw, Mapping):
            raise InferenceConfigError("inference target must be an object")
        expected = set(self._TARGET_FIELDS)
        if set(raw).issubset(expected) and expected - set(raw) <= {"fallback_target", "pricing"}:
            raw = {**raw, "fallback_target": raw.get("fallback_target"), "pricing": raw.get("pricing")}
        optional = {"serving", "schema_dialect", "data_policy", "valid_until", "billing",
                    "gateway_policy", "generation_control"}
        if set(raw) - optional != expected:
            raise InferenceConfigError("inference target fields are invalid")
        target_id = _safe_id(raw.get("target_id"), "target_id")
        if key != target_id:
            raise InferenceConfigError("target key and target_id differ")
        provider = _safe_id(raw.get("provider"), "provider")
        model = raw.get("model")
        if not route_model_valid(model, raw.get("endpoint")):
            raise InferenceConfigError("model is invalid")
        if provider == GATEWAY_PROVIDER and (
            "/" not in model or any(part.startswith("auto") for part in model.casefold().split("/"))
        ):
            raise InferenceConfigError("OmniRoute requires an explicit provider/model")
        backend_type = raw.get("backend_type")
        if backend_type not in BACKEND_TYPES:
            raise InferenceConfigError("backend_type is invalid")
        for field in ("enabled", "local", "paid"):
            if type(raw.get(field)) is not bool:
                raise InferenceConfigError(f"target.{field} must be boolean")
        if raw.get("tier") not in TIERS:
            raise InferenceConfigError("target tier is invalid")
        capabilities = raw.get("capabilities")
        if not isinstance(capabilities, list) or len(capabilities) != len(set(capabilities)) or any(item not in CAPABILITIES for item in capabilities):
            raise InferenceConfigError("target capabilities are invalid")
        context_limit = _bounded_int(raw.get("context_limit"), "context_limit", positive=True)
        max_output_tokens = _bounded_int(raw.get("max_output_tokens"), "max_output_tokens", positive=True)
        timeout_seconds = _bounded_int(raw.get("timeout_seconds"), "timeout_seconds", positive=True)
        if max_output_tokens > context_limit or (not self.context_only and max_output_tokens > MAX_OUTPUT_TOKENS):
            raise InferenceConfigError("target output limit exceeds context limit")
        group = _safe_id(raw.get("independence_group"), "independence_group")
        endpoint = raw.get("endpoint")
        if endpoint is not None and (not isinstance(endpoint, str) or len(endpoint) > 2048):
            raise InferenceConfigError("target endpoint is invalid")
        if endpoint is not None:
            _safe_endpoint(endpoint, local=raw["local"], gateway=provider == GATEWAY_PROVIDER)
        if provider == GATEWAY_PROVIDER and (raw["local"] or backend_type != "remote_openai_compatible"
                                             or endpoint not in (GATEWAY_ENDPOINT, LUNA_20128_ENDPOINT)):
            raise InferenceConfigError("the gateway is a remote route on its authorized endpoint")
        if backend_type == "local_openai_compatible" and (not raw["local"] or endpoint is None):
            raise InferenceConfigError("local backend requires a loopback endpoint")
        if backend_type == "remote_openai_compatible" and (raw["local"] or endpoint is None):
            raise InferenceConfigError("remote backend requires an HTTPS endpoint")
        env_name = raw.get("api_key_env")
        if env_name is not None and (not isinstance(env_name, str) or _ENV.fullmatch(env_name) is None):
            raise InferenceConfigError("api_key_env must name an environment variable")
        fallback = _safe_id(raw.get("fallback_target"), "fallback_target", allow_none=True)
        pricing_raw = raw.get("pricing")
        pricing = None
        if pricing_raw is not None:
            expected_pricing = {
                "currency", "input_microunits_per_million",
                "output_microunits_per_million",
                "cached_input_microunits_per_million",
            }
            if not isinstance(pricing_raw, Mapping) or set(pricing_raw) not in (
                expected_pricing, expected_pricing - {"cached_input_microunits_per_million"},
            ):
                raise InferenceConfigError("target pricing fields are invalid")
            currency = pricing_raw.get("currency")
            if not isinstance(currency, str) or re.fullmatch(r"[A-Z]{3}", currency) is None:
                raise InferenceConfigError("target pricing currency is invalid")
            pricing = TargetPricing(
                currency,
                _bounded_int(pricing_raw.get("input_microunits_per_million"), "input price"),
                _bounded_int(pricing_raw.get("output_microunits_per_million"), "output price"),
                _bounded_int(pricing_raw.get("cached_input_microunits_per_million", 0), "cached input price"),
            )
        billing = raw.get("billing")
        gateway_policy = raw.get("gateway_policy")
        control = raw.get("generation_control")
        luna_local = control in LUNA_CONTROLS
        exploratory = control == LUNA_EXPLORATORY_CONTROL
        unattested = billing is not None and "gateway_policy" not in raw
        if "generation_control" in raw and (
            not luna_local or endpoint != LUNA_20128_ENDPOINT or not isinstance(billing, Mapping)
            or billing.get("regime") != "monthly_subscription"
            or (unattested and not exploratory)
            or (not unattested and not luna_run_cost_authorized(billing.get("max_extra_cost_per_call_microunits")))
        ):
            raise InferenceConfigError("local generation control requires the Luna subscription and an authorized call reserve")
        omniroute_20128 = provider == GATEWAY_PROVIDER and endpoint == LUNA_20128_ENDPOINT
        chatgpt_gateway = provider == GATEWAY_PROVIDER and (omniroute_20128 or model.startswith("chatgpt/"))
        if endpoint == LUNA_20128_ENDPOINT or chatgpt_gateway:
            try:
                identities = omniroute_identities(model)
            except ValueError as error:
                raise InferenceConfigError(str(error)) from error
            if (not chatgpt_gateway or not any(group in groups for groups in identities.values())
                    or env_name != "OMNIROUTE_API_KEY" or billing is None):
                raise InferenceConfigError("OmniRoute 20128 requires an explicit OmniRoute model group and credential reference")
        if "billing" in raw or "gateway_policy" in raw:
            billing_fields = {"regime", "currency"}
            if not unattested:
                billing_fields.add("max_extra_cost_per_call_microunits")
                if exploratory:
                    billing_fields.add("operator_declaration")
            if (provider != GATEWAY_PROVIDER or not raw["paid"]
                    or (not chatgpt_gateway and model not in GATEWAY_MODELS)
                    or pricing is not None or fallback is not None or "serving" not in raw
                    or not isinstance(billing, Mapping)
                    or set(billing) != billing_fields
                    or billing["regime"] not in ("monthly_subscription", "unknown")
                    or billing["currency"] != "USD"):
                raise InferenceConfigError("subscription billing requires a fixed, identified OmniRoute target")
            charge_cap = billing.get("max_extra_cost_per_call_microunits")
            if charge_cap is not None:
                _bounded_int(charge_cap, "gateway additional charge ceiling", positive=not luna_local)
                if billing["regime"] == "unknown":
                    raise InferenceConfigError("unknown billing cannot declare an enforced charge ceiling")
            if not unattested:
                try:
                    gateway_policy = policy_pin(gateway_policy)
                except ValueError as error:
                    raise InferenceConfigError(str(error)) from error
            if exploratory and not unattested:
                # ADR-066 carries no trust anchor and the operator statement is shape-checked only.
                declaration = billing["operator_declaration"]
                if (any(value is not None for value in gateway_policy.values())
                        or not isinstance(declaration, Mapping) or set(declaration) != {
                            "credit_balance_zero", "additional_credits_enabled",
                            "usage_billing_enabled", "declared_at"}
                        or any(declaration[key] is not None and type(declaration[key]) is not bool
                               for key in ("credit_balance_zero", "additional_credits_enabled",
                                           "usage_billing_enabled"))):
                    raise InferenceConfigError("exploratory Luna requires no trust anchor and an operator declaration")
                declared_at = declaration["declared_at"]
                if declared_at is not None:
                    try:
                        if date.fromisoformat(declared_at).isoformat() != declared_at:
                            raise ValueError
                    except (TypeError, ValueError) as error:
                        raise InferenceConfigError("operator declaration date must be ISO") from error
                billing = {**billing, "operator_declaration": dict(declaration)}
            billing = dict(billing)
        if raw["paid"] and pricing is None and billing is None:
            raise InferenceConfigError("paid target requires explicit integer pricing")
        serving = None
        if "serving" in raw:
            identity = raw["serving"]
            if not isinstance(identity, Mapping) or set(identity) != {"local_digest", "upstream", "reported_upstream"}:
                raise InferenceConfigError("serving identity fields are invalid")
            digest, upstream, reported = (identity[key] for key in ("local_digest", "upstream", "reported_upstream"))
            if provider == "ollama" and raw["local"]:
                if not isinstance(digest, str) or not _SHA.fullmatch(digest) or upstream is not None or reported is not None:
                    raise InferenceConfigError("Ollama serving identity requires a local digest")
            elif provider == "openrouter" and not raw["local"]:
                _safe_id(upstream, "OpenRouter upstream slug")
                if digest is not None or not isinstance(reported, str) or not _UPSTREAM.fullmatch(reported):
                    raise InferenceConfigError("OpenRouter requires the expected upstream response identity")
            elif provider == GATEWAY_PROVIDER and not raw["local"]:
                if (digest is not None or upstream is not None
                        or not isinstance(reported, str) or not _UPSTREAM.fullmatch(reported)
                        or (chatgpt_gateway and group not in identities.get(reported, ()))):
                    raise InferenceConfigError("the gateway requires the expected serving provider")
            elif provider != "command_code" or raw["local"] or any(value is not None for value in identity.values()):
                raise InferenceConfigError("serving identity is incompatible with the provider")
            # A remote route is either priced or declared free with explicit zeros.
            if fallback is not None or (not raw["local"] and billing is None and (
                    pricing is None or pricing.currency != "USD" or raw["paid"] == pricing.free)):
                raise InferenceConfigError("serving identity requires a single route and bounded USD pricing for remote")
            serving = ServingIdentity(digest, upstream, reported)
        dialect = raw.get("schema_dialect")
        if "schema_dialect" in raw and (dialect not in SCHEMA_DIALECTS or raw["local"] or serving is None):
            raise InferenceConfigError("schema dialect requires a closed value on an identified remote target")
        data_policy, valid_until = raw.get("data_policy"), raw.get("valid_until")
        if "data_policy" in raw and (raw["local"] or serving is None or data_policy not in
                                     DATA_POLICIES.get(provider, ())):
            raise InferenceConfigError("data policy is not available for this provider")
        if "valid_until" in raw:
            try:
                if raw["local"] or date.fromisoformat(valid_until).isoformat() != valid_until:
                    raise ValueError
            except (TypeError, ValueError) as error:
                raise InferenceConfigError("model validity must be a remote ISO date") from error
        return InferenceTarget(
            target_id, provider, model, backend_type, raw["enabled"], raw["local"],
            raw["paid"], raw["tier"], tuple(capabilities), context_limit,
            max_output_tokens, group, endpoint, env_name, timeout_seconds, fallback,
            pricing, serving, dialect, data_policy, valid_until, billing, gateway_policy, control,
        )

    def _validate_fallbacks(self) -> None:
        for target in self.targets.values():
            if target.fallback_target is not None and target.fallback_target not in self.targets:
                raise InferenceConfigError("fallback references an unknown target")
            seen: set[str] = set()
            current: InferenceTarget | None = target
            while current is not None and current.fallback_target is not None:
                if current.target_id in seen:
                    raise InferenceConfigError("fallback chain contains a cycle")
                seen.add(current.target_id)
                current = self.targets.get(current.fallback_target)
            if current is not None and current.target_id in seen:
                raise InferenceConfigError("fallback chain contains a cycle")

    def _routes(self, raw: Any) -> dict[str, dict[str, tuple[str, ...]]]:
        if not isinstance(raw, Mapping):
            raise InferenceConfigError("role_routes must be an object")
        routes: dict[str, dict[str, tuple[str, ...]]] = {}
        for role, route in raw.items():
            if role not in ROLE_IDS or not isinstance(route, Mapping) or set(route) != {"targets", "required_capabilities"}:
                raise InferenceConfigError("role route is invalid")
            targets = route.get("targets")
            capabilities = route.get("required_capabilities")
            if not isinstance(targets, list) or not targets or len(targets) != len(set(targets)) or any(item not in self.targets for item in targets):
                raise InferenceConfigError("role route targets are invalid")
            if not isinstance(capabilities, list) or len(capabilities) != len(set(capabilities)) or any(item not in CAPABILITIES for item in capabilities):
                raise InferenceConfigError("role route capabilities are invalid")
            routes[role] = {"targets": tuple(targets), "required_capabilities": tuple(capabilities)}
        return routes

    def validate_enabled_policy(self) -> None:
        for target in self.targets.values():
            if not target.enabled:
                continue
            if target.local and not self.allow_local:
                raise InferenceConfigError("enabled local target requires allow_local")
            if not target.local and not self.allow_remote:
                raise InferenceConfigError("enabled remote target requires allow_remote")
            if target.paid and (not self.allow_paid or (target.pricing is None and target.billing is None)):
                raise InferenceConfigError("paid target requires allow_paid and explicit pricing")
            if target.backend_type == "fake":
                # A fake may exist in test policy, but a production preflight
                # must make its test-only nature explicit in status.
                continue

    def target(self, target_id: str) -> InferenceTarget:
        try:
            return self.targets[target_id]
        except KeyError as error:
            raise InferenceRoutingError("unknown inference target") from error

    @property
    def uses_luna_messages(self) -> bool:
        return self.luna_local_generation and self.observe_cost_only

    def output_limit(self, role: str, target: InferenceTarget) -> int:
        if self.context_only:
            from .inference_providers import AMKL_REVIEW_ROLES

            meta = AMKL_REVIEW_ROLES["meta-reviewer"]
            jurors = set(AMKL_REVIEW_ROLES.values()) - {meta}
            receiver = self.role_routes.get(meta) if role in jurors else None
            return min(target.context_limit, self.target(receiver["targets"][0]).context_limit) if receiver else target.context_limit
        if self.generation is None:
            return target.max_output_tokens
        return min(
            target.max_output_tokens, self.generation["max_output_tokens"],
            self.generation["role_max_output_tokens"].get(role, MAX_OUTPUT_TOKENS),
        )

    def status(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "routing_policy_hash": self.policy_hash,
            "enabled_targets": sorted(target.target_id for target in self.targets.values() if target.enabled),
            "allow_local": self.allow_local,
            "allow_remote": self.allow_remote,
            "allow_paid": self.allow_paid,
            "privacy_mode": self.privacy_mode,
            "jury_independence_mode": self.jury_independence_mode,
            "paid_runtime_ready": PAID_RUNTIME_READY,
            "inference_backend_routing": "available" if self.enabled else "disabled",
            "prime_child_model_routing": PRIME_PER_CHILD_MODEL_SELECTION,
            **({"generation": dict(self.generation)} if self.generation is not None else {}),
        }


def prompt_messages(prompt: str, system_prompt: str | None) -> list[dict[str, str]]:
    messages = [{"role": "user", "content": prompt}]
    if system_prompt is not None:
        messages.insert(0, {"role": "system", "content": system_prompt})
    return messages


def prompt_digest(prompt: str, system_prompt: str | None) -> str:
    if system_prompt is None:
        return sha256(prompt.encode("utf-8"))
    return sha256(canonical_bytes(prompt_messages(prompt, system_prompt)))


@dataclass(frozen=True)
class InferenceRequest:
    run_id: str
    cycle_id: int
    task_id: str
    role_id: str | None
    department_id: str
    activation_mode: str
    prompt_hash: str
    prompt_version: str
    base_hash: str
    requested_output_schema: str
    required_capabilities: tuple[str, ...]
    estimate_tokens: int
    max_output_tokens: int
    attempt: int
    extra_judgment: bool
    jury: bool
    producer_target: str | None
    producer_group: str | None
    prompt: str
    escalation_from: str | None = None
    escalation_reason: str | None = None
    context_hash: str | None = None
    privacy_mode: str = "deny_remote"
    producer_model: str | None = None
    judgment_context: str | None = None
    routing_role_id: str | None = None
    actor_kind: str | None = None
    actor_id: str | None = None
    requested_output_tokens: int | None = None
    department_task_created_at: str | None = None
    system_prompt: str | None = None
    producer_targets: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _safe_id(self.run_id, "request.run_id")
        _safe_id(self.task_id, "request.task_id")
        evaluator = self.actor_kind is not None or self.actor_id is not None or self.routing_role_id is not None
        if evaluator:
            if (
                self.role_id is not None
                or self.actor_kind != "evaluator"
                or self.actor_id not in {"juror-math", "juror-contrib", "juror-clarity", "meta-reviewer"}
                or self.routing_role_id not in ROLE_IDS
            ):
                raise InferenceConfigError("evaluator identity or routing authority is invalid")
        elif self.role_id not in ROLE_IDS:
            raise InferenceConfigError("request role_id is invalid")
        if self.department_id not in {"M00", *{f"S{item}0" for item in range(1, 8)}}:
            raise InferenceConfigError("request department_id is invalid")
        if self.activation_mode not in {"RUN", "CHECK", "SHIFT", "FREEZE"}:
            raise InferenceConfigError("request activation_mode is invalid")
        _bounded_int(self.cycle_id, "request.cycle_id")
        _bounded_int(self.estimate_tokens, "request.estimate_tokens")
        _bounded_int(self.max_output_tokens, "request.max_output_tokens", positive=True)
        if self.requested_output_tokens is not None:
            _bounded_int(self.requested_output_tokens, "request.requested_output_tokens", positive=True)
            if self.max_output_tokens > self.requested_output_tokens:
                raise InferenceConfigError("request generation ceiling is invalid")
        _bounded_int(self.attempt, "request.attempt")
        if type(self.extra_judgment) is not bool or type(self.jury) is not bool:
            raise InferenceConfigError("request flags are invalid")
        if not isinstance(self.prompt, str) or not self.prompt or "\x00" in self.prompt:
            raise InferenceConfigError("request prompt is invalid")
        if self.system_prompt is not None and (
            not isinstance(self.system_prompt, str) or not self.system_prompt.strip()
            or "\x00" in self.system_prompt
        ):
            raise InferenceConfigError("request system prompt is invalid")
        if self.prompt_hash != prompt_digest(self.prompt, self.system_prompt):
            raise InferenceConfigError("request prompt_hash is invalid")
        if not isinstance(self.prompt_version, str) or not self.prompt_version or len(self.prompt_version) > 256:
            raise InferenceConfigError("request prompt_version is invalid")
        if not isinstance(self.base_hash, str) or _SHA.fullmatch(self.base_hash) is None:
            raise InferenceConfigError("request base_hash is invalid")
        judgment_schema = self.requested_output_schema in {"jury-verdict.schema.json", "meta-verdict.schema.json"}
        if self.requested_output_schema not in {"department-packet.schema.json", "agent-proposal.schema.json", "jury-verdict.schema.json", "meta-verdict.schema.json"}:
            raise InferenceConfigError("request output schema is invalid")
        if self.department_task_created_at is not None and (
            self.requested_output_schema != "department-packet.schema.json"
            or self.role_id != "S10" or not is_rfc3339_datetime(self.department_task_created_at)
        ):
            raise InferenceConfigError("single-task department packet requires trusted S10 task identity")
        if judgment_schema:
            expected_actors = ({"juror-math", "juror-contrib", "juror-clarity"}
                               if self.requested_output_schema == "jury-verdict.schema.json"
                               else {"meta-reviewer"})
            if (not self.jury or not evaluator or self.actor_id not in expected_actors
                    or not isinstance(self.judgment_context, str)
                    or len(self.judgment_context.encode()) > 16384):
                raise InferenceConfigError("judgment requires bounded trusted protocol context")
            try:
                context = json.loads(self.judgment_context)
                if canonical_bytes(context).decode() != self.judgment_context:
                    raise ValueError("noncanonical context")
            except (ValueError, TypeError) as error:
                raise InferenceConfigError("judgment protocol context is invalid") from error
        elif self.judgment_context is not None or evaluator:
            raise InferenceConfigError("unexpected judgment context")
        if not isinstance(self.required_capabilities, tuple) or len(self.required_capabilities) != len(set(self.required_capabilities)) or any(item not in CAPABILITIES for item in self.required_capabilities):
            raise InferenceConfigError("request capabilities are invalid")
        if self.producer_target is not None:
            _safe_id(self.producer_target, "request.producer_target")
        if self.producer_group is not None:
            _safe_id(self.producer_group, "request.producer_group")
        if self.producer_model is not None:
            if not isinstance(self.producer_model, str) or not _NESTED_MODEL_ID.fullmatch(self.producer_model):
                raise InferenceConfigError("request.producer_model is invalid")
        if self.producer_targets:
            if (not isinstance(self.producer_targets, tuple) or not self.jury
                    or any(value is not None for value in (self.producer_target, self.producer_group, self.producer_model))):
                raise InferenceConfigError("jury producer target set is invalid")
            for target_id in self.producer_targets:
                _safe_id(target_id, "request.producer_targets")
            if self.producer_targets != tuple(sorted(set(self.producer_targets))):
                raise InferenceConfigError("jury producer targets must be unique and ordered")
        elif self.jury and (self.producer_target is None or self.producer_group is None):
            raise InferenceConfigError("jury request requires producer identity metadata")
        if self.context_hash is not None and _SHA.fullmatch(self.context_hash) is None:
            raise InferenceConfigError("request context_hash is invalid")
        if self.privacy_mode not in PRIVACY_MODES:
            raise InferenceConfigError("request privacy_mode is invalid")
        has_escalation = self.escalation_from is not None or self.escalation_reason is not None
        if self.attempt == 0 and has_escalation:
            raise InferenceConfigError("initial request cannot contain escalation metadata")
        if self.attempt > 0:
            if not isinstance(self.escalation_from, str) or _SHA.fullmatch(self.escalation_from) is None:
                raise InferenceConfigError("escalated request lacks a valid prior route")
            if self.escalation_reason not in ESCALATION_REASONS:
                raise InferenceConfigError("escalated request lacks a valid reason")

    @property
    def prompt_size(self) -> int:
        return len(self.prompt.encode("utf-8")) + len((self.system_prompt or "").encode("utf-8"))

    @classmethod
    def from_agent_task(
        cls, root: str | Path, task: Mapping[str, Any], *, prompt: str,
        required_capabilities: Sequence[str], estimate_tokens: int,
        max_output_tokens: int, attempt: int = 0, extra_judgment: bool = False,
        jury: bool = False, producer_target: str | None = None,
        producer_group: str | None = None, escalation_from: str | None = None,
        escalation_reason: str | None = None, context_hash: str | None = None,
        privacy_mode: str = "deny_remote", producer_model: str | None = None,
        single_task_department: bool = False, system_prompt: str | None = None,
    ) -> "InferenceRequest":
        schema_path = Path(root) / "config" / "schemas" / "agent-task.schema.json"
        if schema_path.is_symlink() or not schema_path.is_file():
            raise InferenceConfigError("AgentTask schema is missing or unsafe")
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            validator(schema).validate(task)
        except (OSError, json.JSONDecodeError, jsonschema.ValidationError) as error:
            raise InferenceConfigError("AgentTask is invalid") from error
        if not isinstance(prompt, str) or not prompt or "\x00" in prompt:
            raise InferenceConfigError("prompt is invalid")
        caps = tuple(required_capabilities)
        if len(caps) != len(set(caps)) or any(item not in CAPABILITIES for item in caps):
            raise InferenceConfigError("required capabilities are invalid")
        _bounded_int(estimate_tokens, "estimate_tokens")
        _bounded_int(max_output_tokens, "max_output_tokens", positive=True)
        _bounded_int(attempt, "attempt")
        if type(extra_judgment) is not bool or type(jury) is not bool:
            raise InferenceConfigError("inference request flags are invalid")
        if type(single_task_department) is not bool:
            raise InferenceConfigError("single-task department flag must be boolean")
        role = task["role_id"]
        department = role if role.startswith("S") else f"S{role[1]}0"
        if producer_target is not None:
            _safe_id(producer_target, "producer_target")
        if producer_group is not None:
            _safe_id(producer_group, "producer_group")
        if producer_model is not None:
            if not isinstance(producer_model, str) or not _NESTED_MODEL_ID.fullmatch(producer_model):
                raise InferenceConfigError("producer_model is invalid")
        if context_hash is not None and _SHA.fullmatch(context_hash) is None:
            raise InferenceConfigError("context_hash is invalid")
        if privacy_mode not in PRIVACY_MODES:
            raise InferenceConfigError("privacy_mode is invalid")
        if escalation_from is not None and _SHA.fullmatch(escalation_from) is None:
            raise InferenceConfigError("escalation_from is invalid")
        if escalation_reason is not None and escalation_reason not in ESCALATION_REASONS:
            raise InferenceConfigError("escalation_reason is invalid")
        return cls(
            run_id=task["run_id"], cycle_id=task["cycle_id"],
            task_id=task["task_id"], role_id=role, department_id=department,
            activation_mode=task["activation_mode"],
            prompt_hash=prompt_digest(prompt, system_prompt),
            prompt_version=task["prompt_version"], base_hash=task["base_hash"],
            requested_output_schema=task["requested_output_schema"],
            required_capabilities=caps, estimate_tokens=estimate_tokens,
            max_output_tokens=max_output_tokens, attempt=attempt,
            extra_judgment=extra_judgment, jury=jury,
            producer_target=producer_target, producer_group=producer_group,
            prompt=prompt, escalation_from=escalation_from,
            escalation_reason=escalation_reason, context_hash=context_hash,
            privacy_mode=privacy_mode, producer_model=producer_model,
            department_task_created_at=task["created_at"] if single_task_department else None,
            system_prompt=system_prompt,
        )

    def identity(self) -> dict[str, Any]:
        identity = {
            "run_id": self.run_id, "cycle_id": self.cycle_id,
            "task_id": self.task_id, "role_id": self.role_id,
            "department_id": self.department_id,
            "activation_mode": self.activation_mode,
            "prompt_hash": self.prompt_hash, "prompt_version": self.prompt_version,
            "base_hash": self.base_hash,
            "requested_output_schema": self.requested_output_schema,
            "required_capabilities": list(self.required_capabilities),
            "estimate_tokens": self.estimate_tokens,
            "max_output_tokens": self.max_output_tokens,
            "attempt": self.attempt, "extra_judgment": self.extra_judgment,
            "jury": self.jury, "producer_target": self.producer_target,
            "producer_group": self.producer_group,
            "producer_model": self.producer_model,
            "context_hash": self.context_hash,
            "privacy_mode": self.privacy_mode,
            "escalation_from": self.escalation_from,
            "escalation_reason": self.escalation_reason,
            **({"judgment_context_sha256": sha256(self.judgment_context.encode())}
               if self.judgment_context is not None else {}),
        }
        if self.actor_kind is not None:
            identity.update({
                "routing_role_id": self.routing_role_id,
                "actor_kind": self.actor_kind,
                "actor_id": self.actor_id,
            })
        if self.producer_targets:
            identity["producer_targets"] = list(self.producer_targets)
        if self.requested_output_tokens is not None:
            identity["requested_output_tokens"] = self.requested_output_tokens
        if self.department_task_created_at is not None:
            identity["department_task_created_at"] = self.department_task_created_at
        return identity

    @property
    def effective_routing_role_id(self) -> str:
        """Return a policy selector without changing legacy serialized identity."""
        value = self.routing_role_id if self.routing_role_id is not None else self.role_id
        if value not in ROLE_IDS:
            raise InferenceConfigError("request has no valid routing authority")
        return value

    @property
    def request_hash(self) -> str:
        return sha256(canonical_bytes(self.identity()))

    def escalated(self, previous_route_hash: str, reason_code: str) -> "InferenceRequest":
        if reason_code not in ESCALATION_REASONS:
            raise InferenceRoutingError("unsupported escalation reason")
        if _SHA.fullmatch(previous_route_hash) is None:
            raise InferenceRoutingError("previous route hash is invalid")
        return replace(
            self, attempt=self.attempt + 1, escalation_from=previous_route_hash,
            escalation_reason=reason_code,
        )


# M6 compares role, cycle and base for AgentProposal receipts.  The other
# fields below are also protocol-owned because they identify the canonical
# contract or are deterministically derived by LOOP, never the model.
_OUTPUT_IDENTITY_FIELDS = {
    "agent-proposal.schema.json": (
        ("role_id", "role_id"),
        ("cycle_id", "cycle_id"),
        ("base_hash", "base_hash"),
        ("prompt_version", "prompt_version"),
    ),
    "department-packet.schema.json": (
        ("run_id", "run_id"),
        ("department_id", "role_id"),
        ("cycle_id", "cycle_id"),
        ("base_hash", "base_hash"),
    ),
}

_AGENT_PROPOSAL_PROTOCOL_FIELDS = frozenset({
    "schema_version", "proposal_id", "role_id", "cycle_id", "base_hash",
    "prompt_version",
})
_AGENT_PROPOSAL_MODEL_FIELDS = frozenset({
    "scope", "evidence_locators", "patch_or_operations", "affected_claims",
    "dependencies", "risk", "confidence", "requested_validations",
})


def output_identity_values(request: InferenceRequest) -> dict[str, Any]:
    """Return only the AgentTask-derived identity M6 already requires."""
    try:
        bindings = _OUTPUT_IDENTITY_FIELDS[request.requested_output_schema]
    except KeyError as error:
        raise InferenceIntegrityError("output schema has no closed identity binding") from error
    return {field: getattr(request, request_field) for field, request_field in bindings}


# Optional canonical field requested only from AMKL proof producers.
_LEAN_PROOF_FIELD = "lean_proofs"
_LEAN_PROOF_ROLES = frozenset({"W31", "W32", "W33"})
# ADR-073: any file operation makes the candidate uncertifiable and a technical one blocks its
# department (M6). Under AMKL every worker except the two assigned proof authors may only
# answer `no_op`; W33 keeps `lean_proofs`.
# ADR-074: the proof authors (W31..W33) also answer `no_op` for files; their proofs travel in
# `lean_proofs`, so no file operation of theirs can block a department (M6).
_NO_OP_ONLY_ROLES = frozenset(f"W{d}{n}" for d in range(1, 6) for n in range(1, 4))


def agent_proposal_payload_schema(
    canonical_schema: Mapping[str, Any], *, lean_proofs: bool = False, no_op_only: bool = False,
    extension_fields: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Project canonical constraints onto model-owned scientific fields only."""
    if not isinstance(canonical_schema, Mapping):
        raise InferenceIntegrityError("canonical output schema must be an object")
    if canonical_schema.get("$id") != "agent-proposal.schema.json":
        raise InferenceIntegrityError("canonical AgentProposal schema identity differs")
    def contains_reference(value: Any) -> bool:
        if isinstance(value, Mapping):
            return "$ref" in value or any(contains_reference(item) for item in value.values())
        if isinstance(value, list):
            return any(contains_reference(item) for item in value)
        return False

    if contains_reference(canonical_schema):
        raise InferenceIntegrityError("canonical output schema contains unsupported reference")
    schema = deepcopy(dict(canonical_schema))
    properties = schema.get("properties")
    required = schema.get("required")
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise InferenceIntegrityError("canonical output schema properties are missing")
    fields = set(properties)
    base = _AGENT_PROPOSAL_PROTOCOL_FIELDS | _AGENT_PROPOSAL_MODEL_FIELDS
    # Frozen attempts carry the earlier schema, which has no proof field.
    optional = {_LEAN_PROOF_FIELD, "scope_reviews", "technical_reviews", "input_return", *EXTENSION_FIELDS}
    if (fields - optional != base or lean_proofs and _LEAN_PROOF_FIELD not in fields
            or not set(extension_fields) <= fields):
        raise InferenceIntegrityError("AgentProposal field ownership is incomplete")
    if any(not isinstance(properties[field], dict) or "$ref" in properties[field]
           for field in fields):
        raise InferenceIntegrityError("AgentProposal property is unsafe")
    if set(required) != base or any(not isinstance(field, str) for field in required):
        raise InferenceIntegrityError("AgentProposal required fields differ from ownership")
    model_fields = (_AGENT_PROPOSAL_MODEL_FIELDS | set(extension_fields)
                    | ({_LEAN_PROOF_FIELD} if lean_proofs else set()))
    payload = {
        "$schema": schema.get("$schema"),
        "$id": "agent-proposal-payload.schema.json",
        "title": "AgentProposalScientificPayload",
        "type": "object",
        "additionalProperties": False,
        "required": sorted(model_fields),
        "properties": {
            field: deepcopy(properties[field])
            for field in sorted(model_fields)
        },
    }
    if no_op_only:
        variants = [item for item in payload["properties"]["patch_or_operations"].get("oneOf", ())
                    if item.get("properties", {}).get("kind", {}).get("const") == "no_op"]
        if len(variants) != 1:
            raise InferenceIntegrityError("AgentProposal has no unique no_op variant")
        payload["properties"]["patch_or_operations"] = deepcopy(variants[0])
    try:
        check_schema(payload)
    except jsonschema.SchemaError as error:
        raise InferenceIntegrityError("AgentProposal payload schema is malformed") from error
    return _grammar_safe(payload)


# Transport dialects a target may declare. The canonical schema always validates
# the response; a projection only decides what the provider is asked to enforce.
SCHEMA_DIALECTS = ("json_schema_full", "json_schema_subset_v1")
_SUBSET_KEPT = frozenset({"type", "enum", "additionalProperties", "required"})
_SUBSET_DROPPED = frozenset({
    "$schema", "$id", "title", "description", "format", "pattern", "minLength",
    "maxLength", "minItems", "maxItems", "uniqueItems", "minimum", "maximum",
    "allOf", "if", "then", "else",
})


def project_schema(schema: Mapping[str, Any], dialect: str) -> dict[str, Any]:
    """Derive the schema sent to a provider: constraints are only removed or respelled."""
    if dialect == "json_schema_full":
        return deepcopy(dict(schema))
    if dialect != "json_schema_subset_v1":
        raise InferenceIntegrityError("schema dialect is unsupported")

    def project(node: Any) -> dict[str, Any]:
        if not isinstance(node, Mapping):
            raise InferenceIntegrityError("schema construct has no projection rule")
        result: dict[str, Any] = {}
        for key, value in node.items():
            if key in _SUBSET_DROPPED:
                continue
            if key in _SUBSET_KEPT:
                result[key] = deepcopy(value)
            elif key == "const" and "enum" not in node:
                result["enum"] = [deepcopy(value)]
            elif key == "properties":
                result[key] = {name: project(item) for name, item in value.items()}
            elif key == "items":
                result[key] = project(value)
            elif key in ("anyOf", "oneOf") and not {"anyOf", "oneOf"} <= set(node):
                result["anyOf"] = [project(item) for item in value]
            else:
                raise InferenceIntegrityError("schema construct has no projection rule")
        return result

    return project(schema)


def transport_schema(root: str | Path, request: InferenceRequest, target: Any) -> dict[str, Any]:
    schema = model_output_schema(root, request)
    return project_schema(schema, target.schema_dialect) if target.schema_dialect else schema


def _has_alternatives(node: Any) -> bool:
    """Whether a schema offers a choice that keeping a single union branch would remove."""
    if isinstance(node, Mapping):
        return any(
            key in ("anyOf", "oneOf") and sum(item.get("type") != "null" for item in value) > 1
            or _has_alternatives(value) for key, value in node.items())
    return isinstance(node, list) and any(_has_alternatives(item) for item in node)


def schema_in_prompt(root: str | Path, request: InferenceRequest, target: Any) -> bool:
    """The system message carries the schema that this route refuses or would distort.

    Claude on Antigravity refuses any transport schema (ADR-134). Gemini there loses every
    union branch but one, so only a schema with alternatives moves (ADR-136).
    """
    if not target.luna_local_generation:
        return False
    return omniroute_schema_in_prompt(target.model) or (
        omniroute_collapses_unions(target.model) and _has_alternatives(model_output_schema(root, request)))


_PROMPT_SCHEMA = ("\n\n# Schema da resposta\nEsta rota não aplica o schema no transporte. Responda com um único objeto "
                  "JSON válido neste JSON Schema, sem texto antes ou depois:\n")


def _grammar_safe(value: Any) -> Any:
    """Keep very large length bounds local: grammar-based decoders cannot compile them."""
    if isinstance(value, dict):
        return {key: _grammar_safe(item) for key, item in value.items()
                if not (key == "maxLength" and type(item) is int and item > 1024)}
    if isinstance(value, list):
        return [_grammar_safe(item) for item in value]
    return value


# ADR-075: relational rules the model used to be asked for in prose.
_SCOPE_FIELD = "scope_reviews"
_REVIEW_ROLES = frozenset({"W21", "W22"})
_VERDICTS = ("approve", "reject", "abstain")


def _scientific(root: str | Path) -> bool:
    # The synthetic-article rehearsal has no frozen math policy and needs editorial operations.
    return ((Path(root) / "config/amkl.json").is_file()
            and (Path(root) / "config/math-evidence-policy.json").is_file())


def _review_view(root: str | Path, role_id: str, run_id: str | None, cycle_id: int | None) -> dict[str, Any] | None:
    """The frozen scope-review view of this reviewer, or None before it exists."""
    if role_id not in _REVIEW_ROLES or run_id is None or cycle_id is None:
        return None
    from .amkl.operational import review_view

    return review_view(root, run_id, cycle_id, role_id)


def _run_claims(root: str | Path, run_id: str | None) -> list[str]:
    if run_id is None:
        return []
    from .blackboard import Blackboard

    try:
        return sorted(Blackboard(root).claims(run_id))
    except Exception:  # no board: the identifier stays unconstrained
        return []


def _current_cycle_claims(root: str | Path, run_id: str | None, cycle_id: int | None) -> list[str]:
    if run_id is None:
        return []
    from .blackboard import Blackboard

    try:
        claims = Blackboard(root).claims(run_id)
    except Exception:  # no board: the identifier stays unconstrained
        return []
    if cycle_id is not None:
        current = [
            cid for cid, row in claims.items()
            if type(row.get("last_validated_cycle")) is int and row["last_validated_cycle"] >= cycle_id
        ]
        if current:
            return sorted(current)
    return sorted(claims)


def protocol_owned(root: str | Path, role_id: str, run_id: str | None = None,
                   cycle_id: int | None = None) -> dict[str, Any]:
    """Fields the protocol fills in a worker's proposal (ADRs 075 and 105).

    Workers do not receive the identifiers of other proposals in the cycle.
    Only W22 may raise the canonical verification request, which approves nothing.
    """
    owned: dict[str, Any] = {"dependencies": []}
    if not _scientific(root):
        from .gates import manuscript_review_enabled
        from .technical_review import request_view
        if (role_id == "W22" and run_id is not None and cycle_id is not None
                and not manuscript_review_enabled(Path(root))
                and (request_view(root, run_id, cycle_id) or {}).get("requests")):
            from . import albert

            if albert.configured(Path(root)) is not None:
                view = _review_view(root, role_id, run_id, cycle_id)
                if view and view["claims"]:
                    owned.update(affected_claims=view["claims"], requested_validations=["correctness_math"])
        return owned
    owned["requested_validations"] = []
    view = _review_view(root, role_id, run_id, cycle_id)
    # The cycle's claims; a view without any falls back to the claims of the run's board.
    claims = list(view["claims"]) or _run_claims(root, run_id) if view is not None else []
    if claims:
        owned["affected_claims"] = claims
    if role_id == "W22":
        owned["requested_validations"] = (
            ["correctness_math"] if view is None or claims else [])
    return owned


_WORKER_EDIT_REVISION = "ADR-112 worker operations"
_EMPTY_OPERATIONS = {"kind": "operations", "operations": []}
_EMPTY_DIFF = {"kind": "unified_diff", "patch": ""}


def _worker_edit_schema(schema: dict[str, Any], *, latex_role: str | None,
                        manuscript_review: bool = False, localized: bool = False) -> None:
    patch = schema["properties"]["patch_or_operations"]
    variants = patch.get("oneOf", [])
    if not variants:  # Review or formal production under a no-op-only contract.
        return
    operations = next(option for option in variants
                      if option["properties"]["kind"].get("const") == "operations")
    batch = operations["properties"]["operations"]
    batch["minItems"] = 0  # Compatibility at the model boundary only.
    localized_roles = {"W11", "W31", "W41", "W51"} if manuscript_review else {"W31", "W41"}
    if localized or latex_role in localized_roles:
        item = next(option for option in batch["items"]["oneOf"]
                    if option["properties"]["op"].get("const") == "replace_text")
        item["properties"]["target"] = {"const": "latex-source/paper.tex"}
        batch["items"] = item
        if latex_role == "W41":
            batch["maxItems"] = 1
        patch["oneOf"] = [option for option in variants
                          if option["properties"]["kind"].get("const") != "unified_diff"]


def agent_proposal_model_schema(root: str | Path, role_id: str, run_id: str | None = None,
                                cycle_id: int | None = None) -> dict[str, Any]:
    """The payload schema the validator applies to a role's model output."""
    from . import albert, extensions
    from .gates import manuscript_review_enabled
    from .prejury_feedback import enabled
    from .technical_review import REVIEWERS, request_view

    canonical = load_requested_output_schema(root, "agent-proposal.schema.json")
    amkl = (Path(root) / "config/amkl.json").is_file()
    proof_role = role_id in _LEAN_PROOF_ROLES and "lean_proofs" in canonical.get("properties", {})
    uses_albert = albert.configured(Path(root)) is not None if amkl else False
    manuscript_review = manuscript_review_enabled(Path(root))
    extension = extensions.load(root)
    scientific = _scientific(root)
    technical_view = (request_view(root, run_id, cycle_id)
                      if role_id in REVIEWERS and run_id is not None and cycle_id is not None else None)
    technical_ids = [item["id"] for item in technical_view["requests"]] if technical_view else []
    schema = agent_proposal_payload_schema(
        canonical, lean_proofs=proof_role and amkl and not uses_albert,
        no_op_only=((scientific and role_id in _NO_OP_ONLY_ROLES) or bool(technical_ids)
                    or role_id in extensions.NO_FILE_OPERATIONS),
        extension_fields=extensions.model_fields(extension, role_id),
    )
    if canonical.get("$comment") == _WORKER_EDIT_REVISION:
        _worker_edit_schema(
            schema,
            latex_role=role_id if uses_albert or manuscript_review else None,
            manuscript_review=manuscript_review,
            # ADR-138: roles outside the core work on assigned passages, never on whole files.
            localized=extension is not None and (extension.dynamic_tasks or role_id == "W63"),
        )
    properties = schema["properties"]
    for name in protocol_owned(root, role_id, run_id, cycle_id):
        properties.pop(name, None)
    if enabled(Path(root)):
        properties["input_return"] = {
            "anyOf": [deepcopy(canonical["properties"]["input_return"]), {"type": "null"}],
        }
    if (scientific or technical_ids or manuscript_review) and "affected_claims" in properties:
        claims = (_current_cycle_claims(root, run_id, cycle_id)
                  if manuscript_review else _run_claims(root, run_id))
        if claims:
            properties["affected_claims"]["items"] = {"type": "string", "enum": claims}
    if not scientific and not technical_ids:
        schema["required"] = sorted(properties)
        return schema
    view = _review_view(root, role_id, run_id, cycle_id)
    scope_ids = [item["id"] for item in view["extracts"]] if scientific and view else []
    decision = {"type": "object", "additionalProperties": False, "required": ["verdict", "reason"],
                "properties": {"verdict": {"type": "string", "enum": list(_VERDICTS)},
                               "reason": {"type": "string", "minLength": 1, "maxLength": 1024,
                                          "pattern": r"\S"}}}
    for name, identifiers in ((_SCOPE_FIELD, scope_ids), ("technical_reviews", technical_ids)):
        if identifiers and name in canonical.get("properties", {}):
            properties[name] = {
                "type": "object", "additionalProperties": False, "required": identifiers,
                "properties": {item: deepcopy(decision) for item in identifiers}}
    schema["required"] = sorted(properties)
    return schema


def model_output_schema(root: str | Path, request: InferenceRequest) -> dict[str, Any]:
    """Select the strict model contract without changing the final contract."""
    canonical = load_requested_output_schema(root, request.requested_output_schema)
    if request.requested_output_schema == "agent-proposal.schema.json":
        return agent_proposal_model_schema(root, request.role_id, request.run_id, request.cycle_id)
    if request.department_task_created_at is not None:
        return _single_task_department_schema(canonical)
    if request.judgment_context is not None:
        from .routed_evaluation import judgment_payload_schema
        return judgment_payload_schema(canonical, prompt_version=request.prompt_version)
    return canonical


def _single_task_department_schema(canonical: Mapping[str, Any]) -> dict[str, Any]:
    """Project the findings from a smoke with no admitted specialists."""
    fields = ("status", "no_change_justification", "evidence_locators")
    properties = deepcopy({name: canonical["properties"][name] for name in fields})
    properties["status"]["enum"].remove("complete")
    no_change = deepcopy(canonical["allOf"][0])
    no_change["then"]["properties"] = {
        name: value for name, value in no_change["then"]["properties"].items()
        if name in properties
    }
    return {
        "type": "object", "additionalProperties": False,
        "required": list(fields), "properties": properties,
        "allOf": [no_change],
    }


def _compose_single_task_department(
    root: str | Path, request: InferenceRequest, payload: Any,
) -> dict[str, Any]:
    """Translate S10 findings into the existing department artifact shape."""
    canonical = load_requested_output_schema(root, request.requested_output_schema)
    validator(_single_task_department_schema(canonical)).validate(payload)
    packet = {
        **payload,
        **output_identity_values(request),
        "schema_version": canonical["properties"]["schema_version"]["const"],
        "packet_id": request.task_id,
        "created_at": request.department_task_created_at,
        "proposal_ids": [], "specialist_task_ids": [], "dependency_reviews": [],
    }
    validator(canonical).validate(packet)
    return packet


def trusted_protocol_envelope(
    root: str | Path, request: InferenceRequest, payload: Mapping[str, Any],
) -> dict[str, Any]:
    """Create the non-model portion of an AgentProposal deterministically."""
    if request.requested_output_schema != "agent-proposal.schema.json":
        raise InferenceIntegrityError("trusted AgentProposal envelope requires AgentProposal request")
    if not isinstance(payload, Mapping) or set(payload) & _AGENT_PROPOSAL_PROTOCOL_FIELDS:
        raise InferenceIntegrityError("model payload overlaps trusted protocol fields")
    canonical = load_requested_output_schema(root, request.requested_output_schema)
    schema_version = canonical.get("properties", {}).get("schema_version", {}).get("const")
    if not isinstance(schema_version, str):
        raise InferenceIntegrityError("canonical AgentProposal schema_version is unsafe")
    proposal_id = "p-" + sha256(canonical_bytes({
        "task_id": request.task_id,
        "payload_sha256": sha256(canonical_bytes(payload)),
    }))[:48]
    return {
        "schema_version": schema_version, "proposal_id": proposal_id,
        "role_id": request.role_id, "cycle_id": request.cycle_id,
        "base_hash": request.base_hash, "prompt_version": request.prompt_version,
    }


def supports_replace_text(schema: Mapping[str, Any]) -> bool:
    for variant in schema["properties"]["patch_or_operations"].get("oneOf", ()):
        items = variant.get("properties", {}).get("operations", {}).get("items", {})
        if any(option.get("properties", {}).get("op", {}).get("const") == "replace_text"
               for option in items.get("oneOf", (items,))):
            return True
    return False


def shorten_explanation(value: Any, limit: Any) -> Any:
    """Cut text that only explains an answer; any other value is returned for the validator."""
    if not isinstance(value, str) or type(limit) is not int or len(value) <= limit:
        return value
    return value[:limit - 1].rstrip() + "…"


def _shorten_reasons(payload: dict[str, Any], properties: Mapping[str, Any], notes: list[str]) -> None:
    """ADR-138: a review or a task is not lost because its explanation is a few characters too long."""
    def shortened(entry: Any, node: Mapping[str, Any], names: tuple[str, ...]) -> Any:
        if not isinstance(entry, dict):
            return entry
        limits = {name: node.get("properties", {}).get(name, {}).get("maxLength") for name in names}
        return {key: shorten_explanation(value, limits.get(key)) for key, value in entry.items()}

    found: dict[str, Any] = {}
    reviews, node = payload.get("technical_reviews"), properties.get("technical_reviews", {})
    if isinstance(reviews, dict):
        found["technical_reviews"] = {
            key: shortened(entry, node.get("properties", {}).get(key, {}), ("reason",))
            for key, entry in reviews.items()}
    for field, names in (("task_requests", ("goal", "acceptance")), ("related_topics", ("reason",))):
        if isinstance(payload.get(field), list):
            items = properties.get(field, {}).get("items", {})
            found[field] = [shortened(entry, items, names) for entry in payload[field]]
    for field, value in found.items():
        if value != payload[field]:
            payload[field] = value
            notes.append(field)


def _normalize_worker_payload(payload: dict[str, Any], schema: Mapping[str, Any], role_id: str,
                              notes: list[str]) -> None:
    """ADR-134: settle form defects that carry no scientific content, before validation.

    Edits, scores, verdicts and claims are never touched: a defect there still rejects the answer.
    """
    properties = schema["properties"]
    _shorten_reasons(payload, properties, notes)
    patch = payload.get("patch_or_operations")
    # ADR-138: added subject matter always goes to S20; this only raises the scrutiny.
    if (role_id == "W63" and isinstance(patch, dict) and patch.get("kind") == "operations"
            and isinstance(payload.get("risk"), dict) and payload["risk"].get("technical_effect_possible") is False):
        payload["risk"] = {**payload["risk"], "technical_effect_possible": True}
        notes.append("risk")
    if isinstance(patch, dict) and patch.get("kind") == "no_op":
        node = properties["patch_or_operations"]
        limit = next((option["properties"]["justification"].get("maxLength")
                      for option in node.get("oneOf", (node,))
                      if option.get("properties", {}).get("kind", {}).get("const") == "no_op"), None)
        text = shorten_explanation(patch.get("justification"), limit)
        if text != patch.get("justification"):
            payload["patch_or_operations"] = {**patch, "justification": text}
            notes.append("justification")
    node = properties.get("requested_validations")
    if node is None:
        return
    gates = payload.get("requested_validations")
    if "requested_validations" not in payload and role_id != "W22":
        payload["requested_validations"] = []
        notes.append("requested_validations")
    elif isinstance(gates, list):
        # An item longer than any gate ID is a sentence: it can request nothing. One that
        # names the mathematical gate is ambiguous and stays for the validator to refuse.
        limit = node["items"]["maxLength"]
        long = [item for item in gates if isinstance(item, str) and len(item) > limit]
        if long and not any("correctness_math" in item for item in long):
            payload["requested_validations"] = [item for item in gates if item not in long]
            notes.append("requested_validations")


def compose_agent_proposal(
    root: str | Path, request: InferenceRequest, payload: Mapping[str, Any],
    *, notes: list[str] | None = None,
) -> dict[str, Any]:
    """Validate payload, compose trusted fields, then revalidate canonically."""
    notes = [] if notes is None else notes
    canonical = load_requested_output_schema(root, request.requested_output_schema)
    if request.requested_output_schema != "agent-proposal.schema.json":
        raise InferenceIntegrityError("AgentProposal composition requested for another schema")
    if not isinstance(payload, Mapping):
        raise InferenceOutputError("model payload must be an object")
    owned = protocol_owned(root, request.role_id, request.run_id, request.cycle_id)
    payload = dict(payload)
    for name, value in owned.items():
        if name not in payload:
            continue
        supplied = payload.pop(name)
        # An answer may restate a protocol-owned value, never choose another one.
        if name == "affected_claims":
            try:
                validator(canonical["properties"][name]).validate(supplied)
            except jsonschema.ValidationError as error:
                raise InferenceOutputError("model payload has invalid affected_claims") from error
            if not set(supplied) <= set(value):
                raise InferenceOutputError("model payload names an unknown claim")
        elif supplied != value:
            raise InferenceOutputError("model payload sets a protocol-owned field")
    schema = model_output_schema(root, request)
    if "input_return" in schema["properties"]:
        payload.setdefault("input_return", None)
    if (canonical.get("$comment") == _WORKER_EDIT_REVISION
            and payload.get("patch_or_operations") in (_EMPTY_OPERATIONS, _EMPTY_DIFF)):
        payload["patch_or_operations"] = {
            "kind": "no_op", "justification": "Nenhuma operação de edição foi fornecida.",
        }
        notes.append("patch_or_operations")
    _normalize_worker_payload(payload, schema, request.role_id, notes)
    try:
        validator(schema).validate(payload)
    except jsonschema.ValidationError as error:
        raise InferenceOutputError("model payload violates scientific payload schema") from error
    from . import albert
    from .gates import manuscript_review_enabled

    if (request.role_id != "W22" and "correctness_math" in payload.get("requested_validations", ())
            and (manuscript_review_enabled(Path(root)) or albert.configured(Path(root)) is not None)):
        payload["requested_validations"] = [
            gate for gate in payload["requested_validations"] if gate != "correctness_math"
        ]
    if supports_replace_text(schema):
        from .ingestion import _latex_structurally_valid

        for operation in payload["patch_or_operations"].get("operations", ()):
            if (operation["target"] == "latex-source/paper.tex" and operation["op"] == "replace"
                    and (not isinstance(operation["value"], str)
                         or not _latex_structurally_valid(operation["value"]))):
                raise InferenceOutputError(
                    "replace of paper.tex requires a complete LaTeX document; use replace_text for a fragment"
                )
    if payload.get("input_return") is None:
        payload.pop("input_return", None)
    else:
        returned = payload["input_return"]
        if (not all(value.strip() for value in returned.values())
                or payload["patch_or_operations"]["kind"] != "no_op"
                or payload.get("lean_proofs")
                or any(item["verdict"] != "abstain" for field in ("scope_reviews", "technical_reviews")
                       for item in payload.get(field, {}).values())):
            raise InferenceOutputError("a returned input requires a reason and question, without changes or verdicts")
    if payload.get("lean_proofs"):
        from .amkl.proof_support import PROOF_SUPPORT, load_proof_support, proof_prelude

        support = (load_proof_support(Path(root), request.role_id)
                   if request.role_id in PROOF_SUPPORT else None)
        if support is not None:
            prefix = proof_prelude(support)
            payload["lean_proofs"] = [{**item, "proof": prefix + item["proof"]}
                                      for item in payload["lean_proofs"]]
            if "manuscript" in support:
                payload["patch_or_operations"] = {
                    "kind": "operations",
                    "operations": [{"op": "replace", "target": "latex-source/paper.tex",
                                    "value": support["manuscript"]}],
                }
    envelope = trusted_protocol_envelope(root, request, payload)
    proposal = {**envelope, **deepcopy(payload), **deepcopy(owned)}
    try:
        validator(canonical).validate(proposal)
    except jsonschema.ValidationError as error:
        # Large length bounds exist only canonically; exceeding one is a bad answer.
        failure = InferenceOutputError if error.validator == "maxLength" else InferenceIntegrityError
        raise failure("composed AgentProposal violates canonical schema") from error
    if not output_identity_matches(request, proposal):
        raise InferenceIntegrityError("composed AgentProposal identity differs from AgentTask")
    return proposal


def output_identity_matches(request: InferenceRequest, document: Mapping[str, Any]) -> bool:
    """Check model bytes against the same authority independently of decoding."""
    if not isinstance(document, Mapping):
        return False
    return all(
        canonical_bytes(document.get(field)) == canonical_bytes(expected)
        for field, expected in output_identity_values(request).items()
    )


@dataclass(frozen=True)
class RouteDecision:
    request_hash: str
    routing_policy_hash: str
    target_id: str | None
    provider: str | None
    model: str | None
    backend_type: str | None
    reason_code: str
    attempt: int
    whether_local: bool | None
    whether_paid: bool | None
    required_capabilities: tuple[str, ...]
    matched_capabilities: tuple[str, ...]
    fallback_chain: tuple[str, ...]
    independence_group: str | None
    context_hash: str | None = None
    privacy_mode: str = "deny_remote"
    generation: Mapping[str, Any] | None = None

    def identity(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "request_hash": self.request_hash,
            "routing_policy_hash": self.routing_policy_hash,
            "target_id": self.target_id, "provider": self.provider,
            "model": self.model, "backend_type": self.backend_type,
            "reason_code": self.reason_code, "attempt": self.attempt,
            "whether_local": self.whether_local, "whether_paid": self.whether_paid,
            "required_capabilities": list(self.required_capabilities),
            "matched_capabilities": list(self.matched_capabilities),
            "fallback_chain": list(self.fallback_chain),
            "independence_group": self.independence_group,
            "context_hash": self.context_hash,
            "privacy_mode": self.privacy_mode,
            **({"generation": dict(self.generation)} if self.generation is not None else {}),
        }

    @property
    def decision_hash(self) -> str:
        return sha256(canonical_bytes(self.identity()))


class ModelRouter:
    """Pure deterministic selection over a validated registry."""

    def __init__(self, registry: ModelRegistry):
        self.registry = registry

    def _chain(self, role_targets: Sequence[str]) -> tuple[str, ...]:
        result: list[str] = []
        for first in role_targets:
            current: str | None = first
            while current is not None:
                if current not in result:
                    result.append(current)
                current = self.registry.target(current).fallback_target
        return tuple(result)

    def route(self, request: InferenceRequest, budget_status: Mapping[str, Any] | None = None) -> RouteDecision:
        if request.activation_mode == "FREEZE":
            return RouteDecision(
                request.request_hash, self.registry.policy_hash, None, None, None,
                None, "NO_INFERENCE_REQUIRED", request.attempt, None, None,
                request.required_capabilities, (), (), None,
                request.context_hash, request.privacy_mode,
            )
        if not self.registry.enabled:
            raise InferenceRoutingError("inference is disabled")
        if budget_status is not None and budget_status.get("state") in {"PAUSED", "STOPPED"}:
            raise InferenceRoutingError("budget state does not permit routing")
        route = self.registry.role_routes.get(request.effective_routing_role_id)
        if route is None:
            raise InferenceRoutingError("role has no inference route")
        producer_ids = request.producer_targets
        if self.registry.luna_local_generation:
            from .inference_providers import AMKL_REVIEW_ROLES

            role_id = request.effective_routing_role_id
            if request.actor_kind == "evaluator":
                if not request.jury or AMKL_REVIEW_ROLES[request.actor_id] != role_id:
                    raise InferenceRoutingError("Luna evaluator differs from the frozen role route")
                if (producer_ids or (request.producer_target,)) != self.registry.luna_producer_targets:
                    raise InferenceRoutingError("Luna jury requires all frozen producer targets")
                producer_ids = self.registry.luna_producer_targets
            elif role_id in AMKL_REVIEW_ROLES.values():
                raise InferenceRoutingError("Luna review route requires the declared evaluator")
        producers = tuple(self.registry.target(target_id) for target_id in producer_ids)
        producer_models = {target.model.casefold() for target in producers}
        producer_groups = {target.independence_group.casefold() for target in producers}
        required = tuple(sorted(set(request.required_capabilities) | set(route["required_capabilities"])))
        eligible: list[InferenceTarget] = []
        for target_id in self._chain(route["targets"]):
            target = self.registry.target(target_id)
            if not target.enabled:
                continue
            if target.local and not self.registry.allow_local:
                continue
            if not target.local and not self.registry.allow_remote:
                continue
            if target.paid and not self.registry.allow_paid:
                continue
            if not target.local and request.privacy_mode == "deny_remote":
                continue
            if request.max_output_tokens > self.registry.output_limit(request.effective_routing_role_id, target) or request.estimate_tokens + request.max_output_tokens > target.context_limit:
                continue
            if request.prompt_size > max(4096, target.context_limit * 16):
                continue
            if not set(required).issubset(target.capabilities):
                continue
            if request.jury and self.registry.jury_independence:
                if producers:
                    if (target.model.casefold() in producer_models
                            or target.independence_group.casefold() in producer_groups):
                        continue
                elif self.registry.jury_independence_mode == "model":
                    if request.producer_model is None or request.producer_model == target.model:
                        continue
                elif request.producer_group == target.independence_group:
                    continue
            eligible.append(target)
        if not eligible:
            raise InferenceRoutingError("no authorized target satisfies required capabilities")
        if request.attempt >= self.registry.max_route_attempts:
            raise InferenceRoutingError("maximum route attempts reached")
        if request.attempt > 0:
            if not self.registry.escalation_enabled or request.escalation_reason not in ESCALATION_REASONS or request.escalation_from is None:
                raise InferenceRoutingError("escalation lacks a permitted evidence code")
        if request.attempt >= len(eligible):
            raise InferenceRoutingError("no higher authorized fallback target exists")
        target = eligible[request.attempt]
        generation = None
        if self.registry.generation is not None:
            if request.requested_output_tokens is None:
                raise InferenceRoutingError("generation prompt was not compiled")
            generation = {
                "requested_output_tokens": request.requested_output_tokens,
                "effective_output_tokens": request.max_output_tokens,
                "estimated_input_tokens": request.estimate_tokens,
                "contract_sha256": self.registry.generation["contract_sha256"],
                **({"control": target.generation_control} if target.luna_local_generation else {}),
            }
        reason = "ROLE_POLICY_MATCH" if request.attempt == 0 else str(request.escalation_reason)
        return RouteDecision(
            request.request_hash, self.registry.policy_hash, target.target_id,
            target.provider, target.model, target.backend_type, reason,
            request.attempt, target.local, target.paid, required,
            tuple(sorted(set(required) & set(target.capabilities))),
            tuple(item.target_id for item in eligible), target.independence_group,
            request.context_hash, request.privacy_mode, generation,
        )


@dataclass(frozen=True)
class InferenceResult:
    response: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cache_tokens: int | None = None
    usage_available: bool = False
    cost_microunits: int | None = None
    currency: str | None = None
    wall_time_seconds: int = 0
    finish_reason: str = "unknown"
    served_model: str | None = None
    provider_cost: str | None = None
    provider_currency: str | None = None
    served_upstream: str | None = None
    gateway_evidence: Mapping[str, str] | None = None
    wire_output_parameter: str | None = None
    wire_output_tokens: int | None = None
    reasoning_tokens: int | None = None
    usage_inconsistent: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.response, str) or "\x00" in self.response:
            raise InferenceBackendError("BACKEND_FAILURE", "backend response is invalid", sent=True)
        if self.served_model is not None and (
            not isinstance(self.served_model, str) or not self.served_model
            or len(self.served_model) > 256 or any(ord(char) < 32 for char in self.served_model)
        ):
            raise InferenceBackendError("BACKEND_FAILURE", "backend served model is invalid", sent=True)
        if self.provider_cost is not None and (
            not isinstance(self.provider_cost, str)
            or _DECIMAL.fullmatch(self.provider_cost) is None
        ):
            raise InferenceBackendError("BACKEND_FAILURE", "backend provider cost is invalid", sent=True)
        if self.provider_currency is not None and (
            not isinstance(self.provider_currency, str) or not re.fullmatch(r"[A-Z]{3}", self.provider_currency)
        ):
            raise InferenceBackendError("BACKEND_FAILURE", "backend currency is invalid", sent=True)
        if self.served_upstream is not None and (
            not isinstance(self.served_upstream, str) or not _UPSTREAM.fullmatch(self.served_upstream)
        ):
            raise InferenceBackendError("BACKEND_FAILURE", "backend upstream is invalid", sent=True)
        for name in ("input_tokens", "output_tokens", "cache_tokens", "cost_microunits", "wall_time_seconds", "reasoning_tokens"):
            value = getattr(self, name)
            if value is not None and (type(value) is not int or value < 0 or value > 2**63 - 1):
                raise InferenceBackendError("BACKEND_FAILURE", f"backend {name} is invalid", sent=True)
        if type(self.usage_available) is not bool or type(self.usage_inconsistent) is not bool:
            raise InferenceBackendError("BACKEND_FAILURE", "backend usage flag is invalid", sent=True)
        if self.finish_reason not in FINISH_REASONS:
            raise InferenceBackendError("BACKEND_FAILURE", "backend finish reason is invalid", sent=True)


class InferenceBackend(Protocol):
    is_test_double: bool

    def preflight(self, target: InferenceTarget) -> Mapping[str, Any]: ...
    def complete(self, request: InferenceRequest, target: InferenceTarget) -> InferenceResult: ...


@dataclass(frozen=True)
class InferenceReceipt:
    receipt_id: str
    run_id: str
    cycle_id: int
    task_id: str
    role_id: str | None
    call_id: str
    reservation_id: str
    route_decision_hash: str
    routing_policy_hash: str
    provider: str
    model: str
    target_id: str
    backend_type: str
    independence_group: str
    prompt_hash: str
    response_hash: str
    requested_output_schema: str
    input_tokens: int | None
    output_tokens: int | None
    cache_tokens: int | None
    usage_available: bool
    cost_microunits: int | None
    currency: str | None
    wall_time_seconds: int
    finish_reason: str
    attempt: int
    escalation_from: str | None
    escalation_reason: str | None
    created_at: str
    output_sha256: str | None = None
    output_locator: str | None = None
    context_hash: str | None = None
    privacy_mode: str = "deny_remote"
    routing_role_id: str | None = None
    actor_kind: str | None = None
    actor_id: str | None = None

    provider_evidence: Mapping[str, Any] | None = None
    generation: Mapping[str, Any] | None = None

    def public(self) -> dict[str, Any]:
        value = dict(self.__dict__)
        evaluator = self.actor_kind is not None
        if not evaluator:
            for field in ("routing_role_id", "actor_kind", "actor_id"):
                value.pop(field)
        if self.provider_evidence is not None:
            version = "1.4.0" if evaluator else "1.3.0"
        else:
            value.pop("provider_evidence")
            version = "1.2.0" if evaluator else RECEIPT_SCHEMA_VERSION
        if self.generation is None:
            value.pop("generation")
        else:
            if self.generation.get("control") in LUNA_CONTROLS:
                version = "1.8.0" if evaluator else "1.7.0"
            else:
                version = "1.6.0" if evaluator else "1.5.0"
        return {"schema_version": version, **value}


# Degenerate generation: one unit of at most 200 characters, with a letter or
# digit, repeated 12 or more times in a row over at least 600 characters.
_REPETITION = re.compile(r"((?=[^\n]{0,199}?[^\W_]).{1,200}?)\1{11,}", re.DOTALL)
REPETITION_MIN_CHARS = 600
MAX_REJECTED_BYTES = 262_144


def degenerate_repetition(text: str) -> bool:
    return any(len(match.group(0)) >= REPETITION_MIN_CHARS for match in _REPETITION.finditer(text))


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InferenceOutputError("model output repeats an object key")
    return result


_JSON_CONTENT_BLOCK = re.compile(r"```json[ \t]*\r?\n(.*?)\r?\n```", re.DOTALL)


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant {value}")


def _decode_model_content(response: str) -> Any:
    """Decode the whole content string or the contents of one JSON fence."""
    text = response.strip(" \t\r\n")
    block = _JSON_CONTENT_BLOCK.fullmatch(text)
    return json.loads(block[1] if block else text, object_pairs_hook=_unique_keys,
                      parse_constant=_reject_json_constant)


def effective_usage(result: Any) -> Any:
    """Treat contradictory usage as unknown, so the whole call ceiling stays debited."""
    if result.usage_available and (
        any(value is None for value in (result.input_tokens, result.output_tokens, result.cache_tokens))
        or result.input_tokens == 0
        or result.output_tokens == 0 and (result.response or result.finish_reason == "length")
    ):
        return replace(result, input_tokens=None, output_tokens=None, cache_tokens=None,
                       usage_available=False)
    return result


class InferenceStore:
    """Write-once route and receipt storage under one per-run lock."""

    def __init__(
        self, root: str | Path, run_id: str, *, clock: Any | None = None,
        contract_root: str | Path | None = None,
    ):
        raw = Path(root)
        if raw.is_symlink() or not raw.is_dir():
            raise InferenceIntegrityError("root must be an existing non-symlink directory")
        self.root = raw.resolve()
        contract = raw if contract_root is None else Path(contract_root)
        if contract.is_symlink() or not contract.is_dir():
            raise InferenceIntegrityError("contract root must be an existing non-symlink directory")
        self.contract_root = contract.resolve()
        self.run_id = _safe_id(run_id, "run_id")
        self.clock = clock
        self.inference_dir = self.root / "state" / "inference" / self.run_id
        self.routes_dir = self.inference_dir / "routes"
        self.receipts_dir = self.inference_dir / "receipts"
        self.outputs_dir = self.inference_dir / "outputs"
        self.lock_dir = self.root / "state" / "locks"
        for path in (self.root / "state", self.root / "state" / "inference", self.inference_dir, self.routes_dir, self.receipts_dir, self.outputs_dir, self.lock_dir):
            self._ensure_dir(path)

    @staticmethod
    def _ensure_dir(path: Path) -> None:
        if path.exists() and (path.is_symlink() or not path.is_dir()):
            raise InferenceIntegrityError("unsafe inference directory")
        path.mkdir(parents=True, exist_ok=True)
        if path.is_symlink():
            raise InferenceIntegrityError("symlinked inference directory")

    @property
    def lock_path(self) -> Path:
        path = self.lock_dir / f"{self.run_id}.inference.lock"
        if path.is_symlink():
            raise InferenceIntegrityError("inference lock is symlinked")
        return path

    @contextmanager
    def _lock(self):
        with self.lock_path.open("a+", encoding="utf-8") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)

    @staticmethod
    def _fsync_dir(path: Path) -> None:
        descriptor = os.open(path, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def _atomic(self, path: Path, data: bytes) -> None:
        descriptor, name = tempfile.mkstemp(prefix=".tmp-inference-", dir=path.parent)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
            self._fsync_dir(path.parent)
        finally:
            if temporary.exists():
                temporary.unlink()

    def _regular_json(self, path: Path) -> dict[str, Any]:
        if path.is_symlink() or not path.is_file():
            raise InferenceIntegrityError("inference artifact is unsafe")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise InferenceIntegrityError("inference artifact is invalid JSON") from error
        if not isinstance(value, dict):
            raise InferenceIntegrityError("inference artifact must be an object")
        return value

    def persist_route(self, decision: RouteDecision) -> dict[str, Any]:
        path = self.routes_dir / f"{decision.decision_hash}.json"
        if path.is_symlink():
            raise InferenceIntegrityError("route path is symlinked")
        with self._lock():
            if path.exists():
                prior = self._regular_json(path)
                body = {key: value for key, value in prior.items() if key not in {"route_decision_hash", "created_at"}}
                if body != decision.identity() or prior.get("route_decision_hash") != decision.decision_hash:
                    raise InferenceIntegrityError("conflicting route decision")
                _timestamp(prior.get("created_at"))
                return prior
            value = {
                **decision.identity(), "route_decision_hash": decision.decision_hash,
                "created_at": self.clock.now_utc() if self.clock is not None else _now(),
            }
            _timestamp(value["created_at"])
            self._atomic(path, canonical_bytes(value) + b"\n")
            return self._regular_json(path)

    def _receipt_schema(self) -> Mapping[str, Any]:
        path = self.contract_root / "config" / "schemas" / "inference-receipt.schema.json"
        if path.is_symlink() or not path.is_file():
            raise InferenceIntegrityError("inference receipt schema is missing or unsafe")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise InferenceIntegrityError("inference receipt schema is unreadable") from error
        return value

    def persist_receipt(self, receipt: InferenceReceipt) -> dict[str, Any]:
        if receipt.run_id != self.run_id:
            raise InferenceIntegrityError("receipt belongs to another run")
        value = receipt.public()
        value["receipt_hash"] = sha256(canonical_bytes(value))
        try:
            validator(self._receipt_schema()).validate(value)
        except jsonschema.ValidationError as error:
            raise InferenceIntegrityError("inference receipt violates schema") from error
        path = self.receipts_dir / f"{receipt.call_id}.json"
        if path.is_symlink():
            raise InferenceIntegrityError("receipt path is symlinked")
        encoded = canonical_bytes(value) + b"\n"
        with self._lock():
            if path.exists():
                if path.read_bytes() != encoded:
                    raise InferenceIntegrityError("conflicting inference receipt")
                return self._regular_json(path)
            self._atomic(path, encoded)
            return self._regular_json(path)

    def persist_gateway_rejection(self, call_id: str, proof: Mapping[str, str]) -> str:
        _safe_id(call_id, "call_id")
        path = self.receipts_dir / f"{call_id}.gateway-rejection"
        encoded = canonical_bytes(proof) + b"\n"
        with self._lock():
            if path.is_symlink():
                raise InferenceIntegrityError("gateway rejection path is symlinked")
            if path.exists():
                if not path.is_file() or path.read_bytes() != encoded:
                    raise InferenceIntegrityError("conflicting signed gateway rejection")
            else:
                self._atomic(path, encoded)
        return sha256(encoded)

    def persist_rejected(self, call_id: str, data: bytes, *, normalized: bool = False) -> dict[str, Any]:
        """Keep a rejected or normalized response as bounded, private, untrusted data. Nothing reads it back."""
        _safe_id(call_id, "call_id")
        directory = self.inference_dir / ("normalized" if normalized else "rejected")
        self._ensure_dir(directory)
        path = directory / f"{call_id}.txt"
        stored = data[:MAX_REJECTED_BYTES]
        with self._lock():
            if not path.exists() and not path.is_symlink():
                handle, temporary = tempfile.mkstemp(prefix=".tmp-rejected-", dir=directory)
                try:
                    os.fchmod(handle, 0o600)
                    with os.fdopen(handle, "wb") as stream:
                        stream.write(stored)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(temporary, path)
                    self._fsync_dir(directory)
                finally:
                    if os.path.exists(temporary):
                        os.unlink(temporary)
        return {"sha256": sha256(stored), "bytes": len(stored), "truncated": len(data) > len(stored)}

    def persist_output(
        self, call_id: str, document: Mapping[str, Any], metadata: Mapping[str, Any],
    ) -> dict[str, Any]:
        """Publish one validated scientific output as an fsynced write-once tree."""
        _safe_id(call_id, "call_id")
        if not isinstance(document, Mapping) or not isinstance(metadata, Mapping):
            raise InferenceIntegrityError("output document/metadata must be objects")
        output_bytes = canonical_bytes(document) + b"\n"
        output_sha = sha256(output_bytes)
        locator = f"state/inference/{self.run_id}/outputs/{call_id}/{output_sha}.json"
        metadata_version = metadata.get("schema_version")
        if metadata_version not in {"1.1.0", "1.2.0", "1.3.0", "1.4.0", "1.5.0", "1.6.0", "1.7.0", "1.8.0"}:
            raise InferenceIntegrityError("output metadata schema version is invalid")
        manifest = {
            **dict(metadata), "schema_version": metadata_version,
            "run_id": self.run_id, "call_id": call_id,
            "output_sha256": output_sha, "output_locator": locator,
            "output_size_bytes": len(output_bytes),
        }
        manifest["manifest_hash"] = sha256(canonical_bytes(manifest))
        encoded_manifest = canonical_bytes(manifest) + b"\n"
        final = self.outputs_dir / call_id
        if final.is_symlink():
            raise InferenceIntegrityError("output path is symlinked")
        with self._lock():
            if final.exists():
                prior = self.output_for_call(call_id)
                if prior is None or prior["bytes"] != output_bytes or prior["manifest"] != manifest:
                    raise InferenceIntegrityError("conflicting durable inference output")
                return prior["manifest"]
            temporary = Path(tempfile.mkdtemp(prefix=".tmp-output-", dir=self.outputs_dir))
            try:
                output_path = temporary / f"{output_sha}.json"
                manifest_path = temporary / "manifest.json"
                for path, data in ((output_path, output_bytes), (manifest_path, encoded_manifest)):
                    with path.open("wb") as stream:
                        stream.write(data)
                        stream.flush()
                        os.fsync(stream.fileno())
                self._fsync_dir(temporary)
                os.replace(temporary, final)
                self._fsync_dir(self.outputs_dir)
            finally:
                if temporary.exists():
                    shutil.rmtree(temporary)
        loaded = self.output_for_call(call_id)
        if loaded is None or loaded["manifest"] != manifest:
            raise InferenceIntegrityError("durable inference output verification failed")
        return manifest

    def output_for_call(self, call_id: str) -> dict[str, Any] | None:
        _safe_id(call_id, "call_id")
        directory = self.outputs_dir / call_id
        if not directory.exists():
            return None
        if directory.is_symlink() or not directory.is_dir():
            raise InferenceIntegrityError("durable output directory is unsafe")
        manifest_path = directory / "manifest.json"
        manifest = self._regular_json(manifest_path)
        advertised = manifest.get("manifest_hash")
        body = {key: value for key, value in manifest.items() if key != "manifest_hash"}
        if advertised != sha256(canonical_bytes(body)):
            raise InferenceIntegrityError("durable output manifest hash differs")
        if manifest.get("run_id") != self.run_id or manifest.get("call_id") != call_id:
            raise InferenceIntegrityError("durable output identity differs")
        output_sha = manifest.get("output_sha256")
        if not isinstance(output_sha, str) or _SHA.fullmatch(output_sha) is None:
            raise InferenceIntegrityError("durable output hash is invalid")
        if {path.name for path in directory.iterdir()} != {"manifest.json", f"{output_sha}.json"}:
            raise InferenceIntegrityError("durable output tree contains unexpected entries")
        output_path = directory / f"{output_sha}.json"
        if output_path.is_symlink() or not output_path.is_file():
            raise InferenceIntegrityError("durable output artifact is unsafe")
        data = output_path.read_bytes()
        if sha256(data) != output_sha or len(data) != manifest.get("output_size_bytes"):
            raise InferenceIntegrityError("durable output bytes differ")
        expected_locator = f"state/inference/{self.run_id}/outputs/{call_id}/{output_sha}.json"
        if manifest.get("output_locator") != expected_locator:
            raise InferenceIntegrityError("durable output locator differs")
        try:
            document = json.loads(data)
        except json.JSONDecodeError as error:
            raise InferenceIntegrityError("durable output is invalid JSON") from error
        if not isinstance(document, dict):
            raise InferenceIntegrityError("durable output must be an object")
        return {"manifest": manifest, "document": document, "bytes": data, "path": output_path}

    def output_for_receipt(self, receipt: Mapping[str, Any]) -> dict[str, Any]:
        """Reopen the canonical document bound to an accepted inference receipt."""
        loaded = self.output_for_call(receipt["call_id"])
        if (loaded is None or receipt.get("output_sha256") is None
                or any(loaded["manifest"].get(key) != value for key, value in receipt.items()
                       if key != "receipt_hash")):
            raise InferenceIntegrityError("durable output differs from inference receipt")
        schema = load_requested_output_schema(self.contract_root, receipt["requested_output_schema"])
        try:
            validator(schema).validate(loaded["document"])
        except jsonschema.ValidationError as error:
            raise InferenceIntegrityError("durable output violates destination schema") from error
        return loaded

    def materialize_output(
        self, call_id: str, workspace: str | Path, *, request: InferenceRequest | None = None,
    ) -> dict[str, Any]:
        receipt = self.receipt_for_call(call_id)
        if receipt is None:
            raise InferenceIntegrityError("workspace handoff requires an inference receipt")
        schema_name = receipt["requested_output_schema"]
        filename = {
            "agent-proposal.schema.json": "agent-proposal.json",
            "department-packet.schema.json": "department-packet.json",
        }.get(schema_name)
        if filename is None:
            raise InferenceIntegrityError("inference format has no M6 workspace destination")
        loaded = self.output_for_receipt(receipt)
        if loaded["document"].get("input_return") is not None:
            raise InferenceIntegrityError("a returned input cannot become an M6 delivery")
        if request is not None and (
            (receipt["run_id"], receipt["task_id"], schema_name)
            != (request.run_id, request.task_id, request.requested_output_schema)
            or not output_identity_matches(request, loaded["document"])
        ):
            raise InferenceIntegrityError("workspace handoff differs from destination task")
        directory = Path(workspace).absolute()
        if directory != directory.resolve() or not directory.is_dir() or self.root not in directory.parents:
            raise InferenceIntegrityError("M6 workspace is unsafe")
        target = directory / filename
        data = loaded["bytes"]
        with self._lock():
            if target.is_symlink():
                raise InferenceIntegrityError("M6 output path is symlinked")
            if target.exists():
                if not target.is_file() or target.read_bytes() != data:
                    raise InferenceIntegrityError("M6 output conflicts with durable inference output")
            else:
                self._atomic(target, data)
        return {"path": str(target), "sha256": loaded["manifest"]["output_sha256"]}

    def receipt_for_call(self, call_id: str) -> dict[str, Any] | None:
        _safe_id(call_id, "call_id")
        path = self.receipts_dir / f"{call_id}.json"
        if not path.exists():
            return None
        value = self._regular_json(path)
        try:
            validator(self._receipt_schema()).validate(value)
        except jsonschema.ValidationError as error:
            raise InferenceIntegrityError("persisted inference receipt violates schema") from error
        advertised = value.get("receipt_hash")
        body = {key: item for key, item in value.items() if key != "receipt_hash"}
        if not isinstance(advertised, str) or advertised != sha256(canonical_bytes(body)):
            raise InferenceIntegrityError("persisted inference receipt hash is invalid")
        if value.get("run_id") != self.run_id or value.get("call_id") != call_id:
            raise InferenceIntegrityError("persisted inference receipt path binding is invalid")
        return value

    def routes(self) -> list[dict[str, Any]]:
        values = []
        for path in sorted(self.routes_dir.glob("*.json")):
            value = self._regular_json(path)
            advertised = value.get("route_decision_hash")
            body = {key: item for key, item in value.items() if key not in {"route_decision_hash", "created_at"}}
            if not isinstance(advertised, str) or advertised != sha256(canonical_bytes(body)) or path.stem != advertised:
                raise InferenceIntegrityError("route decision hash is invalid")
            values.append(value)
        return values

    def receipts(self) -> list[dict[str, Any]]:
        values = []
        for path in sorted(self.receipts_dir.glob("*.json")):
            value = self.receipt_for_call(path.stem)
            if value is not None:
                values.append(value)
        return values


def backend_readiness(backend: InferenceBackend, target: InferenceTarget, generation: bool) -> dict[str, Any]:
    readiness = dict(backend.preflight(target))
    if generation and readiness["ready"] and not target.luna_local_generation:
        verify = getattr(backend, "generation_preflight", None)
        readiness.update(verify(target) if verify else {
            "ready": False, "blockers": ["generation_capacity_unverified"],
        })
    return readiness


class InferenceRuntime:
    """Coordinate exactly one route/reserve/admit/backend/receipt/reconcile call."""

    def __init__(
        self, root: str | Path, ledger: BudgetLedger, registry: ModelRegistry,
        backends: Mapping[str, InferenceBackend], *, clock: Any | None = None,
        fault: Any | None = None, contract_root: str | Path | None = None,
        raw_response_plan_sha256: str | None = None,
        skip_luna_catalog: bool = False,
    ):
        if ledger.run_id is None:
            raise InferenceConfigError("ledger run identity is invalid")
        if type(skip_luna_catalog) is not bool or skip_luna_catalog and not registry.uses_luna_messages:
            raise InferenceConfigError("skipping the catalog requires direct-start OmniRoute Luna")
        self.root = Path(root).resolve()
        self.contract_root = self.root if contract_root is None else Path(contract_root).resolve()
        self.ledger = ledger
        self.registry = registry
        self.registry.validate_enabled_policy()
        if ledger.routing_policy_hash != registry.policy_hash:
            raise InferenceIntegrityError("registry and budget ledger use different routing policies")
        self.router = ModelRouter(registry)
        self.backends = dict(backends)
        self.skip_luna_catalog = skip_luna_catalog
        self.clock = clock
        self.fault = fault
        self.store = InferenceStore(
            self.root, ledger.run_id, clock=clock, contract_root=self.contract_root,
        )
        self.raw_responses = (RawResponses(self.store, raw_response_plan_sha256)
                              if raw_response_plan_sha256 is not None else None)
        # Entered only while the backend answers; concurrent lanes give up their turn here.
        self.awaiting_response = nullcontext

    @staticmethod
    def call_id(request: InferenceRequest, decision: RouteDecision) -> str:
        body = [request.run_id, request.cycle_id, request.task_id, request.role_id,
                request.prompt_hash, decision.decision_hash, request.attempt]
        return "ic-" + sha256(canonical_bytes(body))[:48]

    @staticmethod
    def receipt_id(call_id: str) -> str:
        return "ir-" + sha256(call_id.encode("ascii"))[:48]

    def preflight(self) -> dict[str, Any]:
        result = self.registry.status()
        target_status: dict[str, Any] = {}
        for target_id in result["enabled_targets"]:
            target = self.registry.target(target_id)
            backend = self.backends.get(target.backend_type)
            if backend is None:
                target_status[target_id] = {"ready": False, "reason": "backend_not_registered"}
            else:
                target_status[target_id] = backend_readiness(backend, target, self.registry.generation is not None)
        return {**result, "targets": target_status}

    def route(self, request: InferenceRequest) -> RouteDecision:
        self.ledger.assert_new_inference_permitted()
        request = self.compile_request(request)
        decision = self.router.route(request, self.ledger.status(current_cycle=request.cycle_id))
        if decision.reason_code != "NO_INFERENCE_REQUIRED":
            self.store.persist_route(decision)
        return decision

    @staticmethod
    def _schema_diagnostic(error: jsonschema.ValidationError) -> str:
        """Describe a validator failure using schema vocabulary, never response text."""
        while error.validator in ("oneOf", "anyOf") and error.context:
            # Report the defect inside the alternative the answer chose, not the choice itself.
            branches: dict[Any, list[jsonschema.ValidationError]] = {}
            for item in error.context:
                branches.setdefault(item.relative_schema_path[0], []).append(item)
            chosen = [items for items in branches.values()
                      if not any(item.validator == "type" or item.path and item.path[-1] in ("kind", "op")
                                 for item in items)]
            if len(chosen) != 1:
                break
            error = chosen[0][0]
        rule = error.validator
        rules = {"required", "additionalProperties", "type", "oneOf", "anyOf", "enum",
                 "const", "minLength", "maxLength", "minItems", "maxItems", "uniqueItems",
                 "minimum", "maximum", "pattern"}
        rule = rule if isinstance(rule, str) and rule in rules else "other"
        fields = (_AGENT_PROPOSAL_MODEL_FIELDS | _AGENT_PROPOSAL_PROTOCOL_FIELDS
                  | {"lean_proofs", "input_return", "scope_reviews", "technical_reviews"})
        field = next(iter(error.absolute_path), None)
        if field is None and rule == "required" and isinstance(error.instance, dict):
            field = next((name for name in error.validator_value
                          if name in fields and name not in error.instance), None)
        return f"{rule}:{field}" if isinstance(field, str) and field in fields else rule

    def _validated_document(self, request: InferenceRequest, response: str, *,
                            diagnostics: dict[str, str] | None = None) -> tuple[dict[str, Any] | None, str | None]:
        contract_root = getattr(self, "contract_root", self.root)
        if degenerate_repetition(response):
            return None, "OUTPUT_REPETITION_DETECTED"
        try:
            value = _decode_model_content(response)
        except (ValueError, RecursionError):
            return None, "OUTPUT_INVALID_JSON"
        except InferenceOutputError:
            return None, "OUTPUT_CONTRACT_INVALID"
        notes: list[str] = []
        try:
            if request.requested_output_schema == "agent-proposal.schema.json":
                document = compose_agent_proposal(contract_root, request, value, notes=notes)
                if notes and diagnostics is not None:
                    diagnostics["normalized"] = ",".join(notes)
                return document, None
            if request.department_task_created_at is not None:
                return _compose_single_task_department(contract_root, request, value), None
            if request.judgment_context is not None:
                from .routed_evaluation import compose_judgment
                document = compose_judgment(contract_root, request, value, notes=notes)
                if notes and diagnostics is not None:
                    diagnostics["normalized"] = ",".join(notes)
                return document, None
            schema = load_requested_output_schema(contract_root, request.requested_output_schema)
            validator(schema).validate(value)
        except (jsonschema.ValidationError, InferenceOutputError) as error:
            schema_error = error if isinstance(error, jsonschema.ValidationError) else error.__cause__
            if isinstance(schema_error, jsonschema.ValidationError):
                if diagnostics is not None:
                    diagnostics["detail"] = InferenceRuntime._schema_diagnostic(schema_error)
                return None, "OUTPUT_SCHEMA_INVALID"
            return None, "OUTPUT_CONTRACT_INVALID"
        if not isinstance(value, dict) or not output_identity_matches(request, value):
            return None, "OUTPUT_CONTRACT_INVALID"
        return value, None

    def _keep_rejected(self, call_id: str, data: bytes) -> None:
        self.ledger.logger.emit("inference_rejected_output", {
            "call_id": call_id, **self.store.persist_rejected(call_id, data),
        }, level="WARNING")

    def _persist_receipt(self, receipt: InferenceReceipt, reason: str | None = None) -> dict[str, Any]:
        if self.raw_responses is not None:
            document = receipt.public()
            document["receipt_hash"] = sha256(canonical_bytes(document))
            self.raw_responses.bind(document, reason)
        return self.store.persist_receipt(receipt)

    @staticmethod
    def _receipt_from_manifest(manifest: Mapping[str, Any]) -> InferenceReceipt:
        names = InferenceReceipt.__dataclass_fields__
        try:
            return InferenceReceipt(**{name: manifest[name] for name in names if name in manifest})
        except (KeyError, TypeError) as error:
            raise InferenceIntegrityError("durable output lacks receipt reconstruction metadata") from error

    @staticmethod
    def _estimated_cost(request: InferenceRequest, target: InferenceTarget) -> int:
        if target.serving is not None:
            return target.reservation_cost(request.max_output_tokens)
        return target.pricing.cost(request.estimate_tokens, request.max_output_tokens, 0) if target.pricing else 0

    def _canonical_cost(self, result: InferenceResult, target: InferenceTarget) -> tuple[int | None, str | None]:
        if target.pricing is None:
            return result.cost_microunits, result.currency
        if not result.usage_available or any(
            value is None for value in (result.input_tokens, result.output_tokens, result.cache_tokens)
        ):
            return None, None
        cost = target.pricing.cost(
            int(result.input_tokens), int(result.output_tokens), int(result.cache_tokens),
        )
        return cost, target.pricing.currency

    @staticmethod
    def provider_evidence(result: InferenceResult, target: InferenceTarget, reserve: int, output_limit: int,
                          *, observe_cost_only: bool = False) -> dict[str, Any]:
        quoted = None
        if target.pricing and result.usage_available:
            quoted = target.pricing.cost(result.input_tokens, result.output_tokens, result.cache_tokens)
        reported = None
        if result.provider_cost is not None and result.provider_currency == "USD":
            reported = _usd_microunits(result.provider_cost)
            if reported > 2**63 - 1:
                raise InferenceBackendError("BACKEND_FAILURE", "reported cost exceeds accounting range", sent=True)
        # A reported cost is only trusted below the ceiling when usage is known too.
        if reported is not None and not observe_cost_only and not result.usage_available and reported <= reserve:
            reported = None
        status = (
            "confirmed" if reported is not None else "local_zero" if target.local
            else "estimated" if quoted is not None and result.provider_cost is None else "unknown"
        )
        return {
            "output_token_limit": output_limit,
            "backend_finish_reason": result.finish_reason,
            "served_model": result.served_model,
            "served_upstream": result.served_upstream,
            "local_model_sha256": target.serving.local_digest,
            "provider_cost": result.provider_cost,
            "provider_currency": result.provider_currency,
            "cost_status": status,
            "quoted_cost_microunits": quoted,
            "reserved_cost_microunits": None if observe_cost_only else reserve,
            # ADR-066: served_* above are reported by the gateway, not attested.
            **({"identity_attestation": "none", "cost_attestation": (
                "none" if target.luna_unattested_cost else "operator_declaration")}
               if target.luna_exploratory else {}),
        }

    def _reconcile_receipt(self, value: Mapping[str, Any]) -> dict[str, Any]:
        return self.ledger.reconcile(
            value["reservation_id"], receipt_id=value["receipt_id"],
            input_tokens=value.get("input_tokens"), output_tokens=value.get("output_tokens"),
            cache_tokens=value.get("cache_tokens"), wall_time_seconds=value.get("wall_time_seconds"),
            cost_microunits=value.get("cost_microunits"), currency=value.get("currency"),
            usage_available=(False if generation_usage_conflicts(value)
                             else value.get("usage_available")),
            inference_receipt_sha256=value["receipt_hash"] if "provider_evidence" in value else None,
        )

    def compile_request(self, request: InferenceRequest) -> InferenceRequest:
        """Derive the exact prompt and request identity used for admission and replay."""
        if request.requested_output_tokens is not None:
            raise InferenceRoutingError("generation requires an uncompiled request")
        config = self.registry.generation
        if config is None or request.activation_mode == "FREEZE":
            return request
        route = self.registry.role_routes.get(request.effective_routing_role_id)
        if route is None:
            raise InferenceRoutingError("generation requires a fixed route")
        target = self.registry.target(route["targets"][0])
        if self.registry.uses_luna_messages != (request.system_prompt is not None):
            raise InferenceRoutingError("generation request does not match the profile's message roles")
        contract, _ = load_generation_contract(self.contract_root, config["contract_sha256"],
                                               luna_local=target.luna_local_generation)
        requested = request.max_output_tokens
        ceiling = min(requested, self.registry.output_limit(request.effective_routing_role_id, target))
        carried = ""
        if schema_in_prompt(self.contract_root, request, target):
            schema_bytes = 0
            if request.judgment_context is None:  # Judgments already carry their output_contract.
                carried = _PROMPT_SCHEMA + json.dumps(
                    model_output_schema(self.contract_root, request), ensure_ascii=False, sort_keys=True,
                    separators=(",", ":")) + "\n"
        else:
            schema_bytes = len(canonical_bytes(transport_schema(self.contract_root, request, target)))

        def render(limit: int) -> tuple[str, str | None]:
            generation = contract.replace(_OUTPUT_PLACEHOLDER, str(limit)) + "\n\n"
            if request.system_prompt is not None:
                return request.prompt, generation + request.system_prompt + carried
            return generation + request.prompt, None

        # Use the initial (longest) decimal value for the bound. Reducing the
        # ceiling cannot increase the UTF-8 size of the compiled wire prompt.
        first_prompt, first_system = render(ceiling)
        prompt_payload = first_prompt if first_system is None else prompt_messages(first_prompt, first_system)
        estimated_input = (len(canonical_bytes(prompt_payload)) + schema_bytes
                           + GENERATION_INPUT_OVERHEAD)
        estimated_input = max(request.estimate_tokens, estimated_input)
        effective = min(ceiling, target.context_limit - estimated_input)
        if self.registry.context_only and effective < 1:
            estimated_input = -(-estimated_input // DENSE_BYTES_PER_TOKEN)
            effective = min(ceiling, target.context_limit - estimated_input)
        if self.registry.context_only and effective < 1:
            raise InferenceContextExceeded("compiled messages exceed the model context",
                                           estimated_input=estimated_input, context_limit=target.context_limit,
                                           model=target.model)
        if effective < 1 or (not self.registry.context_only and estimated_input > config["max_input_tokens"]):
            raise InferenceRoutingError("compiled generation exceeds the input or context allowance")
        prompt, system_prompt = render(effective)
        return replace(request, prompt=prompt, system_prompt=system_prompt,
                       prompt_hash=prompt_digest(prompt, system_prompt),
                       estimate_tokens=estimated_input, max_output_tokens=effective,
                       requested_output_tokens=requested)

    def execute(
        self, request: InferenceRequest, *, live: bool = False,
        allow_test_doubles: bool = False, wait_for_dispatch=None,
    ) -> dict[str, Any]:
        if type(live) is not bool or type(allow_test_doubles) is not bool:
            raise InferenceConfigError("runtime flags must be strictly boolean")
        if self.registry.privacy_mode is not None and request.privacy_mode != self.registry.privacy_mode:
            raise InferenceRoutingError("request privacy mode differs from project policy")
        self.ledger.assert_new_inference_permitted()
        request = self.compile_request(request)
        decision = self.router.route(request, self.ledger.status(current_cycle=request.cycle_id))
        if decision.reason_code == "NO_INFERENCE_REQUIRED":
            return {"decision": decision.identity(), "result": None, "receipt": None, "replayed": False}
        target = self.registry.target(str(decision.target_id))
        if wait_for_dispatch is not None:
            with wait_for_dispatch(target.model):
                self.ledger.assert_new_inference_permitted()
                return self._execute_routed(request, decision, target, live, allow_test_doubles)
        return self._execute_routed(request, decision, target, live, allow_test_doubles)

    def _execute_routed(self, request, decision, target, live, allow_test_doubles):
        if self.raw_responses is not None and (
            not target.local or target.provider != "ollama" or target.api_key_env is not None
            or target.endpoint != "http://127.0.0.1:11434/v1/chat/completions"
        ):
            raise InferenceConfigError("raw response capture requires credential-free Ollama loopback")
        registered_backend = self.backends.get(target.backend_type)
        if target.backend_type == "fake" or getattr(registered_backend, "is_test_double", False):
            if live or not allow_test_doubles:
                raise InferenceBackendError("BACKEND_FAILURE", "test double is not authorized, including replay", sent=False)
        persisted_route = self.store.persist_route(decision)
        call_id = self.call_id(request, decision)
        existing = self.store.receipt_for_call(call_id)
        if existing is not None:
            if existing.get("route_decision_hash") != decision.decision_hash or existing.get("prompt_hash") != request.prompt_hash:
                raise InferenceIntegrityError("existing receipt conflicts with replayed request")
            if existing.get("output_sha256") is not None:
                durable = self.store.output_for_call(call_id)
                if (
                    durable is None
                    or durable["manifest"].get("output_sha256") != existing.get("output_sha256")
                    or durable["manifest"].get("output_locator") != existing.get("output_locator")
                    or durable["manifest"].get("context_hash") != existing.get("context_hash")
                    or durable["manifest"].get("privacy_mode") != existing.get("privacy_mode")
                    or (target.serving is not None and any(
                        durable["manifest"].get(key) != value for key, value in existing.items()
                        if key != "receipt_hash"
                    ))
                ):
                    raise InferenceIntegrityError("receipt and durable output binding differ")
            if self.raw_responses is not None:
                self.raw_responses.bind(existing)
            reconciled = self._reconcile_receipt(existing)
            self._require_usable(existing, reconciled)
            return {"decision": persisted_route, "result": None, "receipt": existing, "reconciled": reconciled, "replayed": True}
        target = self.registry.target(str(decision.target_id))
        if "structured_output" in target.capabilities:
            # Validate the exact project-local schema before reserve/admit so
            # an unsafe generation contract can never consume a backend call.
            transport = transport_schema(self.contract_root, request, target)
        if not target.local and request.context_hash is None:
            raise InferenceRoutingError("remote routing requires a hash-bound materialized context")
        if target.paid and not self.registry.observe_cost_only and (
            self.ledger.max_run_cost_microunits is None
            or (target.billing is not None and (
                target.charge_cap is None or self.ledger.currency != "USD"
                or target.charge_cap > self.ledger.max_run_cost_microunits
            ))
            or (target.billing is None and (
                target.pricing is None or self.ledger.currency != target.pricing.currency
            ))
        ):
            raise InferenceRoutingError("paid routing lacks matching monetary enforcement")
        if not target.local:
            if any(str(path) in message["content"]
                   for path in (self.root, self.contract_root, Path.home())
                   for message in prompt_messages(request.prompt, request.system_prompt)):
                raise InferenceRoutingError("remote prompt carries a local filesystem path")
        durable_output = self.store.output_for_call(call_id)
        backend = None
        model_context_tokens = None
        if durable_output is None:
            backend = self.backends.get(target.backend_type)
            if backend is None:
                raise InferenceBackendError("BACKEND_FAILURE", "selected backend is not registered", sent=False)
            now = self.clock.now_utc() if self.clock is not None else _now()
            if target.valid_until is not None and str(now)[:10] > target.valid_until:
                raise InferenceRoutingError("the declared model validity has expired")
            is_test_double = getattr(backend, "is_test_double", False)
            if is_test_double:
                if not allow_test_doubles or live:
                    raise InferenceBackendError("BACKEND_FAILURE", "test double is not authorized", sent=False)
            elif not live:
                raise InferenceBackendError("BACKEND_FAILURE", "real inference requires live authorization", sent=False)
            if not is_test_double and target.api_key_env is not None and not credential_usable(os.environ.get(target.api_key_env)):
                # Refuse before reserve/admit: a missing credential is provably
                # not a sent request and must not leave an UNCERTAIN call.
                raise InferenceBackendError(
                    "BACKEND_FAILURE", "configured credential environment variable is unavailable",
                    sent=False, detail="credential_missing",
                )
            if target.luna_local_generation and not self.registry.observe_cost_only and (
                not luna_run_cost_authorized(self.ledger.max_run_cost_microunits) or self.ledger.currency != "USD"
            ):
                raise InferenceRoutingError("Luna local generation requires a run authorization within USD 10")
            if decision.generation is not None:
                admit_generation = getattr(backend, "admit_generation", None)
                if admit_generation is None:
                    raise InferenceBackendError("BACKEND_FAILURE", "backend has no verifiable generation contract", sent=False)
                model_context_tokens = admit_generation(request, target)
                if (not target.luna_local_generation and
                        (type(model_context_tokens) is not int or model_context_tokens < target.context_limit)):
                    raise InferenceBackendError("BACKEND_FAILURE", "backend context capacity differs", sent=False)
            gateway_status = getattr(backend, "gateway_status", None)
            if not self.skip_luna_catalog and gateway_status is not None and target.luna_local_generation:
                # ADR-072: enforce catalog readiness unless the new plan explicitly selects direct dispatch.
                catalog_status = gateway_status(target)
                if catalog_status != "listed":
                    self.ledger.logger.emit("gateway_unavailable", {
                        "call_id": call_id, "target_id": target.target_id,
                        "role_id": request.role_id, "cycle_id": request.cycle_id,
                        "catalog_status": catalog_status,
                    })
                    raise InferenceBackendError(
                        "BACKEND_FAILURE", "gateway_unavailable: " + catalog_status,
                        sent=False, detail=(catalog_status if catalog_status in {
                            "credential_missing", "credential_rejected", "missing_or_ambiguous_model",
                        } else "gateway_unavailable"),
                    )
            if target.provider == GATEWAY_PROVIDER and not target.luna_local_generation:
                readiness = backend.preflight(target)
                if readiness.get("ready") is not True:
                    raise InferenceBackendError(
                        "BACKEND_FAILURE", "OmniRoute dispatch preflight blocked", sent=False,
                        detail=next(iter(readiness.get("blockers", ())), "gateway_preflight_required"),
                    )
        self.ledger.logger.emit("inference_routed", {
            "call_id": call_id, "target_id": target.target_id,
            "provider": target.provider, "model": target.model,
            "backend_type": target.backend_type,
            "route_decision_hash": decision.decision_hash,
            "routing_policy_hash": decision.routing_policy_hash,
            "attempt": request.attempt, "role_id": request.role_id,
            "cycle_id": request.cycle_id,
        })
        receipt_id = self.receipt_id(call_id)
        estimated_cost = 0 if self.registry.observe_cost_only else self._estimated_cost(request, target)
        reservation = self.ledger.reserve(
            # BudgetLimits.total_tokens accounts for observed input + output,
            # while ModelRouter separately adds max_output_tokens to the input
            # estimate for context admission. Reserve the full projected usage
            # here so a response at its output ceiling cannot be underbudgeted.
            call_id, (generation_reserve(request.estimate_tokens, request.max_output_tokens, target)
                      if decision.generation is not None else request.estimate_tokens + request.max_output_tokens),
            cycle_id=request.cycle_id,
            department_id=request.department_id, role_id=request.role_id,
            routing_role_id=request.routing_role_id,
            attempt=request.attempt, provider=target.provider, model=target.model,
            estimated_wall_time_seconds=target.timeout_seconds,
            estimated_cost_microunits=estimated_cost,
            children=1,
            extra_judgment=request.extra_judgment, live=live,
        )
        if durable_output is not None:
            if reservation.get("status") not in {"ADMITTED", "UNCERTAIN", "RECONCILED"}:
                raise InferenceIntegrityError("durable output exists before a compatible admission")
            recovered_receipt = self._receipt_from_manifest(durable_output["manifest"])
            if decision.generation is not None:
                validate_provider_receipt(recovered_receipt.public(), persisted_route, reservation, self.registry)
            persisted_receipt = self._persist_receipt(recovered_receipt)
            reconciled = self._reconcile_receipt(persisted_receipt)
            self._require_usable(persisted_receipt, reconciled)
            return {
                "decision": persisted_route, "result": None,
                "receipt": persisted_receipt, "reconciled": reconciled,
                "replayed": True, "recovered_from_output": True,
            }
        if reservation.get("status") == "RESERVED":
            raise InferenceIntegrityError("an earlier reservation requires explicit non-admission proof")
        if reservation.get("status") in {"ADMITTED", "UNCERTAIN"}:
            if reservation.get("status") == "ADMITTED":
                self.ledger.mark_uncertain(
                    reservation["reservation_id"], "response_unknown_after_admission",
                    receipt_id=receipt_id,
                )
            raise InferenceBackendError(
                "BACKEND_FAILURE", "admitted call has no durable response; automatic retry is forbidden",
                sent=True,
            )
        if self.fault is not None:
            self.fault("after_reserve")
        self.ledger.admit(reservation["reservation_id"], receipt_id, require_new=True)
        try:
            if self.fault is not None:
                self.fault("after_admit")
            if backend is None:
                raise InferenceIntegrityError("backend is unexpectedly unavailable for a new call")
            with self.awaiting_response(), capture_call(self.raw_responses, call_id, request, target):
                result = backend.complete(request, target)
            if not isinstance(result, InferenceResult):
                raise InferenceBackendError("BACKEND_FAILURE", "backend returned an invalid result", sent=True)
            if target.gateway_policy is not None and not target.luna_exploratory:
                try:
                    verified = verify_receipt(result.gateway_evidence, target.gateway_policy, model=target.model,
                                              request_key=request.request_hash, accepted=True,
                                              output_limit=request.max_output_tokens,
                                              require_wire_limit=not target.luna_local_generation,
                                              luna_local=target.luna_local_generation)
                except ValueError as error:
                    raise InferenceBackendError("BACKEND_FAILURE", "signed OmniRoute receipt invalid", sent=True) from error
                if result.served_model != verified["served_model"] or result.served_upstream != verified["provider"]:
                    raise InferenceBackendError("BACKEND_FAILURE", "OmniRoute reply differs from signed evidence", sent=True)
                if target.luna_local_generation and (
                    result.provider_currency != "USD" or result.provider_cost is None
                    or _usd_microunits(result.provider_cost) != verified["incremental_cost_microunits"]
                ):
                    raise InferenceBackendError("BACKEND_FAILURE", "Luna charge differs from signed evidence", sent=True)
            generation = None
            if decision.generation is not None:
                if (result.wire_output_parameter != generation_parameter(target)
                        or result.wire_output_tokens != (None if target.luna_local_generation
                                                         else request.max_output_tokens)):
                    raise InferenceBackendError("BACKEND_FAILURE", "backend wire output ceiling differs", sent=True)
                generation = {**decision.generation, "wire_output_parameter": result.wire_output_parameter,
                              "wire_output_tokens": result.wire_output_tokens,
                              "reasoning_tokens": result.reasoning_tokens,
                              "usage_inconsistent": result.usage_inconsistent,
                              "model_context_tokens": model_context_tokens}
                if target.luna_local_generation:
                    generation.update(luna_local_evidence(target))
            result = effective_usage(result)
            response_limit = request.max_output_tokens if generation is not None else target.max_output_tokens
            if (not target.luna_local_generation
                    and len(result.response.encode("utf-8")) > max(4096, response_limit * 32)):
                self._keep_rejected(call_id, result.response.encode("utf-8"))
                raise InferenceBackendError("BACKEND_FAILURE", "backend content exceeds the routed output bound", sent=True)
            diagnostics: dict[str, str] = {}
            document, validation_reason = self._validated_document(request, result.response, diagnostics=diagnostics)
            schema_valid = document is not None
            finish_reason = result.finish_reason if schema_valid else "schema_invalid"
            created_at = self.clock.now_utc() if self.clock is not None else _now()
            evidence = None
            if target.serving is not None:
                evidence = self.provider_evidence(result, target, estimated_cost, request.max_output_tokens,
                                                  observe_cost_only=self.registry.observe_cost_only)
                cost_microunits = provider_debit(evidence)
                currency = "USD" if cost_microunits is not None else None
                failure = provider_failure(result, target, request.max_output_tokens, evidence,
                                           generation=generation, context_only=self.registry.context_only)
                if failure is not None:
                    document, finish_reason, validation_reason = None, "error", failure
                evidence["failure"] = failure
                if result.gateway_evidence is not None:
                    evidence["gateway_receipt"] = dict(result.gateway_evidence)
                if target.schema_dialect is not None:
                    evidence["transport_schema_sha256"] = sha256(canonical_bytes(transport))
            else:
                cost_microunits, currency = self._canonical_cost(result, target)
            receipt = InferenceReceipt(
                receipt_id, request.run_id, request.cycle_id, request.task_id,
                request.role_id, call_id, reservation["reservation_id"],
                decision.decision_hash, decision.routing_policy_hash,
                target.provider, target.model, target.target_id,
                target.backend_type, target.independence_group,
                request.prompt_hash, sha256(result.response.encode("utf-8")),
                request.requested_output_schema, result.input_tokens,
                result.output_tokens, result.cache_tokens, result.usage_available,
                cost_microunits, currency, result.wall_time_seconds,
                finish_reason, request.attempt, request.escalation_from,
                request.escalation_reason, created_at,
                None, None, request.context_hash, request.privacy_mode,
                request.routing_role_id, request.actor_kind, request.actor_id,
                evidence, generation,
            )
            if document is not None:
                output_manifest = self.store.persist_output(
                    call_id, document, receipt.public() | {
                        "output_sha256": None, "output_locator": None,
                    },
                )
                receipt = replace(
                    receipt,
                    output_sha256=output_manifest["output_sha256"],
                    output_locator=output_manifest["output_locator"],
                )
                if self.fault is not None:
                    self.fault("after_output")
            if document is None:
                self._keep_rejected(call_id, result.response.encode("utf-8"))
            elif "normalized" in diagnostics:
                self.ledger.logger.emit("inference_normalized_output", {
                    "call_id": call_id, "normalized": diagnostics["normalized"],
                    **self.store.persist_rejected(call_id, result.response.encode("utf-8"), normalized=True),
                })
            persisted_receipt = self._persist_receipt(receipt, validation_reason)
            self.ledger.logger.emit("inference_receipt", {
                "call_id": call_id, "receipt_id": receipt_id,
                "target_id": target.target_id, "provider": target.provider,
                "model": target.model, "backend_type": target.backend_type,
                "finish_reason": finish_reason,
                **({"reason_code": validation_reason} if validation_reason else {}),
                **diagnostics,
                "usage_available": result.usage_available,
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
                "cache_tokens": result.cache_tokens,
                "wall_time_seconds": result.wall_time_seconds,
                **({"served_model": result.served_model} if result.served_model is not None else {}),
                **({"provider_cost": result.provider_cost} if result.provider_cost is not None else {}),
            })
            if self.fault is not None:
                self.fault("after_receipt")
            reconciled = self._reconcile_receipt(persisted_receipt)
        except InferenceOutputError:
            raise
        except BaseException as error:
            # SystemExit/KeyboardInterrupt model a process death and must leave
            # an already-persisted receipt recoverable rather than rewriting
            # the ledger during teardown.
            if not isinstance(error, (SystemExit, KeyboardInterrupt)):
                body = getattr(error, "rejected_body", None)
                if body:
                    self._keep_rejected(call_id, body)
                reason = error.reason_code if isinstance(error, InferenceBackendError) else "BACKEND_FAILURE"
                self.ledger.mark_uncertain(reservation["reservation_id"], reason.lower(), receipt_id=receipt_id)
                if self.raw_responses is not None:
                    self.raw_responses.record_error(
                        call_id, reason, error.detail if isinstance(error, InferenceBackendError) else None,
                    )
                rejection_sha = None
                proof = getattr(error, "gateway_evidence", None)
                if proof is not None and target.gateway_policy is not None and not target.luna_exploratory:
                    try:
                        verify_receipt(proof, target.gateway_policy, model=target.model,
                                       request_key=request.request_hash, accepted=False,
                                       output_limit=request.max_output_tokens,
                                       require_wire_limit=not target.luna_local_generation,
                                       luna_local=target.luna_local_generation)
                    except ValueError as invalid:
                        raise InferenceIntegrityError("signed gateway rejection invalid") from invalid
                    rejection_sha = self.store.persist_gateway_rejection(call_id, proof)
                self.ledger.logger.emit("inference_uncertain", {
                    "call_id": call_id, "receipt_id": receipt_id,
                    "target_id": target.target_id, "reason_code": reason,
                    "attempt": request.attempt,
                    **({"gateway_rejection_sha256": rejection_sha} if rejection_sha is not None else {}),
                    **({"detail": error.detail} if getattr(error, "detail", None) else {}),
                }, level="WARNING")
            raise
        self._require_usable(persisted_receipt, reconciled)
        if not schema_valid:
            raise InferenceSchemaRejected(
                "backend output does not satisfy requested schema", call_id=call_id,
                receipt_id=persisted_receipt["receipt_id"], response_hash=persisted_receipt.get("response_hash"))
        if self.fault is not None:
            self.fault("after_reconcile")
        return {
            "decision": persisted_route, "result": result,
            "receipt": persisted_receipt, "reconciled": reconciled,
            "replayed": False,
        }

    def reconcile_interrupted(self) -> dict[str, Any]:
        """Close admissions with durable proof. This path never dispatches."""
        reservations = self.ledger._state_locked()["reservations"]
        routes = {route["route_decision_hash"]: route for route in self.store.routes()}
        settled, unresolved = [], []
        for item in reservations.values():
            if item.get("operation_kind") == "lean" or not self.ledger._open(item):
                continue
            call_id = item["call_id"]
            receipt = self.store.receipt_for_call(call_id)
            output = self.store.output_for_call(call_id)
            if item["status"] == "RESERVED" or (receipt is None and output is None):
                unresolved.append(call_id)
                continue
            candidate = None
            if receipt is None:
                candidate = self._receipt_from_manifest(output["manifest"])
                receipt = candidate.public()
            route = routes.get(receipt["route_decision_hash"])
            if route is None:
                raise InferenceIntegrityError("interrupted call lacks its durable route")
            validate_provider_receipt(receipt, route, item, self.registry)
            if receipt["output_sha256"] is not None:
                if output is None or any(
                    output["manifest"].get(key) != value for key, value in receipt.items() if key != "receipt_hash"
                ):
                    raise InferenceIntegrityError("interrupted call lacks its matching durable output")
            elif output is not None:
                raise InferenceIntegrityError("interrupted call has unexpected durable output")
            if candidate is not None:
                receipt = self._persist_receipt(candidate)
            elif self.raw_responses is not None:
                self.raw_responses.bind(receipt)
            projected = self._reconcile_receipt(receipt)
            (settled if projected["status"] == "RECONCILED" else unresolved).append(call_id)
        return {"reconciled": sorted(settled), "unresolved": sorted(unresolved)}

    def _require_usable(self, receipt: Mapping[str, Any], reservation: Mapping[str, Any]) -> None:
        evidence = receipt.get("provider_evidence")
        if evidence is not None:
            if evidence["failure"] is not None:
                if (self.registry.context_only and reservation["status"] == "RECONCILED"
                        and evidence["failure"] in DISCARDABLE_PROVIDER_FAILURES):
                    raise InferenceSchemaRejected(
                        evidence["failure"], call_id=receipt["call_id"], receipt_id=receipt["receipt_id"],
                        response_hash=receipt.get("response_hash"))
                raise InferenceOutputError("provider response rejected: " + evidence["failure"])
            if reservation["status"] != "RECONCILED":
                raise InferenceOutputError("provider usage is unresolved")
            if receipt["finish_reason"] == "schema_invalid":
                raise InferenceSchemaRejected(
                    "backend output does not satisfy requested schema", call_id=receipt["call_id"],
                    receipt_id=receipt["receipt_id"], response_hash=receipt.get("response_hash"))

    def escalation(self, request: InferenceRequest, previous: RouteDecision, reason_code: str) -> RouteDecision:
        escalated = request.escalated(previous.decision_hash, reason_code)
        decision = self.router.route(escalated, self.ledger.status(current_cycle=request.cycle_id))
        self.store.persist_route(decision)
        return decision

    def status(self) -> dict[str, Any]:
        routes = sorted(
            self.store.routes(),
            key=lambda item: (str(item.get("created_at", "")), str(item.get("route_decision_hash", ""))),
        )
        receipts = self.store.receipts()
        calls_by_target: dict[str, int] = {}
        tokens_by_target: dict[str, int] = {}
        tokens_by_model: dict[str, int] = {}
        for receipt in receipts:
            target = receipt["target_id"]
            model = receipt["model"]
            calls_by_target[target] = calls_by_target.get(target, 0) + 1
            if receipt.get("usage_available") and not generation_usage_conflicts(receipt):
                tokens = sum(int(receipt.get(field) or 0) for field in ("input_tokens", "output_tokens", "cache_tokens"))
                tokens_by_target[target] = tokens_by_target.get(target, 0) + tokens
                tokens_by_model[model] = tokens_by_model.get(model, 0) + tokens
        budget = self.ledger.status()
        inference_reservations = [item for item in budget["reservations"] if str(item.get("call_id", "")).startswith("ic-")]
        return {
            **self.registry.status(),
            "calls_by_target": calls_by_target,
            "tokens_by_target": tokens_by_target,
            "tokens_by_model": tokens_by_model,
            "open_inference_calls": sum(item.get("status") in {"RESERVED", "ADMITTED"} for item in inference_reservations),
            "uncertain_inference_calls": sum(item.get("status") == "UNCERTAIN" for item in inference_reservations),
            "last_route_decision": routes[-1] if routes else None,
            "last_escalation": next((item for item in reversed(routes) if item.get("attempt", 0) > 0), None),
            "assurance": budget["assurance"],
        }


def generation_parameter(target: InferenceTarget) -> str | None:
    if target.luna_local_generation:
        return None
    return "num_predict" if target.local else "max_tokens"


def luna_local_evidence(target: InferenceTarget) -> dict[str, Any]:
    return {
        "upstream_output_ceiling": "unsupported_operator_accepted",
        "context_capacity": "declared_unverified",
        "declared_context_tokens": target.context_limit,
        "quota_independence": "unverified_operator_accepted",
        "output_acceptance": "observed_usage",
    }


def generation_usage_conflicts(receipt: Mapping[str, Any]) -> bool:
    evidence = receipt.get("provider_evidence") or {}
    return (receipt.get("generation") is not None
            and evidence.get("failure") == "PROVIDER_USAGE_CONTRADICTORY")


def validate_provider_receipt(
    receipt: Mapping[str, Any], route: Mapping[str, Any], reservation: Mapping[str, Any],
    registry: ModelRegistry,
) -> None:
    """Recompute strict admission and evidence for M13 and offline reconciliation."""
    from .inference_providers import AMKL_REVIEW_ROLES

    target = registry.target(receipt["target_id"])
    if target.endpoint == LUNA_20128_ENDPOINT and not target.luna_local_generation:
        raise InferenceIntegrityError("OmniRoute Luna has no supported upstream output ceiling evidence")
    role = receipt.get("routing_role_id") or receipt["role_id"]
    policy_route = registry.role_routes.get(role)
    evidence = receipt.get("provider_evidence")
    identity_fields = ("target_id", "provider", "model", "backend_type", "independence_group")
    route_fields = (*identity_fields, "context_hash", "privacy_mode", "attempt", "routing_policy_hash")
    reserve_fields = ("cycle_id", "call_id", "role_id", "routing_role_id", "provider", "model", "attempt", "receipt_id")
    if (
        target.serving is None or not evidence or policy_route is None
        or policy_route["targets"] != (target.target_id,) or not target.enabled
        or registry.escalation_enabled or registry.max_route_attempts != 1
        or (receipt.get("actor_id") is not None and AMKL_REVIEW_ROLES.get(receipt["actor_id"]) != role)
        or any(receipt[key] != getattr(target, key) for key in identity_fields)
        or any(receipt[key] != route[key] for key in route_fields)
        or any(receipt.get(key) != reservation.get(key) for key in reserve_fields)
        or receipt["reservation_id"] != reservation["reservation_id"]
        or receipt["receipt_id"] != InferenceRuntime.receipt_id(receipt["call_id"])
        or receipt["route_decision_hash"] != route["route_decision_hash"]
        or receipt["attempt"] != 0 or receipt["routing_policy_hash"] != registry.policy_hash
        or receipt["privacy_mode"] != registry.privacy_mode
        or receipt["context_hash"] is None
        or (not target.local and registry.privacy_mode != "scoped_remote")
    ):
        raise InferenceIntegrityError("provider receipt differs from the frozen role, route or reservation")
    output_limit = evidence["output_token_limit"]
    generation = receipt.get("generation")
    if registry.generation is not None:
        if not isinstance(generation, Mapping) or not isinstance(route.get("generation"), Mapping):
            raise InferenceIntegrityError("generation evidence is required by the frozen route")
        routed = route["generation"]
        estimate = routed["estimated_input_tokens"]
        limit = min(routed["requested_output_tokens"], registry.output_limit(role, target),
                    target.context_limit - estimate)
        if (dict(routed) != {key: generation.get(key) for key in routed}
                or routed["contract_sha256"] != registry.generation["contract_sha256"]
                or not 0 < estimate < target.context_limit
                or (not registry.context_only and estimate > registry.generation["max_input_tokens"])
                or not 0 < limit == output_limit == routed["effective_output_tokens"]
                or generation["wire_output_parameter"] != generation_parameter(target)
                or (not registry.context_only and routed["requested_output_tokens"] > MAX_OUTPUT_TOKENS)
                or reservation["estimate_tokens"] != generation_reserve(estimate, limit, target)):
            raise InferenceIntegrityError("generation receipt, forwarded ceiling or reservation differs")
        if target.luna_local_generation:
            if (routed.get("control") != target.generation_control
                    or generation["wire_output_tokens"] is not None or generation["model_context_tokens"] is not None
                    or any(generation.get(key) != value for key, value in luna_local_evidence(target).items())):
                raise InferenceIntegrityError("Luna receipt misstates local or upstream generation controls")
        elif (routed.get("control") is not None or generation.get("control") is not None
              or generation["wire_output_tokens"] != limit
              or generation["model_context_tokens"] < target.context_limit):
            raise InferenceIntegrityError("strict generation requires the forwarded ceiling and verified capacity")
    elif generation is not None or route.get("generation") is not None:
        raise InferenceIntegrityError("unexpected generation evidence")
    reserve = 0 if registry.observe_cost_only else target.reservation_cost(output_limit)
    if not 0 < output_limit <= target.max_output_tokens or reservation["estimated_cost_microunits"] != reserve:
        raise InferenceIntegrityError("provider receipt exceeds the frozen reservation")
    observed = InferenceResult(
        "", receipt["input_tokens"], receipt["output_tokens"], receipt["cache_tokens"],
        receipt["usage_available"], wall_time_seconds=receipt["wall_time_seconds"],
        finish_reason=evidence["backend_finish_reason"],
        served_model=evidence["served_model"], served_upstream=evidence["served_upstream"],
        provider_cost=evidence["provider_cost"], provider_currency=evidence["provider_currency"],
        reasoning_tokens=generation["reasoning_tokens"] if generation is not None else None,
        usage_inconsistent=generation["usage_inconsistent"] if generation is not None else False,
    )
    computed = InferenceRuntime.provider_evidence(observed, target, reserve, output_limit,
                                                  observe_cost_only=registry.observe_cost_only)
    computed["failure"] = provider_failure(observed, target, output_limit, computed, generation=generation,
                                           context_only=registry.context_only)
    recorded = dict(evidence)
    digest = recorded.pop("transport_schema_sha256", None)
    gateway_receipt = recorded.pop("gateway_receipt", None)
    if target.gateway_policy is not None and not target.luna_exploratory:
        try:
            verified = verify_receipt(gateway_receipt, target.gateway_policy, model=target.model,
                                      request_key=route["request_hash"], accepted=True, output_limit=output_limit,
                                      require_wire_limit=generation is not None and not target.luna_local_generation,
                                      luna_local=target.luna_local_generation)
        except ValueError as error:
            raise InferenceIntegrityError("persisted gateway receipt is invalid") from error
        if observed.served_model != verified["served_model"] or observed.served_upstream != verified["provider"]:
            raise InferenceIntegrityError("persisted identity differs from signed gateway evidence")
        if target.luna_local_generation and (
            observed.provider_currency != "USD" or observed.provider_cost is None
            or _usd_microunits(observed.provider_cost) != verified["incremental_cost_microunits"]
        ):
            raise InferenceIntegrityError("persisted subscription charge differs from signed gateway evidence")
    elif gateway_receipt is not None:
        raise InferenceIntegrityError("unexpected signed gateway receipt")
    debit = provider_debit(computed)
    if (recorded != computed or (digest is None) != (target.schema_dialect is None)
            or receipt["currency"] != ("USD" if debit is not None else None) or receipt["cost_microunits"] != debit
            or (computed["failure"] is not None and (
                receipt["finish_reason"] != "error" or receipt["output_sha256"] is not None
            )) or (computed["failure"] is None and receipt["finish_reason"] not in {"stop", "schema_invalid"})):
        raise InferenceIntegrityError("provider receipt monetary or serving evidence differs")


def _usd_microunits(decimal_cost: str) -> int:
    dollars, _, fraction = decimal_cost.partition(".")
    micros = int(fraction[:6].ljust(6, "0"))
    round_up = bool(fraction[6:].strip("0"))
    return int(dollars) * 1_000_000 + micros + int(round_up)


def provider_debit(evidence: Mapping[str, Any]) -> int | None:
    if evidence["cost_status"] == "confirmed":
        return _usd_microunits(evidence["provider_cost"])
    if evidence["reserved_cost_microunits"] is None and evidence["cost_status"] == "local_zero":
        return 0
    return evidence["reserved_cost_microunits"]


def provider_failure(result: InferenceResult, target: InferenceTarget, output_limit: int,
                     evidence: Mapping[str, Any], *, generation: Mapping[str, Any] | None = None,
                     context_only: bool = False) -> str | None:
    if generation is not None and result.usage_available and (
        result.usage_inconsistent or (not context_only and not target.luna_local_generation and (
            result.input_tokens > generation["estimated_input_tokens"] or result.output_tokens > output_limit
        ))
        or result.cache_tokens > result.input_tokens or (target.local and result.cache_tokens != 0)
        or (result.reasoning_tokens is not None and result.reasoning_tokens > result.output_tokens)
    ):
        return "PROVIDER_USAGE_CONTRADICTORY"
    requested = target.model
    # The gateway may name the model without its provider prefix; the prefix is
    # checked separately through the reported serving provider.
    if target.provider == GATEWAY_PROVIDER and result.served_model == requested.split("/", 1)[-1]:
        requested = result.served_model
    if target.luna_exploratory:
        # ADR-066 / ADR-125: reported identity only. A missing gateway provider header is not invented.
        # Accept the exact native model name, or its effort-stripped base when the target itself carries an effort suffix.
        reported = target.serving.reported_upstream
        accepted = omniroute_served_models(target.model)
        identity_ok = result.served_model in accepted and (
            result.served_upstream is None or result.served_upstream.casefold() == reported.casefold())
    else:
        identity_ok = target.serving.matches(requested, result.served_model, result.served_upstream)
    if not identity_ok:
        return "PROVIDER_IDENTITY_MISMATCH"
    reserve = evidence["reserved_cost_microunits"]
    if reserve is not None and (provider_debit(evidence) > reserve
                                or (evidence["quoted_cost_microunits"] or 0) > reserve):
        return "PROVIDER_COST_OVERRUN"
    if result.provider_cost is not None and result.provider_currency != "USD":
        return "PROVIDER_CURRENCY_UNVERIFIED"
    if not result.usage_available:
        return "PROVIDER_USAGE_UNAVAILABLE"
    if (result.input_tokens > target.context_limit or result.output_tokens > output_limit
            or result.cache_tokens > result.input_tokens
            or (not context_only and target.luna_local_generation and generation is not None
                and result.input_tokens > generation["estimated_input_tokens"])):
        return "PROVIDER_TOKEN_OVERRUN"
    if result.wall_time_seconds > target.timeout_seconds:
        return "PROVIDER_TIMEOUT_OVERRUN"
    if result.finish_reason != "stop":
        return "PROVIDER_COMPLETION_INCOMPLETE"
    return None


def inference_preflight(root: str | Path) -> dict[str, Any]:
    registry = ModelRegistry.from_project(root)
    registry.validate_enabled_policy()
    return registry.status()


__all__ = [
    "BACKEND_TYPES", "CAPABILITIES", "ESCALATION_REASONS", "InferenceBackend",
    "InferenceBackendError", "InferenceConfigError", "InferenceError",
    "InferenceIntegrityError", "InferenceOutputError", "InferenceReceipt", "InferenceSchemaRejected",
    "InferenceRequest", "InferenceResult", "InferenceRuntime", "InferenceStore",
    "InferenceTarget", "ModelRegistry", "ModelRouter", "PAID_RUNTIME_READY",
    "PRIME_PER_CHILD_MODEL_SELECTION", "PRIVACY_MODES", "RECEIPT_SCHEMA_VERSION",
    "RouteDecision", "TargetPricing", "canonical_bytes",
    "inference_preflight", "routing_policy_hash", "sha256",
]
