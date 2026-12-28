"""Draw a concept map from the center outwards as SVG."""

from __future__ import annotations

from collections.abc import Iterator
from functools import partial
from itertools import combinations, islice, permutations, product
from math import cos, dist, hypot, sin, tau

from source import Diagram
from svg import (
    GREEN,
    INK,
    QUIET,
    Picture,
    Point,
    Rect,
    along,
    apart,
    around,
    bounds,
    inside,
    text_height,
    text_width,
    wrap,
)

Rings = tuple[tuple[float, float], ...]
# How far each level lies from the center, as (across, down), from compact to roomy.
SIDE_RINGS: list[Rings] = [
    ((0, 0), (near, 205 * tall), (far, 330 * tall))
    for tall, (near, far) in product(
        (1, 1.2, 1.4), ((280, 460), (290, 520), (290, 560), (310, 590), (340, 600))
    )
]
CIRCLE_RINGS: list[Rings] = [
    ((0, 0), (300 * wide, 205 * tall), (590 * wide, 330 * tall))
    for tall, wide in product((1, 1.2, 1.4, 1.7), (0.75, 0.9, 1, 1.2, 1.5))
]
SIZES = (26, 19, 17)
LABEL = 15
TITLE = 22
# Area background and the darker shade of its title.
TINTS = (
    ("#e3eefb", "#1f4e79"),
    ("#ffecc9", "#7a4300"),
    ("#dcf1e6", "#0f4a35"),
    ("#eeeaf8", "#4b3a80"),
)
Tree = dict[str, list[str]]


class LayoutError(Exception):
    """No arrangement keeps every box and label apart."""


def draw(diagram: Diagram, unique: str, max_width: int) -> str:
    """Return SVG with the first concept in the center."""
    names = diagram.boxes
    root = next(iter(names))
    children, depth = _tree(root, diagram.links)
    if lost := [names[n] for n in names if n not in depth]:
        raise LayoutError(
            f"{', '.join(lost)}: no arrows lead there from {names[root]!r}. Point arrows away from the center"
        )
    if deep := [names[n] for n in names if depth[n] > 2]:
        raise LayoutError(
            f"{', '.join(deep)}: more than two arrows away from the center. Split the map"
        )

    # Prefer a branch per side of the center, then a full circle. Two branches on a full
    # circle face each other, so an arrow between them would cross the center. A narrower
    # sweep moves them to one side.
    tries = [(partial(_sides, root, children), SIDE_RINGS)]
    for sweep in (tau, tau * 2 / 3, tau / 2):
        tries.append((partial(_circle, root, children, sweep), CIRCLE_RINGS))
    for directions, ring_sets in tries:
        for rings in ring_sets:
            found: list[tuple[float, str]] = []
            for angles in directions():
                places = {
                    name: (
                        rings[depth[name]][0] * cos(angle),
                        rings[depth[name]][1] * sin(angle),
                    )
                    for name, angle in angles.items()
                }
                if picture := _paint(
                    diagram, children, depth, places, unique, max_width
                ):
                    found.append(picture)
            if found:
                return min(found)[1]
    hint = "Shorten the labels, remove an arrow"
    if diagram.frames:
        hint += ", or give each area one concept that the center points to"
    raise LayoutError(
        f"no arrangement within {max_width} px keeps boxes, labels and areas apart. {hint}"
    )


def _tree(root: str, links: list[tuple[str, str, str]]) -> tuple[Tree, dict[str, int]]:
    children: Tree = {root: []}
    depth, queue = {root: 0}, [root]
    for name in queue:
        for a, _, b in links:
            if a == name and b not in depth:
                depth[b] = depth[a] + 1
                children[a].append(b)
                children[b] = []
                queue.append(b)
    return children, depth


def _sides(root: str, children: Tree) -> Iterator[dict[str, float]]:
    """Yield directions with one branch to the right, left, below and above."""
    first = children[root]
    if len(first) > 4:
        return
    sides = (0, tau / 2, tau / 4, -tau / 4)[: len(first)]
    inner = product(*(permutations(children[name]) for name in first))
    for fans, order in product(islice(inner, 72), permutations(sides)):
        angles = {root: 0.0}
        for name, side, fan in zip(first, order, fans, strict=True):
            angles[name] = side
            step = tau / 4 / max(1, len(fan) - 1)
            for i, child in enumerate(fan):
                angles[child] = side + (i - (len(fan) - 1) / 2) * step
        yield angles


def _circle(root: str, children: Tree, sweep: float) -> Iterator[dict[str, float]]:
    """Yield directions that share the circle by the size of each branch."""
    first = children[root]

    def leaves(name: str) -> int:
        return sum(map(leaves, children[name])) or 1

    def walk(name: str, start: float, end: float) -> None:
        angles[name] = (start + end) / 2
        share = (end - start) / leaves(name)
        for child in children[name]:
            walk(child, start, start + share * leaves(child))
            start += share * leaves(child)

    for tilt in (0, tau / 16):
        for order in islice(permutations(first), 120):
            angles = {}
            # The biggest branch points right, because a screen has the most room there.
            biggest = max(order, key=leaves)
            before = sum(leaves(name) for name in order[: order.index(biggest)])
            children = children | {root: list(order)}
            turn = tilt - sweep * (before + leaves(biggest) / 2) / leaves(root)
            walk(root, turn, turn + sweep)
            yield angles


def _border(rect: Rect, at: Point, toward: Point) -> Point:
    """Where the line from the middle of a box leaves the box."""
    dx, dy = toward[0] - at[0], toward[1] - at[1]
    part = min(
        (rect[2] - at[0]) / abs(dx) if abs(dx) > 1e-6 else 1,
        (rect[3] - at[1]) / abs(dy) if abs(dy) > 1e-6 else 1,
    )
    length = hypot(dx, dy) or 1
    return at[0] + dx * part + 3 * dx / length, at[1] + dy * part + 3 * dy / length


def _curve(a: Point, b: Point, box_a: Rect, box_b: Rect, bend: float) -> list[Point]:
    """A line between two boxes that bows away from the center by a share of its length."""
    middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    away = hypot(*middle) or 1
    push = 2 * bend * dist(a, b) / away
    control = (middle[0] * (1 + push), middle[1] * (1 + push))
    start, end = _border(box_a, a, control), _border(box_b, b, control)
    if not bend:
        return along([start, end], 6)
    steps = [i / 40 for i in range(41)]
    return [
        (
            (1 - t) ** 2 * start[0] + 2 * t * (1 - t) * control[0] + t * t * end[0],
            (1 - t) ** 2 * start[1] + 2 * t * (1 - t) * control[1] + t * t * end[1],
        )
        for t in steps
    ]


def _paint(
    diagram: Diagram,
    children: Tree,
    depth: dict[str, int],
    places: dict[str, Point],
    unique: str,
    max_width: int,
) -> tuple[float, str] | None:
    boxes = {
        name: around(
            places[name],
            text_width(text, SIZES[depth[name]]) + 40,
            SIZES[depth[name]] * 1.25 + 24,
        )
        for name, text in diagram.boxes.items()
    }
    if not all(apart(a, b, 12) for a, b in combinations(boxes.values(), 2)):
        return None
    areas = _areas(diagram, boxes)
    if areas is None:
        return None
    frame = bounds([*boxes.values(), *areas.values()], 12)
    if frame[2] - frame[0] > max_width:
        return None

    lines: list[list[Point]] = []
    labels: list[tuple[str, Rect]] = []
    for a, text, b in diagram.links:
        text = wrap(text, LABEL, 125)
        size = text_width(text, LABEL) + 10, text_height(text, LABEL) + 4
        bends = (0,) if b in children[a] else (0.2, 0.35, 0.5, 0.1, 0)
        blocked = [rect for name, rect in boxes.items() if name not in (a, b)] + [
            rect for _, rect in labels
        ]
        for bend, spot in product(bends, (0.5, 0.4, 0.6)):
            line = _curve(places[a], places[b], boxes[a], boxes[b], bend)
            label = around(line[int(len(line) * spot)], *size)
            others = [*boxes.values(), *(rect for _, rect in labels)]
            shown = [not inside(at, label) for at in line]
            if (
                all(apart(label, rect, 4) for rect in others)
                and not any(inside(at, rect, 3) for rect in blocked for at in line)
                and not any(inside(at, label, 3) for other in lines for at in other)
                and shown[0]
                and dist(line[-1], line[len(shown) - shown[::-1].index(False) - 1]) > 22
            ):
                lines.append(line)
                labels.append((text, label))
                break
        else:
            return None

    titles = _titles(
        diagram, areas, lines, [*boxes.values(), *(rect for _, rect in labels)]
    )
    if titles is None:
        return None
    frame = bounds(
        [*boxes.values(), *areas.values(), *(rect for _, rect in labels)], 12
    )
    frame = bounds(
        [frame, *((x - 4, y - 4, x + 4, y + 4) for line in lines for x, y in line)]
    )
    if frame[2] - frame[0] > max_width:
        return None

    picture = Picture(unique)
    tints = dict(zip(diagram.frames, TINTS, strict=False))
    for name, rect in areas.items():
        picture.area(rect, tints[name][0])
        x, y, anchor = titles[name]
        picture.text((x, y), diagram.frames[name], TITLE, tints[name][1], 650, anchor)
    strong = {end for link in diagram.main for end in link}
    for (a, _, b), line, (text, label) in zip(
        diagram.links, lines, labels, strict=True
    ):
        main = (a, b) in diagram.main
        color, width = (GREEN, 5) if main else (QUIET, 1.5)
        # The line stops for its label, so the label needs no background of its own.
        shown = [not inside(at, label) for at in line]
        first, last = shown.index(False), len(shown) - shown[::-1].index(False)
        picture.arrow(line[:first], color, width, tip=False)
        picture.arrow(line[last:], color, width)
        middle = ((label[0] + label[2]) / 2, (label[1] + label[3]) / 2)
        picture.text(middle, text, LABEL, GREEN if main else INK, 600 if main else 400)
    for name, rect in boxes.items():
        fill, color = ("#dbe9f6", INK) if depth[name] == 1 else ("#f0f4f7", INK)
        if not depth[name]:
            fill, color = INK, "#ffffff"
        elif name in diagram.members:
            fill = "#ffffff"
        elif name in strong:
            fill, color = "#d9efe5", "#0f4a35"
        picture.rect(rect, fill, 12)
        picture.text(
            places[name],
            diagram.boxes[name],
            SIZES[depth[name]],
            color,
            500 if depth[name] > 1 else 600,
        )
    crossings = sum(
        min(dist(p, q) for p in one[2:-2:3] for q in two[2:-2:3]) < 12
        for one, two in combinations(lines, 2)
    )
    length = sum(dist(places[a], places[b]) for a, _, b in diagram.links)
    return length + 400 * crossings, picture.svg(frame)


def _areas(diagram: Diagram, boxes: dict[str, Rect]) -> dict[str, Rect] | None:
    areas = {}
    for area, title in diagram.frames.items():
        rect = bounds(
            [boxes[name] for name, owner in diagram.members.items() if owner == area],
            22,
        )
        width = max(rect[2] - rect[0], text_width(title, TITLE) + 60)
        middle = (rect[0] + rect[2]) / 2
        areas[area] = (middle - width / 2, rect[1] - 32, middle + width / 2, rect[3])
    if not all(apart(a, b, 16) for a, b in combinations(areas.values(), 2)):
        return None
    for name, rect in boxes.items():
        if any(
            area != diagram.members.get(name) and not apart(rect, areas[area], 16)
            for area in areas
        ):
            return None
    return areas


def _titles(
    diagram: Diagram,
    areas: dict[str, Rect],
    lines: list[list[Point]],
    taken: list[Rect],
) -> dict[str, tuple[float, float, str]] | None:
    """Put each area title in an upper corner that no arrow crosses."""
    titles = {}
    for name, (left, top, right, _) in areas.items():
        width = text_width(diagram.frames[name], TITLE)
        for x, anchor, start in (
            (left + 24, "start", left + 24),
            (right - 24, "end", right - 24 - width),
        ):
            spot = (start, top + 14, start + width, top + 42)
            if all(apart(spot, rect, 2) for rect in taken) and not any(
                inside(at, spot, 4) for line in lines for at in line
            ):
                titles[name] = (x, top + 28, anchor)
                break
        else:
            return None
    return titles
