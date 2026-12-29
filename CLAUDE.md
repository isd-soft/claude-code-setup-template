# [Project Name] Claude Code Context

## Overview
[One or two lines describing the main purpose of the project]

## Architecture rules
[Intended architecture and layering rules that the code alone doesn't show: allowed dependency directions, module boundaries, which of several existing patterns or libraries new code must use, and where legacy code deviates from these rules]

## Hard constraints
[Rules every change must respect, with the reason for each (for example supported platforms, forbidden dependencies, compliance requirements)]

## Commands and scripts
[Frequently used commands/scripts (build, test, lint, format, run), the directories they need to be run from, and short descriptions of what they do]

## Local run & QA
[Facts the playwright-qa-cli skill needs to verify features live: app base URL and backend URL if separate; command to start each server and the directory it runs from; health-check URL for each server; authentication method (auth script and the storage-state file it writes, or an existing state file kept outside the repo); how to find test data (database tool, API, seed data) and the route pattern for each page; text of any global loader or background-job indicator]

## Story workflow
[Facts the story skills need. Leave out a line that does not apply:
- Tracker: none, or its name (Azure DevOps, Jira, GitHub Issues), the link format of a ticket, and the MCP server or command that reads and writes tickets
- Pull requests: the host and the command that creates one, or "by hand"
- Default branch, branch names and commit message format
- Tests that are known to fail, with the reason
- Documentation: the index page, the folder and template for ADRs, and pages that are published automatically]

## Module documentation
[List of the modules' CLAUDE.md files with descriptions of their responsibilities]

## Glossary
[Project-specific terms and their meanings]
