# Setup guide for AI agents

You are an AI agent, and someone asked you to set up this project for them. Follow the steps in
order. Steps 1 to 4 set up the career history and résumé. Steps 5 to 8 add the optional job search.

**Ground rules**

- Say what you are about to do. Ask before installing software or creating a repository.
- Only write facts the person gives you. The data in `examples/` belongs to a fictional person.
- The person does every sign-in, password, code, and CAPTCHA, and submits every application.
- Nothing personal ever goes into the public template — only into the person's private copy and
  `~/.job-agent`.
- Every step is repeatable. If something is already done, move on.

## 1. Ask what they want

Ask whether they want the résumé workflows only, or the job search too. Check requirements:

| Needed for | What |
|---|---|
| Everything | Git, Python 3.9+, an AI coding agent |
| Building the PDF | A LaTeX engine; see [getting-started.md](getting-started.md#2-install-a-latex-engine) |
| Job search & form filling | Google Chrome (uses built-in `browser_fill.py`; optional MCP browser mode also uses Node.js 20.19+) |
| Optional | GitHub CLI, Obsidian (to browse notes), read-only Gmail connector (to track replies) |

## 2. Make a private copy

Real career history belongs in a **private** repository. With the GitHub CLI:

```sh
gh repo create my-career --private --template yahminhaj/career-resume-template --clone
cd my-career
```

Without `gh`, see [getting-started.md](getting-started.md#1-create-your-private-copy). Confirm the
repo is private (`gh repo view --json visibility`), then read [`AGENTS.md`](../../AGENTS.md) inside
the new copy and continue from there.

## 3. Fill in the history and profile

Follow **Onboarding** in [`AGENTS.md`](../../AGENTS.md). If they have a résumé, seed from it first.
Interview them one role at a time and write to `career-history.md`, then fill in `profile.md`
(target titles, locations, seniority, tone, cover-letter preferences, and claim limits).

Suggest voice input first (`/voice` in Claude Code): people give richer detail out loud. Ask one
short question at a time, follow up on numbers, baselines, and attribution, and read back names
and figures to catch transcription slips.

## 4. Build the primary résumé

Ask first, then write `resume.tex` from the history and compile it:

```sh
python3 scripts/build_resume.py resume.tex --write
```

Inspect the rendered page and show the person. **If they only wanted the résumé part, stop here.**

## 5. Set up the job search workspace and submit guards

Everything for job discovery, filtering, guarded form filling, and tracking is built into this
repository — no external plugin install is needed.

Ask for a folder for the tracker and notes **outside** this repository (an Obsidian vault works
well). Then run from the repository root:

```sh
python3 scripts/job_search/setup_workspace.py --vault ~/Documents/JobSearch
python3 scripts/job_search/setup_workspace.py --check
```

This creates `~/.job-agent/`, creates `tracker.csv` and Obsidian templates in the vault, and
registers local submit-guard hooks for:

- **Claude Code** (`.claude/settings.local.json` — restart Claude Code to load)
- **Cursor** (`.cursor/hooks.json` — reload Cursor to load)
- **Codex** (`.codex/hooks.json` — run `/hooks` in Codex to review and trust)

**In Codex**, the job search also needs network access and the two folders above. Ask the person to restart
Codex with the command in [agent-compatibility.md](agent-compatibility.md#codex-openai).

Any agent (including Gemini CLI, Aider, Windsurf, etc.) can also fill forms directly using
`scripts/job_search/browser/browser_fill.py`, which enforces `submit_guard.py` and
`upload_guard.py` in-process with Python's standard library only.

If the person also wants the optional `chrome-devtools-mcp` server in Claude Code, `--check`
prints the `claude mcp add` command for it.

## 6. Fill in the job search settings

- **`~/.job-agent/profile/preferences.yaml`:** start from `profile.md`. Ask about titles,
  locations, minimum pay, maximum posting age, and companies to skip.
- **`~/.job-agent/profile/standing-answers.yaml`:** copy education and work history from
  `career-history.md`. Ask for contact details, work authorization, start date, the three
  years-of-experience answers, expected pay, and confirmed `skills`. Demographic answers are
  optional — leave blank unless they want them saved.
- **`~/.job-agent/profile/job-sources.json`:** swap in company boards that match their field, then
  run `python3 scripts/job_search/discover.py boards` to collect Greenhouse/Ashby/Lever boards.

## 7. Connect Gmail and Obsidian (optional)

Offer both and tell the person:

> **To track what happens after you apply, connect two things:**
>
> 1. **Obsidian** — install from <https://obsidian.md>, choose **Open folder as vault**, pick your
>    job-search folder, and open `Home.md`. Turn on **Bases** under Settings → Core plugins if
>    the tables do not show.
> 2. **Gmail** — connect read-only Gmail in your agent (in Claude: Settings → Connectors → Gmail,
>    then `/mcp` to verify).
>
> I only search and read email. I never send, label, or delete anything.

Then set `receipts: gmail` in `preferences.yaml` and test one receipt search. Our Claude Code,
Cursor, and Codex guard configs block Gmail write tools on this repository.

## 8. Try one application

1. Start the dedicated Chrome window:

   ```sh
   python3 scripts/job_search/browser/launch_chrome.py
   ```

2. Run `python3 scripts/job_search/setup_workspace.py --check`. Every required line should say `OK`.
3. Follow the `job-search` skill (`.claude/skills/job-search/SKILL.md`): find jobs and fill in **one**.
4. Stop before submitting. Let the person verify every field and save any corrections.

## When you're done

Tell the person what is ready, what is skipped, and example prompts to try next:

- "Add what I did this week to my career history: …"
- "Tailor my résumé and write a cover letter for this job: …"
- "Find me new jobs and fill in the best three."
- "Fill in this one: <link>"
- "I submitted those. Check my email for replies."
