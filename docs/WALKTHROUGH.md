# Walkthrough: from idea to pull request

One command, `/implement-story`, leads a story from an idea to a pull request. **The agent stops four times, and the developer decides.**

- The input is a description, a specification, a ticket or an existing story file. A tracker is not needed.
- Only an answer typed in the chat after the stop counts as an approval.
- Nothing is committed or pushed before the approval at stop 4, and the agent never merges.
- The work is saved, so the same command continues it in a new chat.

## What happens from start to end?

![The agent works, and the developer decides at four stops](story-flow-simple.png)

## Which skill and tools does each step use?

Each step has its own skill. A developer can also run the first three alone. A dashed line means optional.

![The flow with the skill and tools of each step](story-flow.png)

Green: the AI step, with its skill and tools. Red: the developer decides. Orange: optional.

| Step | Skill | Uses | Optional |
| --- | --- | --- | --- |
| Write story | `create-userstory` | MCP server Serena | Read a ticket. Explore agent, if the project has documentation. Update the ticket, after stop 1. |
| Write plan | `create-implementation-plan` | MCP server Serena, skill `write-project-docs` | Explore agent, for changes that touch several modules |
| Code and tests | `execute-implementation-plan` | MCP server Serena, skill `write-project-docs`, agent `code-reviewer` | `playwright-qa-cli` for web pages |
| Publish | `implement-story` | git, and the pull request command of the project | Approve only a part, such as the commit |
| After the pull request | `implement-story`, started again | The tools of the code step, for fixes | Change the state of the ticket after the merge |

## Walkthrough: one story from start to end

The example is invented: users of a web shop want to download their orders as a CSV file.

| Step | In the chat | Result |
| --- | --- | --- |
| 1. Start | `/implement-story Users can download their orders as a CSV file` | The agent looks at the code and asks what is unclear, such as "What should a user without orders see?" |
| 2. Stop 1 | The developer reads the criteria and answers "continue" | `ai/docs/stories/order-export/01-download-orders.md` |
| 3. Stop 2 | The developer checks the approach and the assumptions, and answers "continue" | `ai/docs/plans/order-export/01-download-orders.md` |
| 4. New chat | `/implement-story ai/docs/stories/order-export/01-download-orders.md` | The agent continues with the code. A new chat is recommended here, because the code needs the room. |
| 5. Stop 3 | The developer reviews the diff: "Continue, but name the file orders.csv" | The agent makes the change, tests it again and goes on |
| 6. Stop 4 | The developer checks the file list, the commit message and the pull request text, and answers "continue" | Commit, push and pull request |
| 7. Review comments | The same command as in step 4 | A table with a proposed fix for each comment. The agreed fixes go through stop 3 and stop 4 again. |

A small fix does not need this flow: ask the agent directly, then review and test as usual.

## Which command, and when?

| Command | When | Result |
| --- | --- | --- |
| `/implement-story <description, spec, ticket or story file>` | Start a story, or continue it | The full flow, up to the pull request |
| `/create-userstory <spec or description>` | Only the stories are needed | One file per story |
| `/create-implementation-plan <story file>` | Only the plan is needed | Plan file |
| `/execute-implementation-plan <plan file>` | A plan is ready to build | Code changes and a log, no commit |
| `/playwright-qa-cli <what to test>` | A web page needs a check in a real browser | Screenshots and a report |
| `/write-project-docs <page>` | Write or improve a document | The changed page |
| `/init-child-project <folder>` | A project was added to `src/` | `CLAUDE.md` of that project |
| `/init-parent-project` | Set up the solution, or update its overview | `CLAUDE.md` in the root folder |

## What goes where?

| Result | Place | Who sees it |
| --- | --- | --- |
| Code, tests, documents | One branch and one pull request for each repository | The team |
| Story and plan | `ai/docs/stories/` and `ai/docs/plans/`, committed with the code | The team |
| Test results | A short table in the pull request description | The team |
| Screenshots | Attached to the pull request, not in git. Only test data. | The team |
| Work log | `ai/docs/logs/`, not in git | Only the developer |
| Saved approvals | `ai/docs/flow/`, not in git | Only the developer |
| Agreed story text | The ticket, if the team uses a tracker. Only after a separate yes. | The team |

If the code is in another repository than the story and the plan, these two can get a pull request of their own.

## What is in the template, and what is optional?

| Part | Kind | Used for |
| --- | --- | --- |
| Serena | MCP server, included | Finds and edits code by class and method |
| `code-reviewer` | Agent, included | Reviews the code and documents before stop 3. It did not write them. |
| `flow.py` | Script, included | Remembers approvals, and notices when an approved file or the code changed |
| Playwright CLI | Optional tool | Needed only for `playwright-qa-cli` |
| Tracker tool, such as `gh` or an Azure DevOps server | Optional tool | Reads and writes tickets |
| Git guardrails | Optional hook, off by default | Blocks a force push and other risky git commands |

MCP servers are small programs that give the agent extra tools.

GitHub Copilot can read the same files and skills. It was used for real stories in another project with the same flow.

## How does a team start?

1. Copy the template, and add the projects to `src/`.
2. Open the root folder in the AI client.
3. Paste: `Read .claude/template/SETUP.md and set up this solution with me.`
4. Restart the client, and type `/implement-story` with a small story first.
