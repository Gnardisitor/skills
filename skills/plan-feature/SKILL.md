---
name: plan-feature
description: Grill the user about one roadmap item or new feature, then write its spec, tickets, and metric targets from templates
disable-model-invocation: true
---

Turn one feature into docs that an agent can implement test-first. Grill first. Write docs only after the user confirms a shared understanding.

## 1. Load context

Read `CLAUDE.md`, `docs/plan.md`, `docs/todo.md`, `docs/requirements.md`, `docs/architecture.md`, and `docs/decisions/`. If `docs/` is missing, tell the user to run `/organize-repo` first and stop.

Find the feature in the roadmap. The user names it by id (`F2`) or title. If it is not in `docs/plan.md`, add it as a new roadmap block first and confirm its goal and done-when with the user.

Explore the code the feature touches. Use a subagent for wide searches. Facts are your job. Never ask the user for something you can look up.

## 2. Grill

Interview the user until every decision is settled. The roadmap already holds the goal, the done-when statements, and the stack. Start from those and ask only what they leave open.

Map the decisions as a **design tree**: each decision branches into the decisions that depend on it. Work in **rounds**. The **frontier** is every open decision whose prerequisites are settled. Ask the whole frontier in one round. Number each question and give your recommended answer. Word each question so "yes" accepts the recommendation.

```
**Q1. <title>**: <question, with options if there are several>

Recommended: <answer and the one-line reason>
```

After each round, recompute the frontier and ask again. A question that depends on another open question waits for a later round.

The tree must reach these branches. Skip a branch only when the user says it does not apply.

- **Behavior**: inputs, outputs, errors, edge cases the user cares about
- **Seams**: the public interfaces tests will drive. One line each on what a test there catches and misses
- **Fit**: whether the current stack suits this feature. If not, what to add and why
- **Metrics**: what to measure (run time, memory, latency, binary size, startup) and the target for each
- **UX**: what the user sees, waits for, and can undo
- **Risks**: what could force a rewrite of this feature later

Done when the frontier is empty and the user confirms the shared understanding. Ask: "Is anything left that I have assumed without asking?"

## 3. Create the feature folder

```bash
bash ~/.claude/skills/plan-feature/scripts/new.sh feature <slug> "<Title>" <roadmap id>
```

The script prints the folder path, like `docs/features/0003-csv-export/`, and adds the feature to `docs/todo.md` under Active.

## 4. Fill the docs

Fill each file in the new folder. Replace every `{{...}}` and delete every `<!-- ... -->` guidance comment.

- `plan.md`: the link to the roadmap item, the approach, the feature decisions, rejected options with the reason, risks.
- `spec.md`: one section per behavior. Each behavior has acceptance tests written as Given, When, Then, with concrete values. Name the seam each test drives. Every done-when statement from the roadmap maps to at least one test.
- `metrics.md`: one row per metric with the target and the exact command that measures it.
- `todo.md`: tickets as **tracer bullets**. Each ticket is a thin vertical slice through every layer, verifiable on its own, small enough for one session. List the acceptance tests each ticket makes pass and the tickets that block it. Put any prefactoring first.

In `docs/plan.md`, set the item's status to `planned` and its folder to the new path. Remove it from Next in `docs/todo.md`.

For each decision that is hard to reverse, create a decision record:

```bash
bash ~/.claude/skills/plan-feature/scripts/new.sh decision <slug> "<Title>"
```

## 5. Review the tickets with the user

Show the ticket list: title, blocked by, acceptance tests. Ask whether the size is right, the blocking edges are right, and anything should merge or split. Revise until the user approves.

## 6. Check and commit

```bash
uv run ~/.claude/skills/write-docs/scripts/lint_prose.py docs/plan.md docs/features/<folder> docs/decisions
```

Fix every finding. Commit with `Plan <feature title>`. Tell the user to run `/iterate` or `/implement` next.

Done when the lint exits 0, every ticket lists its acceptance tests, every roadmap done-when maps to a test, and every metric has a command.
