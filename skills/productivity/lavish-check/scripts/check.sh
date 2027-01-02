#!/bin/bash
# Load a Lavish session like the user does and report unreadable content.
# Exit 0: clean. Exit 1: problems found. Exit 2: the check could not run.
set -u

url="${1:-}"
case "$url" in
http*://*/session/*) ;;
*)
    echo "Usage: check.sh <lavish session URL>" >&2
    exit 2
    ;;
esac
command -v agent-browser >/dev/null || {
    echo "ERROR agent-browser is not installed" >&2
    exit 2
}

session="lavish-check-$$"
shot="$(mktemp -d "${TMPDIR:-/tmp}/lavish-check.XXXXXX")/page.png"
browser() { agent-browser --session "$session" "$@"; }
trap 'browser close >/dev/null 2>&1' EXIT

browser open "$url" >/dev/null || exit 2
browser wait 2500 >/dev/null
browser screenshot "$shot" >/dev/null || exit 2
browser frame iframe >/dev/null || exit 2

report="$(browser eval --stdin <<'JS'
(async () => {
  await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 5000))]);
  const out = [];
  for (const f of document.fonts)
    if (f.status === "error") out.push(`FAIL font did not load: ${f.family}`);
  for (const i of document.images)
    if (i.complete && !i.naturalWidth && i.getAttribute("src"))
      out.push(`FAIL image did not load: ${i.getAttribute("src").slice(0, 80)}`);

  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (css) => {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = css;
    ctx.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
    return [r, g, b, a / 255];
  };
  const over = (top, under) => [0, 1, 2].map((i) => top[i] * top[3] + under[i] * (1 - top[3])).concat(1);
  const lum = (c) => {
    const [r, g, b] = c.map((v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  // null: an image or gradient is behind the text, so only the screenshot can tell.
  const backdrop = (el) => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage !== "none") return null;
      const c = rgba(s.backgroundColor);
      layers.push(c);
      if (c[3] === 1) break;
    }
    return layers.reduceRight((under, top) => over(top, under), [255, 255, 255, 1]);
  };
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const text = walker.currentNode.data.trim();
    const el = walker.currentNode.parentElement;
    if (!text || seen.has(el) || el.closest("svg, script, style, noscript")) continue;
    seen.add(el);
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const box = el.getBoundingClientRect();
    if (box.width < 2 || box.height < 2) continue;
    const s = getComputedStyle(el);
    if (s.backgroundClip === "text") continue;
    const bg = backdrop(el);
    if (!bg) continue;
    const [a, b] = [lum(over(rgba(s.color), bg)), lum(bg)].sort((x, y) => y - x);
    const ratio = (a + 0.05) / (b + 0.05);
    if (ratio < 2) out.push(`FAIL text is nearly invisible (contrast ${ratio.toFixed(1)}): ${text.slice(0, 60)}`);
  }
  return [`CHECKED ${seen.size} text elements`, ...out.slice(0, 20)].join("\n");
})()
JS
)" || exit 2

report="$(printf '%s' "$report" | python3 -c 'import json, sys; print(json.loads(sys.stdin.read()))')" || exit 2
case "$report" in
"CHECKED 0 "* | "") echo "ERROR no text found in the Lavish frame" >&2 && exit 2 ;;
CHECKED*) ;;
*) exit 2 ;;
esac
printf '%s\nSCREENSHOT %s\n' "$report" "$shot"
case "$report" in *"FAIL "*) exit 1 ;; esac
