# Output Templates

Use the matching template as a default shape, not as text to reproduce mechanically. Translate every label into the user's language.

## Single Thing

````markdown
### <Thing>

**Before**

```<language when relevant>
<Current approach or alternative>
```

**After**

```<language when relevant>
<Approach using the subject>
```

**Gain:** <Mechanism → concrete effect tied to a priority.>

**Drawback:** <Only a cost, risk, or limit that could change the user's view.>
````

Use the smallest example that exposes the difference. Replace code with two short scenarios under the same labels when code or commands do not fit. Omit **Drawback** when none could change the decision.

## List of Things

````markdown
### <Thing>

**Before**

```<language when relevant>
<Alternative>
```

**After**

```<language when relevant>
<Subject>
```

**Gain:** <One sentence connecting the visible difference to a priority.>
````

Repeat the section for each item. Add a one-sentence **Drawback** only when it could change the decision. Do not add generic conditions or low-value caveats after the gain.

## Decision or Comparison

```markdown
## <Decision>

### <Option>

**Before:** <Current approach, command, code, or scenario.>

**After:** <The changed approach, command, code, or scenario.>

- **Gain:** <Baseline → mechanism → effect.>
- **Trade-off:** <Decision-changing drawback.>

**Bottom line:** <Choose, use, delegate, delay, or skip the subject> because <decisive reason tied to the top priority>.

**What would change the answer:** <Concrete condition that reverses or weakens the recommendation.>
```

Repeat the option section when comparing several choices. Add no numeric score unless its criteria and weights are grounded in user input or reliable data.
