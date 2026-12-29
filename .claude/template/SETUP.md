# Setup

Instructions for an AI agent that sets up this template for a person. A person can follow them by hand too. To start, open the root folder of the solution in Claude Code or Copilot and write:

```text
Read .claude/template/SETUP.md and set up this solution with me.
```

To look only, add: `Check only, change nothing.`

## Rules for the agent

1. Check first, then act. If a step is already done, write "ok" and go on, so the setup can run again at any time.
2. Ask before you install something, change a file outside this folder, or change a file that the person already filled in. Say what it is, where it comes from and what changes. Each question is clear on its own.
3. Never ask for a password or token, and never print one. The person signs in alone.
4. Do not commit or push.
5. In check mode, run only commands that read, and report what would change.
6. If a step fails, say what you saw and what you tried. Do not invent another way around a security prompt.

## Step 1. Questions to the person

Ask only what you cannot see: which AI client (Claude Code, Copilot in VS Code, Copilot in a JetBrains IDE, Copilot CLI), whether this is a new solution or an existing copy of the template, and whether live checks of a web UI are wanted. For an existing copy, go to "Update an existing copy" below first.

## Step 2. Tools

| Tool | Check | Needed for |
|---|---|---|
| git | `git --version` | everything |
| uv | `uv --version` | the Serena server and the Python scripts. Install: https://docs.astral.sh/uv/ |
| Node.js and `playwright-cli` | `playwright-cli --version` | only live UI checks. Install: `npm install -g @playwright/cli` |

After an install, a new terminal is often needed before the command is found.

## Step 3. Serena

Serena finds symbols, references and errors in the code. `.mcp.json` starts a fixed version with usage reporting turned off.

1. Set `language_servers` in `.serena/project.yml` to the languages in `src/`. Look up what each language needs in the [list of language servers](https://oraios.github.io/serena/01-about/020_programming-languages.html#language-servers). Set `project_name` to the name of the solution.
2. Download the server once, because a client can time out on the first start:

   ```text
   uvx -p 3.13 --from serena-agent==2.1.0 serena --help
   ```

3. Check that the client finds the server:

   | Client | How |
   |---|---|
   | Claude Code | Reads `.mcp.json`. `/mcp` shows `serena` as connected |
   | Copilot CLI | Reads `.mcp.json` after the folder is trusted |
   | Copilot in VS Code | Recent versions read `.mcp.json`. If `serena` is missing, add `.vscode/mcp.json` with the same entry under the key `servers` |
   | Copilot in a JetBrains IDE | Add the entry under the key `servers` in the MCP settings of the Copilot plugin. Write the full path of the context file, and replace `--project-from-cwd` with `--project <full path of this folder>`, because the IDE can start the server in another folder |

   Only Claude Code is tested so far. Report what differs with Copilot.

   If a person has their own Serena server in their user settings, only one of the two should be active in this folder.

## Step 4. Skills

The skills come with the repository, so nothing has to be installed. In Claude Code, **a personal skill wins over a project skill with the same name**. List the folders in `~/.claude/skills`. If one has the name of a skill in `.claude/skills`, tell the person that their own version would run here instead, and ask what to do. Never delete it yourself.

## Step 5. What git keeps

Stories and plans are committed with the code. Work logs and screenshots stay local. Check it in the root folder:

```text
git check-ignore ai/docs/stories/x.md ai/docs/plans/x.md ai/docs/logs/x.md ai/docs/flow/x.json
```

It must print only the last two paths. If a story or plan path is printed, `git check-ignore -v` names the file and line that ignores it. Show that line to the person and ask before you change it.

## Step 6. Describe the solution

1. For each project in `src/` without a `CLAUDE.md`, follow `.claude/skills/init-child-project/SKILL.md`.
2. Follow `.claude/skills/init-parent-project/SKILL.md` for the root `CLAUDE.md`, with the section "Story workflow".
3. Claude Code also has a built-in command, `/init`. It writes a general `CLAUDE.md` for one repository, and suggests improvements if the file exists. It is a good start for a repository outside this layout. Here, use the two skills above: they also fill in the project list and the section "Story workflow", which the story skills need. Do not run both for the same file.
4. Show [OPTIONAL-TOOLS.md](OPTIONAL-TOOLS.md) only if the person asks for more tools. The template works without them.

## Step 7. Test in a new chat

New servers and skills load after a restart, so give the report of step 8 first. Then the person restarts the client in the root folder and pastes:

```text
Check the AI setup of this solution. Report each point as ok or failed, and change nothing:
1. Use Serena find_symbol to find one class or function in src/.
2. List the projects of this solution and what each one does, from CLAUDE.md.
3. Are the skills create-userstory, create-implementation-plan, execute-implementation-plan and implement-story available?
```

## Step 8. Report

One table: step, result (ok, changed, waiting for the person, failed), what is left to do. List the changed files. Name the next command: `/create-userstory` for a single step, or `/implement-story` for the whole way.

## Update an existing copy

Run this in an up-to-date clone of the template, not in the solution:

```text
uv run --no-project python .claude/template/update.py <path of the solution>
```

It only reports. With `--write`, it replaces the files that the team never changed and adds new ones. Files that the team changed are left alone: use `--diff` to see the difference, and take over by hand what is useful. Read [CHANGELOG.md](CHANGELOG.md) first.
