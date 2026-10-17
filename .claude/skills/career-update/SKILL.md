---
name: career-update
description: Converts raw descriptions of professional work (weekly updates, performance review notes, project recaps, brain dumps) into structured, deduplicated entries in career-history.md with stable IDs, status tags, and open questions. Use when the user wants to record, log, or capture accomplishments, or says something like "add this to my career history". Does not edit the résumé.
license: MIT
---

# career-update

Turn what the user tells you about their work into accurate, structured records in
`career-history.md`. This is the most frequent workflow. Keep it fast and low-friction.

## Inputs

- The user's raw description (chat text, pasted notes, a review document they point to).
- `career-history.md` (canonical record) and `profile.md` (context only).

## Steps

1. **Read** `career-history.md` and `profile.md`. Note existing IDs, roles, and naming conventions.
2. **Extract** from the raw input: accomplishments, responsibilities, approach, technologies
   and methods, challenges, outcomes, metrics (with baselines), evidence, and collaborators.
3. **Place** each item under the right role and organization. If the role isn't in the file
   yet, add a role block. If you can't tell which role it belongs to, ask.
4. **Detect duplicates.** Search for the same project under other names, systems, or dates.
   Prefer updating an existing entry over creating a new one. Keep useful earlier context
   (original baseline, earlier milestones) instead of overwriting it.
5. **Tag status honestly:**
   - `[verified]` only if the user cites evidence; otherwise `[reported]`.
   - Approximate numbers get `[estimate]` and a note on their source.
   - Unfinished work gets `[ongoing]`.
   - Record **attribution**: what the user did personally versus what the team did.
6. **Create stable IDs** for new substantial accomplishments: the organization's existing
   prefix plus the next number (e.g. `QH-08`), or `PP-NN` for personal projects. Never renumber.
7. **Flag confidentiality.** If the input includes likely employer secrets (unreleased
   products, client or partner names, revenue, security details, proprietary code, patient or
   customer data), do **not** store them verbatim. Propose a sanitized description and mark
   the entry `[confidential]` or `[internal-ok]` as the user directs.
8. **Fill only what you know.** Omit unknown fields or mark them `TODO`. Don't pad entries.
9. **Record open questions** (missing dates, unverified numbers, unclear attribution) in the
   `Open Questions` section, and update `_Last updated:_`.
10. **Summarize**: entries added or updated (by ID), duplicates merged, confidentiality flags,
    and up to 5 questions for the user. **Do not edit `resume.tex`** unless asked, but you may
    mention entries that look résumé-worthy.

## Good entry checklist

- [ ] Clear title that says what changed, not just the activity
- [ ] The user's role and the team/individual split
- [ ] At least one outcome; a metric with a baseline if one exists
- [ ] Status and disclosure tags
- [ ] Skills demonstrated (feeds gap analysis)

## Example

User: "This week I finally got the eval dashboard working. Clinicians can see subgroup recall
now. Took 3 sprints, mostly me but Priya did the frontend."

Result: update the existing evaluation entry (e.g. `QH-02`) rather than adding a duplicate.
Add the dashboard outcome, record attribution (backend and metrics: user; frontend: teammate),
mark it `[reported]`, and ask whether any adoption numbers exist.
