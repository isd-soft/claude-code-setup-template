---
name: init-child-project
description: Creates or improves the CLAUDE.md of one project in src/, from what the code and build files really show. Use when a project was added to src/, or when its CLAUDE.md is missing or out of date.
argument-hint: <src/project-folder>
---

# Init Child Project

Write a short CLAUDE.md for one project in `src/`. Start Claude Code in the root folder of the solution, not in the project folder: the project can be its own git repository, and the skills live in the root.

Project folder: $ARGUMENTS

If no folder is given, list the folders in `src/` without a CLAUDE.md and ask which one.

## Collect

1. Language, frameworks and versions, from the build and manifest files. Never from memory.
2. The commands to build, test, lint, format and run, and the folder each one runs from. Check that each command exists, for example in the scripts of `package.json`. Run only quick ones. Ask before a long build.
3. The structure: main modules and entry points. Use Serena and read a few typical files per layer.
4. Conventions that the code really uses: naming, error handling, logging, tests.
5. Existing instructions: `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`, contributing guides, `.claude/rules/` in the root.

Never open or print values from `.env` files or other secrets.

Ask the user what the code cannot show, in one batch: intended rules that old code breaks, generated or vendored code that must not be edited, tests that are known to fail.

## Write

Save `<project>/CLAUDE.md`, at most about 120 lines:

- Purpose: one to three lines.
- Structure: modules, entry points, allowed dependencies between them.
- Commands, with the folder to run them from.
- Conventions, only those a reader would not guess. Link existing guides, do not copy them. Import a shared file with `@path` instead of repeating it.
- Do not: generated code, forbidden dependencies, files that must not be edited.
- Known failing tests and domain terms, if there are any.

Leave out what the root CLAUDE.md already says. Mark what you could not check with **To verify**.

If a CLAUDE.md exists, show the proposed changes and ask before you edit it. Do not commit.

## Finish

- Check that the language of the project is in `language_servers` in `.serena/project.yml`. If not, propose the line.
- Show what you wrote and what is marked **To verify**.
- Next step: `init-parent-project`, so that the root CLAUDE.md links to this project.
