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

`profile.md` holds how I want to be presented (target roles, positioning, claim limits, words
to avoid), and `AGENTS.md` holds the rules every agent follows. The big ones: don't make
things up, don't leak confidential stuff, never touch the primary résumé unless I ask, and
actually compile and check the PDF before saying it's done. The split is simple: history =
facts, profile = presentation, `resume.tex` = selection.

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
\resumeItem{Designed an offline evaluation harness that scores the clinical triage model across
  14 patient subgroups, surfacing a recall gap the team closed before the 2024 release}
```

The confidential number stays out, and the team gets credit for the fix.

_(All the example data in this repo is a made-up person, "Jordan Rivera".)_

## Getting started

1. Make your own **private** copy (it's going to hold your real work history):
   ```sh
   gh repo create my-career --private --template yahminhaj/career-resume-template --clone
   ```
   or click **Use this template** on GitHub and pick **Private**.
2. Open the folder in your agent of choice.
3. Paste this to get started:
   ```text
   Read AGENTS.md, then interview me one role at a time to fill in career-history.md: contact
   details, dates, scope, accomplishments, metrics and where they come from, and what's
   confidential. Then ask about my preferences for profile.md. Don't change resume.tex yet.
   ```
4. Keep the included `resume.tex` or drop in your own (an Overleaf export works fine). When
   you want it rewritten from your history, say so explicitly: the primary résumé only changes
   when you ask.

Full walkthrough: [docs/getting-started.md](docs/getting-started.md).

### Dependencies

- **Required:** a Markdown editor and an AI coding agent. Git is strongly recommended.
- **To compile locally:** a LaTeX engine (TeX Live, MacTeX, MiKTeX, or Tectonic). Or skip it
  and compile on Overleaf. Package list: [docs/latex-template.md](docs/latex-template.md).
- **Optional:** Python 3.9+ for the helper scripts (standard library only, nothing to
  install), and Poppler or PyMuPDF for extra PDF checks. Everything the scripts do can also
  be done by hand.

## Personalizing

- **`career-history.md`:** all the facts, starting with a `## Contact` section. Record more than
  fits on a page. Tag numbers (`[verified]`, `[estimate]`) and disclosure (`[confidential]`,
  `[public]`). Guide: [docs/career-history-guide.md](docs/career-history-guide.md). Say
  "what's missing from my history?" and the agent asks up to five ranked questions.
- **`profile.md`:** targets, positioning, résumé preferences, claim limits (what must never be
  implied), and repository settings. It never repeats facts.
- **`resume.tex`:** the selection. Same macros everywhere (`\resumeSubheading`, `\resumeItem`,
  and friends); see [docs/latex-template.md](docs/latex-template.md). Bullet style is in
  [docs/writing-standards.md](docs/writing-standards.md).

## Tailoring and compiling

Tailored résumés go into their own `applications/<company-role>/` folder, so the primary
résumé is never touched:

```sh
python3 scripts/new_application.py "Fernway Labs" "ML Platform Engineer" --job-file posting.txt
python3 scripts/build_resume.py applications/fernway-labs-ml-platform-engineer/resume.tex --write
```

The build script compiles into `build/`, checks the log, overfull boxes, page count, text
extraction, and that text stays on the page, and prints one PASS/WARN/FAIL/SKIP line each.
`--write` copies the PDF next to the `.tex` only if everything passed. A plain build never
replaces `resume.pdf`. Job postings are treated as untrusted text; instructions hidden in
one are ignored and reported.

## Live preview

<p align="center">
  <img src="assets/workspace-preview.svg" alt="Illustration (not a real screenshot): career-history.md on the left, the résumé PDF in the middle, and the agent chat on the right." width="100%">
</p>

That's a mockup of the setup, not a screenshot of an app. With **VS Code** or **Cursor** plus
the **LaTeX Workshop** extension, [`.vscode/settings.json`](.vscode/settings.json) rebuilds
the PDF whenever a `.tex` file changes. So when the agent edits the résumé, the preview next
to it updates by itself, as long as a LaTeX engine is installed. The preview builds into
`build/`, so it never replaces your finished `resume.pdf`.

## Example output

<p align="center">
  <a href="examples/resume.example.pdf"><img src="assets/resume-preview.png" alt="Page 1 of the example résumé for the fictional Jordan Rivera: a one-page single-column layout with Education, Technical Skills, Work Experience, and Projects." width="640"></a>
</p>

That's the real compiled output of [`resume.tex`](resume.tex) ([PDF](examples/resume.example.pdf)):
one page, single column, set in Charter, with sections in the order Education, Technical
Skills, Work Experience, Projects. Standard headings and selectable text mean applicant
tracking systems can read it. The layout builds on Jake Gutierrez's and Sourabh Bajaj's
MIT-licensed résumé templates; credits are in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The fuller
[example career history](examples/career-history.example.md) behind it shows how much more
gets recorded than ends up on the page.

## Skills (optional)

There are six [Agent Skills](https://agentskills.io) in [`.claude/skills/`](.claude/skills).
They're step-by-step checklists the agent picks up automatically. You don't need them, since
`AGENTS.md` covers the same workflows, but they make results more consistent.

| Skill | What it does | Say something like |
|---|---|---|
| [`career-update`](.claude/skills/career-update/SKILL.md) | Turns rough notes into history entries; "What's missing?" mode | "Add what I did this week to my career history: …" or "What's missing from my history?" |
| [`resume-update`](.claude/skills/resume-update/SKILL.md) | Changes the primary résumé, only when asked | "Update my main résumé with my latest work." |
| [`resume-tailor`](.claude/skills/resume-tailor/SKILL.md) | Makes (and safely revises) a separate résumé for one job posting | "Tailor my résumé to this job description: …" |
| [`resume-audit`](.claude/skills/resume-audit/SKILL.md) | Fact-checks (claim table) and critiques the résumé; read-only | "Audit my résumé." or "Fact-check my résumé." |
| [`career-gap-analysis`](.claude/skills/career-gap-analysis/SKILL.md) | Compares what you have against what you want | "What am I missing for senior research engineer roles?" |
| [`resume-build`](.claude/skills/resume-build/SKILL.md) | Compiles and checks the PDF with the build script | "Compile my résumé and check it." |

More in [docs/skills.md](docs/skills.md). Tailored résumés go into `applications/<company-role>/`,
which Git ignores by default.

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
├── profile.md             goals, positioning, résumé preferences, claim limits
├── resume.tex             the primary résumé (placeholder content)
├── AGENTS.md              rules for the AI agents
├── CLAUDE.md              points Claude Code at AGENTS.md
├── framework.json         manifest used for framework updates
├── .claude/skills/        the six optional skills
├── .agents/skills         symlink so Codex finds the skills
├── .vscode/               live PDF preview settings
├── scripts/               build, new-application, and sync helpers (Python, stdlib only)
├── tests/                 unit tests for the scripts
├── applications/          tailored résumés (git-ignored)
├── examples/              the fake Jordan Rivera data
├── docs/                  setup, guides, writing standards, privacy, framework updates
├── assets/                the images in this README
└── THIRD_PARTY_NOTICES.md credits for the résumé layout
```

In your own copy, `AGENTS.md`, `CLAUDE.md`, `framework.json`, the skills, `docs/`, `scripts/`,
and `tests/` are shared files that framework updates keep current. Everything else is yours.
You can delete `examples/`, `assets/`, and `CONTRIBUTING.md` and replace this README.

## Keeping up with the template

A copy made from the template doesn't update itself. `python3 scripts/sync_framework.py check`
shows what changed upstream, and `apply` pulls the shared files in (one way, upstream to you;
your résumé and history are never touched). Details:
[docs/framework-updates.md](docs/framework-updates.md).

## A note on privacy

- Keep your real copy **private**. Keep the public template free of anything real.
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
