"""Frozen local proof terms for cooperative formal producers."""
from __future__ import annotations

import json
from pathlib import Path

from ..synthesis import _contained, _regular
from .verification import AMKLError, Proof, canonical, identity, require_hash

PROOF_SUPPORT = {
    "W31": (("amklNonempty", "amklAssemble"), {"fixture_sha256"}),
    "W32": (("amklBounds", "amklEnumerate"), {"inference_receipt_sha256", "formal_receipt_sha256"}),
    "W33": (("amklMaximum", "amklTies"), {"fixture_sha256"}),
}


def support_path(role: str) -> Path:
    return Path(f"config/amkl-{role.lower()}-support.json")


def support_digest_key(role: str) -> str:
    return f"{role.lower()}_support_sha256"


def validate_proof_support(role: str, value):
    names, source_keys = PROOF_SUPPORT[role]
    if not isinstance(value, dict):
        raise AMKLError(f"invalid {role} proof support")
    fields = {"version", "source", "bindings"}
    version = value.get("version")
    if role == "W31" and version == 2:
        fields.add("manuscript")
        names += ("amklExplicit",)
        manuscript = value.get("manuscript")
        if (not isinstance(manuscript, str) or "\x00" in manuscript
                or not 1 <= len(manuscript.encode("utf-8")) <= 32_768):
            raise AMKLError("invalid frozen W31 manuscript")
    elif version != 1:
        raise AMKLError(f"invalid {role} proof support version")
    if set(value) != fields:
        raise AMKLError(f"invalid {role} proof support fields")
    source = value["source"]
    if not isinstance(source, dict) or set(source) != source_keys:
        raise AMKLError(f"{role} proof support has invalid source evidence")
    for digest in source.values():
        require_hash(digest)
    bindings = value["bindings"]
    if not isinstance(bindings, list) or len(bindings) != len(names):
        raise AMKLError(f"{role} proof support requires {len(names)} local terms")
    for name, binding in zip(names, bindings, strict=True):
        if not isinstance(binding, dict) or set(binding) != {"name", "statement", "proof"} or binding["name"] != name:
            raise AMKLError(f"invalid {role} proof support binding")
        Proof(f"AMKL.{name}", binding["statement"], binding["proof"])
    return value


def load_proof_support(root: Path, role: str, *, expected: str | None = None):
    path = _contained(root, support_path(role).as_posix())
    if not path.exists() and not path.is_symlink():
        if expected is not None:
            raise AMKLError(f"{role} proof support is missing")
        return None
    if expected is None:
        plan = _contained(root, "run-plan.json")
        if _regular(plan).st_size > 1_048_576:
            raise AMKLError(f"{role} proof support plan exceeds its bound")
        expected = json.loads(plan.read_bytes()).get(support_digest_key(role))
    require_hash(expected)
    if _regular(path).st_size > 131_072:
        raise AMKLError(f"{role} proof support exceeds its bound")
    raw = path.read_bytes()
    value = validate_proof_support(role, json.loads(raw))
    if raw != canonical(value) or identity(value) != expected:
        raise AMKLError(f"{role} proof support differs from the frozen plan")
    return value


def proof_prelude(value):
    return "".join(f"let {binding['name']} : ({binding['statement']}) := (\n{binding['proof']}\n)\n"
                   for binding in value["bindings"])


def material_statement(value):
    """Type of amklAssemble's result paired with the concrete P2520 result."""
    assemble, explicit = value["bindings"][1:]
    return assemble["statement"].rsplit(" →\n", 1)[-1] + " ∧ (\n" + explicit["statement"] + "\n)"
