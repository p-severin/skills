"""Draw a concept map from the centre outwards as SVG."""

from __future__ import annotations

from html import escape
from itertools import combinations, islice, permutations
from math import cos, sin, tau

Point = tuple[float, float]
Rect = tuple[float, float, float, float]

RINGS = ((0, 0), (300, 205), (590, 330))
LOOKS = (
    ("#1f4e79", "#ffffff", 24),
    ("#dbe9f6", "#132c40", 18),
    ("#f3f6f9", "#132c40", 16),
)
GAP = 6


class LayoutError(Exception):
    """No arrangement keeps every box and label apart."""


def draw(names: dict[str, str], links: list[tuple[str, str, str]], unique: str) -> str:
    """Return SVG with the first name in the centre."""
    root = next(iter(names))
    children, depth = _tree(root, links)
    if lost := [names[n] for n in names if n not in depth]:
        raise LayoutError(
            f"{', '.join(lost)}: no arrows lead there from {names[root]!r}. Point arrows away from the centre"
        )
    if deep := [names[n] for n in names if depth[n] >= len(RINGS)]:
        raise LayoutError(
            f"{', '.join(deep)}: more than two arrows away from the centre. Split the map"
        )
    for step in range(9):
        # Two branches on a full circle face each other, so an arrow between them would
        # cross the center. A narrower sweep moves them to one side.
        for sweep in (tau, tau * 2 / 3, tau / 2):
            for order in islice(permutations(children[root]), 120):
                places = _place(
                    root, children | {root: list(order)}, 1 + step / 10, sweep
                )
                if picture := _paint(names, links, depth, places, unique):
                    return picture
    raise LayoutError(
        "boxes or labels overlap in every arrangement. Shorten the labels or remove an arrow"
    )


def _tree(
    root: str, links: list[tuple[str, str, str]]
) -> tuple[dict[str, list[str]], dict[str, int]]:
    children: dict[str, list[str]] = {root: []}
    depth, queue = {root: 0}, [root]
    for name in queue:
        for a, _, b in links:
            if a == name and b not in depth:
                depth[b] = depth[a] + 1
                children[a].append(b)
                children[b] = []
                queue.append(b)
    return children, depth


def _place(
    root: str, children: dict[str, list[str]], scale: float, sweep: float
) -> dict[str, Point]:
    def leaves(name: str) -> int:
        return sum(map(leaves, children[name])) or 1

    def walk(name: str, start: float, end: float, ring: int) -> None:
        angle = (start + end) / 2
        places[name] = (
            RINGS[ring][0] * scale * cos(angle),
            RINGS[ring][1] * scale * sin(angle),
        )
        share = (end - start) / leaves(name)
        for child in children[name]:
            walk(child, start, start + share * leaves(child), ring + 1)
            start += share * leaves(child)

    places: dict[str, Point] = {}
    first = children[root]
    # The biggest branch points right, because a screen has the most room there.
    biggest = max(first, key=leaves)
    before = sum(leaves(name) for name in first[: first.index(biggest)])
    turn = -sweep * (before + leaves(biggest) / 2) / leaves(root)
    walk(root, turn, turn + sweep, 0)
    return places


def _around(at: Point, width: float, height: float) -> Rect:
    return at[0] - width / 2, at[1] - height / 2, at[0] + width / 2, at[1] + height / 2


def _apart(a: Rect, b: Rect) -> bool:
    return (
        a[2] + GAP < b[0] or b[2] + GAP < a[0] or a[3] + GAP < b[1] or b[3] + GAP < a[1]
    )


def _border(rect: Rect, at: Point, toward: Point) -> Point:
    """Where the line from the middle of a box leaves the box."""
    dx, dy = toward[0] - at[0], toward[1] - at[1]
    part = min(
        (rect[2] - at[0]) / abs(dx) if abs(dx) > 1e-6 else 1,
        (rect[3] - at[1]) / abs(dy) if abs(dy) > 1e-6 else 1,
    )
    return at[0] + dx * part, at[1] + dy * part


def _crosses(start: Point, end: Point, rect: Rect) -> bool:
    points = (
        (
            start[0] + (end[0] - start[0]) * i / 40,
            start[1] + (end[1] - start[1]) * i / 40,
        )
        for i in range(41)
    )
    return any(
        rect[0] - 2 < x < rect[2] + 2 and rect[1] - 2 < y < rect[3] + 2
        for x, y in points
    )


def _paint(
    names: dict[str, str],
    links: list[tuple[str, str, str]],
    depth: dict[str, int],
    places: dict[str, Point],
    unique: str,
) -> str | None:
    boxes = {}
    for name, text in names.items():
        size = LOOKS[depth[name]][2]
        boxes[name] = _around(
            places[name], len(text) * size * 0.58 + 40, size * 1.24 + 24
        )
    lines, labels = [], []
    for a, text, b in links:
        start = _border(boxes[a], places[a], places[b])
        end = _border(boxes[b], places[b], places[a])
        middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        lines.append((a, b, start, end))
        labels.append((text, middle, _around(middle, len(text) * 7.3 + 12, 24)))

    rects = [*boxes.values(), *(rect for _, _, rect in labels)]
    if not all(_apart(a, b) for a, b in combinations(rects, 2)):
        return None
    for i, (a, b, start, end) in enumerate(lines):
        others = [rect for name, rect in boxes.items() if name not in (a, b)]
        others += [rect for j, (_, _, rect) in enumerate(labels) if j != i]
        if any(_crosses(start, end, rect) for rect in others):
            return None

    left, top = min(r[0] for r in rects) - 12, min(r[1] for r in rects) - 12
    width, height = (
        max(r[2] for r in rects) + 12 - left,
        max(r[3] for r in rects) + 12 - top,
    )
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="{left:.0f} {top:.0f} {width:.0f} {height:.0f}" '
        'font-family="Arial, sans-serif" text-anchor="middle">'
        f'<defs><marker id="{unique}-tip" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
        '<path d="M0 0L8 4L0 8Z" fill="#6b8295"/></marker></defs>'
    )
    out = [head]
    for _, _, start, end in lines:
        out.append(
            f'<path d="M{start[0]:.0f} {start[1]:.0f}L{end[0]:.0f} {end[1]:.0f}" '
            f'stroke="#6b8295" stroke-width="1.5" marker-end="url(#{unique}-tip)"/>'
        )
    for text, at, rect in labels:
        out.append(_box(rect, "#ffffff", 0) + _text(text, at, "#33506a", 15))
    for name, rect in boxes.items():
        fill, ink, size = LOOKS[depth[name]]
        out.append(_box(rect, fill, 12) + _text(names[name], places[name], ink, size))
    return "\n".join([*out, "</svg>"])


def _box(rect: Rect, fill: str, radius: int) -> str:
    x, y, right, bottom = rect
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{right - x:.0f}" height="{bottom - y:.0f}" rx="{radius}" fill="{fill}"/>'


def _text(text: str, at: Point, ink: str, size: int) -> str:
    return f'<text x="{at[0]:.0f}" y="{at[1] + size * 0.35:.0f}" font-size="{size}" fill="{ink}">{escape(text)}</text>'
