# Changelog

## 2.1.0

Ask in chat by default, in at most 60 words, with a gain and a loss per option.

- Open a page only when the user must see the options to compare them, or asks for it.
- Show changes in sequence or connections with a text diagram of up to 8 lines.
  The diagram counts toward the 60 words.

## 2.0.0

Lead the user through decisions like a guide, in pictures.

- Show the route first, at most 5 decisions in 80 words, and let the user change it.
- Show each decision on one page: the problem with a real case, the question, then what a
  person would see after each option, with a gain and a loss in a full sentence.
- `scripts/show_decision.py` adds the layout and rejects a page that is too long or has a
  part missing.
- List small choices up front, so the agent decides nothing silently.

## 1.0.0

First release in this catalog.
