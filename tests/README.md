# Test suite (`tests/`)

All tests use Python's built-in `unittest` framework — no external packages and no network access.

## Run all tests

```sh
python3 -m unittest discover -s tests
```

## What each test file covers

| File | What it tests |
|---|---|
| `test_repository.py` | Skill frontmatter, `.agents/skills` symlink, `framework.json` completeness, markdown link resolution, script mentions, and LaTeX macro consistency |
| `test_build_resume.py` | LaTeX log parsing, build output isolation in `build/`, `--write` protection, page limits, and fallback engines (engine tests skip when no TeX engine is installed) |
| `test_new_application.py` | Slug generation, atomic folder creation, collision safety, and untrusted JD headers |
| `test_sync_framework.py` | Protected-path enforcement, symlink safety, three-way status classification, `--take`, and `--seen` |
| `test_job_search.py` | Workspace setup, hook generation (Claude Code, Cursor, Codex), job discovery, and end-to-end record + Obsidian vault sync |
| `test_submit_guard.py` | Submit-guard rules, Workday focused-skills Enter exception, LinkedIn/autofill blocks, fail-closed errors, and Claude Code / Cursor / Codex hook protocols |
| `test_browser_fill.py` | Guarded CDP fill CLI (`pages`, `open`, `snapshot`, `click`, `type`, `press-key`, `upload`, `read-back`, `eval`) against a local mock CDP server, plus optional headless Chrome end-to-end check |
| `test_job_search_core.py` | Built-in `prefs_yaml`, `posting_time`, `gate`, `apply_queue`, `tracker_csv`, `mock_inbox`, `sync_status`, `upload_guard`, `launch_chrome`, `run_state`, `notify`, and `writecheck` |
