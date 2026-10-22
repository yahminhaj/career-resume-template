# Skills and workflows

Career Resume Template defines six workflows. Each one is described briefly in [`AGENTS.md`](../AGENTS.md)
and in detail in an optional **Agent Skill**, a `SKILL.md` file in `.claude/skills/`.

## Are skills required?

No. A skill is a reusable checklist that compatible agents load automatically when your
request matches its description. Without skills, the agent follows the summaries in
`AGENTS.md`. You can also tell any agent: "Follow `.claude/skills/resume-audit/SKILL.md`."

Skills make results more consistent. For example, the audit always covers confidentiality,
and tailored résumés always come with notes on genuine gaps.

## Installing skills

They're already in the repository. See [agent-compatibility.md](agent-compatibility.md) for how
each agent discovers them.

To use them outside this repository (for example, in another project), copy the skill folders
to your agent's personal skills directory, such as `~/.claude/skills/` for Claude Code or
`~/.agents/skills/` for Codex and Cursor. They assume a Career Resume Template file layout, so this is
rarely useful.

## The workflows

### `career-update`: capture accomplishments

> "Update my career history with the following work I completed this week: …"

Turns raw notes into structured entries: places them under the right role, merges duplicates,
assigns IDs, tags verification and disclosure status, flags confidential details, and lists
open questions. **Doesn't touch the résumé.**

### `resume-update`: maintain the master résumé

> "Update my résumé to include my latest professional accomplishments."

Selects the strongest relevant entries, writes concise bullets, keeps your formatting and
page length, compiles, and verifies.

### `resume-tailor`: target a specific job

> "Tailor my résumé to the following Machine Learning Engineer job description: …"

Creates a separate folder and leaves your master résumé unchanged:

```text
applications/
└── fernway-ml-platform-engineer/
    ├── job-description.md
    ├── resume.tex
    ├── resume.pdf
    └── tailoring-notes.md    ← requirement mapping, changes, genuine gaps, talking points
```

Never submits applications or contacts employers. `applications/` is git-ignored by default.

### `resume-audit`: review quality and accuracy

> "Audit my résumé."

Checks every claim against your history, plus wording, consistency, length, ATS readability,
and confidentiality. Findings are graded high, medium, or low with concrete fixes. Read-only
unless you ask for changes. No made-up "ATS scores".

### `career-gap-analysis`: plan your growth

> "What am I missing to become competitive for senior research engineering roles?"

Separates **underrepresented** skills (you have them, but they don't show) from **knowledge
gaps** and **experience gaps**, then recommends prioritized résumé fixes, projects, and
learning resources.

### `resume-build`: compile and validate

> "Compile my résumé and check it."

Uses whichever LaTeX engine is installed, reads the log, checks page count and text
extraction, and reports exactly what was validated. It never installs software without asking.

## Try them on the example

Copy the example into place in a scratch clone (not your real copy), then experiment:

```sh
cp examples/career-history.example.md career-history.md
cp examples/profile.example.md profile.md
```

> Tailor my résumé to examples/job-description.example.md.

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
