"""Scoped OpenRouter Luna admission and projections that M13 can verify offline."""

from decimal import Decimal, InvalidOperation
import re
from typing import Mapping


OPENROUTER_API = "https://openrouter.ai/api/v1"
OPENROUTER_CHAT = OPENROUTER_API + "/chat/completions"
OPENROUTER_PRODUCER = "openai/gpt-6-luna"
OPENROUTER_REVIEWER = "openai/gpt-5.6-luna"
OPENROUTER_MODELS = frozenset({OPENROUTER_PRODUCER, OPENROUTER_REVIEWER})
SNAPSHOTS = {
    OPENROUTER_PRODUCER: "openai/gpt-6-luna-20260922",
    OPENROUTER_REVIEWER: "openai/gpt-5.6-luna-20260709",
}
_GENERATION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}\Z")


def valid_target(target):
    return (
        target.provider == "openrouter" and target.model in OPENROUTER_MODELS
        and target.enabled and not target.local and target.paid
        and target.endpoint == OPENROUTER_CHAT and target.api_key_env == "OPENROUTER_API_KEY"
        and target.backend_type == "remote_openai_compatible"
        and target.fallback_target is None and target.serving is not None
        and target.serving.upstream == "openai" and target.serving.reported_upstream == "OpenAI"
        and target.independence_group == target.model.removeprefix("openai/")
        and target.pricing is not None and target.pricing.currency == "USD" and not target.pricing.free
        and target.schema_dialect == "json_schema_subset_v1" and target.data_policy == "deny"
        and "structured_output" in target.capabilities
    )


def reasoning_configuration(target):
    return {"effort": "low", "exclude": True} if target.model == OPENROUTER_REVIEWER else {"exclude": True}


def _usd_units(value, multiplier, rounding):
    if type(value) not in (str, int, Decimal) or len(str(value)) > 64:
        raise ValueError("invalid price")
    try:
        amount = Decimal(value)
        if not amount.is_finite() or not 0 <= amount <= 10**9:
            raise ValueError("invalid price")
        units = (amount * multiplier).to_integral_value(rounding=rounding)
    except InvalidOperation as exc:
        raise ValueError("invalid price") from exc
    if units > 2**63 - 1:
        raise ValueError("invalid price")
    return int(units)


def catalog_capacity(document, target):
    data = document["data"]
    if data["id"] != target.model:
        raise ValueError("model catalog identity differs")
    endpoints = [entry for entry in data["endpoints"] if entry["tag"] == target.serving.upstream]
    if len(endpoints) != 1:
        raise ValueError("standard endpoint is not unique")
    entry = endpoints[0]
    parameters = entry["supported_parameters"]
    if (entry["name"] != f"OpenAI | {SNAPSHOTS[target.model]}"
            or entry["provider_name"] != target.serving.reported_upstream
            or entry["model_id"] != target.model or type(entry["status"]) is not int or entry["status"] != 0
            or entry["service_tier"] not in (None, "default")
            or not isinstance(parameters, list)
            or not {"max_tokens", "response_format", "structured_outputs", "reasoning"} <= set(parameters)):
        raise ValueError("pinned endpoint or its parameters could not be verified")
    prices = entry["pricing"]
    tiers = [prices, *(item for item in prices.get("overrides", [])
                       if type(item["min_prompt_tokens"]) is not int or item["min_prompt_tokens"] <= target.context_limit)]
    input_units = max(_usd_units(tier[field], 10**12, "ROUND_CEILING")
                      for tier in tiers for field in ("prompt", "input_cache_write"))
    output_units = max(_usd_units(tier["completion"], 10**12, "ROUND_CEILING") for tier in tiers)
    cache_units = max(_usd_units(tier["input_cache_read"], 10**12, "ROUND_CEILING") for tier in tiers)
    if any(_usd_units(tier.get("request", "0"), 10**6, "ROUND_CEILING") > 0 for tier in tiers):
        raise ValueError("request fee is outside the token budget")
    return {
        "model_context_tokens": entry["context_length"],
        "model_input_tokens": entry["max_prompt_tokens"],
        "model_output_tokens": entry["max_completion_tokens"],
        "input_price": input_units,
        "output_price": output_units,
        "cached_input_price": cache_units,
    }


def key_capacity(document):
    data = document["data"]
    if data["limit_reset"] is not None or data["include_byok_in_limit"] is not True:
        raise ValueError("key must have a non-resetting cap that covers BYOK")
    limit = _usd_units(data["limit"], 10**6, "ROUND_CEILING")
    remaining = _usd_units(data["limit_remaining"], 10**6, "ROUND_FLOOR")
    if not 0 < remaining <= limit:
        raise ValueError("key allowance exhausted or inconsistent")
    return {"key_limit_microunits": limit, "key_remaining_microunits": remaining}


def supports(evidence, target, *, input_tokens, output_tokens, run_cost, required_cost):
    fields = ("model_context_tokens", "model_input_tokens", "model_output_tokens",
              "input_price", "output_price", "cached_input_price",
              "key_limit_microunits", "key_remaining_microunits")
    return (
        isinstance(evidence, Mapping) and valid_target(target)
        and all(type(evidence.get(field)) is int and 0 <= evidence[field] <= 2**63 - 1 for field in fields)
        and evidence["model_context_tokens"] >= target.context_limit
        and evidence["model_input_tokens"] >= input_tokens
        and evidence["model_output_tokens"] >= output_tokens
        and 0 < evidence["input_price"] <= target.pricing.input_microunits_per_million
        and 0 < evidence["output_price"] <= target.pricing.output_microunits_per_million
        and evidence["cached_input_price"] <= target.pricing.cached_input_microunits_per_million
        and type(run_cost) is int
        and 0 < required_cost <= evidence["key_remaining_microunits"] <= evidence["key_limit_microunits"] <= run_cost
    )


def observed_routing(envelope, target):
    info = envelope["openrouter_metadata"]
    endpoints = info["endpoints"]
    rows = endpoints["available"]
    if (type(info["attempt"]) is not int or info["attempt"] != 1
            or info["is_byok"] is not False or info["requested"] != target.model
            or type(endpoints["total"]) is not int or endpoints["total"] != 1
            or not isinstance(rows, list) or len(rows) != 1 or rows[0]["selected"] is not True
            or rows[0]["model"] not in (target.model, SNAPSHOTS[target.model])
            or rows[0]["provider"] != target.serving.reported_upstream
            or envelope.get("service_tier") not in (None, "default")):
        raise ValueError("provider reported a different endpoint, tier, or attempt")
    identity = envelope["id"]
    if not isinstance(identity, str) or not _GENERATION_ID.fullmatch(identity):
        raise ValueError("generation id is invalid")
    return {"generation_id": identity, "selected_model": rows[0]["model"],
            "reported_provider": rows[0]["provider"], "reported_attempt": 1}
