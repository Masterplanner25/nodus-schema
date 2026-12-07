"""#3: a flat {field: type} schema is checked (every field required), and a type
the validator doesn't know raises ValueError instead of being skipped."""
import pytest

from nodus_schema import normalize_schema, validate_input, validate_payload


# Flat schemas.

def test_a_flat_schema_reports_a_missing_field():
    # Through 0.1.0: [] for every payload.
    assert validate_payload({"key": "str"}, {}) == ["Missing required field: 'key'"]


def test_a_flat_schema_reports_a_wrong_type():
    assert validate_payload({"key": "str"}, {"key": 5}) == ["Field 'key': expected string, got int"]


def test_a_flat_schema_accepts_a_matching_payload():
    assert validate_payload({"key": "str", "n": "int"}, {"key": "a", "n": 1, "extra": True}) == []


def test_the_aliases_normalise_too():
    assert validate_input({"key": "str"}, {}) == ["Missing required field: 'key'"]


def test_normalize_schema_converts_flat_and_leaves_object_form_alone():
    assert normalize_schema({"a": "str", "b": "int"}) == {
        "required": ["a", "b"],
        "properties": {"a": {"type": "str"}, "b": {"type": "int"}},
    }
    obj = {"required": ["a"], "properties": {"a": {"type": "str"}}}
    assert normalize_schema(obj) is obj


@pytest.mark.parametrize("schema", [
    {"type": "object"},                       # a JSON-Schema key, not a field named "type"
    {"title": "Thing", "description": "x"},
    {"type": "object", "properties": {}},
])
def test_json_schema_keys_mean_object_form(schema):
    assert normalize_schema(schema) is schema
    assert validate_payload(schema, {}) == []


def test_a_dict_with_non_string_values_is_not_flat():
    schema = {"key": {"type": "str"}}            # neither form: nothing to check
    assert normalize_schema(schema) is schema
    assert validate_payload(schema, {}) == []


# Unknown types.

@pytest.mark.parametrize("schema", [
    {"properties": {"name": {"type": "strng"}}},
    {"name": "strng"},                            # flat
])
def test_an_unknown_type_raises_naming_the_field(schema):
    # Through 0.1.0: the field was silently not checked.
    with pytest.raises(ValueError, match=r"Field 'name': unknown type 'strng'"):
        validate_payload(schema, {"name": 5})


def test_an_unknown_type_raises_even_when_the_field_is_absent():
    with pytest.raises(ValueError, match="unknown type 'any'"):
        validate_payload({"properties": {"x": {"type": "any"}}}, {})


def test_a_property_without_a_type_is_still_unconstrained():
    assert validate_payload({"properties": {"x": {}}}, {"x": object()}) == []


def test_null_is_supported():
    schema = {"properties": {"x": {"type": "null"}}}
    assert validate_payload(schema, {"x": None}) == []
    assert validate_payload(schema, {"x": 0}) == ["Field 'x': expected null, got int"]


def test_type_names_are_case_insensitive_as_before():
    assert validate_payload({"properties": {"x": {"type": "STR"}}}, {"x": "a"}) == []
