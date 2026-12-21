# Presenting the review

Build one HTML report in `$WORKSPACE`, copy `assets/report.css` beside
it and link it relatively. Open it with Lavish:

```bash
cp "$SKILL_DIR/assets/report.css" "$WORKSPACE/"
cd "$WORKSPACE" && npx -y lavish-axi report.html
```

If Lavish is unavailable, open `report.html` directly and tell the user
which fallback you used.

Write explanations in the user's language. Keep code identifiers exact.
Escape every string taken from source code before inserting it.

## Choose the navigation

```text
Do several components share one design cause?
├── Yes → one tab per decision
└── No
    ├── Components have independent problems → one tab per component
    └── One operation crosses boundaries      → one tab per operation step
```

The report's structure follows the findings, not a fixed template. The
first tab is always the overview.

## Choose each visual

| Question | Visual |
|---|---|
| What depends on what? | Directed dependency graph |
| Who decides what? | Ownership diagram |
| What happens during one operation? | Sequence diagram |
| What would change? | Current and proposed side by side |
| Where would code move? | File tree diff |
| Which alternative wins? | Comparison table |
| What migrates first? | Migration graph |
| Where do measurements concentrate? | Ranked bar chart |

Use the smallest visual that answers the question. Use the same node
names in the current and proposed views so the difference is visible.
Drop any chart that repeats a conclusion a simpler visual already shows.

## Overview tab

Show, in this order:

1. the main recommendation in one sentence;
2. current and proposed ownership side by side;
3. the decisions, ranked by impact, each linking to its tab;
4. every missing measurement that could change the conclusion.

## Decision tab

```html
<article class="decision">
  <span class="kind">restructure</span>
  <h2>Payments owns refund state</h2>
  <div class="comparison">
    <section><h3>Current</h3><!-- diagram --></section>
    <section><h3>Proposed</h3><!-- diagram --></section>
  </div>
  <p>Callers stop interpreting provider responses.</p>
  <details><summary>Evidence</summary></details>
  <details><summary>Alternatives and objections</summary></details>
  <details><summary>Migration and verification</summary></details>
</article>
```

Keep visible text to the headline and one sentence per decision. Put
evidence, alternatives and migration behind `<details>`.

## Check before handing over

- Every tab and `<details>` works with the keyboard.
- The report reads at 375 px and 1280 px without page-level horizontal
  scrolling.
- Measured values and predicted outcomes look different; missing data
  reads "not measured", never 0.
