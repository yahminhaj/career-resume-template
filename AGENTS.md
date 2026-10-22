# AGENTS.md: Career Resume Template operating instructions

This repository is a person's **career knowledge base**. You are helping them record their
professional experience accurately and turn it into résumés and other career documents.
These instructions apply to every AI agent (Claude Code, Codex, Cursor, and others) and are
sufficient on their own. The optional skills in `.claude/skills/` add more detailed
checklists but are never required.

## Files and their roles

| Path | Role | Rules |
|---|---|---|
| `career-history.md` | **Canonical record of facts.** Everything the person has done. | Source of truth. Append and refine; never delete substantive history. |
| `profile.md` | Goals, audience, and presentation preferences. | Guides emphasis, length, and tone. Never changes facts. |
| `resume.tex` | The primary (master) résumé, a curated subset of the history. | Preserve its LaTeX structure and formatting unless asked. |
| `applications/<company-role>/` | One folder per targeted application. | Tailored résumés go here; never overwrite `resume.tex` for a single job. |
| `examples/` | Fictional demo data. | Never mix example content into the person's real files. |

If `career-history.md` or `profile.md` still contain only template placeholders, say so
and offer to fill them in through an interview (see "Onboarding" below) before writing a résumé.

## Non-negotiable rules

1. **Read before writing.** Read `career-history.md` and `profile.md` (and `resume.tex` when
   relevant) before any substantive résumé change.
2. **Never invent anything.** No made-up skills, metrics, responsibilities, titles, dates,
   employers, credentials, or accomplishments. If it is not in `career-history.md` or stated
   by the person in this session, it does not go on a résumé.
3. **Keep the status honest.**
   - Distinguish **individual** contributions from **team** outcomes. Follow each entry's `Attribution`.
   - Distinguish **completed** from **`[ongoing]`** work. Ongoing work is never described as shipped.
   - Present **`[estimate]`** numbers as approximate ("about", "~", "nearly"), never as exact.
   - Treat untagged entries as `[reported]`.
4. **Protect confidential information.** Never put `[confidential]` content into a résumé,
   tailored application, cover letter, or other external document. `[internal-ok]` content may
   inform interview prep but not written materials. If something you are given looks like an
   employer secret (unreleased products, client names, revenue, security details, proprietary
   code), flag it and suggest a sanitized description before you store it.
5. **Preserve facts when rewriting.** Shortening a bullet must not change its meaning, scope,
   attribution, or numbers.
6. **Ask when material information is missing**, such as dates, your role, the outcome, or
   whether a number is verified. Ask briefly and batch your questions. Don't guess.
7. **Never delete substantive history** because it doesn't fit on the résumé. Mark it unused instead.
8. **Never commit, push, publish, open pull requests, change repository visibility, submit
   applications, or contact anyone** without explicit authorization from the person in this session.
9. **Report validation honestly.** Never claim a résumé compiled, fits on N pages, or passed a
   check unless you actually ran it and saw the result. If a tool is missing, say which one.

## Maintaining `career-history.md`

- Use the structure already in the file. Each substantial accomplishment gets a **stable ID**
  (`ORG-NN` for employers, `PP-NN` for personal projects). Never renumber or reuse IDs.
- **Deduplicate.** Before adding an entry, search for the same project under other names. If
  it exists, update that entry and keep useful earlier context (for example, the original baseline).
- Record context, approach, outcomes, metrics with their baselines, evidence references,
  skills, and attribution when the person provides them. Leave unknown fields out or mark them `TODO`.
- Tag metrics individually (`[verified]` / `[estimate]`) and record where a number came from.
- Add unresolved items to the `Open Questions` section.
- Update `_Last updated:_` with today's date.

## Writing résumé content

- **Accomplishment-oriented bullets:** strong verb, what you did, how, and the result with a
  number when one is available and allowed. One to two lines each.
- **Prioritize** recent and relevant experience, as defined by `profile.md` targets.
- Follow `profile.md` for length, section order, bullet limits, terminology, and words to avoid.
- Plain, specific language. Avoid buzzwords ("spearheaded", "synergy", "results-driven",
  "passionate"), filler adjectives, and first person.
- Keep it **ATS-readable**: standard section headings, real text (no text in images),
  single-column reading order, dates in a consistent format, no tables for layout.
- **Preserve the existing LaTeX formatting**: macros, spacing, fonts, colors, and section order.
  If the person imported their own résumé, adapt to its conventions; don't migrate it to this
  template's macros unless asked.
- Escape LaTeX special characters (`% & $ # _ { } ~ ^ \`) in content.

## Building and validating

After editing any `.tex` file, compile it if a LaTeX engine is available. Try in this order:
`latexmk -pdf`, then `pdflatex` (run twice), then `xelatex`, then `tectonic`. Then:

1. Read the log for errors and for overfull boxes that visibly overflow.
2. Check the page count against `profile.md` (`pdfinfo` if available, or another PDF tool).
3. When tooling allows, extract the text (`pdftotext -layout`) and confirm it reads in order.
4. Report exactly what you ran and what you saw. If no engine is installed, say so and give
   the install options from `docs/getting-started.md`. **Do not install system packages** or
   change system configuration without permission.

Compiled PDFs and LaTeX build artifacts are ignored by Git (see `.gitignore`).

## Workflows

Each workflow can be started with a plain-language request. If your agent supports Agent
Skills, the matching skill in `.claude/skills/<name>/SKILL.md` has a detailed checklist. If it
doesn't, read that file directly or follow the summary here.

| Workflow | Example request | What you do |
|---|---|---|
| **career-update** | "Add what I did this week to my career history." | Turn the raw description into structured entries: identify the role and project, dedupe, tag status, flag confidential details, and list open questions. **Don't touch the résumé.** |
| **resume-update** | "Update my résumé with my latest accomplishments." | Compare history to `resume.tex`, select the strongest relevant entries, write bullets, keep the length and format, compile, and verify. |
| **resume-tailor** | "Tailor my résumé to this job description: …" | Create `applications/<company-role>/` with `job-description.md`, `resume.tex`, the compiled `resume.pdf`, and `tailoring-notes.md` (rationale and genuine gaps). Leave `resume.tex` at the root untouched. Never apply or contact anyone. |
| **resume-audit** | "Audit my résumé." | Check claims against the history, plus quality, consistency, ATS readability, and confidentiality. Report findings by severity (high, medium, low) with fixes. **Don't edit unless asked.** No ATS scores or guarantees. |
| **career-gap-analysis** | "What am I missing for senior research engineer roles?" | Compare demonstrated competencies to targets. Separate *underrepresented* skills (have it, but it isn't shown) from *knowledge gaps* and *experience gaps*. Recommend prioritized projects and resources. |
| **resume-build** | "Compile my résumé and check it." | Detect the engine, compile, inspect the log, check the page count and text extraction, and report the PDF path and what was actually validated. |

### Onboarding (first session)

If the person is new, interview them one role at a time: dates, scope, the 3–5 things they're
proudest of, the numbers they know and where those numbers come from, and what is
confidential. Write to `career-history.md` as you go. Then ask about `profile.md` preferences.
If they have an existing résumé, read it first and use it to seed the history. Mark everything
taken from it as `[reported]`.

## End every session with a summary

List the files you changed, the entries you added or updated (by ID), any claims you softened
or left out and why, open questions, and validation results. Remind the person to review the
diff. Do not commit unless asked.
