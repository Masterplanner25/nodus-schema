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
    "null": "null", "none": "null",
}

# Keys that mark a schema as the JSON-Schema object form, even without
# `required` or `properties`. A flat schema can't use them as field names.
_OBJECT_FORM_KEYS = frozenset({
    "required", "properties", "type", "$schema", "$id", "$ref", "$defs",
    "definitions", "title", "description", "additionalProperties", "items",
    "enum", "const", "default", "examples",
})


def normalize_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Return *schema* in the object form ``validate_payload`` checks.

    * **Object form** (it has ``required`` or ``properties``, or any other
      JSON-Schema key such as ``type`` or ``title``): returned unchanged.
    * **Flat form** (otherwise, a non-empty dict whose values are all strings,
      ``{"key": "str", "n": "int"}``): every key becomes a required field of
      that type, ``{"required": [...], "properties": {k: {"type": t}}}``.

    Through 0.1.0 a flat schema was never converted, though the docs said it
    was, so it checked nothing and every payload passed (#3). A flat schema
    can't have a field named after a JSON-Schema key; use the object form.
    """
    if not schema or _OBJECT_FORM_KEYS.intersection(schema):
        return schema
    if all(isinstance(value, str) for value in schema.values()):
        return {
            "required": list(schema),
            "properties": {name: {"type": type_} for name, type_ in schema.items()},
        }
    return schema


def _check_schema_types(properties: dict[str, Any]) -> None:
    """Raise ValueError for a property ``type`` this validator doesn't know.

    A mistake in the schema, not in the payload, so it raises rather than
    joining the payload errors. Checked for every property, whether or not the
    payload has it. Through 0.1.0 an unknown type (``"strng"``, ``"null"``) was
    skipped, so the field wasn't checked and nothing said so (#3).
    """
    for name, spec in properties.items():
        if not isinstance(spec, dict) or "type" not in spec:
            continue  # no type: the field isn't type-checked, as documented
        if str(spec["type"]).lower() not in _TYPE_MAP:
            supported = ", ".join(sorted(_TYPE_MAP))
            raise ValueError(
                f"Field {name!r}: unknown type {spec['type']!r} in schema "
                f"(supported: {supported})"
            )


def validate_payload(schema: dict[str, Any], payload: dict[str, Any]) -> list[str]:
    """Validate *payload* against a lightweight schema.

    Schema format (object form)::

        {
            "required": ["field1"],
            "properties": {
                "field1": {"type": "string"},
                "field2": {"type": "int"},
            }
        }

    A flat ``{"field": "type"}`` schema is accepted too and means every field
    is required (see :func:`normalize_schema`).

    Returns:
        List of error strings about the payload.  Empty list = valid.

    Raises:
        ValueError: the schema names a type this validator doesn't support.
    """
    if not schema:
        return []
    schema = normalize_schema(schema)
    properties = schema.get("properties") or {}
    _check_schema_types(properties)
    if not isinstance(payload, dict):
        return [f"Payload must be a dict, got {type(payload).__name__}"]

    errors: list[str] = []
    required = schema.get("required") or []

    for field in required:
        if field not in payload:
            errors.append(f"Missing required field: {field!r}")

    for name, spec in properties.items():
        if name not in payload or not isinstance(spec, dict) or "type" not in spec:
            continue
        expected_type = _TYPE_MAP[str(spec["type"]).lower()]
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
    if expected == "null":
        return value is None
    raise AssertionError(f"unreachable: {expected!r} is in _TYPE_MAP")
