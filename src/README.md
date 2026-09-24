# src

Put every project that belongs to this solution here, one folder per project (for example `src/backend-api`, `src/web-client`, `src/shared-lib`).

The Claude Code setup lives one level up, in the repository root:

```
Template/                 <- start Claude Code here
├── CLAUDE.md             # overview of the whole solution, links to each project's CLAUDE.md
├── .claude/              # shared settings, skills, agents, rules
├── .mcp.json             # shared MCP servers
├── ai/docs/              # stories, plans, logs produced by the skills
└── src/
    ├── project-a/
    │   └── CLAUDE.md     # project-specific details, loaded when Claude works in project-a
    └── project-b/
        └── CLAUDE.md
```

## Why this layout

- **One entry point.** Launch Claude Code (CLI or the VS Code extension) from the root folder. The root `CLAUDE.md`, `.claude/` settings, skills, agents, rules and `.mcp.json` then apply to every project in `src/`.
- **Context loads only when needed.** Claude reads the root `CLAUDE.md` at startup. A project's own `CLAUDE.md` is loaded only when Claude reads files in that project, so the startup context stays small.
- **Cross-project work is easy.** All related projects sit in one working directory, so Claude can search, compare and edit across them (for example an API and its client) without extra permissions or setup.
- **Tooling and project code stay separate.** Claude configuration and generated docs (`ai/docs/`) stay out of the project folders, so the projects stay clean and can keep their own git history or be moved elsewhere.

## Why not a VS Code multi-root workspace

A multi-root workspace (`.code-workspace`) can also group several projects, but it works worse with Claude Code:

- A Claude Code session has one working directory. The other workspace folders are at best *additional directories*, and by default Claude Code does **not** load `CLAUDE.md` files from additional directories (only with the `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` environment variable).
- There is no shared parent folder, so there is nowhere to put a general `CLAUDE.md` that describes the whole solution, or shared `.claude/` settings, skills and rules. They would have to be duplicated in each project or kept in one project and applied to the others. Adding that project with `--add-dir` (or `/add-dir`) loads its skills, agents and commands, but not its `settings.json` (apart from plugin settings), `.mcp.json` or rules. A folder listed in `permissions.additionalDirectories` in settings gets file access only and loads no configuration at all.
- The Claude Code documentation does not describe any support for `.code-workspace` files, so the grouping should be expected to mean nothing to it.

## Adding a project

1. Create or clone the project into `src/<project-name>`.
2. From that folder, run the `init-child-project` skill to create its `CLAUDE.md`.
3. From the root folder, run the `init-parent-project` skill (or edit the root `CLAUDE.md` by hand) so the "Module documentation" section links to the new project.
