# Career history, résumés, and cover letters

Your facts live in `career-history.md`. Your style, target roles, and claim limits live in
`profile.md`. Everything else — `resume.tex`, tailored résumés, cover letters, and written form
answers — is selected and formatted from those two files.

## How it flows

1. **Capture facts** in `career-history.md` with stable IDs (`ORG-NN`, `PP-NN`, `PD-NN`),
   baselines, attribution, and disclosure tags (`[public]`, `[internal-ok]`, `[confidential]`).
2. **Maintain your primary résumé** in `resume.tex` (only updated when you explicitly ask) and
   validate it with `python3 scripts/build_resume.py resume.tex`.
3. **Target a role** in `applications/<company>-<role>/` with a tailored résumé, cover letter,
   and fact-checked claim notes — leaving the root résumé byte-for-byte unchanged.

## Guides in this folder

| Guide | What it covers |
|---|---|
| [career-history-guide.md](career-history-guide.md) | Structure, stable IDs, status/disclosure tags, voice-interview tips, and what never to store |
| [writing-standards.md](writing-standards.md) | Bullet rules, numbers, attribution, and cover-letter prose standards |
| [written-answers.md](written-answers.md) | Craft moves, AI-tell catalog, and cross-form rules for free-text answers and cover letters (with `writecheck.py`) |
| [latex-template.md](latex-template.md) | LaTeX macros, section reordering, fonts/margins/paper, engines, packages, and harmless log messages |
