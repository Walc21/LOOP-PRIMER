"""Role topology, without any dependency on the rest of the package."""
from __future__ import annotations

from typing import Container

DEPARTMENTS = ("S10", "S20", "S30", "S40", "S50")
CHILDREN = {department: tuple(f"W{department[1]}{number}" for number in range(1, 4)) for department in DEPARTMENTS}
# ADR-138: departments that exist only in the activation maps of the cycles that use them.
EXTENSION_CHILDREN = {"S60": ("W61", "W62", "W63"), "S70": ("W71", "W72", "W73")}
ALL_CHILDREN = {**CHILDREN, **EXTENSION_CHILDREN}
ALL_DEPARTMENTS = tuple(ALL_CHILDREN)
WORKER_ROLES = tuple(role for group in CHILDREN.values() for role in group)
EXTENSION_ROLES = tuple(role for group in EXTENSION_CHILDREN.values() for role in group)


def departments_in(roles: Container[str]) -> tuple[str, ...]:
    """The five fixed departments plus the extensions named in ``roles``."""
    return (*DEPARTMENTS, *(department for department in EXTENSION_CHILDREN if department in roles))
