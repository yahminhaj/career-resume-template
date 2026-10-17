---
name: resume-audit
description: Audits a résumé for factual accuracy against career-history.md, unsupported or exaggerated claims, weak or repetitive bullets, inconsistent dates, verbosity, formatting and ATS parsing risks, missing relevant skills, outdated positioning, and confidential information. Reports findings by severity with concrete fixes. Use when the user asks to review, audit, critique, or fact-check a résumé. Read-only unless the user asks for edits.
license: MIT
---

# resume-audit

Give the user an honest, actionable review. **Do not modify files** unless the user asks
you to apply fixes.

## Inputs

The résumé to audit (default `resume.tex`, or `applications/<name>/resume.tex`), plus
`career-history.md` and `profile.md`. Compile it first (see `resume-build`) if possible, so
you can check the real PDF as well as the source.

## Checks

**Accuracy (check each bullet against the history)**
- Claims with no supporting entry in `career-history.md`
- Metrics that differ from the history, or `[estimate]`s presented as exact
- Team outcomes written as individual achievements; `[ongoing]` work written as completed
- Titles, employers, and dates that don't match the history
- `[confidential]` or `[internal-ok]` content in a written document

**Quality**
- Weak bullets: duties without outcomes, vague verbs ("worked on", "helped with")
- Repetitive openings or phrases; buzzwords; filler
- Verbosity: bullets over two lines, too many bullets for old roles
- Strong accomplishments in the history that are missing, especially ones relevant to `profile.md` targets
- Outdated positioning (summary or ordering that doesn't match current targets)

**Format and ATS readability**
- Page count versus `profile.md` preference
- Inconsistent date formats, punctuation, tense, or bolding
- Non-standard section headings, multi-column layouts, text in images or graphics
- Text-extraction order problems (run `pdftotext -layout` or similar if available)
- LaTeX warnings that affect output (overfull boxes running into margins)

## Report format

Group findings by severity:

- **High:** factual problems, confidential content, broken compilation, wrong dates
- **Medium:** unsupported emphasis, weak or missing key accomplishments, ATS risks, overflow
- **Low:** style, wording, and consistency polish

For each finding give the location (section and bullet), the issue, why it matters, and a
concrete suggested rewrite or fix. End with a short list of what's working well, and say
which checks you couldn't run (for example, no PDF tools available).

## Don't

- Don't give an "ATS score", a percentage match, or any promise of interviews or offers.
- Don't recommend claims the history doesn't support.
