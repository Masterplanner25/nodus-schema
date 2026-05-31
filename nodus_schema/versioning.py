"""Versioned name parsing and resolution — from AINDY/kernel/syscall_versioning.py."""
from __future__ import annotations

import re
from typing import Optional

_VERSIONED_NAME_RE = re.compile(r"^(v\d+)\.(.+)$")

# When the requested version is not available, fall back to this version.
SYSCALL_VERSION_FALLBACK: Optional[str] = "v1"


def parse_versioned_name(name: str) -> tuple[str, str]:
    """Parse a versioned name into ``(version, action)``.

    Examples::

        parse_versioned_name("v1.memory.read")  → ("v1", "memory.read")
        parse_versioned_name("v2.flow.run")     → ("v2", "flow.run")

    Raises:
        ValueError: If *name* does not match ``vN.action`` format.
    """
    match = _VERSIONED_NAME_RE.match(name)
    if not match:
        raise ValueError(
            f"Versioned name must match 'vN.action', got {name!r}"
        )
    return match.group(1), match.group(2)


def resolve_version(
    requested: str,
    available: frozenset[str],
    fallback: Optional[str] = SYSCALL_VERSION_FALLBACK,
) -> Optional[str]:
    """Return the version to use, applying the fallback if needed.

    Args:
        requested:  The version string requested (e.g. ``"v1"``).
        available:  Set of registered versions (e.g. ``frozenset({"v1", "v2"})``).
        fallback:   Version to try when *requested* is not in *available*.

    Returns:
        The resolved version string, or None if neither *requested* nor
        *fallback* is available.
    """
    if requested in available:
        return requested
    if fallback is not None and fallback in available:
        return fallback
    return None


def is_stable_version(version: str) -> bool:
    """Return True for ``"v1"`` and above with no pre-release suffix."""
    match = re.match(r"^v(\d+)$", version)
    return bool(match) and int(match.group(1)) >= 1
