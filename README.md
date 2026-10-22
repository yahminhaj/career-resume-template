<p align="center">
  <img src="assets/banner.svg" alt="Career Resume Template: Your career, as context. A persistent, Markdown-first knowledge base of your professional experience that AI agents read, update, and turn into résumés." width="100%">
</p>

<p align="center">
  <strong>Stop rebuilding your résumé from scratch.</strong><br>
  Maintain a living career knowledge base that AI agents can use throughout your professional life.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-4F46E5" alt="License: MIT"></a>
  <a href="docs/agent-compatibility.md"><img src="https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Codex%20%7C%20Cursor-0D9488" alt="Works with Claude Code, Codex, and Cursor"></a>
  <img src="https://img.shields.io/badge/stack-Markdown%20%2B%20LaTeX-475569" alt="Markdown and LaTeX only">
  <img src="https://img.shields.io/badge/API%20keys-none%20required-475569" alt="No API keys required">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#agent-skills">Skills</a> ·
  <a href="docs/getting-started.md">Docs</a> ·
  <a href="#privacy">Privacy</a>
</p>

---

## The problem

- **Résumés are intentionally incomplete.** One page holds a fraction of what you've done.
  The rest isn't recorded anywhere.
- **You forget.** The baseline numbers, the hard trade-offs, and who did which part are gone
  a year later.
- **AI assistants start from zero.** Every new chat means re-explaining your background
  before it can help with a résumé, an application, or interview prep.
- **Tailoring is repetitive.** Each application means another round of copy, paste, and rewrite.
- **Generic AI output invents things.** Without your real record, assistants fill gaps with
  plausible-sounding claims you can't back up.

## The solution

Career Resume Template is a GitHub template that gives you a **persistent, structured, human-readable
record of your professional experience**, along with instructions that let any AI coding
agent work from it safely.

- **`career-history.md`** is the canonical record: every accomplishment, with stable IDs,
  evidence, attribution, and tags that mark verified, estimated, ongoing, and confidential information.
- **`profile.md`** holds your goals and presentation preferences, separate from the facts.
- **`AGENTS.md`** tells agents how to use both: never invent, never leak, always verify.
- **`resume.tex`** is a curated, compiled view of the history, not the source of truth.

<p align="center">
  <img src="assets/architecture.svg" alt="Architecture: facts flow from the career knowledge base (career-history.md and profile.md) to AI agents guided by AGENTS.md (Claude Code, Codex, Cursor, others), which use optional skills (capture, update, tailor, audit, analyze, build) to generate a master résumé, tailored résumés, gap analyses, and interview prep context. New accomplishments are written back to career-history.md." width="100%">
</p>

No backend, database, app, or account. It's just files in a Git repository you control.

## How it works

<p align="center">
  <img src="assets/workflow.svg" alt="A continuous eight-step loop: accomplish something, describe it to an agent, update career-history.md, select what's relevant, generate the résumé, audit and validate, apply for opportunities, keep growing. Every cycle adds to career-history.md." width="100%">
</p>

**A fictional example.** You tell your agent:

> "Finally got the eval harness merged. Until now release reviews only looked at overall AUROC.
> Mine slices triage predictions across 14 patient groups, and it caught a recall gap on one
> intake channel before release. The team fixed it with more data. I built the harness myself."

The agent records it in `career-history.md` with everything a résumé can't hold:

```markdown
#### QH-02: Subgroup evaluation harness for the triage model
- **Status:** completed (2024-02) · `[reported]`
- **Context:** Release reviews compared overall AUROC only.
- **Outcomes:** Found a recall gap for one intake channel; the team closed it before release.
- **Metrics:** 14 subgroups `[reported]`. Gap size not recorded (patient data, `[confidential]`).
- **Attribution:** Harness built individually; the fix was a team effort.
```

It also asks two follow-ups: is there a release review it can cite (to mark the entry
`[verified]`), and is the work approved to describe publicly? Once you confirm, the entry
becomes one honest résumé bullet:

```latex
\item Designed an offline evaluation harness covering \textbf{14 patient subgroups};
      it surfaced a recall gap the team closed before the 2024 release.
```

The confidential number stays out, the team gets credit for the fix, and the full story is
still there for your next interview.

## Quick start

1. **Create a private copy.** On GitHub, click **Use this template** → **Create a new
   repository** → choose **Private**. Or use the CLI:
   `gh repo create my-career --private --template yahminhaj/career-resume-template --clone`
2. **Clone it** (if you used the website): `git clone <your-private-repo-url>`
3. **Open it in an AI coding agent**: Claude Code, Codex, Cursor, or another agent.
4. **Populate** `career-history.md` and `profile.md`. Let the agent interview you (prompt below).
5. **Use the included `resume.tex`**, or [import your existing résumé](docs/getting-started.md#4-bring-in-your-existing-résumé) (Overleaf works).
6. **Ask the agent** to update and compile your résumé.

Paste this as your first message:

```text
I'm setting up Career Resume Template. Read AGENTS.md, then interview me one role at a time to fill in
career-history.md: dates, scope, accomplishments, metrics and where they come from, and what's
confidential. Then ask about my preferences for profile.md. If I have an existing résumé in
resume.tex, use it as a starting point and mark those facts as [reported]. Don't change resume.tex yet.
```

Compiling locally needs a LaTeX engine (TeX Live, MacTeX, MiKTeX, or Tectonic). Without
one, you can compile on Overleaf. See [Getting started](docs/getting-started.md).

## Live editing

<p align="center">
  <img src="assets/workspace-preview.svg" alt="Illustration (not a product screenshot) of a three-panel editor: career-history.md with a newly added accomplishment on the left, the compiled résumé PDF in the center, and an AI agent conversation on the right showing it reading context, editing, compiling, and verifying one page." width="100%">
</p>

_Illustration of the intended setup. Career Resume Template is not an IDE or app; it's a
configuration for tools you already use._

Open the repository in **VS Code** or **Cursor** and install the recommended
**LaTeX Workshop** extension. The included [`.vscode/settings.json`](.vscode/settings.json)
rebuilds the PDF whenever a `.tex` file changes, including when an agent edits it, so you can
keep the source, the live PDF, and the agent side by side. This needs a local LaTeX engine;
setup for macOS, Windows, and Linux is in [Getting started](docs/getting-started.md#3-set-up-the-live-preview).

## Example résumé

<p align="center">
  <a href="examples/resume.example.pdf"><img src="assets/resume-preview.png" alt="First page of the example résumé compiled from resume.tex for a fictional machine learning engineer named Jordan Rivera: single-column layout with Summary, Experience, Projects, Education, and Skills sections." width="640"></a>
</p>

This is the actual output of [`resume.tex`](resume.tex), compiled with Tectonic and rendered
from [`examples/resume.example.pdf`](examples/resume.example.pdf). Every detail is fictional.

The design is single-column with standard headings, real selectable text, and dates inline
for predictable text-extraction order. It uses only standard packages and is written to compile
with pdfLaTeX, XeLaTeX, LuaLaTeX, or Tectonic, locally or on Overleaf. The included PDF was
built and checked with Tectonic. Compare it with the much richer
[example career history](examples/career-history.example.md) it was drawn from.

## Agent Skills

[Agent Skills](https://agentskills.io) are reusable instruction files (`SKILL.md`) that
compatible agents load automatically when a request matches. Career Resume Template ships six of them in
[`.claude/skills/`](.claude/skills). **They're optional:** every workflow is also described
in `AGENTS.md`, so a plain-language request works with any agent. Skills just make results more
thorough and consistent.

| Skill | What it does | Try saying |
|---|---|---|
| [`career-update`](.claude/skills/career-update/SKILL.md) | Turns raw notes into structured, deduplicated history entries | "Update my career history with what I did this week: …" |
| [`resume-update`](.claude/skills/resume-update/SKILL.md) | Refreshes the master résumé from the history; keeps format and length | "Update my résumé with my latest accomplishments." |
| [`resume-tailor`](.claude/skills/resume-tailor/SKILL.md) | Builds a separate, targeted résumé and notes for one job | "Tailor my résumé to this ML Engineer job description: …" |
| [`resume-audit`](.claude/skills/resume-audit/SKILL.md) | Fact-checks and critiques a résumé, graded by severity | "Audit my résumé." |
| [`career-gap-analysis`](.claude/skills/career-gap-analysis/SKILL.md) | Separates underrepresented skills from real gaps; suggests next steps | "What am I missing for senior research engineering roles?" |
| [`resume-build`](.claude/skills/resume-build/SKILL.md) | Compiles and validates the PDF and reports what was checked | "Compile my résumé and check it." |

More in [docs/skills.md](docs/skills.md).

## Agent compatibility

| Agent | Repository instructions | Skills | Invocation |
|---|---|---|---|
| **Claude Code** | Native (`CLAUDE.md` imports `AGENTS.md`) | Native (`.claude/skills/`) | Natural language or `/resume-tailor` |
| **Codex** | Native (`AGENTS.md`) | Native (`.agents/skills/` → symlink) | Natural language or `$resume-tailor` |
| **Cursor** | Native (`AGENTS.md`) | Native (`.claude/skills/`, `.agents/skills/`) | Natural language or `/resume-tailor` |
| **Other agents** | Explicit: "Read AGENTS.md" | Manual: point the agent at a `SKILL.md` | Natural language |

"Native" means the tool's official documentation describes automatic discovery of these
paths. Details, sources, and the Windows symlink caveat are in
[docs/agent-compatibility.md](docs/agent-compatibility.md).

## Repository structure

```text
career-resume-template/
├── career-history.md      ← canonical record of your experience (template)
├── profile.md             ← goals and presentation preferences (template)
├── resume.tex             ← master résumé (fictional placeholder content)
├── AGENTS.md              ← instructions for every AI agent
├── CLAUDE.md              ← imports AGENTS.md for Claude Code
├── .claude/skills/        ← six optional Agent Skills
├── .agents/skills         ← symlink to .claude/skills (Codex, Cursor)
├── .vscode/               ← LaTeX Workshop live-preview settings
├── applications/          ← tailored résumés, one folder per job (git-ignored)
├── examples/              ← fictional history, profile, job description, PDF
├── docs/                  ← setup, guides, compatibility, privacy
└── assets/                ← README visuals
```

| Start here | Then |
|---|---|
| [Getting started](docs/getting-started.md): setup, Overleaf import, live preview, troubleshooting | [Career history guide](docs/career-history-guide.md): writing useful records |
| [Privacy](docs/privacy.md): what not to store, and how Git history works | [Skills](docs/skills.md) and [Agent compatibility](docs/agent-compatibility.md) |

## Privacy

- **Keep your real career history in a private repository.** The public template contains only
  fictional examples.
- **Private isn't the same as permitted.** A private repository doesn't authorize you to store
  employer-confidential information. Leave out employer secrets, proprietary code, restricted
  metrics, credentials, client or patient data, and confidential evidence. Describe your work the
  way you could in an interview.
- **Your agent may send file contents to its provider.** Career Resume Template has no servers, but the AI
  agent you use may process context remotely, depending on the tool and its settings.
  Check its data policies, and your employer's.
- **Git remembers.** `.gitignore` doesn't remove anything already committed. Removing a
  committed secret requires rewriting history.

Read [docs/privacy.md](docs/privacy.md) before adding real data.

## Philosophy

Your **career history is maintained continuously**: small, honest updates while the details
are fresh. Your **résumé is generated and curated** for a particular moment and opportunity,
then regenerated when that changes. Keeping the two separate means nothing is lost when a
résumé gets cut to one page, and every claim on it can be traced back to a record you wrote.

The system stays deliberately boring: Markdown, LaTeX, and Git. No framework, service, or API key.

## Roadmap

These are **ideas for future workflows, not features that exist today**:

- [ ] Behavioral interview preparation (STAR stories from history entries)
- [ ] Performance review self-assessments
- [ ] Promotion packets
- [ ] Portfolio or personal-site generation
- [ ] Professional development plans
- [ ] Additional agent workflows and verified compatibility for more agents

## Contributing

Contributions are welcome: résumé templates for other industries, skill improvements,
documentation fixes, and agent compatibility updates (especially with links to official docs).
See [CONTRIBUTING.md](CONTRIBUTING.md). Never include real personal data in a contribution.

## License

[MIT](LICENSE) for the original content of this repository. LaTeX packages and fonts used by
`resume.tex` (such as Roboto) are installed separately and keep their own licenses.
