"""Smoke-test the installed wheel. Run by CI from /tmp, so the checkout can't
shadow it.

Checks py.typed and LICENSE ship, nothing is required at runtime, and the
README's three examples (validation, versioned names, the registry) give their
documented results.
"""
import importlib.metadata
import importlib.resources

import nodus_schema
from nodus_schema import (
    SchemaEntry, SchemaRegistry, is_stable_version, parse_versioned_name, resolve_version,
    validate_payload,
)

assert "/tmp/wheel-venv/" in nodus_schema.__file__, nodus_schema.__file__
assert importlib.resources.files("nodus_schema").joinpath("py.typed").is_file(), "py.typed missing"
assert any(f.name == "LICENSE" for f in importlib.metadata.files("nodus-schema")), "LICENSE missing"
requires = [r for r in (importlib.metadata.requires("nodus-schema") or []) if "extra ==" not in r]
assert requires == [], f"runtime dependencies declared: {requires}"

# Schema validation.
schema = {"type": "object",
          "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
          "required": ["name"]}
assert validate_payload(schema, {"name": "Alice", "age": 30}) == []
assert validate_payload(schema, {"age": 30}) == ["Missing required field: 'name'"]
assert validate_payload(schema, {"name": "Alice", "age": "thirty"}) == [
    "Field 'age': expected integer, got str"]

# Flat schemas (every field required) and an unsupported type (#3).
assert validate_payload({"key": "str"}, {}) == ["Missing required field: 'key'"]
assert validate_payload({"key": "str"}, {"key": 5}) == ["Field 'key': expected string, got int"]
try:
    validate_payload({"properties": {"name": {"type": "strng"}}}, {"name": "Alice"})
except ValueError as exc:
    assert "Field 'name': unknown type 'strng'" in str(exc), exc
else:
    raise AssertionError("an unknown type did not raise")

# Versioned name parsing.
assert parse_versioned_name("v1.memory.write") == ("v1", "memory.write")
assert resolve_version("v1", frozenset({"v1", "v2"})) == "v1"
assert resolve_version("v3", frozenset({"v1", "v2"})) == "v1"
assert resolve_version("v3", frozenset({"v2"}), fallback=None) is None
assert (is_stable_version("v1"), is_stable_version("v1alpha1"), is_stable_version("v1beta2")) == (
    True, False, False)

# SchemaRegistry.
registry = SchemaRegistry()
registry.register(SchemaEntry(
    name="memory.write", version="v1",
    input_schema={"required": ["key"], "properties": {"key": {"type": "str"}}},
    output_schema={"properties": {"stored": {"type": "bool"}}},
    stable=True, deprecated=False,
))
entry = registry.get("v1.memory.write")
assert entry is not None and entry.full_name == "v1.memory.write"
assert registry.versions() == frozenset({"v1"})
assert [e.full_name for e in registry.list()] == ["v1.memory.write"]
assert validate_payload(entry.input_schema, {}) == ["Missing required field: 'key'"]

print("ok", nodus_schema.__file__)
