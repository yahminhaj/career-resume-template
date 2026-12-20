---
name: career-update
description: Converts raw descriptions of professional work (weekly updates, review notes, project recaps, brain dumps) into structured, deduplicated entries in career-history.md with stable IDs, status tags, and open questions. Also has a "What's missing?" mode that scans the history for gaps (TODOs, unsourced estimates, missing baselines, unclear attribution, missing disclosure tags) and asks at most five ranked questions. Use when the user wants to record or log accomplishments, says "add this to my career history", or asks what is missing from it. Never edits the résumé.
license: MIT
---

# career-update

Turn what the user tells you about their work into accurate, structured records in
`career-history.md`. This is the most frequent workflow, so keep it fast and low-friction.
Read `profile.md`'s **Repository Settings** for local rules first.

**Never touch `resume.tex` or `resume.pdf`.** You may mention entries that look résumé-worthy.

## Mode 1: log new work

1. **Read** `career-history.md` and `profile.md`. Note existing IDs, roles, and naming habits.
2. **Extract** accomplishments, responsibilities, approach, technologies, challenges,
   outcomes, metrics (with baselines), evidence, and collaborators.
3. **Place** each item under the right role. Add a role block if the role is new. If you
   can't tell where it belongs, ask.
4. **Detect duplicates.** Search for the same work under other names, systems, or dates.
   Prefer updating an entry over adding one, and keep earlier context (original baseline,
   earlier milestones).
5. **Tag honestly.** `[verified]` only if the user cites evidence; otherwise `[reported]`.
   Approximate numbers get `[estimate]` and a note on the source. Unfinished work gets
   `[ongoing]`. Record **attribution**: what the user did versus what the team did.
6. **Assign IDs** to new substantial items: the organization's prefix plus the next number
   (`ORG-NN`), `PP-NN` for projects, `PD-NN` for professional development. Never renumber or reuse.
7. **Flag confidentiality.** Don't store likely employer secrets (unreleased products,
   client names, revenue, security details, proprietary code, personal data) verbatim.
   Propose a sanitized description and tag `[confidential]` or `[internal-ok]` as the user directs.
   Note that a detail was left out, without stating it.
8. **Fill only what you know.** Leave unknown fields out or mark them `TODO`. Compact entries
   are fine when only a line or two is known:
   `- **ORG-07** · completed (2021-03) · [reported]: one or two sentences.`
9. **Contradictions.** If new information conflicts with the history, leave the recorded value in
   the entry, put the new one in an **Open Question** naming the entry ID, and ask. When the user settles it, move the retired claim to
   **Corrections and Superseded Claims** with the reason. Never resolve one silently.
10. **Update** `_Last updated:_`, then **summarize**: entries added or updated (by ID),
    duplicates merged, confidentiality flags, and up to five questions.

## Mode 2: "What's missing?"

Use when the user asks what is missing, unclear, or weak in the history. **Change nothing
until they answer.**

1. Scan for: `TODO` / `To be added` / `unknown`; `[estimate]` numbers with no stated source;
   outcomes with no baseline; unclear individual-versus-team attribution; entries with no
   disclosure tag; unresolved Open Questions; roles with dates but no accomplishments.
2. **Rank** by how much each would help a résumé (recent, relevant to `profile.md` Targets,
   and already on or near the résumé first).
3. **Ask at most five questions**, most valuable first, each naming the entry ID and what a
   good answer looks like.
4. After answers, apply them as in Mode 1 (including its contradiction rule). Whatever stays
   unanswered remains `TODO` or an Open Question.

## Good entry checklist

- [ ] A title that says what changed, not just the activity
- [ ] The user's role and the team/individual split
- [ ] At least one outcome; a metric with a baseline if one exists
- [ ] Status and disclosure tags
- [ ] Skills demonstrated

## Example

User: "This week I finally got the eval dashboard working. Clinicians can see subgroup recall
now. Took 3 sprints, mostly me but Priya did the frontend."

Update the existing evaluation entry rather than adding a duplicate. Add the dashboard
outcome, record attribution (backend and metrics: user; frontend: teammate), tag it
`[reported]`, and ask whether any adoption numbers exist.
