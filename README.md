# skills

Claude Code skills for planning, doing, and reviewing work, with a few global rules and language rules that load on demand.

## Install

Requires `git`, `jq`, and Claude Code.

```bash
bash scripts/install.sh --dry-run
bash scripts/install.sh
```

The installer creates symlinks and adds one line, `@~/.claude/global.md`, to your own `~/.claude/CLAUDE.md`. It changes nothing in your home directory if one of its links would replace an existing file, and lists what is in the way. `bash scripts/uninstall.sh` undoes exactly this.

It also merges `global/settings.json` into your `~/.claude/settings.json`. Values you already have win, and uninstalling removes only what was added and not changed since:

| Setting | Effect |
| ------- | ------ |
| `showThinkingSummaries` | Shows summaries of the reasoning. Press `Ctrl+O` in a session |
| `statusLine` | Shows the model, folder, branch, and how full the context is |
| `syncClaudeAiSkills: false` | Keeps claude.ai skills such as Word and PDF out of the terminal |
| `permissions.deny` | Blocks reading `.env` files |

## Skills

| Command | Does |
| ------- | ---- |
| `/plan <work>` | Asks you about the open decisions, then writes a plan file with checkable tasks |
| `/implement [task]` | Does one step, verifies it, and stops uncommitted for you to look at |
| `/goal [plan or goal]` | Works through everything, with a commit per task and a review at the end |
| `/review [base]` | Reviews a diff for bugs, plan gaps, weak tests, and excess, and changes nothing |
| `/write-docs <topic>` | Writes short docs for one reader, checked against the repo |

They run only when you type them. `/plan`, `/goal`, and `/review` replace the Claude Code commands with the same names. `/code-review` still runs the built-in review.

A typical feature is `/plan`, then a new session with `/goal`, or `/implement` repeated when you want to look at each step.

## Rules

`global/global.md` applies to every session. The files in `global/rules/` load when Claude opens or writes a matching file. There is one for Python and one for SystemVerilog. A project's own `CLAUDE.md` wins over all of them.

## Project checks

The skills run `make check` when a project has it. Otherwise they look for commands in its `CLAUDE.md`, build files, and CI. To control what counts as verified, define the target:

```make
.PHONY: check
check: format-check lint test
```
