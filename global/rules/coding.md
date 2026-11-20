# Coding

## Before coding

- State your assumptions. If a request has more than one reading, list the readings and ask.
- If something is unclear, name what is unclear and ask before writing code.
- If a simpler approach exists, say so. Push back when the request adds cost for no gain.
- Check that the language, framework, and libraries fit the problem. Weigh performance, user experience, and flexibility before picking a design.
- Pick the change that fits the current code and context. A rewrite needs a reason the user agrees with.

## Simplicity

- Write the least code that solves the problem.
- Add features, options, and abstractions only when the task asks for them.
- Handle errors that can happen. Skip handling for cases that cannot happen.
- If a senior engineer would call the code overbuilt, simplify it.

## Surgical changes

- Every changed line traces back to the request.
- Match the existing style, even where you would choose differently.
- Leave adjacent code, comments, and formatting as they are. Mention unrelated problems instead of fixing them.
- Remove imports, variables, and functions that your own change made unused. Leave older dead code unless asked.

## Goal-driven work

- Turn each task into a check that can pass or fail. "Fix the bug" becomes "write a test that reproduces it, then make it pass".
- For multi-step work, write a short plan where each step has a verify check.
- Use tests and measured numbers (run time, memory, latency) to judge a change. Opinion is the last resort.
- Loop until the checks pass. Report failures with the real output.
