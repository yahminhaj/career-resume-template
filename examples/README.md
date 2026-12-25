# Fictional example: Jordan Rivera

Everything in `examples/` belongs to a **fictional** engineer, Jordan Rivera, so you can see
what a complete setup looks like and try every workflow without using real personal data.

| File | What it demonstrates |
|---|---|
| `career-history.example.md` | Full history with stable IDs (`QH-NN`, `OL-NN`, `WU-NN`, `PP-01`, `PD-01`), `[verified]` / `[reported]` / `[estimate]` / `[ongoing]` / `[confidential]` / `[internal-ok]` tags, unused entries, and superseded claims |
| `profile.example.md` | Target roles, positioning, résumé & cover-letter preferences, claim limits, and confidentiality constraints |
| `job-description.example.md` | Fictional Senior ML Platform Engineer posting at Fernway Energy |
| `resume.example.pdf` | Compiled one-page PDF built from the template `resume.tex` |

## Try the workflows in a scratch copy

Never mix example data into your real personal repository. In a scratch clone:

```sh
cp examples/career-history.example.md career-history.md
cp examples/profile.example.md profile.md
```

Then ask your agent:

- "Tailor my résumé to `examples/job-description.example.md`."
- "Write a cover letter for `examples/job-description.example.md`."
- "Fact-check my résumé."
- "What am I missing for Staff ML Engineer roles?"
