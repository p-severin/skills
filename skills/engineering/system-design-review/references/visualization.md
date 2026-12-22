# Presenting the review

Build one HTML report in `$WORKSPACE`, copy `assets/report.css` beside
it and link it relatively. Open it with Lavish:

```bash
cp "$SKILL_DIR/assets/report.css" "$WORKSPACE/"
cd "$WORKSPACE" && npx -y lavish-axi report.html
```

If Lavish is unavailable, open `report.html` directly and tell the user
which fallback you used.

Write explanations in the user's language. Escape every string taken from
source code before inserting it.

## Explain each problem

Write the `plain` fields for someone who uses the system but has not read
its code:

| Field | Answers |
|---|---|
| `what_happens` | What does the system do today that it should not? |
| `example` | Which concrete action shows it, step by step? |
| `consequence` | Who pays, and how: wrong result, lost time, risky change? |
| `worth_fixing` | Now, later (name the trigger) or never, and why? |

Say what a component does instead of naming it. Identifiers, principle
names and terms such as "invariant" or "fan-out" belong in `<details>`,
because they only help a reader who already knows the problem.

```text
Avoid:  Four mechanisms enforce the schema invariant per session.
Prefer: Every page view checks four times whether the database is up to
        date. Checking once at startup is enough.
```

State the size of the cost honestly. When nothing is broken, say so
first; when a cost is negligible, say that the problem is maintenance,
not speed.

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

1. whether anything is broken today, in one sentence;
2. each problem, ranked by consequence, with its `what_happens` and
   `worth_fixing`, linking to its tab;
3. what is fine and should stay;
4. every missing measurement that could change the conclusion.

## Decision tab

```html
<article class="decision">
  <h2>Three screens disagree about the same refund</h2>
  <p><!-- what_happens --></p>
  <p><strong>Example:</strong> <!-- example --></p>
  <p><strong>Consequence:</strong> <!-- consequence --></p>
  <p><strong>Worth fixing?</strong> <!-- worth_fixing --></p>
  <div class="comparison">
    <section><h3>Today</h3><!-- diagram of the example --></section>
    <section><h3>After the fix</h3><!-- same example --></section>
  </div>
  <details><summary>Evidence</summary></details>
  <details><summary>Alternatives and objections</summary></details>
  <details><summary>Migration and verification</summary></details>
</article>
```

The headline names the problem, not the solution. Limit each `plain`
field to two sentences. Put the decision kind, evidence, alternatives and
migration behind `<details>`.

## Check before handing over

- Every tab and `<details>` works with the keyboard.
- The report reads at 375 px and 1280 px without page-level horizontal
  scrolling.
- Measured values and predicted outcomes look different; missing data
  reads "not measured", never 0.
