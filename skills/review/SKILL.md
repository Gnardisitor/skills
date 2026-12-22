---
name: review
description: Review a diff against its plan and the project's rules, and report only verified problems
disable-model-invocation: true
argument-hint: "[commit, branch, or PR] [plan file]"
---

Review: $ARGUMENTS

With no argument, review the uncommitted changes, including untracked files. If there are none, review the branch since it left the default branch. Change no files.

Read the diff, then the code around it. Find the plan or issue it came from, if there is one. Look for, in this order:

1. **Bugs.** Wrong results, missed edge cases, races, leaks, broken callers, security holes.
2. **Patches.** Symptoms hidden instead of causes fixed: stubs, hardcoded cases, swallowed errors, sleeps, loosened tests. Treat a comment that excuses the code as a sign of one, and judge the code under it.
3. **Plan.** Required behavior that is missing or wrong, and behavior nobody asked for.
4. **Tests.** Changed behavior with no test, and tests that would pass with the code broken.
5. **Excess.** Code that could be deleted, duplicated helpers, needless abstraction, noisy comments.
6. **Rules.** Breaks with the project's `CLAUDE.md`, or the rules in `~/.claude/global.md` and `~/.claude/rules/`.

Run the project's checks.

Try to disprove each finding before you report it: trace the callers, or write a quick test outside the repo. Drop it if it does not hold. Skip anything that is only taste.

Report the most serious first:

`path/file.rs:41` **must fix** or **consider**: what goes wrong, with the input or state that triggers it, and the fix in a sentence.

End with what you ran and what you could not check. If nothing is wrong, say so in one line.
