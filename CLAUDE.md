# skills

Personal Claude Code skills and global rules. `global/global.md` is the installed rules file, imported by `~/.claude/CLAUDE.md`. This file is only for working on this repo.

## Commands

| Task | Command |
| ---- | ------- |
| Preview install | `bash scripts/install.sh --dry-run` |
| Check scripts | `for f in scripts/*.sh global/*.sh; do bash -n "$f"; done` |

## Conventions

- Add a line only for a preference the agent cannot guess, or a mistake it keeps making. Prefer deleting one.
- Skills are slash-only (`disable-model-invocation: true`), so they cost nothing until used. The model cannot invoke them, so a skill that needs another one reads its file.
- `global/global.md` loads in every session. Language detail goes in `global/rules/<topic>.md` with a `paths` filter.
- `scripts/settings.sh` merges top-level keys and `permissions.deny` only. Extend it before adding other nested settings to `global/settings.json`.
- `plan`, `goal`, and `review` replace Claude Code commands with the same names. Do not rename a skill to `ship` or `steward`, which are reserved.
- To test rule loading with `claude -p`, use a folder Claude Code trusts. Elsewhere it skips project rules without saying so.
