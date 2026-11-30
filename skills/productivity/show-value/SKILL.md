---
name: show-value
description: "Use when the user asks about practical value, gains, drawbacks, whether something is worth using, or which option to choose."
metadata:
  version: "1.0.0"
---

# Show Value

## Goal

Translate what any thing does into the concrete value and material drawbacks it creates relative to the user's goal, priorities, and current alternative. Add a conditional recommendation only when the user is making a decision.

## Workflow

1. **Establish the user's frame**
   - Reuse facts already clear from the conversation.
   - Identify the user's goal, 1–3 priorities, and current approach or realistic alternative.
   - If any item is missing, ask for all missing items in one short message before analyzing value.
   - Confirm your interpretation only when the answers remain ambiguous.
   - **Done when**: the goal, 1–3 priorities, and comparison baseline are explicit.

2. **Establish the facts**
   - Separate what the subject does from what that changes for the user.
   - Verify prices, current features, versions, limits, and other facts that may have changed.
   - Use verified facts without adding source links unless the user asks for them.
   - Quantify an effect only when evidence supports the number. Otherwise, state a concrete relative effect and its mechanism.
   - Mark material uncertainty instead of converting it into a confident claim.
   - **Done when**: every material factual claim is supplied by the user, verified, or clearly marked uncertain.

3. **Calculate and show the value delta**
   - Treat **value delta** as the change from the comparison baseline, not as a feature of the subject itself.
   - For each subject, connect four parts: baseline → mechanism → practical effect → relevant priority.
   - Make the delta visible with the smallest useful artifact: commands, code, or a concrete scenario under explicit localized **Before** and **After** labels.
   - Prefer the strongest concrete consequence over a list of generic benefits.
   - Include only drawbacks, costs, risks, or limits that could change the user's decision.
   - **Done when**: every subject has a compact example and a concrete effect tied to a priority and compared with the baseline.

4. **Choose the output branch**
   - Read `assets/output-templates.md#single-thing` when explaining one subject without making a choice.
   - Read `assets/output-templates.md#list-of-things` when explaining several subjects independently.
   - Read `assets/output-templates.md#decision-or-comparison` when the user asks whether something is worthwhile or which option to choose.
   - Match the user's language. Use a clear heading, a compact example, and one short value statement for each subject.
   - Use everyday words and whitespace instead of dense paragraphs. Use a table only when the user asks for one.
   - Expand beyond the template only when the user requests detail or a material risk needs explanation.
   - **Done when**: the selected template matches the request and every section is easy to scan.

5. **Add a recommendation only for a decision**
   - Balance gains and material drawbacks against the user's stated priorities and baseline.
   - State the condition that would reverse or materially weaken the recommendation.
   - Use numeric scoring only when the criteria and weights come from the user or reliable data.
   - **Done when**: a decision request has a clear, conditional recommendation, and a non-decision request has none.

6. **Verify before answering**
   - Check every statement against this list:
     - It explains a change for the user, not only a function or feature.
     - It names or makes clear the comparison baseline.
     - It connects the mechanism to a practical effect.
     - It relates the effect to a stated priority.
     - It shows the delta with a compact example and visible **Before** and **After** labels.
     - It includes each decision-changing drawback and no low-value caveat.
     - It contains no invented number or stale factual assumption.
     - Any recommendation follows the user's priorities and names a reversal condition.
   - Rewrite every statement that fails a check, then deliver the answer.
   - **Done when**: every applicable check passes.

## Example

Too generic:

> `fd` quickly finds files with simpler syntax than `find`.

Concrete value:

**Before**

```sh
find . -type f -iname '*report*'
```

**After**

```sh
fd report
```

> `fd` replaces an option-heavy search with the filename fragment you already know, which reduces typing and syntax recall during routine navigation.

The commands make the delta visible; the sentence explains why it matters without inventing a time-saving number.

## Gotchas

- **Feature as value**: “supports fuzzy search” states a capability; explain what effort, cost, quality, risk, or delay it changes.
- **Empty benefit words**: “faster,” “easier,” and “more productive” need the mechanism and the affected task.
- **Missing baseline**: a benefit has no useful size or meaning until it is compared with the user's current approach.
- **Exhaustive drawbacks**: long catalogs hide the few costs that could actually change the decision.
- **Weak tail comments**: omit observations such as “the benefit grows over time” unless they alter the user's decision.
- **Unlabeled contrast**: commands in one block force the reader to infer which is the baseline; separate them under localized **Before** and **After** labels.
- **Example without meaning**: follow the artifact with the practical consequence; code alone still leaves value implicit.
- **Forced verdicts**: explanatory questions need understanding, not an unsolicited recommendation.
- **Repeated discovery**: ask once for all missing context instead of conducting a multi-turn interview.
