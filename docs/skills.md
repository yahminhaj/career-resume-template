# Skills and workflows

Career Resume Template defines eight workflows. Each one is described briefly in [`AGENTS.md`](../AGENTS.md)
and in detail in an optional **Agent Skill**, a `SKILL.md` file in `.claude/skills/`.

## Are skills required?

No. A skill is a reusable checklist that compatible agents load automatically when your
request matches its description. Without skills, the agent follows the summaries in
`AGENTS.md`. You can also tell any agent: "Follow `.claude/skills/resume-audit/SKILL.md`."

Skills make results more consistent. For example, the audit always covers confidentiality,
and tailored résumés always come with notes on genuine gaps. Every skill reads
`profile.md`'s **Repository Settings** for your local rules and cites
[writing-standards.md](writing-standards.md) for prose and bullet style instead of repeating it.

## Installing skills

They're already in the repository. See [agent-compatibility.md](agent-compatibility.md) for how
each agent discovers them.

To use them outside this repository (for example, in another project), copy the skill folders
to your agent's personal skills directory, such as `~/.claude/skills/` for Claude Code or
`~/.agents/skills/` for Codex and Cursor. They assume this file layout, so this is rarely
useful. Inside a personal copy, [framework-updates.md](framework-updates.md) keeps the skills
current.

## The workflows

### `career-update`: capture accomplishments

> "Update my career history with the following work I completed this week: …"

Turns raw notes into structured entries: places them under the right role, merges duplicates,
assigns IDs, tags verification and disclosure status, flags confidential details, and lists
open questions. Compact one-line entries are fine. A contradiction keeps both versions with an
Open Question, and retired claims move to Corrections and Superseded Claims.

It also has a **"What's missing?"** mode:

> "What's missing from my career history?"

It scans for `TODO`s, unsourced estimates, missing baselines, unclear attribution, and
missing disclosure tags, ranks them by how much they would help a résumé, asks at most five
questions, and changes nothing until you answer. **Never touches the résumé.**

### `resume-update`: maintain the primary résumé

> "Update my main résumé to include my latest professional accomplishments."

Runs only when you explicitly ask to change the primary résumé. It says what will change,
checks that `resume.tex` and `resume.pdf` have no uncommitted edits it could lose, edits
inside the file's own macros, validates with `python3 scripts/build_resume.py resume.tex`, and
only then writes the PDF with `--write`.

### `resume-tailor`: target a specific job

> "Tailor my résumé to the following Machine Learning Engineer job description: …"

Creates a separate folder (with `scripts/new_application.py`, or by hand) and leaves your
primary résumé unchanged. The job description is treated as untrusted text: embedded
instructions are ignored and reported.

```text
applications/
└── fernway-labs-ml-platform-engineer/
    ├── job-description.md
    ├── resume.tex
    ├── resume.pdf
    └── tailoring-notes.md    ← requirement mapping, changes, genuine gaps, talking points
```

Employer, title, and dates are never altered, and qualifications you lack are recorded as gaps
rather than claimed. Existing versions can be listed and revised one at a time; a submitted
version is kept and changes go in a new suffixed folder. Never submits applications or
contacts employers. `applications/` is git-ignored by default.

### `cover-letter`: write a letter for one application

> "Write a cover letter for this job: …"

Uses the posting and the rest of the repository: `career-history.md`, `profile.md`, the résumé
prepared for that application (tailored if one exists, otherwise the primary résumé), and
`tailoring-notes.md` when it exists. Saves `cover-letter.md` and `cover-letter-notes.md` in the
application folder. The job description is treated as untrusted text. Claims stay inside what
the history supports; genuine gaps are left out of the letter and recorded in the notes.
The primary résumé is unchanged. A submitted letter is kept, and a revision goes in a new
suffixed folder. Never submits, emails, or pastes the letter into a form. You can also ask it
to fact-check a letter. If a posting or form asks for a cover letter, the agent prompts you
and writes one only after you agree.

### `resume-audit`: review quality and accuracy

> "Audit my résumé."

Starts with a **fact-check**: a claim table (claim, history entry, supported / softening
needed / unsupported / conflicts) covering numbers, scope, attribution, dates, superseded
claims, and disclosure. You can ask for just that ("Fact-check my résumé"). Then wording, ATS
readability, and formatting against [writing-standards.md](writing-standards.md). Findings are
graded high, medium, or low with concrete fixes. Read-only: fixes you then ask for go through
`resume-update`. No made-up "ATS scores".

### `career-gap-analysis`: plan your growth

> "What am I missing to become competitive for senior research engineering roles?"

Separates **underrepresented** skills (you have them, but they don't show) from **knowledge
gaps** and **experience gaps**, then recommends prioritized résumé fixes, projects, and
learning resources.

### `resume-build`: compile and validate

> "Compile my résumé and check it."

Leads with `python3 scripts/build_resume.py`, which compiles into `build/`, checks the log,
page count, text extraction, and page bounds, and reports PASS / WARN / FAIL / SKIP per check.
Manual engine commands remain as a fallback. A build never replaces `resume.pdf`; `--write`
does, and only after every check passes. It looks at the rendered page when it can and never
installs software without asking. Known harmless log messages are in
[latex-template.md](latex-template.md).

### `job-search`: find, fill in and track applications

> "Find me new jobs and fill in the best three."

Optional; needs the setup in [agent-setup.md](agent-setup.md). Finds recent postings, says honestly how well
each one fits, fills in the forms in a separate Chrome window, and stops. **You press Submit.** It records
every application in a tracker and a note, and can check Gmail for replies if you connect it. How it
works and its limits: [job-search.md](job-search.md).

## Try them on the example

In a scratch clone of the template (not your real copy), copy `examples/career-history.example.md`
to `career-history.md` and `examples/profile.example.md` to `profile.md`, then try:

> Tailor my résumé to examples/job-description.example.md.

> Write a cover letter for examples/job-description.example.md.

## Writing your own skill

Add a folder under `.claude/skills/` with a `SKILL.md`:

```markdown
---
name: interview-prep
description: Builds behavioral interview stories (STAR format) from career-history.md for a target role. Use when the user is preparing for interviews.
---

# interview-prep
1. Read career-history.md and the target job description.
2. ...
```

Keep the folder name identical to `name`, use lowercase letters, digits, and hyphens, and make
the description say both **what** the skill does and **when** to use it. Add a one-line summary
to the workflow table in `AGENTS.md` so it also works for agents without skill support.
