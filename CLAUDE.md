@AGENTS.md

<!--
Claude Code reads CLAUDE.md. The import line above pulls in AGENTS.md, so all agents share one
set of instructions. Put Claude-specific notes below; keep everything else in AGENTS.md.
-->

## Claude Code notes

- Optional skills live in `.claude/skills/`. They are invoked automatically when relevant, or
  explicitly with `/career-update`, `/resume-update`, `/resume-tailor`, `/resume-audit`,
  `/career-gap-analysis`, and `/resume-build`.
