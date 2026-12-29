# Changelog of the template

A solution shows its version in `.claude/template/VERSION`. A copy without that file is from before 1.1.0. How to update: [SETUP.md](SETUP.md#update-an-existing-copy).

## 1.1.0

The flow stays the same: story, plan, code, check. Existing stories, plans and logs keep their place and format; criteria without labels are accepted.

Fixed:

- **Serena has its symbol tools again.** The version was not pinned, and Serena 2 offers one script tool by default instead of the tools that the hook and the skills name. `.mcp.json` now pins the version and asks for the tools. Usage reporting is off.
- `src/README.md` named two skills that did not exist: `init-child-project` and `init-parent-project`. They are included now.

Changed in the existing skills:

- `create-userstory`: checks the scope before writing, gives each criterion a label (AC1, AC2), and accepts a ticket as input.
- `create-implementation-plan`: lists the documents that change, and proposes an ADR when a decision needs one.
- `execute-implementation-plan`: runs the tests once before the first change, so that old failures are not mixed up with new ones. It keeps the log from the start, so that a new chat can continue. It updates the documents. It asks before it works on the default branch, and never commits or pushes. A criterion without evidence is "not verified".
- The code review uses the new agent `code-reviewer`, on `opus`. This costs more tokens than a review on `sonnet`.
- `playwright-qa-cli`: only local servers or named test environments, with test data.
- What goes into git is now clear:

  | What | Where |
  |---|---|
  | Story and plan | Committed, in the same pull request as the code |
  | Test results | A short table in the pull request description: each criterion, its result and how it was checked |
  | Screenshots | Attached to the pull request, only with test data |
  | Work log, `REPORT.md`, raw test output | Local, ignored by git |

  Logs and screenshots that a team already committed stay in git until the team removes them. If the team changed its `.gitignore`, the update script leaves that file alone: take over the lines for `ai/docs/` by hand.
- Old stories and plans are history. The skills trust the code and the current documentation first.

New:

- `implement-story`: the whole way from story to pull request with one command, and four stops for approval. The single skills still work on their own.
- `write-project-docs`: writing rules for documentation, and how to find the documents that a change affects.
- `CLAUDE.md`: section "Story workflow", for the tracker, pull requests and branches. Without it, the skills ask.
- Files for GitHub Copilot, so that it can use the same skills: `.github/copilot-instructions.md`. Copilot was used for real stories in another project with the same flow.
- `docs/WALKTHROUGH.md`: the story flow in two pictures, and one example story from start to end.
- `.claude/template/`: setup guide for an AI agent, version, update script and a page about optional tools.
