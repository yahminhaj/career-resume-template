---
name: career-gap-analysis
description: Compares the user's demonstrated experience in career-history.md against their goals in profile.md and any target job descriptions. It identifies demonstrated strengths, skills that exist but are underrepresented on the résumé, and genuine knowledge and experience gaps, then recommends prioritized projects and learning resources. Use when the user asks what they are missing, how competitive they are, or how to prepare for a target role or promotion.
license: MIT
---

# career-gap-analysis

Help the user see where they stand against the roles they want, honestly and practically.
Read `profile.md`'s **Repository Settings** and **Claim Limits** for local rules. Read-only except
for the saved analysis.

## Steps

1. **Read** `career-history.md` and `profile.md`. Read any target job descriptions the user
   provides or points to (e.g. in `applications/*/job-description.md`). If there is no
   target, ask for one or use the `profile.md` targets.
2. **Build a competency list for the target.** Use the job descriptions, and when there are
   none, widely recognized expectations for the role and level. Label which items came from
   postings and which are your general judgment.
3. **Classify each competency** against the history, citing entry IDs:
   - **Demonstrated:** clear evidence in the history
   - **Underrepresented:** evidence exists but is missing or weak on the résumé (a quick win)
   - **Knowledge gap:** the user hasn't learned it yet (coursework, reading, or practice fixes it)
   - **Experience gap:** the user may know it but hasn't done it in a real setting at the
     required scope (needs projects, responsibilities, or time)
   Never assume proficiency from a course, adjacent tool, or job title alone. Don't count
   claims listed under **Corrections and Superseded Claims** as evidence.
4. **Recommend actions**, prioritized by the user's goals and by effort versus impact:
   - Résumé changes for underrepresented items (point to the IDs; wording follows
     `docs/resume/writing-standards.md`). Suggest only; don't edit `resume.tex`.
   - Concrete projects, at work or personal, that would create real evidence
   - Learning resources: prefer well-known, stable sources (official documentation,
     established courses, or books). Don't invent titles or URLs; if you aren't sure a
     resource exists, describe the kind of resource instead.
   - Conversations to have (e.g. ask a manager for scope that closes an experience gap)
5. **Save** the analysis if the user wants it kept: `applications/<target>/gap-analysis.md`
   for one role, or `gap-analysis.md` at the root for general positioning (git-ignored by default).
6. **Summarize**: the top 3 strengths, the top 3 gaps, and the first 2–3 actions.

## Output template

```markdown
# Gap analysis: <target>
Date: YYYY-MM-DD · Sources: <job descriptions / profile targets / general expectations>

| Competency | Status | Evidence / notes |
|---|---|---|
| ... | demonstrated / underrepresented / knowledge gap / experience gap | QH-02 |

## Priorities
1. ...

## Résumé quick wins
## Projects that would build evidence
## Learning resources
```

## Don't

- Don't inflate readiness or discourage unnecessarily. Be specific and evidence-based.
- Don't write gaps into `career-history.md` as if they were experience.
