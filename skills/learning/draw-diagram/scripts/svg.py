"""Build one SVG picture: text that wraps, boxes and arrows."""

from __future__ import annotations

import re
from html import escape
from itertools import pairwise

Point = tuple[float, float]
Rect = tuple[float, float, float, float]

FONT = "system-ui, Arial, sans-serif"
INK, QUIET, GREEN, AMBER = "#16293a", "#4a6072", "#17694c", "#8a4b00"
LINE_HEIGHT = 1.25


def text_width(text: str, size: float) -> float:
    return max(len(row) for row in text.split("\n")) * size * 0.56


def text_height(text: str, size: float) -> float:
    return (text.count("\n") + 1) * size * LINE_HEIGHT


def wrap(text: str, size: float, width: float) -> str:
    """Break the text into the fewest rows, then make the rows similar in length."""
    rows = _fill(text, size, width)
    narrow = width
    while narrow > 40 and len(_fill(text, size, narrow - 8)) == len(rows):
        narrow -= 8
        rows = _fill(text, size, narrow)
        if max(text_width(row, size) for row in rows) > narrow:
            break
    return "\n".join(rows)


def _fill(text: str, size: float, width: float) -> list[str]:
    rows: list[str] = []
    # A long name such as ready-for-human may also break after a hyphen.
    for word in re.findall(r"\s*[^\s-]*-+(?=\w)|\s*\S+?(?=\s|$|(?<=-)\w)", text):
        if rows and text_width(rows[-1] + word, size) <= width:
            rows[-1] += word
        else:
            rows.append(word.strip())
    return rows


def around(at: Point, width: float, height: float) -> Rect:
    return at[0] - width / 2, at[1] - height / 2, at[0] + width / 2, at[1] + height / 2


def bounds(rects: list[Rect], margin: float = 0) -> Rect:
    return (
        min(r[0] for r in rects) - margin,
        min(r[1] for r in rects) - margin,
        max(r[2] for r in rects) + margin,
        max(r[3] for r in rects) + margin,
    )


def apart(a: Rect, b: Rect, gap: float = 6) -> bool:
    return (
        a[2] + gap <= b[0]
        or b[2] + gap <= a[0]
        or a[3] + gap <= b[1]
        or b[3] + gap <= a[1]
    )


def inside(at: Point, rect: Rect, margin: float = 0) -> bool:
    return (
        rect[0] - margin < at[0] < rect[2] + margin
        and rect[1] - margin < at[1] < rect[3] + margin
    )


def along(points: list[Point], step: float = 8) -> list[Point]:
    """Points on the line, close enough together to notice a box in the way."""
    dense = [points[0]]
    for (x1, y1), (x2, y2) in pairwise(points):
        count = max(1, int((abs(x2 - x1) + abs(y2 - y1)) / step))
        dense += [
            (x1 + (x2 - x1) * i / count, y1 + (y2 - y1) * i / count)
            for i in range(1, count + 1)
        ]
    return dense


class Picture:
    def __init__(self, unique: str) -> None:
        self.unique = unique
        self.tips: dict[tuple[str, float], str] = {}
        self.areas: list[str] = []
        self.arrows: list[str] = []
        self.boxes: list[str] = []

    def rect(self, rect: Rect, fill: str, radius: float = 10, stroke: str = "") -> None:
        self.boxes.append(self._rect(rect, fill, radius, stroke))

    def area(self, rect: Rect, fill: str, radius: float = 24) -> None:
        self.areas.append(self._rect(rect, fill, radius, ""))

    def _rect(self, rect: Rect, fill: str, radius: float, stroke: str) -> str:
        x, y, right, bottom = rect
        edge = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
        return (
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{right - x:.0f}" height="{bottom - y:.0f}" '
            f'rx="{radius}" fill="{fill}"{edge}/>'
        )

    def text(
        self,
        at: Point,
        text: str,
        size: float,
        color: str = INK,
        weight: int = 400,
        anchor: str = "middle",
    ) -> None:
        x, middle = at
        top = middle - (text.count("\n") * size * LINE_HEIGHT) / 2 + size * 0.35
        rows = "".join(
            f'<tspan x="{x:.0f}" y="{top + i * size * LINE_HEIGHT:.0f}">{escape(row)}</tspan>'
            for i, row in enumerate(text.split("\n"))
        )
        self.boxes.append(
            f'<text font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{rows}</text>'
        )

    def arrow(
        self, points: list[Point], color: str, width: float, *, tip: bool = True
    ) -> None:
        end = ""
        if tip:
            name = self.tips.setdefault(
                (color, width), f"{self.unique}-tip{len(self.tips)}"
            )
            end = f' marker-end="url(#{name})"'
        way = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        self.arrows.append(
            f'<path d="M{way}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{end}/>'
        )

    def svg(self, frame: Rect) -> str:
        left, top, right, bottom = frame
        tips = "".join(
            f'<marker id="{name}" markerUnits="userSpaceOnUse" markerWidth="{9 + 3 * width}" '
            f'markerHeight="{9 + 3 * width}" viewBox="0 0 10 10" refX="9" refY="5" orient="auto">'
            f'<path d="M0 0L10 5L0 10Z" fill="{color}"/></marker>'
            for (color, width), name in self.tips.items()
        )
        size = f'width="{right - left:.0f}" height="{bottom - top:.0f}"'
        box = f'viewBox="{left:.0f} {top:.0f} {right - left:.0f} {bottom - top:.0f}"'
        head = f'<svg xmlns="http://www.w3.org/2000/svg" {size} {box} font-family="{FONT}"><defs>{tips}</defs>'
        return "\n".join([head, *self.areas, *self.arrows, *self.boxes, "</svg>"])
