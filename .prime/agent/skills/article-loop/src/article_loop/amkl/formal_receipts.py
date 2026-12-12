"""Write-once formal operation receipts shared by the ledger and delivery audit."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat
from typing import Any, Mapping

from ..schema_validation import validator
from ..store import DurableStore
from ..synthesis import _contained, _regular
from .verification import AMKLError, canonical, identity


_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_RECEIPT = re.compile(r"lean-r-[a-f0-9]{64}")
_MAX_BYTES = 131072


def receipt_dir(root: Path, run_id: str) -> Path:
    if not isinstance(run_id, str) or not _RUN.fullmatch(run_id):
        raise AMKLError("invalid formal receipt run")
    path = _contained(root, f"state/formal/{run_id}/receipts")
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise AMKLError("formal receipt directory is unsafe")
    return path


def _path(root: Path, run_id: str, receipt_id: str) -> Path:
    if not isinstance(receipt_id, str) or not _RECEIPT.fullmatch(receipt_id):
        raise AMKLError("invalid formal receipt identity")
    return receipt_dir(root, run_id) / (receipt_id + ".json")


def validate_receipt(root: Path, receipt: Mapping[str, Any]) -> None:
    schema = _contained(root, "config/schemas/formal-receipt.schema.json", exists=True)
    _regular(schema)
    validator(json.loads(schema.read_bytes())).validate(receipt)
    fingerprint = identity({key: value for key, value in receipt.items() if key != "sha256"})
    request = receipt["request"]
    request_id = identity([receipt["run_id"], receipt["cycle_id"], request])
    names = [record["name"] for record in receipt["results"]]
    if (receipt["sha256"] != fingerprint or receipt["request_sha256"] != request_id
            or receipt["receipt_id"] != "lean-r-" + request_id
            or receipt["wall_time_seconds"] != (receipt["elapsed_ms"] + 999) // 1000
            or names != (request["declarations"] if receipt["outcome"] == "verified" else [])):
        raise AMKLError("formal receipt commitments differ")
    if "diagnostics" in receipt and receipt["outcome"] != "rejected":
        raise AMKLError("formal diagnostics are only permitted on rejected receipts")
    if request["purpose"] == "inspect" and any(
            item["axioms"] or item["dependencies"] for item in receipt["results"]):
        raise AMKLError("type inspection cannot supply proof evidence")


def read_receipt(root: Path, run_id: str, receipt_id: str) -> dict[str, Any]:
    path = _path(root, run_id, receipt_id)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise AMKLError("formal receipt is not a regular file")
        data = stream.read(_MAX_BYTES + 1)
    if len(data) > _MAX_BYTES:
        raise AMKLError("formal receipt exceeds the evidence limit")
    receipt = json.loads(data)
    if (not isinstance(receipt, dict) or canonical(receipt) != data
            or receipt.get("run_id") != run_id or receipt.get("receipt_id") != receipt_id):
        raise AMKLError("formal receipt bytes or identity differ")
    validate_receipt(root, receipt)
    return receipt


def validate_reservation(receipt: Mapping[str, Any], item: Mapping[str, Any]) -> None:
    if (item.get("operation_kind") != "lean" or item.get("receipt_id") != receipt["receipt_id"]
            or item["reservation_id"] != receipt["reservation_id"]
            or item["call_id"] != "lean-" + receipt["request_sha256"]
            or item["cycle_id"] != receipt["cycle_id"]
            or item["formal_request_sha256"] != receipt["request_sha256"]
            or item["formal_policy_sha256"] != receipt["request"]["policy"]):
        raise AMKLError("formal receipt and reservation binding differs")


def write_receipt(root: Path, receipt: dict[str, Any]) -> None:
    validate_receipt(root, receipt)
    path = _path(root, receipt["run_id"], receipt["receipt_id"])
    durable = DurableStore(root, read_only=True)
    for directory in (path.parent.parent.parent, path.parent.parent, path.parent):
        try:
            directory.mkdir(mode=0o700)
        except FileExistsError:
            if directory.is_symlink() or not directory.is_dir():
                raise AMKLError("formal evidence directory is unsafe")
        else:
            durable._fsync_directory(directory.parent)
    if path.exists() or path.is_symlink():
        if read_receipt(root, receipt["run_id"], receipt["receipt_id"]) != receipt:
            raise AMKLError("immutable formal receipt conflicts")
        durable._fsync_directory(path.parent)
        return
    data = canonical(receipt)
    if len(data) > _MAX_BYTES:
        raise AMKLError("formal receipt exceeds the evidence limit")
    durable._atomic_bytes(path, data)
    read_receipt(root, receipt["run_id"], receipt["receipt_id"])
