"""Validate multi-harness plugins under plugins/<name>/."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
VERSION = re.compile(r"^## (\d+\.\d+\.\d+)\s*$", re.MULTILINE)
PLUGIN_ROW = re.compile(r"^\| \[([a-z0-9-]+)\]\(plugins/\1/README\.md\) \| ([^|]+) \|$")


def check_readme_plugins(
    readme_text: str,
    plugins: tuple[str, ...],
    plugin_descriptions: dict[str, str],
    errors: list[str],
) -> None:
    current = None
    rows: list[tuple[str, str]] = []
    for line in readme_text.splitlines():
        heading = re.match(r"^## ([A-Za-z]+)\s*$", line)
        if heading:
            current = heading.group(1).lower()
            continue
        match = PLUGIN_ROW.match(line)
        if match is None:
            continue
        name, description = match.groups()
        rows.append((name, description))
        if current != "plugins":
            errors.append(f"README lists plugin {name} under {current}, expected plugins")
    found = [name for name, _ in rows]
    if found != list(plugins):
        errors.append(f"README plugins {found} != catalog {list(plugins)}")
        return
    for name, description in rows:
        if description != plugin_descriptions.get(name):
            errors.append(f"README description for plugin {name} does not match plugin.json")


def check_plugins(root: Path, plugins: tuple[str, ...], errors: list[str]) -> dict[str, str]:
    descriptions: dict[str, str] = {}
    plugins_root = root / "plugins"
    if not plugins_root.is_dir():
        errors.append("missing root directory plugins")
        return descriptions
    found = sorted(path.name for path in plugins_root.iterdir() if path.is_dir())
    loose = sorted(path.name for path in plugins_root.iterdir() if not path.is_dir())
    if loose:
        errors.append(f"unexpected files in plugins/: {loose}")
    if found != sorted(plugins):
        errors.append(f"plugins {found} != {sorted(plugins)}")
    for name in plugins:
        plugin = plugins_root / name
        if not plugin.is_dir():
            continue
        _check_one_plugin(plugin, name, descriptions, errors)
    _check_marketplaces(root, plugins, descriptions, errors)
    return descriptions


def _check_marketplaces(
    root: Path,
    plugins: tuple[str, ...],
    descriptions: dict[str, str],
    errors: list[str],
) -> None:
    for folder in (".claude-plugin", ".cursor-plugin"):
        dir_path = root / folder
        if not dir_path.is_dir():
            errors.append(f"missing {folder}/marketplace.json")
            continue
        entries = sorted(p.name for p in dir_path.iterdir())
        if entries != ["marketplace.json"]:
            errors.append(f"{folder} must contain only marketplace.json, found {entries}")
    for rel in (
        ".claude-plugin/marketplace.json",
        ".cursor-plugin/marketplace.json",
        ".agents/plugins/marketplace.json",
    ):
        path = root / rel
        if not path.is_file():
            errors.append(f"missing {rel}")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON: {exc}")
            continue
        items = data.get("plugins") if isinstance(data, dict) else None
        if not isinstance(items, list):
            errors.append(f"{rel}: missing plugins list")
            continue
        names = [item.get("name") for item in items if isinstance(item, dict)]
        if names != list(plugins):
            errors.append(f"{rel}: plugins {names} != {list(plugins)}")
            continue
        for item in items:
            name = item["name"]
            if item.get("source") != f"./plugins/{name}":
                errors.append(f"{rel}: {name} source must be './plugins/{name}'")
            if item.get("description") != descriptions.get(name):
                errors.append(f"{rel}: {name} description does not match plugin.json")
    pkg_path = root / "package.json"
    if not pkg_path.is_file():
        errors.append("missing root package.json")
        return
    try:
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"package.json: invalid JSON: {exc}")
        return
    pi_cfg = pkg.get("pi") if isinstance(pkg, dict) else None
    exts = pi_cfg.get("extensions") if isinstance(pi_cfg, dict) else None
    # Pi runs handlers in this order. all-done must act before plain-talk shortens the answer.
    expected_exts = sorted(f"./extensions/{p.name}" for p in (root / "extensions").glob("*.ts"))
    expected_exts += [f"./plugins/{name}/pi/index.ts" for name in plugins]
    if exts != expected_exts:
        errors.append(f"package.json: pi.extensions {exts} != {expected_exts}")


def _check_one_plugin(
    plugin: Path,
    name: str,
    descriptions: dict[str, str],
    errors: list[str],
) -> None:
    required = (
        "plugin.json",
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        "hooks.json",
        "hooks/hooks.json",
        "package.json",
        "rules/AGENTS.md",
        f"cursor-rules/{name}.mdc",
        "scripts/agy_reminder.py",
        "scripts/length_check.py",
        "scripts/prompt_reminder.py",
        "scripts/reminder.txt",
        "scripts/session_start.py",
        "pi/index.ts",
        "CHANGELOG.md",
        "README.md",
    )
    missing = [rel for rel in required if not (plugin / rel).is_file()]
    for rel in missing:
        errors.append(f"plugin {name}: missing {rel}")
    if missing:
        return

    json_files = (
        "plugin.json",
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        "hooks.json",
        "hooks/hooks.json",
        "package.json",
    )
    manifests: dict[str, dict] = {}
    for rel in json_files:
        try:
            data = json.loads((plugin / rel).read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"plugin {name}: invalid JSON in {rel}: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"plugin {name}: {rel} must be a JSON object")
            continue
        manifests[rel] = data

    root_manifest = manifests.get("plugin.json", {})
    version = root_manifest.get("version")
    description = root_manifest.get("description")
    if isinstance(description, str):
        descriptions[name] = description
    else:
        errors.append(f"plugin {name}: plugin.json missing string description")
    if not isinstance(version, str):
        errors.append(f"plugin {name}: plugin.json missing string version")
        version = ""

    for rel in (
        "plugin.json",
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        "package.json",
    ):
        data = manifests.get(rel)
        if data is None:
            continue
        if data.get("name") != name:
            errors.append(f"plugin {name}: {rel} name is {data.get('name')!r}")
        if data.get("version") != version:
            errors.append(f"plugin {name}: {rel} version {data.get('version')!r} != {version!r}")

    codex_hooks = manifests.get(".codex-plugin/plugin.json", {}).get("hooks")
    if codex_hooks != "./hooks/hooks.json":
        errors.append(f"plugin {name}: .codex-plugin/plugin.json hooks {codex_hooks!r} != './hooks/hooks.json'")

    found_ver = VERSION.search((plugin / "CHANGELOG.md").read_text(encoding="utf-8"))
    changelog_ver = found_ver.group(1) if found_ver else ""
    if changelog_ver != version:
        errors.append(
            f"plugin {name}: changelog {changelog_ver or 'missing'} != version {version}"
        )

    agents_text = (plugin / "rules" / "AGENTS.md").read_text(encoding="utf-8").strip()
    mdc_text = (plugin / "cursor-rules" / f"{name}.mdc").read_text(encoding="utf-8")
    fm = FRONTMATTER.match(mdc_text)
    if fm is None:
        errors.append(f"plugin {name}: cursor-rules/{name}.mdc missing frontmatter")
        return
    meta = yaml.safe_load(fm.group(1))
    if not isinstance(meta, dict) or meta.get("alwaysApply") is not True:
        errors.append(f"plugin {name}: cursor-rules/{name}.mdc must set alwaysApply: true")
    if mdc_text[fm.end():].strip() != agents_text:
        errors.append(f"plugin {name}: cursor-rules/{name}.mdc body differs from rules/AGENTS.md")
