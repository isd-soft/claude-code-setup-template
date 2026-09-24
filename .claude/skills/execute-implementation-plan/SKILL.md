---
name: execute-implementation-plan
description: Use when the user asks to execute, implement, or build from an implementation plan file, or to start coding after create-implementation-plan. Also use when the user wants a planned feature implemented end to end with verification and code review.
argument-hint: <plan-file.md>
allowed-tools: Read, Write, Edit, Bash, PowerShell, Glob, Grep, Agent, Skill, AskUserQuestion, mcp__serena__get_symbols_overview, mcp__serena__find_symbol, mcp__serena__find_referencing_symbols, mcp__serena__find_declaration, mcp__serena__find_implementations, mcp__serena__get_diagnostics_for_file, mcp__serena__get_diagnostics_for_symbol, mcp__serena__replace_symbol_body, mcp__serena__insert_before_symbol, mcp__serena__insert_after_symbol, mcp__serena__rename_symbol, mcp__serena__safe_delete_symbol, mcp__serena__restart_language_server
model: sonnet
---

# Execute Implementation Plan

Implement a technical implementation plan one step at a time, verify each step, then review the result and verify the acceptance criteria. The plan defines HOW; follow it exactly.

## Input

Arguments: $ARGUMENTS

The argument is the plan file (`ai/docs/plans/[FeatureName]/[NN]-[story-title].md`). Its header `Source:` line points to the user-story file. If no plan file is given, ask the user for it.

## Execution Rules

1. Execute one step at a time, in plan order, without reordering or combining steps. Skip a step only after the user agrees (see rule 3), and report the skip with its reason.
2. Confirm once at the start (see Start). After approval, run all steps back to back without per-step confirmation.
3. Pause only for real decisions: ambiguous requirements, conflicts between the plan and conventions or existing code, scope changes, destructive operations, and new dependencies to install. Where existing code conflicts with CLAUDE.md or convention files but the plan does not, follow the conventions without pausing and report it as a deviation.
4. Never proceed past a failing build or test. Fix implementation bugs in place; stop and ask when a failure reveals ambiguity or an error in the plan.
5. Implement exactly what the plan specifies: names, types, members, entities, endpoints, validation rules. Do not add features, refactor unrelated code, or change code outside the listed files unless a step cannot compile without it; report any such deviation.

## Context

1. Read the plan and the source story. Extract the steps, modules, technology, architecture, traceability table, and testing plan.
2. Read the CLAUDE.md files of the affected modules only. Take build, test, lint, and run commands from the root and module CLAUDE.md files. Never assume them from memory; if a needed command is missing, ask the user.
3. Before the first code write, load the project convention files for every layer the plan touches (for example `.claude/rules/`, contributing or architecture guides). New files must be written with conventions already in context. Load them once per session.
4. Load the Serena tool schemas if they are deferred (the SessionStart hook gives the exact ToolSearch query). If Serena is not connected, stop and ask the user to fix the setup.
5. Verify that every file the plan marks as modify exists and every directory for new files exists or is clearly meant to be created. Report mismatches before starting.

## Start

Show a compact summary and ask for the only confirmation:
- Feature, source story, modules, technology, architecture
- Numbered list of step titles
- Environment mismatches found in Context, if any

Proceed only after the user approves.

## Step Execution

For each step:

1. Announce: `Step [N]/[TOTAL]: [title]`, the goal, and the files to create or modify.
2. Implement:
   - Read unfamiliar code with Serena (`get_symbols_overview`, `find_symbol` with `include_body`). Run `find_referencing_symbols` before changing a signature, renaming, or removing anything.
   - Whole-symbol changes: `replace_symbol_body`, `insert_before_symbol`/`insert_after_symbol`, `rename_symbol` (never find-and-replace), `safe_delete_symbol` (it refuses while references exist). Changes inside a body, imports, config, markdown, JSON, or targets Serena cannot resolve: Read plus Edit. New files: Write.
   - After editing code, fix errors from `get_diagnostics_for_file` before building. If Serena returns stale results after files are created or moved, run `restart_language_server`.
   - Write the tests the Testing Plan assigns to this step, only for layers the project tests by convention.
3. Verify: run the step's Verification items with the project's build and test commands, scoped to the affected module where possible.
4. Report in one line and continue immediately: step number and title, files (new or modified), test counts, deviations if any.

## Final Review

After all steps:

1. Full test run: run the complete test suites of the affected modules. Fix failures before continuing.
2. Code review: launch a code-review agent (a project `code-reviewer` agent if one exists, otherwise a `general-purpose` agent instructed to review) with:
   - the created and modified files, or the instruction to review the working-tree diff
   - the plan path, to check the implementation matches the steps and specifications
   - the story path, to statically check the acceptance criteria and business rules
   - the test results, so it does not re-run the tests
   - the instruction to scale effort to the diff size
   Fix high-confidence findings yourself; report uncertain ones to the user. If fixes went beyond renames or formatting, review the changed files again.
3. Run the project's format and lint commands on the changed files and fix what they report. Never hand-format generated code (for example migrations).
4. Acceptance criteria: walk the plan's traceability table and verify each criterion with the method it names.
   - Test data first: if a database tool is available, query for an existing record matching each criterion's preconditions, and for negative or edge cases one that does not match. Drive verification straight to it. If no matching data exists, say so instead of verifying against an unrepresentative record.
   - UI criteria: first check that `playwright-cli` is installed (`playwright-cli --version`). If it is not, use another browser automation skill or tool if available, with the same one-screenshot-per-criterion rule. Otherwise verify live with the `playwright-qa-cli` skill (Skill tool). Pass it the story ref as ticket id, the UI criteria with the test-data ids found above, and the screenshots folder from Output Location as its `output_dir`. It starts the app if needed, authenticates, captures one labelled screenshot per criterion and per edge or negative case, and writes `REPORT.md` with a verdict into that folder. A UI criterion without a screenshot is not verified. On Fails, fix implementation bugs, re-run the affected tests, then re-run the skill; on Blocked or Partially verified, report the reason and list the unverified criteria for manual verification.
   - Backend criteria: verify with targeted tests or API calls.
   - Ask the user to confirm only criteria that cannot be verified automatically.

## Final Check

Before writing the log, verify:
- Every plan step was executed in order, or its skip is reported with the reason.
- Every deviation from the plan is reported.
- Build succeeds and all tests of the affected modules pass.
- Every behavior in the Testing Plan has a test, except layers without tests by convention.
- Review findings are fixed or reported.
- Lint and format are clean.
- Every acceptance criterion is verified with evidence or listed as needing manual verification with the reason.

## Output Location

Mirror the plan path: a plan at `ai/docs/plans/[FeatureName]/[NN]-[story-title].md` gets its execution log at `ai/docs/logs/[FeatureName]/[NN]-[story-title].md`, and screenshots in `ai/docs/logs/[FeatureName]/[NN]-[story-title]/`. Create the directories if missing.

The log contains: steps executed and skipped, deviations, files created and modified, test results, review findings and their resolution, lint results, acceptance-criteria results with the screenshot or test referenced per criterion, the live-QA verdict with a link to its `REPORT.md`, warnings and notes.

## Handoff

Reply in chat with:
1. Result: feature, modules, steps completed and skipped.
2. Files created and modified.
3. Tests: passed and failed per module; layers verified live instead of by tests.
4. Review verdict: safe to merge or needs fixes, with open findings.
5. Acceptance criteria per story: verified count out of total, the live-QA verdict for UI criteria, and each criterion needing manual verification with the reason.
6. The saved log path and next steps: manual checks still needed, then creating a pull request.
