---
name: hook-setup
description: "Use when the user wants Python or JS/TS hooks set up or repaired with prek."
metadata:
  version: "2.0.0"
---

# Setup hooks with prek

Set up or repair git hooks with `prek`. `prek` is a Rust drop-in for
`pre-commit` and reads the same `.pre-commit-config.yaml`. Keep the repo's
package manager and existing config.

## Workflow

1. Inspect first:
   - `git status -sb`
   - `pyproject.toml`, `uv.lock`
   - `package.json`, lockfiles
   - existing `.pre-commit-config.yaml`, `.husky/`, `lint-staged`, `eslint.config.*`, `.prettier*`
2. Read `references/policy.md` before choosing tools, hook stages, or verification commands.
3. Choose scope:
   - Python only: read `references/python.md`
   - JS/TS only: read `references/js-ts.md`
   - both: read both, then keep the two systems independent unless the repo already integrates them
4. Preserve existing config. Patch narrowly.
5. Check current docs and releases before adding pinned hook versions.
6. Install `prek` if it is missing. Then run `prek install`.
7. Verify with `prek run --all-files` and fix resulting issues.

## Shared hooks

For a Python repo, add `p-severin/dev-hooks`. Package version `0.3.2` is
commit `f982dce8a724071d23c24cf4c769a4ea79572d84`. Tag `v0.3.2` is not
published, so pin that commit. Confirm the hook ids in that repo's
`.pre-commit-hooks.yaml` before writing config. Do not invent ids.

```yaml
  - repo: https://github.com/p-severin/dev-hooks
    rev: f982dce8a724071d23c24cf4c769a4ea79572d84
    hooks:
      - id: file-line-limit
      - id: comment-ban
      - id: pii-fixtures
      - id: forbid-env-files
      - id: type-ignore-codes
      - id: agents-headings
      - id: function-line-limit
      - id: pytest-skip-reason
      - id: no-test-sleep
```

`file-line-limit` defaults to 500 lines for code and 600 for tests. Pass
`--max-lines` or `--max-test-lines` only when the repo already uses a
different ceiling. New configs use `file-line-limit`, not `file-token-limit`.

## Rules

- Python uses `uv` by default here. Do not introduce pip/pipx/poetry unless the repo already uses them or the user approves.
- JS/TS uses the detected package manager consistently: pnpm, bun, yarn, then npm fallback.
- Do not auto-commit after setup.
- Do not add new lint/type tools when equivalent repo tooling already exists; wire existing commands into hooks.
- If both Python and JS/TS are present, ask before setting up both unless the user already requested both.
- Run hooks with `prek`. Do not install or invoke the `pre-commit` CLI.

## Verify

- `prek run --all-files`
- JS/TS: also run the package manager lint/typecheck scripts that the hook calls
- Final report: files changed, installed packages, commands run, remaining manual steps
