# nodus-schema

**Versioned ABI schema validation, parsing, and registry for Nodus AI systems.**

Validates payloads against a JSON-Schema-style object definition (`required`
plus per-field `type`), parses versioned names (`v1.domain.action`), and maintains a
thread-safe `SchemaRegistry` of versioned schemas with stability tracking.
No required external dependencies — pure stdlib.

> **Note on naming:** This is the standalone `nodus-schema` package, imported
> as `nodus_schema`. The nodus-lang runtime has its own in-tree schema package,
> `nodus_lang_schema` (`src/nodus_lang_schema/` in the language repo), with
> `SyscallSpec` and `HandlerContract`. It was renamed from `nodus_schema` so the
> two no longer collide when both are installed. They share no code.

> **Status:** v0.1.0 — published on [PyPI](https://pypi.org/project/nodus-schema/).

---

## Install

```bash
pip install nodus-schema
```

---

## What it provides

| Component | Purpose |
|---|---|
| `validate_payload` | Validate a dict against a schema; returns list of error strings |
| `validate_input` / `validate_output` | Aliases for `validate_payload` |
| `parse_versioned_name` | Parse `"v1.domain.action"` → `(version, action)` |
| `resolve_version` | Return the requested version if available, else a fallback version (default `"v1"`), else `None` |
| `is_stable_version` | True for `"v1"`, `"v2"`, etc. (not alpha/beta) |
| `SchemaEntry` | One versioned schema with stability and deprecation state |
| `SchemaRegistry` | Thread-safe registry of `SchemaEntry` objects |

---

## Schema validation

```python
from nodus_schema import validate_payload

schema = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age":  {"type": "integer"},
    },
    "required": ["name"],
}

errors = validate_payload(schema, {"name": "Alice", "age": 30})
# [] — valid

errors = validate_payload(schema, {"age": 30})
# ["Missing required field: 'name'"]

errors = validate_payload(schema, {"name": "Alice", "age": "thirty"})
# ["Field 'age': expected integer, got str"]
```

Only `required` and each property's `type` are checked. The top-level `type`,
nested schemas and other JSON Schema keywords are not. A property with no `type`
is not type-checked. An empty schema accepts anything; a payload that is not a
dict gives `["Payload must be a dict, got <type>"]`.

Supported type strings, case-insensitive: `string`/`str`, `integer`/`int`,
`number`/`float`, `boolean`/`bool`, `object`/`dict`, `array`/`list`, and
`null`/`none` (the value `None`). `bool` values do not count as `integer` or
`number`.

**A type it doesn't support raises `ValueError`**, naming the field: it's a
mistake in the schema, not the payload, so it isn't mixed into the error list.
Every property is checked, whether or not the payload has it:

```python
validate_payload({"properties": {"name": {"type": "strng"}}}, {"name": "Alice"})
# ValueError: Field 'name': unknown type 'strng' in schema (supported: ...)
```

### Flat `{field: type}` schemas

A flat dict such as `{"key": "str", "n": "int"}` means **every field is
required**, with that type:

```python
validate_payload({"key": "str"}, {})
# ["Missing required field: 'key'"]

validate_payload({"key": "str"}, {"key": 5})
# ["Field 'key': expected string, got int"]
```

`normalize_schema(schema)` returns the object form it is read as. A schema is
taken as flat only when it has no JSON-Schema key (`required`, `properties`,
`type`, `title`, `description`, `items`, `enum`, `$schema`, ...) and all its values
are strings, so a flat schema can't have a field named after one of those keys:
use the object form for that.

Through 0.1.0 a flat schema checked nothing and every payload passed, though the
docs said it was converted, and an unsupported type string was silently skipped
(#3).

---

## Versioned name parsing

```python
from nodus_schema import parse_versioned_name, resolve_version, is_stable_version

version, action = parse_versioned_name("v1.memory.write")
# ("v1", "memory.write") — raises ValueError unless the name starts with "vN."

best = resolve_version("v1", frozenset({"v1", "v2"}))
# "v1" — the requested version is available

best = resolve_version("v3", frozenset({"v1", "v2"}))
# "v1" — not available, so the fallback (default "v1", SYSCALL_VERSION_FALLBACK)

best = resolve_version("v3", frozenset({"v2"}), fallback=None)
# None — neither the requested version nor a fallback is available

is_stable_version("v1")      # True
is_stable_version("v1alpha1") # False
is_stable_version("v1beta2")  # False
```

---

## SchemaRegistry

```python
from nodus_schema import SchemaRegistry, SchemaEntry

registry = SchemaRegistry()
registry.register(SchemaEntry(
    name="memory.write",
    version="v1",
    input_schema={"required": ["key"], "properties": {"key": {"type": "str"}}},
    output_schema={"properties": {"stored": {"type": "bool"}}},
    stable=True,
    deprecated=False,
))

entry = registry.get("v1.memory.write")   # SchemaEntry | None, keyed by full_name
versions = registry.versions()            # frozenset({"v1"}): every registered version
all_entries = registry.list()             # list[SchemaEntry], deprecated ones excluded
everything = registry.list(include_deprecated=True)
```

Entries are keyed by `entry.full_name` (`"<version>.<name>"`); registering the
same full name again replaces the entry. `SchemaEntry` also has
`deprecated_since` and `replacement` fields. The registry stores schemas; it
does not validate against them, so pass `entry.input_schema` to
`validate_payload` yourself.

---

## Compatibility

What code depends on:
- **The exports and their signatures**: `validate_payload`, `parse_versioned_name`,
  `resolve_version`, `is_stable_version`, `SchemaRegistry`, `SchemaEntry`.
- **What `validate_payload` accepts and rejects, and its error strings.** Callers
  match on messages such as `Missing required field: 'name'`, and a schema that
  passed a payload yesterday is expected to pass it today.
- **The versioned-name format** (`vN.action`), what counts as stable, and
  `SchemaEntry.full_name` (`"<version>.<name>"`), which keys the registry.

**What counts as breaking:**

| Change | Effect on existing code | Kind |
|---|---|---|
| An export, argument or `SchemaEntry` field removed or renamed | Callers break | Breaking |
| `validate_payload` rejects a payload it used to accept, or an error message changes | Callers' checks or matching change | Breaking (behaviour) |
| The name format, the stable rule, or `full_name` changes | Names parse or key differently | Breaking (behaviour) |
| A new keyword checked only when present, or a new export | None | Compatible |

Before 1.0, a compatible change takes a patch release and a breaking change a
minor release (0.x → 0.x+1). A breaking change's CHANGELOG entry opens by saying
what breaks.

---

## Design

- **No required dependencies.** Pure stdlib (`re`, `threading`, `dataclasses`).
- **Thread-safe.** `SchemaRegistry` uses `threading.Lock`.

---

## Development

```bash
pip install -e ".[dev]"
pytest tests/ -q
```

---

## License

MIT — see [LICENSE](LICENSE).
