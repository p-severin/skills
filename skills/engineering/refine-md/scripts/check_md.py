"""Check a human-facing Markdown doc against the refine-md rules.

Usage:
    check_md.py DOC.md [--before ORIGINAL.md] [--mermaid-dir DIR]

Exit code 1 when any ERROR is found, else 0. WARN lines do not fail
the run, but each one needs a fix or a reason in the final report.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MAX_LINE = 80
MAX_WORDS = 25
MAX_BADGES = 3
MAX_PURPOSE_SENTENCES = 2

SHELL_LANGS = {"bash", "sh", "shell", "zsh", "console", "powershell", "ps1"}
FILLER = [
    "simply", "just", "basically", "obviously", "of course", "in order to",
    "please note", "note that", "it is worth", "it should be noted",
    "feel free", "easily", "this section", "as mentioned", "welcome to",
    "this repository contains", "very", "really", "actually",
    "po prostu", "w celu", "należy zauważyć", "warto zauważyć",
    "warto wspomnieć", "niniejsz", "witaj", "bardzo", "łatwo",
]
FILLER_RE = re.compile(
    r"(?<!\w)(" + "|".join(re.escape(f) for f in FILLER) + r")(?!\w)",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]"
)
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([\w+-]*)")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)")
LINK_RE = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
CODE_SPAN_RE = re.compile(r"`+([^`]+)`+")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
BADGE_RE = re.compile(r"shields\.io|badgen\.net|badge", re.IGNORECASE)
TOC_ITEM_RE = re.compile(r"^\s*([-*+]|\d+[.)])\s+\[[^\]]+\]\(#[^)]+\)\s*$")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[`A-ZĄĆĘŁŃÓŚŹŻ0-9])")

findings: list[tuple[int, str, str, str]] = []


def report(line: int, level: str, rule: str, msg: str) -> None:
    findings.append((line, level, rule, msg))


def slugify(text: str) -> str:
    """Return the GitHub anchor slug for a heading text."""
    text = CODE_SPAN_RE.sub(r"\1", text)
    text = LINK_RE.sub(r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def plain(text: str) -> str:
    """Strip Markdown syntax so only readable words remain."""
    text = IMAGE_RE.sub("", text)
    text = CODE_SPAN_RE.sub("CODE", text)
    text = LINK_RE.sub(r"\1", text)
    text = URL_RE.sub("URL", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"[*_~]", "", text).strip()


def word_count(text: str) -> int:
    return sum(1 for w in text.split() if re.search(r"\w", w))


def sentences(text: str) -> list[str]:
    return [s for s in SENTENCE_SPLIT_RE.split(plain(text)) if s.strip()]


def is_table(line: str) -> bool:
    return line.lstrip().startswith("|")


def is_badge_line(line: str) -> bool:
    rest = IMAGE_RE.sub("", line)
    rest = re.sub(r"\[\s*\]\([^)]*\)", "", rest)
    return bool(IMAGE_RE.search(line)) and not rest.strip(" []()")


def parse(lines: list[str]):
    """Split a doc into fences, headings, and prose blocks."""
    fences, headings, blocks = [], [], []
    in_fence, fence_mark, in_front, in_comment = False, "", False, False
    block: list[tuple[int, str]] = []

    def flush() -> None:
        if block:
            blocks.append(list(block))
            block.clear()

    for no, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        if no == 1 and line.strip() == "---":
            in_front = True
            continue
        if in_front:
            in_front = line.strip() not in ("---", "...")
            continue
        m = FENCE_RE.match(line)
        if in_fence:
            if line.strip().startswith(fence_mark):
                in_fence = False
            else:
                fences[-1]["body"].append((no, line))
            continue
        if m:
            flush()
            in_fence, fence_mark = True, m.group(1)
            fences.append({"line": no, "lang": m.group(2).lower(), "body": []})
            continue
        if in_comment or line.lstrip().startswith("<!--"):
            in_comment = "-->" not in line
            continue
        h = HEADING_RE.match(line)
        if h:
            flush()
            headings.append((no, len(h.group(1)), h.group(2)))
            continue
        if not line.strip() or is_table(line) or line.lstrip().startswith("<"):
            flush()
            continue
        if LIST_RE.match(line):
            flush()
        block.append((no, line))
    flush()
    return fences, headings, blocks


def check_lines(blocks, headings) -> None:
    for no, level, text in headings:
        if len("#" * level + " " + text) > MAX_LINE:
            report(no, "ERROR", "heading-length",
                   f"heading longer than {MAX_LINE} chars; shorten it")
    for block in blocks:
        for no, line in block:
            if len(line) <= MAX_LINE:
                continue
            lead = len(line) - len(line.lstrip())
            marker = LIST_RE.match(line)
            start = marker.end() if marker else lead
            if " " in line[start + 1:MAX_LINE + 1]:
                report(no, "ERROR", "line-length",
                       f"{len(line)} chars; wrap prose at {MAX_LINE}")


def check_sentences(blocks) -> None:
    for block in blocks:
        text = " ".join(LIST_RE.sub("", ln, count=1).strip("> ")
                        for _, ln in block)
        for s in sentences(text):
            n = word_count(s)
            if n > MAX_WORDS:
                report(block[0][0], "ERROR", "sentence-length",
                       f"{n} words (max {MAX_WORDS}): {s[:60]}...")


def check_text(lines, fence_lines) -> None:
    for no, line in enumerate(lines, 1):
        if no in fence_lines:
            continue
        if "—" in line:
            report(no, "ERROR", "em-dash", "replace U+2014 with '-'")
        if EMOJI_RE.search(CODE_SPAN_RE.sub("", line)):
            report(no, "ERROR", "emoji", "remove emoji")
        if is_table(line) or line.lstrip().startswith("<"):
            continue
        for m in FILLER_RE.finditer(plain(line)):
            report(no, "WARN", "filler",
                   f"'{m.group(1)}': delete it or keep it with a reason")


def check_structure(lines, fences, headings, blocks) -> None:
    h1 = [h for h in headings if h[1] == 1]
    if len(h1) > 1:
        report(h1[1][0], "ERROR", "h1", "use exactly one H1")
    prev = 0
    for no, level, _ in headings:
        if prev and level > prev + 1:
            report(no, "ERROR", "heading-skip",
                   f"H{prev} jumps to H{level}")
        prev = level
    badges = [u for ln in lines for u in IMAGE_RE.findall(ln)
              if BADGE_RE.search(u)]
    if len(badges) > MAX_BADGES:
        report(1, "ERROR", "badges",
               f"{len(badges)} badges; keep at most {MAX_BADGES}")
    for f in fences:
        if not f["lang"]:
            report(f["line"], "ERROR", "fence-lang",
                   "add a language tag to the code fence")
        if f["lang"] in SHELL_LANGS:
            for no, ln in f["body"]:
                if re.match(r"\s*[$>]\s", ln):
                    report(no, "ERROR", "prompt",
                           "remove '$ ' prompt; commands must paste as-is")
    toc_run = 0
    for no, line in enumerate(lines, 1):
        toc_run = toc_run + 1 if TOC_ITEM_RE.match(line) else 0
        if toc_run == 3:
            report(no, "ERROR", "toc",
                   "remove hand-written TOC; GitHub renders an outline")
    if not h1:
        report(1, "WARN", "h1", "no H1; add a title unless a parent "
               "page names this doc")
        return
    nxt = [b for b in blocks if b[0][0] > h1[0][0]
           and not all(is_badge_line(ln) for _, ln in b)]
    starts = sorted([h[0] for h in headings if h[0] > h1[0][0]]
                    + [f["line"] for f in fences if f["line"] > h1[0][0]]
                    + [no for no, ln in enumerate(lines, 1)
                       if no > h1[0][0] and is_table(ln)])
    first = nxt[0] if nxt else None
    if (first is None or (starts and starts[0] < first[0][0])
            or LIST_RE.match(first[0][1])):
        report(h1[0][0], "ERROR", "purpose",
               "put a 1-2 sentence purpose paragraph right under the H1")
        return
    n = len(sentences(" ".join(ln.strip("> ") for _, ln in first)))
    if n > MAX_PURPOSE_SENTENCES:
        report(first[0][0], "ERROR", "purpose",
               f"purpose has {n} sentences; keep "
               f"{MAX_PURPOSE_SENTENCES} or fewer")


def repo_root(path: Path) -> Path:
    for parent in [path.parent, *path.parent.parents]:
        if (parent / ".git").exists():
            return parent
    return path.parent


def anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8").splitlines()
    _, heads, _ = parse(text)
    seen: dict[str, int] = {}
    out = set()
    for _, _, h in heads:
        slug = slugify(h)
        count = seen.get(slug, 0)
        out.add(slug if count == 0 else f"{slug}-{count}")
        seen[slug] = count + 1
    for line in text:
        out.update(re.findall(r'(?:id|name)="([^"]+)"', line))
    return out


def check_links(path: Path, lines, fence_lines) -> None:
    root = repo_root(path)
    for no, line in enumerate(lines, 1):
        if no in fence_lines:
            continue
        targets = [t for _, t in LINK_RE.findall(line)]
        targets += IMAGE_RE.findall(line)
        for t in targets:
            if re.match(r"[a-z]+:", t):
                continue
            file_part, _, frag = t.partition("#")
            if file_part:
                base = root if file_part.startswith("/") else path.parent
                target = (base / file_part.lstrip("/")).resolve()
            else:
                target = path.resolve()
            if not target.exists():
                report(no, "ERROR", "link", f"missing target: {t}")
            elif frag and target.suffix == ".md" and frag not in anchors(target):
                report(no, "ERROR", "anchor", f"missing anchor: {t}")


def tokens(lines, fences) -> list[tuple[int, str]]:
    """Return facts that a rewrite must keep: code, commands, URLs."""
    out = []
    fence_lines = {no for f in fences for no, _ in f["body"]}
    for no, line in enumerate(lines, 1):
        if no in fence_lines:
            continue
        out += [(no, c.strip()) for c in CODE_SPAN_RE.findall(line)]
        out += [(no, t) for _, t in LINK_RE.findall(line)]
        out += [(no, u.rstrip(".,")) for u in URL_RE.findall(line)]
    for f in fences:
        for no, ln in f["body"]:
            cmd = re.sub(r"\s+#\s.*$", "", ln).strip()
            if cmd and not cmd.startswith("#"):
                out.append((no, cmd))
    return out


def prose_words(blocks) -> int:
    return sum(word_count(plain(ln)) for b in blocks for _, ln in b)


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a doc for refine-md.")
    ap.add_argument("doc", type=Path)
    ap.add_argument("--before", type=Path,
                    help="original doc; reports word delta and dropped facts")
    ap.add_argument("--mermaid-dir", type=Path,
                    help="write each mermaid block to DIR/diagram-N.mmd")
    args = ap.parse_args()

    lines = args.doc.read_text(encoding="utf-8").splitlines()
    fences, headings, blocks = parse(lines)
    fence_lines = {f["line"] for f in fences}
    fence_lines |= {no for f in fences for no, _ in f["body"]}
    fence_lines |= {no + 1 for f in fences for no, _ in f["body"][-1:]}

    check_lines(blocks, headings)
    check_sentences(blocks)
    check_text(lines, fence_lines)
    check_structure(lines, fences, headings, blocks)
    check_links(args.doc, lines, fence_lines)

    if args.before:
        old = args.before.read_text(encoding="utf-8").splitlines()
        o_fences, _, o_blocks = parse(old)
        # Tables escape pipes as \|; compare the unescaped text.
        text = "\n".join(lines).replace("\\|", "|")
        before, after = prose_words(o_blocks), prose_words(blocks)
        delta = (after - before) * 100 // max(before, 1)
        print(f"prose words: {before} -> {after} ({delta:+d}%)")
        seen = set()
        for no, tok in tokens(old, o_fences):
            if tok not in text and tok not in seen:
                seen.add(tok)
                report(0, "WARN", "dropped",
                       f"{args.before.name}:{no} `{tok}` is gone; "
                       "log it in the fact ledger with a reason")

    mermaid = [f for f in fences if f["lang"] == "mermaid"]
    if args.mermaid_dir and mermaid:
        args.mermaid_dir.mkdir(parents=True, exist_ok=True)
        for i, f in enumerate(mermaid, 1):
            out = args.mermaid_dir / f"diagram-{i}.mmd"
            out.write_text("\n".join(ln for _, ln in f["body"]) + "\n",
                           encoding="utf-8")
            print(f"mermaid: line {f['line']} -> {out}")

    for no, level, rule, msg in sorted(findings):
        loc = f"{args.doc}:{no}" if no else str(args.doc)
        print(f"{loc}: {level} [{rule}] {msg}")
    print("commands:")
    for f in fences:
        if f["lang"] in SHELL_LANGS:
            for no, ln in f["body"]:
                cmd = ln.strip()
                if cmd and not cmd.startswith("#"):
                    print(f"  {no}: {cmd}")
    errors = sum(1 for f in findings if f[1] == "ERROR")
    warns = sum(1 for f in findings if f[1] == "WARN")
    print(f"{errors} error(s), {warns} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
