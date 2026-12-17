#!/usr/bin/env python3
"""Check skill layout, catalog, changelogs, relative links, and the Agent Skills spec.

skills-ref rejects the Claude Code field disable-model-invocation. The runtime
only reads that field at the top of SKILL.md, so this check removes that one
line in a temporary copy and runs skills-ref there. Keep the
field. Any other non-spec field still fails.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.dont_write_bytecode = True
from check_scraping import check_scraping
from check_plugins import check_plugins, check_readme_plugins

ROOT = Path(__file__).resolve().parent.parent
SPEC_FIELDS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}
ALLOWED_DIRS = {"references", "scripts", "assets", "agents"}
CODEX_USER_INVOKED = "policy:\n  allow_implicit_invocation: false\n"
GROUPS = {
    "scraping": (
        "web-scraping-scout",
        "web-scraping-ops",
        "web-scraping-references",
        "scrapy-build",
        "scrapy-deploy",
    ),
    "engineering": (
        "hook-setup",
        "issue-loop",
        "refine-md",
        "show-change",
        "to-contract-tickets",
    ),
    "learning": (
        "anki-flashcards",
        "create-flashcards",
        "explain",
        "kolbs-reflection",
    ),
    "productivity": (
        "obsidian-notes",
        "show-value",
        "skill-create",
        "skill-refine",
        "step-by-step",
    ),
}
GROUP_OF = {name: group for group, names in GROUPS.items() for name in names}
EXPECTED = [name for names in GROUPS.values() for name in names]
PLUGINS = ("plain-talk",)
ROOT_DIRS = {
    ".agents",
    ".claude-plugin",
    ".cursor-plugin",
    ".github",
    "docs",
    "plugins",
    "scripts",
    "skills",
}
ROOT_FILES = {
    ".gitignore",
    ".pre-commit-config.yaml",
    "CHANGELOG.md",
    "GLOSSARY.md",
    "LICENSE",
    "README.md",
    "decisions.tsv",
    "package.json",
}
TOKEN = re.compile(r"\w+|[^\w\s]", re.UNICODE)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
VERSION = re.compile(r"^## (\d+\.\d+\.\d+)\s*$", re.MULTILINE)
ROW = re.compile(
    r"^\| \[([a-z0-9-]+)\]\(skills/([a-z0-9-]+)/\1/SKILL\.md\) \| ([^|]+) \|$"
)


def token_count(text: str) -> int:
    return len(TOKEN.findall(text))


def skill_dirs() -> list[Path]:
    return [ROOT / "skills" / GROUP_OF[name] / name for name in EXPECTED]


def load_frontmatter(text: str) -> dict:
    match = FRONTMATTER.match(text)
    if match is None:
        raise ValueError("missing frontmatter")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    return data


def check_layout(skill: Path, errors: list[str]) -> None:
    for path in skill.rglob("*"):
        rel = path.relative_to(skill)
        parts = rel.parts
        if path.is_dir():
            if len(parts) != 1 or parts[0] not in ALLOWED_DIRS:
                errors.append(
                    f"{skill.name}: directory {rel} is outside references, scripts, assets, and agents"
                )
            continue
        if len(parts) == 1 and parts[0] not in {"SKILL.md", "CHANGELOG.md"}:
            errors.append(f"{skill.name}: loose file {rel}")
        elif len(parts) == 2 and parts[0] not in ALLOWED_DIRS:
            errors.append(f"{skill.name}: file {rel} is in the wrong directory")
        elif len(parts) == 2 and parts[0] == "agents" and parts[1] != "openai.yaml":
            errors.append(f"{skill.name}: agents may contain only openai.yaml")
        elif len(parts) > 2:
            errors.append(f"{skill.name}: nested file {rel}")


def sync_codex() -> None:
    for skill in skill_dirs():
        skill_md = skill / "SKILL.md"
        if not skill_md.is_file():
            continue
        meta = load_frontmatter(skill_md.read_text())
        user_invoked = meta.get("disable-model-invocation") is True
        agents_dir = skill / "agents"
        openai_path = agents_dir / "openai.yaml"
        if user_invoked:
            agents_dir.mkdir(exist_ok=True)
            if not openai_path.is_file() or openai_path.read_text() != CODEX_USER_INVOKED:
                openai_path.write_text(CODEX_USER_INVOKED)
        elif openai_path.is_file():
            openai_path.unlink()
            if agents_dir.is_dir() and not any(agents_dir.iterdir()):
                agents_dir.rmdir()


def check_skill(skill: Path, errors: list[str]) -> str:
    text = (skill / "SKILL.md").read_text()
    lines = text.splitlines()
    if len(lines) >= 500:
        errors.append(f"{skill.name}: SKILL.md has {len(lines)} lines")
    try:
        meta = load_frontmatter(text)
    except ValueError as exc:
        errors.append(f"{skill.name}: {exc}")
        return ""

    extra = set(meta) - SPEC_FIELDS - {"disable-model-invocation"}
    if extra:
        errors.append(f"{skill.name}: unexpected frontmatter {sorted(extra)}")
    if meta.get("name") != skill.name:
        errors.append(f"{skill.name}: frontmatter name is {meta.get('name')!r}")

    description = meta.get("description")
    if not isinstance(description, str) or not description.startswith("Use when"):
        errors.append(f"{skill.name}: description must start with 'Use when'")

    if "disable-model-invocation" in meta and meta["disable-model-invocation"] is not True:
        errors.append(f"{skill.name}: disable-model-invocation must be true when set")
    user_invoked = meta.get("disable-model-invocation") is True

    openai_path = skill / "agents" / "openai.yaml"
    allow_implicit = None
    if openai_path.is_file():
        config = yaml.safe_load(openai_path.read_text())
        if not isinstance(config, dict):
            errors.append(f"{skill.name}: agents/openai.yaml must be a mapping")
        else:
            policy = config.get("policy")
            if isinstance(policy, dict):
                allow_implicit = policy.get("allow_implicit_invocation")
    if user_invoked and allow_implicit is not False:
        errors.append(
            f"{skill.name}: user-invoked skill must set "
            "agents/openai.yaml policy.allow_implicit_invocation to false "
            "(run python3 scripts/check-repo.py --sync-codex)"
        )
    elif not user_invoked and allow_implicit is False:
        errors.append(
            f"{skill.name}: model-invoked skill must allow implicit Codex invocation "
            "(run python3 scripts/check-repo.py --sync-codex)"
        )

    metadata = meta.get("metadata")
    version = metadata.get("version") if isinstance(metadata, dict) else None
    if not isinstance(version, str):
        errors.append(f"{skill.name}: metadata.version must be a string")
        version = ""

    changelog = skill / "CHANGELOG.md"
    if not changelog.is_file():
        errors.append(f"{skill.name}: missing CHANGELOG.md")
        changelog_version = ""
    else:
        found = VERSION.search(changelog.read_text())
        changelog_version = found.group(1) if found else ""
        if changelog_version != version:
            errors.append(
                f"{skill.name}: changelog {changelog_version or 'missing'} != metadata.version {version}"
            )
    return description if isinstance(description, str) else ""


def check_tokens(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue
        count = token_count(text)
        if count > 5000:
            errors.append(f"{path.relative_to(ROOT)}: about {count} tokens")


def check_skills_ref(skill: Path, errors: list[str]) -> None:
    if shutil.which("skills-ref") is None:
        errors.append("skills-ref is not on PATH")
        return
    raw = (skill / "SKILL.md").read_text()
    stripped = re.sub(r"(?m)^disable-model-invocation:.*\n", "", raw)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / skill.name
        dest.mkdir()
        (dest / "SKILL.md").write_text(stripped)
        proc = subprocess.run(
            ["skills-ref", "validate", str(dest)],
            check=False,
            capture_output=True,
            text=True,
        )
    if proc.returncode != 0:
        detail = (proc.stdout + proc.stderr).strip()
        errors.append(f"{skill.name}: skills-ref validate failed: {detail}")


def check_readme(
    descriptions: dict[str, str],
    plugin_descriptions: dict[str, str],
    errors: list[str],
) -> None:
    text = (ROOT / "README.md").read_text()
    current = None
    seen_groups: list[str] = []
    rows: list[tuple[str, str, str]] = []
    for line in text.splitlines():
        heading = re.match(r"^#{2,3} ([A-Za-z]+)\s*$", line)
        if heading:
            current = heading.group(1).lower()
            if current in GROUPS:
                seen_groups.append(current)
            continue
        match = ROW.match(line)
        if match is None:
            continue
        name, group, description = match.groups()
        rows.append((name, group, description))
        if current != group:
            errors.append(f"README lists {name} under {current}, expected {group}")
    found = [name for name, _, _ in rows]
    if seen_groups != list(GROUPS):
        errors.append(f"README groups {seen_groups} != {list(GROUPS)}")
    if found != EXPECTED:
        errors.append(f"README skills {found} != catalog {EXPECTED}")
    else:
        for name, group, description in rows:
            if group != GROUP_OF[name]:
                errors.append(f"README path for {name} uses group {group}")
            if description != descriptions.get(name):
                errors.append(f"README description for {name} does not match SKILL.md")
    check_readme_plugins(text, PLUGINS, plugin_descriptions, errors)


PORTABILITY_BANS = (
    (re.compile(r"declare\s+-A\b"), "associative arrays need bash 4"),
    (re.compile(r"\b(?:mapfile|readarray)\b"), "mapfile needs bash 4"),
    (re.compile(r"\$\{[^}\n]+,,\}|\$\{[^}\n]+\^\^\}"), "case modification needs bash 4"),
    (re.compile(r"\breadlink\b[^\n]*\s-f\b"), "readlink -f is not on BSD"),
    (re.compile(r"\bsed\b[^\n]*\s-i(?:\s|$)"), "sed -i without a BSD suffix"),
    (re.compile(r"\bfind\b[^\n]*\s-printf\b"), "find -printf is GNU only"),
    (re.compile(r"\bgrep\b[^\n]*\s(?:-P|--perl-regexp)\b"), "grep -P is GNU only"),
)


def portable_script_paths() -> list[Path]:
    paths = [path for path in ROOT.rglob("*.sh") if path.is_file() and ".git" not in path.parts]
    for skill in skill_dirs():
        scripts = skill / "scripts"
        if scripts.is_dir():
            paths.extend(path for path in scripts.rglob("*.py") if path.is_file())
    for name in PLUGINS:
        scripts = ROOT / "plugins" / name / "scripts"
        if scripts.is_dir():
            paths.extend(path for path in scripts.rglob("*.py") if path.is_file())
    return paths


def check_portable_scripts(errors: list[str]) -> None:
    scripts = portable_script_paths()
    if not any(path.suffix == ".sh" for path in scripts):
        errors.append("expected at least one shell script for shellcheck")
        return
    for path in scripts:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        for pattern, reason in PORTABILITY_BANS:
            if pattern.search(text):
                errors.append(f"{rel}: {reason}")


def check_ci(errors: list[str]) -> None:
    path = ROOT / ".github" / "workflows" / "validate-skills.yml"
    text = path.read_text()
    runs = re.findall(r"(?m)^    runs-on:\s*(\S+)\s*$", text)
    if runs != ["ubuntu-latest"]:
        errors.append(f"workflow runs-on must be ubuntu-latest only, found {runs}")
    if re.search(r"macos|windows", text, re.IGNORECASE):
        errors.append("workflow must not name macOS or Windows runners")
    if re.search(r"(?m)^strategy:\s*$|matrix:", text):
        errors.append("workflow must not use a matrix")


def check_tree(errors: list[str]) -> None:
    # Skip git-ignored local files such as .ruff_cache.
    git = ["git", "ls-files", "-co", "--exclude-standard"]
    files = subprocess.run(git, cwd=ROOT, capture_output=True, text=True, check=True)
    visible = {f.split("/")[0] for f in files.stdout.split()}
    for child in ROOT.iterdir():
        if child.name not in visible:
            continue
        if child.is_dir() and child.name not in ROOT_DIRS:
            errors.append(f"unexpected root directory {child.name}")
        elif child.is_file() and child.name not in ROOT_FILES:
            errors.append(f"unexpected root file {child.name}")
    for name in sorted(ROOT_FILES):
        if not (ROOT / name).is_file():
            errors.append(f"missing root file {name}")
    for name in (".github", "scripts", "skills"):
        if not (ROOT / name).is_dir():
            errors.append(f"missing root directory {name}")

    skills_root = ROOT / "skills"
    if not skills_root.is_dir():
        return
    found_groups = sorted(path.name for path in skills_root.iterdir() if path.is_dir())
    loose = sorted(path.name for path in skills_root.iterdir() if not path.is_dir())
    if loose:
        errors.append(f"unexpected files in skills/: {loose}")
    if found_groups != sorted(GROUPS):
        errors.append(f"skill groups {found_groups} != {sorted(GROUPS)}")
    for group, names in GROUPS.items():
        group_dir = skills_root / group
        if not group_dir.is_dir():
            continue
        found = sorted(path.name for path in group_dir.iterdir() if path.is_dir())
        group_loose = sorted(path.name for path in group_dir.iterdir() if not path.is_dir())
        if group_loose:
            errors.append(f"{group}: unexpected files {group_loose}")
        if found != sorted(names):
            errors.append(f"{group} skills {found} != {sorted(names)}")


def check_changelog(errors: list[str]) -> None:
    text = (ROOT / "CHANGELOG.md").read_text()
    if VERSION.search(text) is None:
        errors.append("CHANGELOG.md needs a ## x.y.z heading")


def check_license(errors: list[str]) -> None:
    text = (ROOT / "LICENSE").read_text()
    if not text.startswith("MIT License\n") or "Copyright (c) 2026 Patryk\n" not in text:
        errors.append("LICENSE is not the existing MIT license")


FENCE = re.compile(r"(?ms)^```.*?^```\n?")
MD_LINK = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)")
CODE_PATH = re.compile(r"`([^`\n]+)`")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
EXTERNAL = ("http://", "https://", "mailto:", "ftp://")


def markdown_prose(text: str) -> str:
    return FENCE.sub("", text)


def heading_slugs(text: str) -> set[str]:
    counts: dict[str, int] = {}
    slugs: set[str] = set()
    for line in markdown_prose(text).splitlines():
        match = HEADING.match(line)
        if match is None:
            continue
        raw = re.sub(r"`+", "", match.group(2)).lower()
        slug = re.sub(r"[^\w\s-]", "", raw, flags=re.UNICODE)
        slug = re.sub(r"\s+", "-", slug).strip("-")
        if not slug:
            continue
        seen = counts.get(slug, 0)
        counts[slug] = seen + 1
        slugs.add(slug if seen == 0 else f"{slug}-{seen}")
    return slugs


CROSS_SKILL_PREFIXES = ("../", "references/")


def skill_path(token: str) -> str | None:
    path = token.split("#", 1)[0].split("?", 1)[0]
    if not path.endswith(".md"):
        return None
    if any(char in path for char in " <>*|"):
        return None
    if path.startswith(CROSS_SKILL_PREFIXES):
        return token
    return None


def check_one_link(source: Path, url: str, slugs: dict[Path, set[str]], errors: list[str]) -> None:
    root = ROOT.resolve()
    target_url, _, fragment = url.partition("#")
    if not target_url:
        destination = source.resolve()
    else:
        destination = (source.parent / target_url.split("?", 1)[0]).resolve()
        if root != destination and root not in destination.parents:
            errors.append(f"{source.relative_to(ROOT)}: link leaves the repo: {url}")
            return
        if not destination.is_file():
            errors.append(f"{source.relative_to(ROOT)}: link does not resolve: {url}")
            return
    if fragment and fragment not in slugs.get(destination, set()):
        errors.append(f"{source.relative_to(ROOT)}: missing heading #{fragment} in {url}")


def check_links(errors: list[str]) -> None:
    markdown = [
        path
        for path in ROOT.rglob("*.md")
        if path.is_file() and ".git" not in path.parts
    ]
    slugs = {
        path.resolve(): heading_slugs(path.read_text(encoding="utf-8")) for path in markdown
    }
    for path in markdown:
        prose = markdown_prose(path.read_text(encoding="utf-8"))
        for url in MD_LINK.findall(prose):
            if url.startswith(EXTERNAL) or url.startswith("//"):
                continue
            check_one_link(path, url, slugs, errors)
        for token in CODE_PATH.findall(prose):
            url = skill_path(token)
            if url is None or url.startswith(EXTERNAL):
                continue
            check_one_link(path, url, slugs, errors)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sync-codex",
        action="store_true",
        help="Generate or remove agents/openai.yaml from SKILL.md before checking.",
    )
    args = parser.parse_args(argv)
    if args.sync_codex:
        sync_codex()

    errors: list[str] = []
    check_tree(errors)

    descriptions: dict[str, str] = {}
    for skill in skill_dirs():
        if not (skill / "SKILL.md").is_file():
            errors.append(f"{skill.name}: missing SKILL.md")
            continue
        check_layout(skill, errors)
        descriptions[skill.name] = check_skill(skill, errors)
        check_skills_ref(skill, errors)

    plugin_descriptions = check_plugins(ROOT, PLUGINS, errors)
    check_tokens(errors)
    check_readme(descriptions, plugin_descriptions, errors)
    check_changelog(errors)
    check_license(errors)
    check_ci(errors)
    check_portable_scripts(errors)
    check_scraping(ROOT, errors)
    check_links(errors)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"ok {len(EXPECTED)} skills, {len(PLUGINS)} plugins")
    return 0


if __name__ == "__main__":
    sys.exit(main())
