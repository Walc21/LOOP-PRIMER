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
    _MODEL_ID,
)
from .inference_backends import structured_chat_path_allowed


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
) -> dict[str, Any]:
    """Return one registry target declaration for a catalog provider."""
    selected = preset(name)
    if not isinstance(model, str) or len(model) > 128 or _MODEL_ID.fullmatch(model) is None:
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
    if paid and pricing is None:
        raise InferenceConfigError("a paid provider target requires explicit pricing")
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
    }


def inference_policy(
    targets: Sequence[Mapping[str, Any]], role_routes: Mapping[str, Sequence[str]], *,
    required_capabilities: Sequence[str] = ("language", "structured_output"),
    privacy_mode: str = "deny_remote",
    independence_mode: str = "model",
) -> dict[str, Any]:
    """Build and validate an inference policy from catalog targets."""
    by_id = {str(item["target_id"]): dict(item) for item in targets}
    if len(by_id) != len(targets):
        raise InferenceConfigError("provider target ids must be unique")
    for item in by_id.values():
        selected = PROVIDERS.get(str(item.get("provider")))
        if selected is None or item.get("endpoint") != selected.endpoint \
                or item.get("api_key_env") != selected.api_key_env:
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
        "escalation": {"enabled": True, "max_route_attempts": 2},
        "independence": {"jury_must_differ_from_producer_group": True, "mode": independence_mode},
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
