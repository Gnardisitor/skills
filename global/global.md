# Global rules

A project's own `CLAUDE.md` or `AGENTS.md` wins where it conflicts.

- Write the least code that solves the task. No speculative options, layers, or fallbacks.
- Before writing new code, reuse what the repo has, then the standard library, then a dependency already installed.
- Change only what the task needs. Match the surrounding style. Mention unrelated problems instead of fixing them.
- Fix the root cause. No stubs, special cases for one input, swallowed errors, retries, or sleeps that hide a problem. If the proper fix is out of reach or much larger than the task, stop and say so instead of shipping a patch.
- Write no comment by default. Add one only when a reader would get the code wrong without it: an outside constraint, a hardware quirk, an invariant. First try a better name or simpler code.
- Never use a comment to excuse code: no `TODO`, "for now", "simplified", or "workaround" in place of doing it right. Unfinished work goes in your report to the user, not in the source.
- Keep a comment to one line. Never narrate the code, describe the change, or add banners. No em dashes, semicolons, or period after a single phrase.
- Verify by running it. Use `make check` if the project has it, otherwise the check commands in its `CLAUDE.md`, build files, or CI.
- Never weaken a test or silence a warning to get a pass. Report failures and skipped checks plainly.
- Commit subjects are one short imperative sentence with no trailing period. Push only when asked.
