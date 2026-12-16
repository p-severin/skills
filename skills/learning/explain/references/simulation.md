# Visual lessons

Build one vertically scrolling page from
[the lesson template](../assets/lesson-template.html). Copy it beside the
lesson file and replace every `{{...}}`. The template owns the look:
dark cards, Inter, pill toggles. A uniform look keeps attention on the
mechanism. Change it only when the learner asks for another style.

## Fill the sections in order

| Section | Content | Budget |
| --- | --- | --- |
| Header | Category, topic, thesis | Thesis 1 to 3 sentences |
| Problem | Same input, old way vs the mechanism, one pill toggle | 3 sentences, 2 code views of 10 lines or fewer |
| Inside | Smallest implementation of the mechanism | 3 sentences, 15 code lines or fewer |
| Demo | Learner triggers 2 to 3 steps; output and state panels | 2 sentences of instruction |
| Try | `details` reveal: one changed action, evidence, answer, cause | 3 short paragraphs |
| Boundary | Case where the mechanism adds nothing, one pill toggle | 3 sentences |
| Note | Omissions, caveats, runtime used for verification | 3 sentences |

Each toggle caption states the difference in one sentence. The two
views of one toggle must use the same input, so the toggle changes only
the method.

## Keep the code simple

- Use one small example class or function in every section. A new
  example in each section costs the learner a new setup each time.
- Use the simplest hook that shows the mechanism, for example
  `__init__` instead of `__new__`. Drop boilerplate that the mechanism
  does not need.
- Put the result of each key line in a trailing comment, for example
  `# prints: class Dog created`. The learner then reads cause and
  effect on one line.
- Align trailing comments within one code view.

## Make the cause visible in the demo

- Let the learner trigger steps in any order. Disable a button while
  its step would fail, so the demo never shows an error unrelated to
  the mechanism.
- Give each input kind one color. Use the same color for the state field
  it writes and the output part it produces. The learner then sees which
  input caused which output part without reading prose.
- Mark the field that the last step changed. Keep the result legible
  with reduced motion.
- In the section text, name the first click that shows the surprise,
  for example "Click `.limit(10)` first, then `.where(...)`."
- Put optional technical details behind a reveal.

## Render code

Render every code view with Shiki `codeToHtml` into the template's
`.code` box. The template controls padding and background, so code
never touches the card edge. Render both views of a toggle once and
switch `hidden`. Re-rendering on each click makes the code flicker.

## Keep the layout aligned

- Align all text, captions and code to the left. A centered caption
  under left-aligned code looks crooked.
- Put the toggle in the card head, on the same row as the card title.
- Keep demo button labels on one line. Shorten the label instead of
  letting it wrap.

## Verify before sharing

- Run all lesson code. For two input sequences, compare the demo output
  with the real output character by character.
- Open the exact link the learner will receive. Lavish shows "Checking
  layout" until fonts load. Wait for it to pass.
- Exercise every toggle, demo button, reset and reveal. In Playwright,
  reach the artifact frame by its `/artifact/` URL and call
  `element.click()` inside `frame.evaluate`. The Lavish side panel
  intercepts pointer clicks at narrow window widths.
- Read the header and the Problem section with the rest hidden. The
  topic, thesis and shared input must be identifiable before any result.
- Check for horizontal overflow at 420 px and 1280 px widths.
