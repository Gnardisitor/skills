# skills

Personal Claude Code skills, templates, and global rules for planning, implementing, reviewing, and documenting projects.

## Start here

Read `docs/todo.md` for the current work.

## Commands

| Task | Command |
| ---- | ------- |
| Install | `bash scripts/install.sh` (add `--dry-run` to preview) |
| Uninstall | `bash scripts/uninstall.sh` |
| Lint skills | `uv run .claude/skills/skill-audit/scripts/lint_skills.py` |
| Lint prose | `uv run skills/write-docs/scripts/lint_prose.py global skills docs README.md CLAUDE.md` |
| Lint comments | `uv run skills/review-code/scripts/lint_comments.py --diff HEAD` |
| Run evals | `uv run .claude/skills/skill-audit/scripts/run_evals.py <skill>` |
| Compare results | `uv run .claude/skills/skill-audit/scripts/compare.py <before.json> <after.json>` |

## Layout

| Path | Holds |
| ---- | ----- |
| `global/CLAUDE.md` | Index of the global rules, linked to `~/.claude/CLAUDE.md` |
| `global/rules/` | One file per rule topic, each linked into `~/.claude/rules/` |
| `skills/<name>/` | Installed skills: `SKILL.md`, `scripts/`, `templates/` |
| `.claude/skills/skill-audit/` | Repo-only skill that lints, evaluates, and improves the others |
| `evals/<name>/` | `cases.json`, `triggers.json`, `fixtures/` per skill |
| `evals/results/` | Eval output, ignored by git |
| `scripts/install.sh` | Creates the links and writes `~/.claude/skills-repo.manifest` |
| `scripts/uninstall.sh` | Removes every link in the manifest, then the manifest |

## Conventions

- Skills reference each other's files by installed path: `~/.claude/skills/<name>/...`. `lint_skills.py` resolves these paths against this repo.
- Scripts are bash or Python run with `uv run --script`. Python scripts use the standard library only.
- Templates use `{{UPPER}}` placeholders and `<!-- -->` guidance comments. `lint_prose.py` fails on both outside `templates/`.
- Slash-only skills set `disable-model-invocation: true` and keep a one-line description. Model-invoked skills state triggers with "Use when".
- A new rule file needs a row in `global/CLAUDE.md`. Code-only rules get a `paths` filter.
- Change a skill only through the `/skill-audit` loop: baseline, one change, compare.
