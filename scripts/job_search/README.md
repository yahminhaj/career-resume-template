# Job-search scripts (`scripts/job_search/`)

Self-contained job-search pipeline — pure Python 3.9+ standard library, no external plugin
required. Core pipeline modules and ATS notes are adapted from `azizu06/job-agent` (MIT License;
auto-submit, everyday-Chrome control, and password automation are intentionally omitted).

## Layout

```text
scripts/job_search/
├── common.py                 Shared paths (~/.job-agent) and local module loader
├── setup_workspace.py        Creates ~/.job-agent, vault files, and Claude/Cursor/Codex hooks
├── discover.py               Scans public Greenhouse, Ashby, Lever, GitHub lists, and Amazon
├── record.py                 Updates queue.json, tracker.csv, and Obsidian notes together
├── sync_vault.py             Syncs tracker.csv <-> Obsidian Applications/*.md notes
├── browser/                  Dedicated Chrome + guarded form filling
│   ├── launch_chrome.py      Launches isolated Chrome profile on port 9333
│   ├── submit_guard.py       Cross-agent submit guard (Claude, Cursor, Codex hooks + Python API)
│   ├── browser_fill.py       Guarded CDP browser-fill CLI usable by any agent
│   └── upload_guard.py       SHA-256 PDF gate stamp & upload verifier
├── core/                     Deterministic filtering, queue, tracker, email & prose helpers
│   ├── prefs_yaml.py         YAML reader for preferences.yaml & standing-answers.yaml
│   ├── posting_time.py       ISO/ObjectId timestamp & scan checkpoint helpers
│   ├── gate.py               12-rule deterministic job filter
│   ├── apply_queue.py        Application queue state machine
│   ├── tracker_csv.py        CSV tracker, receipt reconcile & audit
│   ├── mock_inbox.py         Local JSON inbox adapter & receipt matcher
│   ├── sync_status.py        Reply classifier (Interview/Assessment/Offer/Rejected)
│   ├── run_state.py          Run lock, screen-lock check, run log & banners
│   ├── notify.py             Optional macOS / ntfy / Slack alerts
│   └── writecheck.py         Written-answer & cover-letter AI-tell / length / cross-form check
└── templates/                Starter configs copied to ~/.job-agent/ and your vault
```

## Common commands

```sh
# 1. One-time workspace + cross-agent hook setup
python3 scripts/job_search/setup_workspace.py --vault ~/Documents/JobSearch
python3 scripts/job_search/setup_workspace.py --check

# 2. Discover & filter postings
python3 scripts/job_search/discover.py boards
python3 scripts/job_search/discover.py scan
python3 scripts/job_search/core/gate.py --prefs ~/.job-agent/profile/preferences.yaml \
  --scan ~/.job-agent/state/scan-latest.json --tracker ~/Documents/JobSearch/tracker.csv \
  --queue ~/.job-agent/state/queue.json --report

# 3. Stamp a checked résumé PDF before uploading
python3 scripts/job_search/browser/upload_guard.py stamp \
  --pdf /abs/path/Resume.pdf --out /abs/path/gate.json -- \
  python3 scripts/build_resume.py resume.tex

# 4. Launch isolated Chrome and fill through the guarded CLI
python3 scripts/job_search/browser/launch_chrome.py
python3 scripts/job_search/browser/browser_fill.py open --url https://jobs.example.com/apply
python3 scripts/job_search/browser/browser_fill.py snapshot --page <ID>
python3 scripts/job_search/browser/browser_fill.py type --page <ID> --uid e3 --text "Jordan Rivera" --clear
python3 scripts/job_search/browser/browser_fill.py upload --page <ID> --uid e9 --pdf /abs/path/Resume.pdf --stamp /abs/path/gate.json
python3 scripts/job_search/browser/browser_fill.py read-back --page <ID>

# 5. Check written answers or cover letters before pasting
python3 scripts/job_search/core/writecheck.py check answer.txt --max-chars 1000

# 6. Record & sync vault / email replies
python3 scripts/job_search/record.py '{"company":"Fernway","role":"ML Engineer","req_id":"123","status":"Ready"}'
python3 scripts/job_search/sync_vault.py
```

For full safety details, see [docs/job-search/submit-guard.md](../../docs/job-search/submit-guard.md).
