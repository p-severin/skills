---
name: create-flashcards
description: "Use when the user wants flashcards focused on what they need to remember and apply, or those cards as an Anki .apkg deck."
disable-model-invocation: true
metadata:
  version: "2.0.0"
---

# Create Flashcards

## Goal

Turn source material into a small set of flashcards that test what the learner
needs to recall, distinguish, or apply without the source. Each card must stand
alone and give the learner a clear way to score their answer.

## Workflow

### 1. Lock the learning goal

State what the learner should be able to do, recognize, or explain without the
source. Identify the source scope and the learner's starting level. Match the
learner's language unless they request another.

If the learner cannot name a goal, propose one beginner milestone with an
observable pass condition and confirm it. If another choice changes what to
include (scope, prior knowledge), propose a default and ask one question.

Use the learner's material first. If it does not cover the goal, name the gap
and ask whether to find sources. When authorized, use primary sources, cite
the sections used, and mark researched material as such.

- **Done when**: the source is readable and the learner has confirmed a
  concrete learning goal and scope.

### 2. Select concepts from the source

Create one batch for one goal. Park other goals for later batches. Stop when
the goal is covered; do not fill a quota.

List the concepts the source defines or explains and the goal needs. For each,
the card targets its core: what it is, what it is for, or how it differs from
its nearest neighbor. Skip edge cases, invented failure scenarios, and
implementation details (API names, parameters, config) unless the goal names
them. Invented scenarios test the card writer's imagination, not the source,
and the learner rejected every such card. Cut anything a lookup solves as well.

Sequence unfamiliar material across batches: define single concepts → explain
each in one simple case → connect or compare. Start at the first unmastered
level. If coverage differs from what the learner confirmed, show what you
keep and omit, and confirm before drafting.

- **Done when**: every kept concept comes from the source, serves the goal,
  and no core concept of the goal is missing.

### 3. Write each card

Pick the first type that tests the target:

1. **Define:** `What is X?` Accept the learner's own words. Never ask for the
   name of a described thing unless naming it is the goal.
2. **Distinguish:** name both concepts; the answer states one decisive
   difference, not two definitions side by side.
3. **Connect:** name two distant concepts; the answer states the shared
   principle or where the analogy breaks.
4. **Explain:** one everyday case; ask for the mechanism or cause.
5. **Phrase:** give the phrase and a direction cue only: `PL → ES: Jestem głodny`.

Form rules:

- **Front**: names the concept; at most one context sentence plus one
  question; every premise the answer needs is stated. A missing subject or
  premise makes a prepared learner guess what the writer meant.
- **Open question**: ask what, why, or how. Never yes/no, either/or, or
  direction of change; those answers are guessable at 50% and the learner
  rated them down. Make the mechanism the answer.
- **Back**: at most 20 words, excluding code, with the specific content that
  earns a pass. Move background to the optional explanation. Cut truisms.
- **One target**: if two parts can pass independently, split them.

Read `references/media.md` only when shape, layout, or motion carries the
evidence.

- **Done when**: every card has one type, one scoring criterion, and a
  standalone front.

### 4. Check every card

Read `references/calibration.md` before the first sample of a session.

Save the cards as UTF-8 JSON (`{"topic": str, "cards": [{"question",
"answer", "explanation"}]}`) and run from this skill's directory:

```bash
python3 scripts/check_cards.py /abs/path/cards.json
```

Fix every reported line and rerun until it exits 0. The script checks form
only. Then read each front alone, as in a shuffled deck, and fix:

- **Need:** answering it does not move the learner toward the goal.
- **Clarity:** a prepared learner could defend another answer. Add the
  missing condition or accept equivalent wording.
- **Clue:** the wording or media gives the answer away.
- **Scoring:** the learner could not tell whether their answer passes.
  Check the answer against the source; leave out unverified claims.
- **Cost:** a word or duplicate card can go without losing the target.

- **Done when**: the script exits 0 and every card passes all five checks.

### 5. Calibrate on a sample, then finish

Before testing unfamiliar terms, introduce them outside the cards: one
plain-language definition and one worked example each. Cards reinforce what
the learner already understood.

Show 2–3 checked cards on distinct concepts. Ask whether they test the right
knowledge at the right difficulty. Revise and reshow until the learner
explicitly approves. Then draft the rest, run step 4 on them, and return:

```markdown
1. **Q:** [Standalone question]
   **A:** [Minimum correct answer]
   **Why:** [Optional explanation, not required for a passing answer]
```

Localize the labels. For a requested Anki package, read
`references/anki-export.md`.

- **Done when**: the learner approved the sample, the approved cards appear
  unchanged in the final set, and every card passed step 4.

## Gotchas

- If the learner rejects a whole sample, ask which concept they want to
  remember and draft one card for it. More variants of rejected cards fail
  the same way.
- If the learner reports a repeated miss, ask what they recalled. Clarify the
  cue, split the card, or teach the missing prerequisite before adding cards.
