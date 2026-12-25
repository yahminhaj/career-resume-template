# The job search

This optional part finds jobs, fills in applications and keeps track of them. The résumé part works
without it. To set it up, give your agent [agent-setup.md](agent-setup.md).

## How it works

1. **Find.** `scripts/job_search/discover.py` reads public job boards (Greenhouse, Ashby, Lever), new-grad
   lists on GitHub and, if you turn it on, amazon.jobs. It keeps what fits your titles, places, posting
   age and degree, and skips what you already applied to. It respects each site's robots.txt.
2. **Judge.** The agent reads each posting, compares it with your real experience and says plainly whether
   it is a strong match or a long shot.
3. **Prepare.** It uses your primary résumé, or a tailored copy when that clearly helps. If the
   posting or the form asks for a cover letter, it prompts you and writes one only after you agree.
4. **Fill in.** It opens the form in a separate Chrome window, fills it in from your saved answers, reads
   every field back and stops.
5. **You submit.** You check the form and press the button.
6. **Track.** Each application gets a row in `tracker.csv` and a Markdown note you can browse in Obsidian.

You can also paste links to jobs you found yourself, for example the company's own page for something you
saw on LinkedIn. The agent never opens LinkedIn.

## What goes where

| Place | Holds |
|---|---|
| This repository | Your history, profile and résumé, plus the scripts and instructions |
| `~/.job-agent/profile/` | `preferences.yaml` (what to look for), `standing-answers.yaml` (form answers), `job-sources.json` (where to look), `corrections.md` (what the agent learned) |
| `~/.job-agent/state/` | The queue, scans and saved postings |
| `~/.job-agent/chrome-profile/` | The separate Chrome profile, including your sign-ins |
| Your vault folder | `tracker.csv`, `Home.md`, `Applications.base` and one note per application |

Nothing in the last four rows is in Git. Set `JOB_AGENT_HOME` to move `~/.job-agent`.

## The scripts

Python 3.9 or later, standard library only. The filter, queue and tracker come from the
[job-agent plugin](https://github.com/azizu06/job-agent) (tested with 0.1.0).

| Script | What it does |
|---|---|
| `scripts/job_search/setup_workspace.py` | Creates the workspace and registers the guard. `--check` shows what is left |
| `scripts/job_search/discover.py` | `boards` collects company job boards, `scan` finds jobs, `mark` hides what you've seen |
| `scripts/job_search/record.py` | Records or updates one application everywhere |
| `scripts/job_search/sync_vault.py` | Rebuilds the notes and picks up statuses you set in them |
| `scripts/job_search/submit_guard.py` | Blocks the agent from submitting (below) |

## Why it can't submit for you

The instructions say never to submit, and in Claude Code a hook enforces it. `submit_guard.py` checks every
browser action first and blocks submit buttons, consent and signature boxes, the Enter key and scripts
that click. If the guard itself fails, the action is blocked too.

It has limits. It judges buttons by their label, so a site that labels its submit button "Next" could
slip through. It only covers the `job-agent-dedicated` browser tools, in this repository, in Claude Code.
Other agents have no guard here, so let them find and prepare jobs but fill in the forms yourself.
Sometimes it blocks something harmless; click that yourself. The Enter key has one exception: Workday's skills
box, which can't be filled in without it.

## Which agents can do what

| | Claude Code | Codex, Cursor and others |
|---|---|---|
| Career history, profile and résumé | Yes | Yes |
| Find and judge jobs | Yes | Yes |
| Tracker and Obsidian notes | Yes | Yes |
| Check Gmail for replies | Yes | If the agent has a Gmail connection |
| Fill in forms | Yes, with the guard | No. It gives you the answers to paste |

Only Claude Code has been tested for the job search. Other agents need their own copy of the plugin's
scripts: `git clone https://github.com/azizu06/job-agent ~/.job-agent/plugin`.

## Keeping track

**Obsidian** is where you see everything. Open your vault folder in it: `Home.md` shows what is waiting for
you, and every application has a note with its status, pay, posting date and link. Set **Set status** on a
row and the next sync moves it into the tracker. Without Obsidian, `tracker.csv` and the notes open in any editor.

**Gmail** is how the agent notices replies. Ask "Check my email for replies" and it looks for receipts,
assessments, interviews and rejections, updates the tracker and notes, and tells you about deadlines. It
only searches and reads. For Claude's Gmail connector, the setup script also blocks sending, labelling and
deleting in this repository. For the connection steps, see [agent-setup.md](agent-setup.md#7-connect-gmail-and-obsidian).

## Before you rely on it

- **Check every form.** You are responsible for what you send. Some employers limit or ban AI help, or
  limit how often you can apply, and some sites' terms restrict automated tools. Read the posting.
- **The Chrome window can be controlled by other programs on your computer** while it is open, through
  a port that only your computer can reach. Close it when you're done, and don't sign in to your bank or work
  accounts there.
- **Your answers are personal.** The AI agent you use sends what it reads to its provider. See
  [privacy.md](privacy.md).
- **Built and tested on macOS with Claude Code.** Windows and Linux are untested.
