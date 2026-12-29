# Documentation of a code change

Used by the plan and execute skills, and for any change that is made without them. The goal: after the merge, the documents describe what the code does. `SKILL.md` in this folder says how to write. This page says what to write, and for whom.

Keep it in proportion. A small change often needs one line in one page, or nothing. "No documentation change, because [reason]" is a good result when it was checked.

## 1. Find the affected documents

1. Start at the documentation index named in "Story workflow" of the root CLAUDE.md. Without one, search for Markdown files, also README files next to the code.
2. Search them for the names that change: endpoint, message, setting, module, table, screen, role, state. Search for the topic in plain words too.
3. Read the hits. A document is affected when a statement in it becomes wrong or incomplete, or when its reader would now miss something. Look also for general statements, such as "all forms have ...", that the change makes untrue.

| What changes | Document | Reader | Style |
|---|---|---|---|
| Behaviour that a user or a connected system sees | Functional specification, user guide | Client, testers, users | What the system does. No class names. Exact conditions and numbers |
| API or messages | Contract, its README and changelog | Developers of both sides | Exact fields, values and errors |
| Responsibility, structure or settings of a module | Module page or README | Developers who change that module | Purpose first, then boundaries and settings |
| Module split, stack, principles | Architecture pages | Developers who are new to the system | The big picture, with links to module pages |
| Build, start, deployment, fault finding, or what an existing installation must do when it is updated | Runbook, deployment page | The person who does the task | Steps and commands that were tried |
| Commands or rules that an AI agent must know | CLAUDE.md, `.claude/rules/` | AI agents | One short line |

Change only what the code change needs. Leave alone: records of a moment, such as logs; generated files, because their source changes instead; and text that was already wrong before this change. Report the last one.

**Specifications come first.** They say what the system must do. Never change one only to match the code. When they differ, the developer decides which one is wrong. A change of meaning in a specification or a contract always needs the developer's yes for that exact change.

## 2. Does a decision need an ADR?

An ADR (architecture decision record) explains to a later developer why the system is the way it is. Propose one only when all three are true:

1. There was a real alternative.
2. Changing it later is expensive: stored data, a contract, several modules, or systems that customers already use.
3. Without the reason, a later developer could undo it by mistake.

Typical: a new technology or data store, a module boundary, a protocol, a security principle, how failures are handled across modules. Not: names, the default of a setting, a choice inside one module that is easy to change, or something an existing ADR already covers. One story rarely has more than one.

- Use the template and the numbering of the project. Take the next free number from the latest default branch.
- A decision that replaces an earlier one gets a new ADR. In the old one, only the status changes.
- If the project has no place for ADRs, ask where the decision belongs. Do not invent a folder.

## 3. Documents in another repository

They need their own branch and pull request there. A project in `src/` with its own repository is still part of this solution: change its documents together with its code. For a repository outside the solution, change nothing: list the repository, the document and the exact change. A changed contract comes before the code that uses it.

## 4. Check after the code works

Compare the documents with the real diff, not with the plan:

- Search again for every new or changed endpoint, message, setting, table, module and screen in the diff.
- Every statement in a changed document is true for the code: names, values, defaults, error answers.
- Links work, and every fact has one home.
- A missed page about the inside of the code, such as a module page or a runbook: update it and report it.
- A missed specification, contract or ADR: do not write it yet. Report the exact change that you propose, and let the developer decide.

If pages are published automatically after the merge, say which ones, because people outside the team read them. Never publish by hand.
