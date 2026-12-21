---
name: clarify-requirements
description: "Use when the same requirement still allows different observable outcomes after checking the available sources."
metadata:
  version: "1.0.0"
---

# Clarify requirements

## Goal

Resolve competing interpretations before implementation. Return a short
contract in chat that ties each rule to its source and shows the expected
result for each example, or names the decision that blocks it.

## 1. Recover the request

Read the original request, corrections, approved decisions and relevant
project constraints. Identify who needs what result, why, and what falls
outside the task. Leave an unstated motive unknown.

Check facts in the repository before asking. Code shows current behavior.
A draft, a generated example or an existing PR description cannot establish
what the user wanted.

**Done when:** you can state the supported outcome or name what remains
ambiguous. If the sources settle it, return to the original task unless
the user explicitly requested a map.

## 2. Map rules to examples

Give each rule an ID, a source the user can locate and a status:
proposed, accepted, rejected or superseded. Accept a rule only if an
explicit requirement or decision supports it. Record binding project
constraints separately.

Reuse a real case when available. Label invented cases as illustrations.
For each uncertain rule, hold the input fixed and show where the outcomes
differ. Vary one condition to find the boundary. Keep each extra example
only if it tests a new distinction.

**Done when:** each rule has a case with an observable result or a named
question. Each question changes at least one result.

## 3. Check the rules together

Apply every relevant rule to each case, including exceptions. Check both
directions of a dependency. Compare the expected results with actual
constraints such as permissions, data availability or CI triggers.

- Two results for one case: check whether a later decision explicitly
  replaced the earlier one. Otherwise, surface the conflict.
- No result: find the missing condition. Do not silently choose a default.
- Infeasible result: show the conflicting constraint and the smallest
  alternative. Keep the alternative proposed until the user accepts it.

**Done when:** each case has one supported, feasible result or a specific
unresolved decision. Resolve factual gaps yourself or name missing evidence.

## 4. Ask only what changes the outcome

If no decision remains, skip to step 5. Otherwise ask the question that
settles the most dependent cases first, in the user's language.
For multiple decisions, use `/step-by-step` when available. Ask one question
per turn with the interactive question tool, or plain text if unavailable.
Show the same case under each option. Recommend one and give the reason.
If the difference is hard to see, use a small comparison as in `/show-me`.

Illustration: Monday's export succeeded. Tuesday's failed.

```text
What should the "Latest export" link open?
- Monday's file (recommended for downloading the last usable copy)
- Tuesday's failure report (for diagnosing the last attempt)
```

Record the answer with its scope. Replay the same case, its boundary and
all affected examples from step 3. Drop questions the answer settled.
If the user defers a decision, leave it open rather than asking it again.

**Done when:** every remaining unknown is explicitly deferred or depends on
unavailable evidence. Otherwise continue with the next unresolved question.

## 5. Return the contract in chat

Use stable rule and example IDs so a later ticket can reuse the inputs
and a PR can compare actual results with the original expectations.
Show only active rules, relevant constraints and unresolved decisions.

```text
Goal: <who needs what result and why, if known>
Scope: <included behavior and exclusions>
Constraint [<source>]: <limit that affects the result, if any>
R1 [accepted, <source>]: <condition -> behavior>
  E1: <input and action> -> <expected result>
Open: <case ID, input, competing results and missing decision or evidence, or none>
Status: READY | BLOCKED
```

Check every rule against its source and every example against all active
rules. If a correction changes an answer, repeat steps 3 and 4.
Use READY only when the outcome is clear, every active rule has a testable
example and no unresolved decision or constraint can change the result.
Otherwise use BLOCKED and name what would resolve it.

**Done when:** the contract distinguishes expected results from observed
ones and explains the status. Return to the caller without asking for
a second sign-off. If BLOCKED, stop the affected work. If READY, resume
only work the user already authorized.

## Gotchas

- An example tests a rule. Agreement on that case alone does not extend
  the rule to other cases.
- If the user corrects a premise, retire conclusions that depended on it.
  Recheck their sources before carrying them forward.
- READY describes requirements, not permission to act. This skill does
  not edit files, publish tickets or start implementation.
