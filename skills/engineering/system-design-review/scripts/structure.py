"""Find Python modules and measure their structure without importing them."""

import ast
import os
import tokenize
from pathlib import Path

from radon.complexity import cc_visit_ast

EXCLUDED = {
    ".git",
    ".venv",
    "venv",
    ".tox",
    ".nox",
    "__pycache__",
    "node_modules",
    "site-packages",
    "build",
    "dist",
}


def discover(root: Path) -> dict[str, Path]:
    """Map dotted module names to files below one import root."""
    modules: dict[str, Path] = {}
    for directory, folders, files in os.walk(root):
        folders[:] = sorted(
            name
            for name in folders
            if name not in EXCLUDED and not name.startswith(".")
        )
        for filename in sorted(files):
            path = Path(directory) / filename
            if path.suffix != ".py" or path.is_symlink():
                continue
            parts = list(path.relative_to(root).with_suffix("").parts)
            if parts[-1] == "__init__":
                parts.pop()
            if not parts or not all(part.isidentifier() for part in parts):
                continue
            modules[".".join(parts)] = path
    return modules


def inspect_module(path: Path) -> tuple[ast.Module, dict]:
    with tokenize.open(path) as source_file:
        source = source_file.read()
    tree = ast.parse(source, filename=str(path))
    definitions = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]
    return tree, {
        "lines": len(source.splitlines()),
        "definitions": len(definitions),
        "public_definitions": [
            {"name": node.name, "line": node.lineno}
            for node in definitions
            if not node.name.startswith("_")
        ],
        "complexity": sorted(
            (
                {
                    "name": getattr(block, "fullname", block.name),
                    "line": block.lineno,
                    "value": block.complexity,
                }
                for block in cc_visit_ast(tree)
            ),
            key=lambda item: (-item["value"], item["line"]),
        ),
    }
