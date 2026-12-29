# Instructions for GitHub Copilot

This solution has one set of instructions and skills, written for Claude Code. Copilot uses the same files. Change them there, and do not copy them here.

1. Read `CLAUDE.md` in the root before any other work, if it is not in the context yet. Read `src/<project>/CLAUDE.md` for each project that the task touches, and the files in `.claude/rules/` that match the changed files.
2. The skills are in `.claude/skills/<name>/SKILL.md`. If a skill is not offered as a command, read its file and follow it.
3. Use the `serena` MCP server for code navigation and symbol edits, with text search for the rest.

## Names of tools in the skills

The skills name Claude Code tools. Use the tool of Copilot that does the same:

| In a skill | Meaning here |
|---|---|
| `$ARGUMENTS` | The text that the user gave with the skill |
| `AskUserQuestion` | Ask in the chat, all questions in one message, then wait for the answer |
| `Agent`, `Explore` agent, `code-reviewer` agent | A subagent with that task, with the text of `.claude/agents/<name>.md` if it exists |
| `Skill` tool | Read the `SKILL.md` of that skill and follow it |
| `mcp__serena__<tool>` | The tool `<tool>` of the `serena` server. No schema has to be loaded first |
| `model` and `allowed-tools` in the header | No effect here. Use a strong model for stories, plans and reviews |

If no subagent is available for the code review, do not review your own work in the same chat. Ask the user to open a new chat with the text of `.claude/agents/code-reviewer.md`, the plan, the story and the diff.
