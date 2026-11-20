---
name: review-code
description: Review changes since a commit, branch, or tag on three axes (standards, spec, metrics) and report findings by severity. Use when the user asks to review a diff, branch, PR, ticket, or work in progress, or when a ticket reaches status review.
---

Review the diff between `HEAD` and a base on three separate axes. Report each axis on its own. A change can pass one axis and fail another.

## 1. Pin the base

Use the base the user gave. In `/iterate`, the base is the commit before the ticket started. Otherwise ask.

```bash
git rev-parse <base>
git log --oneline <base>..HEAD
git diff --stat <base>...HEAD
```

Stop here if the base does not resolve or the diff is empty.

## 2. Run the checks

Run all of these. Each one that applies must pass before a ticket is `done`.

```bash
uv run ~/.claude/skills/review-code/scripts/lint_comments.py --diff <base>
uv run ~/.claude/skills/write-docs/scripts/lint_prose.py <changed .md files>
```

Also run the project's test suite, linter, and type checker from `CLAUDE.md`. If the feature has `metrics.md`, run:

```bash
uv run ~/.claude/skills/implement/scripts/measure.py docs/features/<folder>/metrics.md --dry-run
```

## 3. Review standards and spec in parallel

Start two subagents in one message, each with a fresh context. Give each the base, the commit list, and the diff command.

**Standards agent.** Give it the paths to `~/.claude/CLAUDE.md`, the project `CLAUDE.md`, and any `CONTRIBUTING.md`. Paste the smell list below. Brief: "Report every place the diff breaks a documented rule. Cite the file and rule. Report baseline smells as judgment calls. A project rule overrides a smell. Skip what the linters already catch. Under 400 words."

**Spec agent.** Give it the feature `spec.md`, `plan.md`, and the ticket from `todo.md`. Brief: "Report (a) acceptance tests the ticket lists that are missing, weak, or tautological, (b) behavior the spec asked for that is missing or wrong, (c) behavior the diff adds that nobody asked for. Quote the spec line for each finding. Under 400 words."

Skip the spec agent when there is no spec, and say so in the report.

### Smell baseline

Each smell is a judgment call. A documented project rule overrides it.

- **Mysterious name**: a name that hides what the thing does. Rename it.
- **Duplicated code**: the same logic in two places in the diff. Extract it.
- **Feature envy**: a function that uses another object's data more than its own. Move it.
- **Data clumps**: the same fields always passed together. Make a type.
- **Primitive obsession**: a string or number standing in for a domain concept. Give it a type.
- **Repeated switches**: the same branch on the same type in several places. Use one map or polymorphism.
- **Shotgun surgery**: one change forces edits across many files. Gather what changes together.
- **Speculative generality**: hooks, options, or layers the spec does not need. Inline them.
- **Middle man**: a function that only forwards. Call the target directly.
- **Comment as excuse**: a comment that explains unclear code. Clarify the code and drop the comment.

## 4. Report

Use this shape. Keep each axis separate. Do not rerank across axes.

```
## Checks
tests: pass | comments: 2 findings | prose: pass | metrics: parse-time regressed 18%

## Standards
- must-fix  src/io/csv.py:41  semicolon in comment (global rules, comments)
- consider  src/io/csv.py:12  possible feature envy: write_row reads Table internals

## Spec
- must-fix  T2.3 missing: no test for an empty table
- consider  adds a --delimiter flag the spec does not ask for
```

Severity:

- **must-fix**: a failed check, a broken documented rule, a missing or wrong acceptance test, a metric miss.
- **consider**: smells, scope creep, naming. The user or `/iterate` decides.

## 5. Close the ticket

- With no must-fix findings, set the ticket status to `done` in the feature `todo.md`.
- Otherwise leave it at `review` and list the must-fix items under Notes.

Refactoring belongs here, not in the red and green loop. Apply an agreed refactor in its own commit, with the tests green before and after.
