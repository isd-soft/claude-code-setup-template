# playwright-cli reference

## Contents
- Commands
- Reading hover tooltips
- Error handling

## Commands

Checked against `@playwright/cli` 0.1.18. The CLI is pre-1.0 and its commands can change; if a command below fails with an unknown-command or unknown-option error, run `playwright-cli --version` and `playwright-cli --help <command>` and use what the installed version offers.

`<target>` is an element ref from the latest `snapshot` (for example `e12`) or a unique selector. Run `playwright-cli --help <command>` for full options. Prefix every command with `-s=<test-name>` (see the session rule in SKILL.md).

| Task | Command |
|------|---------|
| Open browser | `playwright-cli open [url]` |
| Navigate | `playwright-cli goto <url>` |
| Reload page | `playwright-cli reload` |
| Page structure and refs | `playwright-cli snapshot [target]` |
| Search page for text or regex | `playwright-cli find "<text>"` |
| Click or double-click | `playwright-cli click <target>` / `playwright-cli dblclick <target>` |
| Fill input (replaces value) | `playwright-cli fill <target> "<text>"` (add `--submit` to press Enter after) |
| Type into focused element | `playwright-cli type "<text>"` |
| Select dropdown option | `playwright-cli select <target> "<value>"` |
| Check or uncheck | `playwright-cli check <target>` / `playwright-cli uncheck <target>` |
| Hover | `playwright-cli hover <target>` |
| Press key | `playwright-cli press Enter` (also `Tab`, `Escape`) |
| Scroll | `playwright-cli mousewheel 0 500` |
| Upload files | `playwright-cli upload <file...>` with absolute paths, after clicking the file input |
| Accept or dismiss dialog | `playwright-cli dialog-accept` / `playwright-cli dialog-dismiss` |
| Run JavaScript | `playwright-cli eval "() => <expression>" [target]` |
| Wait for an element or text | `playwright-cli run-code "async page => await page.getByText('<text>').first().waitFor({ timeout: 15000 })"` (add `state: 'hidden'` to wait for it to disappear) |
| Console errors | `playwright-cli console error` (add `--clear` to empty the list after reading it) |
| Network requests | `playwright-cli requests [--filter "<url-regex>"]`, then `playwright-cli request <index>` or `response-body <index>` |
| Screenshot | `playwright-cli screenshot [target] --filename=<abs-path> [--full-page]` |
| Resize viewport | `playwright-cli resize <w> <h>` |
| Save or load auth state | `playwright-cli state-save <file>` / `playwright-cli state-load <file>` |
| Close browser | `playwright-cli close` |
| List sessions | `playwright-cli list` |
| Kill all sessions (ask the user first) | `playwright-cli kill-all` |

Add `--raw` to print only the result value, which is useful for `eval`.

## Reading hover tooltips

Many UI libraries render tooltip text only while the trigger is hovered, into a detached element at the end of `body`, outside the trigger's DOM subtree. Some listen for `mouseenter` and `mouseover` events that `playwright-cli hover` does not reliably fire.

1. Try the simple path first: `playwright-cli hover <target>`, wait about 500 ms, then `playwright-cli find "<expected text>"`. Screenshot while the tooltip is still visible, before any other interaction moves the pointer.
2. If nothing appears, dispatch the events and read the text in one `eval`, so the hover is still active when the text is collected. Replace `<trigger-selector>` with a selector for the trigger and `<tooltip-selector>` with the library's tooltip element. Start with `[role=tooltip]`; if that returns nothing, snapshot the end of `body` to find the right element.

   ```bash
   playwright-cli eval "() => { const t = document.querySelector('<trigger-selector>'); t.dispatchEvent(new MouseEvent('mouseenter', {bubbles: true})); t.dispatchEvent(new MouseEvent('mouseover', {bubbles: true})); return new Promise(r => setTimeout(() => r([...document.querySelectorAll('<tooltip-selector>')].map(h => h.textContent.trim()).filter(Boolean)), 700)); }" --raw
   ```

3. Tooltips can accumulate in the DOM as successive elements are hovered, so the returned array grows. Read the last entry for the element just hovered, not the first.

## Error handling

| Symptom | Action |
|---------|--------|
| `playwright-cli: command not found` | Stop and ask the user to run `npm install -g @playwright/cli`. |
| `open` fails because the browser executable is missing | Run `playwright-cli install-browser`, then `open` again. |
| `open` fails, or the session is unresponsive | `playwright-cli -s=<test-name> close`, then `open` again. If it is still stuck, run `playwright-cli list`, and ask the user before `kill-all`: it also ends other agents' sessions. |
| 401, or redirect to the login page | Refresh the storage state (auth script or re-save), then `state-load` again. Do not fill the login form if the project provides an auth script. |
| Auth fails because a network service is unreachable | Report that VPN or network access is required and stop. |
| Ref not found, or click hits the wrong element | The ref is stale. Run `snapshot` again and use the new ref. |
| No database or API tool for test data | Ask the user for the ids; do not guess. |
| Page stuck on a loader | Wait and re-check with `find`. If it persists past about 60 seconds, check `console error` and `requests` for failed calls and report them. |
| Backend returns 500 | Inspect it with `requests` and `response-body <index>`. A missing-column or missing-table database error means the schema and the branch disagree: either this branch has pending migrations, or another branch or worktree sharing the same database applied migrations this branch lacks. Compare the database's migration history table with the branch's migrations folder before debugging code, and ask the user before applying or reverting migrations. |
| Screenshot fails with `ENOENT` | The cwd changed. Use an absolute `--filename` and `cd <repo-root> &&` before the call. |
| Screenshot shows a full-page error overlay | Run the overlay-removal `eval` from the evidence contract, then retake it. Report the compile error; if it is in a changed file, the verdict is Blocked. |
| Auth fails, or a step says to stop | Still close the browser, stop the servers you started, and write REPORT.md with verdict Blocked. |
| Page renders the app's 404 view | Wrong route. Snapshot the navigation menu and derive the route. |
