"""Build the static import graph between local modules."""

import ast
from importlib.util import resolve_name

import networkx as nx


def longest_local(name: str, modules: set[str]) -> str | None:
    """Return the longest dotted prefix of name that is a local module."""
    parts = name.split(".")
    for end in range(len(parts), 0, -1):
        candidate = ".".join(parts[:end])
        if candidate in modules:
            return candidate
    return None


def imports(tree: ast.Module, package: str, modules: set[str]) -> list[dict]:
    """List local import targets with the line of each import statement."""
    edges = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                # Bad relative imports raise ImportError; the caller records it.
                base = resolve_name("." * node.level + base, package)
            names = [
                f"{base}.{alias.name}" if base else alias.name for alias in node.names
            ]
        else:
            continue
        for name in names:
            target = longest_local(name, modules)
            if target is not None:
                edges.add((node.lineno, target))
    return [{"line": line, "target": target} for line, target in sorted(edges)]


def analyze_graph(modules: dict[str, dict]) -> dict:
    """Add fan-in and fan-out to each module and report cycles."""
    graph = nx.DiGraph()
    graph.add_nodes_from(sorted(modules))
    for name, module in modules.items():
        for edge in module["imports"]:
            if edge["target"] != name:
                graph.add_edge(name, edge["target"])
    for name, module in modules.items():
        module["fan_in"] = graph.in_degree(name)
        module["fan_out"] = graph.out_degree(name)
    return {
        "edge_count": graph.number_of_edges(),
        "cyclic_components": sorted(
            sorted(component)
            for component in nx.strongly_connected_components(graph)
            if len(component) > 1
        ),
    }
