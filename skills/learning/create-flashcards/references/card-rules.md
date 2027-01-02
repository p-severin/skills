# Card rules

Read this file before writing cards. Card types, reverse cards, and JSON
fields live in `SKILL.md`. Keep only the checks below.

## Quality rules

1. One fact per card. If the answer contains "and", a list, or more than one
   sentence, split it. If you need more than about 20 words, the card tests
   too much.
2. Split a concept that has several parts. "X has 3 parts: A, B, and C"
   becomes one card per part, plus an optional card for the count. A
   three-way comparison becomes one card per item plus pairwise cards.
3. Before you keep a card, ask whether the answer holds two facts that could
   be tested apart. If it does, split it.
4. Strip filler from the answer. Prefer a fragment. Write "CSS's
   conflict-resolution mechanism." Do not write "The cascade is the
   mechanism CSS uses to resolve conflicts."
5. When two concepts are easy to confuse, add a distinguishing context, a
   contrast, or an explicit comparison card.
6. Use surprising facts, real consequences ("What happens if X fails?"), and
   dramatic examples. A card that makes you feel something is easier to
   remember.
7. Put simpler cards before cards that depend on them. The sequence should
   teach someone who is new to the source.
8. Add `explanation` when the answer alone is opaque. Skip it when the
   answer is enough.
9. For a fact that goes stale (a version, a statistic, a policy), start the
   answer with "As of [year]:".
10. Ask for recall. Do not write a multiple-choice question.
