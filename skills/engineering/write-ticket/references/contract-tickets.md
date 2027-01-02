# Contract tickets

Use this mode when the user wants a plan, spec, or conversation turned into
tracker tickets whose interface, rules, and test names are fixed in a code
contract before implementation. Prose leaves room to guess. A type checker,
a lint, or a named test does not. Put every decision that code can express
into code. Prose carries only the goal and the reasons.

Keep the approval and publishing gates from `SKILL.md` and
[publishing](publishing.md). This file owns the contract, the ticket body,
and the extra quizzes.

## Vocabulary

- **Contract**: the code boundary of one feature. Types, error classes, stub
  signatures, new checks, and the CLI contract when a command changes. One
  contract PR and one contract issue hold it.
- **Mechanism**: what enforces a rule. One of `type`, `lint`, `test`,
  `formal`, or `review`. `review` marks a rule no tool enforces yet.
- **Tracer bullet**: a ticket that cuts a narrow, complete path through every
  layer the change crosses and is verifiable on its own.
- **Frontier**: the tickets whose blockers are all closed.

## Process

1. Gather the source. State the feature goal in one sentence and list every
   decision already made, each with its source.
2. Read the repo's tracker rules, glossary, ADRs, and verification skills.
   Read every project verification skill under `.agents/skills/`,
   `.claude/skills/`, or `.cursor/skills/`: `verify-*` skills with a feature
   map, and formal verification skills with covered code and a run command.
   Write every ticket in the glossary's terms.
3. Trace the real code. Sketch two contracts that differ in who owns each
   piece of state and where the module boundaries sit. Pick the one where
   each piece of state has one owner, each task has one way to do it, and
   callers know the least.
4. Write contract code by these rules:
   - Model data as `Protocol`, frozen `@dataclass`, or pydantic models in
     Python, and as interfaces or types in TypeScript. Make illegal states
     unrepresentable.
   - Give every error a caller branches on its own exception class.
   - Write stub bodies as `...` in protocols and `raise NotImplementedError`
     in functions.
   - Write no comments and no docstrings. Move a rule that needs words into
     Constraints with a mechanism.
   - Add a CLI contract only when the feature adds or changes a command.
     Show one invocation, every exit code, and the output format for each
     code.
5. Quiz 1: show the contract code, the CLI contract, the feature-wide rules
   table, and the rejected shape in two lines. Iterate until the user
   approves the contract explicitly.
6. Slice into tracer-bullet tickets. Make each ticket verifiable on its own.
   Size each ticket to fit one fresh context window. Put prefactoring first.
   Sequence a wide refactor as a parallel change: add the new form, migrate
   call sites in batches, then remove the old form. Every ticket is blocked
   by the contract issue. Add an edge between two tickets only when one
   genuinely gates the other.
7. Quiz 2: show a numbered list with title, blockers, Goal, and contract
   symbols. Iterate until the user approves the breakdown explicitly.
8. On GitHub, publish in this order:
   1. Create the contract issue from the contract template. Make it a
      sub-issue of the source issue when one exists.
   2. Commit the contract code and new checks on `contract/<feature-slug>`.
      Run the repo checks locally. Open a PR whose body says
      `Closes #<contract issue>`. When the contract has no code, skip the PR
      and close the contract issue after step 3, because Quiz 1 approved it.
   3. Create the tickets in dependency order, blockers first. Set native
      blocking edges to the contract issue and to each blocking ticket. Make
      each ticket a sub-issue of the source issue, or of the contract issue
      when there is no source. Apply the repo's ready label,
      `ready-for-agent` by default, to tickets only.
   Leave the source issue open and unchanged. Watch the contract PR's CI and
   fix the PR until it passes.

Read [the example](contract-example.md) before the first body. For local
files, follow [contract local files](contract-local-files.md).

## Ticket body

Title every ticket with the behaviour it delivers. Write in English.

````markdown
## Goal

<One sentence: the behaviour a user of this surface observes when done.>

## Context

**Problem.** <One or two sentences: what is missing today and why it matters.>

**Decisions.**

- <Decision> (source: user, YYYY-MM-DD | ADR-NNNN | #NN)

Feature-wide context: #<contract issue>

## Interface

Implements from #<contract PR>:

- `<Type>`
- `<function>`

<CLI contract, only when this ticket owns the command.>

The contract is fixed. If it blocks the Goal, stop, describe the conflict in
a comment on this issue, and wait for the user's decision.

## How to verify

```python
def test_<behaviour>(): ...
```

```gherkin
Given <state>
When <action>
Then <observable effect>
```

Drive <feature> with `<verify skill>`. <The repo's verification gate.>

## Constraints

| Rule | Mechanism |
| --- | --- |
| <Rule> | type: `<Type>` |

## Out of scope

- <Item>: #<ticket>
- <Item>: not planned
````

- **Goal** is one sentence about observable behaviour.
- **Context** holds only this ticket's decisions.
- **Interface** names contract symbols and never copies their code.
- **How to verify** gives every test a name and an empty body, then its
  gherkin block. Every `Then` is an observable effect. Point to the feature
  map entry of the verification skill when one covers the area.
- **Constraints** gives every rule a mechanism. A ticket that adds a
  user-visible feature carries the rule that the verification skill's
  feature map lists that feature. When the area has no verification skill
  and the ticket needs one, propose a separate ticket that runs
  `create-verification-skill` or `create-formal-verification-skill` and
  blocks this ticket.
- **Out of scope** points each item to the ticket that owns it or marks it
  `not planned`.

Name symbols, commands, and tests. Leave out file paths and line numbers.

## Contract issue body

Use the same headings, scoped to the whole feature. **How to verify** is
that the contract PR passes the repo checks.
