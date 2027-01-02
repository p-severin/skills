---
name: write-ticket
description: "Use when the user asks to draft, create or update issue tracker tickets from a request, conversation, plan or specification, including tickets whose interface is fixed in a code contract."
metadata:
  version: "2.0.0"
---

# Write a ticket

## Goal

Give an agent without the conversation enough information to solve one
problem and prove the result. Preserve the user's intent from the request
through the examples a reviewer will check in the PR.

## 1. Recover the intended outcome

Read the request, corrections, agreed decisions and any linked spec or issue,
including comments. For updates, read the current ticket and its links first.
Check the project's tracker rules, terms, architecture decisions and
verification instructions. Trace the affected behavior in the repository.
Reproduce a reported failure when safe. If the cited example changed, test
its original condition separately. Distinguish current evidence from the
report. Flag work already done instead of drafting a duplicate fix.

State who needs what result and why. Use the user's words for the purpose.
Code shows what happens now. An existing PR or an agent's example can
misstate the goal. Leave unstated motives out.

If the sources still allow different outcomes, use `/clarify-requirements`.
If unavailable, show the competing results for one input. Ask one question
only if the answer changes success, scope, cost, deadline or safety. Reuse
prior answers. Label visible, reversible defaults as assumptions. If the
user defers a blocking decision, identify the affected work and continue
with independent drafts.

**Done when:** each requested outcome has a source or a named blocker.

## 2. Choose the scope and the interface

Aim for one problem, one ticket and one PR. Keep tests and documentation
with the behavior. If the request spans multiple outcomes, dependencies or
a migration, read [references/splitting.md](references/splitting.md).

Leave implementation choices open unless an agreed constraint requires
one. If separate consumers must agree on a new or changed interface, or
the user requires a fixed contract, read
[references/technical-contract.md](references/technical-contract.md).
If the user wants tickets whose interface, rules, and test names are
fixed in a code contract before implementation, read
[references/contract-tickets.md](references/contract-tickets.md).
Reuse an existing contract when it already settles the interface.

**Done when:** each outcome belongs to one ticket. Each required technical
choice names the constraint or consumer that depends on it.

## 3. Draft the ticket

Use [assets/ticket.md](assets/ticket.md) for each ticket. Omit empty
sections. Follow the project's language and template. For an update, show
what changes and preserve unrelated text, decisions and completed work.

- Open with the problem and intended result. Read the installed `/show-me`
  instructions and show one input and the expected change. Draw branches
  only when they matter. If unavailable, use a small before/after comparison.
- Reuse rule and example IDs from the requirements or existing ticket.
  Assign new IDs only to new rules and examples. Keep each rule's original
  condition and source. Mark illustrative details so a test does not freeze
  arbitrary wording or data.
- Pair each rule with a checkable example. Name the input, action and
  observable pass condition. Specify how to collect evidence for each ID
  using the project's checks. Leave actual results for the PR.

For example, if the user wants the latest successful export:

```text
R1 [request]: A failed export must not replace the last usable file.
E1 [R1]: Monday succeeds, Tuesday fails -> Latest downloads Monday's file.
Verify E1: Compare the downloaded contents with Monday's export.
```

The days illustrate the order. The rule applies on any day.

**Done when:** someone can tell what would fail each example and how to
check it without access to the conversation.

## 4. Check the draft against the sources

Read the ticket alone. Can a new agent identify the problem, first action,
limits and proof of success? Then compare it with the original decisions:

- Account for each request with a ticket, existing coverage or an explicit
  gap. Trace criteria and exclusions to their sources. Resolve conflicting
  predictions for the same input.
- Check that every rule has an example and every example has a verification
  step. Preserve IDs for `/write-pr` to report evidence or missing checks.
- Confirm real dependencies. Distinguish missing decisions from work that
  is fully specified but waiting for a prerequisite.

Fix gaps and repeat. If a gap remains, mark that ticket blocked and name
what would unblock it. Do not mark it ready to start.

**Done when:** each ticket passes the checks or states its blocker.

## 5. Stop at the requested boundary

For a draft, return the text in chat and stop. To create or update tickets
in a tracker or local files, follow
[references/publishing.md](references/publishing.md) before any writes.

**Done when:** the user has the drafts, a breakdown awaiting approval, or
verified links to the approved changes.

## Gotchas

- A broad parent issue can contain unrelated fixes. Shared files alone do
  not make one task depend on another.
- A decision to ask about two missing inputs together does not apply to
  every pair. Keep the condition even when shortening a ticket.
- A ready ticket is not permission to publish it or implement the feature.
