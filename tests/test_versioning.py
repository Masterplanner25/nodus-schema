import pytest
from nodus_schema import (
    SYSCALL_VERSION_FALLBACK, is_stable_version,
    parse_versioned_name, resolve_version,
)


def test_parse_basic():
    v, a = parse_versioned_name("v1.memory.read")
    assert v == "v1" and a == "memory.read"


def test_parse_v2():
    v, a = parse_versioned_name("v2.flow.run")
    assert v == "v2" and a == "flow.run"


def test_parse_invalid_raises():
    with pytest.raises(ValueError):
        parse_versioned_name("memory.read")
    with pytest.raises(ValueError):
        parse_versioned_name("1.memory.read")


def test_resolve_present():
    assert resolve_version("v1", frozenset({"v1", "v2"})) == "v1"


def test_resolve_fallback():
    result = resolve_version("v3", frozenset({"v1", "v2"}), fallback="v1")
    assert result == "v1"


def test_resolve_none_when_unavailable():
    result = resolve_version("v99", frozenset({"v1"}), fallback="v99")
    assert result is None


def test_resolve_no_fallback():
    result = resolve_version("v3", frozenset({"v1"}), fallback=None)
    assert result is None


def test_default_fallback_is_v1():
    assert SYSCALL_VERSION_FALLBACK == "v1"


def test_is_stable_version():
    assert is_stable_version("v1") is True
    assert is_stable_version("v2") is True
    assert is_stable_version("v1alpha1") is False
    assert is_stable_version("v0") is False


def test_registry_full_name():
    from nodus_schema import SchemaEntry
    e = SchemaEntry("memory.read", "v1")
    assert e.full_name == "v1.memory.read"
