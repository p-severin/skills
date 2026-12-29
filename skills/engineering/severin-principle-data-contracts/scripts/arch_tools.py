"""Architecture config, grimp import graph, and jedi field-reference helpers."""

from __future__ import annotations

import ast
import configparser
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import grimp
import jedi
from grimp.exceptions import GrimpException

EXTRA_RE = re.compile(r"extra\s*=\s*['\"](forbid|ignore|allow)['\"]")
SERDE_TOKENS = (
    "model_validate",
    "model_validate_json",
    "model_dump",
    "model_dump_json",
    "TypeAdapter",
    "asdict",
    "response_model",
)


def load_arch(
    repo: Path,
) -> tuple[str | None, list[str], list[str], list[tuple[list[str], list[str]]]]:
    if (tach := repo / "tach.toml").is_file():
        data = tomllib.loads(tach.read_text(encoding="utf-8"))
        roots = [str(r) for r in data.get("source_roots", [])]
        mods = sorted(
            (str(m["path"]) for m in data.get("modules", []) if "path" in m),
            key=len,
            reverse=True,
        )
        ifaces = [
            ([str(s) for s in i["from"]], [str(e) for e in i["expose"]])
            for i in data.get("interfaces", [])
            if i.get("from") and i.get("expose")
        ]
        return "tach", roots, mods, ifaces
    if (pyp := repo / "pyproject.toml").is_file():
        il = (
            tomllib.loads(pyp.read_text(encoding="utf-8"))
            .get("tool", {})
            .get("importlinter", {})
        )
        if isinstance(il, dict) and il:
            raw = il.get("root_packages") or (
                [il["root_package"]] if "root_package" in il else []
            )
            return (
                "import-linter",
                [],
                sorted((str(p) for p in raw), key=len, reverse=True),
                [],
            )
    if (ini := repo / ".importlinter").is_file():
        cp = configparser.ConfigParser()
        cp.read(ini, encoding="utf-8")
        if cp.has_section("importlinter"):
            raw = cp.get("importlinter", "root_packages", fallback="") or cp.get(
                "importlinter", "root_package", fallback=""
            )
            mods = sorted(
                (x.strip() for x in raw.splitlines() if x.strip()),
                key=len,
                reverse=True,
            )
            return "import-linter", [], mods, []
    return None, [], [], []


def walk_py(roots: list[Path], skip: set[str]) -> list[tuple[Path, Path]]:
    found, seen = [], set()
    for root in roots:
        if not root.exists():
            continue
        for dp, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in skip)
            for fn in sorted(f for f in files if f.endswith(".py")):
                p = (Path(dp) / fn).resolve()
                if p not in seen:
                    seen.add(p)
                    found.append((root, p))
    return found


def boundary_of(mod: str, declared: list[str]) -> str:
    for d in declared:
        if mod == d or mod.startswith(d + "."):
            return d
    parts = mod.split(".")
    return ".".join(parts[:2]) if len(parts) >= 2 else mod


def tach_exposed(
    mod: str, cls: str, kind: str | None, ifaces: list[tuple[list[str], list[str]]]
) -> bool | None:
    if kind != "tach":
        return None
    full = f"{mod}.{cls}"
    for sources, patterns in ifaces:
        for src in sources:
            if mod == src or mod.startswith(src + "."):
                suffix = full.removeprefix(src + ".")
                if any(
                    re.fullmatch(p, suffix) or re.fullmatch(p, cls) for p in patterns
                ):
                    return True
    return False


def scan_file_ast(path: Path) -> tuple[set[str], dict[str, str], set[str]]:
    syms, extra_map, serde_names = set(), {}, set()
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(text)
    except SyntaxError:
        return syms, extra_map, serde_names
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            syms.update(a.name for a in node.names)
        elif isinstance(node, ast.Name):
            syms.add(node.id)
        elif isinstance(node, ast.Attribute):
            syms.add(node.attr)
        elif isinstance(node, ast.ClassDef):
            for stmt in node.body:
                source = ast.unparse(stmt)
                is_config = (
                    isinstance(stmt, ast.Assign) and "model_config" in source
                ) or (isinstance(stmt, ast.ClassDef) and stmt.name == "Config")
                if is_config and (m := EXTRA_RE.search(source)):
                    extra_map[node.name] = m.group(1)
    if any(tok in text for tok in SERDE_TOKENS):
        serde_names.update(syms)
    return syms, extra_map, serde_names


def build_grimp(
    roots: list[Path], pkgs: list[str]
) -> tuple[grimp.ImportGraph | None, str | None]:
    if not pkgs:
        return None, None
    added = [str(r) for r in roots if str(r) not in sys.path]
    sys.path[:0] = added
    try:
        return grimp.build_graph(
            *pkgs, include_external_packages=False, cache_dir=None
        ), None
    except (GrimpException, ImportError, OSError, ValueError) as exc:
        return None, f"grimp unavailable: {exc}"
    finally:
        for r in added:
            if r in sys.path:
                sys.path.remove(r)


def jedi_unread_fields(
    cls_path: Path,
    own_lines: dict[str, int],
    own_boundary: str,
    roots: list[Path],
    arch_mods: list[str],
    path_to_mod: dict[Path, str],
) -> list[str]:
    if not own_lines:
        return []
    owner_root = next((r for r in roots if cls_path.is_relative_to(r)), roots[0])
    proj = jedi.Project(str(owner_root), added_sys_path=[str(r) for r in roots])
    script = jedi.Script(path=str(cls_path), project=proj)
    src_lines = cls_path.read_text(encoding="utf-8", errors="replace").splitlines()
    unread: list[str] = []
    for fname, lineno in own_lines.items():
        if lineno < 1 or lineno > len(src_lines):
            continue
        col = src_lines[lineno - 1].find(fname)
        if col < 0:
            continue
        try:
            refs = script.get_references(line=lineno, column=col)
        except Exception as exc:  # noqa: BLE001 - jedi leaks arbitrary internal errors
            print(f"WARNING: {cls_path}: {fname} not checked: {exc!r}", file=sys.stderr)
            continue
        external_hit = False
        for ref in refs:
            if not ref.module_path:
                continue
            rmod = path_to_mod.get(Path(ref.module_path).resolve())
            if rmod and boundary_of(rmod, arch_mods) != own_boundary:
                external_hit = True
                break
        if not external_hit:
            unread.append(fname)
    return unread


def run_arch_check(repo: Path, kind: str | None) -> dict[str, str | int] | None:
    if kind == "tach":
        cmd = ["tach", "check"] if shutil.which("tach") else ["uvx", "tach", "check"]
    elif kind == "import-linter":
        cmd = (
            ["lint-imports"]
            if shutil.which("lint-imports")
            else ["uvx", "--from", "import-linter", "lint-imports"]
        )
    else:
        return None
    if shutil.which(cmd[0]) is None:
        return {"tool": kind, "status": "skipped", "detail": f"{cmd[0]} not on PATH"}
    proc = subprocess.run(cmd, cwd=repo, check=False, capture_output=True, text=True)
    return {
        "tool": kind,
        "exit_code": proc.returncode,
        "status": "passed" if proc.returncode == 0 else "failed",
        "detail": (proc.stdout + proc.stderr).strip()[:300],
    }
