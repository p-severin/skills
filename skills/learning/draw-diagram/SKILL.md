---
name: draw-diagram
description: "Use when the user asks for a diagram, flowchart, architecture drawing, mind map or a picture of how something works, or when an explanation links 4 or more elements through a branch, a loop or 3 or more participants."
metadata:
  version: "1.3.0"
---

# Draw Diagram

## Goal

Draw a diagram from which the reader answers one stated question correctly
without opening the source it was drawn from.

## Workflow

### 1. Write the question and collect the paths

Write the question the diagram answers, in the reader's language. It becomes
the title. "Payment architecture" is a topic, and a topic gives no reason to
leave anything out. "Who talks to whom when you pay by card?" does.

Read the source: code, document or conversation. List every step, outcome
and condition that changes the answer. Keep all of them, because a reader
who meets a missing path in real life stops trusting the diagram.

**Done when:** every listed item has a place in the source you can point to.
For general knowledge, plan a `note` that says the example is illustrative.

### 2. Choose the kind

```text
What does the question ask?
├── How does it work, what is it made of,
│   or why is one better than the other?          → picture
├── What happens next, or what do I do when...?     → steps
├── Who sends what to whom, asked in these words?   → messages
├── Which part passes what to which part?           → steps, parts as boxes,
│                                                     the passed thing on arrows
├── How do ideas influence each other?              → map
└── What belongs to which category?                 → no diagram, write a list
```

"How does e-mail work?" asks for a picture, although servers send messages in it.
The reader wants to see the idea, and a list of messages looks like text. Draw
messages when the user asks for the exchange itself: "who talks to whom", "which
requests are sent" or "sequence diagram".

For a picture, read [references/pictures.md](references/pictures.md) and use it
in place of step 3. When a topic has both a mechanism and conditions, draw the
picture first and add steps only if the user must decide something.

The last branch matters: a catalog has no relationships between its items,
so boxes only add noise around a list.

Draw without asking when one branch fits. Ask one question first when two
kinds fit and would answer different questions, or when the 12-box limit
forces you to drop something from step 1.

### 3. Write the source

Save one `.mmd` file per diagram. The script accepts only the syntax below.

**steps** run from top to bottom. For a slide, write `flowchart LR` and keep the
main road at 6 steps or fewer, so the text stays large:

```text
%% kind: steps
%% title: When does the agent fix the code, and when does it wait for you?
%% note: Default settings.
flowchart TD
 subgraph K["Agent checks the code"]
  A["Local tests"] ==>|passed| B["Code review"]
 end
 B ==>|approved| C["Agent prepares the merge"]
 B -->|reviewer has a question| D["Agent waits for your decision"]
 K -->|any check found an error| E["Has the agent already fixed the code twice?"]
 E -->|no| F["Agent fixes the code"]
 F -->|checks again| K
 E -->|yes| G["Agent stops"]
 class C ok
 class D,G stop
 class E ask
```

- Draw the normal course with `==>`, as one road without branches from the first
  box to the good end. The reader sees the usual answer first and the
  exceptions beside it. Use only `-->` when no course is more normal than the
  others, as in troubleshooting, because a thick arrow there looks like advice.
- Write a condition as a full question in an `ask` box. An arrow labeled "2"
  left a reader unsure whether the second fix cancels the run.
- When several steps share an outcome, put them in a `subgraph` and draw one
  arrow from it. Three parallel "error" arrows hide the path that differs.
- Start a box with who acts: "Agent stops", not "Stopped".
- Mark the good end `ok` and an end where a person must act `stop`. Leave the
  other boxes plain, so color always means an ending.

**messages** show time from top to bottom:

```text
%% kind: messages
%% title: Who talks to whom when you pay by card?
sequenceDiagram
 participant S as Shop
 participant B as Bank
 S->>B: Asks for 120 zł
 alt Bank agrees
  B-->>S: Approval
 else Bank refuses
  B-->>S: Refusal
 end
```

Use `->>` for a request and `-->>` for an answer.

**map** starts from the first concept, which lands in the center:

```text
%% kind: map
%% title: What does memory depend on?
flowchart TD
 M["Memory"]
 subgraph L["What you lose"]
  M -->|fades through| F["Forgetting"]
 end
 subgraph K["What you keep"]
  M ==>|grows through| R["Recall"]
  R -->|needs| B["Breaks"]
 end
 R ==>|slows down| F
```

- Each box names one concept in 1 to 3 words. Each arrow carries a verb, so
  that box, arrow and box read as a sentence: "Recall slows down Forgetting".
  "Has" and "is related to" explain nothing. Name what one does to the other.
- Include at least one arrow between two branches. Without one the topic is
  a category tree, so go back to step 2.
- Point arrows away from the center, at most two arrows deep.
- Put the concepts in 2 to 4 `subgraph` areas when they form stages or parts of
  the answer. Keep a branch and what grows from it in one area, and the center
  outside. Skip areas when you can only name them "Other" or "Details".
- Draw the arrows that answer the title question with `==>`, at most half of all
  arrows. Read alone, they must give the short answer.

**Done when:** every item from step 1 appears in a box or on an arrow.

### 4. Draw and fix

```bash
python3 scripts/draw_diagram.py <name>.mmd [<name>.py ...]
```

The path is relative to this skill. The script checks the sources and prints
the paths of a page and a `preview.png`. If it reports more than 12 boxes
or too much width, split by question, for example the normal course and the
failures. A label cut to save width can drop the condition the reader needs.
Pass all files at once and they share one page.

**Done when:** the script exits with 0.

### 5. Read the picture against the source

Open `preview.png`. The script cannot see whether the diagram is true.

1. Answer the title question from the picture alone, first from the thick
   arrows and then from all of them.
2. Follow each path from start to end and compare it with the source.
3. Look for a label that could mean two things, an arrow that could belong
   to two boxes and an end that does not say who acts next.
4. In a picture, cover the words. The objects alone must still show what is
   bigger, on top, moving or gone. Look for objects that touch or blend into
   each other, because the script checks only collisions with text.

Fix the source and repeat step 4 after any mismatch.

**Done when:** your answer matches the source and no path is missing.

### 6. Deliver

```text
Will the diagram be reused in a document, README or slides?
├── No  → keep the source in a temporary folder and run with --open
└── Yes → save the source beside the document and run with --svg
```

For a document, embed the SVG and link the source under it, because people
edit the text and never the picture:

```markdown
![When does the agent wait for you?](ticket.svg)

[Edit the diagram source](ticket.mmd), then run `draw_diagram.py --svg`.
```

After you change an existing source, run with `--svg` and then `--check`.
`--check` fails when a picture is older than its text.

In chat, answer the title question in one sentence and give the path. The
reader then knows what to look for.

## Gotchas

- The first run downloads Mermaid through `npm` and needs a network. Later
  runs work offline. Steps and messages need Chrome or Chromium, and every
  preview does too. Set `CHROME_PATH` when the script cannot find it.
  On Linux, run the script as a normal user, because Chrome refuses to start as
  root.
- A comment such as "I did not understand this arrow" asks you to fix that
  arrow. Keep the layout and the other paths.
- GitHub and Obsidian also draw a `mermaid` block, but with their own style,
  and a map loses its center. Use the block only when the user asks for it.
