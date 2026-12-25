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

## Talk instead of typing

The easiest way to get a rich history is a conversation. Turn on your agent's voice input (`/voice` in
Claude Code) and ask it to interview you, one question at a time.

- **Tell the story.** What was broken, what you tried, what surprised you, how it ended. Don't try to
  sound like a résumé; the agent sorts it out.
- **Let it follow up.** Good questions are "how many?", "compared with what?" and "which part did you do?"
- **Say when you're unsure.** "About 9 a month, from memory" is useful, and gets tagged as an estimate.
- **Check what it wrote.** Speech recognition mishears names, tools and numbers.
- **Leave out secrets.** Your audio may be sent to a provider to be transcribed.

## Structure

The file is organized by section: contact, summary, employment, education, certifications,
skills, leadership, research, awards, volunteering, projects, professional development,
résumé wording, corrections and superseded claims, and open questions. Empty optional sections
can be omitted. Under **Employment History**, each role has a short block followed by its
accomplishments. Contact details live in `## Contact`; `profile.md` only says which to show.

The history holds **facts**, the profile holds **presentation** decisions, and `resume.tex`
holds the **selection**. A fact lives only in the history.

The sections work for any field. A nurse might record certifications, units, patient-safety
initiatives, and precepting. A teacher might record curricula, student outcomes,
and committees. An engineer might record systems, launches, and incidents. Rename or drop
sections freely; agents follow whatever structure you keep.

### Accomplishment fields

| Field | Use it for |
|---|---|
| **ID** (in the heading) | Stable reference such as `ACME-03`, `PP-02` (project), `PD-01` (professional development). Never renumber or reuse. |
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
| `[public]` | Approved for external documents | Safe for résumés, cover letters, and portfolios |

Tags can apply to a whole entry, a field, or a single number. Untagged content is treated as
`[reported]` and not yet cleared for external use. `TODO`, `unknown`, and `To be added` all
mean "unresolved"; agents never fill them by guessing.

**Compact entries** are fine when you only know a line or two:

```markdown
- **ACME-07** · completed (2021-03) · [reported]: Migrated the team wiki to a new platform.
```

**Contradictions.** When two statements disagree, keep both, add an item to **Open
Questions**, and decide later. Once settled, move the retired claim to **Corrections and
Superseded Claims** with the reason, so it doesn't come back.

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
  resolve `Open Questions`. Ask "What's missing from my career history?" to get the five
  most useful gaps to fill.
- **Before leaving a job:** do a full pass. You may lose access to dashboards and documents.
  Record evidence references now, but keep confidential material out of the file.

## What not to store

Proprietary source code, internal documents, credentials, customer or patient data,
unreleased product details, and restricted financials. Describe your work at the level you
could explain to a future interviewer. See [privacy.md](privacy.md).

## Example

See the [example career history](https://github.com/yahminhaj/career-resume-template/blob/main/examples/career-history.example.md) for a fully
populated fictional history. It shows confidential entries, ongoing work, estimates, an
expired certification, and accomplishments deliberately left off the résumé.
