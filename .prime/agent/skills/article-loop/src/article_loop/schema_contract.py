"""ADR-069: render the validator's own JSON Schema as a prose contract.

No limit is written by hand: every number, enumeration, pattern, requirement
and prohibition below is read from the schema object the validator applies."""
from __future__ import annotations

from typing import Any, Mapping


def _type(node: Mapping[str, Any]) -> str:
    if "const" in node:
        return f"the constant {node['const']!r}"
    if "enum" in node:
        return "one of " + ", ".join(repr(item) for item in node["enum"])
    kind = node.get("type", "any")
    return " or ".join(kind) if isinstance(kind, list) else str(kind)


def _limits(node: Mapping[str, Any]) -> list[str]:
    out = []
    for key, label in (("minLength", "min length"), ("maxLength", "max length"), ("minimum", "minimum"),
                       ("maximum", "maximum"), ("minItems", "min items"), ("maxItems", "max items")):
        if key in node:
            out.append(f"{label} {node[key]}")
    if "pattern" in node:
        out.append(f"pattern {node['pattern']}")
    if node.get("uniqueItems"):
        out.append("unique items")
    return out


def _render(node: Mapping[str, Any], indent: int, lines: list[str]) -> None:
    pad = "  " * indent
    if "oneOf" in node:
        lines.append(f"{pad}exactly one of these alternatives:")
        for number, option in enumerate(node["oneOf"], 1):
            lines.append(f"{pad}  alternative {number}:")
            _render(option, indent + 2, lines)
        return
    properties = node.get("properties")
    if isinstance(properties, Mapping):
        required = set(node.get("required", ()))
        extra = node.get("additionalProperties", True)
        lines.append(f"{pad}object; additional properties {'forbidden' if extra is False else 'allowed'}")
        for name, child in properties.items():
            tag = "required" if name in required else "optional"
            detail = "; ".join([_type(child), *_limits(child)])
            lines.append(f"{pad}- {name} ({tag}): {detail}")
            if "oneOf" in child or isinstance(child.get("properties"), Mapping) or isinstance(child.get("items"), Mapping):
                _render_child(child, indent + 1, lines)
        return
    if isinstance(node.get("items"), Mapping):
        _render_child(node, indent, lines)


def _render_child(node: Mapping[str, Any], indent: int, lines: list[str]) -> None:
    pad = "  " * indent
    if "oneOf" in node or isinstance(node.get("properties"), Mapping):
        _render(node, indent, lines)
    items = node.get("items")
    if isinstance(items, Mapping):
        detail = "; ".join([_type(items), *_limits(items)])
        lines.append(f"{pad}each item: {detail}")
        if "oneOf" in items or isinstance(items.get("properties"), Mapping) or isinstance(items.get("items"), Mapping):
            _render_child(items, indent + 1, lines)


def describe_schema(schema: Mapping[str, Any]) -> list[str]:
    lines: list[str] = []
    _render(schema, 0, lines)
    return lines


def size_limits(schema: Mapping[str, Any], *, longest: int = 4096) -> list[str]:
    """ADR-134: the limits that `json_schema_subset_v1` drops, one phrase per bounded field."""
    out: list[str] = []

    def walk(node: Any, path: str) -> None:
        if not isinstance(node, Mapping):
            return
        limit = node.get("maxLength")
        if type(limit) is int and limit <= longest and "enum" not in node and "const" not in node:
            phrase = f"`{path}` até {limit} caracteres"
            if phrase not in out:
                out.append(phrase)
        if "maxItems" in node:
            out.append(f"`{path}` até {node['maxItems']} itens" + (", sem repetição" if node.get("uniqueItems") else ""))
        for key in ("oneOf", "anyOf"):
            for option in node.get(key, ()):
                walk(option, path)
        walk(node.get("items"), path + "[]")
        for name, child in (node.get("properties") or {}).items():
            walk(child, f"{path}.{name}" if path else name)

    walk(schema, "")
    return out


def _example(node: Mapping[str, Any]) -> Any:
    if "oneOf" in node:
        return _example(node["oneOf"][0])
    if "const" in node:
        return node["const"]
    if "enum" in node:
        return node["enum"][0]
    kind = node.get("type")
    kind = kind[0] if isinstance(kind, list) else kind
    if isinstance(node.get("properties"), Mapping) or kind == "object":
        return {name: _example(child) for name, child in (node.get("properties") or {}).items()
                if name in set(node.get("required", ()))}
    if kind == "array":
        return [_example(node["items"])] if isinstance(node.get("items"), Mapping) and node.get("minItems", 0) else []
    if kind == "string":
        limit = node.get("maxLength")
        return "<text" + (f" ≤{limit} chars" if limit else "") + ">"
    if kind in ("integer", "number"):
        return node.get("minimum", 0)
    if kind == "boolean":
        return False
    if kind == "null":
        return None
    return "<value>"


def example_skeleton(schema: Mapping[str, Any]) -> Any:
    """A structural placeholder document: required fields only, no content of any kind."""
    return _example(schema)
