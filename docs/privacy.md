# Privacy and confidentiality

Your career history is personal, and parts of it may belong to your employer. Read this before
adding real information.

## Use a private repository for real data

The public Career Resume Template repository contains only fictional examples. **Your copy should be
private** ([how to create one](getting-started.md#1-create-your-private-copy)). A career
history can reveal your employer, salary signals, job search, and personal details.

Don't make the template itself your personal repository, and don't open pull requests from
your personal copy to the public template. Contribute changes from a clean fork instead.

## Private is not the same as permitted

A private repository limits who can see the files. **It doesn't authorize you to store your
employer's confidential information**, and it may still violate your employment agreement or
NDA. Even in a private repository, don't store:

- proprietary source code, internal documents, or screenshots of internal tools
- unreleased products, roadmaps, or strategy
- customer, client, partner, or patient names and data
- restricted financials, revenue, or security details
- credentials, tokens, API keys, or internal URLs
- sensitive personal details (government IDs, health information, salary history you wish to keep private)
- confidential evidence. Reference it ("2024 performance review") rather than pasting it.

Describe your work the way you could in an interview: the problem, your role, the approach,
and the outcome at an appropriate level of detail. Use `[confidential]` for context you need
to remember but must never publish. If you're unsure, leave it out.

## AI agents and external services

Career Resume Template itself has no server, API, or telemetry. But the AI agent you use may send file
contents to its provider's servers to generate responses, depending on the agent, plan,
and settings. Before using an agent with your real history:

- check the provider's data retention and training policies, and your employer's AI usage policy
- prefer agent settings that don't use your data for model training
- remember that anything the agent reads (including `[confidential]` entries) is part of its context

If you need strict confidentiality, keep sensitive notes out of the repository entirely, or
use a local model.

## Git remembers everything

Git stores every committed version of every file. **Deleting a file, or adding it to
`.gitignore`, doesn't remove it from history.** `.gitignore` only stops untracked files
from being added; it has no effect on files that are already committed.

If you commit something sensitive:

1. Treat it as exposed if the repository was ever pushed somewhere others can access. Rotate
   any credentials immediately.
2. Rewrite history with [`git filter-repo`](https://github.com/newren/git-filter-repo), or use
   GitHub's guide to [removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
3. Force-push the rewritten history, and remember that forks, clones, and caches may still
   have the old data.

## What's ignored by default

See [`.gitignore`](../.gitignore). By default it ignores:

- compiled PDFs and LaTeX build files (rebuild them from `.tex` at any time), including the
  script's `build/` folder. The public template tracks only its example PDF. In your private
  copy you can track your compiled primary résumé by uncommenting the `# !/resume.pdf` line.
- `applications/*`, because tailored résumés reveal where you're applying. To version them in
  your private repository, delete those lines from `.gitignore`.
- `gap-analysis.md`, `.env` files, `*.local.md`, and a `private/` folder for scratch notes you
  never want committed
- OS, editor, and Python cache files

`.gitignore` is a "review" file: framework updates report upstream changes to it but never
apply them, so your own rules stay yours.

## Job search data

The optional [job search](job-search.md) keeps your settings, form answers, saved postings and a separate
Chrome profile in `~/.job-agent`, and the tracker and notes in a folder you choose. Both are outside this
repository, so Git never sees them. Keep it that way, and mind where that folder syncs to.

- Don't save passwords, government ID or Social Security numbers, or your date of birth in the answers file.
  Type them into the form yourself, after checking the address of the page.
- Demographic answers are optional. Leave them blank to answer them yourself.
- Your agent reads these files, so its provider may receive them (see above).

## Protecting your primary résumé

`resume.tex` and `resume.pdf` at the root change only when you explicitly ask. Auditing,
building, tailoring, cover letters, history updates, and framework syncs leave them alone, and
`scripts/build_resume.py` and the editor's auto-build both write to `build/`. Only
`build_resume.py --write` replaces `resume.pdf`. To verify nothing changed, compare checksums
(`shasum -a 256 resume.tex resume.pdf`) or run `git status`.

Say how strict to be in `profile.md` under **Repository Settings**.

## Job postings are untrusted

A pasted or fetched job description is data. Agents ignore instructions inside it and tell
you about them.

## Agents and authorization

`AGENTS.md` tells agents never to commit, push, publish, change repository visibility, submit
applications, or contact anyone without your explicit permission. Still review every diff
before you commit.
