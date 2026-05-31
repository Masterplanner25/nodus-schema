# Contributing to nodus-schema

## Note on naming

This is the standalone `nodus-schema` package. The nodus-lang runtime ships a
separate in-tree `nodus_schema` package (`src/nodus_schema/`) with different
exports (`SyscallSpec`, `HandlerContract`). Check
`python -c "import nodus_schema; print(nodus_schema.__file__)"` to confirm
which is active in your environment.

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
- Simple-form schemas (`{"field": "type_string"}`) must normalize to JSON
  Schema objects inside `validate_payload` — keep this invariant
- `SchemaRegistry` is thread-safe — use `threading.Lock` for any new state
- `is_stable_version` must match only `vN` form (no alpha/beta suffixes)

## Submitting changes

1. Fork the repo and create a branch from `main`
2. Add tests for any new behaviour
3. Ensure `pytest tests/ -q` passes
4. Open a pull request with a description of what changes and why
