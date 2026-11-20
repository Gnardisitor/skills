# skills

Claude Code skills and global rules for a plan, implement, review loop with test-driven development and standard docs across repos.

## Install

Requires `git`, `uv`, and Claude Code. The `write-docs` skill also uses the `humanizer` skill.

```bash
git clone <this repo> ~/Documents/Dev/skills
cd ~/Documents/Dev/skills
bash scripts/install.sh --dry-run
bash scripts/install.sh
```

`install.sh` creates symlinks and lists each one in `~/.claude/skills-repo.manifest`:

| Link | Target |
| ---- | ------ |
| `~/.agents/skills/<name>` | `skills/<name>/` |
| `~/.claude/skills/<name>` | `~/.agents/skills/<name>` |
| `~/.claude/rules/<file>.md` | `global/rules/<file>.md` |
| `~/.claude/CLAUDE.md` | `global/CLAUDE.md` |

It stops without changes if any of those paths already exists and is not from this repo. Running it again removes the old links first, so added or removed skills stay in sync. Edits in this repo take effect at once.

```bash
bash scripts/uninstall.sh
```

`uninstall.sh` removes every link in the manifest, then the manifest. Your own files in `~/.claude/rules/` stay.

## Skills

| Command | Does |
| ------- | ---- |
| `/organize-repo` | Creates `README.md`, `CLAUDE.md`, `AGENTS.md`, and `docs/` in a repo |
| `/plan-project` | Grills you about the project, then writes requirements, architecture, and a feature roadmap |
| `/plan-feature` | Grills you about one roadmap item, then writes its spec, tickets, and metric targets |
| `/implement` | Takes the next ticket, writes a failing test, makes it pass, measures, commits |
| `/review-code` | Checks a diff against the rules, the spec, and the metrics |
| `/iterate` | Runs implement and review per ticket until the feature is done |
| `/write-docs` | Writes or edits user and agent docs in plain technical style |
| `/skill-audit` | In this repo only. Lints, evaluates, and improves the skills |

`implement`, `review-code`, and `write-docs` also start on their own when a request matches. The others run only when you type the command.

## Typical use

```text
/organize-repo           once per repo
/plan-project            answer the questions, approve the roadmap
/plan-feature F1         answer the questions, approve the tickets
/iterate                 watch the per-ticket status lines
```

## Rules

| File | Covers | Loads |
| ---- | ------ | ----- |
| `global/rules/coding.md` | Thinking first, simplicity, surgical changes, verify loops | Always |
| `global/rules/comments.md` | Code comments | When a code file is read or edited |
| `global/rules/commits.md` | Commit messages | Always |
| `global/rules/writing.md` | Docs and replies | Always |
| `global/rules/repo-layout.md` | Project layout and workflow commands | Always |

## Project layout

```
README.md               for users
AGENTS.md -> CLAUDE.md  for agents
docs/
  requirements.md
  architecture.md
  plan.md               roadmap
  todo.md               agents start here
  decisions/
  features/NNNN-slug/   plan.md, spec.md, todo.md, metrics.md
  user/
```

## Scripts

| Script | Use |
| ------ | --- |
| `skills/organize-repo/scripts/organize-repo.sh` | Create the layout without overwriting files |
| `skills/plan-feature/scripts/new.sh` | `new.sh feature <slug> "<Title>" F2` or `new.sh decision <slug> "<Title>"` |
| `skills/implement/scripts/measure.py` | Run the metric commands in a `metrics.md` and record results |
| `skills/review-code/scripts/lint_comments.py` | Check code comments against the comment rules |
| `skills/write-docs/scripts/lint_prose.py` | Check Markdown against the writing rules |

## Improving the skills

Run `/skill-audit <name>` in this repo. Eval cases live in `evals/<name>/`. See `.claude/skills/skill-audit/evals.md` for the format.
