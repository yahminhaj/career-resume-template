# Scripts

Every helper script uses **Python 3.9+ standard library only** — no `pip install` needed. Every
résumé workflow also works by hand without running scripts.

## Top-level scripts

| Script | Purpose | Example |
|---|---|---|
| `scripts/build_resume.py` | Compiles a `.tex` résumé into `build/`, validates log errors, overfull boxes, page count, text extraction, and bounds; copies PDF beside source only with `--write` | `python3 scripts/build_resume.py resume.tex` |
| `scripts/new_application.py` | Atomically creates `applications/<company>-<role>/` with `job-description.md`, a copy of `resume.tex`, and `tailoring-notes.md`; never overwrites or touches root `resume.tex` | `python3 scripts/new_application.py "Fernway Energy" "Senior ML Engineer"` |
| `scripts/sync_framework.py` | One-way framework sync (`check`, `diff`, `apply`) from the upstream template into your personal copy; personal files are hard-coded protected | `python3 scripts/sync_framework.py check` |

## Job-search pipeline (`scripts/job_search/`)

Self-contained job discovery, deterministic filtering, cross-agent guarded browser filling, PDF
upload verification, written-answer checks, and CSV/Obsidian/Gmail tracking.

See [scripts/job_search/README.md](job_search/README.md) for the full folder map and commands.
