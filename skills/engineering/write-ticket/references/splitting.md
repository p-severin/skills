# Split by outcome

For each candidate pair, test both directions. Could the user accept A,
deploy it, verify it and roll it back without B? Could they do the reverse?

- **Both:** split them, even if they share a parent, file or overall goal.
- **One:** if A can land alone and B requires it, make A a prerequisite of B.
  Name what B cannot do without A. A preferred order is not a dependency.
- **Neither:** keep them together if they must ship together. For a broad
  migration, look for a compatible intermediate state first.

Each ticket should deliver a result someone can demonstrate across the
layers it touches. Keep a small helper with its first use. A clarification,
regression test or documentation change for the same result belongs there
as well. Separate a prerequisite refactor only if it can land and pass its
own checks without the feature.

For a breaking migration, introduce the compatible form alongside the old
one. Move consumers in independently verifiable batches. Remove the old
form only after all consumers migrate. If no intermediate state can pass,
keep the coupled changes together and explain why.

**Check:** give drafts temporary IDs. Order prerequisites first. Reject
cycles, missing targets and edges without a concrete reason. List which
tickets can start now and which must wait.
