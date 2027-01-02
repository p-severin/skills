# Visual stories

Build one scrolling page from [the story template](../assets/story-template.html).
Copy a slider, a switch or an axis from [the samples](../assets/story-samples.html).
The rules come from Sam Rose's https://ngrok.com/blog/quantization, which the
learner called excellent. That article is long and still easy to read, because
every idea is small and has its own picture. So count ideas, not words.

## Plan the story

1. **Choose one set of values** and keep it to the end: the same 3 cars, the
   same 6 numbers. The learner pays for the setup once, and every later picture
   shows only what is new.
2. **Start from the smallest case that is still true.** One input, one
   operation, one output. Grow it by one thing per picture.
3. **Let the obvious solution run and fail in view.** The visible defect is the
   question the next section answers. Repeat until you reach what is done in
   practice. A solution shown without its failed predecessor looks arbitrary.
4. **Show what each solution costs,** in the same values. Without the cost the
   learner cannot tell when to use something else.

Write the plan as a list before any HTML. Each line holds the question, the
picture and the defect that leads on:

```text
Why does rounding break the model?  | same 6 weights, switch to 4 bits | output is 0
What if we stretch the range first? | same 6 weights on two axes       | half the axis is empty
```

**Done when:** each line follows from the defect above it, and deleting any line
breaks the chain. The last picture shows the first defect solved, or the text
says that nothing solves it. Cut a line about a different defect, even a true
one. Most questions need 2 to 4 lines.

## Write around the pictures

- Use the learner's question as the page title. Explain the problem and its
  cost before the first picture. If the picture shows only part of the topic,
  name that part and explain how it fits.
- Make the first picture a map when the problem has several causes: all of them
  on one drawing, with the one this page explains in color. Say why that one.
- End on the problem from the title, not on the example.
- Use the question the learner has at that point as the heading. Name the
  problem in it, because "Where does car D go?" means nothing out of context.
- Before a picture, say in 1 or 2 sentences what it holds and what to do with
  it: "Remove the blue car, then read page 2." After it, say in 1 to 3 sentences
  why that happened, using values visible in the picture.
- Describe a thing first and name it after: "We round to the nearest value.
  This is called quantization."
- Body text is justified, because the learner asked for it. Set the right `lang`
  on `<html>`, or the browser cannot hyphenate and opens wide gaps. Rewrite a
  sentence that still leaves one at 420 px.
- Say what you do not know or did not measure. End with one bold sentence: the
  belief that has changed.

## Draw the pictures

- **Color the word like the thing.** Give 2 to 4 roles a color and use
  `<b class="t-in">` for every mention in the text. The eye then finds the
  object without a legend. Draw everything else in gray.
- **Print the value inside the object.** A separate legend or state panel makes
  the learner look in two places.
- **Put both states in one picture** when they must be compared: one above the
  other, on the same scale, with a dashed line joining the same item. Two
  pictures behind a switch leave the comparison to memory.
- **Bring the same drawing back** with one change. A new layout means learning
  to read a picture again.
- **Draw what the mechanism uses.** If a program asks for places 4 to 6, draw
  numbered places that stay still while the objects move over them. A picture
  of the objects alone shows that one got lost, but not why.
- Hatch in red what is wasted, lost or impossible. Use red for nothing else.
- Before the first click the picture must already show the normal state.

Choose the control by what the learner changes:

```text
What can change?
├── Nothing worth discovering     → no control, a still picture
├── A number                      → slider beside the object, in its color
├── The method, same input        → segmented switch under the picture
└── Events that come in order     → `steps`: one button that names the next event
```

Several event buttons side by side make the learner guess the order, and a
wrong guess skips the moment that explains everything. In `steps`:

1. **Build the drawing before you run it.** If it has 3 or more parts, show the
   first part alone and let each click add one: the cars on their places, then
   the pages, then the notebook. Keep every part where it will stay. A learner
   who meets all parts at once has to decode the drawing and the event together.
2. **Change one thing per click.** The caption says what changed and what the
   program does next, right above the button.
3. **Stop before the surprise and ask.** Use `ask` with the plausible wrong
   answer as one of the buttons. Ask only what the picture already lets the
   learner work out. Both answers lead on, and the next caption says why. The
   template shuffles the answers, so never refer to their order. Keep them
   equally long, because the longest one looks correct.
4. **Show the cause before the effect** inside one click: the sold car leaves
   and the others close the gap, then the program reads, then the loss appears.
   Use the `late` and `last` classes.
5. **Keep the answer out of the text around the picture.** The paragraph below
   is visible before the first click.

End a story of 3 or more pictures with the same drawing and one changed
condition, as a question. The learner finds out if the rule holds for them.

Move only what the change affects, for 200 to 300 ms. The template does this for
any object that keeps its key. Leave out entrance and looping animation, because
motion then stops meaning "this changed".

## Use the template

The article uses React, hand-written SVG for diagrams, Recharts for charts,
canvas for dense curves and no animation library. One page does not need React,
so the template keeps the SVG part in plain JavaScript:

| Need | Use |
| --- | --- |
| Objects, flows, axes, lists, queues | The template's `figure` helpers |
| Distribution or curve with real data | Recharts-like axes in the same SVG: thin gray axis, no grid, 5 ticks |
| More than 1,000 marks | `canvas` in the same card |

`figure(id, state, draw, actions)` and `steps(id, state, draw, frames)` redraw from `state` after every control.
Compute results in `draw` with the real rule instead of typing them in, so that
every position of a control is correct.

## Check

1. Run the same rule outside the page on the page's values and compare results.
2. Open the page and use every control, also in an unexpected order: a wrong
   answer, Back in the middle, fast clicks.
3. Cover the text. Each picture alone must show what changed and what was lost.
4. Read the title and headings without the pictures. Can you tell what the
   learner asked and how each section helps answer it?
5. Look at the page at 420 px and 1280 px, in the light and the dark theme. No
   text may overlap, and the page may not scroll sideways.
