---
name: implement
description: Implement the next ticket of a planned feature test-first, measure it, and commit. Use when the user asks to implement, build, or continue a ticket or feature that has a docs/features/ folder, or to fix a bug test-first.
---

Implement one ticket with red, green, measure. One ticket per run.

## 1. Pick the ticket

Read `docs/todo.md`, then the active feature's `todo.md`, `spec.md`, and `metrics.md`. If the user named a ticket, use it. Otherwise take the first `ready` ticket whose blockers are all `done`. State the ticket number and title. Set its status to `in-progress`. On the first ticket of a feature, set the roadmap status in `docs/plan.md` to `in-progress`.

If there is no feature folder, the work is a bug fix or a small change. Write the failing test that reproduces it first, then follow steps 3 to 6 without the docs updates.

## 2. Find the commands

Get the test, single-file test, lint, and build commands from the project `CLAUDE.md`. If they are missing, find them, then add them to the Commands table.

## 3. Red, green

For each acceptance test the ticket lists, in order:

1. **Red**: write the test at the seam named in `spec.md`. Run it. Confirm it fails for the expected reason. A test that passes before the code exists is wrong.
2. **Green**: write the least code that makes it pass. Run the single test file.

One test, then one implementation. Never write a batch of tests first. Read [tests.md](tests.md) before writing the first test of a session.

Run the full test suite once all of the ticket's tests pass.

## 4. Measure

If `metrics.md` has targets, run:

```bash
uv run ~/.claude/skills/implement/scripts/measure.py docs/features/<folder>/metrics.md
```

It runs each command, appends a row to Results, and exits 1 when a metric misses its target or regresses past its tolerance against the last result. On a miss, profile, fix, and measure again. If a target looks wrong, ask the user before changing it.

## 5. Self-check

Read your diff against the global rules: surgical changes, simplicity, comment rules. Run the comment lint on the diff:

```bash
uv run ~/.claude/skills/review-code/scripts/lint_comments.py --diff HEAD
```

Fix every finding.

## 6. Record and commit

- Set the ticket status to `review`. `/review-code` sets it to `done`.
- Add a dated note under Notes in the feature `todo.md` with anything the next agent needs: a surprise, a workaround, a follow-up. Skip the note if there is nothing new.
- Commit with one imperative sentence that names the behavior, like `Add CSV export for single table`. End with the `Co-Authored-By` trailer.

Done when the ticket's tests pass, the full suite passes, metrics pass, and the commit exists.
