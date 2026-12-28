"""Draw steps along one straight main road, with the exits beside it."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations, pairwise, product

from source import Diagram
from svg import (
    AMBER,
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

SIZE = 16
LABEL = 15


@dataclass
class Exit:
    """A box beside the road, or a bare line that joins two boxes on the road."""

    name: str
    text: str
    start: float
    end: float
    depth: float
    # Links to the road: position along the road, label, and whether it leaves the road.
    ports: list[tuple[float, str, bool]] = field(default_factory=list)


def draw(diagram: Diagram, unique: str, max_width: int) -> str | None:
    """Return SVG, or None when the exits do not fit beside a straight road."""
    for down in (True, False) if diagram.down else (False, True):
        road = _Road(diagram, down)
        if road.ready and (svg := road.draw(unique)) and svg[0] <= max_width:
            return svg[1]
    return None


class _Road:
    # Inside this class a point is (along the road, away from the road).
    def __init__(self, diagram: Diagram, down: bool) -> None:
        self.diagram, self.down = diagram, down
        following = dict(diagram.main)
        starts = set(following) - set(following.values())
        self.ready = len(starts) == 1
        if not self.ready:
            return
        self.names = [starts.pop()]
        while self.names[-1] in following:
            self.names.append(following[self.names[-1]])
        self.words = {(a, b): label for a, label, b in diagram.links}
        self._place_road()
        self.ready = self.ready and self._collect_exits()

    def _place_road(self) -> None:
        d, down = self.diagram, self.down
        self.texts = {
            n: wrap(d.boxes[n], SIZE, 290 if down else 122) for n in self.names
        }
        width = max(text_width(t, SIZE) for t in self.texts.values()) + (
            44 if down else 22
        )
        height = max(text_height(t, SIZE) for t in self.texts.values()) + 30
        long, self.half = (height, width / 2) if down else (width, height / 2)
        self.spans: dict[str, tuple[float, float]] = {}
        self.frames: dict[str, tuple[float, float]] = {}
        at, before = 0.0, None
        for name in self.names:
            if before:
                label = self.words[before, name]
                at += (
                    (62 if label else 44)
                    if down
                    else max(56, text_width(label, LABEL) + 30)
                )
            frame, last = d.members.get(name), d.members.get(before or "")
            if frame != last:
                at += 34 * bool(frame) + 14 * bool(last)
                if frame in self.frames:
                    self.ready = False  # The frame leaves the road and comes back.
            size = text_height(self.texts[name], SIZE) + 34 if down else long
            self.spans[name] = (at, at + size)
            if frame:
                begin = self.frames.get(frame, (at - 34 if down else at - 14, 0))[0]
                self.frames[frame] = (begin, at + size + 14)
            at, before = at + size, name
        if any(n not in self.spans for n in d.members):
            self.ready = False

    def _collect_exits(self) -> bool:
        d = self.diagram
        on_road = self.spans | self.frames
        side = [link for link in d.links if (link[0], link[2]) not in d.main]
        self.children: dict[str, list[tuple[str, str]]] = {}
        joined: dict[str, list[tuple[str, str, bool]]] = {}
        self.exits: list[Exit] = []
        waiting = []
        for a, label, b in side:
            if a in on_road and b in on_road:
                ports = [(a, label, True), (b, "", False)]
                joined[f"{a} {b}"] = ports
            elif a in on_road or b in on_road:
                joined.setdefault(b if a in on_road else a, []).append(
                    (a if a in on_road else b, label, a in on_road)
                )
            else:
                waiting.append((a, label, b))
        for a, label, b in waiting:
            if (
                a not in joined
                or b in joined
                or any(b == c for kids in self.children.values() for c, _ in kids)
            ):
                return False
            self.children.setdefault(a, []).append((b, label))

        # Several links at one box spread out, so that their arrows stay apart.
        used: dict[str, list[tuple[str, int]]] = {}
        for name, ports in joined.items():
            for i, (at, _, _) in enumerate(ports):
                used.setdefault(at, []).append((name, i))
        for name, ports in joined.items():
            places = []
            for i, (at, label, leaves) in enumerate(ports):
                start, end = on_road[at]
                middle = (start + end) / 2
                if at in self.frames:
                    inner = [
                        self.spans[n] for n in self.names if d.members.get(n) == at
                    ]
                    if len(inner) > 1:
                        middle = (inner[-2][1] + inner[-1][0]) / 2
                order = used[at].index((name, i)) - (len(used[at]) - 1) / 2
                places.append(
                    (middle + order * (30 if self.down else 44), label, leaves)
                )
            rows = [on_road[at] for at, _, _ in ports]
            begin, finish = min(r[0] for r in rows), max(r[1] for r in rows)
            text = d.boxes.get(name, "")
            if not text:
                begin, finish = min(p[0] for p in places), max(p[0] for p in places)
                self.exits.append(Exit(name, "", begin, finish, 0, places))
                continue
            several = len({at for at, _, _ in ports}) > 1
            text, long, depth = self._exit_size(name, finish - begin if several else 0)
            middle = (begin + finish) / 2
            if not several:
                begin, finish = middle - long / 2, middle + long / 2
            self.exits.append(Exit(name, text, begin, finish, depth, places))
        return len(self.exits) <= 10

    def _exit_size(self, name: str, room: float) -> tuple[str, float, float]:
        size = self._look(name)[2]
        text = wrap(
            self.diagram.boxes[name], size, 170 if self.down else max(130, room - 40)
        )
        width, height = text_width(text, size) + 40, text_height(text, size) + 36
        return (
            (text, max(height, 60), max(width, 170))
            if self.down
            else (text, max(width, 140), max(height, 84))
        )

    def _look(self, name: str) -> tuple[str, str, int, int, str]:
        """Fill, text color, text size, weight and outline of a box."""
        beside = name not in self.spans
        look = self.diagram.looks.get(name, "")
        if look == "ok":
            return GREEN, "#ffffff", 17, 600, ""
        if look == "stop":
            return "#ffe3b3", "#6b3900", 19 if beside else SIZE, 650, ""
        if look == "ask":
            return "#ffffff", INK, SIZE, 500, INK
        return ("#edf1f4" if beside else "#e3edf5"), INK, SIZE, 500, ""

    def draw(self, unique: str) -> tuple[float, str] | None:
        best = None
        for sides in product((1, -1), repeat=len(self.exits)):
            drawn = self._arrange(sides)
            if drawn and (best is None or drawn[0] < best[0]):
                best = drawn
        if best is None:
            return None
        return self._paint(unique, *best[1:])

    def _arrange(self, sides: tuple[int, ...]):
        """Stack the exits on their sides. Return None when an arrow would cross a box."""
        exits = sorted(
            zip(self.exits, sides, strict=True),
            key=lambda pair: pair[0].end - pair[0].start,
        )
        framed = 18 if self.frames else 0
        labels = [
            text_width(label, LABEL) for e in self.exits for _, label, _ in e.ports
        ]
        labels += [
            text_width(label, LABEL)
            for kids in self.children.values()
            for _, label in kids
        ]
        gap = max(110, max(labels, default=0) + 44) if self.down else 74
        cost, rects, lines, words = 0.0, {}, [], []
        for name, (start, end) in self.spans.items():
            rects[name] = (start, -self.half, end, self.half)
        placed: dict[int, list[tuple[Exit, float]]] = {1: [], -1: []}
        for item, side in exits:
            near = self.half + framed
            for other, far in placed[side]:
                if item.start - 16 < other.end and other.start < item.end + 16:
                    if any(
                        other.start - 14 < at < other.end + 14
                        for at, _, _ in item.ports
                    ):
                        return None
                    near = max(near, far)
                    cost += 300
            near += gap if item.text else 46
            far = near + item.depth
            if kids := self.children.get(item.name):
                far = self._add_children(
                    item, kids, side, far, gap, rects, lines, words
                )
            placed[side].append((item, far))
            cost += far
            if item.text:
                rects[item.name] = (
                    item.start,
                    min(side * near, side * (near + item.depth)),
                    item.end,
                    max(side * near, side * (near + item.depth)),
                )
            self._add_links(item, side, near, lines, words)
            # Below the road there is room, and a reader looks right for what comes next.
            if side == -1 and (
                not self.down or self.diagram.looks.get(item.name) == "stop"
            ):
                cost += 200
        cost += 0.5 * abs(sum(e.depth * side for e, side in exits)) if self.down else 0
        if not self._clear(rects, lines, words):
            return None
        return cost, rects, lines, words

    def _add_links(self, item: Exit, side: int, near: float, lines, words) -> None:
        edge = side * self.half
        if not item.text:
            (a, label, _), (b, _, _) = item.ports
            lines.append(
                (
                    [
                        (a, edge),
                        (a, side * near),
                        (b, side * near),
                        (b, edge + side * 3),
                    ],
                    QUIET,
                    1.5,
                )
            )
            words.append((label, ((a + b) / 2, side * near), side, QUIET))
            return
        amber = self.diagram.looks.get(item.name) == "stop"
        color, width = (AMBER, 2.5) if amber else (QUIET, 1.5)
        for at, label, leaves in item.ports:
            ends = (
                [(at, edge), (at, side * (near - 3))]
                if leaves
                else [(at, side * near), (at, edge + side * 3)]
            )
            lines.append((ends, color, width))
            twins = [p for p in item.ports if abs(p[0] - at) < 60]
            below = len(twins) > 1 and at == max(p[0] for p in twins)
            words.append(
                (
                    label,
                    (at, side * (self.half + near) / 2),
                    1 if below or not self.down and len(twins) < 2 else -1,
                    color,
                )
            )

    def _add_children(
        self, item: Exit, kids, side: int, edge: float, gap: float, rects, lines, words
    ) -> float:
        """Put what follows an exit further out, side by side."""
        sizes = [self._exit_size(name, 0) for name, _ in kids]
        total = sum(size[1] for size in sizes) + 24 * (len(sizes) - 1)
        near = edge + gap
        at, far = (
            (item.start + item.end - total) / 2,
            near + max(size[2] for size in sizes),
        )
        for i, ((name, label), (_, long, _)) in enumerate(
            zip(kids, sizes, strict=True)
        ):
            rects[name] = (
                at,
                min(side * near, side * far),
                at + long,
                max(side * near, side * far),
            )
            out = (item.start + item.end) / 2 + (i - (len(kids) - 1) / 2) * 24
            into = at + long / 2
            stop = self.diagram.looks.get(name) == "stop"
            bend = edge + 24
            way = [
                (out, side * edge),
                (out, side * bend),
                (into, side * bend),
                (into, side * (near - 3)),
            ]
            lines.append((way, AMBER if stop else QUIET, 2.5 if stop else 1.5))
            words.append(
                (label, (into, side * (bend + near) / 2), -1, AMBER if stop else QUIET)
            )
            at += long + 24
        return far

    def _word_rect(self, label: str, at: Point, turn: int) -> Rect:
        width, height = text_width(label, LABEL), LABEL * 1.25
        if self.down:  # The label sits above or below a level line.
            return around((at[0] + turn * 15, at[1]), height, width)
        shift = turn * (width / 2 + 10)
        return around((at[0] + shift, at[1]), width, height)

    def _clear(self, rects: dict[str, Rect], lines, words) -> bool:
        if not all(apart(a, b, 14) for a, b in combinations(rects.values(), 2)):
            return False
        spots = [
            self._word_rect(label, at, turn) for label, at, turn, _ in words if label
        ]
        if not all(apart(a, b, 2) for a, b in product(spots, rects.values())):
            return False
        if not all(apart(a, b, 2) for a, b in combinations(spots, 2)):
            return False
        ways = [along(way) for way, *_ in lines]
        for way in ways:
            if any(inside(at, rect, -2) for at in way[1:-1] for rect in rects.values()):
                return False
        for (one, *_), (two, *_) in combinations(lines, 2):
            if any(_meet(p, q) for p, q in product(pairwise(one), pairwise(two))):
                return False
        return True

    def _paint(
        self, unique: str, rects: dict[str, Rect], lines, words
    ) -> tuple[float, str]:
        picture = Picture(unique)

        def turn(rect: Rect) -> Rect:
            return (rect[1], rect[0], rect[3], rect[2]) if self.down else rect

        def point(at: Point) -> Point:
            return (at[1], at[0]) if self.down else at

        used = [turn(rect) for rect in rects.values()]
        for name, (start, end) in self.frames.items():
            extra = 0 if self.down else 26
            rect = turn((start, -self.half - 18 - extra, end, self.half + 18))
            picture.area(rect, "#f3f7fa", 16)
            picture.text(
                (rect[0] + 18, rect[1] + 20),
                self.diagram.frames[name],
                LABEL,
                QUIET,
                600,
                "start",
            )
            used.append(rect)
        for a, b in pairwise(self.names):
            picture.arrow(
                [point((self.spans[a][1], 0)), point((self.spans[b][0] - 2, 0))],
                GREEN,
                5,
            )
            if label := self.words[a, b]:
                middle = (self.spans[a][1] + self.spans[b][0]) / 2 - 3
                at, anchor = (
                    ((16, middle), "start") if self.down else ((middle, -21), "middle")
                )
                picture.text(at, label, LABEL, GREEN, 600, anchor)
        for way, color, width in lines:
            picture.arrow([point(at) for at in way], color, width)
            used += [around(point(at), 6, 6) for at in way]
        for label, at, side, color in words:
            if label:
                rect = turn(self._word_rect(label, at, side))
                picture.text(
                    ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2),
                    label,
                    LABEL,
                    color,
                    600 if color == AMBER else 400,
                )
                used.append(rect)
        for name, rect in rects.items():
            fill, color, size, weight, outline = self._look(name)
            box = turn(rect)
            picture.rect(box, fill, 10, outline)
            room = box[2] - box[0] - 30
            text = self.texts.get(name) or wrap(
                self.diagram.boxes[name], size, max(room, 120)
            )
            picture.text(
                ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2),
                text,
                size if name not in self.texts else SIZE,
                color,
                weight,
            )
        frame = bounds(used, 12)
        return frame[2] - frame[0], picture.svg(frame)


def _meet(one: tuple[Point, Point], two: tuple[Point, Point]) -> bool:
    """Whether two straight pieces cross. Each piece runs along one axis."""
    a, b = (bounds([(*p, *p) for p in piece]) for piece in (one, two))
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]
