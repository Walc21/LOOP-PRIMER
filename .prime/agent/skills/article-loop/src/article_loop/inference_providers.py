"""Closed catalog of inference providers for M12.5 targets (ADR-051).

The catalog fixes, per provider, the endpoint, the backend type, the name of
the environment variable that holds the credential and what is known about
structured outputs. Callers choose a provider by name and supply only the
model and the routing limits; they never supply an endpoint or a secret.
Building a target performs no network access.
"""

from __future__ import annotations

from dataclasses import dataclass
import os
import re
from typing import Any, Mapping, Sequence

from .inference import (
    CAPABILITIES, TIERS, InferenceConfigError, ModelRegistry, SCHEMA_VERSION,
    GATEWAY_ENDPOINT, GATEWAY_PROVIDER, route_model_valid,
)
from .roles import EXTENSION_ROLES, WORKER_ROLES
from .inference_backends import structured_chat_path_allowed
from .gateway_evidence import (
    HYDROGEN, LUNA_20128_ENDPOINT, LUNA_EXPLORATORY_CONTROL, LUNA_LOCAL_CONTROL, SONNET,
    luna_run_cost_authorized, omniroute_identities,
)


@dataclass(frozen=True)
class ProviderPreset:
    name: str
    provider: str
    backend_type: str
    endpoint: str
    local: bool
    api_key_env: str | None
    # "verified_offline": the request/response contract is covered by local
    # tests; "unverified": the provider documents an OpenAI-compatible API but
    # strict JSON Schema support has not been observed. Neither value claims
    # that the real service was reached.
    structured_output: str
    documentation: str
    availability: str = "não verificada"


PROVIDERS: Mapping[str, ProviderPreset] = {
    "ollama": ProviderPreset(
        "ollama", "ollama", "local_openai_compatible",
        "http://127.0.0.1:11434/v1/chat/completions", True, None,
        "verified_offline", "https://github.com/ollama/ollama/blob/main/docs/openai.md",
    ),
    "openrouter": ProviderPreset(
        "openrouter", "openrouter", "remote_openai_compatible",
        "https://openrouter.ai/api/v1/chat/completions", False, "OPENROUTER_API_KEY",
        "verified_offline", "https://openrouter.ai/docs/api/reference/overview",
    ),
    "command_code": ProviderPreset(
        "command_code", "command_code", "remote_openai_compatible",
        "https://api.commandcode.ai/provider/v1/chat/completions", False,
        "COMMAND_CODE_API_KEY", "unverified", "https://commandcode.ai/docs/provider-api",
    ),
    GATEWAY_PROVIDER: ProviderPreset(
        GATEWAY_PROVIDER, GATEWAY_PROVIDER, "remote_openai_compatible",
        GATEWAY_ENDPOINT, False, "OMNIROUTE_API_KEY", "unverified",
        "https://github.com/cheaper-inference/omniroute/blob/main/docs/reference/API_REFERENCE.md",
    ),
}

_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")


def preset(name: str) -> ProviderPreset:
    if not isinstance(name, str) or name not in PROVIDERS:
        raise InferenceConfigError("inference provider is not in the closed catalog")
    return PROVIDERS[name]


def provider_target(
    name: str, *, target_id: str, model: str, independence_group: str,
    capabilities: Sequence[str] = ("language", "structured_output"),
    tier: str = "mid", context_limit: int = 8192, max_output_tokens: int = 2048,
    timeout_seconds: int = 600, paid: bool = False,
    pricing: Mapping[str, Any] | None = None,
    accept_unverified_structured_output: bool = False,
    billing: Mapping[str, Any] | None = None, omniroute_20128: bool = False,
) -> dict[str, Any]:
    """Return one registry target declaration for a catalog provider."""
    selected = preset(name)
    # The caller still pins the endpoint; this only admits the names that route publishes (ADR-128).
    names = LUNA_20128_ENDPOINT if omniroute_20128 and name == GATEWAY_PROVIDER else selected.endpoint
    if not route_model_valid(model, names):
        raise InferenceConfigError("provider model identifier is invalid")
    for label, value in (("target_id", target_id), ("independence_group", independence_group)):
        if not isinstance(value, str) or _ID.fullmatch(value) is None:
            raise InferenceConfigError(f"provider {label} is invalid")
    caps = list(capabilities)
    if not caps or any(cap not in CAPABILITIES for cap in caps) or len(set(caps)) != len(caps):
        raise InferenceConfigError("provider capabilities are invalid")
    if tier not in TIERS:
        raise InferenceConfigError("provider tier is invalid")
    if ("structured_output" in caps and selected.structured_output != "verified_offline"
            and accept_unverified_structured_output is not True):
        raise InferenceConfigError(
            "structured output for this provider is unverified; acknowledge it explicitly",
        )
    if paid and pricing is None and billing is None:
        raise InferenceConfigError("a paid provider target requires explicit pricing")
    if not selected.local and not paid and pricing is not None and any(
            value for key, value in pricing.items() if key != "currency"):
        raise InferenceConfigError("a free target must declare zero prices only")
    if selected.local and (paid or pricing is not None):
        raise InferenceConfigError("the local provider is not billed")
    if not structured_chat_path_allowed(selected.endpoint):
        raise InferenceConfigError("catalog endpoint is invalid")
    return {
        "target_id": target_id, "provider": selected.provider, "model": model,
        "backend_type": selected.backend_type, "enabled": True,
        "local": selected.local, "paid": bool(paid), "tier": tier,
        "capabilities": caps, "context_limit": context_limit,
        "max_output_tokens": max_output_tokens,
        "independence_group": independence_group,
        "endpoint": selected.endpoint, "api_key_env": selected.api_key_env,
        "timeout_seconds": timeout_seconds, "fallback_target": None,
        "pricing": None if pricing is None else dict(pricing),
        **({"billing": billing} if billing is not None else {}),
    }


def _catalog_endpoint(selected: ProviderPreset, requested: Any) -> str:
    if selected.name == GATEWAY_PROVIDER and requested == LUNA_20128_ENDPOINT:
        return LUNA_20128_ENDPOINT
    return selected.endpoint


def inference_policy(
    targets: Sequence[Mapping[str, Any]], role_routes: Mapping[str, Sequence[str]], *,
    required_capabilities: Sequence[str] = ("language", "structured_output"),
    privacy_mode: str = "deny_remote",
    independence_mode: str = "model",
    single_attempt: bool = False,
    generation: Mapping[str, Any] | None = None,
    observe_cost_only: bool = False,
) -> dict[str, Any]:
    """Build and validate an inference policy from catalog targets."""
    by_id = {str(item["target_id"]): dict(item) for item in targets}
    if len(by_id) != len(targets):
        raise InferenceConfigError("provider target ids must be unique")
    for item in by_id.values():
        selected = PROVIDERS.get(str(item.get("provider")))
        if (selected is None
                or item.get("endpoint") != _catalog_endpoint(selected, item.get("endpoint"))
                or item.get("api_key_env") != selected.api_key_env):
            raise InferenceConfigError("target was not produced by the closed provider catalog")
    remote = any(not item["local"] for item in by_id.values())
    paid = any(item["paid"] for item in by_id.values())
    if remote and privacy_mode == "deny_remote":
        raise InferenceConfigError("remote providers require an explicit remote privacy mode")
    policy = {
        "schema_version": SCHEMA_VERSION, "enabled": True,
        "allow_local": any(item["local"] for item in by_id.values()),
        "allow_remote": remote, "allow_paid": paid,
        "routing_mode": "deterministic",
        "targets": by_id,
        "role_routes": {
            role: {"targets": list(route), "required_capabilities": list(required_capabilities)}
            for role, route in role_routes.items()
        },
        "escalation": {"enabled": not single_attempt, "max_route_attempts": 1 if single_attempt else 2},
        "independence": {"jury_must_differ_from_producer_group": True, "mode": independence_mode},
        **({"generation": dict(generation)} if generation is not None else {}),
        **({"observe_cost_only": True} if observe_cost_only else {}),
    }
    ModelRegistry(policy, privacy_mode=privacy_mode)
    return policy


def credential_status(names: Sequence[str]) -> dict[str, str]:
    """Report whether each provider credential is set, never its value."""
    status: dict[str, str] = {}
    for name in names:
        selected = preset(name)
        if selected.api_key_env is None:
            status[name] = "not_required"
        else:
            status[name] = "present" if os.environ.get(selected.api_key_env) else "missing"
    return status


__all__ = [
    "PROVIDERS", "ProviderPreset", "credential_status", "inference_policy",
    "preset", "provider_target",
]


AMKL_WORKER_ROLES = WORKER_ROLES


def producer_roles(roles: Any) -> tuple[str, ...]:
    """The 15 fixed workers, plus the six extension workers when the selection names one (ADR-138)."""
    return (*WORKER_ROLES, *EXTENSION_ROLES) if any(role in roles for role in EXTENSION_ROLES) else WORKER_ROLES


AMKL_REVIEW_ROLES = {
    "juror-math": "M00", "juror-contrib": "S20", "juror-clarity": "S30", "meta-reviewer": "S10",
}


def _declared_free(pricing: Any) -> bool:
    keys = ("input_microunits_per_million", "output_microunits_per_million")
    return isinstance(pricing, Mapping) and all(type(pricing.get(key)) is int and not pricing[key] for key in keys) \
        and not pricing.get("cached_input_microunits_per_million", 0)


GENERATION_BUDGET_FIELDS = {
    "total_tokens", "per_cycle_tokens", "per_department_tokens", "per_role_tokens", "per_model_tokens",
    "max_wall_time_seconds",
}


def amkl_inference_policy(document: Mapping[str, Any], *, contract_sha256: str | None = None,
                          direct_start: bool = False) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compile an operator's AMKL selection into the existing M12 policy."""
    fields = {"version", "modality", "max_run_cost_microunits", "targets", "roles", "remote_context_roles"}
    if not isinstance(document, Mapping) or type(document.get("version")) is not int:
        raise InferenceConfigError("AMKL inference configuration fields are invalid")
    version = document["version"]
    direct = direct_start or version == 6 or (version == 1 and "max_run_cost_microunits" not in document)
    luna_20128 = version in (3, 4, 5, 6)
    luna_local = version in (4, 5, 6) or (direct and luna_20128)
    exploratory = version == 5
    control = LUNA_EXPLORATORY_CONTROL if exploratory or direct else LUNA_LOCAL_CONTROL
    modern = version in (2, 3, 4, 5, 6)
    if direct and "max_run_cost_microunits" not in document:
        fields.remove("max_run_cost_microunits")
    if modern:
        fields |= {"endpoint", "credential_env", "operational_limits", "quota"}
        if not direct or "gateway_policy" in document:
            fields.add("gateway_policy")
    if exploratory and (not direct or "operator_financial_declaration" in document):
        fields.add("operator_financial_declaration")
        declaration = document.get("operator_financial_declaration")
        if isinstance(declaration, Mapping) and hasattr(declaration.get("declared_at"), "isoformat"):
            # YAML reads an unquoted date as a date object; freeze its ISO text.
            document = {**document, "operator_financial_declaration": {
                **declaration, "declared_at": declaration["declared_at"].isoformat()}}
    if set(document) - {"generation", "generation_budget"} != fields or version not in (1, 2, 3, 4, 5, 6):
        raise InferenceConfigError("AMKL inference configuration fields are invalid")
    endpoint = LUNA_20128_ENDPOINT if luna_20128 else GATEWAY_ENDPOINT
    if modern and (document["endpoint"] != endpoint or document["credential_env"] != "OMNIROUTE_API_KEY"):
        raise InferenceConfigError("AMKL gateway endpoint or credential reference is not authorized")
    if luna_20128 and "generation" not in document:
        raise InferenceConfigError("OmniRoute 20128 requires the generation contract")
    raw_targets, roles = document["targets"], document["roles"]
    role_ids = {*producer_roles(roles if isinstance(roles, Mapping) else ()), *AMKL_REVIEW_ROLES}
    if (not isinstance(raw_targets, Mapping) or not 1 <= len(raw_targets) <= len(role_ids)
            or not isinstance(roles, Mapping) or set(roles) != role_ids
            or not all(isinstance(value, str) and value in raw_targets for value in roles.values())
            or set(roles.values()) != set(raw_targets)):
        raise InferenceConfigError("AMKL requires exactly one declared target per worker and evaluator")
    targets = {}
    allowed = {
        "provider", "model", "independence_group", "context_limit", "max_output_tokens", "timeout_seconds",
        "pricing", "local_digest", "upstream", "reported_upstream", "accept_unverified_structured_output",
        "schema_dialect", "data_policy", "valid_until",
    }
    if modern:
        allowed.add("billing")
    for target_id, raw in raw_targets.items():
        if (not isinstance(raw, Mapping) or set(raw) - allowed
                or not {"provider", "model", "independence_group", "context_limit", "max_output_tokens", "timeout_seconds"} <= set(raw)):
            raise InferenceConfigError("AMKL target fields are invalid")
        provider = preset(raw["provider"])
        if modern and (provider.name != GATEWAY_PROVIDER or (not direct and raw.get("billing") is None)):
            raise InferenceConfigError("AMKL gateway selection requires an OmniRoute billing regime on each target")
        model = raw["model"]
        if isinstance(model, str) and (
            provider.local and ("cloud" in model.casefold() or ":" not in model)
            or provider.name == "openrouter" and (":" in model or model.casefold() == "openrouter/auto")
        ):
            raise InferenceConfigError("AMKL requires an explicit model, without cloud aliases or dynamic routing")
        billing = raw.get("billing")
        if modern and direct:
            billing = {"regime": "monthly_subscription" if luna_20128 else "unknown", "currency": "USD"}
        elif exploratory and isinstance(billing, Mapping):
            billing = {**billing, "operator_declaration": document["operator_financial_declaration"]}
        target = provider_target(
            provider.name, target_id=target_id, model=model, independence_group=raw["independence_group"],
            context_limit=raw["context_limit"], max_output_tokens=raw["max_output_tokens"],
            timeout_seconds=raw["timeout_seconds"], paid=not provider.local and not _declared_free(raw.get("pricing")),
            pricing=raw.get("pricing"),
            accept_unverified_structured_output=raw.get("accept_unverified_structured_output", False),
            billing=billing, omniroute_20128=luna_20128,
        )
        if modern:
            target["endpoint"] = endpoint
            if not direct:
                target["gateway_policy"] = document["gateway_policy"]
        if luna_local:
            target["generation_control"] = control
        target["serving"] = {key: raw.get(key) for key in ("local_digest", "upstream", "reported_upstream")}
        for key in ("schema_dialect", "data_policy", "valid_until"):
            if key in raw:
                value = raw[key]
                target[key] = value.isoformat() if hasattr(value, "isoformat") else value
        targets[target_id] = target
    remote_roles = {role for role, target_id in roles.items() if not targets[target_id]["local"]}
    remote_scope = document["remote_context_roles"]
    if (not isinstance(remote_scope, list) or any(not isinstance(role, str) for role in remote_scope)
            or len(remote_scope) != len(remote_roles) or set(remote_scope) != remote_roles):
        raise InferenceConfigError("AMKL remote context permission must name exactly the remotely routed roles")
    modality = "local" if not remote_roles else "remote" if remote_roles == role_ids else "hybrid"
    limit = None if direct else document["max_run_cost_microunits"]
    if document["modality"] != modality or (not direct and not _valid_limit(
        limit, any(item["paid"] for item in targets.values()), modern, luna_local
    )):
        raise InferenceConfigError("AMKL modality or shared USD limit differs from the declared routes")
    privacy = "deny_remote" if modality == "local" else "scoped_remote"
    generation_config = None
    if "generation" in document:
        generation = document["generation"]
        if (not isinstance(generation, Mapping) or set(generation) != {
            "max_output_tokens", "max_input_tokens", "role_max_output_tokens",
        } or not isinstance(generation["role_max_output_tokens"], Mapping)
                or set(generation["role_max_output_tokens"]) - role_ids):
            raise InferenceConfigError("AMKL generation settings are invalid")
        generation_config = {
            **generation, "contract_sha256": contract_sha256,
            "role_max_output_tokens": {AMKL_REVIEW_ROLES.get(role, role): value
                                       for role, value in generation["role_max_output_tokens"].items()},
        }
    policy = inference_policy(
        list(targets.values()), {AMKL_REVIEW_ROLES.get(role, role): [target] for role, target in roles.items()},
        privacy_mode=privacy, independence_mode="independence_group",
        single_attempt=True, generation=generation_config, observe_cost_only=direct,
    )
    budget = document.get("generation_budget", {})
    if ("generation_budget" in document and (
        "generation" not in document or (modern and not luna_20128) or not isinstance(budget, Mapping)
        or set(budget) - GENERATION_BUDGET_FIELDS or (luna_20128 and "total_tokens" in budget)
        or any(type(value) is not int or not 0 < value <= 2**63 - 1 for value in budget.values())
    )):
        raise InferenceConfigError("AMKL generation budget overrides are invalid")
    registry = ModelRegistry(policy, privacy_mode=privacy)
    scope = {
        "modality": modality, "roles": dict(roles), "remote_context_roles": sorted(remote_roles),
        "privacy": privacy, "max_run_cost_microunits": limit, "currency": "USD",
    }
    if budget:
        scope["generation_budget"] = dict(budget)
    if modern:
        scope.update(operational_limits=document["operational_limits"], quota=document["quota"])
    if luna_20128:
        scope["gateway_endpoint"] = endpoint
    if luna_local:
        scope["generation_control"] = control
    validate_amkl_scope(registry, scope)
    return policy, scope


def _valid_limit(limit: Any, paid: bool, provisional: bool, luna_local: bool = False) -> bool:
    if luna_local:
        return paid and luna_run_cost_authorized(limit)
    if provisional and limit is None:
        return paid
    return type(limit) is int and 0 <= limit <= 2**63 - 1 and bool(limit) == paid


def _validate_gateway_scope(registry, scope, roles):
    operational = scope.get("operational_limits")
    luna_20128 = any(target.endpoint == LUNA_20128_ENDPOINT for target in registry.targets.values())
    if luna_20128 and (scope.get("gateway_endpoint") != LUNA_20128_ENDPOINT or registry.generation is None
                      or any(target.endpoint != LUNA_20128_ENDPOINT for target in registry.targets.values())):
        raise InferenceConfigError("OmniRoute 20128 scope differs from its frozen generation route")
    control = next(iter(registry.targets.values())).generation_control if registry.luna_local_generation else None
    if (scope.get("generation_control") != control
            or (not registry.luna_local_generation and "generation_control" in scope)):
        raise InferenceConfigError("Luna generation control differs from its frozen operating scope")
    if not luna_20128 and "gateway_endpoint" in scope:
        raise InferenceConfigError("unexpected endpoint on historical gateway scope")
    if not registry.context_only and (not isinstance(operational, Mapping) or set(operational) != {
        "max_calls", "max_tokens", "max_wall_seconds", "max_concurrency", "max_retries",
    } or any(type(value) is not int for value in operational.values())
            or not 1 <= operational["max_calls"] <= (66 if luna_20128 else 2**31 - 1)
            or not 1 <= operational["max_tokens"] <= (2**63 - 1 if luna_20128 else 120_000)
            or not 1 <= operational["max_wall_seconds"] <= (2**31 - 1 if luna_20128 else 3_600)
            or operational["max_concurrency"] != 1 or operational["max_retries"] != 0):
        raise InferenceConfigError("AMKL gateway operational limits are invalid")
    omniroute_direct = luna_20128 or all(target.model.startswith("chatgpt/") for target in registry.targets.values())
    observed_families = {} if omniroute_direct else {HYDROGEN: "family:gemini", SONNET: "family:claude"}
    quota = scope.get("quota")
    if (not isinstance(quota, Mapping) or quota != {
        "observed_families": observed_families,
        "absolute_limits": None, "shared_limit": None,
    }):
        raise InferenceConfigError("AMKL quota metadata must preserve the observed families and unknown account limits")
    first = next(iter(registry.targets.values()))
    for role, target_id in roles.items():
        target = registry.targets[target_id]
        expected = HYDROGEN if role not in AMKL_REVIEW_ROLES else SONNET
        expected_upstreams = omniroute_identities(target.model) if omniroute_direct else {"antigravity"}
        if ((not omniroute_direct and target.model != expected) or target.gateway_policy != first.gateway_policy
                or target.billing is None or target.serving is None
                or target.serving.reported_upstream not in expected_upstreams
                or (not registry.context_only and (
                    target.timeout_seconds > operational["max_wall_seconds"]
                    or target.max_output_tokens >= operational["max_tokens"]))):
            raise InferenceConfigError("AMKL gateway role, policy, or timeout differs from the authorized scope")


def validate_amkl_scope(registry: ModelRegistry, scope: Mapping[str, Any]) -> None:
    """Recheck the configuration frozen into the authorized attempt."""
    if not isinstance(scope, Mapping):
        raise InferenceConfigError("AMKL inference scope is invalid")
    if scope.get("context_only", False) is not registry.context_only:
        raise InferenceConfigError("AMKL context-only mode differs from its routing policy")
    roles = scope.get("roles")
    if (not isinstance(roles, Mapping) or set(roles) != {*producer_roles(roles), *AMKL_REVIEW_ROLES}
            or not all(isinstance(value, str) and value in registry.targets for value in roles.values())
            or set(roles.values()) != set(registry.targets)
            or {AMKL_REVIEW_ROLES.get(role, role): (value,) for role, value in roles.items()}
            != {role: route["targets"] for role, route in registry.role_routes.items()}):
        raise InferenceConfigError("AMKL inference scope differs from the role routes")
    if not registry.enabled or registry.escalation_enabled or registry.max_route_attempts != 1 or not registry.jury_independence:
        raise InferenceConfigError("AMKL requires enabled, independent routing with a single attempt")
    remote = sorted(role for role, value in roles.items() if not registry.targets[value].local)
    modality = "local" if not remote else "remote" if len(remote) == len(roles) else "hybrid"
    privacy = "scoped_remote" if remote else "deny_remote"
    limit = scope.get("max_run_cost_microunits")
    modern = any(target.billing is not None for target in registry.targets.values())
    limit_valid = (limit is None if registry.observe_cost_only else _valid_limit(
        limit, any(target.paid for target in registry.targets.values()), modern, registry.luna_local_generation,
    ))
    if (scope.get("modality") != modality or scope.get("remote_context_roles") != remote
            or scope.get("privacy") != privacy or registry.privacy_mode != privacy or scope.get("currency") != "USD"
            or not limit_valid):
        raise InferenceConfigError("AMKL inference modality, privacy or budget scope is invalid")
    providers = {target.provider for target in registry.targets.values()}
    if GATEWAY_PROVIDER in providers and len(providers) != 1:
        raise InferenceConfigError("AMKL gateway isolation permits only OmniRoute targets")
    if modern:
        _validate_gateway_scope(registry, scope, roles)
    for target in registry.targets.values():
        expected = preset(target.provider)
        expected_endpoint = _catalog_endpoint(expected, scope.get("gateway_endpoint"))
        if (not target.enabled or target.serving is None or target.fallback_target is not None
                or target.endpoint != expected_endpoint or target.api_key_env != expected.api_key_env
                or target.backend_type != expected.backend_type or target.local != expected.local
                or (target.paid if target.local else target.billing is None
                    and (target.pricing is None or target.paid == target.pricing.free))
                or "structured_output" not in target.capabilities):
            raise InferenceConfigError("AMKL target differs from the closed provider catalog")
        if not target.local and target.schema_dialect is None:
            raise InferenceConfigError("AMKL remote targets must declare their schema dialect")
        if not target.local and target.data_policy is None:
            raise InferenceConfigError("AMKL remote targets must declare their data policy")
        if target.billing is not None:
            if target.charge_cap is not None and (limit is None or target.charge_cap > limit):
                raise InferenceConfigError("gateway call ceiling exceeds the shared USD limit")
        elif target.paid and not registry.observe_cost_only and not 0 < target.reservation_cost(max(
            registry.output_limit(AMKL_REVIEW_ROLES.get(role, role), target)
            for role, target_id in roles.items() if target_id == target.target_id
        )) <= limit:
            raise InferenceConfigError("AMKL pricing must yield a positive call ceiling within the shared limit")

    def identities(selected_roles):
        keys = set()
        for role in selected_roles:
            target = registry.targets[roles[role]]
            keys.update({("name", target.model.casefold()), ("group", target.independence_group.casefold())})
            if target.serving.local_digest:
                keys.add(("digest", target.serving.local_digest))
        return keys

    if identities(producer_roles(roles)) & identities(AMKL_REVIEW_ROLES):
        raise InferenceConfigError("AMKL evaluator models and groups must differ from all producer models and groups")
