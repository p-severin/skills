# Changelog

## 1.1.0

Show both complete outputs side by side and let the user pick. Before, the
agent filled in a verdict table and could change the skill before the user saw
any output.

Run each variant 3 times, so one random output does not decide the result.
Runs 2 and 3 open and close with a click on the page.
After the pick, list what repeats across the runs, with quotes and counts.

## 1.0.2

Use `scripts/validate_catalog.py` to detect and validate the catalog.

## 1.0.1

Keep the skill user-invoked in Codex with `agents/openai.yaml`.

## 1.0.0

First release in this catalog.
