# Eval format

## cases.json

`evals/<skill>/cases.json` holds a list of cases. Each case runs `claude -p` once per repeat in a fresh copy of its fixture.

```json
[
  {
    "id": "feature-json-flag",
    "fixture": "small-cli",
    "setup": "bash ~/.claude/skills/organize-repo/scripts/organize-repo.sh Demo",
    "prompt": "/plan-feature add a --json flag. Answers: yes to every recommendation.",
    "timeout": 600,
    "max_turns": 60,
    "checks": [
      {"type": "exists", "path": "docs/features/0001-*/spec.md"},
      {"type": "contains", "path": "docs/features/0001-*/spec.md", "pattern": "Given .* when .* then"},
      {"type": "absent", "path": "docs/features/0001-*/plan.md", "pattern": "\\{\\{"},
      {"type": "command", "run": "uv run ~/.claude/skills/write-docs/scripts/lint_prose.py docs", "exit": 0},
      {"type": "output", "pattern": "iterate"}
    ],
    "judge": "The spec lists concrete values in every acceptance test and no test restates the implementation."
  }
]
```

| Field | Required | Meaning |
| ----- | -------- | ------- |
| `id` | yes | Unique within the skill |
| `fixture` | no | Folder in `evals/<skill>/fixtures/` copied as the working directory. Empty git repo when missing |
| `setup` | no | Shell command run in the copy before the prompt. Its changes are committed |
| `prompt` | yes | Sent to `claude -p`. Slash-only skills start with `/<name>`. Include answers to any questions the skill will ask |
| `timeout` | no | Seconds, default 600 |
| `max_turns` | no | Default 60 |
| `checks` | yes | Checks run after the session. Globs in `path` must match exactly one file |
| `judge` | no | Rubric graded pass or fail by a separate `claude -p` call that sees the diff and final output |

Check types:

| Type | Passes when |
| ---- | ----------- |
| `exists` | `path` exists |
| `contains` | `path` matches regex `pattern` |
| `absent` | `path` does not match regex `pattern` |
| `command` | `run` exits with `exit` (default 0) |
| `output` | the final reply matches regex `pattern` |
| `commits` | `git log` gained at least `min` commits (default 1) |

## triggers.json

```json
{
  "should": ["implement ticket 02 from the csv feature", "fix this bug test-first"],
  "should_not": ["explain how the parser works", "write a README for this repo"]
}
```

Each prompt runs with `--max-turns 2` in an empty repo. A prompt passes when the skill fires for `should` and stays silent for `should_not`.

## Results

`run_evals.py` writes `evals/results/<skill>/<time>-<kind>-<ref>.json`. `kind` is `cases` or `triggers`. `ref` is `worktree` or a short commit hash.

```json
{
  "skill": "implement",
  "ref": "worktree",
  "commit": "a1b2c3d",
  "summary": {"pass_rate": 0.83, "median_seconds": 142, "median_cost_usd": 0.41, "median_turns": 23},
  "runs": [{"case": "...", "repeat": 0, "passed": true, "checks": [], "seconds": 0, "cost_usd": 0, "turns": 0, "transcript": "..."}]
}
```

Transcripts are in the folder with the same name as the result file, one `.jsonl` per run.

## How the skill under test is loaded

User-level skills override project skills with the same name, so the runner turns user settings off:

- `--setting-sources project,local` hides `~/.claude/skills/`.
- `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` hides every `CLAUDE.md`. The version's `global/CLAUDE.md` and `global/rules/*.md` are joined and passed with `--append-system-prompt-file` instead. Path-scoped rules like `comments.md` are always included in evals.
- All of this repo's skills from the chosen version are copied into the fixture's `.claude/skills/`, so skills that call other skills still work. `humanizer` and `writing-for-agents` are copied from the installed set.
- `~/.claude/skills/` paths inside the copied Markdown are rewritten to the copy, so scripts match the version under test.
- With `--ref`, the copy comes from `git archive <ref>`. Without it, from the working tree.

Runs use `--permission-mode dontAsk` with an allow list in `run_evals.py:ALLOWED_TOOLS`. Add a tool there when a case needs it.
