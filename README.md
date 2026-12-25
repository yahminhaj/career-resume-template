<p align="center">
  <img src="assets/banner.svg" alt="Career Resume Template: your work history in Markdown, a LaTeX résumé, and AI coding agents that keep them in sync." width="100%">
</p>

# Career Resume Template

Keep your full career history in one Markdown file, and let an AI coding agent turn it into
honest résumés, cover letters, and pre-filled job applications — while you review everything and
press Submit yourself.

Everything runs locally with Markdown, LaTeX, and standard-library Python. No server, no API keys,
and no external job-search plugin required.

## Quick start

Paste this into Claude Code, Cursor, or Codex:

```text
Set up https://github.com/yahminhaj/career-resume-template for me.
Read docs/setup/agent-setup.md and follow it step by step.
```

The agent creates a **private** copy for you, interviews you about your work, builds your résumé,
and optionally sets up the local job search. Prefer manual setup? See
[docs/setup/getting-started.md](docs/setup/getting-started.md).

## How each part works

| Feature | What it does | Guide |
|---|---|---|
| **Career history & résumé** | Record everything you've done in `career-history.md`, style it with `profile.md`, and compile a clean one-page LaTeX résumé (`resume.tex`). | [docs/resume/README.md](docs/resume/README.md) |
| **Tailoring & cover letters** | Target a specific posting in its own `applications/<company>-<role>/` folder with a tailored résumé, cover letter, and fact-checked notes — without touching your main résumé. | [docs/resume/README.md](docs/resume/README.md) |
| **Job search & form filling** | Scan public job boards, filter against your rules, fill application forms in a separate Chrome window through a hard submit guard, and track replies in CSV, Obsidian, and Gmail. | [docs/job-search/README.md](docs/job-search/README.md) |
| **Agent skills** | Eight reusable workflows (`/career-update`, `/resume-update`, `/resume-tailor`, `/cover-letter`, `/resume-audit`, `/career-gap-analysis`, `/resume-build`, `/job-search`) discovered natively by Claude Code, Cursor, and Codex. | [docs/skills/README.md](docs/skills/README.md) |
| **Scripts & automation** | Standard-library Python helpers for LaTeX builds, application folders, framework updates, job discovery, guarded browser filling, and tracking. | [scripts/README.md](scripts/README.md) |

## What you can say

| You say | What happens |
|---|---|
| "Add what I did this week to my career history: …" | Structured, deduplicated entry with status tags and follow-up questions |
| "Update my résumé with my latest work." | Updates `resume.tex` and builds `resume.pdf` (only when you ask) |
| "Tailor my résumé to this job: …" | New folder under `applications/` with tailored PDF and gap notes |
| "Write a cover letter for this job: …" | Drafts `cover-letter.md` + claim map in the application folder |
| "Fact-check my résumé." | Compares every bullet, number, and date against `career-history.md` |
| "What am I missing for senior roles?" | Separates missing visibility from real knowledge or experience gaps |
| "Find me new jobs and fill in the best three." | Scans, filters, fills forms in a dedicated Chrome window, and stops at Submit |
| "I submitted those. Any replies?" | Updates your tracker and checks read-only Gmail if connected |

**Tip:** Turn on voice mode (`/voice` in Claude Code) and talk through your past roles like you'd
tell a friend. The agent asks for numbers, baselines, and what part was yours, then writes clean
entries into `career-history.md`.

## Safety rules

- **Never invents facts.** Nothing enters a résumé, cover letter, or form unless it is in
  `career-history.md` or stated by you in the session.
- **Never submits.** A submit guard blocks Submit buttons, consent/signature boxes, Enter, and
  click-scripts — both inside the cross-agent `browser_fill.py` CLI and via native hooks for
  Claude Code, Cursor, and Codex. You always review and press Submit.
- **Leaves sensitive steps to you:** passwords, sign-ins, 2FA codes, CAPTCHAs, IDs, SSN, DOB,
  and legal agreements.
- **Protects confidential work.** `[confidential]` stays in your history and never leaves it.

Full operating rules live in [AGENTS.md](AGENTS.md).

## Repository layout

```text
career-history.md      Your full professional record (the source of truth)
profile.md             Your targets, tone, claim limits, and settings
resume.tex             Your primary one-page LaTeX résumé
applications/          Per-job tailored résumés, cover letters, and notes (git-ignored)
AGENTS.md / CLAUDE.md  Rules every AI agent follows
.claude/skills/        The 8 agent workflows (symlinked at .agents/skills/)
docs/                  Feature READMEs and guides (setup, resume, job-search, skills)
scripts/               Python helpers (résumé build, framework sync, self-contained job search)
examples/              Fictional sample person (Jordan Rivera) to try workflows safely
tests/                 Automated test suite (python3 -m unittest discover -s tests)
```

Personal job-search settings, standing form answers, the dedicated Chrome profile, and your
tracker vault live **outside** this repo in `~/.job-agent/` and a folder you choose.

<p align="center">
  <a href="examples/resume.example.pdf"><img src="assets/resume-preview.png" alt="Page 1 of the example résumé for the fictional Jordan Rivera" width="520"></a>
</p>

## Requirements

| For | Needed |
|---|---|
| History, résumé, cover letters | Git, Python 3.9+, any AI coding agent, and a LaTeX engine (or Overleaf) |
| Job search & guarded form filling | Add Google Chrome (works in Claude Code, Cursor, Codex, and other agents via `browser_fill.py`; optional MCP mode uses Node.js 20.19+) |

## Privacy & License

Keep your personal copy **private** — see [docs/setup/privacy.md](docs/setup/privacy.md).
MIT licensed ([LICENSE](LICENSE)); third-party credits in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
