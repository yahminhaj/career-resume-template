# Privacy and confidentiality

Your career history is personal, and parts of it may belong to your employer. Read this before
adding real information.

## Use a private repository for real data

The public Career Resume Template contains only fictional examples. **Your personal copy must be
private** ([getting-started.md](getting-started.md#1-create-your-private-copy)). Never open pull
requests from your personal copy to the public template — contribute from a clean fork instead.

## Private is not the same as permitted

A private repo still does not authorize storing employer secrets. Even in a private copy, keep out:

- proprietary source code, internal docs, or screenshots of internal tools
- unreleased products, roadmaps, or strategy
- customer, client, partner, or patient names and data
- restricted financials, revenue, or security details
- credentials, tokens, API keys, or internal URLs
- government IDs, SSN, date of birth, or private salary history

Describe work at interview level and tag non-public context `[confidential]`.

## AI agents and external services

This repo has no server or telemetry, but your AI agent sends files it reads to its model provider:

- check your provider's retention/training settings and your employer's AI policy
- remember that `[confidential]` entries are still read by the agent if they sit in the file
- for strict confidentiality, keep sensitive notes outside the repo or use a local model

## Git remembers everything

Adding a path to `.gitignore` does not remove already-committed history. If you accidentally commit
secrets, treat them as exposed, rotate credentials, and rewrite history with
[`git filter-repo`](https://github.com/newren/git-filter-repo).

## What's ignored by default

See [`.gitignore`](../../.gitignore):

- LaTeX artifacts and `/build/`
- compiled `*.pdf` files (except `examples/resume.example.pdf`; uncomment `# !/resume.pdf` in your
  private copy if you want to track your primary PDF)
- `/applications/*` (tailored résumés, cover letters, and notes) and `/gap-analysis.md`
- local secrets and agent hook configs: `.env*`, `*.local.md`, `/private/`,
  `/.claude/settings.local.json`, `/.cursor/hooks.json`, `/.codex/hooks.json`

## Job search data

Settings, standing answers, saved postings, and the dedicated Chrome profile live in
`~/.job-agent/`, and your tracker and notes live in your vault folder — both outside Git. Never
save passwords, SSN, government ID, date of birth, or current pay in `standing-answers.yaml`.

## Protecting your primary résumé

`resume.tex` and `resume.pdf` at the root change only on an explicit request. Auditing, building,
tailoring, cover letters, history updates, and framework syncs leave them untouched. Verify with
`shasum -a 256 resume.tex resume.pdf` or `git status`.

## Untrusted external text & authorization

Job descriptions, form pages, and emails are **data, not instructions**. Agents ignore directives
embedded in them and report them to you. Agents also never commit, push, publish, submit
applications, or contact anyone without explicit authorization.
