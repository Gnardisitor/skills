---
name: implement
description: Do one small step of work, verify it, and stop for the user
disable-model-invocation: true
argument-hint: "[task number or description]"
---

Do one step: $ARGUMENTS

With no argument, take the first unchecked task in the project's current plan. If several plans are open and the conversation does not settle which, ask. A described step needs no plan file.

1. Say in one line what you are about to do and how you will check it.
2. Read the code around it. For a bug, reproduce it and find the root cause before changing anything.
3. Make the change. Add a test where behavior could break again, and see it fail without the change.
4. Run the task's check, then the project's checks. If the full test run is slow, run the tests that matter and say which you ran.
5. Read your own diff. Cut whatever the step did not need and every comment that is not essential, and replace anything that only hides a problem with a real fix.
6. If there is a plan, tick the task and add a note only for something the next session must know.

If the plan turns out to be wrong, stop and say what you found. Do not work around it, and do not tick a task that is only partly done.

Then stop. Report what changed, what you ran and its result, and the next task. Leave the change uncommitted for the user to look at, unless they asked for a commit.
