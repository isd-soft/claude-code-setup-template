---
name: init-parent-project
description: Fills in or updates the root CLAUDE.md of the solution from the projects in src/ - overview, module list, commands, local run and story workflow. Use when setting up a new solution, or after a project was added to src/ or removed.
---

# Init Parent Project

Keep the root CLAUDE.md a short overview of the whole solution. It is loaded in every session, so details belong in the CLAUDE.md of each project.

## Collect

1. The root CLAUDE.md. A section that still holds text in square brackets is not filled in yet.
2. The folders in `src/` and the CLAUDE.md of each. If one is missing, offer to run `init-child-project` for it first.
3. For "Story workflow": the git remote and default branch of each repository, the branch names and commit messages of the last weeks, and folders for documentation and ADRs.

## Ask

Ask in one batch, each question clear on its own, only for what the files do not show:

- the purpose of the solution and its hard constraints;
- the tracker, if there is one, and the tool that reads and writes tickets. "None" is a normal answer: stories are then only files;
- how pull requests are created;
- the facts of "Local run & QA", if the user wants live checks of the UI. Never ask for a password: note where the login state or the test user comes from.

## Write

- Fill in the sections of the template. Remove the square brackets of what you fill in. Remove a section only when the user agrees.
- "Module documentation": one line per project with a link to its CLAUDE.md and its responsibility. The story skills use this list to find the affected modules, so the responsibilities must be clear and must not overlap.
- Never replace text that the team wrote. Show the change first and ask.

Do not commit. At the end, list what is filled in, what is still open, and offer to try `create-userstory` on a small feature.
