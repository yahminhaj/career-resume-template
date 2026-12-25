# Agent skills and workflows

Career Resume Template defines eight workflows. Each is summarized in
[`AGENTS.md`](../../AGENTS.md) and spelled out in a portable Agent Skill under `.claude/skills/`
(symlinked at `.agents/skills/`).

## How skills work

Compatible agents (Claude Code, Cursor, Codex) load a skill automatically when your request
matches its description, or when you invoke it by name (`/resume-tailor`, `$resume-tailor`). Any
agent without skill discovery can still follow [`AGENTS.md`](../../AGENTS.md) or read
`.claude/skills/<name>/SKILL.md` directly.

## The eight workflows

| Skill | Example request | What it does |
|---|---|---|
| **`career-update`** | "Add what I did this week to my career history." · "What's missing from my history?" | Logs raw notes into deduplicated, tagged entries with stable IDs and open questions — or scans for missing metrics/tags. Never touches `resume.tex`. |
| **`resume-update`** | "Update my main résumé with my latest work." | Runs only on explicit request. Updates `resume.tex` inside existing macros, validates in `build/`, and writes `resume.pdf` only after checks pass. |
| **`resume-tailor`** | "Tailor my résumé to this job description: …" | Creates `applications/<company>-<role>/` with `job-description.md`, tailored `resume.tex` + `resume.pdf`, and `tailoring-notes.md`. Prompts if the posting asks for a cover letter. Primary résumé stays untouched. |
| **`cover-letter`** | "Write a cover letter for this job: …" | Drafts `cover-letter.md` and claim map `cover-letter-notes.md` from the posting, history, profile, and application résumé/notes. Also reviews/fact-checks letters. Prompts before drafting if the user hasn't asked. |
| **`resume-audit`** | "Audit my résumé." · "Fact-check my résumé." | Read-only review: claim-by-claim table against `career-history.md`, plus prose quality, formatting, ATS readability, and confidentiality checks. No fake ATS scores. |
| **`career-gap-analysis`** | "What am I missing for senior ML roles?" | Separates underrepresented skills from real knowledge and experience gaps, with prioritized projects and learning steps. |
| **`resume-build`** | "Compile my résumé and check it." | Compiles into `build/` via `scripts/build_resume.py`, checks log errors, overfull boxes, page count, text extraction, and page bounds, and inspects the rendered page. |
| **`job-search`** | "Find me new jobs and fill in the best three." · "Check my email for replies." | Self-contained job discovery, deterministic filtering, guarded form filling in a dedicated Chrome window (works across agents), and CSV/Obsidian/Gmail tracking. Always stops before Submit. |

## Try them safely on the example

In a scratch clone of the template (never your real personal copy), copy
`examples/career-history.example.md` to `career-history.md` and `examples/profile.example.md` to
`profile.md`, then try:

> Tailor my résumé to examples/job-description.example.md.
> Write a cover letter for examples/job-description.example.md.

## Writing your own skill

Add a folder under `.claude/skills/<name>/SKILL.md` whose folder name matches `name` (lowercase
letters, digits, hyphens) and whose `description` (≤ 1024 chars) says both **what** it does and
**when** to use it:

```markdown
---
name: interview-prep
description: Builds behavioral interview stories (STAR format) from career-history.md for a target role. Use when the user is preparing for interviews.
---

# interview-prep
1. Read career-history.md and the target job description.
2. ...
```

Add a matching row to the workflow table in [`AGENTS.md`](../../AGENTS.md) so agents without skill
discovery can follow it too.
