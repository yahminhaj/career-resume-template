# Résumé writing standards

How to write and judge résumé content in this repository. Facts come from `career-history.md`;
personal preferences in `profile.md` (length, terms, positioning) win over the defaults here. The
accuracy rules are not defaults and can't be switched off. Examples use the template's fictional
person, Jordan Rivera.

## What a bullet does

A bullet describes an accomplishment, not a duty. It is a compressed situation, action, and result:
the problem or objective, what the person did, and what came of it. Don't label the parts or force
all of them in. Two shapes cover most cases:

- **Verb + contribution + technical context + result or purpose**
- **Verb + measurable result + method + objective**

Lead with the strongest part. Every bullet should answer at least one of these: What did they
build? What problem did they solve? What did they improve? What changed, and by how much?

## Accuracy and ownership

- Every claim traces to a history entry. Claim ownership only where its attribution supports it.
- Name the person's actual part. Testing a system isn't building it, supplying inputs isn't
  producing the result, and contributing to a launch isn't leading it.
- Say "the team" when the outcome was the team's.
- Don't claim production use, customer impact, savings, or accuracy gains without a record of them.
- Never bring back a claim the history lists as corrected or superseded, even if an old résumé has it.
- Prefer a precise small claim to an impressive vague one.

## Numbers

- Use a number when it shows scale or impact, not for decoration.
- Keep the scope: what was measured, over what, against which baseline. Rounding must not widen it
  (1,240 can become "1,200+", not "thousands").
- Don't mix different measures: a sample versus the whole, attempted versus completed, the quality
  of an input versus the quality of the outcome, one component versus the whole system.
- Projections and small experiments are not results. Estimates read as approximate.
- If there's no good number, state the verified capability or the problem solved. Never invent a
  percentage or a baseline.
- Check that the number is cleared for outside use.

## Language

- Write like an experienced practitioner describing their own work: direct, specific, natural.
- Open with a concrete verb (Built, Designed, Implemented, Automated, Reduced, Expanded). Don't
  repeat the same opener within a role. No first person.
- Past tense for finished work. Present tense only for ongoing duties.
- Use the field's normal terms. Spell out an acronym once if a recruiter might not know it.
- Avoid conversational phrasing, stacked subordinate clauses, heavy jargon, strings of acronyms, and parenthetical
  asides.
- Name technologies where they establish expertise. A bullet isn't a tool list.
- Cut buzzwords and filler: "spearheaded", "leveraged cutting-edge", "robust and scalable",
  "results-driven", "passionate". Adjectives don't replace evidence.
- Avoid the marks of generated text: three-part lists everywhere, vague benefit
  endings ("improving efficiency and driving impact"), and the same rhythm in every bullet.

## Shape and order

- One accomplishment and one sentence per bullet, usually 15–35 words, at most two rendered lines.
- No one- or two-word last lines. Fix them by rewording, not by changing spacing.
- Leave out implementation detail that doesn't strengthen the claim.
- Order the bullets in a role by how much they matter to the target reader, not by date.
- Each bullet adds something new. Space follows importance, not how much was written down.
- Recent, relevant work gets the most space. Trim older roles before shrinking type.

## Format

- Standard section headings, real text, a single reading order, consistent dates and punctuation.
- Keep the résumé's existing LaTeX commands and layout unless a design change was requested.

## Examples

| Instead of | Write |
|---|---|
| Responsible for model evaluation and quality. | Designed an offline evaluation harness that scores the triage model across 14 patient subgroups, surfacing a recall gap the team closed before release |
| Leveraged cutting-edge orchestration to build robust pipelines. | Led a 3-engineer migration of batch feature jobs to Airflow, cutting failed nightly runs from about 9 a month to about 1 |
| Used Python, Redis, FastAPI, ONNX, and Kubernetes for serving. | Rebuilt the triage model's serving path around a feature cache, cutting p95 latency from 820 ms to 310 ms |

## Review checklist

Before finalizing a new or changed bullet:

- [ ] A history entry supports every part of it, with the same scope
- [ ] It describes the person's own contribution
- [ ] It states an accomplishment with a measurable or otherwise meaningful outcome
- [ ] It is cleared for outside use
- [ ] A recruiter can follow it, and a technical hiring manager would respect it
- [ ] It adds something no other bullet says
- [ ] Nothing can be cut without losing meaning
