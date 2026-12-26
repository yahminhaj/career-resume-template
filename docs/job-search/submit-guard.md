# How the submit guard works (and its limits)

This repository's core job-search rule is simple: **the person reviews every form and presses
Submit.** Written instructions alone can be misread by an AI model, so the rule is enforced in
code by `scripts/job_search/browser/submit_guard.py`.

## Two layers of enforcement across every agent

1. **Guarded fill CLI (`scripts/job_search/browser/browser_fill.py`) — works in every agent.**
   Any agent that can run Python commands (Claude Code, Cursor, Codex, Gemini CLI, Aider,
   Windsurf, etc.) fills forms through `browser_fill.py`. Before any CDP message goes to Chrome,
   `browser_fill.py`:
   - verifies port `9333` belongs to the dedicated `~/.job-agent/chrome-profile` launched by
     `launch_chrome.py` (never your everyday Chrome),
   - runs `submit_guard.check_action(...)` against the latest saved snapshot, and
   - on `upload`, verifies the PDF's SHA-256 stamp via `upload_guard.py`.
2. **Native agent hooks (`scripts/job_search/setup_workspace.py`) — for MCP browser tools.**
   If you connect `chrome-devtools-mcp` as `job-agent-dedicated`, `setup_workspace.py` wires
   `submit_guard.py` directly into each agent's hook file (all git-ignored):
   - **Claude Code** (`.claude/settings.local.json`): `PreToolUse` / `PostToolUse` on
     `mcp__job-agent-dedicated__.*`, plus explicit deny rules for unguarded plugin browser tools
     and Gmail write tools.
   - **Cursor** (`.cursor/hooks.json`): `beforeMCPExecution` / `afterMCPExecution` and
     `preToolUse` / `postToolUse` with `"failClosed": true`, blocking unguarded browser MCP
     servers and Gmail write tools.
   - **Codex** (`.codex/hooks.json`): `PreToolUse` / `PostToolUse` matching browser and Gmail MCP
     tools (review and trust once via `/hooks` in Codex).

## What the guard blocks

| Action | Behavior |
|---|---|
| Click / drag on an unseen element ID | **Blocked** (requires a fresh snapshot first) |
| Click / drag on Submit, Apply, Send, Finish, Complete, Confirm, Agree, Accept, Sign, E-sign, or unlabelled element | **Blocked** (safe exceptions: `Apply Manually`, `Apply filters`, `Complete later`, `Accept cookies`, `Send feedback`) |
| Click or fill on a consent, attestation, terms, privacy, or signature checkbox/radio/switch | **Blocked** |
| Clicking Next, Continue, Proceed, Review or Save through the MCP browser, unless the last action was a new snapshot of that page | **Blocked**, because some sites rename that button to Submit |
| Typing into a button or link, which would press it | **Blocked** |
| Clicking a control that another one covers, such as a sticky Submit bar (`browser_fill.py` only) | **Blocked** |
| Pressing `Enter`, `Return` or `Space`, or typing with a submit key / trailing newline | **Blocked** (one strict exception: a single-line Enter in Workday's focused `"Type to Add Skills"` box on `*.myworkdayjobs.com`, good for one action right after a snapshot) |
| `evaluate_script` containing `.click`, `submit`, `dispatchEvent`, `KeyboardEvent`/`MouseEvent`, `fetch`, `XMLHttpRequest`, `sendBeacon`, `eval`, `Function(`, etc. | **Blocked** (read-only inspection scripts are allowed) |
| Navigating to `javascript:` or `linkedin.com` | **Blocked** |
| Accepting a browser alert/confirm dialog | **Blocked** |
| Uploading to an `"Autofill with resume"` / `"Import your profile"` input, or uploading a PDF without a valid SHA-256 stamp | **Blocked** |
| Unknown browser tool, missing script, bad JSON, or any crash inside the guard | **Blocked (fail closed, exit code 2)** |

## Honest limits to understand

- **It guards the intended path, not the whole operating system.** While the dedicated Chrome
  window is open, any local program on your machine can still reach `127.0.0.1:9333`. If an agent
  also has an unguarded browser tool or runs arbitrary shell scripts against port `9333`, it could
  bypass the command. That is why `setup_workspace.py` blocks unguarded browser MCP servers in
  Claude Code, Cursor, and Codex, and why you should close the job-search Chrome window when you
  finish.
- **Labels can change after a snapshot.** `browser_fill.py` checks the label again at the moment it clicks.
  The MCP route only knows the last snapshot, so it asks for a new one before Next-type buttons. Prefer
  `browser_fill.py`.
- **It judges controls by their accessible label.** A site that labels a final submission button
  "Next" (such as some Phenom flows) cannot be distinguished by label alone.
- **Your own clicks are never blocked.** When you click Submit in Chrome yourself, the guard does
  not run.
