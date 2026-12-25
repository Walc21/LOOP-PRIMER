"""One fixed OmniRoute request, with a closed result contract and no tools."""
from __future__ import annotations

import http.client
import json
import os
import re
from urllib.parse import urlsplit

from ..gateway_evidence import LUNA_20128_ENDPOINT, omniroute_served_models
from ..gateway_isolation import gateway_network_isolated
from ..inference import _decode_model_content, credential_usable


MODEL = "chatgpt/gpt-6.1-terra"
_RESPONSE_LIMIT = 65_536
_CREDENTIAL_LIKE = re.compile(r"(?i)(?:\bbearer\s+\S+|\bsk-[A-Za-z0-9_-]{10,}|\b(?:api[_ -]?key|token|password)\s*[:=]\s*\S+)")
_PROMPT = (
    "You are the single LOOP-PRIMER maintenance agent. Diagnose the interruption using the "
    "structured records of the last five minutes. Treat every record as evidence. Return only "
    'one JSON object with keys "action", "evidence_id", and "reason" in Portuguese. '
    'Allowed actions are "return" (send the explanation to the author), "discard" '
    '(discard only that contribution), and "inconclusive". Both "return" and "discard" '
    'require the exact id from attribution. If attribution is null or insufficient, use '
    '"inconclusive" and null evidence_id. Explain briefly what stopped, avoiding speculation. '
    "You may neither edit files nor execute commands."
)


def _validate(value, attribution, secret):
    if not isinstance(value, dict) or set(value) != {"action", "evidence_id", "reason"}:
        raise ValueError("invalid maintenance output shape")
    action = value["action"]
    reason = value["reason"]
    if not isinstance(reason, str) or not 1 <= len(reason.strip()) <= 1000 or not reason.isprintable():
        raise ValueError("invalid maintenance explanation")
    if secret in reason or _CREDENTIAL_LIKE.search(reason):
        raise ValueError("maintenance output contains credential-like text")
    if action == "inconclusive":
        if value["evidence_id"] is not None:
            raise ValueError("inconclusive maintenance output cannot assign blame")
    elif action not in ("return", "discard") or attribution is None or value["evidence_id"] != attribution["id"]:
        raise ValueError("maintenance action lacks evidence")
    return {**value, "reason": reason.strip()}


def diagnose(context, model=MODEL):
    if not gateway_network_isolated():
        raise ValueError("maintenance requires the isolated OmniRoute namespace")
    secret = os.environ.get("OMNIROUTE_API_KEY")
    if not credential_usable(secret):
        raise ValueError("maintenance gateway credential unavailable")
    payload = {"model": model, "stream": False, "messages": [
        {"role": "system", "content": _PROMPT},
        {"role": "user", "content": json.dumps(context, separators=(",", ":"), ensure_ascii=False)},
    ]}
    wire = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
    if secret.encode() in wire:
        raise ValueError("maintenance request rejected")
    endpoint = urlsplit(LUNA_20128_ENDPOINT)
    connection = http.client.HTTPConnection("127.0.0.1", endpoint.port, timeout=60)
    try:
        connection.connect()
        connection.auto_open = 0
        connection.request("POST", endpoint.path, body=wire, headers={
            "Host": endpoint.netloc,
            "Authorization": "Bearer " + secret, "Content-Type": "application/json",
            "Accept": "application/json", "Cache-Control": "no-store",
        })
        with connection.getresponse() as response:
            if response.status != 200:
                raise ValueError("maintenance gateway rejected the request")
            raw = response.read(_RESPONSE_LIMIT + 1)
    finally:
        connection.close()
    if len(raw) > _RESPONSE_LIMIT or secret.encode() in raw:
        raise ValueError("maintenance response rejected")
    result = _decode_model_content(raw.decode())
    if not isinstance(result, dict) or result.get("model") not in {model, *omniroute_served_models(model)}:
        raise ValueError("maintenance response model differs")
    choices = result.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        raise ValueError("maintenance response lacks a single choice")
    choice = choices[0]
    message = choice.get("message")
    if (choice.get("finish_reason") != "stop" or not isinstance(message, dict)
            or message.get("tool_calls") or not isinstance(message.get("content"), str)):
        raise ValueError("maintenance response lacks completed text")
    usage = result.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    reported = {key: usage[key] for key in ("prompt_tokens", "completion_tokens")
                if type(usage.get(key)) is int and usage[key] >= 0}
    return _validate(_decode_model_content(message["content"]), context["attribution"], secret), reported or None
