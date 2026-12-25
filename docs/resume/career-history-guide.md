# Career history guide

`career-history.md` is the canonical record of your professional work, written so both you and an
AI agent can draw on it honestly for years.

## Principles

- **Record more than a résumé holds.** Keep unused accomplishments, baselines, and context for
  tailoring, cover letters, interviews, and performance reviews.
- **Capture while it's fresh.** Numbers and baselines fade fastest.
- **Be honest about certainty.** Tag approximate figures `[estimate]` and memory-based notes
  `[reported]`.
- **Record attribution.** Separate what you built or led from what the team delivered.
- **Practical over complete.** No field is required; a compact one-line entry is fine.

## Talk instead of typing

Turn on voice input (`/voice` in Claude Code) and ask your agent to interview you one question at
a time:

- **Tell the story:** what was broken, what you tried, what changed. Let the agent structure it.
- **Let it follow up:** "how many?", "compared with what?", "which part was yours?"
- **Check what it wrote:** speech recognition mishears names, tools, and numbers.
- **Leave out secrets:** audio may be sent to your provider for transcription.

## Structure

Sections cover contact details, summary, employment history, education, certifications, skills,
leadership, research, awards, volunteering, projects, professional development, résumé wording,
corrections and superseded claims, and open questions. Empty sections can be omitted or renamed to
fit any field.

### Accomplishment fields

| Field | Use it for |
|---|---|
| **ID** (in heading) | Stable reference (`ORG-NN`, `PP-NN`, `PD-NN`). Never renumber or reuse. |
| Status | `completed (YYYY-MM)` or `[ongoing]`, plus verification and disclosure tags |
| Role | Your actual part (lead, sole implementer, contributor, reviewer) |
| Context | The problem and why it mattered |
| Responsibilities | What **you** did |
| Approach | How you did it |
| Technologies / methods | Tools, techniques, and frameworks |
| Challenges / constraints | Trade-offs or constraints that clarify difficulty |
| Outcomes | What changed as a result |
| Metrics | Numbers with baselines, tagged `[verified]` or `[estimate]` |
| Evidence | Reference only (review doc, dashboard) — never paste confidential content |
| Skills demonstrated | Feeds skills sections and gap analyses |
| Attribution | Your work versus the team's |
| Used in | Which résumé versions cite this entry |

## Status tags

| Tag | Meaning | How agents use it |
|---|---|---|
| `[verified]` | Confirmed by evidence | Can be stated plainly |
| `[reported]` | From memory, not yet verified | Usable, flagged in audits; agents may ask for a source |
| `[estimate]` | Approximate figure | Always phrased as approximate ("about 40%") |
| `[ongoing]` | In progress | Never described as finished or shipped |
| `[confidential]` | Must not leave this file | Never appears in résumés, cover letters, forms, or portfolios |
| `[internal-ok]` | OK to discuss verbally, not in writing | Interview preparation only |
| `[public]` | Approved for external documents | Safe for résumés, cover letters, and portfolios |

Untagged content is treated as `[reported]` and not yet cleared for external use. `TODO`,
`unknown`, and `To be added` mean unresolved and are never filled by guessing.

**Compact entry example:**

```markdown
- **ACME-07** · completed (2021-03) · [reported]: Migrated the team wiki to a new platform.
```

**Contradictions:** keep both claims, add an Open Question, and once settled move the retired
claim to **Corrections and Superseded Claims** with the reason so it never returns.

## Writing useful entries

```markdown
#### ACME-04: Cut nightly pipeline failures with an Airflow migration
- **Status:** completed (2024-03) · `[reported]` · `[public]`
- **Role:** Led a 3-person effort; wrote about half the DAGs
- **Context:** Cron jobs failed silently; downstream teams found out first
- **Outcomes:** Failures caught and retried automatically; alerts reach the owning team
- **Metrics:** ~9 → ~1 failed runs/month `[estimate]` (from memory of the incident tracker)
- **Skills demonstrated:** Data engineering, project leadership
```

## Routine maintenance

- **Weekly or after milestones:** run `career-update` to log new work.
- **Quarterly:** ask "What's missing from my career history?" to verify `[reported]` numbers and
  close `TODO`s.
- **Before leaving a job:** record metrics and evidence references while you still have access,
  keeping confidential material out. See [privacy.md](../setup/privacy.md).

## Example

See the fictional
[example career history](https://github.com/yahminhaj/career-resume-template/blob/main/examples/career-history.example.md).
