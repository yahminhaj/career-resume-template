---
name: resume-update
description: Updates the primary résumé (resume.tex) from career-history.md. It selects the strongest recent and relevant accomplishments, writes concise factual bullets, preserves the existing LaTeX formatting and page length, then compiles and verifies the PDF. Use when the user asks to update, refresh, or improve their main résumé, or to add recent accomplishments to it.
license: MIT
---

# resume-update

Keep the master résumé current and accurate, a curated view of `career-history.md`.

## Steps

1. **Read** `career-history.md`, `profile.md`, and `resume.tex`. Note which history IDs the
   résumé already uses (the `Used in:` fields help).
2. **Find candidates**: recent entries, and strong entries previously left out. Only use
   entries tagged `[public]`, or untagged ones the user confirms are fine to publish. Never
   use `[confidential]` or `[internal-ok]` material.
3. **Select** for the user's current positioning (`profile.md` targets, emphasis, and
   de-emphasis). Prefer impact, recency, and relevance. Respect bullet limits per role.
4. **Write bullets** that are accomplishment-oriented, one to two lines, and plain.
   - Keep attribution ("led a 3-engineer…", "the team…") and completion status accurate.
   - Phrase `[estimate]` numbers as approximate.
   - Bold sparingly (key metrics), consistent with the existing file.
   - Escape LaTeX special characters.
5. **Preserve formatting.** Edit content inside the existing macros and environments. Don't
   change the preamble, fonts, margins, or section order unless asked. If the résumé is the
   user's own imported file, follow its conventions.
6. **Fit the length.** If content overflows the preferred page count, cut or compress the
   weakest or oldest material first. Never shrink fonts or margins below readable sizes
   without asking.
7. **Compile and inspect** using the `resume-build` workflow: compile, check the log, the page
   count, and text extraction, and look at the rendered page if you can.
8. **Update history links**: add `resume.tex` to the `Used in:` field of entries you used, and
   remove it from entries you took out. Don't delete the entries.
9. **Summarize**: bullets added, changed, and removed (with IDs), claims softened, page count,
   validation actually performed, and remaining concerns.

## Don't

- Don't add skills to the Skills section that the history doesn't support.
- Don't upgrade wording ("helped" → "led") beyond what the history says.
- Don't commit the change unless asked.
