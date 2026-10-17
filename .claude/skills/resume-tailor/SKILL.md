---
name: resume-tailor
description: Creates a résumé targeted to a specific job description in a separate applications/<company-role>/ folder (job description, tailored LaTeX source, compiled PDF, and tailoring notes) without modifying the primary résumé or inventing qualifications. Use when the user shares a job posting or asks to tailor, target, or customize their résumé for a role or company.
license: MIT
---

# resume-tailor

Produce an honest, targeted résumé for one opportunity. The primary `resume.tex` stays untouched.

## Steps

1. **Get the job description.** If the user pasted it, save it verbatim. If they gave a URL
   and you can fetch it, save the text; otherwise ask them to paste it.
2. **Analyze** the posting: required versus preferred qualifications, core responsibilities,
   seniority signals, and the employer's terminology (e.g. "ML" vs "AI", "customers" vs "clients").
3. **Map against `career-history.md`.** For each requirement, find supporting entries by ID and
   classify it: **strong match**, **partial match**, **present in history but not on the
   résumé**, or **gap**. Use only verified or reported facts. Never infer proficiency from
   adjacent experience.
4. **Select and rewrite.** Choose the strongest relevant accomplishments (including ones not on
   the master résumé). Adjust emphasis, ordering, the summary, and terminology to mirror the
   posting **only where the underlying fact supports it**. Keep `[confidential]` material out.
5. **Create the folder** `applications/<company>-<role>/` (lowercase, hyphenated, e.g.
   `applications/fernway-ml-platform-engineer/`) containing:
   - `job-description.md`: the posting plus its source URL and the date saved
   - `resume.tex`: a copy of the root `resume.tex` with tailored content; keep the same preamble and formatting
   - `resume.pdf`: compiled output (see `resume-build`)
   - `tailoring-notes.md`: use the template below
6. **Compile and validate** the tailored résumé (page count, log, text extraction).
7. **Don't touch** the root `resume.tex`. **Never** submit an application, email anyone, or
   fill in forms.
8. **Summarize**: the folder path, key emphasis changes, genuine gaps, and suggested talking points.

## tailoring-notes.md template

```markdown
# Tailoring notes: <Company>, <Role>
Date: YYYY-MM-DD · Source: <url or "pasted by user">

## Requirement mapping
| Requirement | Match | Evidence (history IDs) |
|---|---|---|
| ... | strong / partial / not on résumé / gap | QH-01 |

## What changed versus the master résumé
- ...

## Genuine gaps (not claimed)
- ...

## Interview talking points
- ...
```

## Note on privacy

`applications/*/` is git-ignored by default, because tailored materials can reveal a job
search. The user can opt in to tracking it (see `docs/privacy.md`).
