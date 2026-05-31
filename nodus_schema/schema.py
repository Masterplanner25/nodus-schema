"""Lightweight schema validation — extracted from AINDY/kernel/syscall_versioning.py."""
from __future__ import annotations

from typing import Any

# Normalise type aliases to canonical names
_TYPE_MAP: dict[str, str] = {
    "str": "string", "string": "string",
    "int": "integer", "integer": "integer",
    "float": "number", "number": "number",
    "bool": "boolean", "boolean": "boolean",
    "list": "list", "array": "list",
    "dict": "dict", "object": "dict",
}


def validate_payload(schema: dict[str, Any], payload: dict[str, Any]) -> list[str]:
    """Validate *payload* against a lightweight schema.

    Schema format::

        {
            "required": ["field1"],
            "properties": {
                "field1": {"type": "string"},
                "field2": {"type": "int"},
            }
        }

    Returns:
        List of error strings.  Empty list = valid.
    """
    if not schema:
        return []
    if not isinstance(payload, dict):
        return [f"Payload must be a dict, got {type(payload).__name__}"]

    errors: list[str] = []
    required = schema.get("required") or []
    properties = schema.get("properties") or {}

    for field in required:
        if field not in payload:
            errors.append(f"Missing required field: {field!r}")

    for name, spec in properties.items():
        if name not in payload:
            continue
        expected_type = _TYPE_MAP.get(str(spec.get("type", "")).lower(), "")
        if not expected_type:
            continue
        value = payload[name]
        if not _check_type(value, expected_type):
            actual = type(value).__name__
            errors.append(
                f"Field {name!r}: expected {expected_type}, got {actual}"
            )

    return errors


def validate_input(schema: dict[str, Any], payload: dict[str, Any]) -> list[str]:
    """Alias for :func:`validate_payload` (input validation)."""
    return validate_payload(schema, payload)


def validate_output(schema: dict[str, Any], data: dict[str, Any]) -> list[str]:
    """Alias for :func:`validate_payload` (output validation)."""
    return validate_payload(schema, data)


def _check_type(value: Any, expected: str) -> bool:
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "list":
        return isinstance(value, list)
    if expected == "dict":
        return isinstance(value, dict)
    return True  # unknown type — pass through
