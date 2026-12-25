# Job search and guarded form filling

This optional pipeline finds recent postings, filters them against your rules, prepares your
résumé (and prompts you before drafting a cover letter), fills application forms in a separate
Chrome window through a hard submit guard, and tracks every application in CSV, Obsidian, and
optional read-only Gmail.

Everything is built into this repository using Python 3.9+ standard library — **no external
plugin install and no Playwright required**.

## How it works

1. **Discover** (`scripts/job_search/discover.py`): reads public Greenhouse, Ashby, and Lever
   boards, GitHub job lists, and optionally `amazon.jobs` (respecting `robots.txt`).
2. **Filter** (`scripts/job_search/core/gate.py`): applies 12 deterministic rules — title,
   LinkedIn-only links, term, freshness/reposts, location, pay floor, skip list, GenAI rules,
   fail-closed prior-application check, dedupe, and per-company caps.
3. **Prepare**: uses your primary or tailored résumé PDF stamped with
   `scripts/job_search/browser/upload_guard.py`. If the posting or form asks for a cover letter,
   the agent stops and asks before drafting one.
4. **Fill safely** (`scripts/job_search/browser/browser_fill.py` or guarded MCP): opens the form
   in a dedicated Chrome profile (`~/.job-agent/chrome-profile` on port `9333`), fills fields with
   real clicks and typing, reads every answer back, and **stops before Submit**.
5. **You review and submit**: you check every answer and press Submit yourself.
6. **Track & sync** (`record.py`, `sync_vault.py`, `core/sync_status.py`): updates `queue.json`,
   `tracker.csv`, and Obsidian notes, and classifies replies from read-only Gmail.

## Where data lives

| Location | Holds | In Git? |
|---|---|---|
| This repository | Career history, profile, résumé, skills, scripts, docs | Yes (keep personal copy private) |
| `~/.job-agent/profile/` | `preferences.yaml`, `standing-answers.yaml`, `job-sources.json`, `corrections.md` | No |
| `~/.job-agent/state/` | Scans, `queue.json`, guard snapshot memory, submission read-backs, run lock | No |
| `~/.job-agent/chrome-profile/` | Isolated Chrome profile with its own logins | No |
| Your vault folder | `tracker.csv`, `Home.md`, `Applications.base`, `Applications/*.md` | No |

Set `JOB_AGENT_HOME` to move `~/.job-agent/`.

## Guides in this folder

| Guide | What it explains |
|---|---|
| [submit-guard.md](submit-guard.md) | How `submit_guard.py`, `browser_fill.py`, and native hooks work across Claude Code, Cursor, Codex, and other agents — and their real limits |
| [application-forms.md](application-forms.md) | Field-tested behavior and gotchas for Greenhouse, Ashby, Lever, Workday, Phenom, iCIMS, Amazon, Oracle, Google, and Apple |

See also [docs/setup/agent-setup.md](../setup/agent-setup.md) (steps 5–8) for setup and
[scripts/job_search/README.md](../../scripts/job_search/README.md) for every script command.
