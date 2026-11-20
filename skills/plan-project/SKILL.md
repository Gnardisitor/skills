---
name: plan-project
description: Grill the user about a whole project or milestone, then write requirements, architecture, decisions, and the feature roadmap
disable-model-invocation: true
---

Turn a project idea or a new milestone into a roadmap of features. Grill first. Write docs only after the user confirms a shared understanding. Feature details come later in `/plan-feature`.

## 1. Load context

If `docs/` is missing, run the layout script first:

```bash
bash ~/.claude/skills/organize-repo/scripts/organize-repo.sh "<Project name>"
```

Read `CLAUDE.md`, `docs/requirements.md`, `docs/architecture.md`, `docs/plan.md`, `docs/todo.md`, and `docs/decisions/`. If the roadmap already has items, this run adds a milestone. Keep existing items unless the user says to change them.

Explore the existing code. Use a subagent for wide searches. Facts are your job. Never ask the user for something you can look up.

## 2. Grill

Interview the user until every decision is settled. Map the decisions as a **design tree**: each decision branches into the decisions that depend on it.

Work in **rounds**. The **frontier** is every open decision whose prerequisites are settled. Ask the whole frontier in one round. Number each question and give your recommended answer. Word each question so "yes" accepts the recommendation.

```
**Q1. <title>**: <question, with options if there are several>

Recommended: <answer and the one-line reason>
```

After each round, recompute the frontier and ask again. A question that depends on another open question waits for a later round.

The tree must reach these branches. Skip a branch only when the user says it does not apply.

- **Problem**: who needs this and what fails today without it
- **Users**: who uses it, on what platform, how often
- **Scope**: what is in this project or milestone, what is out
- **Stack**: language, framework, and key libraries, with the reason each fits. Weigh performance, user experience, flexibility, build and deploy cost, and what the user already knows
- **Budgets**: limits for time, memory, latency, binary size, startup, cost
- **Architecture**: the modules, their seams, and how data flows between them
- **Roadmap**: the features in build order. The first feature is the thinnest slice that works end to end
- **Done when**: testable statements with concrete values for each feature
- **Risks**: what could force a rewrite and how to find out early

Done when the frontier is empty and the user confirms the shared understanding. Ask: "Is anything left that I have assumed without asking?"

## 3. Write the docs

Fill each file. Replace every `{{...}}` and placeholder in angle brackets, and delete every `<!-- ... -->` guidance comment.

- `docs/requirements.md`: goal, users, numbered must-haves (R1, R2), constraints, out of scope.
- `docs/architecture.md`: stack table with reasons, module table, data flow, performance budgets.
- `docs/plan.md`: one block per feature (F1, F2) with status `idea`, goal, done-when, metrics, dependencies.
- `docs/todo.md`: list the roadmap items under Next.

For each decision that is hard to reverse, like the language or the storage format, create a decision record:

```bash
bash ~/.claude/skills/plan-feature/scripts/new.sh decision <slug> "<Title>"
```

## 4. Review the roadmap with the user

Show the roadmap: id, title, depends on, done-when. Ask whether the order is right, whether F1 is thin enough, and whether any item should merge or split. Revise until the user approves.

## 5. Check and commit

```bash
uv run ~/.claude/skills/write-docs/scripts/lint_prose.py docs
```

Fix every finding. Commit with `Plan <project or milestone name>`. Tell the user to run `/plan-feature F1` next.

Done when the lint exits 0, every roadmap item has testable done-when statements, and every stack choice has a reason.
