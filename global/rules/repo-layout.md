# Repo layout and workflow

Every project uses this layout. Run `/organize-repo` to create it.

```
README.md               for users: what it is, install, usage
AGENTS.md -> CLAUDE.md  for agents: commands, layout, conventions
docs/
  requirements.md       goals, users, constraints
  architecture.md       stack choice and why, module map
  plan.md               roadmap: features in order, goal and done-when for each
  todo.md               roadmap status and the next step
  decisions/NNNN-*.md   decisions that are hard to reverse
  features/NNNN-slug/   plan.md, spec.md, todo.md, metrics.md
  user/                 guides for users
```

- Agents read `docs/todo.md` first to find the current work.
- Agents update the feature `todo.md` before ending a session, so the next session can resume.

## Workflow skills

| Command | Use |
| ------- | --- |
| `/plan-project` | Grill on the whole project or milestone, write requirements, architecture, and the roadmap |
| `/plan-feature` | Grill on one roadmap item, write its spec, tickets, and metric targets |
| `/implement` | Take the next ticket: red, green, measure, commit |
| `/review-code` | Check a diff on standards, spec, and metrics |
| `/iterate` | Run implement and review per ticket until the feature is done |
| `/write-docs` | Write or edit user and agent docs |
