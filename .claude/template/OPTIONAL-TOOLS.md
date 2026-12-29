# Optional tools

The template works without these tools. Add one when the team has the need, not in advance: every skill and server takes room in the context and has to be kept up to date.

Checked in December 2026. Versions and behaviour change, so before an install read the `SKILL.md`, the hooks and the README, and check the owner. "Sends out" means data to anyone other than the provider of the AI model.

| Tool | Use it for | Licence | Sends out | Watch out |
|---|---|---|---|---|
| [Context7](https://github.com/upstash/context7) (`ctx7`) | Current documentation of public libraries | MIT | The library name and the question go to context7.com | The agent writes the question. Allow only public library names and general questions: no client names, code, logs or ticket text. Turn off telemetry with `CTX7_TELEMETRY_DISABLED=1` |
| [Skills by Matt Pocock](https://github.com/mattpocock/skills) | Single skills: `grilling` to test an idea with hard questions, `diagnosing-bugs`, `tdd` | MIT | Nothing found; no hooks | The plugin also has its own flow from spec to code (`to-spec`, `to-tickets`, `implement`). Do not mix it with the story skills of this template |
| [Impeccable](https://github.com/pbakaus/impeccable) | Design quality of web pages | Apache-2.0 | Its program is downloaded from GitHub releases. Other traffic was not checked | Runs hooks at session start, after each edit and at the end. Enable it only in projects with a UI |
| [Archify](https://github.com/tt-a1i/archify) | Architecture and flow diagrams as HTML pages | Apache-2.0 | An update check, off with `ARCHIFY_UPDATE_CHECK_DISABLED=1`. It also reads from GitHub when you ask it to explain a pull request | Can offer a page in normal answers. For a page in the repository, Mermaid is often enough |
| [security-audit by Cloudflare](https://github.com/cloudflare/security-audit-skill) | A security review of a whole code base, started by hand | MIT | The dependency check sends package names and versions to OSV, and asks first | A full audit starts many agents and costs a lot. For one change, the built-in `/security-review` is enough |
| [claude-md-management](https://github.com/anthropics/claude-plugins-official) | Checking and improving existing CLAUDE.md files | Apache-2.0 | Nothing found; no hooks | For a new file, use `init-child-project` |
| Git guardrails (in this template) | Blocks force push, `reset --hard` and pushes to the main branch; asks before any other push | - | Nothing | See below. A safety net against mistakes, not a security boundary |

Already part of the template:

- **Serena** (`.mcp.json`) is started from its own package and not copied. Its application is under GPL-3.0-or-later. That is no problem for using it, but do not copy its code into a product.
- **Playwright CLI** (`playwright-qa-cli`), from Microsoft, Apache-2.0. A second Playwright plugin or MCP server is not needed.

An MCP server or command for the tracker of the team, such as the [Azure DevOps server](https://github.com/microsoft/azure-devops-mcp) or the GitHub command `gh`, is only needed to read and write tickets. Give it the smallest rights that work, and sign in as a person, without a token in a shared file.

## Switch on the git guardrails

It needs Node.js, and works only in Claude Code. For one person, add this to `.claude/settings.local.json`. For the whole team, add it to `hooks` in `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [
          {
            "type": "command",
            "command": "node",
            "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/git-guardrails.mjs"],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

The names of the protected branches are at the top of the script.
