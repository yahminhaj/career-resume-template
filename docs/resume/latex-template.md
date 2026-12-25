# LaTeX template

`resume.tex` is a single-column, one-page résumé in Charter with small-caps section headings,
rules, and right-aligned dates. It uses real text only, so ATS parsers and copy/paste read it in
order. Its commands descend from two MIT-licensed templates; see
[THIRD_PARTY_NOTICES.md](https://github.com/yahminhaj/career-resume-template/blob/main/THIRD_PARTY_NOTICES.md).
The fictional example is rendered in
[examples/resume.example.pdf](https://github.com/yahminhaj/career-resume-template/blob/main/examples/resume.example.pdf)
and
[assets/resume-preview.png](https://github.com/yahminhaj/career-resume-template/blob/main/assets/resume-preview.png).

Edit content inside the existing commands. Escape `% & $ # _ { } ~ ^ \` in text.

## Commands

| Command | Use |
|---|---|
| `\resumeSubheading{Organization}{Location}{Title}{Dates}` | Employer + title line (for education: `{School}{Dates}{Degree}{Location}`) |
| `\resumeSubRole{Title}{Dates}` | Additional role at the same organization (promotion, team move) |
| `\resumeProjectHeading{\textbf{Name} $\|$ \emph{Stack}}{Dates}` | Project, certification, or publication line |
| `\resumeItem{text}` | One accomplishment bullet (no trailing period) |
| `\resumeSubHeadingListStart` / `\resumeSubHeadingListEnd` | Wrap heading blocks |
| `\resumeItemListStart` / `\resumeItemListEnd` | Wrap bullets under a heading |

```latex
\resumeSubHeadingListStart
  \resumeSubheading{Organization}{Location}{Title}{Mon YYYY -- Present}
  \resumeItemListStart
    \resumeItem{Built X, cutting Y from A to B}
  \resumeItemListEnd
\resumeSubHeadingListEnd
```

## Sections

Each `\section{...}` block is self-contained:

- Move a whole block to reorder; delete a block to remove it.
- Optional sections are off by default: flip `\resumeSummaryfalse`, `\resumeCertificationsfalse`,
  or `\resumePublicationsfalse` to `...true` near the top.
- Default order: Education, Technical Skills, Work Experience, Projects.

## Font, margins, paper

- **Font:** change `\usepackage{charter}` (e.g. `\usepackage[sfdefault]{roboto}` or
  `\usepackage{lmodern}`). Check copied text and page count afterward.
- **Margins:** `geometry` options (defaults: `0.4in` left/right, `0.3in` top/bottom).
- **Paper:** change `letterpaper` to `a4paper` in `\documentclass`.
- **PDF metadata:** put your name in `\hypersetup` title and author fields.

## Fitting one page

Cut or tighten content first (drop weak bullets, trim older roles, merge skill rows) before
touching type size or margins. Visually inspect the rendered page for orphan last lines and bottom
clearance.

## Engines and packages

Builds with pdfLaTeX, XeLaTeX, and Tectonic (`iftex` guards engine-specific setup):

```sh
python3 scripts/build_resume.py resume.tex
latexmk -pdf -interaction=nonstopmode -outdir=build resume.tex     # by hand
```

Packages for TinyTeX / BasicTeX:

```sh
tlmgr install iftex microtype charter psnfss geometry titlesec enumitem hyperref fontawesome5 latexmk
```

LuaLaTeX also needs `luatexbase` (`tlmgr install luatexbase`).

## Known harmless log messages

- `Package rerunfilecheck Warning: File 'resume.out' has changed` on pass 1 (gone on pass 2).
- Tectonic: `Failed to load ToUnicode CMap for font "FontAwesome5...otf"` (icon font only).
- Copied text may include a symbol before contact links (Font Awesome icons); remove
  `\raisebox...\fa...` in the header if an ATS objects.
