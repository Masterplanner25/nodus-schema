# Contributing to nodus-schema

## Note on naming

This is the standalone `nodus-schema` package (module `nodus_schema`). The
nodus-lang runtime has a separate in-tree package, `nodus_lang_schema`
(`src/nodus_lang_schema/` in the language repo), with different exports
(`SyscallSpec`, `HandlerContract`). It was renamed from `nodus_schema` so the
two no longer collide; the two share no code.

## Setup

```bash
git clone https://github.com/Masterplanner25/nodus-schema.git
cd nodus-schema
pip install -e ".[dev]"
```

## Running tests

```bash
pytest tests/ -q
```

## Code style

- Python 3.11+
- No required external dependencies (stdlib only)
- `validate_payload` reads only `required` and `properties[*].type`. A flat
  `{"field": "type_string"}` schema is converted by `normalize_schema` (every field
  required). An unsupported type string raises `ValueError`; never skip it
- `SchemaRegistry` is thread-safe — use `threading.Lock` for any new state
- `is_stable_version` must match only `vN` form (no alpha/beta suffixes)

## Changing the API or behaviour

Read [Compatibility](README.md#compatibility) in the README before changing an
export, what `validate_payload` accepts or its error messages, or the name format.
In the PR, say what existing callers will see.

## Submitting changes

`main` is protected. Every change goes through a pull request, including the
maintainer's.

1. Fork the repo, or create a branch from `main`.
2. Add tests for any new behaviour.
3. Add an entry under `## [Unreleased]` in `CHANGELOG.md`, in the same PR.
4. Open a pull request saying what changes and why.
5. CI (`.github/workflows/ci.yml`) runs one job, **`test`**:
   - pytest on Python 3.11, 3.12 and 3.13;
   - `ruff check .`;
   - builds the wheel and sdist and checks them with `twine check`;
   - installs the wheel and runs the README's examples
     (`.github/wheel_smoke.py`).

   The PR can merge only when `test` passes and the branch is up to date with
   `main`. Use "Update branch" on the PR if it falls behind.
