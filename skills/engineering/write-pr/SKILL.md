---
name: write-pr
description: "Use when writing or updating a pull request title and description for a reviewer deciding whether to merge."
metadata:
  version: "1.0.0"
---

# Write a pull request

## Goal

Let a reviewer see what changes, what they gain, what they give up and
what could go wrong before opening the diff. Give them enough evidence
to check the decision without reading the chat or the issue thread.

## Workflow

### 1. Establish scope

Read the repository's PR instructions, template, issue decisions and existing
description. Compare the PR head with its merge base, not its last commit.
Use the host's changed-file list to check coverage if a diff is truncated.

Group changes by outcome. Flag unrelated work and suggest a split to the
author. If commit order obscures dependencies, give a reading order.
Writing the description does not authorize rewriting history or publishing.

**Done when:** every changed path belongs to an outcome or a named exception,
and you know which sections and checks the repository requires.

### 2. Show the difference first

Name the affected behavior in the title. Open with one concrete comparison.
Read and apply `~/.agents/skills/show-me/SKILL.md` for the smallest visual
that shows the decision. If unavailable, report the missing dependency to
the author instead of claiming you used it.

Keep the input fixed. For a CLI, compare output. For a rule, contrast two
cases across its boundary. For UI, use safe before/after images or a short
recording when timing matters. Label examples, predictions and measured
results where they appear. Keep units, sample size and scope with numbers.

Follow the visual with the gain, the cost and the risk, in that order.
A cost is a capability or resource the change gives up. A risk is a
condition and its possible consequence. If evidence cannot establish a
trade-off, say what remains unknown rather than inventing one.
Fit this opening inside the repository's first suitable section.

**Done when:** the opening makes sense by itself, even without color.
The reader can distinguish a measured loss from a possible failure.

### 3. Add only what affects review

- Explain the problem and why this approach fits. Include an alternative
  only when its trade-off could change the decision.
- For each claim, cite the matching test, observation or code path. Give
  the shortest safe reproduction and expected result. Identify the revision
  tested. Distinguish reported results from checks you ran. State material
  gaps. A green build does not prove a live workflow.
- For risky changes, name who is affected, how to detect failure and what
  a revert cannot undo. Point to the exact decision that needs review.
- Link issues and dependent PRs. Specify merge order if it matters. Use
  `Closes` only for confirmed scope and satisfied acceptance criteria.
  If closing intent is unclear, use a reference and flag it for the author.
- On updates, preserve author notes, required evidence and decisions.
  Replace outdated claims. Flag conflicts instead of silently changing
  someone else's commitments.

**Done when:** the reviewer knows what to verify and what remains untested.
Omit empty optional sections. Keep long logs out of the opening.

## Example

Illustrative PR for a CLI. The expected output is not a recorded run.

```markdown
Title: Reject duplicate account IDs before importing balances

    Same file: A=20, A=30     Before          After (expected)
    import balances.csv       A=30            exit 1, no writes

A duplicate can no longer silently replace a balance.
Files that relied on the last row winning now fail.
An unattended import could leave yesterday's balances in use.

## Verification

Run the command above against an empty test database. Expect exit 1,
a duplicate-ID error for A and zero inserted rows. Not run yet.
```

## Final check

Read the rendered Markdown or preview the plain text. Recheck the base,
head and diff. If the head changed, refresh the evidence before handing off.
Compare each number, link, status and closing reference with its source.
Remove unsupported claims and private data. Check off every required section,
then return the title and body. Report missing evidence separately if it
blocks publication.

## Gotchas

- A later tooling commit can hide the actual feature in a last-commit diff.
- A missing diagnostic can mean a disabled check, not a fixed defect.
- A test of instruction files does not establish how a fresh agent will act.
