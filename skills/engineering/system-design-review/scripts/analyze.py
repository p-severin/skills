# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "networkx==3.4.2",
#     "radon==6.0.1",
# ]
# ///
"""Collect reproducible structural evidence about a Python repository.

Usage:
    uv run --script analyze.py --repo PATH --source src [--source lib]
        [--skills DIR] [--commits 100] > evidence.json

Prints JSON to stdout. Exits 1 when the evidence is incomplete; the JSON
still lists what was measured and why the rest is missing.
"""

import argparse
import json
import platform
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from dependencies import analyze_graph, imports
from history import git, inspect_history
from structure import discover, inspect_module

# The engineering group directory, where severin-principle-* skills live.
DEFAULT_SKILLS = Path(__file__).resolve().parents[2]


def discover_principles(roots: list[Path]) -> list[str]:
    return sorted(
        {
            directory.name
            for root in roots
            for directory in root.glob("severin-principle-*")
            if (directory / "SKILL.md").is_file()
        }
    )


def collect_modules(repo: Path, sources: list[str]) -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for source in sources:
        root = (repo / source).resolve()
        if not root.is_relative_to(repo) or not root.is_dir():
            raise ValueError(f"--source {source}: expected a directory inside --repo")
        for name, path in discover(root).items():
            if paths.get(name, path) != path:
                raise ValueError(f"module {name} exists in two source roots")
            paths[name] = path
    return paths


def analyze(repo: Path, sources: list[str], skills: list[Path], commits: int) -> dict:
    errors: list[str] = []
    repo = repo.resolve()
    paths = collect_modules(repo, sources)
    names = set(paths)
    modules: dict[str, dict] = {}
    for name, path in sorted(paths.items()):
        package = name if path.name == "__init__.py" else name.rpartition(".")[0]
        try:
            tree, result = inspect_module(path)
            result["imports"] = imports(tree, package, names)
        except (OSError, UnicodeError, SyntaxError, ImportError, ValueError) as error:
            errors.append(f"{path.relative_to(repo)}: {error}")
            continue
        result["path"] = path.relative_to(repo).as_posix()
        modules[name] = result
    if not paths:
        errors.append("No Python modules found in the source roots.")

    principles = discover_principles(skills)
    if not principles:
        errors.append("No severin-principle-* skills found; pass --skills.")

    revision = dirty = history = None
    try:
        top = Path(git(repo, "rev-parse", "--show-toplevel").strip()).resolve()
        revision = git(repo, "rev-parse", "HEAD").strip()
        dirty = bool(git(repo, "status", "--porcelain"))
        tracked = {path.relative_to(top).as_posix() for path in paths.values()}
        history = inspect_history(repo, tracked, commits)
    except (OSError, subprocess.CalledProcessError) as error:
        detail = getattr(error, "stderr", "") or error
        errors.append(f"Git history unavailable: {str(detail).strip()}")

    return {
        "schema_version": 1,
        "revision": revision,
        "dirty": dirty,
        "source_roots": sources,
        "tools": {
            "python": platform.python_version(),
            "networkx": version("networkx"),
            "radon": version("radon"),
        },
        "principles": principles,
        "graph": analyze_graph(modules),
        "modules": modules,
        "history": history,
        "errors": errors,
        "complete": not errors,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect structural evidence.")
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--source", required=True, action="append")
    parser.add_argument("--skills", action="append", type=Path)
    parser.add_argument("--commits", type=int, default=100)
    args = parser.parse_args()
    if args.commits < 1:
        parser.error("--commits must be positive")
    if not args.repo.is_dir():
        parser.error(f"--repo {args.repo}: not a directory")
    try:
        report = analyze(
            args.repo.resolve(),
            args.source,
            args.skills or [DEFAULT_SKILLS],
            args.commits,
        )
    except ValueError as error:
        parser.error(str(error))
    json.dump(report, sys.stdout, indent=2, sort_keys=True)
    print()
    if not report["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
