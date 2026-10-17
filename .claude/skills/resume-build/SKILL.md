---
name: resume-build
description: Compiles a LaTeX résumé with the engine that is actually installed (latexmk, pdflatex, xelatex, lualatex, or tectonic), inspects the log for errors and layout problems, checks the page count against profile.md, checks PDF text extraction and reading order, and reports exactly what was validated and where the PDF is. Use after editing any résumé .tex file, or when the user asks to build, compile, preview, or check their résumé.
license: MIT
---

# resume-build

Compile and validate. Report only what you actually observed.

## Steps

1. **Pick the target**: `resume.tex` by default, or `applications/<name>/resume.tex`. Run
   commands from the file's directory.
2. **Detect tooling** without installing anything:
   ```sh
   command -v latexmk pdflatex xelatex lualatex tectonic pdfinfo pdftotext pdftoppm
   ```
   Note the project's requirements: `fontspec` or system fonts need XeLaTeX or LuaLaTeX; a
   `latexmkrc` or `% !TEX program =` line names the engine. Choose in this order unless the
   file says otherwise: `latexmk -pdf` (or `-xelatex`/`-lualatex`), `pdflatex` run twice,
   `xelatex` run twice, `tectonic`.
3. **Compile** non-interactively, for example:
   ```sh
   latexmk -pdf -interaction=nonstopmode -halt-on-error resume.tex
   # or
   pdflatex -interaction=nonstopmode -halt-on-error resume.tex
   # or
   tectonic resume.tex
   ```
   If no engine exists, stop. Tell the user, point to the install options in
   `docs/getting-started.md`, and suggest Overleaf as a no-install alternative. **Never install
   system packages or change system configuration without permission.**
4. **Inspect the log** (`resume.log`, or Tectonic's output): errors, undefined control
   sequences, missing packages or fonts, and overfull `\hbox` warnings larger than about 5pt,
   which usually mean text is running into the margin. Quote the relevant lines.
5. **Check the page count** (`pdfinfo resume.pdf | grep Pages`, or any available PDF library)
   against `profile.md`. If it overflows, report which section spills over.
6. **Check text extraction** (`pdftotext -layout resume.pdf -`): sections in order, dates next
   to their roles, no garbled ligatures or odd hyphen characters, and contact details readable.
7. **Look at the output** if you can: render page 1 (`pdftoppm -png -r 110 -f 1 -l 1`) and view
   it, or ask the user to look at the preview pane. Check for clipped text, awkward one-word
   last lines, and inconsistent spacing.
8. **Report**: the command used, success or failure, page count, warnings worth fixing, the
   text-extraction result, which checks were skipped and why, and the PDF path.

## Common fixes

| Symptom | Likely fix |
|---|---|
| `File 'x.sty' not found` | Install the package with the TeX distribution's manager (ask first), or use Overleaf |
| `fontspec` error under pdflatex | Compile with XeLaTeX or LuaLaTeX |
| Spills onto page 2 by a few lines | Tighten bullets first; then reduce `\titlespacing` or margins slightly |
| Hyphens extract as `‑` (U+2011) | Some fonts do this under XeLaTeX; try another font or pdflatex |
| `Undefined control sequence` after an edit | An unescaped `\`, `&`, `%`, `_`, or `#` in content |
