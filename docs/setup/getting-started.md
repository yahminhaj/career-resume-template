# Getting started (by hand)

Manual setup for creating your private copy, installing LaTeX, enabling live preview, importing
an existing résumé, and troubleshooting builds. For a quick overview see the
[README](https://github.com/yahminhaj/career-resume-template#readme).

- [1. Create your private copy](#1-create-your-private-copy)
- [2. Install a LaTeX engine](#2-install-a-latex-engine)
- [3. Set up the live preview (VS Code or Cursor)](#3-set-up-the-live-preview)
- [4. Bring in your existing résumé](#4-bring-in-your-existing-résumé)
- [5. Your first agent session](#5-your-first-agent-session)
- [6. Build and troubleshoot](#6-build-and-troubleshoot)
- [7. Getting framework updates](#7-getting-framework-updates)
- [8. Add the job search (optional)](#8-add-the-job-search-optional)

---

## 1. Create your private copy

Your real career history belongs in a **private** repository. Read [privacy.md](privacy.md) first.

**GitHub web:** open the template repo → **Use this template** → **Create a new repository** →
set visibility to **Private**.

**GitHub CLI:**

```sh
gh repo create my-career --private --template yahminhaj/career-resume-template --clone
cd my-career
```

**Local only:** download or clone the template, delete `.git`, and run `git init`.

## 2. Install a LaTeX engine

You can skip local LaTeX and compile on [Overleaf](https://www.overleaf.com), or install one
locally so agents can compile and check your résumé after every edit:

| OS | Option | Notes |
|---|---|---|
| macOS | [MacTeX](https://tug.org/mactex/) (~5 GB) or `brew install --cask basictex` | BasicTeX needs extra packages; see [latex-template.md](../resume/latex-template.md) |
| Windows | [MiKTeX](https://miktex.org/) or [TeX Live](https://tug.org/texlive/) | MiKTeX installs packages on demand; `latexmk` needs Perl |
| Linux | `sudo apt install texlive-latex-extra texlive-fonts-extra latexmk` | Or your distro's TeX Live packages |
| Any | [Tectonic](https://tectonic-typesetting.github.io/) | Single binary; fetches packages automatically on first build |

Test your setup with `python3 scripts/build_resume.py resume.tex`. Optional PDF tools such as
[Poppler](https://poppler.freedesktop.org/) (`pdfinfo`, `pdftotext`, `pdftoppm`) or PyMuPDF enable
text-extraction and visual checks; missing tools are reported as `SKIP`.

## 3. Set up the live preview

The repo ships [`.vscode/settings.json`](../../.vscode/settings.json) and
[`.vscode/extensions.json`](../../.vscode/extensions.json) for **VS Code** and **Cursor**:

1. Open the repo folder and install the recommended **LaTeX Workshop** extension.
2. Open `resume.tex` and run **LaTeX Workshop: View LaTeX PDF file**
   (<kbd>Ctrl</kbd>/<kbd>Cmd</kbd>+<kbd>Alt</kbd>+<kbd>V</kbd>).
3. Preview rebuilds into `build/` automatically whenever you or an agent edits `resume.tex`.

If you use Tectonic or `fontspec`, move the `Tectonic` or `XeLaTeX` recipe to the top of
`latex-workshop.latex.recipes`. On macOS, restart the editor after installing MacTeX so it picks
up `/Library/TeX/texbin`.

## 4. Bring in your existing résumé

You don't have to adopt this template's design:

- **Overleaf / LaTeX:** download source and copy your main `.tex` over `resume.tex` along with any
  `.cls`/`.sty`/font files it needs.
- **Word / Google Docs / PDF:** paste the text to your agent and ask it to seed
  `career-history.md` and populate `resume.tex`.

Then ask your agent:

> Read `resume.tex` and use it to seed `career-history.md`. Mark everything `[reported]`, assign
> stable IDs, and list open questions. Do not change `resume.tex`.

## 5. Your first agent session

Paste into your agent:

> I'm setting up Career Resume Template. Read AGENTS.md, then interview me one role at a time to
> fill in career-history.md: contact details, dates, scope, accomplishments, metrics with
> baselines, and what's confidential. Then ask about profile.md. Don't edit resume.tex yet.

Typical follow-ups:

- "Add this week's work to my career history: …"
- "What's missing from my career history?"
- "Update my main résumé with my latest accomplishments and check it."
- "Tailor my résumé to this job description: …"
- "Write a cover letter for this job description: …"
- "Audit my résumé."

See [docs/skills/README.md](../skills/README.md) for all eight workflows.

## 6. Build and troubleshoot

```sh
python3 scripts/build_resume.py resume.tex          # check only; output in build/
python3 scripts/build_resume.py resume.tex --write  # copy passing PDF to resume.pdf
```

| Problem | What to try |
|---|---|
| `command not found: latexmk` | Install TeX Live / MacTeX, or use Tectonic |
| `! LaTeX Error: File 'x.sty' not found` | Install the package listed in [latex-template.md](../resume/latex-template.md) |
| `fontspec` error under pdfLaTeX | Switch to XeLaTeX or LuaLaTeX |
| Spills onto page 2 | Tighten bullets before touching margins or font size |
| Odd non-fatal log lines | Check known-harmless messages in [latex-template.md](../resume/latex-template.md) |

## 7. Getting framework updates

Pull shared updates (skills, docs, scripts, tests, `AGENTS.md`) without touching your personal
files: see [framework-updates.md](framework-updates.md).

## 8. Add the job search (optional)

Follow steps 5 to 8 of [agent-setup.md](agent-setup.md), or read
[docs/job-search/README.md](../job-search/README.md) to see how discovery, guarded form filling,
and tracking work.
