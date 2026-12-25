"""Execution-only inference backend adapters for M12.5."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import http.client
from ipaddress import ip_address
from decimal import Decimal
import json
import math
import os
import socket
import time
from pathlib import Path
import re
import secrets
from typing import Any, Mapping
import urllib.error
import urllib.request
from urllib.parse import urlsplit, urlunsplit

from .gateway_isolation import gateway_network_isolated
from .gateway_evidence import (
    HYDROGEN, LUNA_20128_ENDPOINT, POLICY_HEADER, RECEIPT_HEADER, SONNET, luna_model_group,
    luna_run_cost_authorized, omniroute_collapses_unions, operator_declaration_complete, signed_receipt,
    verify_policy, verify_receipt,
)
from .inference import (
    DENSE_BYTES_PER_TOKEN, GENERATION_INPUT_OVERHEAD, _NESTED_MODEL_ID, _UPSTREAM, GATEWAY_ENDPOINT, GATEWAY_PROVIDER,
    InferenceBackendError,
    InferenceConfigError,
    InferenceIntegrityError,
    InferenceOutputError,
    InferenceRequest,
    InferenceResult,
    InferenceTarget, canonical_bytes,
    _safe_endpoint,
    _unique_keys,
    credential_usable, generation_parameter,
    luna_local_evidence, prompt_messages, schema_in_prompt, transport_schema,
    sha256,
)
from .omniroute_catalog import classify, context_limits
from .raw_response import capture_active, read_response


OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA = "openai_chat_completions_json_schema"
STRUCTURED_OUTPUT_DIALECTS = frozenset({OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA})
_SCHEMA_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,63}\Z")
# HTTPS providers may mount the OpenAI-compatible API under a fixed prefix
# (for example ``/api/v1/chat/completions``); loopback stays exact.
_REMOTE_CHAT_PATH = re.compile(r"(/[A-Za-z0-9_-]{1,32}){0,3}/v1/chat/completions\Z")
_DECIMAL_COST = re.compile(r"(0|[1-9][0-9]{0,17})(\.[0-9]{1,18})?\Z")


def structured_chat_path_allowed(endpoint: str) -> bool:
    """Return whether ``endpoint`` names an allowed chat-completions path."""
    try:
        parsed = urlsplit(endpoint)
    except (TypeError, ValueError):
        return False
    if parsed.query or parsed.fragment:
        return False
    if parsed.path == "/v1/chat/completions":
        return True
    return parsed.scheme == "https" and _REMOTE_CHAT_PATH.fullmatch(parsed.path) is not None


def _http_failure_detail(code: int) -> str:
    if code == 429:
        return "http_429_rate_limited"
    if code in {401, 403}:
        return f"http_{code}_auth_rejected"
    if code == 408:
        return "http_408_timeout"
    if 500 <= code <= 599:
        return f"http_{code}_provider_error"
    return f"http_{code}" if 100 <= code <= 999 else "http_invalid_status"


# OmniRoute relays a provider failure as `[503]: ...` or `[provider/model] [404]: ...`; its own
# errors, such as a refused gateway key, carry no marker (ADR-128).
_RELAYED_ERROR = re.compile(r"(?:\[[^\]\s]{1,200}\] )?\[(\d{3})\]: ")
_PROVIDER_SETUP = re.compile(r"not[ _]configured|unconfigured|not installed|\bneeds\b|\brequires\b", re.IGNORECASE)


def _luna_provider_unavailable(status: int, error: Any) -> bool:
    """The provider behind the gateway lacks a login or setup, so none of its models can answer."""
    message = error.get("message") if isinstance(error, dict) else None
    if not isinstance(message, str) or not _RELAYED_ERROR.match(message):
        return False
    return status in {401, 403} or (
        status == 503 and _PROVIDER_SETUP.search(f"{error.get('code')} {message}") is not None)


def _luna_rejected_model(error: Any) -> bool:
    if isinstance(error, dict):
        code = error.get("code")
        if error.get("param") == "model" or isinstance(code, str) and code.casefold() in {
            "model_not_found", "model_not_supported", "unsupported_model", "invalid_model",
            "model_unavailable", "model_access_denied",
        }:
            return True
        error = error.get("message")
    return isinstance(error, str) and bool(re.match(
        r"(?:invalid model|unknown model|(?:\w+ )?model not found|unsupported model|"
        r"model ['\"`]?[\w./:-]+['\"`]? (?:not found|is not supported|is unavailable))\b",
        _RELAYED_ERROR.sub("", error, count=1), re.IGNORECASE,
    ))


_STRUCTURED_OUTPUT = re.compile(r"\btool_choice\b|response_?format|json_?schema|response_?schema|structured output",
                                re.IGNORECASE)


def _luna_refused_structured_output(status: int, error: Any) -> bool:
    """The model exists but refuses the JSON Schema sent with the request (ADR-134)."""
    message = error.get("message") if isinstance(error, dict) else error
    return status in {400, 422} and isinstance(message, str) and _STRUCTURED_OUTPUT.search(message) is not None


def _luna_error_detail(error: Any) -> str | None:
    if _luna_rejected_model(error):
        return "gateway_model_rejected"
    if isinstance(error, dict):
        code = error.get("code") or error.get("type")
        if isinstance(code, str) and code.casefold() in {
            "invalid_api_key", "invalid_token", "authentication_error", "unauthorized",
        }:
            return "credential_rejected"
    return None


def _luna_http_detail(status: int, raw: bytes) -> str:
    if status in {400, 401, 403, 404, 422, 503} and len(raw) <= 8192:
        try:
            envelope = json.loads(raw, object_pairs_hook=_unique_keys)
        except (ValueError, InferenceOutputError, RecursionError):
            pass
        else:
            error = envelope.get("error") if isinstance(envelope, dict) else None
            if _luna_rejected_model(error):
                return "gateway_model_rejected"
            if _luna_provider_unavailable(status, error):
                return "gateway_provider_unavailable"
            if _luna_refused_structured_output(status, error):
                return "gateway_structured_output_refused"
            if status not in {401, 503} and (detail := _luna_error_detail(error)):
                return detail
    return _http_failure_detail(status)


def _provider_cost(value: Any) -> str | None:
    """Normalize a provider-reported cost number to a bounded decimal string."""
    if type(value) is int and 0 <= value < 10**18:
        return str(value)
    if isinstance(value, Decimal) and value.is_finite() and 0 <= value < 10**18:
        if value == 0:
            return "0"
        if value.as_tuple().exponent < -18:
            return None
        text = format(value, "f")
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text if _DECIMAL_COST.fullmatch(text) else None
    return None


# ADR-062: ask the gateway not to answer from cache, inject memory or rewrite the prompt.
_GATEWAY_REQUEST_HEADERS = {
    "X-OmniRoute-No-Cache": "true", "x-omniroute-no-memory": "true", "x-omniroute-compression": "off",
}


def _gateway_identity(headers: Any) -> tuple[str | None, str | None]:
    """Served model and provider from the gateway, refusing any substituted answer.

    The gateway offers no request switch against fallback, so it is detected here.
    """
    values = {str(key).lower(): str(value).strip().lower() for key, value in dict(headers).items()}

    def used(name: str) -> bool:
        return values.get("x-omniroute-" + name, "") not in ("", "0", "false", "none")

    compression = values.get("x-omniroute-compression", "off").split(";")[0].strip()
    if (values.get("x-omniroute-cache") == "hit" or values.get("x-omniroute-cache-hit") == "true"
            or used("emergency-fallback") or used("fallback-attempts") or used("account-fallbacks")
            or values.get("x-routing-fallback") or values.get("x-routing-fallback-reason")
            or compression != "off"):
        raise InferenceBackendError(
            "BACKEND_FAILURE", "gateway answered through cache, fallback or compression", sent=True,
            detail="gateway_substitution",
        )
    original = {str(key).lower(): str(value).strip() for key, value in dict(headers).items()}
    return original.get("x-omniroute-model"), original.get("x-omniroute-provider")


def _http_json_bytes(value: Any) -> bytes:
    """Return the canonical UTF-8 JSON representation used on the wire."""
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")


@dataclass(frozen=True)
class StructuredHTTPBody:
    """One deterministic structured-output body and its measurable parts."""

    dialect: str
    endpoint: str
    schema_name: str
    body_bytes: bytes
    prompt_bytes: bytes
    messages_bytes: bytes
    schema_bytes: bytes
    response_format_bytes: bytes
    response_format_envelope_bytes: int
    request_envelope_bytes: int

    def manifest(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0.0",
            "dialect": self.dialect,
            "method": "POST",
            "endpoint": self.endpoint,
            "content_type": "application/json",
            "schema_name": self.schema_name,
            "prompt_bytes": len(self.prompt_bytes),
            "prompt_sha256": sha256(self.prompt_bytes),
            "messages_bytes": len(self.messages_bytes),
            "messages_sha256": sha256(self.messages_bytes),
            "structured_schema_bytes": len(self.schema_bytes),
            "structured_schema_sha256": sha256(self.schema_bytes),
            "response_format_bytes": len(self.response_format_bytes),
            "response_format_sha256": sha256(self.response_format_bytes),
            "response_format_envelope_bytes": self.response_format_envelope_bytes,
            "request_envelope_bytes": self.request_envelope_bytes,
            "request_body_bytes": len(self.body_bytes),
            "request_body_sha256": sha256(self.body_bytes),
        }


@dataclass(frozen=True)
class NativeOllamaHTTPBody:
    """Model-specific local request for Ollama's native structured chat API."""

    endpoint: str
    body_bytes: bytes
    prompt_bytes: bytes
    schema_bytes: bytes


def build_ollama_native_structured_request(
    *, endpoint: str, model: str, prompt: str, max_output_tokens: int,
    target_max_output_tokens: int, schema: Mapping[str, Any], context_limit: int | None = None,
) -> NativeOllamaHTTPBody:
    """Build one fixed-loopback Ollama `/api/chat` request with thinking off."""
    try:
        parsed = urlsplit(endpoint)
    except (TypeError, ValueError) as error:
        raise InferenceIntegrityError("Ollama endpoint is invalid") from error
    if (parsed.scheme != "http" or (parsed.hostname or "").lower() not in {"127.0.0.1", "localhost"}
            or parsed.port != 11434 or parsed.username is not None or parsed.password is not None
            or parsed.path != "/v1/chat/completions" or parsed.query or parsed.fragment):
        raise InferenceIntegrityError("native Ollama recovery is bound to the configured loopback service")
    if not isinstance(model, str) or not model or "\x00" in model:
        raise InferenceIntegrityError("Ollama model is invalid")
    if not isinstance(prompt, str) or not prompt or "\x00" in prompt:
        raise InferenceIntegrityError("Ollama prompt is invalid")
    if (type(max_output_tokens) is not int or max_output_tokens < 1
            or type(target_max_output_tokens) is not int
            or max_output_tokens > target_max_output_tokens):
        raise InferenceIntegrityError("Ollama output token ceiling is invalid")
    if not isinstance(schema, Mapping):
        raise InferenceIntegrityError("Ollama output schema is invalid")
    native_endpoint = urlunsplit((parsed.scheme, parsed.netloc, "/api/chat", "", ""))
    messages = [{"role": "user", "content": prompt}]
    schema_bytes = _http_json_bytes(schema)
    body = {
        "model": model,
        "messages": messages,
        "format": dict(schema),
        "think": False,
        "stream": False,
        "options": {"num_predict": max_output_tokens, "temperature": 0},
    }
    if context_limit is not None:
        if type(context_limit) is not int or context_limit <= max_output_tokens:
            raise InferenceIntegrityError("Ollama context window is invalid")
        body["options"]["num_ctx"] = context_limit
    return NativeOllamaHTTPBody(
        native_endpoint, _http_json_bytes(body), prompt.encode("utf-8"), schema_bytes,
    )


def build_openai_structured_request(
    *, dialect: str, endpoint: str, model: str, prompt: str,
    max_output_tokens: int, target_max_output_tokens: int,
    schema_name: str, schema: Mapping[str, Any],
    reasoning_effort: str | None = None,
    openrouter_upstream: str | None = None,
    data_collection: str = "deny",
    luna_local: bool = False, system_prompt: str | None = None,
) -> StructuredHTTPBody:
    """Purely build the exact OpenAI-compatible JSON Schema request body."""
    if dialect != OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA:
        raise InferenceIntegrityError("structured output dialect is unsupported")
    try:
        parsed = urlsplit(endpoint)
    except (TypeError, ValueError) as error:
        raise InferenceIntegrityError("structured output endpoint is invalid") from error
    if not structured_chat_path_allowed(endpoint):
        raise InferenceIntegrityError(
            "OpenAI-compatible JSON Schema requires exact /v1/chat/completions endpoint",
        )
    if not isinstance(model, str) or not model or "\x00" in model:
        raise InferenceIntegrityError("structured output model is invalid")
    if not isinstance(prompt, str) or not prompt or "\x00" in prompt:
        raise InferenceIntegrityError("structured output prompt is invalid")
    if (
        type(max_output_tokens) is not int or max_output_tokens < 1
        or type(target_max_output_tokens) is not int
        or max_output_tokens > target_max_output_tokens
    ):
        raise InferenceIntegrityError("structured output token ceiling is invalid")
    if not isinstance(schema_name, str) or _SCHEMA_NAME.fullmatch(schema_name) is None:
        raise InferenceIntegrityError("structured output schema name is invalid")
    if not isinstance(schema, Mapping):
        raise InferenceIntegrityError("structured output schema is invalid")
    if reasoning_effort is not None and (
        not isinstance(reasoning_effort, str) or reasoning_effort != "none"
    ):
        raise InferenceIntegrityError("structured output reasoning effort is unsupported")

    if luna_local:
        try:
            luna_model_group(model)
        except ValueError as error:
            raise InferenceIntegrityError(str(error)) from error
        if endpoint != LUNA_20128_ENDPOINT or openrouter_upstream is not None or reasoning_effort is not None:
            raise InferenceIntegrityError("local generation control is restricted to the pinned Luna transport")
    if system_prompt is not None and (
        not luna_local or not isinstance(system_prompt, str)
        or not system_prompt.strip() or "\x00" in system_prompt
    ):
        raise InferenceIntegrityError("structured system message is invalid for this transport")
    messages = prompt_messages(prompt, system_prompt)
    response_format = {
        "type": "json_schema",
        "json_schema": {
            "name": schema_name,
            "strict": True,
            "schema": dict(schema),
        },
    }
    body = {
        "model": model,
        "messages": messages,
        "response_format": response_format,
        "stream": False,
    }
    if not luna_local:
        body.update(max_tokens=max_output_tokens, temperature=0)
    if reasoning_effort is not None:
        body["reasoning_effort"] = reasoning_effort
        # Compatibility with local Ollama builds whose model template exposes
        # enable_thinking but predates the OpenAI reasoning_effort bridge.
        body["think"] = False
    if openrouter_upstream is not None:
        body["provider"] = {
            "only": [openrouter_upstream], "order": [openrouter_upstream],
            "allow_fallbacks": False, "require_parameters": True,
            "data_collection": data_collection,
        }
    prompt_bytes = prompt.encode("utf-8") if system_prompt is None else canonical_bytes(messages)
    messages_bytes = _http_json_bytes(messages)
    schema_bytes = _http_json_bytes(schema)
    response_format_bytes = _http_json_bytes(response_format)
    body_bytes = _http_json_bytes(body)
    response_format_envelope_bytes = len(response_format_bytes) - len(schema_bytes)
    request_envelope_bytes = (
        len(body_bytes) - len(messages_bytes) - len(response_format_bytes)
    )
    if response_format_envelope_bytes < 0 or request_envelope_bytes < 0:
        raise InferenceIntegrityError("structured request component accounting failed")
    return StructuredHTTPBody(
        dialect, endpoint, schema_name, body_bytes, prompt_bytes,
        messages_bytes, schema_bytes, response_format_bytes,
        response_format_envelope_bytes, request_envelope_bytes,
    )


class FakeInferenceBackend:
    """Deterministic offline backend; explicit test authorization is required."""

    is_test_double = True

    def __init__(
        self, *, result: InferenceResult | None = None,
        failure: str | None = None,
    ):
        self.result = result or InferenceResult("{}", 1, 1, 0, True, wall_time_seconds=0, finish_reason="stop")
        self.failure = failure
        self.calls: list[dict[str, Any]] = []

    def preflight(self, target: InferenceTarget) -> Mapping[str, Any]:
        if target.backend_type != "fake":
            raise InferenceBackendError("BACKEND_FAILURE", "fake backend received another backend type", sent=False)
        return {"ready": True, "test_double": True, "network": False}

    def complete(self, request: InferenceRequest, target: InferenceTarget) -> InferenceResult:
        self.calls.append({"request_hash": request.request_hash, "target_id": target.target_id})
        if self.failure == "timeout":
            raise InferenceBackendError("TIMEOUT", "simulated timeout", sent=True)
        if self.failure == "backend_failure":
            raise InferenceBackendError("BACKEND_FAILURE", "simulated backend failure", sent=True)
        if self.failure == "pre_send_failure":
            raise InferenceBackendError("BACKEND_FAILURE", "simulated pre-send failure", sent=False)
        if self.failure == "crash_after_admission":
            raise RuntimeError("simulated crash after admission")
        if self.failure == "schema_invalid":
            return InferenceResult("not-json", 1, 1, 0, True, wall_time_seconds=0, finish_reason="stop")
        return self.result


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


class LocalOpenAICompatibleBackend:
    """Bounded OpenAI-compatible HTTP client restricted to explicit loopback."""

    is_test_double = False

    def __init__(
        self, *, project_root: str | Path | None = None,
        max_response_bytes: int = 1_048_576,
        structured_output_dialect: str | None = None,
        reasoning_effort: str | None = None,
        native_ollama_chat: bool = False,
        luna_models: tuple[str, ...] = (),
    ):
        if type(max_response_bytes) is not int or max_response_bytes < 1024:
            raise ValueError("max_response_bytes must be an integer >= 1024")
        self.max_response_bytes = max_response_bytes
        self.project_root = None if project_root is None else Path(project_root).resolve()
        if (
            structured_output_dialect is not None
            and structured_output_dialect not in STRUCTURED_OUTPUT_DIALECTS
        ):
            raise ValueError("structured_output_dialect is unsupported")
        self.structured_output_dialect = structured_output_dialect
        if reasoning_effort is not None and (
            not isinstance(reasoning_effort, str) or reasoning_effort != "none"
        ):
            raise ValueError("reasoning_effort must be None or 'none'")
        if type(native_ollama_chat) is not bool:
            raise ValueError("native_ollama_chat must be a strict boolean")
        self.reasoning_effort = reasoning_effort
        self.native_ollama_chat = native_ollama_chat
        self.luna_models = luna_models
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())

    def preflight(self, target: InferenceTarget) -> Mapping[str, Any]:
        if target.backend_type != "local_openai_compatible" or not target.local or target.endpoint is None:
            raise InferenceBackendError("BACKEND_FAILURE", "local backend target is invalid", sent=False)
        # ModelRegistry already validates scheme, authority, and exact loopback
        # host. Repeat the security-sensitive checks at the execution boundary.
        try:
            _safe_endpoint(target.endpoint, local=True)
        except InferenceConfigError as error:
            raise InferenceBackendError("BACKEND_FAILURE", "local endpoint is invalid", sent=False) from error
        if target.timeout_seconds <= 0:
            raise InferenceBackendError("BACKEND_FAILURE", "local timeout is invalid", sent=False)
        if (
            "structured_output" in target.capabilities
            and self.structured_output_dialect is None
        ):
            raise InferenceBackendError(
                "BACKEND_FAILURE", "structured output dialect is not explicit", sent=False,
            )
        return {
            "ready": True, "test_double": False, "network": "loopback_only",
            "redirects": False,
            "structured_output_dialect": self.structured_output_dialect,
            "native_ollama_chat": self.native_ollama_chat,
        }

    @staticmethod
    def _integer(value: Any) -> int | None:
        return value if type(value) is int and 0 <= value <= 2**63 - 1 else None

    def generation_preflight(self, target: InferenceTarget) -> Mapping[str, Any]:
        """Check a fixed local backend without requesting generation."""
        if not target.local or target.provider != "ollama" or target.serving is None:
            return {"ready": False, "blockers": ["generation_capacity_unverified"]}
        self.preflight(target)
        endpoint = urlsplit(target.endpoint)
        if endpoint.port != 11434 or endpoint.path != "/v1/chat/completions" or target.api_key_env:
            return {"ready": False, "blockers": ["generation_capacity_unverified"]}

        def metadata(path, body=None):
            url = urlunsplit((endpoint.scheme, endpoint.netloc, path, "", ""))
            request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with self._opener.open(request, timeout=min(3, target.timeout_seconds)) as response:
                raw = response.read(1_048_577)
                if len(raw) > 1_048_576:
                    raise ValueError("oversized model metadata")
                return json.loads(raw)

        try:
            tags = metadata("/api/tags")["models"]
            matches = [row for row in tags if row.get("model", row.get("name")) == target.model]
            if (len(matches) != 1 or matches[0].get("digest") != target.serving.local_digest
                    or matches[0].get("remote_host") or matches[0].get("remote_model")):
                raise ValueError("model does not match its pinned local digest")
            show = metadata("/api/show", _http_json_bytes({"model": target.model}))
            info = show["model_info"]
            capacity = info[info["general.architecture"] + ".context_length"]
            if ("completion" not in show["capabilities"]
                    or type(capacity) is not int or capacity < target.context_limit):
                raise ValueError("declared context exceeds model capacity")
        except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, AttributeError):
            return {"ready": False, "blockers": ["generation_capacity_unverified"]}
        return {"ready": True, "model_context_tokens": capacity, "output_parameter": "num_predict"}

    def admit_generation(self, request: InferenceRequest, target: InferenceTarget) -> int:
        readiness = self.generation_preflight(target)
        if readiness["ready"] is not True:
            raise InferenceBackendError("BACKEND_FAILURE", "model generation capacity is unverified", sent=False,
                                        detail="generation_capacity_unverified")
        self._prepare_body(request, target)
        return readiness["model_context_tokens"]

    def _prepare_body(self, request: InferenceRequest, target: InferenceTarget):
        generation = request.requested_output_tokens is not None
        native_route = self.native_ollama_chat or (generation and target.local)
        if native_route and "structured_output" not in request.required_capabilities:
            raise InferenceBackendError(
                "ROUTE_CAPABILITY_INSUFFICIENT",
                "native Ollama recovery is restricted to structured requests",
                sent=False,
            )
        if request.prompt_size > max(4096, target.context_limit * 16):
            raise InferenceBackendError("BACKEND_FAILURE", "prompt exceeds the target request bound", sent=False)
        body: bytes
        http_endpoint = str(target.endpoint)
        if "structured_output" in target.capabilities:
            if self.project_root is None:
                raise InferenceBackendError(
                    "BACKEND_FAILURE",
                    "structured output requires an explicit project root",
                    sent=False,
                )
            try:
                schema = transport_schema(self.project_root, request, target)
            except InferenceIntegrityError as error:
                raise InferenceBackendError(
                    "BACKEND_FAILURE", "structured output schema is unavailable or unsafe",
                    sent=False,
                ) from error
            suffix = ".schema.json"
            raw_name = request.requested_output_schema
            schema_name = (
                raw_name[:-len(suffix)] if raw_name.endswith(suffix)
                else Path(raw_name).stem
            ).replace("-", "_")
            try:
                if native_route:
                    native = build_ollama_native_structured_request(
                        endpoint=str(target.endpoint), model=target.model,
                        prompt=request.prompt, max_output_tokens=request.max_output_tokens,
                        target_max_output_tokens=target.max_output_tokens, schema=schema,
                        context_limit=target.context_limit if generation else None,
                    )
                    http_endpoint, body = native.endpoint, native.body_bytes
                else:
                    structured = build_openai_structured_request(
                        dialect=str(self.structured_output_dialect),
                        endpoint=str(target.endpoint), model=target.model,
                        prompt=request.prompt,
                        max_output_tokens=request.max_output_tokens,
                        target_max_output_tokens=target.max_output_tokens,
                        schema_name=schema_name, schema=schema,
                        reasoning_effort=self.reasoning_effort,
                        openrouter_upstream=target.serving.upstream if target.serving else None,
                        data_collection=target.data_policy or "deny",
                        luna_local=target.luna_local_generation,
                        system_prompt=request.system_prompt,
                    )
                    body = structured.body_bytes
            except InferenceIntegrityError as error:
                raise InferenceBackendError(
                    "BACKEND_FAILURE", "structured request contract is invalid",
                    sent=False,
                ) from error
        elif "structured_output" in request.required_capabilities:
            raise InferenceBackendError(
                "ROUTE_CAPABILITY_INSUFFICIENT",
                "target does not support the requested structured output",
                sent=False,
            )
        else:
            body = _http_json_bytes({
                "model": target.model,
                "messages": [{"role": "user", "content": request.prompt}],
                "max_tokens": request.max_output_tokens,
                "stream": False,
            })
        wire = (None, None)
        if target.luna_local_generation:
            payload = json.loads(body)
            fields = {"model", "messages", "stream", "response_format"}
            if "response_format" in payload and schema_in_prompt(self.project_root, request, target):
                if omniroute_collapses_unions(target.model):  # ADR-136: JSON mode stays, without a schema.
                    payload["response_format"] = {"type": "json_object"}
                else:
                    del payload["response_format"]
                    fields.remove("response_format")
                body = _http_json_bytes(payload)
            # ADR-133: a request that only fits the window at the dense estimate is bounded by it.
            bound = request.estimate_tokens
            if len(body) + GENERATION_INPUT_OVERHEAD > target.context_limit:
                bound *= DENSE_BYTES_PER_TOKEN
            if (not generation or native_route or request.privacy_mode != "scoped_remote"
                    or request.context_hash is None or request.attempt != 0
                    or set(payload) != fields
                    or len(body) > bound):
                raise InferenceBackendError("BACKEND_FAILURE", "local Luna generation wire contract differs",
                                            sent=False, detail="generation_wire_limit_unverified")
        elif generation:
            # Inspect the serialized body, including absence of competing
            # aliases, before reserve/admit and again immediately before send.
            payload = json.loads(body)
            field = generation_parameter(target)
            limits = payload.get("options") if native_route else payload
            alternatives = {"max_tokens", "max_completion_tokens", "max_output_tokens", "num_predict"}
            output = limits.get(field) if isinstance(limits, dict) else None
            if (type(output) is not int or output != request.max_output_tokens
                    or len(body) > request.estimate_tokens
                    or set(limits) & alternatives != {field}
                    or (native_route and (payload.get("think") is not False
                        or limits.get("num_ctx") != target.context_limit
                        or set(payload) & alternatives))):
                raise InferenceBackendError("BACKEND_FAILURE", "serialized generation limit or context differs",
                                            sent=False, detail="generation_wire_limit_unverified")
            wire = field, output
        return http_endpoint, body, native_route, wire

    def complete(self, request: InferenceRequest, target: InferenceTarget) -> InferenceResult:
        readiness = self.preflight(target)
        if target.provider == GATEWAY_PROVIDER and not readiness["ready"]:
            raise InferenceBackendError(
                "BACKEND_FAILURE", "OmniRoute dispatch preflight blocked", sent=False,
                detail=readiness["blockers"][0],
            )
        http_endpoint, body, native_route, wire = self._prepare_body(request, target)
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        gateway = target.provider == GATEWAY_PROVIDER
        # ADR-066: the exploratory profile uses the same channel without the signed policy or receipt.
        gateway_channel = gateway and (target.gateway_policy is not None or target.gateway_unattested)
        signed_gateway = gateway_channel and not (target.luna_exploratory or target.gateway_unattested)
        if gateway:
            headers.update(_GATEWAY_REQUEST_HEADERS)
        if gateway_channel:
            if not target.luna_local_generation:
                expected_model = SONNET if request.actor_kind == "evaluator" else HYDROGEN
                if target.model != expected_model:
                    raise InferenceBackendError("BACKEND_FAILURE", "OmniRoute model differs from the role", sent=False,
                                                detail="gateway_role_model_mismatch")
            if signed_gateway:
                headers[POLICY_HEADER] = target.gateway_policy["sha256"]
            headers["Idempotency-Key"] = request.request_hash
        response_headers: Any = {}
        secret = None
        if target.api_key_env is not None:
            secret = os.environ.get(target.api_key_env)
            if not credential_usable(secret):
                raise InferenceBackendError("BACKEND_FAILURE", "configured credential environment variable is unavailable", sent=False)
            if target.luna_local_generation and secret.encode("utf-8") in body:
                raise InferenceBackendError("BACKEND_FAILURE", "credential material in Luna request body", sent=False,
                                            detail="credential_in_request")
            headers["Authorization"] = "Bearer " + secret
        http_request = urllib.request.Request(http_endpoint, data=body, headers=headers, method="POST")
        started = time.monotonic()
        try:
            response_context = (self._signed_gateway_response(http_request, target) if gateway_channel
                                else self._opener.open(http_request, timeout=target.timeout_seconds))
            with response_context as response:
                raw = read_response(response, self.max_response_bytes, started)
                if len(raw) > self.max_response_bytes:
                    raise InferenceBackendError("BACKEND_FAILURE", "backend response exceeds size limit", sent=True)
                if gateway:
                    response_headers = response.headers
                response_status = getattr(response, "status", 200)
                if gateway_channel and not 200 <= response_status < 300:
                    proof = None
                    if signed_gateway and response_headers.get(RECEIPT_HEADER) is not None:
                        proof, _ = self._receipt(response_headers, raw, response_status, request, target, body,
                                                 accepted=False)
                    raise InferenceBackendError(
                        "TIMEOUT" if response_status == 408 else "BACKEND_FAILURE",
                        f"backend returned HTTP {response_status}", sent=True,
                        detail=(_luna_http_detail(response_status, raw) if target.luna_local_generation
                                else _http_failure_detail(response_status)), gateway_evidence=proof,
                    )
        except urllib.error.HTTPError as error:
            with error:
                code = error.code if type(error.code) is int else 0
                try:
                    read_response(error, self.max_response_bytes, started, error_response=True)
                except (http.client.HTTPException, TimeoutError, ConnectionError):
                    # Preserve the HTTP classifier after a failed error-body read.
                    pass
                raise InferenceBackendError(
                    "TIMEOUT" if code == 408 else "BACKEND_FAILURE",
                    f"backend returned HTTP {code}", sent=True,
                    detail=_http_failure_detail(code),
                ) from error
        except (TimeoutError, socket.timeout) as error:
            raise InferenceBackendError("TIMEOUT", "local backend timed out", sent=True) from error
        except (http.client.RemoteDisconnected, ConnectionResetError, BrokenPipeError) as error:
            raise InferenceBackendError("BACKEND_FAILURE", "local backend closed the connection", sent=True) from error
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise InferenceBackendError("TIMEOUT", "local backend timed out", sent=True) from error
            raise InferenceBackendError("BACKEND_FAILURE", "local backend connection failed", sent=True) from error
        except (OSError, http.client.HTTPException) as error:
            if not gateway_channel:
                raise
            raise InferenceBackendError("BACKEND_FAILURE", "OmniRoute transport failed", sent=True) from error
        elapsed = max(0, math.ceil(time.monotonic() - started))
        proof, record = (None, None)
        if signed_gateway:
            proof, record = self._receipt(response_headers, raw, response_status, request, target, body, accepted=True)
        try:
            if secret is not None and secret.encode("utf-8") in raw:
                raise InferenceBackendError("BACKEND_FAILURE", "provider reflected credential material", sent=True)
            envelope = json.loads(raw.decode("utf-8"), parse_float=Decimal,
                                  object_pairs_hook=_unique_keys if request.requested_output_tokens is not None else None)
            if not isinstance(envelope, dict):
                raise TypeError("response envelope must be an object")
            if "error" in envelope and "choices" not in envelope:
                detail = _luna_error_detail(envelope["error"]) if target.luna_local_generation else None
                raise InferenceBackendError(
                    "BACKEND_FAILURE", "backend returned an error body", sent=True,
                    detail=detail or "provider_error_body",
                )
            if native_route:
                content = envelope["message"]["content"]
                finish = envelope.get("done_reason")
                default_finish = ("stop" if request.requested_output_tokens is None
                                  and envelope.get("done") is True else "unknown")
                if request.requested_output_tokens is not None and envelope.get("done") is not True:
                    finish = "unknown"
            else:
                if target.luna_local_generation:
                    choices = envelope.get("choices")
                    # A signed envelope can still report usage when it has no
                    # usable completion. Preserve that usage for reconciliation.
                    content, finish = "", "unknown"
                    if (envelope.get("object") == "chat.completion"
                            and isinstance(choices, list) and len(choices) == 1):
                        choice = choices[0]
                        if isinstance(choice, dict) and type(choice.get("index")) is int and choice["index"] == 0:
                            message = choice.get("message")
                            if (isinstance(message, dict) and message.get("role") == "assistant"
                                    and isinstance(message.get("content"), str)):
                                content = message["content"]
                                finish = choice.get("finish_reason")
                                if not isinstance(finish, str):
                                    finish = "unknown"
                else:
                    choice = envelope["choices"][0]
                    content = choice["message"]["content"]
                    finish = choice.get("finish_reason")
                default_finish = "unknown"
        except (ValueError, InferenceOutputError, KeyError, IndexError, TypeError, RecursionError) as error:
            raise InferenceBackendError("BACKEND_FAILURE", "backend response envelope is malformed", sent=True,
                                        detail="malformed_response" if capture_active() or target.luna_local_generation else None) from error
        if finish is None or finish == "":
            finish = default_finish
        if secret is not None and isinstance(content, str) and secret in content:
            raise InferenceBackendError("BACKEND_FAILURE", "provider reflected credential material", sent=True)
        if not isinstance(content, str) or not isinstance(finish, str):
            raise InferenceBackendError(
                "BACKEND_FAILURE", "backend content or finish reason is invalid", sent=True,
                rejected_body=raw, detail="invalid_response_content" if capture_active() else None,
            )
        normalized_finish = {"stop": "stop", "length": "length", "tool_calls": "tool_call", "tool_call": "tool_call"}.get(finish, "unknown")
        reasoning_tokens = None
        usage_inconsistent = False
        if native_route:
            if request.requested_output_tokens is not None:
                usage_inconsistent = bool(envelope["message"].get("thinking"))
            input_tokens = self._integer(envelope.get("prompt_eval_count"))
            output_tokens = self._integer(envelope.get("eval_count"))
            cache_tokens, usage_available = 0, input_tokens is not None and output_tokens is not None
            if not usage_available:
                input_tokens = output_tokens = cache_tokens = None
        else:
            usage = envelope.get("usage")
            input_tokens = output_tokens = cache_tokens = None
            usage_available = False
            if isinstance(usage, Mapping):
                input_tokens = self._integer(usage.get("prompt_tokens"))
                output_tokens = self._integer(usage.get("completion_tokens"))
                details = usage.get("prompt_tokens_details")
                cache_tokens = self._integer(details.get("cached_tokens", 0)) if isinstance(details, Mapping) else 0
                usage_available = (
                    input_tokens is not None and output_tokens is not None and cache_tokens is not None
                    and (not target.luna_local_generation or "total_tokens" in usage)
                )
                if not usage_available:
                    input_tokens = output_tokens = cache_tokens = None
                elif request.requested_output_tokens is not None:
                    details = usage.get("completion_tokens_details")
                    if isinstance(details, Mapping) and "reasoning_tokens" in details:
                        reasoning_tokens = self._integer(details["reasoning_tokens"])
                        usage_inconsistent = reasoning_tokens is None
                    if "total_tokens" in usage:
                        usage_inconsistent |= self._integer(usage["total_tokens"]) != input_tokens + output_tokens
        served = envelope.get("model")
        if not isinstance(served, str) or not _NESTED_MODEL_ID.fullmatch(served):
            served = None
        upstream = envelope.get("provider")
        if gateway:
            # Identity comes from the routing headers, never from an echo of the request.
            served, upstream = _gateway_identity(response_headers)
            if served is not None and not _NESTED_MODEL_ID.fullmatch(served):
                served = None
            if target.luna_exploratory:
                # Reported identity: the response body, cross-checked against any gateway header.
                body_model = envelope.get("model")
                if served is not None and served != body_model:
                    raise InferenceBackendError("BACKEND_FAILURE", "gateway identity signals disagree", sent=True,
                                                detail="gateway_identity_mismatch")
                served = body_model if isinstance(body_model, str) and _NESTED_MODEL_ID.fullmatch(body_model) else None
            if record is not None and (served != record["served_model"] or upstream != record["provider"]
                                       or envelope.get("model") not in (served, target.model)):
                raise InferenceBackendError("BACKEND_FAILURE", "gateway identity signals disagree", sent=True,
                                            detail="gateway_identity_mismatch")
        usage_value = envelope.get("usage")
        # OmniRoute's generic per-token figure does not attest an incremental
        # charge against a subscription. Retain the approved cap in the ledger.
        raw_cost = usage_value.get("cost") if isinstance(usage_value, Mapping) and target.billing is None else None
        provider_cost = _provider_cost(raw_cost)
        if target.serving and raw_cost is not None and provider_cost is None:
            raise InferenceBackendError("BACKEND_FAILURE", "provider returned an invalid cost field", sent=True)
        currency = usage_value.get("currency") if isinstance(usage_value, Mapping) else None
        if target.luna_exploratory:
            provider_cost, currency = None, None  # Unknown, never presumed zero.
        elif target.luna_local_generation:
            # The signed incremental amount is distinct from catalog-priced usage.
            dollars, micros = divmod(record["incremental_cost_microunits"], 1_000_000)
            provider_cost, currency = f"{dollars}.{micros:06d}", "USD"
        if (target.provider == "openrouter" and provider_cost is not None
                and currency is None):
            currency = "USD"
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            currency = None
        if not isinstance(upstream, str) or not _UPSTREAM.fullmatch(upstream):
            upstream = None
        if secret is not None and any(secret in value for value in (served, upstream) if value):
            raise InferenceBackendError("BACKEND_FAILURE", "provider reflected credential material", sent=True)
        return InferenceResult(
            content, input_tokens, output_tokens, cache_tokens,
            usage_available, wall_time_seconds=elapsed,
            finish_reason=normalized_finish,
            served_model=served, provider_cost=provider_cost,
            provider_currency=currency, served_upstream=upstream,
            gateway_evidence=proof,
            wire_output_parameter=wire[0], wire_output_tokens=wire[1],
            reasoning_tokens=reasoning_tokens, usage_inconsistent=usage_inconsistent,
        )

    def _receipt(self, headers, raw, status, request, target, request_body, *, accepted):
        try:
            if len(raw) > self.max_response_bytes or len(headers.get_all(RECEIPT_HEADER, [])) != 1:
                raise ValueError("missing, ambiguous or oversized gateway receipt")
            proof = signed_receipt(headers.get(RECEIPT_HEADER))
            record = verify_receipt(proof, target.gateway_policy, model=target.model,
                                    request_key=request.request_hash, request_body=request_body,
                                    response_body=raw, http_status=status, accepted=accepted,
                                    output_limit=request.max_output_tokens,
                                    require_wire_limit=not target.luna_local_generation,
                                    luna_local=target.luna_local_generation)
        except ValueError as error:
            raise InferenceBackendError(
                "BACKEND_FAILURE", "signed OmniRoute receipt invalid", sent=True,
                detail="gateway_receipt_unverified",
            ) from error
        return proof, record

    @contextmanager
    def _signed_gateway_response(self, request, target):
        """Use the attested socket for chat and fail closed if it cannot be reused."""
        parsed = urlsplit(request.full_url)
        luna_local = target.luna_local_generation
        # The isolated listener is IPv4. Do not resolve localhost through DNS.
        host = "127.0.0.1" if luna_local else parsed.hostname
        connection = http.client.HTTPConnection(host, parsed.port, timeout=min(3, target.timeout_seconds))
        host_header = {"Host": parsed.netloc} if luna_local else {}
        try:
            try:
                connection.connect()
                connection.auto_open = 0
                attested_socket = connection.sock
                challenge = secrets.token_hex(32)
                if not (target.luna_exploratory or target.gateway_unattested):
                    connection.request("OPTIONS", parsed.path, headers={**host_header, **_challenge_headers(challenge)})
                    with connection.getresponse() as proof:
                        if proof.status != 200 or proof.will_close:
                            raise ValueError("gateway did not attest a reusable connection")
                        policy = verify_policy(proof.read(12289), target.gateway_policy, challenge,
                                               require_output_limit=not luna_local, luna_local=luna_local,
                                               luna_models=self.luna_models)
                if luna_local and not target.luna_exploratory:
                    cap = policy["verified_call_cost_ceiling_microunits"]
                    if cap != target.charge_cap:
                        raise InferenceBackendError("BACKEND_FAILURE", "Luna cost ceiling differs from reserve or is unverified",
                                                    sent=False, detail="gateway_cost_ceiling_unverified")
                if attested_socket is None or connection.sock is not attested_socket:
                    raise ValueError("gateway connection closed")
                connection.sock.settimeout(target.timeout_seconds)
            except (OSError, ValueError, http.client.HTTPException) as error:
                raise InferenceBackendError(
                    "BACKEND_FAILURE", "OmniRoute connection failed policy verification", sent=False,
                    detail="gateway_policy_channel_unverified",
                ) from error
            connection.request("POST", parsed.path, body=request.data,
                               headers={**host_header, **dict(request.header_items())})
            with connection.getresponse() as response:
                yield response
        finally:
            connection.close()


def _challenge_headers(challenge: str) -> dict[str, str]:
    return {"X-OmniRoute-AMKL-Challenge": challenge, "Cache-Control": "no-store"}


def _read_luna_catalog(secret: str | None, *, timeout: int = 4) -> dict[str, Any]:
    """One authenticated GET of the pinned gateway catalog; `rows` is present only on success."""
    parsed = urlsplit(LUNA_20128_ENDPOINT)
    result = {"catalog_status": "unreachable"}
    if not credential_usable(secret):
        return {"catalog_status": "credential_missing"}
    # The isolated listener is IPv4. Do not resolve localhost through DNS.
    host = "127.0.0.1" if parsed.hostname == "localhost" else parsed.hostname
    conn = http.client.HTTPConnection(host, parsed.port, timeout=timeout)
    try:
        conn.connect()
        if conn.sock is None or not ip_address(conn.sock.getpeername()[0]).is_loopback:
            return {"catalog_status": "peer_not_loopback"}
        conn.auto_open = 0
        conn.request("GET", "/v1/models", headers={
            "Host": parsed.netloc,
            "Authorization": "Bearer " + secret,
            "Accept": "application/json",
            "Cache-Control": "no-store",
        })
        with conn.getresponse() as response:
            if response.status != 200:
                return {"catalog_status": "http_error", "http_status": response.status}
            raw = response.read(4_194_305)
        if len(raw) > 4_194_304 or secret.encode("utf-8") in raw:
            return {"catalog_status": "invalid_catalog"}
        payload = json.loads(raw, object_pairs_hook=_unique_keys)
        rows = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            return {"catalog_status": "invalid_catalog"}
        return {"catalog_status": "listed", "rows": rows}
    except (TimeoutError, socket.timeout):
        return {"catalog_status": "timeout"}
    except (OSError, http.client.HTTPException):
        return result
    except (ValueError, InferenceOutputError):
        return {"catalog_status": "invalid_catalog"}
    finally:
        conn.close()


def list_luna_models(secret: str | None = None) -> dict[str, Any]:
    """ADR-128: every model the pinned gateway offers now, without sending an inference."""
    # The gateway builds this list on the first read, which can take seconds on a busy machine.
    report = _read_luna_catalog(os.environ.get("OMNIROUTE_API_KEY") if secret is None else secret, timeout=15)
    rows = report.pop("rows", ())
    return {"endpoint": LUNA_20128_ENDPOINT, **report, **classify(rows)}


def inspect_luna_catalog(models: tuple[str, ...], *, timeout: int = 4) -> dict[str, Any]:
    """Check the exact models selected for the pinned gateway and read their context windows."""
    result = {"endpoint": LUNA_20128_ENDPOINT, "listed_models": []}
    if not models or len(set(models)) != len(models):
        return {**result, "catalog_status": "invalid_model_selection"}
    report = _read_luna_catalog(os.environ.get("OMNIROUTE_API_KEY"), timeout=timeout)
    rows = report.pop("rows", None)
    if rows is None:
        return {**result, **report}
    # An alias would be served under another provider name and rejected after the charge (ADR-128).
    selectable = set(classify(rows)["models"])
    listed = [model for model in models if model in selectable]
    status = "listed" if len(listed) == len(models) else "missing_or_ambiguous_model"
    return {**result, "catalog_status": status, "listed_models": listed,
            "context_limits": context_limits(rows, listed)}


def luna_catalog_status(report: Mapping[str, Any]) -> str:
    status = report["catalog_status"]
    if status == "http_error" and report.get("http_status") in (401, 403):
        return "credential_rejected"
    return status


class RemoteOpenAICompatibleBackend(LocalOpenAICompatibleBackend):
    """Bounded remote client with redirects and environment proxies disabled."""

    is_test_double = False

    def admit_generation(self, request: InferenceRequest, target: InferenceTarget) -> int | None:
        if not target.luna_local_generation:
            return super().admit_generation(request, target)
        status = self.preflight(target)
        if not status["ready"]:
            raise InferenceBackendError("BACKEND_FAILURE", "Luna dispatch preflight blocked", sent=False,
                                        detail=status["blockers"][0])
        self._prepare_body(request, target)
        return None  # No observed upstream context capacity.

    def gateway_status(self, target: InferenceTarget) -> str:
        """ADR-072: authenticated catalog check of the pinned Luna gateway; never sends an inference.

        Returns `listed` only when every selected model appears once.
        """
        if target.endpoint != LUNA_20128_ENDPOINT:
            return "not_applicable"
        return luna_catalog_status(inspect_luna_catalog(self.luna_models or (target.model,)))

    def preflight(self, target: InferenceTarget) -> Mapping[str, Any]:
        if target.backend_type != "remote_openai_compatible" or target.local or target.endpoint is None:
            raise InferenceBackendError("BACKEND_FAILURE", "remote backend target is invalid", sent=False)
        try:
            _safe_endpoint(target.endpoint, local=False, gateway=target.provider == GATEWAY_PROVIDER)
        except InferenceConfigError as error:
            raise InferenceBackendError("BACKEND_FAILURE", "remote endpoint is invalid", sent=False) from error
        if target.api_key_env is None:
            raise InferenceBackendError("BACKEND_FAILURE", "remote target lacks a credential environment variable name", sent=False)
        if target.timeout_seconds <= 0:
            raise InferenceBackendError("BACKEND_FAILURE", "remote timeout is invalid", sent=False)
        if target.provider == GATEWAY_PROVIDER:
            isolated = gateway_network_isolated()
            credential_ready = credential_usable(os.environ.get(target.api_key_env))
            chatgpt_luna = target.endpoint == LUNA_20128_ENDPOINT or target.model.startswith("chatgpt/")
            if target.endpoint == LUNA_20128_ENDPOINT and (
                target.api_key_env != "OMNIROUTE_API_KEY" or target.fallback_target is not None
            ):
                raise InferenceBackendError("BACKEND_FAILURE", "OmniRoute 20128 target is not authorized", sent=False)
            # Plan usage via Sign in with ChatGPT cannot enforce max_output_tokens.
            luna_local = target.luna_local_generation
            if luna_local and (target.endpoint != LUNA_20128_ENDPOINT
                               or target.billing_regime != "monthly_subscription"
                               or (self.luna_models and target.model not in self.luna_models)
                               or (not target.luna_unattested_cost and not luna_run_cost_authorized(target.charge_cap))):
                raise InferenceBackendError("BACKEND_FAILURE", "local generation target is invalid", sent=False)
            blockers = (["gateway_output_ceiling_unsupported", "gateway_quota_groups_unverified"]
                        if chatgpt_luna and not luna_local else [])
            policy = None
            if target.endpoint == LUNA_20128_ENDPOINT and not luna_local:
                blockers.append("generation_capacity_unverified")
            if not isolated:
                blockers.append("gateway_namespace_required")
            pin = target.gateway_policy
            exploratory = target.luna_exploratory
            if exploratory and not target.luna_unattested_cost and not operator_declaration_complete(
                target.billing.get("operator_declaration")
            ):
                blockers.append("operator_financial_declaration_missing")
            if ((luna_local and credential_ready or not chatgpt_luna)
                    and isolated and pin is not None and pin["public_key"] is not None and not exploratory):
                challenge = secrets.token_hex(32)
                endpoint = target.endpoint
                headers = _challenge_headers(challenge)
                if luna_local:
                    endpoint = GATEWAY_ENDPOINT
                    headers["Host"] = urlsplit(LUNA_20128_ENDPOINT).netloc
                probe = urllib.request.Request(endpoint, method="OPTIONS", headers=headers)
                try:
                    with self._opener.open(probe, timeout=min(3, target.timeout_seconds)) as response:
                        if response.status == 200:
                            policy = verify_policy(response.read(12289), pin, challenge,
                                                   require_output_limit=not luna_local, luna_local=luna_local,
                                                   luna_models=self.luna_models)
                except urllib.error.HTTPError as error:
                    error.close()
                except (OSError, ValueError, http.client.HTTPException):
                    pass
            if policy is None and not (exploratory or target.gateway_unattested):
                blockers.append("gateway_model_policy_unverified")
            if luna_local and not exploratory:
                cap = policy["verified_call_cost_ceiling_microunits"] if policy is not None else None
                if cap != target.charge_cap:
                    blockers.append("gateway_cost_ceiling_unverified")
            elif target.billing is not None and target.charge_cap is None and not target.gateway_unattested:
                blockers.append("gateway_cost_ceiling_unverified")
            if not credential_ready:
                blockers.append("credential_missing")
            return {
                "ready": not blockers, "test_double": False,
                "network": "isolated_gateway_loopback",
                "isolation_verified": isolated, "model_policy_verified": policy is not None,
                **({"effective_policy": policy} if policy is not None else {}),
                "credential_source": "environment", "credential_ready": credential_ready,
                "billing_regime": target.billing_regime,
                **({"generation_control": target.generation_control, **luna_local_evidence(target)}
                   if luna_local else {}),
                # ADR-066: reported identity and an operator statement, neither attested nor enforced.
                **({"identity_attestation": "none",
                    "cost_attestation": "none" if target.luna_unattested_cost else "operator_declaration",
                    "cost_ceiling": "absent" if target.luna_unattested_cost else "internal_reservation_not_enforced"}
                   if exploratory else {}),
                "redirects": False, "proxies": False, "blockers": blockers,
            }
        return {
            "ready": credential_usable(os.environ.get(target.api_key_env)),
            "test_double": False,
            "network": "explicit_https_only",
            "redirects": False,
            "proxies": False,
            "credential_source": "environment",
        }


__all__ = [
    "FakeInferenceBackend", "LocalOpenAICompatibleBackend",
    "NativeOllamaHTTPBody",
    "OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA", "RemoteOpenAICompatibleBackend",
    "STRUCTURED_OUTPUT_DIALECTS", "StructuredHTTPBody",
    "build_ollama_native_structured_request", "build_openai_structured_request",
    "structured_chat_path_allowed",
]
