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
  `{"field": "type_string"}` schema is not normalised today, so it validates
  nothing (every payload passes)
- `SchemaRegistry` is thread-safe — use `threading.Lock` for any new state
- `is_stable_version` must match only `vN` form (no alpha/beta suffixes)

## Submitting changes

1. Fork the repo and create a branch from `main`
2. Add tests for any new behaviour
3. Ensure `pytest tests/ -q` passes
4. Open a pull request with a description of what changes and why
