# Python Hooks

Use for Python projects with `pyproject.toml`. Prefer `uv` because this
setup treats it as the Python default. Run hooks with `prek`.

Apply `policy.md` before adding hooks or choosing stages.

## Inspect

- Read `pyproject.toml` for dependency groups, ruff config, pyright config, pytest config, package layout.
- Check for `.pre-commit-config.yaml`; if present, patch it instead of replacing it.
- Check for `uv.lock`; if missing, confirm whether the repo actually uses `uv`.
- Check whether `ruff`, `pyright`, `pytest`, or equivalent commands already exist in project docs or scripts.
- Check whether `prek` is on `PATH`.

## Install

If `prek` is missing:

```bash
uv tool install prek
```

If the repo already vendors `prek` as a dev dependency, follow that.

## Configure

Resolve hook versions at use time. Prefer `gh api` when available:

```bash
gh api repos/astral-sh/ruff-pre-commit/releases/latest --jq .tag_name
gh api repos/pre-commit/pre-commit-hooks/releases/latest --jq .tag_name
gh api repos/RobertCraigie/pyright-python/releases/latest --jq .tag_name
gh api repos/compilerla/conventional-pre-commit/releases/latest --jq .tag_name
```

Fallback:

```bash
curl -fsSL https://api.github.com/repos/astral-sh/ruff-pre-commit/releases/latest | jq -r .tag_name
curl -fsSL https://api.github.com/repos/pre-commit/pre-commit-hooks/releases/latest | jq -r .tag_name
curl -fsSL https://api.github.com/repos/RobertCraigie/pyright-python/releases/latest | jq -r .tag_name
curl -fsSL https://api.github.com/repos/compilerla/conventional-pre-commit/releases/latest | jq -r .tag_name
```

For new `.pre-commit-config.yaml`, include the shared `p-severin/dev-hooks`
entry from `SKILL.md` and only the extra hooks the repo needs:

```yaml
repos:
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

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: <ruff-pre-commit-latest>
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: <pre-commit-hooks-latest>
    hooks:
      - id: check-ast
      - id: check-json
      - id: check-yaml
      - id: check-toml
      - id: check-added-large-files
      - id: check-merge-conflict
      - id: check-case-conflict
      - id: check-symlinks
      - id: end-of-file-fixer
      - id: trailing-whitespace
```

Add `pyright` only when the project already uses it or the user asks for typechecking:

```yaml
  - repo: https://github.com/RobertCraigie/pyright-python
    rev: <pyright-python-latest>
    hooks:
      - id: pyright
```

Add `conventional-pre-commit` only when the repo uses Conventional Commits or the user asks for commit-msg enforcement:

```yaml
  - repo: https://github.com/compilerla/conventional-pre-commit
    rev: <conventional-pre-commit-latest>
    hooks:
      - id: conventional-pre-commit
        stages: [commit-msg]
```

Replace all `<...-latest>` placeholders with resolved release tags before writing config. Do not leave placeholders in repo files.

Confirm hook ids against `https://github.com/p-severin/dev-hooks` at the
pinned commit. `file-line-limit` defaults to 500 lines for code and 600 for
tests.

## Pyright Notes

- Do not dump application dependencies into `additional_dependencies` by default.
- Prefer a project-managed pyright invocation when one already exists.
- If the hook cannot import project dependencies, either use the repo's existing typecheck command outside the hook runner or add only the minimal missing dependencies with a comment explaining why.

## Install Hooks

```bash
prek install
```

If a commit-msg hook is configured:

```bash
prek install --hook-type commit-msg
```

## Verify

```bash
prek run --all-files
```

If hooks modify files, inspect the diff and rerun until clean.
