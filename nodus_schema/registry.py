"""SchemaRegistry — store and retrieve versioned ABI schema entries."""
from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Optional


@dataclass
class SchemaEntry:
    """One versioned ABI schema registration.

    Attributes
    ----------
    name:           Action name (e.g. ``"memory.read"``).
    version:        ABI version string (e.g. ``"v1"``).
    input_schema:   Lightweight schema for input validation.
    output_schema:  Lightweight schema for output validation.
    stable:         False = experimental; deprecation possible.
    deprecated:     When True, callers should migrate to *replacement*.
    deprecated_since: Version string when deprecation was introduced.
    replacement:    Full versioned name to migrate to.
    """

    name: str
    version: str
    input_schema: Optional[dict] = None
    output_schema: Optional[dict] = None
    stable: bool = True
    deprecated: bool = False
    deprecated_since: Optional[str] = None
    replacement: Optional[str] = None

    @property
    def full_name(self) -> str:
        """``"v1.memory.read"``"""
        return f"{self.version}.{self.name}"


class SchemaRegistry:
    """Thread-safe registry of ``SchemaEntry`` objects.

    Usage::

        reg = SchemaRegistry()
        reg.register(SchemaEntry("memory.read", "v1",
                                 input_schema={...}, output_schema={...}))
        entry = reg.get("v1.memory.read")
    """

    def __init__(self) -> None:
        self._entries: dict[str, SchemaEntry] = {}
        self._lock = threading.Lock()

    def register(self, entry: SchemaEntry) -> None:
        """Register *entry*, keyed by ``entry.full_name``."""
        with self._lock:
            self._entries[entry.full_name] = entry

    def get(self, full_name: str) -> Optional[SchemaEntry]:
        """Return the entry for *full_name* (e.g. ``"v1.memory.read"``)."""
        with self._lock:
            return self._entries.get(full_name)

    def versions(self) -> frozenset[str]:
        """Return the set of all registered version strings."""
        with self._lock:
            return frozenset(e.version for e in self._entries.values())

    def list(self, *, include_deprecated: bool = False) -> list[SchemaEntry]:
        """Return all registered entries."""
        with self._lock:
            entries = list(self._entries.values())
        if not include_deprecated:
            entries = [e for e in entries if not e.deprecated]
        return entries

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)

    def __contains__(self, full_name: str) -> bool:
        with self._lock:
            return full_name in self._entries
