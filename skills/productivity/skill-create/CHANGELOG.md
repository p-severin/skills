# Changelog

## 1.1.3

Stop comparing a new skill with an agent that does not have it. The user judges
one run of the new skill on a target they chose.

## 1.1.2

Register new skills in `scripts/skill_catalog.py`.

## 1.1.1

Use `scripts/validate_catalog.py` to detect and validate the catalog.

## 1.1.0

Require a user-judged output example, runtime checkpoints for content
judgment calls, verification of the core outcome, and one accepted run on a
user-chosen target before handoff.

## 1.0.1

Keep the skill user-invoked in Codex with `agents/openai.yaml`.

## 1.0.0

First release in this catalog.
