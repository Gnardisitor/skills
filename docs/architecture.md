# Architecture

## Stack

| Part | Choice | Why |
| ---- | ------ | --- |
| Skills | Markdown `SKILL.md` | The format Claude Code loads |
| Small scripts | Bash | File copying and linking, available everywhere |
| Lints and evals | Python 3.10+ via `uv run --script` | Text parsing and JSON. No virtualenv to manage |

## Modules

| Path | Role | Entry point |
| ---- | ---- | ----------- |
| `global/` | `CLAUDE.md` index and `rules/` | linked by `scripts/install.sh` |
| `scripts/` | Install and uninstall with a manifest | `install.sh` |
| `skills/organize-repo/` | Repo layout and templates | `scripts/organize-repo.sh` |
| `skills/plan-project/` | Project grilling and roadmap | `SKILL.md` only |
| `skills/plan-feature/` | Feature grilling and feature docs | `scripts/new.sh` |
| `skills/implement/` | Red, green, measure | `scripts/measure.py` |
| `skills/review-code/` | Three-axis review | `scripts/lint_comments.py` |
| `skills/iterate/` | Ticket loop | `SKILL.md` only |
| `skills/write-docs/` | Docs style | `scripts/lint_prose.py` |
| `.claude/skills/skill-audit/` | Skill evals | `scripts/run_evals.py` |

## Data flow

1. `/plan-project` writes `docs/plan.md` with features F1 to Fn.
2. `/plan-feature` writes `docs/features/NNNN-slug/` and adds it to `docs/todo.md`.
3. `/iterate` reads the feature `todo.md`, runs `implement` then `review-code` per ticket, and updates ticket and roadmap status.
4. `measure.py` appends results to `metrics.md`. The next run compares against them.
5. `run_evals.py` runs `claude -p` on fixtures and writes `evals/results/<skill>/<time>-<ref>.json`. `compare.py` reads two of those.
