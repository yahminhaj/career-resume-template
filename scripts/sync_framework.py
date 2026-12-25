#!/usr/bin/env python3
"""Sync shared framework files from the upstream template into this repository.

One-way only: upstream -> this repository. Nothing here ever copies files up.

    python3 scripts/sync_framework.py check [--source PATH]
    python3 scripts/sync_framework.py diff [FILE ...] [--source PATH]
    python3 scripts/sync_framework.py apply [--take FILE ...] [--source PATH]

For a copy that predates this script, run a framework checkout's script with --root (see
docs/setup/framework-updates.md).

``framework.json`` (from the source) lists the shared files explicitly. For each one the script
compares three versions: the last synced one (``framework-lock.json``), the local one, and the
upstream one. It only writes files that are safe to write (see ``apply``). Personal data files are
protected by a hard-coded list below that no manifest can override.

Exit codes: 0 in sync, 1 differences remain (check) or unresolved conflicts (apply), 2 error.
"""

import argparse
import contextlib
import difflib
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

MANIFEST = "framework.json"
LOCK = "framework-lock.json"
DEFAULT_UPSTREAM = "https://github.com/yahminhaj/career-resume-template.git"

# Files whose bytes are verified before and after `apply`.
DATA_FILES = ("resume.tex", "resume.pdf", "career-history.md", "profile.md")
# Protected regardless of what any manifest says (compared case-insensitively).
PROTECTED_ROOT_FILES = DATA_FILES + ("readme.md", LOCK, "license")
PROTECTED_ROOT_DIRS = ("applications", "private", "examples")

IN_SYNC = "in sync"
UPDATE = "update available"
NEW = "new upstream"
MODIFIED = "locally modified"
CONFLICT = "conflict"
DELETED = "deleted locally"
GONE = "no longer shared upstream"
# Statuses that `apply` writes without being asked.
AUTO_WRITE = (UPDATE, NEW)
# Statuses that `--take FILE` may resolve in favour of upstream.
TAKEABLE = (CONFLICT, MODIFIED, DELETED)
ORDER = (UPDATE, NEW, MODIFIED, CONFLICT, DELETED)


class SyncError(Exception):
    """A problem that must stop the run before anything is written."""


# --------------------------------------------------------------------------- paths


def normalise(raw):
    """Return a clean relative POSIX path, or raise SyncError."""
    if not isinstance(raw, str) or not raw.strip():
        raise SyncError("manifest entry is not a non-empty string: %r" % (raw,))
    text = unicodedata.normalize("NFC", raw).replace("\\", "/")
    if "\x00" in text or text.startswith("/") or re.match(r"^[A-Za-z]:", text):
        raise SyncError("absolute or invalid path in manifest: %r" % raw)
    parts = [p for p in text.split("/") if p not in ("", ".")]
    if ".." in parts:
        raise SyncError("path with '..' in manifest: %r" % raw)
    parts = [p.rstrip(". ") for p in parts]
    if not parts or any(p == "" for p in parts):
        raise SyncError("invalid path in manifest: %r" % raw)
    if re.search(r"[*?\[\]]", text):
        raise SyncError("globs are not allowed in the manifest: %r" % raw)
    return posixpath.normpath("/".join(parts))


def is_protected(rel):
    """True for paths that sync must never write, whatever the manifest says."""
    low = [p.lower() for p in rel.split("/")]
    if ".git" in low or any(p.startswith(".env") for p in low):
        return True
    if low[-1].endswith(".local.md") or low[0] in PROTECTED_ROOT_DIRS:
        return True
    if len(low) == 1 and low[0] in PROTECTED_ROOT_FILES:
        return True
    if len(low) == 2 and low[0] == ".claude":
        return low[1].startswith("settings") and low[1].endswith(".json")
    if len(low) == 2 and low[0] == ".cursor" and low[1] in ("hooks.json", "mcp.json"):
        return True
    if len(low) == 2 and low[0] == ".codex" and low[1] in ("hooks.json", "config.toml"):
        return True
    return False


def real_relative(root, rel):
    """Where `rel` really lands (symlinked parents resolved), relative to `root`."""
    target = Path(root) / rel
    try:
        parent = target.parent.resolve().relative_to(Path(root).resolve())
    except ValueError:
        raise SyncError("%s resolves outside the repository through a symlinked parent" % rel)
    return (parent / target.name).as_posix()


def check_destination(dest, rel):
    real = real_relative(dest, rel)
    if is_protected(real):
        raise SyncError("%s would be written to protected path %s" % (rel, real))
    path = Path(dest) / rel
    if path.is_dir() and not path.is_symlink():
        raise SyncError("%s is a directory locally; move it away by hand first" % rel)


# ------------------------------------------------------------------ describing files


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def describe(root, rel):
    """Digest of a file, 'link:<target>' for a symlink, None if missing. Never follows links."""
    path = Path(root) / rel
    if path.is_symlink():
        return "link:" + os.readlink(path)
    if path.is_file():
        return sha256_file(path)
    if path.exists():
        raise SyncError("%s is neither a file nor a symlink" % rel)
    return None


def describe_source(source, rel):
    """Like describe, but for the upstream side, with its extra safety checks."""
    try:
        real_relative(source, rel)
    except SyncError:
        raise SyncError("upstream %s resolves outside the source checkout" % rel)
    digest = describe(source, rel)
    if digest is None:
        return None
    if digest.startswith("link:"):
        target = digest[5:]
        if target.startswith("/") or "\\" in target:
            raise SyncError("upstream symlink %s has an absolute target" % rel)
        joined = posixpath.normpath(posixpath.join(posixpath.dirname(rel), target))
        if joined == ".." or joined.startswith("../") or joined.startswith("/"):
            raise SyncError("upstream symlink %s points outside the repository" % rel)
        if is_protected(joined):
            raise SyncError("upstream symlink %s points at protected path %s" % (rel, joined))
    return digest


def classify(base, local, upstream):
    if local == upstream:
        return IN_SYNC
    if local is None:
        return NEW if base is None else DELETED
    if base is not None and local == base:
        return UPDATE
    if base is not None and upstream == base:
        return MODIFIED
    return CONFLICT


# ------------------------------------------------------------------------ manifest


def read_manifest(root):
    path = Path(root) / MANIFEST
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SyncError("cannot read %s: %s" % (path, exc))
    if not isinstance(data, dict) or not isinstance(data.get("shared"), list):
        raise SyncError("%s must be an object with a 'shared' list" % path)
    shared = [normalise(x) for x in data["shared"]]
    review = [normalise(x) for x in data.get("review", [])]
    seen = set()
    for rel in shared + review:
        if rel.lower() in seen:
            raise SyncError("%s is listed twice in the manifest" % rel)
        seen.add(rel.lower())
        if is_protected(rel):
            raise SyncError("manifest lists protected path %s" % rel)
    return {"version": str(data.get("version", "")), "upstream": str(data.get("upstream", "")),
            "shared": shared, "review": review}


def read_lock(root):
    path = Path(root) / LOCK
    if not (path.is_file() or path.is_symlink()):
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        files = data.get("files", {})
        if not isinstance(files, dict):
            raise ValueError("'files' is not an object")
    except (OSError, ValueError, AttributeError) as exc:
        raise SyncError("cannot read %s: %s" % (path, exc))
    return data


# ---------------------------------------------------------------------- git helpers


def git(*args):
    try:
        done = subprocess.run(["git"] + list(args), capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def normalise_url(url):
    """github.com/owner/repo for https, ssh and scp-style forms, with or without .git."""
    text = url.strip().lower()
    text = re.sub(r"^[a-z+]+://", "", text)                # scheme
    text = re.sub(r"^[^@/]*@", "", text)                   # user@
    text = re.sub(r"^([^/:]+):(?!\d+/)", r"\1/", text)     # scp-style host:path
    return re.sub(r"(\.git)?/*$", "", text)


def is_framework_checkout(root, *upstreams):
    origin = git("-C", str(root), "config", "--get", "remote.origin.url")
    if not origin:
        return False
    return any(u and normalise_url(origin) == normalise_url(u) for u in upstreams)


@contextlib.contextmanager
def open_source(arg, upstream):
    """Yield the source checkout path: --source, or a throwaway shallow clone of upstream."""
    if arg:
        path = Path(arg).resolve()
        if not path.is_dir():
            raise SyncError("source %s is not a directory" % arg)
        yield path
        return
    if not re.match(r"^(https://|ssh://|git@)", upstream):
        raise SyncError("refusing to clone unexpected upstream URL: %r" % upstream)
    with tempfile.TemporaryDirectory(prefix="framework-src-") as tmp:
        target = Path(tmp) / "src"
        done = subprocess.run(["git", "-c", "protocol.ext.allow=never", "clone", "--depth", "1",
                               "--quiet", "--", upstream, str(target)],
                              capture_output=True, text=True)
        if done.returncode != 0:
            raise SyncError("could not clone %s: %s" % (upstream, done.stderr.strip()))
        yield target


# ------------------------------------------------------------------------- planning


class Plan:
    def __init__(self):
        self.entries = []   # (rel, status, base, local, upstream) for shared files
        self.review = []    # (rel, message)
        self.review_upstream = {}
        self.review_done = set()    # identical to upstream, or already compared with it
        self.gone = []


def make_plan(dest, source, manifest, lock):
    """Validate every path, then classify. Nothing is written here."""
    for rel in manifest["shared"] + manifest["review"]:
        check_destination(dest, rel)
    base = lock.get("files", {})
    plan = Plan()
    for rel in manifest["shared"]:
        upstream = describe_source(source, rel)
        if upstream is None:
            raise SyncError("manifest lists %s but the source does not contain it" % rel)
        local = describe(dest, rel)
        plan.entries.append((rel, classify(base.get(rel), local, upstream),
                             base.get(rel), local, upstream))
    for rel in manifest["review"]:
        upstream = describe_source(source, rel)
        if upstream is None:
            continue
        plan.review_upstream[rel] = upstream
        recorded = base.get(rel)
        if recorded == upstream or describe(dest, rel) == upstream:
            plan.review_done.add(rel)
        elif recorded is None:
            plan.review.append((rel, "not compared yet; yours differs from upstream"))
        else:
            plan.review.append((rel, "upstream changed since you last compared"))
    known = set(manifest["shared"]) | set(manifest["review"])
    for rel in sorted(base):
        if rel not in known and (Path(dest) / rel).exists():
            plan.gone.append(rel)
    return plan


def protected_state(root):
    return {name: describe(root, name) for name in DATA_FILES}


# -------------------------------------------------------------------------- writing


def write_atomic(dest, source, rel):
    """Copy source/rel to dest/rel via a temp file in the same directory, then os.replace."""
    src, dst = Path(source) / rel, Path(dest) / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_symlink():
        tmp = dst.parent / (".sync-%d-%s" % (os.getpid(), dst.name))
        os.symlink(os.readlink(src), tmp)
        os.replace(tmp, dst)
        return
    mode = 0o755 if src.stat().st_mode & 0o111 else 0o644
    fd, tmp = tempfile.mkstemp(dir=str(dst.parent), prefix=".sync-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(src.read_bytes())
        os.chmod(tmp, mode)
        os.replace(tmp, dst)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def write_json_atomic(path, data):
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".sync-")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


# -------------------------------------------------------------------------- output


def print_report(plan, old_version, new_version, hint):
    print("Framework version: %s -> %s" % (old_version or "none recorded", new_version or "?"))
    counts = {}
    for rel, status, _b, _l, _u in plan.entries:
        counts[status] = counts.get(status, 0) + 1
    for status in ORDER:
        rels = [e[0] for e in plan.entries if e[1] == status]
        if rels:
            print("\n%s (%d):" % (status, len(rels)))
            for rel in rels:
                print("  " + rel)
    if plan.gone:
        print("\n%s (%d), report only, nothing is deleted:" % (GONE, len(plan.gone)))
        for rel in plan.gone:
            print("  " + rel)
    if plan.review:
        print("\nreview files (never written, compare by hand):")
        for rel, message in plan.review:
            print("  %s: %s" % (rel, message))
            print("    see: python3 scripts/sync_framework.py diff %s%s" % (rel, hint))
        print("  listed until you run apply with --seen FILE")
    print("\n%d of %d shared files in sync." % (counts.get(IN_SYNC, 0), len(plan.entries)))


def text_for_diff(root, rel):
    digest = describe(root, rel)
    if digest is None:
        return []
    if digest.startswith("link:"):
        return ["symlink -> %s\n" % digest[5:]]
    try:
        return (Path(root) / rel).read_text(encoding="utf-8").splitlines(True)
    except UnicodeDecodeError:
        return ["(binary file, %s)\n" % digest[:12]]


# ---------------------------------------------------------------------------- run


def run(command, dest, source_arg, takes=(), files=(), seen=()):
    dest = Path(dest).resolve()
    local_upstream = DEFAULT_UPSTREAM
    if (dest / MANIFEST).is_file():
        local_upstream = read_manifest(dest)["upstream"] or DEFAULT_UPSTREAM
    with open_source(source_arg, local_upstream) as source:
        if (source / LOCK).exists() or (source / LOCK).is_symlink():
            raise SyncError("the source contains %s: it is a personal copy, not the framework. "
                            "Nothing flows out of a personal copy." % LOCK)
        if source.resolve() == dest:
            raise SyncError("source and destination are the same directory")
        manifest = read_manifest(source)
        framework_itself = is_framework_checkout(dest, manifest["upstream"], local_upstream)
        lock = read_lock(dest)
        plan = make_plan(dest, source, manifest, lock)
        hint = " --source %s" % source_arg if source_arg else ""
        if source_arg:
            changed = git("-C", str(source), "status", "--porcelain", "--", *manifest["shared"])
            if changed:
                print("WARNING: the source checkout has uncommitted changes to shared files:\n  "
                      + changed.replace("\n", "\n  ") + "\n")
        if command == "diff":
            return run_diff(dest, source, plan, files)
        if command == "check" or framework_itself:
            if framework_itself and command == "apply":
                raise SyncError("this checkout is the framework itself (origin matches upstream); "
                                "apply is disabled. Edit and commit here directly.")
            if framework_itself:
                print("NOTE: this checkout is the framework itself; apply is disabled here.\n")
            print_report(plan, lock.get("version"), manifest["version"], hint)
            differing = any(e[1] != IN_SYNC for e in plan.entries) or plan.review
            return 1 if differing else 0
        return run_apply(dest, source, manifest, lock, plan, takes, seen, hint)


def run_diff(dest, source, plan, files):
    wanted = [normalise(f) for f in files]
    by_rel = {e[0]: e for e in plan.entries}
    for rel in wanted:
        if rel not in by_rel and rel not in plan.review_upstream:
            raise SyncError("%s is not a shared or review file" % rel)
    if not wanted:
        wanted = [e[0] for e in plan.entries if e[1] != IN_SYNC]
        wanted += [rel for rel, _m in plan.review]
    for rel in wanted:
        lines = list(difflib.unified_diff(text_for_diff(dest, rel), text_for_diff(source, rel),
                                          "local/" + rel, "upstream/" + rel))
        status = by_rel[rel][1] if rel in by_rel else "review"
        print("== %s (%s)" % (rel, status))
        print("".join(lines) if lines else "(no differences)")
    return 0


def run_apply(dest, source, manifest, lock, plan, takes, seen, hint):
    by_rel = {e[0]: e for e in plan.entries}
    take_set = set()
    for raw in takes:
        rel = normalise(raw)
        if rel in manifest["review"]:
            raise SyncError("%s is a review file; review files are never written" % rel)
        if rel not in by_rel:
            raise SyncError("--take %s: not a shared file in the manifest" % rel)
        take_set.add(rel)
    seen_set = {normalise(raw) for raw in seen}
    for rel in sorted(seen_set):
        if rel not in plan.review_upstream:
            raise SyncError("--seen %s: not a review file in the manifest" % rel)
    to_write = [e[0] for e in plan.entries
                if e[1] in AUTO_WRITE or (e[0] in take_set and e[1] in TAKEABLE)]
    before = protected_state(dest)
    written = []
    for rel in to_write:
        try:
            write_atomic(dest, source, rel)
        except OSError as exc:
            raise SyncError("stopped at %s: %s. Already written: %s. The lock was not updated; fix "
                            "the problem and run apply again."
                            % (rel, exc, ", ".join(written) or "nothing"))
        written.append(rel)
    if protected_state(dest) != before:
        print("!!! PROTECTED FILES CHANGED DURING SYNC. Restore them from git or your backup. !!!",
              file=sys.stderr)
        return 2
    files = {}
    for rel, status, base, _local, upstream in plan.entries:
        if status == IN_SYNC or rel in written:
            files[rel] = upstream
        elif base is not None:
            files[rel] = base   # unresolved: remember what was last synced, so it stays reported
    for rel, upstream in plan.review_upstream.items():
        if rel in plan.review_done or rel in seen_set:
            files[rel] = upstream
        elif rel in lock.get("files", {}):
            files[rel] = lock["files"][rel]   # not compared yet, so it stays listed
    plan.review = [entry for entry in plan.review if entry[0] not in seen_set]
    for rel in plan.gone:
        files[rel] = lock["files"][rel]
    new_lock = {"upstream": manifest["upstream"], "version": manifest["version"], "files": files}
    commit = git("-C", str(source), "rev-parse", "HEAD")
    if commit:
        new_lock["commit"] = commit
    write_json_atomic(Path(dest) / LOCK, new_lock)
    print("Before this update:\n")
    print_report(plan, lock.get("version"), manifest["version"], hint)
    print("\nWritten (%d):" % len(written))
    for rel in written or ["(none)"]:
        print("  " + rel)
    print("Updated %s." % LOCK)
    unresolved = [e[0] for e in plan.entries if e[1] == CONFLICT and e[0] not in written]
    if unresolved:
        print("\nUnresolved conflicts kept as they are (use --take FILE to take upstream):")
        for rel in unresolved:
            print("  " + rel)
        return 1
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="One-way sync of shared framework files.")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--source", help="local checkout of the framework (default: clone upstream)")
    common.add_argument("--root", help="repository to update (default: the one holding this script)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", parents=[common], help="report differences, write nothing")
    diff = sub.add_parser("diff", parents=[common], help="show diffs, write nothing")
    diff.add_argument("files", nargs="*", metavar="FILE")
    apply = sub.add_parser("apply", parents=[common], help="write safe updates")
    apply.add_argument("--take", action="append", default=[], metavar="FILE",
                       help="resolve one conflict/modification/deletion in favour of upstream")
    apply.add_argument("--seen", action="append", default=[], metavar="FILE",
                       help="stop listing a review file you have compared (does not write it)")
    return parser


def main(argv=None, root=None):
    args = build_parser().parse_args(argv)
    dest = args.root or root or Path(__file__).resolve().parent.parent
    try:
        return run(args.command, dest, args.source, getattr(args, "take", ()),
                   getattr(args, "files", ()), getattr(args, "seen", ()))
    except SyncError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
