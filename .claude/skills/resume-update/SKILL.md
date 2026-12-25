---
name: resume-update
description: Updates the primary résumé (resume.tex) from career-history.md, only when the user explicitly asks to change it. Selects strong, supported accomplishments, edits inside the file's existing macros, checks the result with scripts/build_resume.py, and writes the PDF only after the checks pass. Use when the user asks to update, refresh, or improve their main résumé or add accomplishments to it. Not for tailoring (use resume-tailor), history updates, audits, or builds.
license: MIT
---

# resume-update

The primary résumé (`resume.tex`, `resume.pdf`) changes **only** on an explicit request to
change it. Read `profile.md`'s **Repository Settings** (protection, tracked PDF, build notes)
first. Style rules for bullets are in `docs/resume/writing-standards.md`; follow them, don't copy them.

## Steps

1. **Confirm the request is to change the primary résumé.** If it is unclear, ask.
2. **Check the working tree** for `resume.tex` and `resume.pdf` (`git status --short resume.tex
   resume.pdf`; `git diff` if modified). If there are uncommitted edits, tell the user and
   build on them. Don't overwrite or discard them.
3. **Read** `career-history.md`, `profile.md`, and `resume.tex`. Note which history IDs the
   résumé already uses.
4. **Select** candidates: recent entries and strong ones left out. Use only entries cleared
   for external use (`[public]`, or untagged ones the user confirms). Never use
   `[confidential]` or `[internal-ok]` material. Check `Claim Limits` in `profile.md` and
   **Corrections and Superseded Claims** in the history so retired claims don't return.
5. **State what will change** (bullets added, changed, removed, with IDs) and get a go-ahead
   unless the user already specified the edit. If the request goes against `profile.md` (say, it
   features something listed under De-emphasize), follow the request and point that out.
6. **Edit** inside the macros the file already uses (`\resumeSubheading`, `\resumeSubRole`,
   `\resumeProjectHeading`, `\resumeItem`, and the list start/end macros). Don't change the
   preamble, fonts, margins, or section order unless asked. Escape LaTeX special characters.
   Keep attribution, completion status, and `[estimate]` wording accurate.
7. **Fit the length.** If it overflows, cut or compress the weakest or oldest material first.
   Don't shrink fonts or margins without asking.
8. **Check** with `python3 scripts/build_resume.py resume.tex` (see `resume-build`). Look at
   the rendered page. Fix and re-run until it passes.
9. **Only then** run `python3 scripts/build_resume.py resume.tex --write` to update
   `resume.pdf`. If the script isn't available, follow the manual steps in `resume-build`
   and copy the PDF yourself, still only after the checks pass.
10. **Update history links:** add `resume.tex` to `Used in:` for entries you used and remove
    it from entries you took out. Bring the history's **Résumé Wording** section in line, keeping
    retired wording as unused. Don't delete entries.
11. **Summarize:** changes by ID, claims softened, page count, the checks that actually ran,
    and remaining concerns.

## Don't

- Don't add skills the history doesn't support, or upgrade wording ("helped" to "led") beyond it.
- Don't change employer, title, or dates unless the history was corrected first.
- Don't commit unless asked.
