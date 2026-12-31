---
name: show-change
description: "Use when the user asks to see a proposed change, its trade-off, or how to tell it worked."
disable-model-invocation: true
metadata:
  version: "4.0.0"
---

# Show Change

## Goal

Help the reader see one concrete case, the before and after, the trade-off,
and the check that shows whether the change worked.

## Workflow

### 1. The case

Show what is wrong today on one concrete example. Name the input, the actual
result, and the consequence. If evidence is missing, name the gap. Label an
invented example as illustrative.

**Done when:** the reader can point to the mismatch on that one case.

### 2. The change

Show before and after as a diagram of that same case. Keep the input fixed.
Mark which step changes and which stays.

```text
Today:     saved order "12 Park St, flat 8" -> printer gets "12 Park St" -> label omits flat 8
Proposed:  saved order "12 Park St, flat 8" -> printer gets both lines     -> label shows flat 8
```

Use HTML only when the user asks or a static diagram cannot show the mismatch.
Start from [the optional shell](assets/lavish-template.html) and its
[Soft Slate theme](assets/lavish-theme.css).

**Done when:** the reader can follow the same input through today's result
and the proposed result.

### 3. Value

State what the reader gains, what they lose or pay, and what would change
the choice. Include doing nothing when that works today.

Before recommending that an option works for the user, try the deciding
feature in their environment. Documentation and `--help` show that a feature
exists, not that it works there. Run the smallest trial that changes nothing.
If it fails, report that and stop. Never open stored logins, cookies, or
browser profiles. If no such trial exists, say that you did not test it.

**Done when:** the gain, the cost, and the reversing condition are visible
on the same case.

### 4. Proof

Name the check that shows the change worked, and a nearby case that should
stay unchanged. Separate an expected result from a measured one.

**Done when:** the reader knows what to look at and what counts as a pass.

## Example

A customer asked for delivery to flat 8. The saved order says "12 Park St,
flat 8". The courier label says "12 Park St". The printer received only the
first address line.

Gain: the courier sees the flat. Cost: the printer job now needs two lines.
Reconsider if labels cannot fit a second line. Proof: reprint that order and
look for "flat 8". Also print an order with no flat number; the street should
still print once. Neither test has run yet.

## Gotchas

- A green "After" can look like a test result. Put the status next to the claim.
- Lavish reloads on HTML writes. Copy the stylesheet beside the file first.
