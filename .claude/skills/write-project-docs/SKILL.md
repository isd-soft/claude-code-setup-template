---
name: write-project-docs
description: Writing rules for project documentation. Use when writing, rewriting or reviewing a Markdown page for people, such as a README, specification, runbook, module page or ADR, or when adding a diagram to one. Also use to find out which documents a code change affects.
---

# Write Project Docs

The goal is documentation that is easy to read and follow, also for readers who are not native English speakers.

## Scope

- For: Markdown pages for people.
- Not for: code comments, commit messages, tickets, files that instruct AI tools, generated files and third-party text.
- To find out which documents a code change affects, and whether a decision needs an ADR, read [change-docs.md](change-docs.md).
- Rules and templates of the project come first, for example its ADR template or style guide.
- When changing part of a page, apply the rules to that part. Rewrite the whole page only when asked.
- Meaning comes before style. Keep every condition, number, unit, exception and "must". If a simpler sentence would lose something, keep the longer one.
- Never fill a gap with a guess. Mark it **To verify** or **TBD**.

## 1. Choose the kind of page

Decide who reads the page and what they need. Keep these kinds apart, and link between them:

| Kind | Answers |
|---|---|
| Explanation | What is it, why is it this way, how does it fit together |
| How-to | Which steps lead to the result |
| Reference | What is the exact value: tables to look up |

Start with the big picture, then each part, then the details. Every fact has one home. Other pages link to it.

## 2. Lead with the point

Give the answer in the first sentence of a page or section, and the background after it. Begin a longer page with a short summary.

**Good:** "Uploads larger than 20 MB are refused. Smaller files are stored within a few seconds."

**Bad:** a history of the upload feature, with the size limit in the last paragraph.

## 3. Sentences

- At most 25 words, about 15 to 20 on average. Do not chop the text into very short sentences either.
- One idea per sentence. Keep a cause and its effect together when they fit.
- Active voice: say who does what.
- Instructions name the actor or use the imperative: "After adding a page, link it in the index."

## 4. Words and abbreviations

- Everyday words first. Add the technical term in brackets if readers will meet it again: "the same request can be sent twice without harm (idempotent)".
- One name for one thing, the same on every page. Use the names of the glossary in the root CLAUDE.md.
- Write out an abbreviation at its first use on each page, unless every reader of the page knows it.
- Code names, config keys and message fields stay exact, in backticks.
- A ticket number alone tells a reader nothing. Write it as a link with the title of the ticket. A bare number stays only in commit messages, branch names, file names and commands.

## 5. Things that age

State the decision, the next step and the owner. The history of the discussion does not belong on the page.

- No "as discussed", "last week" or "recently".
- Owners are roles, not personal names.
- Dates only where they matter to the reader, such as a deadline.
- Logs, meeting notes and research notes are records of a moment, so dates and history are fine there.

## 6. Prose, list, table or diagram

| Use | When | Limit |
|---|---|---|
| Prose | An idea or a reason | Paragraphs of 2 to 4 sentences |
| List | An order of steps, or some points of the same kind | 3 to 7 items, one sentence each |
| Table | Options next to each other, or values to look up | Short cells; explain in the text |
| Diagram | Flow, order or structure | One message per diagram |

## 7. Diagrams

- Prefer Mermaid: it lives in the page and is easy to review. For a picture that Mermaid cannot show well, commit an image together with its editable source, for example a `.drawio.png`.
- One message per diagram, with a lead-in sentence or a caption.
- At most about 7 boxes in an overview, with short labels.
- Look at the rendered result before finishing. If it cannot be rendered here, say so.

## Check before finishing

- [ ] The page has one kind and one clear reader.
- [ ] The first sentence of the page and of each section states the main point.
- [ ] No sentence is longer than 25 words, unless splitting it would change the meaning.
- [ ] Abbreviations are written out at first use.
- [ ] Each diagram has one message and an editable source, and was rendered.
- [ ] All relative links work.
- [ ] No condition, number or exception was lost compared to the old text.

Report any point that could not be checked, and any sentence whose meaning was unclear.
