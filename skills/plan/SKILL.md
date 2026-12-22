---
name: plan
description: Settle the open decisions for a piece of work, then write a plan file
disable-model-invocation: true
argument-hint: <what to build or change>
---

Plan this work: $ARGUMENTS

Write no code. The result is one plan file that a fresh session can carry out without this conversation.

1. **Explore.** Read the project's `CLAUDE.md`, its existing plans, and the code this touches. Look up anything the repo or docs can answer. Test a risky assumption with a throwaway experiment when that is cheap.
2. **Ask.** Raise only decisions that are the user's: scope, behavior, tradeoffs, and anything costly to reverse. Ask them together, each with your recommendation and its reason. Ask again only if the answers open new ones. If a simpler approach exists, say so here.
3. **Write.** Use the place the project already keeps plans. Otherwise create `docs/plans/<slug>.md`. Scale it to the work, since a small change needs ten lines.

```markdown
# <Title>

Goal: <what is true afterwards, and for whom>

## Decisions
- <choice>: <reason, and the rejected option if it was close>

## Out of scope
- <what someone might wrongly assume is included>

## Done when
- [ ] <observable result, with the command or value that proves it>

## Tasks
- [ ] 1. <outcome>. Check: <command or observation>
- [ ] 2. <outcome>. Check: <command or observation>

## Notes
```

Each task is a slice that works and can be verified and committed on its own. Put the riskiest first. Name the files and interfaces that matter, and leave the implementation open. Mark dependencies only where the order is not enough.

For large or risky work, have one subagent with a fresh context read only the plan and the repo, and report gaps, wrong assumptions, and anything it would have to guess. Fix the plan before showing it.

Show the user the tasks and any assumption you made. Stop there. Do not start the work.
