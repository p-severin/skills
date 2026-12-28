"""Shapes, lines and text of a picture, and the checks that keep it readable."""

from __future__ import annotations

import math
import re
from html import escape
from itertools import combinations, pairwise

from svg import (
    FONT,
    LINE_HEIGHT,
    Point,
    Rect,
    along,
    apart,
    around,
    bounds,
    inside,
    text_height,
    text_width,
)

MAX_WORDS = 60
MAX_LABEL_WORDS = 6
MIN_SIZE = 14
MIN_CONTRAST = 4.5
MARGIN = 16
MONO = "ui-monospace, Menlo, Consolas, monospace"
# Each tone is the lit top, the front and the shaded side of an object.
TONES = {
    "navy": ("#7d9cc0", "#4a6c94", "#3b587b"),
    "blue": ("#c3d7ec", "#a3c0de", "#8aabcd"),
    "yellow": ("#ffd98a", "#f5bd4f", "#dea336"),
    "green": ("#7cc7a8", "#1f7a59", "#17634a"),
    "red": ("#f0a08f", "#c4432b", "#9f3521"),
    "gray": ("#eef2f6", "#d5dde5", "#bcc7d2"),
}
INKS = {
    "ink": "#16293a",
    "quiet": "#51657a",
    "white": "#ffffff",
    "pale": "#f1f5f9",
    "green": "#17694c",
    "red": "#a8351f",
}
DARK = ("navy", "green", "red")


def color(name: str, side: int = 1) -> str:
    """Return the color of a tone or an ink. Side 0 is lit and side 2 is in shade."""
    if name in INKS and side == 1:
        return INKS[name]
    if name in TONES:
        return TONES[name][side]
    if name in INKS:
        return INKS[name]
    known = ", ".join(sorted({*TONES, *INKS}))
    raise ValueError(f"unknown color {name!r}. Use one of {known}")


def contrast(one: str, two: str) -> float:
    """Return the WCAG contrast of two colors, from 1 to 21."""

    def light(name: str) -> float:
        parts = [int(name[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        red, green, blue = [
            p / 12.92 if p <= 0.04 else ((p + 0.055) / 1.055) ** 2.4 for p in parts
        ]
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    low, high = sorted((light(one), light(two)))
    return (high + 0.05) / (low + 0.05)


def within(at: Point, outline: list[Point]) -> bool:
    """Tell if a point lies inside a closed outline."""
    x, y = at
    hit = False
    for (x1, y1), (x2, y2) in pairwise([*outline, outline[0]]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def touches(rect: Rect, outline: list[Point]) -> bool:
    """Tell if a closed outline lies on any part of a rectangle."""
    if apart(rect, bounds([(x, y, x, y) for x, y in outline]), 0):
        return False
    left, top, right, low = rect
    # A narrow object may lie between the corners, so test points all over.
    columns = [x for x, _ in along([(left, 0), (right, 0)], 4)]
    rows = [y for _, y in along([(0, top), (0, low)], 4)]
    return any(within((x, y), outline) for x in columns for y in rows) or any(
        inside(at, rect) for at in outline
    )


def smooth(points: list[Point]) -> list[Point]:
    """Bend a line softly through all points (Catmull-Rom)."""
    if len(points) < 3:
        return points
    ends = [points[0], *points, points[-1]]
    curve = [points[0]]
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:], strict=False):
        for step in range(1, 17):
            t = step / 16
            curve.append(
                (
                    _between(a[0], b[0], c[0], d[0], t),
                    _between(a[1], b[1], c[1], d[1], t),
                )
            )
    return curve


def _between(a: float, b: float, c: float, d: float, t: float) -> float:
    return 0.5 * (
        2 * b
        + (c - a) * t
        + (2 * a - 5 * b + 4 * c - d) * t**2
        + (3 * b - a - 3 * c + d) * t**3
    )


class PictureError(Exception):
    """The source of a picture fails or draws something hard to read."""


class Canvas:
    """A canvas without a size: the picture grows to fit what you draw.

    x goes right, y goes down. Objects are placed by their center. A later object
    covers an earlier one.
    """

    def __init__(self, unique: str) -> None:
        self.unique = unique
        self.items: list[str] = []
        self.tips: dict[str, str] = {}
        self.texts: list[tuple[Rect, str]] = []
        self.lines: list[list[Point]] = []
        self.covered: list[Rect] = []
        self.solids: list[tuple[list[Point], str]] = []
        self.moving = False
        self.problems: list[str] = []

    # Plain shapes

    def shape(
        self,
        points: list[Point],
        fill: str,
        side: int = 1,
        stroke: str = "",
        width: float = 2,
        opacity: float = 1,
    ) -> None:
        """Draw any closed outline, for an object that the list below lacks."""
        self.covered.append(bounds([(x, y, x, y) for x, y in points]))
        if opacity == 1:
            self.solids.append((points, color(fill, side)))
            self._report_covered(points)
        way = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        edge = color(stroke) if stroke else color(fill, side)
        self.items.append(
            f'<path d="M{way}Z" fill="{color(fill, side)}" stroke="{edge}" '
            f'stroke-width="{width if stroke else 1}" stroke-linejoin="round"{_see(opacity)}/>'
        )

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = "",
        side: int = 1,
        radius: float = 8,
        stroke: str = "",
        dashed: bool = False,
        opacity: float = 1,
    ) -> None:
        self.covered.append(around((x, y), w, h))
        if fill and opacity == 1:
            self._hide(around((x, y), w, h), color(fill, side))
        edge = f' stroke="{color(stroke)}" stroke-width="2"' if stroke else ""
        edge += ' stroke-dasharray="6 5"' if dashed else ""
        self.items.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{color(fill, side) if fill else "none"}"{edge}{_see(opacity)}/>'
        )

    def _hide(self, rect: Rect, fill: str) -> None:
        """Remember what a new solid object covers: lines end there, words get lost."""
        left, top, right, low = rect
        corners = [(left, top), (right, top), (right, low), (left, low)]
        self.solids.append((corners, fill))
        self.lines = [
            [at for at in line if not inside(at, rect)] for line in self.lines
        ]
        self._report_covered(corners)

    def _report_covered(self, outline: list[Point]) -> None:
        for words, text in self.texts:
            if touches(words, outline):
                self.problems.append(
                    f"an object covers {text!r}. Draw the text after it"
                )

    def circle(
        self,
        x: float,
        y: float,
        r: float,
        fill: str = "",
        side: int = 1,
        stroke: str = "",
        width: float = 2,
    ) -> None:
        self.covered.append(around((x, y), 2 * r, 2 * r))
        if fill:
            half = r * 0.8
            self._hide(around((x, y), 2 * half, 2 * half), color(fill, side))
        edge = f' stroke="{color(stroke)}" stroke-width="{width}"' if stroke else ""
        self.items.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color(fill, side) if fill else "none"}"{edge}/>'
        )

    def line(
        self,
        points: list[Point],
        ink: str = "ink",
        width: float = 2.5,
        *,
        side: int = 1,
        square: bool = False,
        dashed: bool = False,
        tip: bool = False,
        moving: bool = False,
    ) -> None:
        """Draw a line through the points, soft unless square.

        Moving dots show that something keeps flowing. They stand still for a reader
        who turned motion off.
        """
        points = points if square else smooth(points)
        self.lines.append(along(points))
        self.covered.append(bounds([(x, y, x, y) for x, y in points], width / 2))
        end = f' marker-end="url(#{self._tip(color(ink, side))})"' if tip else ""
        end += ' stroke-dasharray="2 8"' if dashed else ""
        way = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        self.items.append(
            f'<path d="{way}" fill="none" stroke="{color(ink, side)}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{end}/>'
        )
        if moving:
            self.moving = True
            length = sum(math.dist(a, b) for a, b in pairwise(points))
            count = max(1, round(length / 90))
            seconds = length / 70
            for i in range(count):
                self.items.append(
                    f'<circle class="{self.unique}-dot" r="{max(4.5, width * 0.9):.1f}" fill="{color(ink, side)}" stroke="#ffffff" stroke-width="1.5" '
                    f"style=\"offset-path:path('{way}');offset-distance:{(i + 0.5) / count:.0%};"
                    f'animation-duration:{seconds:.1f}s;animation-delay:-{seconds * i / count:.1f}s"/>'
                )

    def arrow(
        self, points: list[Point], ink: str = "ink", width: float = 2.5, **look: bool
    ) -> None:
        self.line(points, ink, width, tip=True, **look)

    def _tip(self, fill: str) -> str:
        return self.tips.setdefault(fill, f"{self.unique}-tip{len(self.tips)}")

    # Text

    def text(
        self,
        x: float,
        y: float,
        text: str,
        size: float = 16,
        ink: str = "ink",
        *,
        bold: bool = False,
        code: bool = False,
        align: str = "middle",
    ) -> None:
        """Write text with its middle at y. Align start, middle or end sets what x is."""
        width = text_width(text, size) * (1.09 if code else 1)
        left = x - {"start": 0, "middle": width / 2, "end": width}[align]
        height = text_height(text, size)
        rect = (left, y - height / 2, left + width, y + height / 2)
        self.texts.append((rect, text))
        self.covered.append(rect)
        if size < MIN_SIZE:
            self.problems.append(
                f"{text!r} is {size} px, the smallest size is {MIN_SIZE}"
            )
        middle = ((rect[0] + rect[2]) / 2, y)
        under = [fill for outline, fill in self.solids if within(middle, outline)]
        if contrast(color(ink), under[-1] if under else "#ffffff") < MIN_CONTRAST:
            self.problems.append(
                f"{text!r} is hard to read on its background. Use another ink"
            )
        self.items.append(self._text(x, y, text, size, color(ink), bold, code, align))

    def title(self, x: float, y: float, text: str) -> None:
        """Name one scene of the picture. x is the left edge of the scene."""
        self.text(x, y, text, 21, bold=True, align="start")

    def _text(
        self,
        x: float,
        y: float,
        text: str,
        size: float,
        fill: str,
        bold: bool,
        code: bool,
        align: str,
    ) -> str:
        rows = text.split("\n")
        top = y - (len(rows) - 1) * size * LINE_HEIGHT / 2 + size * 0.35
        body = "".join(
            f'<tspan x="{x:.1f}" y="{top + i * size * LINE_HEIGHT:.1f}">{escape(row)}</tspan>'
            for i, row in enumerate(rows)
        )
        family = f' font-family="{MONO}"' if code else ""
        return (
            f'<text font-size="{size}" font-weight="{650 if bold else 450}" fill="{fill}" '
            f'text-anchor="{align}"{family}>{body}</text>'
        )

    # Output

    def check(self) -> list[str]:
        """Report what makes a picture hard to read: words and collisions."""
        problems = list(self.problems)
        # An address such as 203.0.113.7 is one word for the reader.
        words = [re.findall(r"\S*\w\S*", text) for _, text in self.texts]
        if (total := sum(map(len, words))) > MAX_WORDS:
            problems.append(
                f"{total} words, the limit is {MAX_WORDS}. Show more with objects or leave a detail for the chat"
            )
        problems += [
            f"{text!r} is longer than {MAX_LABEL_WORDS} words"
            for (_, text), found in zip(self.texts, words, strict=True)
            if len(found) > MAX_LABEL_WORDS
        ]
        problems += [
            f"{a!r} and {b!r} overlap"
            for (one, a), (two, b) in combinations(self.texts, 2)
            if not apart(one, two, 0)
        ]
        for rect, text in self.texts:
            if any(inside(at, rect) for line in self.lines for at in line):
                problems.append(f"a line crosses {text!r}")
        return problems

    def svg(self) -> str:
        left, top, right, bottom = bounds(self.covered, MARGIN)
        tips = "".join(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M0 0L10 5L0 10Z" fill="{fill}"/></marker>'
            for fill, name in self.tips.items()
        )
        move = f"{self.unique}-move"
        style = (
            f"<style>@media (prefers-reduced-motion:no-preference){{.{self.unique}-dot"
            f"{{animation:{move} linear infinite}}}}@keyframes {move}{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}</style>"
            if self.moving
            else ""
        )
        w, h = math.ceil(right - left), math.ceil(bottom - top)
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="{left:.0f} {top:.0f} {w} {h}" font-family="{FONT}">{style}<defs>{tips}</defs>'
        )
        return "\n".join([head, *self.items, "</svg>"])


def _see(opacity: float) -> str:
    return f' opacity="{opacity}"' if opacity < 1 else ""
