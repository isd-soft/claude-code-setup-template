# .claude/rules

Put short, focused instruction files here, one topic per file (for example `testing.md`, `api-design.md`, `frontend/react.md`). Claude Code loads every `.md` file in this folder and its subfolders as project memory, the same way it loads `CLAUDE.md`.

## What is good to put here

- **Coding conventions** that apply to a whole language or layer: naming, error handling, logging, async patterns.
- **Rules for specific file types or folders**: how to write tests, migrations, API controllers, UI components, SQL scripts.
- **Workflow rules**: commit message format, branch naming, what to run before calling a change done.
- **Security and compliance rules**: how to handle secrets, personal data, input validation.
- **Rules that would make `CLAUDE.md` too long**: move a large section here and keep `CLAUDE.md` an overview.

## Path-scoped rules

Add a `paths` frontmatter block to load a rule only when Claude works with matching files. This keeps the startup context small:

```markdown
---
paths:
  - "src/**/*.test.ts"
  - "src/**/*.spec.ts"
---

# Testing rules
- Use one `describe` block per public function.
- ...
```

A file without `paths` is loaded at startup for every session.

## What does not belong here

- **Project overview, architecture, commands**: keep those in the root `CLAUDE.md`.
- **Project-specific details**: keep those in the project's own `src/<project>/CLAUDE.md`.
- **Multi-step procedures** (for example "create a user story"): make them a skill in `.claude/skills/`.
- **Tool permissions, hooks, environment variables**: put them in `.claude/settings.json`.
- **Personal preferences**: put them in `~/.claude/CLAUDE.md` or `CLAUDE.local.md`, not in the shared repo.

## Tips

- Write rules as direct, checkable instructions ("Use `ILogger<T>`, never `Console.WriteLine`"), not general advice.
- Give the reason when it is not obvious, so Claude can apply the rule sensibly to edge cases.
- Keep each file short. Split a file when it covers more than one topic.
