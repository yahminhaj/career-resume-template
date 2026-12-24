# Setup guide for AI agents

You are an AI agent, and someone asked you to set up this project for them. Do the steps in order. Steps 1
to 4 set up the career history and résumé. Steps 5 to 8 add the job search and are optional.

**Ground rules**

- Say what you are about to do. Ask before installing software or creating a repository.
- Only write facts the person gives you. The data in `examples/` belongs to a fictional person.
- The person does every sign-in, password, code and CAPTCHA, and submits every application.
- Nothing personal ever goes into the public template, only into the person's private copy and
  `~/.job-agent`.
- Every step can be repeated. If something is already done, move on.

## 1. Ask what they want

Ask whether they want the résumé part only, or the job search too. For the job search, check that they
have what it needs:

| Needed for | What |
|---|---|
| Everything | Git, Python 3.9+, an AI coding agent |
| Building the PDF | A LaTeX engine; see [getting-started.md](getting-started.md#2-install-a-latex-engine) |
| Job search | Claude Code, Google Chrome, Node.js 20.19+; tested on macOS |
| Optional | GitHub CLI, Obsidian (to browse the notes), Gmail connected to Claude (to track replies) |

## 2. Make a private copy

The copy will hold real work history, so it must be private. With the GitHub CLI:

```sh
gh repo create my-career --private --template yahminhaj/career-resume-template --clone
cd my-career
```

Without it, see [getting-started.md](getting-started.md#1-create-your-private-copy). Confirm that the
repository is private (`gh repo view --json visibility`). Then read `AGENTS.md` in the copy and follow it
from here on. If you are running in another folder, ask the person to open their agent in the new one.

## 3. Fill in the history and profile

Follow **Onboarding** in `AGENTS.md`. If they have a résumé, start from it. Interview them one role at a
time and write to `career-history.md`, then fill in `profile.md`: target titles, places, seniority, style
and claim limits.

Suggest voice input first (`/voice` in Claude Code): people give more detail when they talk. Ask one short
question at a time, follow up on numbers, baselines and who did what, and read back names and figures,
because speech recognition gets them wrong.

## 4. Make the résumé

Ask first, then write `resume.tex` from the history and build it:

```sh
python3 scripts/build_resume.py resume.tex --write
```

Look at the page and show it to the person. **If they only wanted the résumé part, you're done.**

## 5. Install the job search

Ask for a folder for the tracker and notes, outside this repository. If they use Obsidian, a new vault
works well. Then run, from the repository root:

```sh
claude plugin marketplace add azizu06/job-agent
claude plugin install job-agent@job-agent
python3 scripts/job_search/setup_workspace.py --vault ~/Documents/JobSearch
python3 scripts/job_search/setup_workspace.py --check
```

`--check` prints the exact command for anything still missing, including the browser connection. The
plugin is a separate open-source project by another author: tell the person, and link its page,
<https://github.com/azizu06/job-agent>. Don't run its own `/job-agent:setup`; it sets up a different
browser and tracker.

**Not Claude Code?** Skip the two `claude plugin` lines and run
`git clone https://github.com/azizu06/job-agent ~/.job-agent/plugin` instead. You can find jobs, prepare answers and
track applications, but not fill in forms: the submit guard only runs in Claude Code. The guard, browser and
Chrome lines of `--check` will stay TO DO.

Then the person restarts Claude Code in this folder, which loads the plugin, the guard and the browser
connection. After the restart, continue here.

## 6. Fill in the job search settings

- **`~/.job-agent/profile/preferences.yaml`:** start from `profile.md`. Ask about titles, places, minimum pay,
  how old a posting may be, and companies to skip.
- **`~/.job-agent/profile/standing-answers.yaml`:** take education and work history from
  `career-history.md`. Ask for the rest in one short batch: contact details, work authorization, start date,
  the three years-of-experience answers and expected pay. The demographic answers are optional; ask
  whether they want them saved at all. Fill in `skills` from `career-history.md` and have the person confirm the
  list: it is what goes into skills boxes, such as Workday's.
- **`~/.job-agent/profile/job-sources.json`:** the lists in it suit new graduates in software and data
  in the US. For other fields, swap in company boards that fit. Then run
  `python3 scripts/job_search/discover.py boards` to add about a thousand companies.

## 7. Connect Gmail and Obsidian

Both are optional, but they are how the person sees what happened after applying. Offer them, and tell the
person exactly this:

> **To keep track of your applications, connect two things:**
>
> 1. **Obsidian**, to see them. Install it from <https://obsidian.md>, choose **Open folder as vault**, and pick
>    your job search folder. Open `Home.md`. If the tables don't show, turn on **Bases** under Settings → Core
>    plugins.
> 2. **Gmail**, so I can spot replies. In Claude, open Settings → Connectors, find **Gmail**, connect it and
>    sign in yourself with the address you apply with. Then type `/mcp` in Claude Code to check that it's connected.
>
> I only search and read your email. I never send, label or delete anything.

Then:

- Set `receipts: gmail` in `preferences.yaml`, and try one search for a recent application receipt.
- Other agents: use a Gmail MCP server the person trusts, with read-only access. The setup script's email
  blocks only cover Claude's own Gmail connector.
- To let the agent work better with Obsidian files, the person can add the optional
  [obsidian-skills](https://github.com/kepano/obsidian-skills) plugin. The notes work without it.
- Offer a daily check. In Claude Code, "Check my email for replies every morning" schedules one, but it may
  only run while that session is open. Schedule it only if they say yes.

## 8. Try it with one job

1. Run `--check` again. Every line should say OK. If the job search Chrome isn't open, start it with the
   command it prints.
2. Follow the `job-search` skill (`.claude/skills/job-search/SKILL.md`): find jobs, then fill in **one**.
3. Stop before submitting. Let the person check every answer, and save their corrections.
4. Do more at a time only once they're happy with the first.

## When you're done

Tell the person what is set up, what isn't, and what they can say next:

- "Add what I did this week to my career history: …"
- "Find me new jobs and fill in the best three."
- "Fill in this one: <link>"
- "I submitted those. Mark them."
- "Check my email for replies."
