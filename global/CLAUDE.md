# Global rules

These rules apply to every project. A project's own `AGENTS.md` or `CLAUDE.md` overrides them where they conflict.

The rules live in `~/.claude/rules/`:

| File | Covers | Loads |
| ---- | ------ | ----- |
| `coding.md` | Thinking before coding, simplicity, surgical changes, verify loops, stack fit | Always |
| `comments.md` | Code comments | When a code file is read or edited |
| `commits.md` | Commit messages | Always |
| `writing.md` | Docs, READMEs, PR text, chat replies | Always |
| `repo-layout.md` | Standard project layout and the workflow skills | Always |
