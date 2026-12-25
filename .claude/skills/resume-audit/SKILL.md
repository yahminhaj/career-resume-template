---
name: resume-audit
description: Reviews a résumé in two parts. A factual verification pass checks every claim against career-history.md and produces a claim table (numbers, scope, attribution, dates, superseded claims, disclosure). A quality and ATS pass covers weak or repetitive bullets, formatting, and parsing risks. Can be run on its own as a "fact-check". Use when the user asks to review, audit, critique, or fact-check a résumé. Read-only.
license: MIT
---

# resume-audit

Give an honest, actionable review. **Read-only.** If the user then asks for fixes, changes to the
primary résumé go through the `resume-update` workflow, and changes to a tailored one stay in its folder.
Read `profile.md`'s **Repository Settings** and **Claim Limits** first.

**Inputs:** the résumé (default `resume.tex`, or `applications/<name>/resume.tex`),
`career-history.md`, `profile.md`. Build it with `python3 scripts/build_resume.py <tex>` (output
goes to `build/`, nothing is overwritten) so you can check the real PDF; see `resume-build`.

## Pass 1: factual verification

Run alone when asked to "fact-check". Produce one row per claim (each bullet, plus summary
and skills lines). Résumé bullets carry no IDs, so find each one's entry by searching the history
for its employer, numbers, and technologies:

| Claim | History entry | Verdict |
|---|---|---|
| "Cut failures about 90%" | ACME-04 | softening needed (history says ~9 → ~1, `[estimate]`) |

Verdicts: **supported**, **softening needed**, **unsupported**, **conflicts** (with the
history or a Corrections entry). Check:

- numbers against the history, and `[estimate]`s presented as exact
- scope and attribution: team outcomes written as individual; `[ongoing]` written as done
- employer, title, and dates
- anything listed under **Corrections and Superseded Claims**
- `[confidential]` or `[internal-ok]` content in a written document
- `Claim Limits` in `profile.md`
- each listed skill: an entry or course that shows its use, not only the Skills table
- who made it: "Added a test suite" needs an entry saying the person did, not just that one exists

## Pass 2: quality

Bullet style is defined in `docs/resume/writing-standards.md`; judge against it rather than a
private checklist. Also look for strong history entries missing from the résumé (especially
ones relevant to `profile.md` Targets) and outdated positioning.

## Pass 3: format and ATS readability

Page count versus `profile.md`; inconsistent dates, punctuation, or tense; non-standard
headings, multi-column layouts, text in images; text-extraction order and `--text` output
from the build script; overfull boxes. See `docs/resume/latex-template.md` for known harmless log lines.

## Report

Lead with the claim table, then findings by severity:

- **High:** factual problems, confidential content, broken build, wrong dates
- **Medium:** unsupported emphasis, missing key accomplishments, ATS risks, overflow
- **Low:** style and consistency polish

For each: location, issue, why it matters, and a concrete fix. End with what works well and
which checks you couldn't run.

## Don't

- Don't give an "ATS score", a percentage match, or promise interviews.
- Don't recommend claims the history doesn't support.
