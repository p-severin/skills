#!/usr/bin/env python3
"""Check a decision written in HTML, put it in the page layout and show it."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import webbrowser
from html.parser import HTMLParser
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SIZE = "1200,960"
BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
)
# The user reads the whole page in under 1 minute.
MOST_WORDS = {"h1": 12, "problem": 40, "h2": 14, "h3": 10, "gain": 14, "loss": 14}
VOID = {"br", "img", "hr", "meta", "link", "input", "wbr"}


class Decision(HTMLParser):
    """Collect the text of each part and count the drawings."""

    def __init__(self) -> None:
        super().__init__()
        self.open: list[tuple[str, str]] = []
        self.parts: list[tuple[str, str]] = []
        self.options: list[set[str]] = []
        self.recommended: list[bool] = []
        self.has_problem_drawing = False
        self.captions: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        names = str(dict(attrs).get("class") or "").split()
        if "option" in names:
            self.options.append(set())
            self.recommended.append("recommended" in names)
        if tag == "svg" and self._inside("option"):
            self.options[-1].add("svg")
        elif tag == "svg" and self._inside("problem"):
            self.has_problem_drawing = True
        part = self._part(tag, names)
        if part:
            self.parts.append((part, ""))
            if self._inside("option"):
                self.options[-1].add(part)
        if tag not in VOID:
            self.open.append((tag, part or " ".join(names)))

    def handle_endtag(self, tag: str) -> None:
        while self.open and self.open.pop()[0] != tag:
            pass

    def handle_data(self, data: str) -> None:
        tags = {tag for tag, _ in self.open}
        names = {name for _, name in self.open}
        # A label such as "You gain" or "Recommended" is not part of the sentence.
        if (
            self.parts
            and not tags & {"svg", "b", "small"}
            and self.parts[-1][0] in names
        ):
            part, text = self.parts[-1]
            self.parts[-1] = (part, text + data)
        elif data.strip() and not tags & {"svg", "b", "small", "h1", "h2", "h3"}:
            self.captions.append(data.strip())

    def _inside(self, name: str) -> bool:
        return any(name in names.split() for _, names in self.open)

    def _part(self, tag: str, names: list[str]) -> str:
        if tag in ("h1", "h2", "h3"):
            return tag
        if tag == "p" and self._inside("problem"):
            return "problem-text"
        return next((name for name in ("gain", "loss") if name in names), "")


def problems(html: str) -> list[str]:
    """Return what stops the user from understanding the decision at a glance."""
    page = Decision()
    page.feed(html)
    found = []
    kinds = [part for part, _ in page.parts]
    for part, name in (("h1", "the problem"), ("h2", "the question")):
        if kinds.count(part) != 1:
            found.append(f"<{part}> must appear once, with {name}")
    if "problem-text" not in kinds or not page.has_problem_drawing:
        found.append('class="problem" needs a <p> and an <svg>')
    if not 2 <= len(page.options) <= 3:
        found.append(f"use 2 or 3 options, found {len(page.options)}")
    for number, parts in enumerate(page.options, start=1):
        missing = sorted({"h3", "svg", "gain", "loss"} - parts)
        if missing:
            found.append(f"option {number} has no {', '.join(missing)}")
    if page.recommended.count(True) != 1 or not page.recommended[0]:
        found.append('mark only the first option as class="option recommended"')
    found += [f'delete the caption: "{text}"' for text in page.captions]
    for part, text in page.parts:
        most = MOST_WORDS[part.removesuffix("-text")]
        words = len(text.split())
        if words > most:
            found.append(f'{words} words, at most {most}: "{" ".join(text.split())}"')
    return found


def screenshot(page: Path, preview: Path) -> bool:
    """Save what the user will see. Return False if there is no browser."""
    candidates = [os.environ.get("CHROME_PATH") or "", *BROWSERS]
    browser = next((path for path in map(shutil.which, candidates) if path), None)
    if browser is None:
        return False
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        options = ["--headless", "--disable-gpu", "--hide-scrollbars"]
        options += [f"--user-data-dir={profile}", f"--window-size={SIZE}"]
        command = [browser, *options, f"--screenshot={preview}", page.as_uri()]
        subprocess.run(command, capture_output=True, timeout=90, check=False)
    return preview.exists()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="copy of assets/decision.html")
    parser.add_argument("--open", action="store_true", help="show it to the user")
    args = parser.parse_args()
    html = args.source.read_text(encoding="utf-8")
    found = problems(html)
    if found:
        print("\n".join(f"error: {line}" for line in found), file=sys.stderr)
        return 1

    css = (ASSETS / "decision.css").read_text(encoding="utf-8")
    symbols = (ASSETS / "symbols.svg").read_text(encoding="utf-8")
    page = args.source.resolve().with_suffix(".page.html")
    head = '<!doctype html><meta charset="utf-8"><title>Decision</title>'
    page.write_text(f"{head}<style>{css}</style>{symbols}{html}", encoding="utf-8")
    preview = page.with_suffix(".png")
    preview.unlink(missing_ok=True)
    print(f"page: {page}")
    if screenshot(page, preview):
        print(f"preview: {preview}")
    else:
        print("preview: none, install Chrome or set CHROME_PATH")
    if args.open:
        webbrowser.open(page.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
