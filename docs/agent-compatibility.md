# Agent compatibility

Career Resume Template is plain Markdown and LaTeX, so any agent that can read and edit files in a
repository can use it. Agents differ in what they **discover automatically**.

_Checked against official documentation in November 2026. Agent tools change quickly; please
open an issue or PR if something here is out of date._

## Summary

| Agent | Repository instructions | Optional skills | How to run a workflow |
|---|---|---|---|
| **Claude Code** | Native: `CLAUDE.md` imports `AGENTS.md` via `@AGENTS.md` | Native: `.claude/skills/` | Natural language, or `/resume-tailor` etc. |
| **Codex** (CLI / IDE) | Native: `AGENTS.md` | Native: `.agents/skills/` (a symlink to `.claude/skills/` here) | Natural language, `$resume-tailor`, or `/skills` |
| **Cursor** | Native: `AGENTS.md` | Native: `.claude/skills/` and `.agents/skills/` | Natural language, or `/resume-tailor` in Agent chat |
| **Other agents** | Point the agent to `AGENTS.md` | Ask it to read `.claude/skills/<name>/SKILL.md` | Natural language |

"Native" means the documentation says the tool discovers the file automatically. Every
workflow also works without skills, because `AGENTS.md` describes all of them.

The one exception is filling in application forms: the guard that stops an agent from submitting runs only
in **Claude Code**. Other agents can find jobs and prepare answers. See [job-search.md](job-search.md).

## Claude Code

- **Instructions:** Claude Code loads `CLAUDE.md`. This repository's `CLAUDE.md` contains the
  line `@AGENTS.md`, Claude Code's documented import syntax, so the shared instructions load
  without duplicating them. Recent Claude Code versions can also read `AGENTS.md` directly
  when no `CLAUDE.md` exists; the import keeps behavior consistent across versions.
  ([memory docs](https://code.claude.com/docs/en/memory))
- **Skills:** project skills are discovered from `.claude/skills/<name>/SKILL.md`. Claude picks
  them automatically based on their `description`, or you can run `/<name>`.
  ([skills docs](https://code.claude.com/docs/en/skills))

## Codex (OpenAI)

- **Instructions:** Codex reads `AGENTS.md` from the project root down to the current
  directory. ([AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md))
- **Skills:** Codex discovers repository skills in `.agents/skills/`. Here, `.agents/skills`
  is a symbolic link to `.claude/skills`, so there is one copy of each skill. Invoke a skill by
  typing `$` and its name (for example `$resume-audit`) or with `/skills`, or let Codex choose it.
  ([skills docs](https://learn.chatgpt.com/docs/build-skills))
- **Windows:** Git for Windows may check out symlinks as small text files unless symlink
  support is enabled (`git config --global core.symlinks true` plus Developer Mode or admin
  rights, then clone again). If `.agents/skills` isn't a folder after cloning, either fix
  symlinks or copy the skills manually:

  ```powershell
  Remove-Item .agents\skills
  Copy-Item -Recurse .claude\skills .agents\skills
  ```

  Copies drift, so re-copy after editing a skill.

## Cursor

- **Instructions:** Cursor supports `AGENTS.md` in the project root as an alternative to
  `.cursor/rules`. ([rules docs](https://cursor.com/docs/context/rules))
- **Skills:** Cursor discovers skills in `.agents/skills/` and `.cursor/skills/`, and for
  compatibility also loads `.claude/skills/`. ([skills docs](https://cursor.com/docs/context/skills))
  Because this repository exposes the same skills at both `.claude/skills` and
  `.agents/skills`, Cursor might list a skill twice. Both entries point to the same file.
- **Live preview:** Cursor uses the same `.vscode/settings.json` and LaTeX Workshop extension
  as VS Code. See [getting-started.md](getting-started.md#3-set-up-the-live-preview).

## Other agents

For agents not listed above (GitHub Copilot agent mode, Gemini CLI, Aider, Windsurf, Cline,
and others), behavior depends on the tool and version. Some read `AGENTS.md` automatically;
we have not verified each one. The reliable approach is to say so explicitly at the start of a
session:

> Read AGENTS.md and follow it for this session. For detailed steps, read
> .claude/skills/resume-tailor/SKILL.md.

Chat-only assistants without file access can still use Career Resume Template: paste `AGENTS.md`,
the relevant `SKILL.md`, `career-history.md`, and `profile.md` into the conversation, then copy
the result back. Mind what you paste (see [privacy.md](privacy.md)).
They can't run the helper scripts, so use the by-hand steps in the skills instead.

## Skill format

All skills follow the [Agent Skills specification](https://agentskills.io/specification):

- one folder per skill whose name matches the `name` field (lowercase letters, digits, hyphens)
- a `SKILL.md` with YAML frontmatter containing `name` and `description` (≤ 1024 characters)
- a plain-Markdown body with no bundled scripts, so the skills are readable by any agent or
  person. Skills may mention the repository's optional helpers (`scripts/*.py`), always with a
  by-hand fallback.
