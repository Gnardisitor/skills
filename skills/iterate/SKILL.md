---
name: iterate
description: Loop implement and review over a planned feature, one ticket at a time, until its todo is empty
disable-model-invocation: true
---

Drive a planned feature to done. Each cycle is one ticket: implement, review, fix, close. Keep cycling until no ticket is left.

## Start

Read `docs/todo.md` and pick the active feature. If the user named one, use it. If there is no feature folder, tell the user to run `/plan-feature` and stop. If there is no roadmap either, suggest `/plan-project`.

## Cycle

1. Record the base: `git rev-parse HEAD`.
2. Run the `implement` skill on the next `ready` ticket whose blockers are `done`.
3. Run the `review-code` skill against the base.
4. Fix every must-fix finding with the red, green, measure steps from `implement`. Commit the fixes. Review again against the same base. Stop after three review rounds on one ticket and ask the user.
5. For consider findings, apply the ones that are cheap and clearly right. List the rest for the user.
6. Confirm the ticket is `done` in the feature `todo.md`.
7. Post a status of at most five lines:

   ```
   Ticket 03 Add header row: done (a1b2c3d)
   Tests: 42 pass. Metrics: parse-time 31 ms (target < 50 ms)
   Open considers: rename Table.rows to Table.records?
   Next: 04 Quote fields with commas
   ```

8. Continue with the next ticket without waiting, unless one of the stop conditions holds.

## Stop and ask when

- A decision is needed that the plan does not settle.
- A metric target or acceptance test looks wrong.
- The same must-fix finding survives three review rounds.
- Every remaining ticket is blocked.
- Tests fail for a reason outside the ticket.

Before stopping for any reason, write a dated note in the feature `todo.md` that says where work stopped and what the next agent should do.

## Finish

When every ticket is `done`:

1. Run the full test suite and `measure.py` on `metrics.md` one last time.
2. Move the feature from Active to Done in `docs/todo.md` with the date. Set its roadmap status in `docs/plan.md` to `done`.
3. Ask the user whether `README.md`, `docs/user/`, or `docs/architecture.md` need updates. If yes, run the `write-docs` skill.
4. Report the commits, test count, and final metrics. Name the next roadmap item and suggest `/plan-feature` for it.
