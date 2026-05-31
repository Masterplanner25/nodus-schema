# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.1.0] — 2026-05-31

Initial release — prepared, not yet published.

### Added

- **`validate_payload(schema, payload)`** — validates a dict against a schema.
  Accepts JSON Schema object form (`{"type": "object", "properties": {...},
  "required": [...]}`) or simple flat form (`{"field": "type_string"}`).
  Returns a list of error strings; empty list means valid.

- **`validate_input` / `validate_output`** — aliases for `validate_payload`.

- **`parse_versioned_name(name)`** — parses `"sys.v1.domain.action"` into
  `(version, action)` tuple. Raises `ValueError` on malformed names.

- **`resolve_version(requested, available, fallback)`** — returns the best
  compatible version from the available set. `fallback=True` returns the
  highest stable version when the requested version is unavailable.

- **`is_stable_version(version)`** — `True` for `"v1"`, `"v2"`, etc.;
  `False` for `"v1alpha1"`, `"v1beta2"`, etc.

- **`SYSCALL_VERSION_FALLBACK`** — default fallback version string (`"v1"`).

- **`SchemaEntry`** — one versioned schema. Fields: `name`, `version`,
  `input_schema` (dict), `output_schema` (dict), `stable` (bool, default
  True), `deprecated` (bool, default False).

- **`SchemaRegistry`** — thread-safe registry. `register(entry)`,
  `get(name, version?)`, `versions(name)`, `list()`. Thread-safe via
  `threading.Lock`.

- **30 tests** across three test files (registry, schema, versioning).

- **No required dependencies** — pure stdlib.

[0.1.0]: https://github.com/Masterplanner25/nodus-schema/releases/tag/v0.1.0
