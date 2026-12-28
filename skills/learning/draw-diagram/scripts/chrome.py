"""Run Mermaid and take screenshots in the Chrome that is already installed."""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from svg import wrap

MERMAID = "13.0.0"
ESBUILD = "0.25.0"
MACOS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
LINUX = (
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
)
THEME = {
    "startOnLoad": False,
    "layout": "elk",
    "theme": "base",
    "themeVariables": {
        "primaryColor": "#e3edf5",
        "primaryTextColor": "#16293a",
        "primaryBorderColor": "#e3edf5",
        "lineColor": "#4a6072",
        "edgeLabelBackground": "#ffffff",
        "clusterBkg": "#f3f7fa",
        "clusterBorder": "#f3f7fa",
        "fontFamily": "system-ui, Arial, sans-serif",
        "fontSize": "16px",
        "actorBkg": "#e3edf5",
        "actorBorder": "#e3edf5",
        "signalColor": "#4a6072",
        "signalTextColor": "#16293a",
    },
    "flowchart": {
        "nodeSpacing": 22,
        "rankSpacing": 24,
        "padding": 11,
        "wrappingWidth": 260,
        "htmlLabels": False,
    },
    "sequence": {
        "mirrorActors": False,
        "messageFontSize": 16,
        "actorFontSize": 16,
        "width": 140,
        "height": 84,
        "actorMargin": 30,
    },
}
CLASSES = """
classDef ok fill:#17694c,stroke:#17694c,color:#ffffff
classDef stop fill:#ffe3b3,stroke:#ffe3b3,color:#6b3900
classDef ask fill:#ffffff,stroke:#16293a,stroke-width:1.5px
"""


class SetupError(Exception):
    """A required program is missing or failed."""


def _find() -> str:
    candidates = [os.environ.get("CHROME_PATH"), *MACOS, *map(shutil.which, LINUX)]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    raise SetupError("Chrome not found. Install Chrome or Chromium, or set CHROME_PATH")


def _run(*args: str) -> str:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        command = [
            _find(),
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={profile}",
        ]
        done = subprocess.run(
            [*command, *args], capture_output=True, text=True, timeout=90, check=False
        )
    if "Running as root" in done.stderr and done.returncode:
        raise SetupError(
            "Chrome does not start as root. Run the script as a normal user"
        )
    if done.returncode:
        raise SetupError(f"Chrome failed: {done.stderr.strip()[-500:]}")
    return done.stdout


def without_title_minimum(library: str) -> str:
    """Remove the rule that keeps a frame at least as wide as its title.

    ELK, the layout engine, applies this width as a height when a flowchart runs from
    top to bottom, so a long title leaves an empty band under the boxes. Mermaid widens
    the frame to its title without the rule.
    """
    rule = (
        r'"elk\.nodeSize\.constraints":"\[MINIMUM_SIZE\]",'
        r'"elk\.nodeSize\.minimum":`[^`]*`'
    )
    cleaned, count = re.subn(rule, "", library)
    if count != 1:
        raise SetupError(
            f"Mermaid {MERMAID} has changed. Check if frames still have an empty band, "
            "then update or delete without_title_minimum in chrome.py"
        )
    return cleaned


def _library() -> Path:
    """Bundle Mermaid once, so later runs work offline."""
    cache = (
        Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
        / "draw-diagram"
    )
    # The suffix changes with the cleaning below, so an older copy is not reused.
    bundle = cache / f"mermaid-{MERMAID}-frames.js"
    if bundle.is_file():
        return bundle
    if not shutil.which("npm"):
        raise SetupError(
            "npm not found. Install Node.js, the first run downloads Mermaid with it"
        )
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        packages = [
            f"mermaid@{MERMAID}",
            f"@mermaid-js/layout-elk@{MERMAID}",
            f"esbuild@{ESBUILD}",
        ]
        install = [
            "npm",
            "install",
            "--ignore-scripts",
            "--no-audit",
            "--no-fund",
            "--prefix",
            tmp,
            *packages,
        ]
        Path(tmp, "entry.js").write_text(
            "import mermaid from 'mermaid'\nimport elk from '@mermaid-js/layout-elk'\n"
            "mermaid.registerLayoutLoaders(elk)\nwindow.mermaid = mermaid\n"
        )
        built = Path(tmp, "bundle.js")
        bundle_it = [
            f"{tmp}/node_modules/.bin/esbuild",
            f"{tmp}/entry.js",
            "--bundle",
            "--minify",
            f"--outfile={built}",
        ]
        for command in (install, bundle_it):
            done = subprocess.run(command, capture_output=True, text=True, check=False)
            if done.returncode:
                raise SetupError(f"{command[0]} failed: {done.stderr.strip()[-500:]}")
        cleaned = without_title_minimum(built.read_text(encoding="utf-8"))
        bundle.write_text(cleaned, encoding="utf-8")
    return bundle


def _plain(text: str) -> str:
    """Write the characters that Mermaid reads as syntax as their codes.

    Without this, "Close ticket #158" loses its number and "Save; commit" fails.
    """
    return re.sub(r'[#;&<>()\[\]{}"]', lambda sign: f"#{ord(sign[0])};", text)


def fit_rows(text: str, *, flowchart: bool) -> str:
    """Break labels into rows, so that nobody has to shorten them to fit the page.

    Mermaid keeps a long label in one row, which pushes the boxes apart, and it leaves
    single words in the last row of a box.
    """

    def rows(label: str, width: int) -> str:
        return "<br/>".join(map(_plain, wrap(label.strip(), 16, width).split("\n")))

    if flowchart:
        text = re.sub(r'(?<=\[")[^"]+(?="\])', lambda box: rows(box[0], 240), text)
        return re.sub(
            r"(-->|==>)\|([^|]+)\|",
            lambda label: f"{label[1]}|{rows(label[2], 130)}|",
            text,
        )

    order = re.findall(r"(?m)^\s*participant\s+(\w+)", text)

    def message(m: re.Match[str]) -> str:
        columns = abs(order.index(m[2]) - order.index(m[3]))
        # A message to itself sets the width of the frame around it, so keep it long.
        return m[1] + rows(m[4], 170 * (columns or 2) - 20)

    text = re.sub(
        r"(?m)^(\s*participant\s+\w+\s+as\s+)(.+)$",
        lambda person: person[1] + rows(person[2], 130),
        text,
    )
    text = re.sub(
        r"(?m)^(\s*(?:alt|else|opt|loop)\s+)(\S.*)$",
        lambda block: block[1] + _plain(block[2]),
        text,
    )
    return re.sub(r"(?m)^(\s*(\w+)\s*--?>>\s*(\w+)\s*:)(.+)$", message, text)


def mermaid(text: str, name: str, thick: list[int] | None = None) -> str:
    """Return SVG drawn by Mermaid. In a flowchart, thick lists the main arrows."""
    text = fit_rows(text, flowchart=thick is not None)
    if thick is not None:
        text += CLASSES + "".join(
            f"linkStyle {i} stroke:#17694c,stroke-width:4px\n" for i in thick
        )
    # A "</script>" inside a label would otherwise end the script.
    source = json.dumps(text).replace("</", "<\\/")
    page = f"""<!doctype html><meta charset="utf-8"><body><script src="{_library().as_uri()}"></script><script>
const encode = value => btoa(String.fromCharCode(...new TextEncoder().encode(value)))
const answer = value => {{ document.body.innerHTML = '<pre>' + encode(JSON.stringify(value)) + '</pre>' }}
mermaid.initialize({json.dumps(THEME)})
mermaid.render('{name}', {source}).then(({{svg}}) => {{
  document.body.innerHTML = svg
  const element = document.querySelector('body > svg'), box = element.viewBox.baseVal
  element.setAttribute('width', Math.ceil(box.width)); element.setAttribute('height', Math.ceil(box.height))
  // Mermaid prints the keyword "alt" in the corner of a branch.
  element.querySelectorAll('.labelBox, .labelText').forEach(node => node.remove())
  // Match the look of the maps and roads: plain words on arrows and rounded boxes.
  element.querySelectorAll('rect').forEach(node => {{
    if (node.getAttribute('rx') === '6') node.setAttribute('stroke', 'none')
    else node.setAttribute('rx', node.closest('.cluster') ? 16 : 8)
  }})
  // Slide and document editors cannot read CSS variables, so write the colors out.
  const values = getComputedStyle(element)
  const plain = text => text.replace(/var\\((--[\\w-]+)(?:,[^()]*)?\\)/g, (_, key) => values.getPropertyValue(key).trim().replaceAll('"', "'"))
  let picture = new XMLSerializer().serializeToString(element)
  for (let i = 0; i < 3; i++) picture = plain(picture)
  answer({{svg: picture.replace(/ style="[^"]*"/, '')}})
}}).catch(error => answer({{error: String(error.message || error)}}))
</script></body>"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "page.html")
        path.write_text(page, encoding="utf-8")
        dom = _run("--virtual-time-budget=20000", "--dump-dom", path.as_uri())
    found = re.search(r"<pre>([A-Za-z0-9+/=]+)</pre>", dom)
    if not found:
        raise SetupError("Mermaid did not finish drawing within 20 seconds")
    answer = json.loads(base64.b64decode(found[1]))
    if "error" in answer:
        raise SetupError(f"Mermaid: {answer['error']}")
    return answer["svg"]


def screenshot(page: Path, image: Path, width: int, height: int) -> None:
    _run(
        f"--screenshot={image}",
        f"--window-size={width},{height}",
        page.resolve().as_uri(),
    )
