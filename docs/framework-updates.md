# Framework updates

Your repository started as a copy of the career-resume-template framework. The framework keeps
improving (skills, docs, scripts). This page explains how to pull those improvements into your
personal copy without risking your own data.

Updates only ever flow one way: framework to your copy. Nothing is sent back.

## What is shared and what is yours

`framework.json` lists the shared files by name. There are no wildcards. Roughly:

- **Shared:** `AGENTS.md`, `CLAUDE.md`, the eight skills in `.claude/skills/`, the `.agents/skills`
  symlink, everything in `docs/`, `scripts/` and `tests/`, and `framework.json` itself.
- **Review only:** `.gitignore` and the `.vscode/` files. Each repository has its own. The sync
  tells you when the framework version changed. It never writes them.
- **Yours, never touched:** `resume.tex`, `resume.pdf`, `career-history.md`, `profile.md`,
  `README.md`, `LICENSE`, `framework-lock.json`, anything in `applications/`, `private/` or
  `examples/`, any `.env*` or `*.local.md` file, `.git/`, and `.claude/settings*.json`.

The "yours" list is hard-coded in `scripts/sync_framework.py`. Even a manifest that lists one of
those files is rejected before anything is written.

## Commands

Run them from your repository root. Python 3.9+ and git are all you need.

```
python3 scripts/sync_framework.py check            # report only
python3 scripts/sync_framework.py diff [FILE ...]  # show the differences
python3 scripts/sync_framework.py apply            # write the safe updates
python3 scripts/sync_framework.py apply --take docs/privacy.md
```

By default the script makes a shallow clone of the upstream repository into a temporary folder and
deletes it afterwards. To use a checkout you already have, add `--source /path/to/framework`.

`check` and `diff` change nothing. `apply` writes only what is safe and lists exactly which files it
wrote. Exit code 0 means in sync, 1 means differences remain (or conflicts after `apply`), 2 means
an error. The whole plan is checked before the first write. If a disk error stops `apply` partway,
it lists what it had written; run it again to finish.

## Reading the statuses

The sync compares three versions of each shared file: the one from the last sync (recorded in
`framework-lock.json`), yours, and the framework's.

| Status | Meaning | What `apply` does |
| --- | --- | --- |
| in sync | Same as the framework. | Nothing. |
| update available | You never changed it; the framework did. | Writes it. |
| new upstream | The framework added it. | Writes it. |
| locally modified | You changed it; the framework did not. | Keeps yours. |
| conflict | Both changed, or there is no record and they differ. | Keeps yours, reports every run. |
| deleted locally | You removed it. | Keeps it deleted. |
| no longer shared upstream | The framework stopped listing it. | Nothing. Never deletes. |

To resolve one file in favour of the framework, run `diff FILE` first, then
`apply --take FILE`. `--take` can be repeated. Your version is replaced, so commit or copy it first
if you want to keep it. A conflict is never adopted silently: it shows up again until you resolve it.

## Review files

For `.gitignore` and `.vscode/*` the sync says when yours needs comparing with the framework's and
gives the `diff` command. Copy over only what you want; it will not write them, even with `--take`.
The notice stays until you run `apply --seen FILE`, which records that you have compared it.

## First sync in a copy without a lock

A copy made before `framework-lock.json` existed has no record. Files identical to the framework
count as in sync. Files that differ show up as conflicts, because the script cannot tell who
changed them. Run `diff` on each one, take the framework version where yours is just old, and leave
the ones you changed on purpose. The first `apply` writes the lock.

If your copy predates this script, run it from a framework checkout and point it at your copy:

```
python3 /path/to/framework/scripts/sync_framework.py check --root /path/to/your-copy --source /path/to/framework
```

Then use `apply` in place of `check`, with `--take FILE` for each conflict you have reviewed. From
then on your copy has its own script.

## After applying

Review with `git diff` and run `python3 -m unittest discover -s tests`. Commit when you are happy.
`framework-lock.json` belongs in your repository's history. Your résumé and history files are
verified before and after every `apply`; if one changed, the script stops with exit code 2.

## Contributing an improvement that started in your copy

Never copy files from your copy up to the framework. They can carry personal data.

1. Make a clean checkout of the framework in a separate folder.
2. Rewrite the improvement there, generically, using fictional names and `example.com`.
3. Read the full diff (`git diff`) for anything personal: names, employers, metrics, paths.
4. Commit in the framework checkout (and open a pull request if you do not own it).
5. Back in your copy, run `check` with `--source` pointing at that checkout, then `apply`.

The sync refuses a source that contains `framework-lock.json`, so a personal copy can never be used
as a source by mistake.
