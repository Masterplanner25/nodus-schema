"""nodus-schema — versioned ABI schema validation and registry.

Validation:
    validate_payload(schema, payload) → list[str]  — error strings, empty = valid
    validate_input(schema, payload)   → list[str]  — alias
    validate_output(schema, data)     → list[str]  — alias
    normalize_schema(schema)          → dict       — a flat {field: type} schema in object form

Versioning:
    parse_versioned_name(name) → (version, action)
    resolve_version(requested, available, fallback) → str | None
    is_stable_version(version) → bool
    SYSCALL_VERSION_FALLBACK — default fallback ("v1")

Registry:
    SchemaEntry   — one versioned schema (name, version, schemas, stable/deprecated)
    SchemaRegistry — thread-safe; register, get, versions(), list()
"""
from .registry import SchemaEntry, SchemaRegistry
from .schema import normalize_schema, validate_input, validate_output, validate_payload
from .versioning import (
    SYSCALL_VERSION_FALLBACK,
    is_stable_version,
    parse_versioned_name,
    resolve_version,
)

__all__ = [
    "validate_payload",
    "validate_input",
    "validate_output",
    "normalize_schema",
    "parse_versioned_name",
    "resolve_version",
    "is_stable_version",
    "SYSCALL_VERSION_FALLBACK",
    "SchemaEntry",
    "SchemaRegistry",
]
