# Agent compatibility

Career Resume Template is plain Markdown, LaTeX, and standard-library Python, so any coding agent
that can read files and run commands can use every workflow — including guarded form filling.

_Checked against official documentation in December 2026._

## Summary

| Agent | Instructions | Skills | Submit guard | Form filling |
|---|---|---|---|---|
| **Claude Code** | Native: `CLAUDE.md` imports `AGENTS.md` | Native: `.claude/skills/` (`/name`) | Native hooks (`.claude/settings.local.json`) + `browser_fill.py` | Yes (CLI or guarded MCP) |
| **Cursor** | Native: `AGENTS.md` | Native: `.claude/skills/` and `.agents/skills/` (`/name`) | Native fail-closed hooks (`.cursor/hooks.json`) + `browser_fill.py` | Yes (CLI or guarded MCP) |
| **Codex** (CLI / IDE) | Native: `AGENTS.md` | Native: `.agents/skills/` symlink (`$name` or `/skills`) | Native hooks (`.codex/hooks.json`, trust via `/hooks`) + `browser_fill.py` | Yes (CLI or guarded MCP) |
| **Other agents** | Point to `AGENTS.md` | Ask to read `.claude/skills/<name>/SKILL.md` | Built into `browser_fill.py` | Yes (via `browser_fill.py` only) |

Every workflow also works without skills because [`AGENTS.md`](../../AGENTS.md) summarizes all
eight workflows.

## How form-filling safety works across agents

1. **Universal guarded CLI (`scripts/job_search/browser/browser_fill.py`):** works in **every**
   agent with Python 3.9+ and Chrome — no Playwright, no Node.js, no MCP server required. Every
   click, type, key press, script, and upload goes through `submit_guard.py` and `upload_guard.py`
   before touching Chrome.
2. **Native agent hooks (`setup_workspace.py`):** if you also connect `chrome-devtools-mcp` as
   `job-agent-dedicated`, `setup_workspace.py` registers `submit_guard.py` hooks for:
   - **Claude Code:** `.claude/settings.local.json` (`PreToolUse` / `PostToolUse`, plus denies
     unguarded browser tools and Gmail writes).
   - **Cursor:** `.cursor/hooks.json` (`beforeMCPExecution` / `afterMCPExecution` and
     `preToolUse` / `postToolUse` with `failClosed: true`, blocking unguarded browser MCPs and
     Gmail writes).
   - **Codex:** `.codex/hooks.json` (`PreToolUse` / `PostToolUse` matching browser and Gmail MCP
     tools; approve once via `/hooks` in Codex).

Read [submit-guard.md](../job-search/submit-guard.md) for exact rules and limits.

## Agent-specific notes

### Claude Code

- Loads `CLAUDE.md`, which imports `AGENTS.md` via `@AGENTS.md`.
- Discovers skills from `.claude/skills/<name>/SKILL.md` (`/<name>`).
- Restart Claude Code after `setup_workspace.py` updates `.claude/settings.local.json`.

### Cursor

- Reads `AGENTS.md` natively and loads skills from `.agents/skills/` and `.claude/skills/`
  (Cursor may list each skill twice because `.agents/skills` symlinks to `.claude/skills`; both
  point to the same file).
- Uses `.vscode/settings.json` for LaTeX Workshop live preview.
- Reload Cursor after `setup_workspace.py` writes `.cursor/hooks.json`.

### Codex (OpenAI)

- Reads `AGENTS.md` and discovers skills in `.agents/skills/` (symlink to `.claude/skills/`).
- On Windows without symlink support enabled, copy `.claude\skills` to `.agents\skills` manually
  and re-copy after edits.
- After `setup_workspace.py` writes `.codex/hooks.json`, open `/hooks` in Codex to review and
  trust the hook definition.
- **The job search needs more access than Codex gives by default.** Its sandbox blocks network access,
  including the job-search Chrome on your own computer, and writing outside the repository. Start Codex
  like this, with your own tracker folder:

  ```sh
  codex --sandbox workspace-write -c sandbox_workspace_write.network_access=true \
    --add-dir ~/.job-agent --add-dir ~/Documents/JobSearch
  ```

  Start the job-search Chrome yourself, in a normal terminal, before asking Codex to fill in a form:
  `python3 scripts/job_search/browser/launch_chrome.py`. Résumé and career history work needs none of this.
- Codex may have browser or computer-use tools of its own. The submit guard does not cover those, so don't
  let it use them on applications.

### Other agents

For GitHub Copilot agent mode, Gemini CLI, Aider, Windsurf, Cline, and others, start the session
with:

> Read AGENTS.md and follow it for this session. For detailed steps, read
> .claude/skills/<name>/SKILL.md.

For form filling, instruct the agent to use only `scripts/job_search/browser/browser_fill.py` and
not any unguarded browser tool.

## Skill format

All skills follow the [Agent Skills specification](https://agentskills.io/specification):

- one folder per skill whose name matches `name` (lowercase letters, digits, hyphens)
- YAML frontmatter with `name` and `description` (≤ 1024 characters)
- plain Markdown body with optional helper scripts and a by-hand fallback
