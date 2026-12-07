# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **`py.typed`.** The package already had type hints, but without this marker mypy
  and other type checkers ignored them in an installed copy.
- **PyPI metadata.** Adds classifiers (Python 3.11–3.13, `Typing :: Typed`), keywords,
  and Changelog and Issues links. `license` is now the SPDX expression `"MIT"` rather
  than the deprecated `{ text = ... }` table.
- **README: "Compatibility".** Lists what callers rely on (the exports, what
  `validate_payload` accepts and its messages, the name format) and which changes
  break them.
- **Ruff's rule set is pinned** (`E4`, `E7`, `E9`, `F`, the defaults before ruff 0.17),
  so `ruff check`, which CI now runs, gives the same result on any ruff version.

---

## [0.1.0] — 2026-05-31

Initial release.

(Corrected on 2026-12-05 to match the code that shipped; the package code is
unchanged since 0.1.0. The original entry described a flat-schema form,
a name format, a `resolve_version` fallback and registry signatures that the
code does not have.)

### Added

- **`validate_payload(schema, payload)`** — validates a dict against a schema
  in JSON Schema object form (`{"properties": {...}, "required": [...]}`),
  checking required fields and each property's `type`. Returns a list of
  error strings; empty list means valid. A flat `{"field": "type_string"}`
  dict is not interpreted: it has no `required` or `properties`, so every
  payload passes.

- **`validate_input` / `validate_output`** — aliases for `validate_payload`.

- **`parse_versioned_name(name)`** — parses `"v1.domain.action"` into a
  `(version, action)` tuple. Raises `ValueError` unless the name starts with
  `vN.`.

- **`resolve_version(requested, available, fallback="v1")`** — returns
  `requested` if it is in `available`, else `fallback` (a version string) if
  that is available, else `None`.

- **`is_stable_version(version)`** — `True` for `"v1"`, `"v2"`, etc.;
  `False` for `"v1alpha1"`, `"v1beta2"`, etc.

- **`SYSCALL_VERSION_FALLBACK`** — default fallback version string (`"v1"`).

- **`SchemaEntry`** — one versioned schema. Fields: `name`, `version`,
  `input_schema` (dict | None), `output_schema` (dict | None), `stable` (bool,
  default True), `deprecated` (bool, default False), `deprecated_since`,
  `replacement`. `full_name` is `"<version>.<name>"`.

- **`SchemaRegistry`** — thread-safe registry keyed by `full_name`.
  `register(entry)`, `get(full_name)`, `versions()` (every registered
  version), `list(*, include_deprecated=False)`, `len()`, `in`. Thread-safe
  via `threading.Lock`.

- **30 tests** across three test files (registry, schema, versioning).

- **No required dependencies** — pure stdlib.

[0.1.0]: https://pypi.org/project/nodus-schema/0.1.0/
