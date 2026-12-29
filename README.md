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
│   ├── serena/           # Serena context used by .mcp.json
│   ├── hooks/            # optional git guardrails, not switched on
│   └── template/         # setup guide, version, changelog, update script, optional tools
├── .github/copilot-instructions.md  # lets GitHub Copilot use the same files
├── .mcp.json             # shared MCP servers (Serena)
├── .serena/project.yml   # Serena project settings (language servers)
├── ai/docs/
│   ├── stories/          # output of create-userstory
│   ├── plans/            # output of create-implementation-plan
│   └── logs/             # output of execute-implementation-plan, local only
├── docs/                 # walkthrough of the story flow, with its pictures
└── src/                  # one folder per project (see src/README.md)
```

## Prerequisites

- [Claude Code](https://claude.com/claude-code) (CLI or the VS Code extension). For GitHub Copilot, see below.
- [uv](https://docs.astral.sh/uv/), so `uvx` can start the Serena MCP server and `uv` the Python scripts.
- The language servers your projects need (see [Serena language servers](https://oraios.github.io/serena/01-about/020_programming-languages.html#language-servers)).
- Optional, for the `playwright-qa-cli` skill: Node.js and `npm install -g @playwright/cli`.

## Getting started

The short way: copy this template, add your projects to `src/`, start the AI client in the root folder and write `Read .claude/template/SETUP.md and set up this solution with me.` It checks the tools, asks what it needs and fills in the files with you.

By hand:

1. Copy this template and rename the folder for your solution.
2. Add your projects to `src/`, one folder per project (see `src/README.md`).
3. Set `language_servers` in `.serena/project.yml` to the languages you use (for example `csharp`, `typescript`).
4. Start Claude Code from the root folder.
5. Create a `CLAUDE.md` in each project folder (`src/<project>/CLAUDE.md`) that describes that project: its purpose, structure, commands and conventions. The skill `init-child-project` does this with you.
6. Fill in the sections of the root `CLAUDE.md` and link each project's `CLAUDE.md` in "Module documentation". Fill in "Story workflow" for the tracker and pull requests, and "Local run & QA" if you want to use `playwright-qa-cli`. The skill `init-parent-project` does this with you. The built-in `/init` of Claude Code does not know these sections, see [SETUP.md](.claude/template/SETUP.md).
7. Add shared rules to `.claude/rules/` and subagents to `.claude/agents/` as needed.

## Workflow skills

| Skill | What it does | Output |
|---|---|---|
| `create-userstory` | Turns a spec or feature description into business-focused user stories with acceptance criteria. | `ai/docs/stories/<Feature>/<NN>-<title>.md` |
| `create-implementation-plan` | Turns one story into a step-by-step technical plan. | `ai/docs/plans/<Feature>/<NN>-<title>.md` |
| `execute-implementation-plan` | Implements a plan, verifies it and reviews the code. | `ai/docs/logs/<Feature>/<NN>-<title>.md` |
| `playwright-qa-cli` | Checks a feature in a real headless browser and saves screenshots and a report. | screenshots and `REPORT.md` |
| `implement-story` | Runs the steps above for one story, up to the pull request, and stops four times for your approval. | all of the above, and a pull request |
| `write-project-docs` | Rules for documentation, and which documents a change affects. | the changed pages |
| `init-child-project`, `init-parent-project` | Fill in the `CLAUDE.md` of a project and of the solution. | `CLAUDE.md` |

Typical flow: `/create-userstory spec.md` → `/create-implementation-plan <story>` → `/execute-implementation-plan <plan>`.

The same with one command: `/implement-story <story, ticket or spec>`. It stops after the story, the plan and the code, and before anything is pushed. Give the same command again to continue, also in a new chat.

The [walkthrough](docs/WALKTHROUGH.md) shows the flow in two pictures, and one example story from start to end.

No skill commits, pushes or changes a ticket without your yes.

The story and the plan go into the same pull request as the code, so a reviewer sees what was asked and how it was planned. The test results are a short table in the description, and screenshots are attached. Work logs and screenshots stay out of git.

## GitHub Copilot

Copilot reads `.github/copilot-instructions.md`, which points to the same `CLAUDE.md`, rules and skills. Nothing is kept twice. The differences between the clients are in [SETUP.md](.claude/template/SETUP.md). Copilot was used for real stories in another project with the same flow. Start with a small story.

## Updates and optional tools

- [Update an existing copy](.claude/template/SETUP.md#update-an-existing-copy) of this template, and the [changelog](.claude/template/CHANGELOG.md).
- [Optional tools](.claude/template/OPTIONAL-TOOLS.md): what each one is for, and what it sends out.

## Settings

- `.claude/settings.json` is shared through git: it allows the Serena tools and adds a session-start hook that tells Claude to use Serena for code navigation and edits.
- `.claude/settings.local.json` is for your personal settings and is ignored by git.
