---
name: write-docs
description: Write or edit project documentation (README, user guides, AGENTS.md or CLAUDE.md, architecture, decision records) in the standard layout and plain technical style. Use when the user asks to write, update, rewrite, clean up, or review docs or a README.
---

Write docs that a reader can act on. Plain words, one fact per sentence, real names and values.

## 1. Pick the reader

Each document has one reader. Choose the target file from this table. Never mix readers in one file.

| Reader | File | Holds |
| ------ | ---- | ----- |
| User | `README.md` | What it is, install, the common usage, where to read more |
| User | `docs/user/<task>.md` | How to do one task, start to finish |
| Agent | `CLAUDE.md` (`AGENTS.md` links to it) | Commands, layout, conventions an agent cannot infer |
| Agent | `docs/architecture.md` | Stack and the reason for it, module map, data flow |
| Agent | `docs/decisions/NNNN-*.md` | One decision that is hard to reverse |
| Agent | `docs/features/NNNN-*/` | Plan, spec, tickets, metrics for one feature |

User docs answer three questions: what it does, how to use it, where each part lives. Implementation quirks and the story of how a bug was found stay out. Put them in the feature `todo.md` notes or drop them.

Agent docs hold what an agent cannot learn by reading the code or running `--help`. A command table beats a paragraph.

## 2. Gather facts

Read the code before writing about it. Run commands to get real output. Every file path, function name, flag, default, and version in the doc must exist in the repo now.

## 3. Write

Start from a template when one fits:

- `README.md` and `CLAUDE.md`: `~/.claude/skills/organize-repo/templates/`
- User guide: [templates/user-guide.md](templates/user-guide.md)
- Decision record: `bash ~/.claude/skills/plan-feature/scripts/new.sh decision <slug> "<Title>"`

Rules:

- Lead with what the reader needs most. The first sentence of a section states its point.
- One fact per sentence. Use a list when there are three or more parallel items.
- Plain words and the same term for the same thing every time.
- Name the real thing: `config/app.toml`, `parse_header()`, `--timeout 30`.
- Use commas, periods, colons, and parentheses as separators.
- Headings are plain nouns. Bold only the one term a reader must not miss.
- End on the last useful fact. Skip summaries, recaps, and send-offs.

## 4. Check

```bash
uv run ~/.claude/skills/write-docs/scripts/lint_prose.py <files>
```

Fix every error. Fix each warning or keep it only when it is a real technical use, like `critical section` in a mutex doc.

## 5. Humanize

When writing or rewriting a whole document, run the `humanizer` skill on it. Keep every fact, path, and command. Run the lint again after.

When the document is a skill or a `CLAUDE.md`, also follow the `writing-for-agents` skill if it is installed.

Done when the lint exits 0 and every path and command in the doc exists.
