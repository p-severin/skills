# Comparison lessons

Use this guide when the lesson compares two scenarios on the same inputs,
for example equal distance versus equal time in a run. Start from
[the reference lesson](../assets/comparison-lesson.html). The learner
approved it after about 20 review comments. Each rule below comes from
one of them.

## Reproduce the look

The reference lesson pins every dependency, so a copy renders the same:

| Part | Source |
| --- | --- |
| Font | Inter variable, `@fontsource-variable/inter@5.2.8` on jsDelivr |
| Animation clock | `d3-timer@3.0.1` on jsDelivr, only `d3.timer` |
| Colors | `--bg #111110`, `--card #191918`, `--line #31312f`, `--text #d6d5d1`, `--strong #fafaf7`, `--muted #b5b3ad` |
| Input colors | `--fast #99dfbc` (green), `--slow #a9c8fc` (blue) |
| Type | Body 16/1.65; h1 22 to 28 px, weight 550, centered; answer 28 px |
| Card | Radius 16, inset 1 px `#ffffff12` ring and a soft shadow, no border |

The look follows https://aiforui.dev/learn/how-to-write-good-skills,
which the learner chose. Keep it unless the learner asks for another one.

## Remove text the picture already says

The learner rejected every sentence that restated the picture. Delete:

- an eyebrow or subtitle above the title, for example `Średnie tempo · min/km`;
- a caption that describes the chart, for example "each block is 1 km";
- a sentence that states the conclusion beside a result that shows it;
- a badge that repeats a difference the reader can compute, for example
  `12 s/km szybciej`.

**Check:** hide each text element. If the learner can still answer the
title question, delete it.

## Make the comparison fair and visible

- Write the title as the question the lesson answers. A title such as
  "Why 4:48 and not 5:00?" names numbers before the reader knows the
  problem.
- Give both scenarios the same total, for example 24 minutes. With
  different totals the learner cannot tell what differs.
- Name what is equal in each heading, for example "Równy dystans" and
  "Równy czas". Bold the equal quantity in each row.
- Draw both scenarios on one shared scale with unit cells, so 3 km and
  2 km differ in length at a glance.
- Put the calculation directly above each result, for example
  `24 min ÷ 5 km` above `4:48`. The learner asked where each number came
  from until the operation stood next to it.

## Let the learner test cases

- Give each input its own slider in its own color. One slider for two
  inputs hid which input changed the result.
- Put sliders, play and reset in one bar above the results.
- Recompute every number on input. Reset returns to the worked example.

## Animate faithfully

- Move each runner at its constant pace. An eased animation made the
  runners slow down at the end, which contradicts the model.
- Stop each runner when its segment ends. Hide runners with reduced
  motion and step between the moments when a segment finishes.
- Keep the layout still. Reserve the width of the longest button label,
  so "Pokaż bieg", "Pauza" and "Wznów" do not resize the sliders.

## Review with the learner

- If the first version misses, build three to five different versions
  behind a picker. Ask which part of each works, then combine those parts.
  The learner kept the simplicity of one, the animation of another and
  the slider of a third.
- Keep a list of every comment. Before each revision, check the new
  version against all of them. The learner repeated "remove text that
  adds nothing" three times.
- Keep the Lavish poll running after each reply. Feedback that waits in
  a stopped poll looks ignored.
