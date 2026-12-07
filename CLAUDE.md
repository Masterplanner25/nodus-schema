# nodus-schema — Claude instructions

## What this is, and where it sits

A small schema library: `validate_payload` (JSON-Schema object form, returning a list of
error strings; a flat `{"field": "type"}` dict means every field is required, see Rules),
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

The language's `.venv` has this package installed editable. **Ruff's rule set is pinned**
in `pyproject.toml` (`[tool.ruff.lint] select = ["E4", "E7", "E9", "F"]`), and CI enforces
it. Without that, the result depended on the ruff version: 0.17 widened the defaults
(`UP`, `I`, `RUF`) and found 11 issues in code that 0.15 passed. Adopting more rules is
a separate change.

**CI** (`.github/workflows/ci.yml`, since 2026-12-06) has one job, **`test`**, the
required status check on `main` (branches up to date, applied to admins). It runs:
- pytest on Python 3.11, 3.12 and 3.13;
- `ruff check .` with `ruff==0.17.6` and the pinned rule set, as in the other Nodus repos;
- the build, `twine check`, and `.github/wheel_smoke.py` against the installed wheel.
  The smoke test runs the README's three examples (validation, versioned names, the
  registry) and checks their documented results, error strings included.

There is no `dependents` job: nodus-sdk declares this package but imports nothing from
it. If the job is renamed, the protection rule has to change with it.

## Rules

- **Flat schemas are normalised, and unknown types raise** (#3, after 0.1.0; until then
  a flat schema checked nothing and an unknown type was skipped).
  - `normalize_schema` treats a schema as flat only when it has none of
    `_OBJECT_FORM_KEYS` (the JSON-Schema keys) and all its values are strings; every
    key becomes required.
  - `_check_schema_types` raises `ValueError` for a property `type` outside
    `_TYPE_MAP`, before the payload is looked at. A property with no `type` stays
    unconstrained.
  - Raising is deliberate: a schema mistake shouldn't hide among payload errors.
- `is_stable_version` matches only `vN`; `v1alpha1`, `v1beta2` and the like are unstable.
- `SchemaRegistry` guards its state with a `threading.Lock`; new state goes under it.

## Version: one place

`pyproject.toml` (`version =`). There is no `__version__` and no test pins it. `README.md`
and `llms.txt` carry a status line naming the version; update them when releasing.

## Release

Published on PyPI by hand. 0.1.0 has no tag or GitHub release; 0.2.0 (2026-12-06) is the
first tagged one.

1. `CHANGELOG.md` `[Unreleased]` → `[X.Y.Z] — date`; bump `pyproject.toml`.
2. Run the suite. PR to `main` and merge it (`main` requires a PR).
3. Build from a clean `git worktree` of the merged `main` into a scratch directory:
   `python -m build` → `python -m twine check`. Update the README and `llms.txt` status
   lines in the release PR.
4. `python -m twine upload dist/nodus_schema-X.Y.Z*`. The account-scoped token lives in
   `~/.pypirc`. **Never write a token into any file in any repo.**
5. Tag `vX.Y.Z` and create the GitHub release **only after** the upload succeeds.
6. Confirm with `python -m pip install nodus-schema==X.Y.Z` in a fresh venv. PyPI's JSON
   API and simple index lag for minutes after an upload; that is not a failed upload.

## Repo mechanics

- **Default branch is `main`, and it is protected** (since 2026-12-06): a PR, the `test`
  check and an up-to-date branch are required, for admins too. Branch, PR, the user merges.
- Commit with the `Co-Authored-By: Claude <model you are running> <noreply@anthropic.com>`
  trailer.
- A commit or PR body with `fix`/`close`/`resolve` before `#N` closes issue N on merge, even
  after "not". Only use them for issues the change resolves.
- `CHANGELOG.md` entries go in `[Unreleased]` in the same PR as the change.
- `Session Handoff Summary.md` at the root is gitignored: local notes on where work
  stopped, never committed.
- Write files containing backslashes with the editor tools, not shell heredocs.
