"""Draw a picture from objects, so that a thing looks like what it is."""

from __future__ import annotations

from dataclasses import dataclass

from canvas import DARK, INKS, MIN_SIZE, Canvas, color, within
from svg import around, inside, text_height, text_width

# Names closer than this belong to one row. Two rows of text need at least 20 px.
SAME_ROW = 14


@dataclass
class Name:
    """A label under an object, with its place in the lists of the canvas."""

    x: float
    y: float
    label: str
    item: int
    text: int
    solids: int


class Scene(Canvas):
    """A canvas with ready objects."""

    def __init__(self, unique: str) -> None:
        super().__init__(unique)
        self._names: list[Name] = []

    # Objects. The label goes under the object, or on its front when the object has one.

    def _under(self, x: float, y: float, label: str) -> None:
        if label:
            y += 16
            self._names.append(
                Name(x, y, label, len(self.items), len(self.texts), len(self.solids))
            )
            self.text(x, y + 10 * label.count("\n"), label, 16, bold=True)

    def align(self) -> None:
        """Put the names of one row on one line, although the objects differ in height."""
        row: list[Name] = []
        for name in sorted(self._names, key=lambda name: name.y):
            if row and name.y - row[0].y > SAME_ROW:
                self._lower(row)
                row = []
            row.append(name)
        self._lower(row)

    def _lower(self, row: list[Name]) -> None:
        for name in row:
            down = row[-1].y - name.y
            if not down:
                continue
            (left, top, right, low), text = self.texts[name.text]
            rect = (left, top + down, right, low + down)
            self.texts[name.text] = (rect, text)
            self.covered.append(rect)
            y = row[-1].y + 10 * name.label.count("\n")
            self.items[name.item] = self._text(
                name.x, y, name.label, 16, color("ink"), True, False, "middle"
            )
            corners = [(x, y) for x in (left, right) for y in rect[1::2]]
            if any(
                any(within(at, outline) for at in corners)
                or any(inside(at, rect) for at in outline)
                for outline, _ in self.solids[name.solids :]
            ):
                self.problems.append(
                    f"an object covers {text!r}. Leave more room under the row"
                )

    def block(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        tone: str,
        label: str,
        *,
        side: int = 1,
        upright: bool = False,
    ) -> None:
        """Draw a flat block. Its width shows what stands on it, so stack them close."""
        self.rect(x, y, w, h, tone, side, 5)
        ink = "white" if tone in DARK and side else "ink"
        long, across = (h, w) if upright else (w, h)
        wide, tall = text_width(label, 17), text_height(label, 17)
        if wide > long - 8 or tall > across - 4:
            self.problems.append(
                f"{label!r} does not fit in its block. Make the block bigger or the label shorter"
            )
        if not upright:
            self.text(x, y, label, 17, ink, bold=True)
            return
        self.texts.append((around((x, y), tall, wide), label))
        words = self._text(0, 0, label, 17, color(ink), True, False, "middle")
        self.items.append(f'<g transform="translate({x} {y}) rotate(-90)">{words}</g>')

    def bracket(self, x: float, y: float, w: float, label: str) -> None:
        """Name everything under a horizontal bracket."""
        ends = [
            (x - w / 2, y + 14),
            (x - w / 2, y),
            (x + w / 2, y),
            (x + w / 2, y + 14),
        ]
        self.line(ends, "blue", 5, square=True)
        self.text(x, y - 22, label, 18, bold=True)

    def slab(
        self,
        x: float,
        y: float,
        tone: str,
        label: str = "",
        w: float = 224,
        depth: float = 88,
        h: float = 38,
    ) -> None:
        """Draw a flat block. Stack them from the bottom, one every h px, for layers."""
        a, d = w / 2, depth / 2
        top, low = y - h / 2, y + h / 2
        self.shape([(x - a, top), (x, top + d), (x, low + d), (x - a, low)], tone, 1)
        self.shape([(x + a, top), (x, top + d), (x, low + d), (x + a, low)], tone, 2)
        self.shape([(x, top - d), (x + a, top), (x, top + d), (x - a, top)], tone, 0)
        if label:
            size = min(18, h * 0.5)
            if size < MIN_SIZE or text_width(label, size) > a:
                self.problems.append(
                    f"{label!r} does not fit on its slab. Make the slab bigger or the word shorter"
                )
            self.texts.append((around((x - a / 2, y + d / 2), a, size), label))
            ink = INKS["white"] if tone in DARK else INKS["ink"]
            words = self._text(0, 0, label, size, ink, True, False, "middle")
            self.items.append(
                f'<g transform="matrix(1 {d / a:.3f} 0 1 {x - a / 2:.1f} {y + d / 2:.1f})">{words}</g>'
            )

    def cube(
        self, x: float, y: float, tone: str, size: float = 48, label: str = ""
    ) -> None:
        self.slab(x, y, tone, "", size, size * 0.5, size * 0.55)
        self._under(x, y + size * 0.55, label)

    def cylinder(
        self,
        x: float,
        y: float,
        tone: str,
        w: float = 100,
        h: float = 90,
        label: str = "",
    ) -> None:
        """Draw a database, a tank or a bucket."""
        r = w * 0.16
        self.covered.append(around((x, y), w, h + r))
        self._hide(around((x, y), w, h - r), color(tone))
        left, right, top, low = (
            x - w / 2,
            x + w / 2,
            y - h / 2 + r / 2,
            y + h / 2 - r / 2,
        )
        self.items.append(
            f'<path d="M{left} {top}V{low}A{w / 2} {r} 0 0 0 {right} {low}V{top}Z" fill="{color(tone)}"/>'
            f'<ellipse cx="{x}" cy="{top}" rx="{w / 2}" ry="{r}" fill="{color(tone, 0)}"/>'
        )
        if label:
            self.text(
                x, y + r * 0.7, label, 16, "white" if tone in DARK else "ink", bold=True
            )

    def sheet(
        self,
        x: float,
        y: float,
        tone: str = "gray",
        w: float = 60,
        h: float = 76,
        *,
        blank: bool = False,
        label: str = "",
    ) -> None:
        """Draw a document with a folded corner, blank when another object lies on it."""
        left, right, t, b, f = x - w / 2, x + w / 2, y - h / 2, y + h / 2, w * 0.28
        self.shape(
            [(left, t), (right - f, t), (right, t + f), (right, b), (left, b)], tone, 0
        )
        self.shape([(right - f, t), (right, t + f), (right - f, t + f)], tone, 2)
        for i in range(0 if blank else 3):
            self.rect(
                x - w * (0.04 if i < 2 else 0.14),
                y + h * (0.02 + 0.15 * i),
                w * (0.6 if i < 2 else 0.4),
                4,
                tone,
                2,
                2,
            )
        self._under(x, b, label)

    def screen(
        self, x: float, y: float, tone: str = "blue", w: float = 130, label: str = ""
    ) -> None:
        """Draw a laptop. Put objects on its screen by drawing them later."""
        h = w * 0.62
        self.rect(x, y - 4, w, h, "ink", 1, 8)
        self.rect(x, y - 4, w - 12, h - 12, tone, 0, 4)
        base = y + h / 2 - 4
        self.shape(
            [
                (x - w * 0.5, base),
                (x + w * 0.5, base),
                (x + w * 0.62, base + 10),
                (x - w * 0.62, base + 10),
            ],
            "gray",
            2,
        )
        self._under(x, base + 12, label)

    def phone(
        self, x: float, y: float, tone: str = "blue", h: float = 96, label: str = ""
    ) -> None:
        self.rect(x, y, h * 0.54, h, "ink", 1, 10)
        self.rect(x, y, h * 0.54 - 9, h - 18, tone, 0, 4)
        self._under(x, y + h / 2, label)

    def server(
        self, x: float, y: float, tone: str = "navy", w: float = 84, label: str = ""
    ) -> None:
        for i in range(3):
            row = y + (i - 1) * 28
            self.rect(x, row, w, 24, tone, 1, 5)
            self.circle(x - w / 2 + 13, row, 4, "white")
            self.rect(x + w * 0.12, row, w * 0.45, 4, tone, 0 if tone in DARK else 2, 2)
        self._under(x, y + 42, label)

    def person(
        self, x: float, y: float, tone: str = "navy", h: float = 84, label: str = ""
    ) -> None:
        head, wide = h * 0.2, h * 0.34
        self.circle(x, y - h / 2 + head, head, tone, 0 if tone not in DARK else 1)
        top, low = y - h * 0.04, y + h / 2
        self.covered.append((x - wide, top, x + wide, low))
        self.items.append(
            f'<path d="M{x - wide:.1f} {low:.1f}V{top + wide:.1f}A{wide:.1f} {wide:.1f} 0 0 1 {x + wide:.1f} {top + wide:.1f}V{low:.1f}Z" fill="{color(tone)}"/>'
        )
        self._under(x, low, label)

    def cloud(
        self, x: float, y: float, tone: str = "blue", w: float = 150, label: str = ""
    ) -> None:
        k = w / 150
        for dx, dy, r in ((-42, 10, 27), (-10, -10, 36), (34, 2, 30)):
            self.circle(x + dx * k, y + dy * k, r * k, tone, 0)
        self.rect(x - 2 * k, y + 20 * k, 118 * k, 34 * k, tone, 0, 17 * k)
        if label:
            self.text(x, y + 8 * k, label, 16, bold=True)

    def house(
        self,
        x: float,
        y: float,
        tone: str = "gray",
        w: float = 150,
        h: float = 100,
        label: str = "",
    ) -> None:
        """Draw a house. The roof stands above h."""
        top = y - h / 2
        self.rect(x, y, w, h, tone, 0, 2)
        self.shape(
            [(x - w * 0.58, top), (x, top - w * 0.36), (x + w * 0.58, top)], "navy"
        )
        self._under(x, y + h / 2, label)

    def parcel(
        self,
        x: float,
        y: float,
        tone: str = "yellow",
        size: float = 44,
        label: str = "",
    ) -> None:
        """Draw a package, for a task, a file or a message."""
        self.rect(x, y, size, size, tone, 1, 5)
        self.rect(x, y, size * 0.22, size, tone, 2, 0)
        self._under(x, y + size / 2, label)

    def lock(
        self,
        x: float,
        y: float,
        tone: str = "yellow",
        size: float = 48,
        *,
        open_: bool = False,
        label: str = "",
    ) -> None:
        w, h, r = size, size * 0.8, size * 0.3
        lift = size * 0.22 if open_ else 0
        top = y - h * 0.35 - lift
        self.covered.append((x - w / 2, top - r - 4, x + w / 2, y + h))
        right = top + (r * 0.3 if open_ else h * 0.4)
        self.items.append(
            f'<path d="M{x - r:.1f} {y:.1f}V{top:.1f}A{r:.1f} {r:.1f} 0 0 1 {x + r:.1f} {top:.1f}V{right:.1f}" '
            f'fill="none" stroke="{color("ink")}" stroke-width="{size * 0.12:.1f}" stroke-linecap="round"/>'
        )
        self.rect(x, y + h * 0.35, w, h, tone, 1, 7)
        self.circle(x, y + h * 0.28, size * 0.09, "ink")
        self.rect(x, y + h * 0.45, size * 0.07, size * 0.22, "ink", 1, 1)
        self._under(x, y + h * 0.75, label)

    def key(
        self,
        x: float,
        y: float,
        tone: str = "yellow",
        size: float = 64,
        label: str = "",
    ) -> None:
        r = size * 0.2
        self.circle(x - size / 2 + r, y, r * 0.75, "", 1, tone, r * 0.55)
        self.rect(x + size * 0.14, y, size * 0.66, size * 0.11, tone, 1, 2)
        for dx in (0.28, 0.42):
            self.rect(
                x + size * dx, y + size * 0.1, size * 0.08, size * 0.14, tone, 1, 1
            )
        self._under(x, y + size * 0.22, label)

    def cross(self, x: float, y: float, size: float = 22) -> None:
        a = size / 2
        self.line([(x - a, y - a), (x + a, y + a)], "red", 5)
        self.line([(x + a, y - a), (x - a, y + a)], "red", 5)

    def tick(self, x: float, y: float, size: float = 24) -> None:
        a = size / 2
        self.line(
            [(x - a, y), (x - a * 0.25, y + a * 0.7), (x + a, y - a * 0.7)],
            "green",
            5,
            square=True,
        )
