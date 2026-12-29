# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "griffe==2.5.0",
#     "grimp==3.21",
#     "jedi==0.20.2",
#     "networkx==3.4.2",
# ]
# ///
"""Analyze Python data contracts via griffe, grimp, networkx, jedi, and Tach/import-linter."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import griffe
import networkx as nx

sys.dont_write_bytecode = True

from arch_tools import (  # noqa: E402
    boundary_of,
    build_grimp,
    jedi_unread_fields,
    load_arch,
    run_arch_check,
    scan_file_ast,
    tach_exposed,
    walk_py,
)

SKIP_DIRS = {
    ".agent-runs",
    ".git",
    ".mypy_cache",
    ".next",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".worktrees",
    "__pycache__",
    "build",
    "data",
    "dist",
    "node_modules",
    "venv",
}
PYDANTIC_BASES = {"BaseModel", "BaseSettings"}
COMMON_FIELDS = {
    "id",
    "name",
    "url",
    "status",
    "reason",
    "error",
    "errors",
    "created_at",
}


def iter_griffe_classes(obj: griffe.Object) -> list[griffe.Class]:
    out: list[griffe.Class] = []
    if isinstance(obj, griffe.Class):
        out.append(obj)
    for member in obj.members.values():
        if not isinstance(member, griffe.Alias) and isinstance(
            member, (griffe.Module, griffe.Class)
        ):
            out.extend(iter_griffe_classes(member))
    return out


def load_griffe_classes(roots: list[Path], top_pkgs: list[str]) -> list[griffe.Class]:
    search = [str(r) for r in roots]
    classes: list[griffe.Class] = []
    for pkg in top_pkgs:
        try:
            loaded = griffe.load(pkg, search_paths=search, allow_inspection=False)
        except (griffe.GriffeError, ImportError) as exc:
            print(f"WARNING: package {pkg} skipped: {exc!r}", file=sys.stderr)
            continue
        if isinstance(loaded, griffe.Alias):
            continue
        classes.extend(iter_griffe_classes(loaded))
    return classes


def base_names_of(cls: griffe.Class) -> list[str]:
    return [str(b).split("[", 1)[0].rsplit(".", 1)[-1] for b in cls.bases]


def extract_griffe_fields(
    cls: griffe.Class,
) -> tuple[dict[str, str], dict[str, str], dict[str, int]]:
    own, inherited, lines = {}, {}, {}
    for name, mem in cls.members.items():
        if (
            isinstance(mem, griffe.Attribute)
            and name != "model_config"
            and not name.startswith("_")
        ):
            own[name] = str(mem.annotation) if mem.annotation is not None else "Any"
            if mem.lineno:
                lines[name] = mem.lineno
    try:
        for name, mem in cls.inherited_members.items():
            if (
                isinstance(mem, griffe.Attribute)
                and name != "model_config"
                and not name.startswith("_")
                and name not in own
            ):
                inherited[name] = (
                    str(mem.annotation) if mem.annotation is not None else "Any"
                )
    except griffe.GriffeError as exc:
        print(
            f"WARNING: {cls.path}: inherited fields incomplete: {exc!r}",
            file=sys.stderr,
        )
    return own, inherited, lines


def max_depth_from(graph: nx.DiGraph, start: str) -> int:
    best = 0
    stack: list[tuple[str, int, frozenset[str]]] = [(start, 0, frozenset({start}))]
    while stack:
        cur, depth, seen = stack.pop()
        best = max(best, depth)
        if depth < 10:
            for nxt in graph.successors(cur):
                if nxt not in seen:
                    stack.append((nxt, depth + 1, seen | {nxt}))
    return best


def analyze_repo(
    repo: Path,
    explicit: list[str],
    skip: set[str],
    module_filter: str | None,
    check_fields: bool,
    check_arch: bool,
) -> dict:
    arch_kind, arch_roots, arch_mods, tach_ifaces = load_arch(repo)
    raw_roots = (
        explicit or arch_roots or (["src"] if (repo / "src").is_dir() else ["."])
    )
    roots = [(repo / s).resolve() for s in raw_roots if (repo / s).exists()]

    src_mods, path_to_mod, syms, extra_map, serde_all = {}, {}, {}, {}, set()
    for root, path in walk_py(roots, skip):
        rel = path.relative_to(repo) if path.is_relative_to(repo) else path
        if (
            {"tests", "test"} & set(rel.parts)
            or rel.name.startswith("test_")
            or rel.name.endswith("_test.py")
        ):
            continue
        parts = list(path.relative_to(root).with_suffix("").parts)
        mod = ".".join(parts[:-1] if parts and parts[-1] == "__init__" else parts)
        if not mod:
            continue
        src_mods[mod] = path
        path_to_mod[path] = mod
        f_syms, f_extra, f_serde = scan_file_ast(path)
        syms[path] = f_syms
        extra_map.update(f_extra)
        serde_all.update(f_serde)

    top_pkgs = sorted({m.split(".")[0] for m in src_mods})
    graph, grimp_err = build_grimp(roots, top_pkgs)
    g_classes = load_griffe_classes(roots, top_pkgs)

    # Propagate Pydantic & extra_forbid transitively across class inheritance.
    cls_bases: dict[str, set[str]] = defaultdict(set)
    for cls in g_classes:
        cls_bases[cls.name].update(base_names_of(cls))
    pyd_names = set(PYDANTIC_BASES)
    while added := {
        n
        for n, bs in cls_bases.items()
        if n not in pyd_names and any(b in pyd_names for b in bs)
    }:
        pyd_names |= added
    while True:
        updated = False
        for n, bs in cls_bases.items():
            if n not in extra_map and (
                pol := next((extra_map[b] for b in bs if b in extra_map), None)
            ):
                extra_map[n] = pol
                updated = True
        if not updated:
            break

    modeled, by_short, name_mods = [], defaultdict(list), defaultdict(set)
    for cls in g_classes:
        if cls.filepath is None or isinstance(cls.filepath, list):
            continue
        fpath = Path(cls.filepath).resolve()
        mod = path_to_mod.get(fpath)
        if not mod:
            continue
        bases = base_names_of(cls)
        kind = (
            "dataclass"
            if any("dataclass" in str(d.value) for d in cls.decorators)
            else "pydantic"
            if any(b in pyd_names for b in bases)
            else "TypedDict"
            if "TypedDict" in bases
            else "NamedTuple"
            if "NamedTuple" in bases
            else "Enum"
            if any(b.endswith("Enum") for b in bases)
            else None
        )
        if kind is None:
            continue
        own, inh, flines = extract_griffe_fields(cls)
        modeled.append((mod, fpath, cls, kind, bases, own, inh, flines))
        by_short[cls.name].append(f"{mod}.{cls.name}")
        if not cls.name.startswith("_"):
            name_mods[cls.name].add(mod)

    comp: nx.DiGraph = nx.DiGraph()
    for mod, _fp, cls, _k, bases, own, inh, _fl in modeled:
        src = f"{mod}.{cls.name}"
        comp.add_node(src)
        ann_tokens = set(
            re.findall(r"\b[A-Za-z_]\w*\b", " ".join((own | inh).values()))
        ) | set(bases)
        for target in ann_tokens & set(by_short):
            if target != cls.name:
                cands = by_short[target]
                local = [t for t in cands if t.startswith(mod.rpartition(".")[0] + ".")]
                for dst in local or cands:
                    comp.add_edge(src, dst)

    importers: dict[tuple[str, str], tuple[set[str], set[str]]] = {}
    for mod, fpath, cls, *_ in modeled:
        own_b = boundary_of(mod, arch_mods)
        if graph is not None and mod in graph.modules:
            cands = set(graph.find_modules_that_directly_import(mod))
            if (pkg := mod.rpartition(".")[0]) and pkg in graph.modules:
                cands |= set(graph.find_modules_that_directly_import(pkg))
        else:
            cands = set(src_mods) - {mod}
        same_b, other_b = set(), set()
        for imp in cands:
            if (ip := src_mods.get(imp)) and ip != fpath and cls.name in syms[ip]:
                (
                    same_b if (ib := boundary_of(imp, arch_mods)) == own_b else other_b
                ).add(imp if ib == own_b else ib)
        importers[(mod, cls.name)] = (same_b, other_b)

    cross_nodes = {
        f"{m}.{c.name}" for m, _fp, c, *_ in modeled if importers[(m, c.name)][1]
    }
    owned = set(cross_nodes)
    for rid in cross_nodes:
        owned |= nx.descendants(comp, rid)

    similar: dict[tuple[str, str], list[str]] = defaultdict(list)
    rich = [
        (m, c.name, set(o | i) - COMMON_FIELDS)
        for m, _fp, c, k, _b, o, i, _fl in modeled
        if k in {"pydantic", "dataclass"}
        and not c.name.startswith("_")
        and len(set(o | i) - COMMON_FIELDS) >= 3
    ]
    for i, (m1, n1, f1) in enumerate(rich):
        for m2, n2, f2 in rich[i + 1 :]:
            if (inter := len(f1 & f2)) >= 3 and inter / min(len(f1), len(f2)) >= 0.75:
                similar[(m1, n1)].append(f"{m2}.{n2} ({inter}/{len(f1)})")
                similar[(m2, n2)].append(f"{m1}.{n1} ({inter}/{len(f2)})")

    records: list[dict] = []
    for mod, fpath, cls, kind, bases, own, inh, flines in modeled:
        b = boundary_of(mod, arch_mods)
        if module_filter and b != module_filter and not b.endswith("." + module_filter):
            continue
        nid = f"{mod}.{cls.name}"
        same_b, other_b = importers[(mod, cls.name)]
        subtree = len(nx.descendants(comp, nid))
        depth = max_depth_from(comp, nid)
        extra = extra_map.get(cls.name, "ignore") if kind == "pydantic" else None
        exposed = tach_exposed(mod, cls.name, arch_kind, tach_ifaces)
        parent_models = [x for x in bases if x in by_short and not x.startswith("_")]
        sim = similar.get((mod, cls.name), [])[:4]
        unread = (
            jedi_unread_fields(fpath, flines, b, roots, arch_mods, path_to_mod)
            if (check_fields and other_b and kind in {"pydantic", "dataclass"})
            else []
        )

        flags: list[str] = []
        if not cls.name.startswith("_") and len(name_mods[cls.name]) > 1:
            flags.append("duplicate_name")
        if sim:
            flags.append("field_overlap")
        if parent_models:
            flags.append("subclass_of_model")
        if depth >= 3 or subtree >= 10:
            flags.append("deep_chain")
        if cls.name.startswith("_"):
            flags.append("private_model")
        if not other_b and nid in owned:
            flags.append("nested_in_boundary")
        elif not other_b and not same_b:
            flags.append("unused_in_src")
        elif not other_b:
            flags.append("single_boundary_only")
        if kind == "pydantic" and extra != "forbid" and not cls.name.startswith("_"):
            flags.append("no_extra_forbid")
        if exposed is True and not other_b and nid not in owned:
            flags.append("exposed_but_unused_externally")

        records.append(
            {
                "file": fpath.relative_to(repo).as_posix()
                if fpath.is_relative_to(repo)
                else fpath.as_posix(),
                "line": cls.lineno or 0,
                "module": mod,
                "boundary": b,
                "name": cls.name,
                "kind": kind,
                "fields": own,
                "inherited_fields": inh,
                "bases": parent_models,
                "same_b": len(same_b),
                "other_b": len(other_b),
                "other_boundaries": sorted(other_b),
                "serialized": cls.name in serde_all,
                "extra_policy": extra,
                "tach_exposed": exposed,
                "nested_subtree": subtree,
                "max_chain_depth": depth,
                "unread_externally": unread,
                "similar_to": sim,
                "flags": flags,
            }
        )

    counts: dict[str, int] = defaultdict(int, total=len(records))
    for r in records:
        counts[f"kind_{r['kind']}"] += 1
        counts["cross_boundary"] += int(r["other_b"] > 0)
        for fl in r["flags"]:
            counts[f"flag_{fl}"] += 1

    return {
        "repo": str(repo),
        "module_filter": module_filter,
        "architecture": {
            "tool": arch_kind,
            "roots": [
                r.relative_to(repo).as_posix() if r.is_relative_to(repo) else str(r)
                for r in roots
            ],
            "grimp_modules": len(graph.modules) if graph else 0,
            "grimp_error": grimp_err,
            "check": run_arch_check(repo, arch_kind) if check_arch else None,
        },
        "summary": dict(counts),
        "models": records,
    }


def print_report(res: dict, flagged_only: bool) -> None:
    a, c = res["architecture"], res["summary"]
    scope = f" | Scope: {res['module_filter']}" if res["module_filter"] else ""
    print(
        f"Architecture: {a['tool'] or 'inferred'} | grimp: {a['grimp_modules']}{scope}"
    )
    if chk := a["check"]:
        print(f"Arch check ({chk['tool']}): {chk['status']} — {chk['detail']}")
    print(f"Models: {c['total']} (cross-boundary: {c['cross_boundary']})")
    flags = sorted(
        ((k[5:], v) for k, v in c.items() if k.startswith("flag_")), key=lambda x: -x[1]
    )
    if flags:
        print("Flags: " + ", ".join(f"{k}={v}" for k, v in flags))
    rows = sorted(
        (m for m in res["models"] if (m["flags"] if flagged_only else True)),
        key=lambda m: (
            0 if m["other_b"] > 0 else 1,
            -m["other_b"],
            m["file"],
            m["line"],
        ),
    )
    print(
        "\nNAME | KIND | FIELDS(+INH) | DEPTH/SUB | OTHER_B | SERDE | FLAGS | UNREAD_EXT"
    )
    for m in rows:
        nf = (
            f"{len(m['fields'])}(+{len(m['inherited_fields'])})"
            if m["inherited_fields"]
            else str(len(m["fields"]))
        )
        fl = ",".join(m["flags"]) or "-"
        unr = ",".join(m["unread_externally"]) if m["unread_externally"] else "-"
        print(
            f"{m['name']} | {m['kind']} | {nf} | {m['max_chain_depth']}/{m['nested_subtree']} | "
            f"{m['other_b']} | {int(m['serialized'])} | {fl} | {unr}"
        )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Analyze Python data contracts via griffe, grimp, networkx, and jedi."
    )
    ap.add_argument("--repo", type=Path, default=Path("."))
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument(
        "--module",
        help="Filter output to one boundary module (e.g. process or venite_scraper.process).",
    )
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--flagged-only", action="store_true")
    ap.add_argument(
        "--check-fields",
        action="store_true",
        help="Use jedi to find fields unread outside the module.",
    )
    ap.add_argument("--check-architecture", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    repo = args.repo.resolve()
    if not repo.is_dir():
        print(f"ERROR: path does not exist: {repo}", file=sys.stderr)
        return 1
    res = analyze_repo(
        repo,
        args.source,
        SKIP_DIRS | set(args.exclude),
        args.module,
        args.check_fields,
        args.check_architecture,
    )
    print(json.dumps(res, indent=2)) if args.json else print_report(
        res, args.flagged_only
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
