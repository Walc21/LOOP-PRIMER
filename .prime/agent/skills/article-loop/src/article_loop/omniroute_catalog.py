"""Classify the live OmniRoute catalog and pick substitutes before a plan is frozen (ADR-128)."""
from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from difflib import SequenceMatcher
from typing import Any

from .gateway_evidence import (
    NO_THINKING_PREFIX, omniroute_model_base, omniroute_model_parts, omniroute_reported_provider,
)

_EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra", "persistent")


def _generates_text(row: Mapping[str, Any]) -> bool:
    modalities = row.get("output_modalities")
    return row.get("type") in (None, "chat", "text", "llm") and (
        not isinstance(modalities, list) or "text" in modalities)


def _canonical(model: str, rows: Mapping[str, Mapping[str, Any]]) -> str:
    """Follow `parent` links to the ID whose prefix the gateway reports back."""
    seen = set()
    while model not in seen:
        seen.add(model)
        parent = rows[model].get("parent")
        if not isinstance(parent, str):
            break
        # A `no-think/` row names the plain model as its parent.
        if model.startswith(NO_THINKING_PREFIX) and NO_THINKING_PREFIX + parent in rows:
            parent = NO_THINKING_PREFIX + parent
        if parent not in rows:
            break
        model = parent
    return model


def classify(rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Split catalog rows into selectable models, their aliases and what cannot be selected."""
    rows = [row for row in rows if isinstance(row.get("id"), str)]
    counts = Counter(row["id"] for row in rows)
    by_id = {row["id"]: row for row in rows if counts[row["id"]] == 1}
    models, aliases = [], {}
    excluded = Counter({"ambiguous": sum(count for count in counts.values() if count > 1)})
    for model, row in by_id.items():
        if not _generates_text(row):
            excluded["non_text"] += 1
            continue
        canonical = _canonical(model, by_id)
        try:
            omniroute_model_parts(canonical)
        except ValueError:
            excluded["dynamic_or_unsupported"] += 1
            continue
        if canonical == model:
            models.append(model)
        else:
            aliases[model] = canonical
    return {"models": models, "aliases": aliases,
            "excluded": {key: value for key, value in excluded.items() if value}}


def context_limits(rows: Iterable[Mapping[str, Any]], models: Iterable[str]) -> dict[str, int]:
    """Input window the gateway reports for each model; a model without a usable figure is left out (ADR-133)."""
    models, limits = set(models), {}
    for row in rows:
        reported = [value for key in ("context_length", "max_input_tokens")
                    if type(value := row.get(key)) is int and value > 0]
        if row.get("id") in models and reported:
            limits[row["id"]] = min(reported)
    return limits


def _identity(model: str) -> tuple[str, str, int]:
    """Provider, effort-free family and effort rank of an explicit model ID."""
    _, native = omniroute_model_parts(model)
    name = native.lower().rsplit("/", 1)[-1]
    family = omniroute_model_base(name)
    effort = name[len(family) + 1:]
    return omniroute_reported_provider(model).lower(), family, _EFFORTS.index(effort if effort in _EFFORTS else "medium")


def without_refused(models: Sequence[str], refused: Iterable[str],
                    unavailable: Iterable[str] = ()) -> list[str]:
    """Drop refused models that are still listed, with every effort variant at that provider.

    `unavailable` names models whose whole provider cannot answer.
    """
    providers = {_identity(model)[0] for model in unavailable}
    models = [model for model in models if _identity(model)[0] not in providers]
    refused = set(refused).intersection(models)
    families = {_identity(model)[:2] for model in refused}
    return [model for model in models if _identity(model)[:2] not in families]


def substitute(model: str, available: Sequence[str], *, rivals: Iterable[str] = ()) -> str | None:
    """Closest available model, staying with the same provider while it still answers.

    `rivals` are the models on the other side of the producer/reviewer split; none
    of their families is eligible, whatever the provider.
    """
    upstream, family, effort = _identity(model)
    blocked = {_identity(rival)[1] for rival in rivals}
    best = None
    for position, candidate in enumerate(available):
        other_upstream, other_family, other_effort = _identity(candidate)
        same_family = other_family == family
        if other_family in blocked or (other_upstream != upstream and not same_family):
            continue
        tier = 0 if same_family and other_upstream == upstream else 1 if other_upstream == upstream else 2
        distance = 0.0 if same_family else 1 - SequenceMatcher(None, family, other_family, autojunk=False).ratio()
        thinking = candidate.startswith(NO_THINKING_PREFIX) != model.startswith(NO_THINKING_PREFIX)
        rank = (tier, distance, thinking, abs(effort - other_effort), position)
        if best is None or rank < best[0]:
            best = (rank, candidate)
    return best[1] if best else None


def resolve_selection(choices: Mapping[str, str], models: Sequence[str], aliases: Mapping[str, str],
                      sides: Sequence[Sequence[str]]) -> tuple[dict[str, str], dict[str, str], tuple[str, ...]]:
    """Rename aliases and replace lost models.

    Returns the selection, the original model of each replaced role, and the roles
    without an acceptable substitute, which keep their lost model.
    """
    available = set(models)
    resolved = {role: aliases.get(model, model) for role, model in choices.items()}
    pending = {role for role, model in resolved.items() if model not in available}
    replaced = {}
    for side in sides:
        rivals = {resolved[role] for other in sides if other is not side for role in other if role not in pending}
        for lost in dict.fromkeys(resolved[role] for role in side if role in pending):
            chosen = substitute(lost, models, rivals=rivals)
            if chosen is None:
                continue
            for role in side:
                if role in pending and resolved[role] == lost:
                    replaced[role] = choices[role]
                    resolved[role] = chosen
                    pending.discard(role)
    return resolved, replaced, tuple(role for role in choices if role in pending)
