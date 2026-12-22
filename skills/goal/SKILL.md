---
name: goal
description: Work through a whole plan or goal without stopping, with review and a commit per task
disable-model-invocation: true
argument-hint: "[plan file or goal]"
---

Finish all of this: $ARGUMENTS

With no argument, use the project's current plan. If you are given a goal and no plan exists, write a short task list with a "done when" check for each and start. Ask first only if a wrong guess would waste the work.

Before the first task, note the starting commit and check for uncommitted changes. If you are on the default branch, create a branch. An uncommitted plan file is expected, so commit it first. Ask about any other changes. Find the project's checks and run them, so you know what already fails.

For each task:

1. Read the code, make the change, and add a test where behavior could break again.
2. Run the task's check and the project's checks, and cut every comment that is not essential. Fix the cause of what fails, not the symptom.
3. Tick the task only if it is fully done, with no stub or patch standing in for it, and note anything the next task or session needs.
4. Commit that task alone. Start the next one without waiting.

When all tasks are done:

1. Start one subagent with a fresh context to review everything since the starting commit. Tell it to read `~/.claude/skills/review/SKILL.md` and follow it, and give it the commit and the plan path.
2. Verify each finding yourself. Fix the real ones and commit.
3. Prove every "done when" item by running it, tick it, and commit the plan.

Use the same review after a single task when that task is risky: concurrency, security, data loss, or a public interface.

Keep going through ordinary difficulty. Stop only when:

- a decision belongs to the user and the plan does not settle it
- the next action is destructive, or reaches outside the repo
- three different attempts at the same problem failed. Do not settle for a patch to keep going

If only one task is blocked, note it and do the others first. Before stopping, record the state in the plan and commit it.

Report what is done, what is not, the evidence for each "done when" item, and decisions you made that the user may want to change.
