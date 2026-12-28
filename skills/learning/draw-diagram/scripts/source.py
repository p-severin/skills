"""Read a diagram source file and check the rules a machine can check."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

MAX_BOXES = 12
MAX_BOX_CHARS = 50
MAX_CONCEPT_WORDS = 3
KINDS = ("steps", "messages", "map")

NOTE = re.compile(r"%%\s*(\w+):\s*(.+)")
BOX = re.compile(r'(\w+)(?:\["([^"]+)"\])?')
ARROW = re.compile(r"\s*-->(?:\|([^|]+)\|)?\s*")
FRAME = re.compile(r'subgraph\s+(\w+)\["([^"]+)"\]')
CLASS = re.compile(r"class\s+([\w,]+)\s+(ok|stop|ask)")
PERSON = re.compile(r"participant\s+(\w+)(?:\s+as\s+(.+))?")
MESSAGE = re.compile(r"(\w+)\s*--?>>\s*(\w+)\s*:\s*(.+)")
BLOCK = re.compile(r"(?:alt|else|opt|loop)\s+\S.*|end")


@dataclass
class Diagram:
    path: Path
    text: str
    kind: str = ""
    title: str = ""
    note: str = ""
    boxes: dict[str, str] = field(default_factory=dict)
    frames: dict[str, str] = field(default_factory=dict)
    links: list[tuple[str, str, str]] = field(default_factory=list)
    questions: set[str] = field(default_factory=set)
    errors: list[str] = field(default_factory=list)


def read(path: Path) -> Diagram:
    diagram = Diagram(path, path.read_text(encoding="utf-8"))
    header = ""
    for number, raw in enumerate(diagram.text.splitlines(), 1):
        line = raw.strip()
        if note := NOTE.fullmatch(line):
            if note[1] in ("kind", "title", "note"):
                setattr(diagram, note[1], note[2].strip())
        elif not line or line.startswith("%%"):
            continue
        elif not header:
            header = line
        elif not (_message if header == "sequenceDiagram" else _step)(diagram, line):
            diagram.errors.append(
                f"line {number}: cannot read {line!r}. Copy the syntax from SKILL.md"
            )
    _check(diagram, header)
    return diagram


def _step(diagram: Diagram, line: str) -> bool:
    if line == "end":
        return True
    if frame := FRAME.fullmatch(line):
        diagram.frames[frame[1]] = frame[2]
        return True
    if marked := CLASS.fullmatch(line):
        if marked[2] == "ask":
            diagram.questions.update(marked[1].split(","))
        return True
    parts = ARROW.split(line)
    names, labels = parts[::2], parts[1::2]
    found = [match for name in names if (match := BOX.fullmatch(name))]
    if len(found) < len(names):
        return False
    for box in found:
        if box[2]:
            diagram.boxes[box[1]] = box[2]
        elif box[1] not in diagram.frames:
            diagram.boxes.setdefault(box[1], "")
    ids = [box[1] for box in found]
    diagram.links += [
        (a, (label or "").strip(), b)
        for a, label, b in zip(ids[:-1], labels, ids[1:], strict=True)
    ]
    return True


def _message(diagram: Diagram, line: str) -> bool:
    if person := PERSON.fullmatch(line):
        diagram.boxes[person[1]] = person[2] or person[1]
        return True
    if message := MESSAGE.fullmatch(line):
        diagram.links.append((message[1], message[3], message[2]))
        return True
    return BLOCK.fullmatch(line) is not None


def _check(diagram: Diagram, header: str) -> None:
    say = diagram.errors.append
    names = diagram.boxes | diagram.frames
    if diagram.kind not in KINDS:
        say(f"add '%% kind: ' with one of {', '.join(KINDS)}")
    expected = "sequenceDiagram" if diagram.kind == "messages" else "flowchart TD"
    if header != expected:
        say(f"the first line after the comments must be {expected!r}, found {header!r}")
    if not diagram.title.endswith("?"):
        say(
            "add '%% title: ' with the one question the diagram answers, ending with '?'"
        )
    if len(diagram.boxes) > MAX_BOXES:
        say(
            f"{len(diagram.boxes)} boxes, the limit is {MAX_BOXES}. Split into diagrams with one question each"
        )

    linked = {end for a, _, b in diagram.links for end in (a, b)}
    for box, label in names.items():
        if not label:
            say(f"box {box} has no text")
        if len(label) > MAX_BOX_CHARS:
            say(f"box {box} has {len(label)} characters, the limit is {MAX_BOX_CHARS}")
        if "<br" in label:
            say(f"box {box} holds a list. Give each item its own box or leave it out")
        if box in diagram.boxes and box not in linked:
            say(f"box {label!r} has no arrow")
        if box in diagram.questions and not label.endswith("?"):
            say(f"box {label!r} is a decision, so write it as a question")
    for unknown in sorted(linked - set(names)):
        say(f"{unknown} is used in an arrow but never defined")

    if diagram.kind == "steps":
        _check_steps(diagram, names)
    if diagram.kind == "map":
        for label in diagram.boxes.values():
            if len(label.split()) > MAX_CONCEPT_WORDS:
                say(
                    f"concept {label!r} is longer than {MAX_CONCEPT_WORDS} words. Name it, do not describe it"
                )
        for a, label, b in diagram.links:
            if not label:
                say(f"arrow {names.get(a)!r} to {names.get(b)!r} needs a verb")


def _check_steps(diagram: Diagram, names: dict[str, str]) -> None:
    outgoing = Counter(a for a, _, _ in diagram.links)
    for a, label, b in diagram.links:
        where = f"arrow {names.get(a)!r} to {names.get(b)!r}"
        if outgoing[a] > 1 and not label:
            diagram.errors.append(f"{where} leaves a branch, so it needs a label")
        if re.search(r"\d", label) and not re.search(r"[^\W\d_]{4,}", label):
            diagram.errors.append(
                f"{where} says only {label!r}. Move the number into a full question in a box"
            )
    for target, count in Counter(b for _, _, b in diagram.links).items():
        if count > 2:
            diagram.errors.append(
                f"{count} arrows lead to {names.get(target)!r}. Put their sources in one subgraph with one arrow"
            )
