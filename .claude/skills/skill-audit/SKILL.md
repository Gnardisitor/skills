---
name: skill-audit
description: Lint, evaluate, benchmark, and improve the skills in this repo against their evals and the previous git version
disable-model-invocation: true
---

Measure a skill, change it, measure again, and keep the change only if the numbers improve. Work on one skill at a time. Take the skill name from the user, or audit all skills when none is given.

All commands run from the repo root.

## 1. Lint

```bash
uv run .claude/skills/skill-audit/scripts/lint_skills.py [name]
```

Fix every finding before running evals. Lint findings are cheap to fix and make eval results noisy.

## 2. Check the evals exist

Each skill needs `evals/<name>/cases.json` and `evals/<name>/triggers.json`. The format is in [evals.md](evals.md). If either is missing, write it first:

- At least three cases: the common path, an edge case, and a case where the skill should refuse or stop.
- Every case has checks a script can verify. Add a `judge` rubric only for what scripts cannot check, like writing quality.
- Model-invoked skills need at least five prompts that should trigger and five near misses that should not.

Show the user the new cases and get approval before running them. Bad evals produce confident wrong conclusions.

## 3. Baseline

```bash
uv run .claude/skills/skill-audit/scripts/run_evals.py <name> --ref HEAD --repeat 3
```

`--ref HEAD` evaluates the committed version. Results go to `evals/results/<name>/`. The script prints pass rate, median time, median cost, and median turns.

## 4. Diagnose

Read the failed checks and the transcripts in the result folder. For each failure, name the cause in one line: missing step, vague completion criterion, wrong order, weak trigger wording, script bug, or bad eval. Fix bad evals in a separate commit before changing the skill.

Use the `writing-for-agents` skill for the vocabulary when the cause is in the wording.

## 5. Change one thing

Edit the skill to fix the top cause. One cause per round so the result says which change helped.

## 6. Compare

```bash
uv run .claude/skills/skill-audit/scripts/run_evals.py <name> --repeat 3
uv run .claude/skills/skill-audit/scripts/compare.py evals/results/<name>/<baseline>.json evals/results/<name>/<candidate>.json
```

Without `--ref`, the script evaluates the working tree. `compare.py` prints `keep`, `revert`, or `unclear` with the reason.

- `keep`: commit with a message that names the fix, like `Tighten implement completion criterion`.
- `revert`: `git checkout -- skills/<name>` and try the next cause.
- `unclear`: run with `--repeat 5` before deciding.

## 7. Triggers

For model-invoked skills, after any description change:

```bash
uv run .claude/skills/skill-audit/scripts/run_evals.py <name> --triggers
```

Every should-trigger prompt must fire the skill. No near miss may fire it.

## 8. Report

Post one table per skill: before and after pass rate, time, cost, turns, trigger accuracy, and the commits made. Add a dated note to `docs/todo.md` with what changed and what is still failing.

Done when every case passes on three repeats, or the user stops the loop.
