# nodus-schema — Claude instructions

## What this is, and where it sits

A small schema library: `validate_payload` (JSON-Schema object form, returning a list of
error strings; a flat `{"field": "type"}` dict validates nothing, see Rules),
`parse_versioned_name`,
`resolve_version`, `is_stable_version`, and a thread-safe `SchemaRegistry` of
`SchemaEntry` objects. Published to **PyPI** as `nodus-schema`. Pure stdlib, no required
dependencies.

How it relates to Nodus:

- It does **not** depend on `nodus-lang` and is **not** a registered dependent (not in
  `tools/nodus_lang_dependents.json` in `C:\dev\Coding Language`).
- **It is not the language's schema module.** nodus-lang has an in-tree package,
  `nodus_lang_schema` (`src/nodus_lang_schema/` in the language repo), holding the runtime's
  syscall and extension contracts (`SyscallSpec`, `HandlerContract`). It used to be named
  `nodus_schema` too, and installing this package over it was an install-order collision;
  the language renamed its module to `nodus_lang_schema` (NAME-COL-001, 2026-05-31). The
  two share no code and have different exports. Do not "consolidate" them from this side:
  the language repo deferred that indefinitely.
- **nodus-sdk declares it as a required dependency** (`nodus-schema>=0.1.0`), though nothing
  in `nodus_sdk/` imports it today.

## Running and testing

```powershell
cd C:\dev\nodus-schema
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m pytest -q
& "C:/dev/Coding Language/.venv/Scripts/python.exe" -m ruff check .
```

The language's `.venv` has this package installed editable. **There is no CI in this
repo**: a local run is the only check before merge. Ruff is not configured here, but it is
clean today; keep it that way.

## Rules

- **Simple-form schemas are not normalised.** The docs used to promise that a flat
  `{"field": "type"}` schema is turned into a JSON-Schema object inside
  `validate_payload`; the code has never done it (unchanged since 0.1.0), so a flat
  schema has no `required`/`properties` and every payload passes. The docs now say so
  (2026-12-05); the code-side gap is reported, not fixed.
- `is_stable_version` matches only `vN`; `v1alpha1`, `v1beta2` and the like are unstable.
- `SchemaRegistry` guards its state with a `threading.Lock`; new state goes under it.

## Version: one place

`pyproject.toml` (`version =`). There is no `__version__` and no test pins it. `README.md`
and `llms.txt` carry a status line naming the version; update them when releasing.

## Release

Published on PyPI by hand; no tags or GitHub releases exist for past versions.

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] — date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Clear `dist/` (it holds older builds), then `python -m build` from a clean tree and
   `python -m twine check dist/*`.
4. `python -m twine upload dist/nodus_schema-X.Y.Z*`. The account-scoped token lives in
   `~/.pypirc`. **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. Confirm with `python -m pip install nodus-schema==X.Y.Z` in a fresh venv. PyPI's JSON
   API and simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`**, and merging requires a PR. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge, even
  after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
