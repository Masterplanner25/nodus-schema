from nodus_schema import SchemaEntry, SchemaRegistry


def _entry(name="memory.read", version="v1", **kwargs):
    return SchemaEntry(name=name, version=version, **kwargs)


def test_register_and_get():
    reg = SchemaRegistry()
    e = _entry()
    reg.register(e)
    result = reg.get("v1.memory.read")
    assert result is e


def test_get_unknown_returns_none():
    reg = SchemaRegistry()
    assert reg.get("v1.unknown") is None


def test_versions():
    reg = SchemaRegistry()
    reg.register(_entry("memory.read", "v1"))
    reg.register(_entry("memory.read", "v2"))
    assert reg.versions() == frozenset({"v1", "v2"})


def test_list_excludes_deprecated():
    reg = SchemaRegistry()
    reg.register(_entry("memory.read", "v1"))
    reg.register(_entry("memory.read", "v2", deprecated=True))
    result = reg.list()
    assert len(result) == 1
    assert result[0].version == "v1"


def test_list_include_deprecated():
    reg = SchemaRegistry()
    reg.register(_entry("a", "v1"))
    reg.register(_entry("b", "v1", deprecated=True))
    assert len(reg.list(include_deprecated=True)) == 2


def test_contains():
    reg = SchemaRegistry()
    reg.register(_entry())
    assert "v1.memory.read" in reg
    assert "v2.memory.read" not in reg


def test_len():
    reg = SchemaRegistry()
    assert len(reg) == 0
    reg.register(_entry("a", "v1"))
    reg.register(_entry("b", "v1"))
    assert len(reg) == 2
