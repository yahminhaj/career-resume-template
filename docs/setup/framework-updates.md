# Framework updates

Your personal repository started as a copy of Career Resume Template. You can pull improvements to
shared files (skills, docs, scripts, tests, `AGENTS.md`) without risking your own career data.

Updates only flow one way: upstream framework → your copy. Nothing personal is ever sent back.

## What is shared vs. yours

`framework.json` lists every shared file by exact path (no wildcards):

- **Shared:** `AGENTS.md`, `CLAUDE.md`, the eight skills in `.claude/skills/`, the `.agents/skills`
  symlink, everything under `docs/`, `scripts/`, and `tests/`, and `framework.json`.
- **Review only:** `.gitignore` and `.vscode/*`. Sync reports changes and never overwrites them.
- **Yours (hard-coded protected in `scripts/sync_framework.py`):** `resume.tex`, `resume.pdf`,
  `career-history.md`, `profile.md`, root `README.md`, `LICENSE`, `framework-lock.json`,
  `applications/`, `private/`, `examples/`, `.env*`, `*.local.md`, `.git/`,
  `.claude/settings*.json`, `.cursor/hooks.json`, `.cursor/mcp.json`, `.codex/hooks.json`,
  and `.codex/config.toml`.

## Commands

Run from your repository root (Python 3.9+ and Git only):

```sh
python3 scripts/sync_framework.py check              # report only
python3 scripts/sync_framework.py diff [FILE ...]    # inspect differences
python3 scripts/sync_framework.py apply              # write safe updates
python3 scripts/sync_framework.py apply --take FILE  # accept upstream for a conflict
python3 scripts/sync_framework.py apply --seen FILE  # mark a review file compared
```

Add `--source /path/to/framework` to sync from a local checkout instead of a temporary clone.
Exit codes: `0` in sync, `1` differences/conflicts remain, `2` error.

## Statuses

| Status | Meaning | What `apply` does |
|---|---|---|
| `in sync` | Identical to upstream | Nothing |
| `update available` | Upstream changed; yours did not | Writes it |
| `new upstream` | Added upstream | Writes it |
| `locally modified` | Yours changed; upstream did not | Keeps yours |
| `conflict` | Both changed (or no lock record) | Keeps yours and reports |
| `deleted locally` | You removed it | Keeps it deleted |
| `no longer shared upstream` | Removed or moved upstream | Reports only; never deletes |

After applying, review `git diff`, run `python3 -m unittest discover -s tests`, and commit
`framework-lock.json` along with the updates.

## Contributing back from a personal copy

Never copy files directly from your private copy into the public template. Instead, check out a
clean fork, recreate the improvement generically with fictional data, inspect the full diff for
anything personal, and open a PR there. `sync_framework.py` refuses any source containing
`framework-lock.json`.
