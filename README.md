<p align="center">
  <img src="assets/banner.svg" alt="Career Resume Template: my work history in Markdown, a LaTeX résumé, and AI coding agents that keep the two in sync." width="100%">
</p>

# Career Resume Template

I got tired of re-explaining my background to an AI every time I wanted to update my résumé,
so I made this: a repo where my **entire** work history lives in a Markdown file, and the
résumé is just a LaTeX file generated from it. I open the folder in Claude Code, Codex, or
Cursor, tell it what I worked on, and it updates the history, edits the résumé, and
recompiles the PDF.

No app, no server, no API keys. It's just Markdown, LaTeX, and Git.

## The idea

A one-page résumé only fits a fraction of what you've done, and the rest gets forgotten.
So there are two layers:

- **`career-history.md`** is everything: every project, the numbers and where they came from,
  who did what, what's still in progress, and what's confidential. It's the source of truth.
- **`resume.tex`** is a short, curated pick from that history. Cut a bullet from the résumé
  and it's still saved in the history for next time.

`profile.md` holds preferences (target roles, length, words to avoid), and `AGENTS.md` holds
the rules every agent follows. The big ones: don't make things up, don't leak confidential
stuff, and actually compile and check the PDF before saying it's done.

<p align="center">
  <img src="assets/architecture.svg" alt="Diagram: career-history.md and profile.md feed AI agents that follow AGENTS.md. The agents use optional skills (capture, update, tailor, audit, analyze, build) to produce a master résumé, tailored résumés, gap analyses, and interview notes. New work gets written back into career-history.md." width="100%">
</p>

## How I use it

<p align="center">
  <img src="assets/workflow.svg" alt="Loop: do some work, describe it to the agent, update career-history.md, pick what's relevant, generate the résumé, check it, apply, repeat." width="100%">
</p>

For example, I tell the agent:

> "Finally got the eval harness merged. Until now release reviews only looked at overall AUROC.
> Mine slices triage predictions across 14 patient groups, and it caught a recall gap on one
> intake channel before release. The team fixed it with more data. I built the harness myself."

It adds an entry to `career-history.md`:

```markdown
#### QH-02: Subgroup evaluation harness for the triage model
- **Status:** completed (2024-02) · `[reported]`
- **Context:** Release reviews compared overall AUROC only.
- **Outcomes:** Found a recall gap for one intake channel; the team closed it before release.
- **Metrics:** 14 subgroups `[reported]`. Gap size not recorded (patient data, `[confidential]`).
- **Attribution:** Harness built individually; the fix was a team effort.
```

It asks whether there's a doc it can cite for the numbers and whether the work is OK to
mention publicly. Once that's settled, the entry turns into one résumé bullet:

```latex
\item Designed an offline evaluation harness covering \textbf{14 patient subgroups};
      it surfaced a recall gap the team closed before the 2024 release.
```

The confidential number stays out, and the team gets credit for the fix.

_(All the example data in this repo is a made-up person, "Jordan Rivera".)_

## Setup

1. Make your own **private** copy (it's going to hold your real work history):
   ```sh
   gh repo create my-career --private --template yahminhaj/career-resume-template --clone
   ```
   or click **Use this template** on GitHub and pick **Private**.
2. Open the folder in your agent of choice.
3. Paste this to get started:
   ```text
   Read AGENTS.md, then interview me one role at a time to fill in career-history.md: dates,
   scope, accomplishments, metrics and where they come from, and what's confidential. Then ask
   about my preferences for profile.md. Don't change resume.tex yet.
   ```
4. Keep the included `resume.tex` or drop in your own (an Overleaf export works fine).
5. Ask it to update and compile the résumé.

To compile locally you need a LaTeX engine (TeX Live, MacTeX, MiKTeX, or Tectonic), or you
can just compile on Overleaf. More detail in [docs/getting-started.md](docs/getting-started.md).

## Live preview

<p align="center">
  <img src="assets/workspace-preview.svg" alt="Illustration (not a real screenshot): career-history.md on the left, the résumé PDF in the middle, and the agent chat on the right." width="100%">
</p>

That's a mockup of the setup, not a screenshot of an app. With **VS Code** or **Cursor** plus
the **LaTeX Workshop** extension, [`.vscode/settings.json`](.vscode/settings.json) rebuilds
the PDF whenever a `.tex` file changes. So when the agent edits the résumé, the preview next
to it updates by itself, as long as a LaTeX engine is installed.

## Example output

<p align="center">
  <a href="examples/resume.example.pdf"><img src="assets/resume-preview.png" alt="Page 1 of the example résumé for the fictional Jordan Rivera: a single-column layout with Summary, Experience, Projects, Education, and Skills." width="640"></a>
</p>

That's the real compiled output of [`resume.tex`](resume.tex) ([PDF](examples/resume.example.pdf)),
built with Tectonic. It's a single column with standard headings and selectable text, so
applicant tracking systems can read it. The fuller
[example career history](examples/career-history.example.md) behind it shows how much more
gets recorded than ends up on the page.

## Skills (optional)

There are six [Agent Skills](https://agentskills.io) in [`.claude/skills/`](.claude/skills).
They're step-by-step checklists the agent picks up automatically. You don't need them, since
`AGENTS.md` covers the same workflows, but they make results more consistent.

| Skill | What it does | Say something like |
|---|---|---|
| [`career-update`](.claude/skills/career-update/SKILL.md) | Turns rough notes into history entries | "Add what I did this week to my career history: …" |
| [`resume-update`](.claude/skills/resume-update/SKILL.md) | Refreshes the main résumé from the history | "Update my résumé with my latest work." |
| [`resume-tailor`](.claude/skills/resume-tailor/SKILL.md) | Makes a separate résumé for one job posting | "Tailor my résumé to this job description: …" |
| [`resume-audit`](.claude/skills/resume-audit/SKILL.md) | Fact-checks and critiques the résumé | "Audit my résumé." |
| [`career-gap-analysis`](.claude/skills/career-gap-analysis/SKILL.md) | Compares what you have against what you want | "What am I missing for senior research engineer roles?" |
| [`resume-build`](.claude/skills/resume-build/SKILL.md) | Compiles and checks the PDF | "Compile my résumé and check it." |

Tailored résumés go into `applications/<company-role>/`, which Git ignores by default.

## Which agents work

| Agent | Picks up the instructions | Picks up the skills |
|---|---|---|
| Claude Code | yes (`CLAUDE.md` imports `AGENTS.md`) | yes (`.claude/skills/`) |
| Codex | yes (`AGENTS.md`) | yes (`.agents/skills/`, a symlink to `.claude/skills/`) |
| Cursor | yes (`AGENTS.md`) | yes (`.claude/skills/`) |
| Anything else | tell it to read `AGENTS.md` | point it at a `SKILL.md` |

Sources and the Windows symlink note are in [docs/agent-compatibility.md](docs/agent-compatibility.md).

## What's in here

```text
career-resume-template/
├── career-history.md      your full work history (starts as a blank template)
├── profile.md             goals and résumé preferences
├── resume.tex             the résumé (placeholder content)
├── AGENTS.md              rules for the AI agents
├── CLAUDE.md              points Claude Code at AGENTS.md
├── .claude/skills/        the six optional skills
├── .agents/skills         symlink so Codex finds the skills
├── .vscode/               live PDF preview settings
├── applications/          tailored résumés (git-ignored)
├── examples/              the fake Jordan Rivera data
├── docs/                  setup, guides, privacy notes
└── assets/                the images in this README
```

## A note on privacy

- Keep your real copy **private**.
- Even in a private repo, don't put employer secrets in here: proprietary code, client
  names, internal numbers you're not allowed to share. Describe your work the way you would in
  an interview.
- The AI agent you use may send file contents to its provider, depending on the tool and settings.
- Git keeps everything you've ever committed. Adding a file to `.gitignore` won't remove it
  from history.

More in [docs/privacy.md](docs/privacy.md).

## Maybe later

Ideas I might add (none of these exist yet): interview story prep, performance review
write-ups, promotion packets, and a portfolio page generated from the history.

## License

[MIT](LICENSE). Feel free to fork it. See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to send
something back.
