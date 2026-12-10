"""Attempt-local Ollama response evidence, separate from inference receipts."""

from base64 import b64decode, b64encode
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256
import http.client
import json
import os
import re
import stat
import time

_MAX_BODY = 1_048_576
_MAX_RECORD = 2 * _MAX_BODY
_SECRET = re.compile(
    rb'(?i)(?:\b(?:bearer|basic)\s+[a-z0-9._+/=\-]{8,}'
    rb'|\b(?:sk-|ghp_|github_pat_|xox[baprs]-)[a-z0-9_\-]{8,}'
    rb'|\beyJ[a-z0-9_\-]{8,}\.[a-z0-9_\-]+\.'
    rb'|-----BEGIN [A-Z ]*PRIVATE KEY-----'
    rb'|["\']?(?:authorization|cookie|set-cookie|api[_-]?key|access_token|refresh_token|password|client_secret)["\']?\s*[:=])'
)
_CALL_FIELDS = ("run_id", "cycle_id", "role_id", "actor_id", "provider", "model", "attempt")
_USAGE_FIELDS = ("usage_available", "input_tokens", "output_tokens", "cache_tokens", "wall_time_seconds")
_ACTIVE = ContextVar("ollama_raw_response", default=None)


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(data):
    return sha256(data).hexdigest()


def _error(message):
    from .inference import InferenceIntegrityError
    return InferenceIntegrityError(message)


def _model_text(raw):
    try:
        content = json.loads(raw)["choices"][0]["message"]["content"]
        return content.encode("utf-8") if isinstance(content, str) else None
    except (ValueError, TypeError, KeyError, IndexError, RecursionError):
        return None


@contextmanager
def capture_call(capture, call_id, request, target):
    """Bind a single capture to the call already admitted by M12."""
    if capture is None:
        yield
        return
    stamp = {
        "run_id": request.run_id, "cycle_id": request.cycle_id, "role_id": request.role_id,
        "actor_id": request.actor_id, "provider": target.provider, "model": target.model,
        "attempt": request.attempt,
    }
    token = _ACTIVE.set((capture, call_id, stamp))
    try:
        yield
    finally:
        _ACTIVE.reset(token)


def capture_active():
    return _ACTIVE.get() is not None


def read_response(response, limit, started, *, error_response=False):
    """Capture the bounded HTTP body before parsing, retaining bytes after short reads."""
    active = _ACTIVE.get()
    if active is None:
        return b"" if error_response else response.read(limit + 1)
    capture, call_id, stamp = active
    if limit > _MAX_BODY:
        raise _error("Ollama raw response bound exceeds its capture limit")
    status = getattr(response, "status", getattr(response, "code", None))
    buffer = bytearray()
    state, reason = "interrupted", "read_interrupted"
    try:
        # read1 returns available bytes without waiting to fill a large buffer.
        read = getattr(response, "read1", None)
        if read is None:
            buffer.extend(response.read(limit + 1))
        else:
            while len(buffer) <= limit:
                chunk = read(min(16_384, limit + 1 - len(buffer)))
                if not chunk:
                    break
                buffer.extend(chunk)
        if len(buffer) > limit:
            state, reason = "oversize", "body_exceeds_limit"
        elif getattr(response, "length", 0) not in (None, 0):
            raise http.client.IncompleteRead(b"", response.length)
        else:
            state = "complete"
            reason = f"http_{status}" if type(status) is int and status >= 300 else None
    except http.client.IncompleteRead as error:
        buffer.extend(error.partial[: max(0, limit + 1 - len(buffer))])
        reason = "incomplete_http_body"
        raise
    except TimeoutError:
        reason = "read_timeout"
        raise
    finally:
        capture.persist_body(call_id, stamp, bytes(buffer[:limit]), len(buffer), status, state, reason,
                             max(0, int((time.monotonic() - started) * 1_000)))
    return bytes(buffer)


class RawResponses:
    """Use the inference store's lock and atomic publisher for optional sidecars."""

    def __init__(self, store, plan_sha256):
        if not isinstance(plan_sha256, str) or re.fullmatch(r"[a-f0-9]{64}", plan_sha256) is None:
            raise _error("invalid raw response plan digest")
        self.store = store
        self.plan_sha256 = plan_sha256
        self.directory = store.inference_dir / "raw-responses"

    def _path(self, call_id, suffix):
        if not isinstance(call_id, str) or re.fullmatch(r"ic-[a-f0-9]{48}", call_id) is None:
            raise _error("invalid raw response call id")
        path = self.directory / f"{call_id}.{suffix}.json"
        if path.absolute() != path.resolve():
            raise _error("unsafe raw response path")
        return path

    def _read(self, path):
        try:
            if stat.S_IMODE(path.parent.stat().st_mode) != 0o700:
                raise _error("unsafe raw response directory")
            descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(descriptor, "rb") as stream:
                info = os.fstat(stream.fileno())
                if (not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600
                        or info.st_nlink != 1 or info.st_size > _MAX_RECORD):
                    raise _error("unsafe raw response file")
                data = stream.read(_MAX_RECORD + 1)
            value = json.loads(data)
            if not isinstance(value, dict) or len(data) > _MAX_RECORD or _json(value) + b"\n" != data:
                raise _error("invalid raw response record")
            return value
        except (OSError, ValueError, RecursionError) as error:
            raise _error("raw response record is missing or invalid") from error

    def _publish(self, path, value):
        with self.store._lock():
            if not self.directory.exists():
                self.directory.mkdir(mode=0o700)
                self.store._fsync_dir(self.directory.parent)
            if self.directory.is_symlink() or not self.directory.is_dir() or stat.S_IMODE(self.directory.stat().st_mode) != 0o700:
                raise _error("unsafe raw response directory")
            if path.exists() or path.is_symlink():
                if self._read(path) != value:
                    raise _error("conflicting raw response evidence")
                return
            self.store._atomic(path, _json(value) + b"\n")

    def persist_body(self, call_id, stamp, raw, observed_bytes, status, state, reason, elapsed_ms):
        text = _model_text(raw) if state == "complete" else None
        if _SECRET.search(raw) or (text is not None and _SECRET.search(text)):
            state, reason = "withheld", "credential_like_content"
        keep = state != "withheld"
        value = {
            "version": 1, "call_id": call_id, "plan_sha256": self.plan_sha256, **stamp,
            "state": state, "reason": reason, "http_status": status, "elapsed_ms": elapsed_ms,
            "observed_bytes": observed_bytes, "body_base64": b64encode(raw).decode() if keep else None,
            "body_sha256": _hash(raw) if keep else None,
        }
        self._publish(self._path(call_id, "body"), value | {"capture_sha256": _hash(_json(value))})
        if not keep:
            # Do not pass a credential-like body into validation or the existing rejected-output store.
            raise _error("Ollama response withheld from evidence and validation")

    def record_error(self, call_id, reason, detail):
        path = self._path(call_id, "body")
        if path.exists():
            value = self._read(path)
            self._publish(self._path(call_id, "failure"), {
                "capture_sha256": value["capture_sha256"], "reason": reason, "detail": detail,
            })

    def _binding(self, receipt):
        call_id = receipt["call_id"]
        value = self._read(self._path(call_id, "body"))
        digest = value.pop("capture_sha256", None)
        if (digest != _hash(_json(value)) or value.get("call_id") != call_id
                or value.get("plan_sha256") != self.plan_sha256
                or any(value.get(key) != receipt.get(key) for key in _CALL_FIELDS)
                or value.get("state") != "complete"):
            raise _error("raw response identity or capture digest differs")
        try:
            raw = b64decode(value["body_base64"], validate=True)
        except (TypeError, KeyError, ValueError) as error:
            raise _error("invalid raw response body encoding") from error
        if len(raw) != value.get("observed_bytes") or _hash(raw) != value.get("body_sha256"):
            raise _error("raw response body digest differs")
        text = _model_text(raw)
        if text is None or _hash(text) != receipt.get("response_hash"):
            raise _error("raw response text differs from inference receipt")
        return {
            "version": 1, "call_id": call_id, "capture_sha256": digest,
            "receipt_sha256": receipt["receipt_hash"], "output_sha256": receipt["output_sha256"],
            "finish_reason": receipt["finish_reason"], **{key: receipt[key] for key in _USAGE_FIELDS},
        }

    def bind(self, receipt, reason=None):
        path = self._path(receipt["call_id"], "receipt")
        expected = self._binding(receipt)
        if path.exists() or path.is_symlink():
            self.verify(receipt)
            return
        if reason is None and receipt["output_sha256"] is None:
            evidence = receipt.get("provider_evidence") or {}
            reason = evidence.get("failure") or receipt["finish_reason"]
        self._publish(path, expected | {"rejection_reason": reason})

    def verify(self, receipt):
        match = self._read(self._path(receipt["call_id"], "receipt"))
        reason = match.pop("rejection_reason", None)
        if match != self._binding(receipt) or (reason is None) != (receipt["output_sha256"] is not None):
            raise _error("raw response receipt binding differs")
