# LaTeX template

`resume.tex` is a single-column, one-page résumé in Charter with small-caps section headings,
rules, and right-aligned dates. It uses real text only, so ATS parsers and copy/paste read it in
order. Its commands descend from two MIT-licensed templates; see
[THIRD_PARTY_NOTICES.md](https://github.com/yahminhaj/career-resume-template/blob/main/THIRD_PARTY_NOTICES.md).
The fictional example it ships with is rendered in
[examples/resume.example.pdf](https://github.com/yahminhaj/career-resume-template/blob/main/examples/resume.example.pdf)
and
[assets/resume-preview.png](https://github.com/yahminhaj/career-resume-template/blob/main/assets/resume-preview.png).

This page describes the template's `resume.tex`. If yours has its own preamble, follow the file itself
and the layout notes in `profile.md`.

Edit content inside the existing commands. Escape `% & $ # _ { } ~ ^ \` in text.

## Commands

| Command | Use |
|---|---|
| `\resumeSubheading{Organization}{Location}{Title}{Dates}` | Employer line plus title line. For education: `{School}{Dates}{Degree}{Location}`. |
| `\resumeSubRole{Title}{Dates}` | A further role at the same organization (promotion, new team). |
| `\resumeProjectHeading{\textbf{Name} $\|$ \emph{Stack}}{Dates}` | One project, certification, or publication line. |
| `\resumeItem{text}` | One bullet: one accomplishment, no final full stop. |
| `\resumeSubHeadingListStart` / `End` | Wrap a group of headings. |
| `\resumeItemListStart` / `End` | Wrap the bullets under a heading. |

Typical shape:

```latex
\resumeSubHeadingListStart
  \resumeSubheading{Organization}{Location}{Title}{Mon YYYY -- Present}
  \resumeItemListStart
    \resumeItem{Built X, cutting Y from A to B}
  \resumeItemListEnd
\resumeSubHeadingListEnd
```

## Sections

Each `\section{...}` block in the file is self-contained and carries its own spacing, so:

- **Reorder** by moving a whole block (from `\section` to the next block).
- **Remove** a section by deleting its block.
- **Optional sections** (if your file has the switches) are off by default. Near the top, change
  `\resumeSummaryfalse`, `\resumeCertificationsfalse` or `\resumePublicationsfalse` to `...true`.
  With all three on, the example runs to two pages.

The reference order is Education, Technical Skills, Work Experience, Projects. Gaps between
sections stay within a few points after a move because each block ends with a small fixed tweak.

## Font, margins, paper

- **Font:** change the `\usepackage{charter}` line. `\usepackage[sfdefault]{roboto}` works with
  pdfLaTeX and XeLaTeX, `\usepackage{lmodern}` works everywhere. After changing fonts, check that
  copied text keeps plain hyphens and that the page count is still 1.
- **Margins:** the `geometry` options. The defaults are 0.4 in left and right, 0.3 in top and bottom.
- **Paper:** change `letterpaper` to `a4paper` in `\documentclass`. Margins are explicit, so width
  stays the same; A4 is slightly taller.
- **PDF metadata:** put your own name in the `\hypersetup` title and author fields.
- **Type size:** `11pt` in `\documentclass` sets the base; bullets are `\small`.

## Fit to one page

Cut or shorten content first: drop the weakest bullet, trim older roles, merge skill rows. Do not
shrink type or margins to squeeze text in. Then look at the page itself: one-word last lines,
text near the bottom edge, and alignment of dates.

## Engines

The file builds with pdfLaTeX, XeLaTeX, and Tectonic. Setup that differs by engine
(`glyphtounicode`, `microtype`) is guarded with `iftex`. LuaLaTeX should work but hasn't been
verified with the icon fonts. Output is closest to the preview with
pdfLaTeX; XeLaTeX and Tectonic produce the same layout with slightly tighter bullet leading.

```sh
python3 scripts/build_resume.py resume.tex
latexmk -pdf -interaction=nonstopmode -outdir=build resume.tex     # by hand
```

## Packages (TinyTeX / BasicTeX)

Imports: `iftex`, `fontenc` (T1), `microtype` (pdfLaTeX), `charter` (the `charter` fonts and the `psnfss` package), `geometry`,
`titlesec`, `enumitem`, `hyperref`, `fontawesome5`. Plus `latexmk` for the recipe above.

```sh
tlmgr install iftex microtype charter psnfss geometry titlesec enumitem hyperref fontawesome5 latexmk
```

LuaLaTeX also needs `luatexbase` (pulled in by `fontawesome5`). A minimal TinyTeX may lack it, and
the build then stops with "File `luatexbase.sty' not found"; `tlmgr install luatexbase` fixes that.

## Known harmless messages

- `Package rerunfilecheck Warning: File 'resume.out' has changed` on the first pass; `latexmk`
  reruns and it goes away.
- Tectonic: `Failed to load ToUnicode CMap for font "FontAwesome5...otf"`. The icon fonts have no
  Unicode map; nothing is missing from the page.
- Copied text may show a stray symbol character before the email and links. Those are the Font
  Awesome icons. If an application system objects, delete the `\raisebox...\fa...` parts of the
  header.

No overfull boxes should appear. If one does, a bullet or heading line is too long; shorten it.
