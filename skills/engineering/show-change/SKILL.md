---
name: show-change
description: "Use when proposing a change in code, UI, configuration, architecture, data, or process, or when a result is hard to picture."
metadata:
  version: "2.1.0"
---

# Show Change

## Goal

Make any proposed code, UI, configuration, data, architecture, or process change obvious at a glance on one screen: concrete **Before** vs **After** visuals, minimal plain words for a first-time reader, and bulleted **Recommendation** and **Risk**.

## Boundaries

- Use automatically when proposing a change the user must understand or approve, or immediately when an explanation feels unclear.
- Use `show-value` instead when the user asks whether a tool or option is worth adopting against priorities rather than picturing a concrete change.
- Skip for factual questions that propose no change.

## Workflow

Follow Steps 1-4 in order.

### 1. Verify `Before` from the real source

- Inspect the actual file, config, command output, or current screen before describing **Before**.
- Never invent **Before**, because a fabricated baseline causes the user to approve a change against the wrong state.
- If inspection is impossible, name the missing source explicitly, label any substitute visual as `Illustrative` (localized), and ask a question only when missing evidence blocks a safe recommendation.

**Done when**: **Before** comes from an inspected source, or the missing source is named and any substitute is labeled illustrative.

### 2. Choose the visual surface and artifact

Prefer graphics and diagrams over text. Check `command -v lavish-axi` first, then walk this decision tree:

```text
Is `lavish-axi` on PATH AND is the change visual or multi-part
(UI, architecture, process, flow, scale/cost chart, config/data, or >5 changed lines)?
├── Yes -> Copy `assets/lavish-theme.css` beside your HTML file FIRST, then build HTML
│          from `assets/lavish-template.html` using dark inline SVG and open with
│          `lavish-axi <html-file>`.
└── No (no `lavish-axi` or tiny <=5-line inline diff) -> Render directly in Markdown/terminal:
    ├── UI -> browser screenshot if available; otherwise clean ASCII wireframe (Before vs After)
    ├── Process, architecture, or data flow -> Mermaid `flowchart` or ASCII flow (<=6 nodes, 1-3 words/box)
    ├── Code
    │   ├── <=5 contiguous changed lines -> unified `diff` snippet
    │   ├── >5 lines or multiple blocks -> separate Before and After snippets (<=10 lines each)
    │   └── Alters timing or branching (retries, cache, guards) -> add a 3-5 step ASCII flow
    └── Config or data -> concrete key/value pairs or 2-5 real rows
```

- **Copy CSS before HTML**: always copy `assets/lavish-theme.css` next to the HTML file **before** writing the HTML, because Lavish's watcher reloads immediately on HTML write and hits HTTP 404 if CSS arrives later.
- **Markdown table threshold**: use a 2-column Markdown table ONLY when both sides are `<=5` lines and `<35` chars wide; otherwise stack **Before** above **After** so code never wraps mid-token.

**Done when**: one visual surface (`lavish-axi` Soft Slate HTML or Markdown fallback) and artifact type are chosen.

### 3. Build the comparison using the locked Soft Slate recipe

Match the user's language for every label and sentence (for example `PRZED`, `PO`, `REKOMENDACJA`, `RYZYKO`, `SŁOWNICZEK`, `GŁÓWNY` in Polish). Let the visual carry the explanation; cut prose that repeats what the visual already shows.

When rendering in `lavish-axi`, use the exact **4 fixed blocks** from `assets/lavish-template.html` so every change fits **one viewport (`1280x900`)** with zero scrolling and zero Before/After toggle.

**Text budget**: the layout does not shrink long text, so stay inside these limits (count characters, spaces included):

| Slot | Limit |
| --- | --- |
| Pill (`.sc-pill`) | `<=30` chars, no file paths |
| `<h1>` | `<=60` chars (1 line) |
| Subtitle | 1 sentence, `<=110` chars |
| `.sc-note` | `<=90` chars per card |
| SVG node label | `<=14` chars per line, max 2 lines (`<tspan>`) |
| `.sc-code` | `<=3` lines, `<=80` chars per line |
| Recommendation / Risk | `<=2` bullets each, `<=100` chars per bullet |
| Glossary | `<=5` terms, `<=90` chars per definition |

When the content exceeds the budget, cut words or split the change into NavBar subtopics. Never shrink fonts.

1. **Header (`.sc-head`)**: plain-language category pill (`.sc-pill`) + `<h1>` stating *what* changes and *where* + 1-sentence subtitle stating *what problem* disappears. Write it so a person seeing the topic for the first time immediately understands.
2. **Side-by-side `Before | After` cards (`.sc-grid`)**:
   - **Clean card headers (`.sc-card-head`)**: show ONLY the localized `Before` / `After` label (`PRZED` / `PO`). Put numbers and explanations inside the visual or `.sc-note`, never in the card header.
   - **Matched visual type**: both cards use the same visual type (both inline SVG, both table, both chart, or both UI preview) so the eye compares identical shapes.
   - **Dark inline SVG for diagrams**: draw diagrams as hand-authored dark inline SVG inside `.sc-svg-box` (`#1A202C` nodes, uniform `15px` labels, `#F27B73` Before accent, `#4CD18E` After accent, max `6` nodes, node labels within the text budget, every `<rect>` wider than its label). Never put `.mermaid` blocks inside `lavish-axi` (Lavish turns `.mermaid` into white Excalidraw canvases that clash with dark Soft Slate) unless the user explicitly asks for an editable whiteboard.
   - **Code changes**: show a dark inline SVG behavior diagram or chart first; add ONE full-width `<pre class="sc-code sc-code-row">` diff as the last child of `.sc-grid` (below both cards, `-` lines in `.sc-del`, `+` lines in `.sc-add`) ONLY when exact syntax itself is the change. Never put code in only one card, because it leaves the other card hollow.
   - **Quantity comparisons** (cost, latency, timeouts, counts): use a dark inline SVG chart with explicit X/Y axes, ticks, units, and the **same scale** on both sides (add dashed ghost bars of old values on the After chart).
   - **User choices**: whenever presenting selectable options inside a card or chat reply, format them as bullet points (`.sc-bullets`).
3. **Stacked footer (`.sc-foot`)**: `Recommendation` (green heading + bullet points) stacked above `Risk` (red heading + bullet points). Omit the whole Risk section when there is no real risk; never render an empty heading.
4. **Docked right Glossary sidebar (`.sc-sidebar`)**: full-height right panel defining every unavoidable technical or domain term in 1 plain sentence. Omit the sidebar (and add `.no-sidebar` to `.sc-shell`) ONLY when 0 terms need explanation.

- **Multi-part changes (2+ subtopics)**: add the sticky top web-style **NavBar** (`.sc-navbar` + `body.has-navbar`) ONLY when a change genuinely splits into 2+ elements. Put the **Master** overview first with `.sc-nav-badge` (e.g. `GŁÓWNY` / `MASTER`), then `.sc-nav-sep`, then numbered subtopic tabs (`1. ...`, `2. ...`). Each tab renders its own 1-screen 4-block view. Omit `.sc-navbar` for single-topic changes.
- **No ad-hoc chrome**: never add KPI card walls, dashboards, Before/After toggles, or extra strips outside the 4 blocks (and optional NavBar).

When rendering in **Markdown fallback**, keep the same minimal structure:
- **Result**: 1-2 plain sentences naming what changes and what problem disappears.
- **Before** and **After** visual (wireframe, Mermaid/ASCII flow, diff/snippets, or concrete rows).
- **Recommendation** (1-2 bullets) and **Risk** (1-2 bullets when relevant), plus 1-line plain definitions for any unavoidable term.

**Done when**: the artifact follows the exact 4-block recipe (plus NavBar only for 2+ subtopics), matches the user's language, and fits 1 viewport without a toggle.

### 4. Verify before replying

Check every item before sending and fix any failure:

- [ ] **Before** matches an inspected source (or the missing source is named and any substitute is labeled illustrative).
- [ ] In `lavish-axi`: `lavish-theme.css` was copied **before** writing HTML; the page uses strictly the 4 fixed blocks (NavBar only if 2+ subtopics), clean `Before` / `After` card headers, dark inline SVG (no unintended `.mermaid` whiteboards), and fits 1 screen with zero Before/After toggle.
- [ ] Every slot fits the text budget; every diagram has `<=6` nodes with labels inside their boxes; scale comparisons share identical X/Y axes and units; code sits in one full-width `.sc-code-row` below the cards.
- [ ] Header pill, H1, subtitle, bulleted Recommendation/Risk, and right Glossary (or inline definitions in Markdown) make the change clear to a first-time reader in the user's language.

**Done when**: all 4 checks pass.

## Examples

Small code change altering timing without `lavish-axi` (`<=5` lines -> `diff` + tiny ASCII flow):

````text
Result: Failed requests wait 1s then 2s before retrying instead of hammering the server immediately.

```diff
# client.py
  except TimeoutError:
      if attempt == 2:
          raise
+     time.sleep(2 ** attempt)
```

Before: req 1 -> fail -> req 2 (0s) -> fail -> req 3 (0s)
After:  req 1 -> fail -> [1s] -> req 2 -> fail -> [2s] -> req 3

Recommendation:
- Add the growing delay (exponential backoff - waiting longer after each failure) so a slow server can recover.

Risk:
- A permanently dead endpoint fails 3 seconds later.
````

UI change without `lavish-axi` or browser capture (stacked ASCII wireframe):

```text
Result: Save stays visible while scrolling instead of sitting only at the bottom of the form.

Before:
+----------------------+
| [Field 1]            |
| [Field 2]            |
| ... (scrolls down)   |
| [Save]  <- offscreen |
+----------------------+

After:
+----------------------+
| [Field 1]            |
| [Field 2]            |
|----------------------|
| [Save]  <- sticky    |
+----------------------+

Recommendation:
- Pin Save to a sticky footer bar so users stop missing it below the fold.
```

## Gotchas

- **Wrong Lavish binary**: the CLI binary is `lavish-axi`, not `lavish`. Check `command -v lavish-axi`; when absent, drop straight to Markdown without stalling.
- **CSS 404 race in Lavish**: writing HTML before copying `assets/lavish-theme.css` makes Lavish reload immediately and render unstyled; always copy CSS first.
- **White Excalidraw boxes on dark Soft Slate**: Lavish auto-converts `.mermaid` blocks into white Excalidraw whiteboards; use dark inline SVG in `lavish-axi` and reserve Mermaid for Markdown fallback or explicit whiteboard requests.
- **Hiding Before/After behind a toggle**: toggling forces repeated clicking to spot differences; always place Before and After side by side on one screen.
- **Cluttered card headers or ad-hoc strips**: putting metrics in card headers or inserting one-off strips/KPI walls breaks visual scanning; keep card headers strictly `Before` / `After` and stay inside the 4 fixed blocks.
- **Cramming multi-part changes onto one scrolling page**: scrolling hides the comparison; split 2+ subtopics into the web-style top NavBar (Master + numbered subtopics) so every tab fits 1 screen.
- **Reinventing CSS per artifact**: custom ad-hoc stylesheets drift in contrast and sizing; copy `assets/lavish-theme.css` and start from `assets/lavish-template.html`.
- **Abstract meta-diagrams instead of real outcome**: put the real user-visible Before state beside the real After state so the gain is obvious in 2 seconds.
- **Labels spilling out of SVG boxes**: `1-3` Polish or German words easily exceed a 100px box, and SVG text never wraps; count characters, split into 2 `<tspan>` lines, or widen the `<rect>`.
- **Overflowing the viewport with long text**: the 4 blocks fit `1280x900` only within the text budget; a long H1 plus 3+3 bullets pushes Recommendation below the fold.
- **Unexplained jargon**: never leave domain or technical terms undefined; explain each term in the right `Glossary` sidebar (or inline in Markdown) so a first-time reader never stalls.
- **Inventing `Before`**: summarizing uninspected code or UI breaks trust; inspect first or label the visual `Illustrative`.
