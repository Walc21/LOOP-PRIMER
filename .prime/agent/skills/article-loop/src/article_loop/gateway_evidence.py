"""Signed policy and transport evidence for the dedicated ADR-062 gateway."""

import base64
import binascii
import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
import re
import subprocess
import tempfile
import time


HYDROGEN = "agy/gemini-4-hydrogen-low"
SONNET = "agy/claude-sonnet-5-5-low"
GATEWAY_MODELS = (SONNET, HYDROGEN)
LUNA_LOCAL_CONTROL = "luna_local_acceptance"
LUNA_EXPLORATORY_CONTROL = "luna_exploratory_unattested"
LUNA_CONTROLS = (LUNA_LOCAL_CONTROL, LUNA_EXPLORATORY_CONTROL)


def operator_declaration_complete(value):
    """The operator states, without proof, that the account cannot add charges."""
    return (isinstance(value, dict) and set(value) == _DECLARATION_FIELDS
            and value["credit_balance_zero"] is True and value["additional_credits_enabled"] is False
            and value["usage_billing_enabled"] is False and isinstance(value["declared_at"], str))


_DECLARATION_FIELDS = {"credit_balance_zero", "additional_credits_enabled", "usage_billing_enabled", "declared_at"}
LUNA_MAX_RUN_COST_MICROUNITS = 10_000_000
LUNA_UPSTREAM = "https://chatgpt.com/backend-api/codex/responses"
LUNA_20128_ENDPOINT = "http://localhost:20128/v1/chat/completions"
_DECLARABLE_MODELS = frozenset((*GATEWAY_MODELS, SONNET[4:], HYDROGEN[4:]))
GATEWAY_UPSTREAM = "https://daily-cloudcode-pa.googleapis.com/v1internal:streamGenerateContent?alt=sse"
GATEWAY_ENDPOINT = "http://127.0.0.1:20128/v1/chat/completions"
GATEWAY_OUTPUT_LIMIT_FIELD = "request.generationConfig.maxOutputTokens"
POLICY_HEADER = "X-OmniRoute-AMKL-Policy"
RECEIPT_HEADER = "X-OmniRoute-AMKL-Signed-Receipt"
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_INSTANCE = re.compile(r"[A-Za-z0-9_-]{16,64}\Z")
_ED25519_DER = bytes.fromhex("302a300506032b6570032100")
_OMNIROUTE_MODEL = re.compile(
    r"[A-Za-z0-9][A-Za-z0-9_.-]{0,39}(?:/[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}){1,3}\Z")
NO_THINKING_PREFIX = "no-think/"
_LUNA_EFFORT = re.compile(r"-(?:none|minimal|low|medium|high|xhigh|max|ultra|persistent)\Z")
# "free" is a whole segment of routers such as `openrouter/free`, unlike the `:free` suffix.
_DYNAMIC_ALIASES = frozenset({"default", "latest", "adaptive", "kilo-auto", "free"})
# Prefixes that OmniRoute 3.8.55 lists as canonical but reports under another name (ADR-132).
_REPORTED_PROVIDERS = {"agy": "antigravity", "fb": "freebuff", "gld": "gitlab-duo"}


def omniroute_model_parts(model):
    """Split an explicit OmniRoute ID into its provider prefix and its native model.

    The native name may have several segments (`cfp/zai-org/glm-5.2`). `no-think/` is a
    gateway switch, not a provider: the prefix is the one that follows it (ADR-128).
    """
    explicit = model.removeprefix(NO_THINKING_PREFIX) if isinstance(model, str) else ""
    if not _OMNIROUTE_MODEL.fullmatch(explicit):
        raise ValueError("OmniRoute requires an explicit <provider>/<model> ID")
    segments = explicit.lower().split("/")
    if any(part.startswith("auto") or part in _DYNAMIC_ALIASES or omniroute_model_base(part) in _DYNAMIC_ALIASES
           for part in segments):
        raise ValueError("OmniRoute rejects dynamic model aliases")
    prefix, native = explicit.split("/", 1)
    return prefix, native


def omniroute_schema_in_prompt(model):
    """Whether this route refuses `response_format` with a JSON Schema (ADR-134).

    Antigravity turns the schema into a forced tool call, and its Claude models answer
    HTTP 400: `tool_choice: type "tool" and "any" are not supported for this model`.
    """
    _, native = omniroute_model_parts(model)
    return omniroute_reported_provider(model) == "antigravity" and "claude" in native.lower()


def omniroute_collapses_unions(model):
    """Whether this route rewrites each schema union to a single branch (ADR-136).

    OmniRoute 3.8.55 prepares `response_format` for the Gemini models of Antigravity by
    keeping one branch of every `anyOf`/`oneOf`: between objects, always the first.
    """
    _, native = omniroute_model_parts(model)
    return omniroute_reported_provider(model) == "antigravity" and "gemini" in native.lower()


def omniroute_reported_provider(model):
    """Provider name that `X-OmniRoute-Provider` carries for an explicit model ID (ADR-132)."""
    prefix, _ = omniroute_model_parts(model)
    return _REPORTED_PROVIDERS.get(prefix, prefix)


def omniroute_model_base(name):
    """Drop one effort suffix from a native model name."""
    return _LUNA_EFFORT.sub("", name)


def _group(model, native, provider=None):
    provider = (provider or omniroute_reported_provider(model)).lower()
    # Groups are identifiers and cannot contain "/".
    native = native.lower().replace("/", ":")
    group = native if provider == "chatgpt" else f"{provider}:{native}"
    return "no-think:" + group if model.startswith(NO_THINKING_PREFIX) else group


def luna_model_group(model):
    """Identify an explicit OmniRoute model as its normalized independence group.

    Distinct effort variants (e.g. `chatgpt/gpt-6.1-terra` vs `chatgpt/gpt-6.1-terra-low`)
    and non-`chatgpt/` providers remain distinct, while exact same-model overlap,
    including through two prefixes of one provider, and dynamic aliases stay rejected.
    """
    return _group(model, omniroute_model_parts(model)[1])


def omniroute_identities(model):
    """Map each acceptable `reported_upstream` of a frozen route to its independence groups.

    The effort-stripped group keeps historical v2 profiles readable. Plans frozen before
    ADR-132 expect the raw prefix: they still load for audit, and a reply that names the
    real provider still fails their identity check.
    """
    prefix, native = omniroute_model_parts(model)
    names = (native, omniroute_model_base(native.lower()))
    return {provider: frozenset(_group(model, name, provider) for name in names)
            for provider in (prefix, omniroute_reported_provider(model))}


def omniroute_served_models(model):
    """Exact native served model identifiers accepted for an OmniRoute model ID."""
    _, native = omniroute_model_parts(model)
    base = omniroute_model_base(native)
    return frozenset({native, base}) if base else frozenset({native})


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _unique(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("duplicate evidence field")
    return value


def _object(raw):
    try:
        value = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, UnicodeError, RecursionError, TypeError) as error:
        raise ValueError("malformed gateway evidence") from error
    if not isinstance(value, dict):
        raise ValueError("gateway evidence must be a JSON object")
    return value


def _decode(value, limit):
    if not isinstance(value, str) or not 0 < len(value) <= limit or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("invalid gateway evidence encoding")
    try:
        return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
    except binascii.Error as error:
        raise ValueError("invalid gateway evidence encoding") from error


def policy_pin(value):
    """Validate public trust anchors without substituting defaults for missing evidence."""
    if not isinstance(value, Mapping) or set(value) != {"instance", "sha256", "public_key"}:
        raise ValueError("invalid gateway policy pin")
    if any(value[key] is not None and (not isinstance(value[key], str) or not pattern.fullmatch(value[key]))
           for key, pattern in (("instance", _INSTANCE), ("sha256", _HEX))):
        raise ValueError("invalid gateway policy identity or hash")
    if value["public_key"] is not None and len(_decode(value["public_key"], 43)) != 32:
        raise ValueError("invalid Ed25519 public key")
    if any(item is None for item in value.values()) and any(item is not None for item in value.values()):
        raise ValueError("partial gateway policy pin")
    return dict(value)


def _verified(evidence, pin):
    if (not isinstance(evidence, Mapping) or set(evidence) != {"payload", "signature"}
            or pin is None or pin["public_key"] is None):
        raise ValueError("gateway signature or trust anchor missing")
    raw = _decode(evidence["payload"], 8192)
    signature = _decode(evidence["signature"], 86)
    if len(signature) != 64:
        raise ValueError("invalid gateway signature")
    # OpenSSL 3 Ed25519 is one-shot. Only public verification data reaches disk.
    with tempfile.TemporaryDirectory(prefix="amkl-signature-") as directory:
        root = Path(directory)
        (root / "public.der").write_bytes(_ED25519_DER + _decode(pin["public_key"], 43))
        (root / "signed").write_bytes(raw)
        (root / "signature").write_bytes(signature)
        try:
            result = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                 "-inkey", "public.der", "-rawin", "-in", "signed", "-sigfile", "signature"],
                cwd=root, env={"PATH": "/usr/bin:/bin"}, timeout=2,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError("gateway signature verifier unavailable") from error
    if result.returncode:
        raise ValueError("gateway signature verification failed")
    return _object(raw)


def luna_run_cost_authorized(value):
    return type(value) is int and 0 <= value <= LUNA_MAX_RUN_COST_MICROUNITS


def _luna_charge_ceiling(billing):
    if not isinstance(billing, dict):
        return None
    fields = {"regime", "additional_credits", "usage_billing", "incremental_cost_ceiling_microunits"}
    cap = billing.get("incremental_cost_ceiling_microunits")
    if not luna_run_cost_authorized(cap):
        return None
    if (set(billing) == fields and billing["regime"] == "base_subscription_only"
            and billing["additional_credits"] is False and billing["usage_billing"] is False and cap == 0):
        return 0
    if (set(billing) == fields | {"currency", "enforcement"}
            and billing["regime"] == "monthly_subscription" and billing["currency"] == "USD"
            and billing["enforcement"] == "hard_per_call"
            and type(billing["additional_credits"]) is bool and type(billing["usage_billing"]) is bool):
        return cap
    return None


def verify_policy(raw, pin, challenge, *, require_output_limit=False, luna_local=False,
                  luna_models=()):
    if not 0 < len(raw) <= 12288:
        raise ValueError("missing or oversized gateway policy proof")
    proof = _verified(_object(raw), pin)
    if (set(proof) != {"kind", "challenge", "policy", "issued_at_ms"}
            or proof["kind"] != "amkl-policy" or proof["challenge"] != challenge):
        raise ValueError("gateway challenge mismatch")
    issued_at = proof["issued_at_ms"]
    now_ms = time.time_ns() // 1_000_000
    if type(issued_at) is not int or not 0 <= now_ms - issued_at <= 10_000:
        raise ValueError("gateway challenge proof expired or issued in the future")
    manifest = _decode(proof["policy"], 4096)
    policy = _object(manifest)
    version = policy.get("version")
    allowed = (3,) if luna_local else (2,) if require_output_limit else (1, 2)
    if type(version) is not int or version not in allowed:
        raise ValueError("gateway policy does not attest the required generation contract")
    expected = {
        "version": version, "instance": pin["instance"], "endpoint": GATEWAY_ENDPOINT,
        "models": list(GATEWAY_MODELS), "upstream": GATEWAY_UPSTREAM,
        "provider": "antigravity", "fallback": False, "substitution": False,
        "retries": 0, "upstream_proxy": False, "upstream_identity": "response.modelVersion",
        "idempotency": "required",
    }
    if version == 2:
        expected["output_token_limit"] = GATEWAY_OUTPUT_LIMIT_FIELD
    if luna_local:
        models = policy.get("models")
        if (not luna_models or not isinstance(models, list) or len(models) != len(luna_models)
                or any(not isinstance(model, str) for model in models)
                or set(models) != set(luna_models)):
            raise ValueError("signed Luna model set differs from the frozen routes")
        expected.update(endpoint=LUNA_20128_ENDPOINT, models=models,
                        upstream=LUNA_UPSTREAM, provider="chatgpt", upstream_identity="response.model",
                        output_token_limit=None, usage_source="upstream_reported_only")
    billing = policy.pop("billing", None) if luna_local else None
    # Route evidence is independently useful even if the account guard is missing.
    build = policy.pop("build_sha256", None)
    if (policy != expected or type(policy["version"]) is not int or type(policy["retries"]) is not int
            or policy["fallback"] is not False or policy["substitution"] is not False
            or policy["upstream_proxy"] is not False
            or not isinstance(build, str) or not _HEX.fullmatch(build) or digest(manifest) != pin["sha256"]):
        raise ValueError("effective gateway policy differs from the authorization")
    return {**policy, "build_sha256": build, "sha256": pin["sha256"],
            **({"verified_call_cost_ceiling_microunits": _luna_charge_ceiling(billing)} if luna_local else {})}


def signed_receipt(header):
    return _object(_decode(header, 12288))


def verify_receipt(evidence, pin, *, model, request_key, request_body=None,
                   response_body=None, http_status=None, accepted=None, output_limit=None,
                   require_wire_limit=False, luna_local=False):
    record = _verified(evidence, pin)
    required = {
        "kind", "version", "instance", "policy_sha256", "upstream_destination",
        "request_body_sha256", "request_key_sha256", "requested_model",
        "transport_model", "upstream_model", "upstream_model_declarations",
        "served_model", "provider", "upstream_http_status", "gateway_http_status",
        "upstream_body_sha256", "normalized_body_sha256", "verification", "reason",
    }
    version = record.get("version")
    allowed = (4,) if luna_local else (3,) if require_wire_limit else (2, 3)
    if type(version) is not int or version not in allowed:
        raise ValueError("gateway receipt does not attest the required generation contract")
    if version == 3:
        required.update({"output_token_limit", "upstream_request_sha256"})
        wire_limit, wire_digest = record.get("output_token_limit"), record.get("upstream_request_sha256")
        if (type(wire_limit) is not int or not 1 <= wire_limit <= 2**53 - 1
                or (output_limit is not None and wire_limit != output_limit)
                or not isinstance(wire_digest, str) or not _HEX.fullmatch(wire_digest)):
            raise ValueError("gateway receipt wire evidence differs from the output limit")
    if luna_local:
        required.update({"output_token_limit", "upstream_request_sha256", "incremental_cost_microunits"})
        cost = record.get("incremental_cost_microunits")
        wire_digest = record.get("upstream_request_sha256")
        if (record.get("output_token_limit") is not None
                or not isinstance(wire_digest, str) or not _HEX.fullmatch(wire_digest)
                or type(cost) is not int or not 0 <= cost <= 2**63 - 1):
            raise ValueError("signed Luna output or charge evidence is invalid")
    expected_provider, native = (omniroute_model_parts(model) if luna_local
                                 else ("antigravity", model.removeprefix("agy/")))
    declarable = (model, native) if luna_local else _DECLARABLE_MODELS
    status = record.get("gateway_http_status")
    success = type(status) is int and 200 <= status < 300
    if (set(record) != required or record["kind"] != "amkl-receipt"
            or record["instance"] != pin["instance"] or record["policy_sha256"] != pin["sha256"]
            or record["upstream_destination"] != (LUNA_UPSTREAM if luna_local else GATEWAY_UPSTREAM)
            or record["request_key_sha256"] != digest(request_key.encode("ascii"))
            or (not luna_local and model not in GATEWAY_MODELS) or record["requested_model"] != model
            or record["transport_model"] != native or record["provider"] != expected_provider
            or type(status) is not int or not 200 <= status <= 599
            or (http_status is not None and status != http_status)
            or (accepted is not None and success != accepted)
            or record["verification"] != ("accepted" if success else "rejected")):
        raise ValueError("signed gateway receipt differs from the request or policy")
    for field in ("request_body_sha256", "normalized_body_sha256", "upstream_body_sha256"):
        value = record[field]
        if value is None and field == "upstream_body_sha256" and not success:
            continue
        if not isinstance(value, str) or not _HEX.fullmatch(value):
            raise ValueError("signed gateway receipt has an invalid body hash")
    declarations = record["upstream_model_declarations"]
    if (not isinstance(declarations, list) or len(declarations) > len(declarable)
            or any(not isinstance(item, str) or item not in declarable for item in declarations)
            or (record["upstream_model"] not in declarations and record["upstream_model"] is not None)):
        raise ValueError("invalid upstream identity declarations")
    upstream_status = record["upstream_http_status"]
    if upstream_status is not None and (type(upstream_status) is not int or not 200 <= upstream_status <= 599):
        raise ValueError("invalid upstream HTTP status")
    if success:
        if (record["served_model"] != native or record["reason"] is not None
                or upstream_status is None or not 200 <= upstream_status < 300 or not declarations
                or any(item not in (native, model) for item in declarations)
                or record["upstream_model"] not in declarations):
            raise ValueError("signed gateway receipt does not prove the declared model")
    elif (record["served_model"] is not None or not isinstance(record["reason"], str)
          or not re.fullmatch(r"amkl_[a-z_]{1,100}", record["reason"])):
        raise ValueError("invalid signed rejection")
    for body, field in ((request_body, "request_body_sha256"), (response_body, "normalized_body_sha256")):
        if body is not None and record[field] != digest(body):
            raise ValueError("signed gateway receipt body hash mismatch")
    return record
