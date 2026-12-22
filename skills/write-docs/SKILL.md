---
name: write-docs
description: Write or update project docs that are short, accurate, and aimed at one reader
disable-model-invocation: true
argument-hint: <what to document>
---

Write or update: $ARGUMENTS

Pick one reader per file, and update an existing file before adding one:

- **Users** (`README.md`, guides): what it does, how to install and use it, where to find more. Leave out internals and history.
- **Developers** (architecture, design notes): how the parts fit, and why it is this way. Leave out what the code shows.
- **Agents** (`CLAUDE.md`): commands, layout, and conventions they would otherwise get wrong. It loads every session, so every line must earn its place.

Take facts from the code, not from older docs. Run each command you document, or say which ones you could not run.

Style:

- Start with what the reader needs first. Put a working example before the options.
- Use short, plain sentences and one term per thing. Name real files, flags, and values.
- Use a table or list for reference material, and prose for explanation.
- No em dashes, semicolons, marketing words, or closing summary.

Afterwards check that every path, link, and command in the file exists. Then cut what the reader would not miss.
