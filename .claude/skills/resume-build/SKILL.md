---
name: resume-build
description: Compiles a LaTeX résumé and validates it, using scripts/build_resume.py when available (engine exit, log errors, overfull boxes, page count, text extraction, text inside the page) with manual engine commands as a fallback. Output goes to build/ and never replaces resume.pdf unless --write is passed. Use after editing any résumé .tex file, or when the user asks to build, compile, preview, or check their résumé.
license: MIT
---

# resume-build

Compile and validate. Report only what you actually observed. Check `profile.md`'s
**Repository Settings** for build notes.

## Preferred: the build script

```sh
python3 scripts/build_resume.py resume.tex                      # or applications/<name>/resume.tex
python3 scripts/build_resume.py applications/<name>/resume.tex --write
```

Options: `--max-pages N` (default 1), `--engine NAME`, `--text` (print extracted text).

- It compiles **without writing beside the source**: output lands in `build/<same path>/<name>.pdf`
  (git-ignored). A build never replaces `resume.pdf`.
- It prints one `PASS` / `WARN` / `FAIL` / `SKIP` line per check. Exit 0 means OK, 1 a check
  failed, 2 it could not run. Report the lines as printed, including skipped checks.
- `--write` copies the PDF next to the `.tex` **only when every executed check passes** and the
  usual engine built it (name one with `--engine` to accept another). It lists checks it skipped. Use
  it only when the user wants the PDF updated (and for the primary résumé, only inside the
  `resume-update` workflow).
- `docs/resume/latex-template.md` lists packages and the log messages that are known and harmless.

## Fallback: by hand

1. **Detect tooling** without installing anything:
   `command -v latexmk pdflatex xelatex lualatex tectonic pdfinfo pdftotext pdftoppm`.
   `fontspec` needs XeLaTeX or LuaLaTeX. Otherwise prefer `latexmk -pdf`, then `pdflatex`
   (twice), `xelatex`, `tectonic`.
2. **Compile in a scratch directory** so the real PDF isn't replaced, e.g.
   `latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build resume.tex`.
   No engine? Stop, point to `docs/setup/getting-started.md`, and suggest Overleaf.
   **Never install system packages without permission.**
3. **Inspect the log** for errors, missing packages or fonts, and overfull `\hbox` warnings
   over about 5pt. Quote the lines.
4. **Check the page count** against `profile.md` and the text extraction (`pdftotext -layout`):
   section order, dates beside roles, readable contact details.

## Look at the rendered page

Always look at the page if you can (render with `pdftoppm -png -r 110 -f 1 -l 1`, or any PDF
library, and view the image). Script checks don't catch clipped text, awkward one-word last
lines, or uneven spacing. If you can't view it, say so.

## Report

The command, the result of each check, warnings worth fixing, checks skipped and why, and
the PDF path (`build/...` unless `--write` ran).

## Common fixes

Building doesn't authorize editing. Suggest these; change the primary résumé only through
`resume-update`.

| Symptom | Likely fix |
|---|---|
| `File 'x.sty' not found` | Install the package with the TeX manager (ask first), or use Overleaf |
| `fontspec` error under pdflatex | Use XeLaTeX or LuaLaTeX |
| Spills onto page 2 by a few lines | Tighten bullets first; spacing and margins only slightly |
| `Undefined control sequence` after an edit | Unescaped `\`, `&`, `%`, `_`, or `#` in content |
