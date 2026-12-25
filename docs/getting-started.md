# Getting started

This guide covers setup, importing an existing résumé, live preview, and compilation
troubleshooting. For an overview of the project, see the
[README](https://github.com/yahminhaj/career-resume-template#readme).

- [1. Create your private copy](#1-create-your-private-copy)
- [2. Install a LaTeX engine (optional but recommended)](#2-install-a-latex-engine)
- [3. Set up the live preview (VS Code or Cursor)](#3-set-up-the-live-preview)
- [4. Bring in your existing résumé](#4-bring-in-your-existing-résumé)
- [5. Your first agent session](#5-your-first-agent-session)
- [6. Build and troubleshoot](#6-build-and-troubleshoot)
- [7. Getting framework updates](#7-getting-framework-updates)
- [8. Add the job search (optional)](#8-add-the-job-search-optional)

---

## 1. Create your private copy

Your real career history belongs in a **private** repository. Read [privacy.md](privacy.md)
first. A private repository is not a place for employer secrets either.

**On GitHub (web):** open the template repository → **Use this template** → **Create a new
repository** → set visibility to **Private** → **Create repository**.

**With the GitHub CLI:**

```sh
gh repo create my-career --private --template yahminhaj/career-resume-template --clone
cd my-career
```

**Without GitHub:** download or clone the template, delete its `.git` folder, then run
`git init` to start your own local-only history.

## 2. Install a LaTeX engine

You can skip this and compile on [Overleaf](https://www.overleaf.com) instead. A local
engine lets the agent compile and check your résumé after every edit.

| OS | Option | Notes |
|---|---|---|
| macOS | [MacTeX](https://tug.org/mactex/) (~5 GB) or `brew install --cask basictex` (smaller) | BasicTeX needs extra packages; see [latex-template.md](latex-template.md) |
| Windows | [MiKTeX](https://miktex.org/) or [TeX Live](https://tug.org/texlive/) | MiKTeX installs missing packages on first use. latexmk needs Perl (e.g. Strawberry Perl). |
| Linux | `sudo apt install texlive-latex-extra texlive-fonts-extra latexmk` (Debian/Ubuntu) or your distribution's TeX Live packages | |
| Any | [Tectonic](https://tectonic-typesetting.github.io/) (`brew install tectonic`, `cargo install tectonic`, or a release binary) | Single binary; downloads packages automatically on first build |

Check what you have:

```sh
command -v latexmk pdflatex xelatex tectonic
```

The build script also finds TinyTeX, MacTeX, and TeX Live in their usual folders when they aren't
on `PATH`, so `python3 scripts/build_resume.py resume.tex` is the surer test.

The required packages, supported engines, and known harmless log messages are listed in
[latex-template.md](latex-template.md); don't install from memory.

Optional: Python 3.9+ runs the helper scripts (standard library only), and PDF tools such as
[Poppler](https://poppler.freedesktop.org/) (`brew install poppler`, `apt install poppler-utils`)
or PyMuPDF add text-extraction and rendering checks. The build script skips checks it has no
tool for and says so.

## 3. Set up the live preview

The repository includes [`.vscode/settings.json`](../.vscode/settings.json) and
[`.vscode/extensions.json`](../.vscode/extensions.json) for **VS Code** and **Cursor**
(Cursor reads the same `.vscode` configuration).

1. Open the repository folder.
2. Install the recommended extension when prompted: **LaTeX Workshop** (`James-Yu.latex-workshop`).
3. Open `resume.tex` and run **LaTeX Workshop: View LaTeX PDF file** (the preview icon at the
   top right, or <kbd>Ctrl</kbd>/<kbd>Cmd</kbd>+<kbd>Alt</kbd>+<kbd>V</kbd>). The PDF opens in a tab beside the source.
4. Open your AI agent (the Cursor agent panel, Claude Code in the integrated terminal, or the
   Codex extension or CLI).

The settings rebuild on every file change (`"latex-workshop.latex.autoBuild.run": "onFileChange"`),
so the preview refreshes when **you or the agent** edit `resume.tex`. The first recipe,
`latexmk (pdfLaTeX)`, is the default. If you only have Tectonic, or your résumé uses
`fontspec`, move the `Tectonic` or `XeLaTeX` recipe to the top of
`latex-workshop.latex.recipes`, or pick it from the TeX sidebar.

**Per-OS notes**

- **macOS:** after installing MacTeX or BasicTeX, restart the editor so it picks up `/Library/TeX/texbin` on `PATH`.
- **Windows:** make sure `latexmk` runs in a new terminal. MiKTeX may prompt to install
  packages during the first build; allow it, or enable automatic installs in the MiKTeX Console.
- **Linux:** if `latexmk` is missing, install the `latexmk` package separately.

Auto-build only works if the engine named in the recipe is installed and on `PATH`. If the
preview never appears, open **View → Output → LaTeX Workshop** to see the error.

## 4. Bring in your existing résumé

You don't have to use this template's design.

**From Overleaf (any plan):** in your Overleaf project, open **Menu → Download → Source** to
get a `.zip`. Unzip it, then copy your main `.tex` file over `resume.tex`, plus any `.cls`,
`.sty`, font, or image files it uses. Keep the file names it references. If your main file has
another name, either rename it to `resume.tex` or tell the agent which file is your résumé.

**From another LaTeX source:** same as above: copy it in as `resume.tex` with its dependencies.

**From Word, Google Docs, or PDF:** keep the original somewhere outside the repository, paste
its text to the agent, and ask it to recreate the content in the template's `resume.tex` and
seed `career-history.md` from it.

**Then ask your agent:**

> Read my résumé in resume.tex and use it to seed career-history.md. Mark everything as
> [reported], give each accomplishment an ID, and list what you need me to clarify. Don't change resume.tex.

### Optional: sync with Overleaf via Git

Overleaf's **Git integration** and **GitHub synchronization** are premium features on Overleaf
Cloud (not available on the free plan). With either one you can keep editing in Overleaf
and pull changes into this repository, or the reverse. See Overleaf's documentation on
[Git integration and GitHub synchronization](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization).

A typical setup using the Overleaf Git remote:

```sh
git remote add overleaf <your Overleaf project's Git URL>
git pull overleaf master --allow-unrelated-histories   # first time only; resolve conflicts
git push overleaf HEAD:master                           # send your local changes to Overleaf
```

Overleaf projects contain only the LaTeX files, so consider syncing only the résumé (for example,
via a separate Overleaf project that holds just `resume.tex`) rather than your whole career history.
On the free plan, use manual download and upload instead.

## 5. Your first agent session

Open the repository in your agent and paste:

> I'm setting up Career Resume Template. Read AGENTS.md, then interview me one role at a time to fill in
> career-history.md: contact details, dates, scope, accomplishments, metrics and where they come
> from, and what's confidential. Then ask about my preferences for profile.md. Don't edit resume.tex yet.

After that, typical requests are:

- "Add this week's work to my career history: …"
- "What's missing from my career history?"
- "Update my main résumé with my latest accomplishments, keep it to one page, and check it."
- "Tailor my résumé to this job description: …"
- "Write a cover letter for this job description: …"
- "Audit my résumé."

See [skills.md](skills.md) for what each workflow does.

## 6. Build and troubleshoot

```sh
python3 scripts/build_resume.py resume.tex
```

This compiles into `build/` and checks the log, page count, and text extraction. It never
replaces `resume.pdf`; add `--write` to copy a passing PDF next to the source. The editor
preview also builds into `build/`. After you edit `resume.tex` yourself, run the script with
`--write` so the PDF you send matches the source; a plain run warns when they differ. Git ignores
`resume.pdf` until you uncomment the `# !/resume.pdf` line in `.gitignore`.

| Problem | What to try |
|---|---|
| `command not found: latexmk` | Install a TeX distribution (step 2), or let the build script use Tectonic |
| `! LaTeX Error: File 'x.sty' not found` | Install the missing package (`tlmgr install x`, or your distribution's extra packages); the list is in [latex-template.md](latex-template.md) |
| `fontspec` errors with pdflatex | Your résumé needs XeLaTeX or LuaLaTeX; pick the XeLaTeX recipe |
| Résumé spills onto a second page | Ask the agent to tighten bullets first; adjust margins in the `geometry` line only slightly |
| Preview doesn't refresh | Check that `autoBuild.run` is `onFileChange` and look at the LaTeX Workshop output panel |
| Overleaf shows different line breaks | Overleaf may use a different TeX Live version or engine; set the compiler in Overleaf's **Menu** to match your local engine |
| Odd log messages that don't stop the build | Check the known-harmless list in [latex-template.md](latex-template.md) |

Agents should report build failures with the actual log lines (see `resume-build` in
[skills.md](skills.md)). If an agent says the résumé "compiled successfully" without showing
the command and output, ask it to run the build again.

## 7. Getting framework updates

Your copy doesn't update itself. To see what changed upstream and pull in shared files
(skills, docs, scripts, tests, `AGENTS.md`), follow [framework-updates.md](framework-updates.md),
including the first sync for a copy made before `framework.json` existed. Your history,
profile, and résumé are never touched.

## 8. Add the job search (optional)

To have the agent find jobs, fill in applications and track them, follow steps 5 to 8 of
[agent-setup.md](agent-setup.md), or ask your agent to. It needs Claude Code, Chrome and Node.js. What it
does and where its limits are: [job-search.md](job-search.md).
