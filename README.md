<p align="center">
  <img src="assets/banner.svg" alt="Career Resume Template: my work history in Markdown, a LaTeX résumé, and AI coding agents that keep the two in sync." width="100%">
</p>

# Career Resume Template

A repo where your **entire** work history lives in a Markdown file, and an AI agent uses it to write
your résumé, find jobs, fill in applications and keep track of them. You check everything and press
Submit yourself.

It's just Markdown, LaTeX and a few Python scripts. No server and no API keys.

## Set it up with your AI agent

Paste this into Claude Code. Codex, Cursor and others work too, for everything except filling in forms:

```text
Set up https://github.com/yahminhaj/career-resume-template for me.
Read docs/agent-setup.md in that repo and follow it step by step.
```

The agent makes you a **private** copy, interviews you about your work, builds the résumé, and sets up the
job search if you want it. Prefer to do it by hand? See [docs/getting-started.md](docs/getting-started.md).

## How it works

```mermaid
flowchart LR
    H["career-history.md<br/>everything you've done"] --> R["resume.tex<br/>one page"]
    P["profile.md<br/>your goals and style"] --> R
    P --> F["Find jobs<br/>public job boards"]
    F --> J["Judge the fit<br/>honestly"]
    J --> A["Fill in the form<br/>separate Chrome window"]
    R --> A
    A --> Y["You check it<br/>and submit"]
    Y --> T["Tracker and notes"]
```

1. **Tell it what you did.** The agent adds it to `career-history.md` with the numbers, who did what, and
   what's confidential. Nothing gets lost because it didn't fit on a page.
2. **Get a résumé.** `resume.tex` is a short pick from that history. The agent can also make a tailored
   copy for one job.
3. **Find jobs.** It reads public job boards, filters by your titles, places and pay, and tells you which
   ones are a real match and which are long shots.
4. **Fill in applications.** It fills in the form from your saved answers, then stops.
5. **Submit and track.** You check it and submit. Every application lands in `tracker.csv` and in notes you
   can browse in Obsidian.

## Best way to record your history: talk

Turn on voice mode in your agent and just tell it about your work, like you'd tell a friend. You'll give
more vivid detail out loud than you would typing, and the agent asks follow-up questions, so the important
stuff gets recorded: the numbers, what was hard, and which part was yours. It all goes into
`career-history.md`, ready for every résumé and application later.

In Claude Code, type `/voice` to turn it on, hold <kbd>Space</kbd> while you talk, then press Enter to send.
Start with: *"Interview me about my last job, one question at a time, and add it to my career history."* The
agent replies in text. [More tips](docs/career-history-guide.md#talk-instead-of-typing)

## What you can say

| You say | What happens |
|---|---|
| "Add what I did this week to my career history: …" | A new entry, with questions about anything unclear |
| "Update my résumé with my latest work." | The main résumé changes, only when you ask |
| "Tailor my résumé to this job: …" | A separate copy in `applications/` |
| "Write a cover letter for this job: …" | A letter from your history, profile, and that application |
| "Fact-check my résumé." | Every claim compared with your history |
| "What am I missing for senior roles?" | Skills to show, learn or get experience in |
| "Find me new jobs and fill in the best three." | Forms filled in and waiting for you |
| "Fill in this one: *link*" | The same, for a job you found |
| "I submitted those. Any replies?" | Tracker updated, and email checked if you connected Gmail |

## Keep track of your applications

Connect these two once and the agent can tell you what happened after you applied:

- **Obsidian** shows every application with its status, pay and link. Open your job search folder as a vault
  and start at `Home.md`.
- **Gmail** lets the agent spot replies. Connect it in Claude under Settings → Connectors, then say "Check my
  email for replies." It only searches and reads.

The steps are in the [setup guide](docs/agent-setup.md#7-connect-gmail-and-obsidian).

## The rules it follows

- **It never makes things up.** If it isn't in your history, it doesn't go on a résumé, a cover letter, or a form.
- **It never submits.** In Claude Code, a [guard](docs/job-search.md#why-it-cant-submit-for-you) also blocks
  submit buttons, signatures and consent boxes. It's a safety net, so still check every form.
- **It leaves the sensitive parts to you:** passwords, codes, CAPTCHAs, ID checks and legal agreements.
- **It keeps confidential work out.** Anything you mark `[confidential]` stays in your history.

The full list is in [AGENTS.md](AGENTS.md).

## What you need

| For | You need |
|---|---|
| The history and résumé | Git, Python 3.9+ and an AI coding agent. A LaTeX engine to build the PDF, or use Overleaf |
| Filling in forms (optional) | Claude Code, Chrome, Node.js 20.19+ and the free [job-agent plugin](https://github.com/azizu06/job-agent) by Aziz Umarov. Tested on macOS |

**Which agent?** Any agent can do the history, résumé, job finding and tracking. Only Claude Code fills in forms,
because the guard that stops it from submitting only runs there.
[More on that](docs/job-search.md#which-agents-can-do-what).

## What's in here

```text
career-history.md     everything you've done (the facts)
profile.md            your goals, style and limits
resume.tex            the résumé
applications/         tailored résumés (not in Git)
AGENTS.md             the rules every agent follows
.claude/skills/       step-by-step instructions for each task
scripts/              résumé builder, updater and job_search/
docs/                 the guides
examples/             a made-up person, Jordan Rivera
```

Your job search settings, form answers and tracker live outside the repo, in `~/.job-agent` and a folder
you choose.

<p align="center">
  <a href="examples/resume.example.pdf"><img src="assets/resume-preview.png" alt="Page 1 of the example résumé for the fictional Jordan Rivera: a one-page single-column layout with Education, Technical Skills, Work Experience, and Projects." width="520"></a>
</p>

## Guides

- [Setup for AI agents](docs/agent-setup.md) and [setup by hand](docs/getting-started.md)
- [The job search](docs/job-search.md) and [filling in forms](docs/application-forms.md)
- [Writing the career history](docs/career-history-guide.md), [writing standards](docs/writing-standards.md)
  and [the LaTeX layout](docs/latex-template.md)
- [All the skills](docs/skills.md) and [which agents work](docs/agent-compatibility.md)
- [Getting updates](docs/framework-updates.md) and [privacy](docs/privacy.md)

## Privacy

Keep your copy **private**: it holds your real work history. Even there, leave out employer secrets. Your
AI agent may send what it reads to its provider. More in [docs/privacy.md](docs/privacy.md).

## License

[MIT](LICENSE). The résumé layout builds on templates by Jake Gutierrez and Sourabh Bajaj, and the job
search on the job-agent plugin; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Want to help? See
[CONTRIBUTING.md](CONTRIBUTING.md).
