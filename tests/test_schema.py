from nodus_schema import validate_payload


def test_empty_schema_passes_anything():
    assert validate_payload({}, {"x": 1}) == []


def test_required_field_missing():
    errs = validate_payload({"required": ["q"]}, {})
    assert any("q" in e for e in errs)


def test_required_field_present():
    assert validate_payload({"required": ["q"], "properties": {"q": {"type": "string"}}},
                             {"q": "hello"}) == []


def test_type_string_pass():
    s = {"properties": {"name": {"type": "string"}}}
    assert validate_payload(s, {"name": "Alice"}) == []


def test_type_string_fail():
    s = {"properties": {"name": {"type": "string"}}}
    errs = validate_payload(s, {"name": 123})
    assert errs


def test_type_int_pass():
    s = {"properties": {"limit": {"type": "int"}}}
    assert validate_payload(s, {"limit": 5}) == []


def test_type_int_fail_on_float():
    s = {"properties": {"n": {"type": "int"}}}
    errs = validate_payload(s, {"n": 1.5})
    assert errs


def test_type_bool_pass():
    s = {"properties": {"flag": {"type": "bool"}}}
    assert validate_payload(s, {"flag": True}) == []


def test_type_bool_fail_on_int():
    s = {"properties": {"flag": {"type": "bool"}}}
    errs = validate_payload(s, {"flag": 1})
    assert errs


def test_type_list_pass():
    s = {"properties": {"tags": {"type": "list"}}}
    assert validate_payload(s, {"tags": ["a", "b"]}) == []


def test_type_dict_pass():
    s = {"properties": {"meta": {"type": "dict"}}}
    assert validate_payload(s, {"meta": {"k": "v"}}) == []


def test_extra_fields_allowed():
    s = {"properties": {"q": {"type": "string"}}}
    assert validate_payload(s, {"q": "hello", "extra": 123}) == []


def test_non_dict_payload():
    errs = validate_payload({"required": ["q"]}, "not a dict")  # type: ignore[arg-type]
    assert errs
