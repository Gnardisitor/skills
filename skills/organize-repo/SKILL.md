---
name: organize-repo
description: Set up the standard repo layout (README.md, CLAUDE.md, AGENTS.md symlink, docs/) in a new or existing project
disable-model-invocation: true
---

Set up the standard layout in the current repo. Existing files are never overwritten.

## Steps

1. Run the script from the repo root:

   ```bash
   bash ~/.claude/skills/organize-repo/scripts/organize-repo.sh "<Project name>"
   ```

   It prints each file as `created` or `exists`. It never overwrites a file.

2. Read the repo to learn the facts: language, build and test commands, entry points, top-level folders. Read existing `README.md`, `CLAUDE.md`, and any docs.

3. Fill every `{{...}}` placeholder and `<!-- ... -->` guidance comment in the files marked `created`. Fill them from facts you found. Ask the user for facts the repo cannot tell you, like goals and target users. Delete guidance comments once a section is filled.

4. For files marked `exists`, compare them with the templates in `templates/`. List the sections they lack and ask before adding any.

5. If an old `CLAUDE.md` exists and `AGENTS.md` is a separate file, ask which one holds the truth. Merge into `CLAUDE.md`, then replace `AGENTS.md` with a symlink to it.

6. Run the prose lint on every file you wrote and fix what it reports:

   ```bash
   uv run ~/.claude/skills/write-docs/scripts/lint_prose.py README.md CLAUDE.md docs
   ```

7. Commit with `Add standard repo layout`.

Done when `lint_prose.py` exits 0 and no `{{` placeholders remain.
