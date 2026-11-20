# Requirements

## Goal

One set of skills and rules that makes agent work the same across all projects: the same docs layout, the same plan, implement, review loop, and the same writing and comment style.

## Users

One developer working in many repos with Claude Code and other agents that read `AGENTS.md`.

## Must have

- R1. Global rules for comments, commits, writing, and architecture in `~/.claude/rules/`.
- R2. A workflow that grills before planning, writes docs from templates, and implements test-first.
- R3. Metrics (time, memory, custom values) checked against targets and against the last result.
- R4. Scripts and templates so every repo and feature has the same files.
- R5. A way to measure each skill and keep only changes that improve it.

## Constraints

- Scripts run with `bash` or `uv run --script` and need no package installs.
- Skills install by symlink so edits apply at once.

## Out of scope

- Remote issue trackers. All tracking is in `docs/`.
