#!/usr/bin/env python3
"""Check diagram sources and draw them as a web page or as SVG files."""

from __future__ import annotations

import argparse
import hashlib
import math
import re
import runpy
import sys
import tempfile
import traceback
import webbrowser
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True

import canvas  # noqa: E402
import chrome  # noqa: E402
import concept_map  # noqa: E402
import road  # noqa: E402
import scene  # noqa: E402
import source  # noqa: E402

# Wider pictures shrink on a laptop until 16 px text is hard to read.
MAX_WIDTH = 1200
STYLE = """
body{font:16px/1.5 system-ui,sans-serif;color:#142d40;background:#fff;margin:0 auto;width:min(1240px,94%);padding:28px 0 48px}
section+section{margin-top:56px;padding-top:32px;border-top:1px solid #dfe6ea}
h1{font-size:clamp(23px,3vw,30px);line-height:1.2;letter-spacing:-.03em;margin:0 0 6px;text-wrap:balance}
p{margin:0;color:#435b6c;max-width:70ch;text-wrap:pretty}
figure{margin:20px 0 0;overflow-x:auto}
svg{display:block;margin:auto;flex:none}
button{position:fixed;right:20px;bottom:20px;width:44px;height:44px;border:0;border-radius:22px;background:#e3edf5;color:#16293a;font-size:16px;cursor:pointer}
.still circle{animation-play-state:paused!important}
@media (prefers-reduced-motion:reduce){button{display:none}}
"""


def fingerprint(diagram: source.Diagram) -> str:
    return hashlib.sha256(diagram.text.encode()).hexdigest()[:12]


def picture(diagram: source.Diagram, unique: str) -> str:
    """Run a .py source, which draws on the scene s."""
    s = scene.Scene(unique)
    try:
        runpy.run_path(str(diagram.path), {"s": s, "math": math})
    except Exception as error:
        rows = [
            number
            for frame, number in traceback.walk_tb(error.__traceback__)
            if frame.f_code.co_filename == str(diagram.path)
        ]
        line = f"line {rows[-1]}: " if rows else ""
        raise canvas.PictureError(f"{diagram.path}: {line}{error}") from error
    if not s.items:
        raise canvas.PictureError(f"{diagram.path}: the picture is empty")
    s.align()
    if problems := s.check():
        raise canvas.PictureError(
            "\n".join(f"{diagram.path}: {problem}" for problem in problems)
        )
    return s.svg()


def draw(diagram: source.Diagram) -> str:
    # Several diagrams share one page, so their ids must differ.
    unique = f"d{fingerprint(diagram)}"
    if diagram.kind == source.PICTURE:
        svg = picture(diagram, unique)
    elif diagram.kind == "map":
        svg = concept_map.draw(diagram, unique, MAX_WIDTH)
    elif diagram.kind == "steps":
        thick = [
            i for i, (a, _, b) in enumerate(diagram.links) if (a, b) in diagram.main
        ]
        svg = road.draw(diagram, unique, MAX_WIDTH) if thick else None
        svg = svg or chrome.mermaid(diagram.text, unique, thick)
    else:
        svg = chrome.mermaid(diagram.text, unique)
    svg = re.sub(r'\srole="[^"]*"', "", svg, count=1)
    opening = f'<svg role="img" aria-label="{escape(diagram.title)}" data-source="{fingerprint(diagram)}"'
    return svg.replace("<svg", opening, 1)


def attribute(svg: str, name: str) -> str:
    found = re.search(rf'\s{name}="([^"]+)"', svg[: svg.index(">")])
    if found is None:
        raise ValueError(f"the drawing has no {name}")
    return found[1]


def size(svg: str) -> tuple[int, int]:
    return int(attribute(svg, "width")), int(attribute(svg, "height"))


def with_background(svg: str) -> str:
    """A saved file also lands on dark pages, where dark arrows would disappear."""
    head, rest = svg.split(">", 1)
    x, y, width, height = attribute(svg, "viewBox").split()
    return f'{head}><rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#ffffff"/>{rest}\n'


def page(diagrams: list[source.Diagram], pictures: list[str]) -> str:
    sections = "".join(
        f"<section><h1>{escape(d.title)}</h1><p>{escape(d.note)}</p>"
        f'<figure tabindex="0" aria-label="{escape(d.title)}">{svg}</figure></section>'
        for d, svg in zip(diagrams, pictures, strict=True)
    )
    if any("offset-path" in svg for svg in pictures):
        # Motion next to text distracts, so the reader must be able to stop it.
        sections += (
            '<button aria-label="Pause motion" aria-pressed="false" onclick="this.setAttribute('
            "'aria-pressed',document.body.classList.toggle('still'))\">&#10074;&#10074;</button>"
        )
    return (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f"<title>{escape(diagrams[0].title)}</title><style>{STYLE}</style></head><body>{sections}</body></html>"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "sources",
        nargs="+",
        type=Path,
        help=".mmd or .py files, shown on one page in this order",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--open", action="store_true", help="open the page in the browser"
    )
    mode.add_argument(
        "--svg", action="store_true", help="save NAME.svg beside each NAME.mmd"
    )
    mode.add_argument(
        "--check",
        action="store_true",
        help="only report SVG files older than their source",
    )
    args = parser.parse_args()

    if missing := [str(path) for path in args.sources if not path.is_file()]:
        parser.error(f"no such file: {', '.join(missing)}")
    diagrams = [source.read(path) for path in args.sources]
    problems = [f"{d.path}: {error}" for d in diagrams for error in d.errors]
    if args.check and not problems:
        for d in diagrams:
            saved = d.path.with_suffix(".svg")
            if (
                not saved.is_file()
                or f'data-source="{fingerprint(d)}"'
                not in saved.read_text(encoding="utf-8")
            ):
                problems.append(
                    f"{saved}: does not match {d.path.name}. Run again with --svg"
                )
    if problems or args.check:
        print("\n".join(problems) or "ok")
        return bool(problems)

    try:
        pictures = [draw(d) for d in diagrams]
        for d, svg in zip(diagrams, pictures, strict=True):
            if size(svg)[0] > MAX_WIDTH:
                advice = (
                    "Move the scenes closer or into two rows"
                    if d.kind == source.PICTURE
                    else "Split into diagrams with one question each, a shorter label may lose a condition"
                )
                problems.append(
                    f"{d.path}: {size(svg)[0]} px wide, the limit is {MAX_WIDTH}. {advice}"
                )
        if problems:
            print("\n".join(problems))
            return 1
        folder = Path(tempfile.mkdtemp(prefix="draw-diagram-"))
        html = folder / "index.html"
        html.write_text(page(diagrams, pictures), encoding="utf-8")
        height = sum(size(svg)[1] + 180 for svg in pictures)
        chrome.screenshot(html, folder / "preview.png", 1280, height)
    except (
        chrome.SetupError,
        concept_map.LayoutError,
        canvas.PictureError,
        OSError,
    ) as error:
        print(error)
        return 1
    print(f"page: {html}\npreview: {folder / 'preview.png'}")
    if args.svg:
        for d, svg in zip(diagrams, pictures, strict=True):
            saved = d.path.with_suffix(".svg")
            saved.write_text(with_background(svg), encoding="utf-8")
            print(f"svg: {saved}")
    if args.open:
        webbrowser.open(html.as_uri())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
