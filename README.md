# Claude Code Solution Template

A starting point for a multi-project solution that is developed with Claude Code. It gives you a folder layout, shared Claude Code settings, the Serena MCP server for code navigation, and a set of skills for a story → plan → code → QA workflow.

## Layout

```
Template/                 <- start Claude Code here
├── CLAUDE.md             # overview of the whole solution (fill in the template)
├── .claude/
│   ├── settings.json     # shared permissions, hooks, enabled MCP servers
│   ├── skills/           # workflow skills (see below)
│   ├── agents/           # custom subagents (see agents/README.md)
│   ├── rules/            # topic-specific instructions (see rules/README.md)
│   └── serena/           # Serena context used by .mcp.json
├── .mcp.json             # shared MCP servers (Serena)
├── .serena/project.yml   # Serena project settings (language servers)
├── ai/docs/
│   ├── stories/          # output of create-userstory
│   ├── plans/            # output of create-implementation-plan
│   └── logs/             # output of execute-implementation-plan
└── src/                  # one folder per project (see src/README.md)
```

## Prerequisites

- [Claude Code](https://claude.com/claude-code) (CLI or the VS Code extension).
- [uv](https://docs.astral.sh/uv/), so `uvx` can start the Serena MCP server.
- The language servers your projects need (see [Serena language servers](https://oraios.github.io/serena/01-about/020_programming-languages.html#language-servers)).
- Optional, for the `playwright-qa-cli` skill: Node.js and `npm install -g @playwright/cli`.

## Getting started

1. Copy this template and rename the folder for your solution.
2. Add your projects to `src/`, one folder per project (see `src/README.md`).
3. Set `language_servers` in `.serena/project.yml` to the languages you use (for example `csharp`, `typescript`).
4. Start Claude Code from the root folder.
5. Create a `CLAUDE.md` in each project folder (`src/<project>/CLAUDE.md`) that describes that project: its purpose, structure, commands and conventions.
6. Fill in the sections of the root `CLAUDE.md` and link each project's `CLAUDE.md` in "Module documentation". Fill in "Local run & QA" if you want to use `playwright-qa-cli`.
7. Add shared rules to `.claude/rules/` and subagents to `.claude/agents/` as needed.

## Workflow skills

| Skill | What it does | Output |
|---|---|---|
| `create-userstory` | Turns a spec or feature description into business-focused user stories with acceptance criteria. | `ai/docs/stories/<Feature>/<NN>-<title>.md` |
| `create-implementation-plan` | Turns one story into a step-by-step technical plan. | `ai/docs/plans/<Feature>/<NN>-<title>.md` |
| `execute-implementation-plan` | Implements a plan, verifies it and reviews the code. | `ai/docs/logs/<Feature>/<NN>-<title>.md` |
| `playwright-qa-cli` | Checks a feature in a real headless browser and saves screenshots and a report. | screenshots and `REPORT.md` |

Typical flow: `/create-userstory spec.md` → `/create-implementation-plan <story>` → `/execute-implementation-plan <plan>`.

## Settings

- `.claude/settings.json` is shared through git: it allows the Serena tools and adds a session-start hook that tells Claude to use Serena for code navigation and edits.
- `.claude/settings.local.json` is for your personal settings and is ignored by git.
