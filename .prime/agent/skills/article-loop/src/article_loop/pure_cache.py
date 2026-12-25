"""Memory of pure results keyed by exact content (ADR-135).

Files are still read from disk on every use, so a changed byte is always seen.
Only the parsing or checking of bytes already seen in this process is skipped,
failures are never remembered, and callers receive their own copy.
"""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
import json
from typing import Any, Callable, Hashable, Mapping

import jsonschema
import yaml


@lru_cache(maxsize=256)
def _yaml(source: str | bytes, loader: type) -> Any:
    return yaml.load(source, Loader=loader)


def yaml_load(source: str | bytes, loader: type = yaml.SafeLoader) -> Any:
    """Parse a YAML text already read by the caller; ``loader`` must be a safe one."""
    return deepcopy(_yaml(source, loader))


@lru_cache(maxsize=512)
def _checked(encoded: str) -> None:
    jsonschema.Draft202012Validator.check_schema(json.loads(encoded))


def check_schema(schema: Mapping[str, Any]) -> None:
    """``Draft202012Validator.check_schema``, once per distinct JSON schema."""
    try:
        encoded = json.dumps(schema, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError):
        jsonschema.Draft202012Validator.check_schema(schema)
        return
    _checked(encoded)


_passed: set[Hashable] = set()


def once(identity: Hashable, check: Callable[[], None]) -> None:
    """Run a pure check that raises on failure, once per content ``identity``.

    ``identity`` must hold the hashes of everything the check depends on.
    """
    if identity not in _passed:
        check()
        _passed.add(identity)
