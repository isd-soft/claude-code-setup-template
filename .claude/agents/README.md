# .claude/agents

Put custom subagents here, one `.md` file per agent (for example `db-explorer.md`, `test-runner.md`). A subagent is a separate Claude instance with its own system prompt, tools and context window. The main session hands it a task, and only the agent's final answer comes back, so the main context stays small.

`code-reviewer.md` comes with the template. `execute-implementation-plan` uses it for the review of the finished code. It runs on `opus`, also when the code was written by a smaller model: a review should not be weaker than the model that wrote the code.

## What is good to put here

- **Reviewers**: code review, security review, or checking a change against the architecture rules, with read-only tools.
- **Researchers**: agents that search a large codebase, logs or docs and return only a summary.
- **Task runners**: running tests, builds or linters and reporting only the failures.
- **Domain experts**: an agent that knows one area well (the database schema, a legacy module, an external API) and answers questions about it.
- **Restricted helpers**: tasks that should run with fewer tools or a cheaper model than the main session.

## File format

```markdown
---
name: code-reviewer
description: Reviews changed code for bugs and rule violations. Use after a feature is implemented and before it is committed.
tools: Read, Grep, Glob, Bash
model: opus
---

You are a code reviewer for this solution.
- Read the root CLAUDE.md and .claude/rules before reviewing.
- Report each finding with file, line and a one-sentence reason.
- ...
```

- `name` and `description` are required. Claude uses the `description` to decide when to delegate, so say what the agent does **and** when to use it.
- `tools` is optional. Leave it out to give the agent every tool, or list only what it needs.
- `model` is optional (`sonnet`, `opus`, `haiku`, or `inherit`).

## What does not belong here

- **Procedures that should run in the main conversation** (for example "create a user story"): make them a skill in `.claude/skills/`. Skills share the main context, subagents do not.
- **Coding conventions and rules**: put them in `.claude/rules/` or `CLAUDE.md`, so both the main session and the agents follow them.
- **Personal agents**: put them in `~/.claude/agents/`, not in the shared repo.

## Tips

- Give each agent one clear job. A narrow agent is chosen more reliably and does better work.
- A subagent does not see the main conversation. Write its prompt so that it can work from the task text alone.
- Tell the agent what its final answer should look like (summary, list of findings, pass/fail), because that answer is all the main session gets.
- Create and edit agents interactively with the `/agents` command.
