# Career history guide

`career-history.md` is the heart of Career Resume Template. It is a complete, honest record of your
professional work, written so that both you and an AI agent can use it years from now.

## Principles

- **Record more than a résumé holds.** A résumé uses perhaps a third of what you've done.
  The rest is still valuable for tailoring, interviews, reviews, and promotions.
- **Capture while it's fresh.** A two-minute note the week something ships beats a
  reconstruction a year later. Numbers and baselines disappear fastest.
- **Be honest about certainty.** It's fine to write "about 9 failures a month, from memory".
  Tag it so it's never presented as exact.
- **Write down attribution.** Future-you won't remember who built which part.
- **Practical over complete.** No field is required. A title, a date, and one outcome is a
  useful entry.

## Structure

The file is organized by section (summary, employment, education, certifications, skills,
leadership, research, awards, volunteering, personal projects, professional development, and
open questions). Under **Employment History**, each role has a short block followed by its
accomplishments.

The sections work for any field. A nurse might record certifications, units, patient-safety
initiatives, and precepting. A teacher might record curricula, student outcomes,
and committees. An engineer might record systems, launches, and incidents. Rename or drop
sections freely; agents follow whatever structure you keep.

### Accomplishment fields

| Field | Use it for |
|---|---|
| **ID** (in the heading) | Stable reference such as `ACME-03`. Never renumber. |
| Status | `completed (YYYY-MM)` or `[ongoing]`, plus verification and disclosure tags |
| Role | Your role in this piece of work (lead, sole implementer, contributor, reviewer) |
| Context | The problem and why it mattered |
| Responsibilities | What **you** did |
| Approach | How you did it |
| Technologies / methods | Tools, techniques, and frameworks |
| Challenges / constraints | Constraints that make the result more impressive or explain trade-offs |
| Outcomes | What changed as a result |
| Metrics | Numbers with baselines, each tagged `[verified]` or `[estimate]` |
| Evidence | Where the proof lives (review doc, dashboard, award), referenced rather than pasted |
| Skills demonstrated | Feeds gap analysis and skills sections |
| Attribution | Your work versus the team's |
| Used in | Which résumé versions cite this entry |

## Status tags

| Tag | Meaning | How agents use it |
|---|---|---|
| `[verified]` | Confirmed by evidence | Can be stated plainly |
| `[reported]` | From memory, not checked | Usable, but flagged in audits; agents may ask for a source |
| `[estimate]` | Approximate number | Always phrased as approximate ("about 40%") |
| `[ongoing]` | In progress | Never described as completed or shipped |
| `[confidential]` | Must not leave this file | Never appears in résumés, cover letters, or portfolios |
| `[internal-ok]` | OK to discuss verbally, not in writing | Interview prep only |
| `[public]` | Approved for external documents | Safe for résumés and portfolios |

Tags can apply to a whole entry, a field, or a single number. Untagged content is treated as `[reported]`.

## Writing useful entries

**Weak:** "Worked on the data pipeline."

**Useful:**

```markdown
#### ACME-04: Cut nightly pipeline failures with an Airflow migration
- **Status:** completed (2024-03) · `[reported]` · `[public]`
- **Role:** Led a 3-person effort; wrote about half the DAGs
- **Context:** Cron jobs failed silently; downstream teams found out first
- **Outcomes:** Failures caught and retried automatically; alerts reach the owning team
- **Metrics:** ~9 → ~1 failed runs/month `[estimate]` (from memory of the incident tracker)
- **Skills demonstrated:** Data engineering, project leadership
```

Prompts that help you remember:

- What was broken, slow, risky, or missing before?
- What did you personally decide, build, or change?
- What number moved, and what was it before? Where could you confirm it?
- Who used the result? Did anything become standard practice?
- What was hard about it?

## Routine maintenance

- **Weekly or after milestones:** tell your agent what happened (the `career-update` workflow).
- **Quarterly:** verify `[reported]` numbers against sources while you still have access;
  resolve `Open Questions`.
- **Before leaving a job:** do a full pass. You may lose access to dashboards and documents.
  Record evidence references now, but keep confidential material out of the file.

## What not to store

Proprietary source code, internal documents, credentials, customer or patient data,
unreleased product details, and restricted financials. Describe your work at the level you
could explain to a future interviewer. See [privacy.md](privacy.md).

## Example

See [`examples/career-history.example.md`](../examples/career-history.example.md) for a fully
populated fictional history. It shows confidential entries, ongoing work, estimates, an
expired certification, and accomplishments deliberately left off the résumé.
