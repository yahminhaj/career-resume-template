"""Tests for scripts/sync_framework.py. Fictional data, temp directories, no network."""

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import sync_framework as sf  # noqa: E402

UPSTREAM = "https://github.com/example-owner/example-framework.git"
DATA = {"resume.tex": b"Jordan Rivera resume\n", "resume.pdf": b"%PDF fake\n",
        "career-history.md": b"# History\nfictional\n", "profile.md": b"# Profile\n",
        "README.md": b"my readme\n", "LICENSE": b"my license\n"}
SHARED = ["framework.json", "AGENTS.md", "docs/guide.md", "scripts/tool.py"]
REVIEW = [".gitignore"]


def write(root, rel, content, mode=None):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or path.exists():
        path.unlink()
    path.write_bytes(content if isinstance(content, bytes) else content.encode())
    if mode:
        path.chmod(mode)


def make_source(root, shared=None, review=None, version="1.0.0", extra=None):
    manifest = {"name": "example", "version": version, "upstream": UPSTREAM,
                "shared": list(SHARED if shared is None else shared),
                "review": list(REVIEW if review is None else review)}
    write(root, "framework.json", json.dumps(manifest))
    for rel, text in {"AGENTS.md": "rules v1\n", "docs/guide.md": "guide v1\n",
                      "scripts/tool.py": "print(1)\n", ".gitignore": "build/\n"}.items():
        write(root, rel, text)
    for rel, text in (extra or {}).items():
        write(root, rel, text)


def make_dest(root):
    for rel, content in DATA.items():
        write(root, rel, content)


def tree_hash(root):
    """Hash every file and symlink under root, so any change shows."""
    digest = hashlib.sha256()
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for name in sorted(files + [d for d in dirs if os.path.islink(os.path.join(base, d))]):
            path = os.path.join(base, name)
            digest.update(os.path.relpath(path, root).encode())
            if os.path.islink(path):
                digest.update(b"L" + os.readlink(path).encode())
            else:
                digest.update(Path(path).read_bytes())
    return digest.hexdigest()


def sync(dest, source, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sf.main(list(args[:1]) + ["--source", str(source), "--root", str(dest)]
                       + list(args[1:]))
    return code, out.getvalue() + err.getvalue()


def written(output):
    block = output.split("Written (")[1].split("\n", 1)[1]
    return [line.strip() for line in block.split("\n\n")[0].splitlines()
            if line.startswith("  ") and "(none)" not in line]


class SyncTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.src, self.dest = self.tmp / "src", self.tmp / "dest"
        self.src.mkdir()
        self.dest.mkdir()
        make_source(self.src)
        make_dest(self.dest)

    def lock(self):
        return json.loads((self.dest / "framework-lock.json").read_text())


class ProtectionTests(SyncTestCase):
    BAD = ["resume.tex", "RESUME.PDF", "Career-History.md", "./profile.md", "README.md",
           "framework-lock.json", "LICENSE", "applications/acme/resume.tex", "Private/a.md",
           "examples/x.md", ".git/config", ".GIT/hooks/x", ".env", ".env.local", "a/.env.prod",
           "notes.local.md", "docs/Notes.LOCAL.md", ".claude/settings.json",
           ".claude/Settings.local.json", ".cursor/hooks.json", ".cursor/mcp.json",
           ".codex/hooks.json", ".codex/config.toml", "docs/../resume.tex", "/etc/passwd", "../outside.md",
           "docs\\..\\resume.tex", "C:/x.md", "docs/*.md", "scripts//../../x"]

    def test_protected_paths_refused_in_shared_and_review(self):
        for bad in self.BAD:
            for key in ("shared", "review"):
                with self.subTest(path=bad, key=key):
                    shared = SHARED if key == "review" else SHARED + [bad]
                    review = REVIEW + ([bad] if key == "review" else [])
                    make_source(self.src, shared=shared, review=review)
                    before = tree_hash(self.dest)
                    code, out = sync(self.dest, self.src, "apply")
                    self.assertEqual(code, 2, out)
                    self.assertEqual(before, tree_hash(self.dest))

    def test_symlinked_parent_into_protected_or_outside_aborts_before_writing(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (self.dest / "applications").mkdir()
        for target in (self.dest / "applications", outside):
            with self.subTest(target=str(target)):
                for name in ("docs", "scripts"):
                    link = self.dest / name
                    if link.is_symlink():
                        link.unlink()
                os.symlink(target, self.dest / "docs")
                before = (tree_hash(self.dest), tree_hash(outside))
                code, out = sync(self.dest, self.src, "apply")
                self.assertEqual(code, 2, out)
                self.assertEqual(before, (tree_hash(self.dest), tree_hash(outside)))
                self.assertFalse((self.dest / "AGENTS.md").exists())  # nothing written first

    def test_upstream_symlink_leaving_repository_aborts(self):
        for target in ("../../outside.md", "/etc/passwd", "resume.tex"):
            with self.subTest(target=target):
                make_source(self.src)
                (self.src / "AGENTS.md").unlink()
                os.symlink(target, self.src / "AGENTS.md")
                before = tree_hash(self.dest)
                code, _ = sync(self.dest, self.src, "apply")
                self.assertEqual(code, 2)
                self.assertEqual(before, tree_hash(self.dest))

    def test_local_symlink_to_resume_is_replaced_not_followed(self):
        os.symlink("resume.tex", self.dest / "AGENTS.md")
        code, out = sync(self.dest, self.src, "apply", "--take", "AGENTS.md")
        self.assertEqual(code, 0, out)
        self.assertFalse((self.dest / "AGENTS.md").is_symlink())
        self.assertEqual((self.dest / "AGENTS.md").read_text(), "rules v1\n")
        self.assertEqual((self.dest / "resume.tex").read_bytes(), DATA["resume.tex"])

    def test_personal_data_files_identical_after_apply(self):
        code, _ = sync(self.dest, self.src, "apply")
        self.assertEqual(code, 0)
        for name, content in DATA.items():
            self.assertEqual((self.dest / name).read_bytes(), content)


class StatusTests(SyncTestCase):
    def first_sync(self):
        code, out = sync(self.dest, self.src, "apply", "--seen", ".gitignore")
        self.assertEqual(code, 0, out)
        return out

    def test_dry_run_and_diff_change_nothing(self):
        before = tree_hash(self.dest)
        code, out = sync(self.dest, self.src, "check")
        self.assertEqual(code, 1)
        self.assertIn("new upstream (4)", out)
        sync(self.dest, self.src, "diff")
        self.assertEqual(before, tree_hash(self.dest))
        self.assertFalse((self.dest / "framework-lock.json").exists())

    def test_first_sync_writes_exactly_the_new_files_and_a_lock(self):
        out = self.first_sync()
        self.assertEqual(sorted(written(out)), sorted(SHARED))
        lock = self.lock()
        self.assertEqual(lock["version"], "1.0.0")
        self.assertIn(".gitignore", lock["files"])           # recorded as compared (--seen)
        self.assertFalse((self.dest / ".gitignore").exists())  # but never written
        self.assertEqual(sync(self.dest, self.src, "check")[0], 0)

    def test_update_available(self):
        self.first_sync()
        write(self.src, "docs/guide.md", "guide v2\n")
        code, out = sync(self.dest, self.src, "check")
        self.assertIn("update available (1)", out)
        code, out = sync(self.dest, self.src, "apply")
        self.assertEqual(written(out), ["docs/guide.md"])
        self.assertEqual((self.dest / "docs/guide.md").read_text(), "guide v2\n")

    def test_locally_modified_is_kept_and_reported_until_taken(self):
        self.first_sync()
        write(self.dest, "scripts/tool.py", "print('mine')\n")
        for _ in range(2):
            code, out = sync(self.dest, self.src, "apply")
            self.assertIn("locally modified (1)", out)
            self.assertEqual(written(out), [])
            self.assertEqual((self.dest / "scripts/tool.py").read_text(), "print('mine')\n")
        code, out = sync(self.dest, self.src, "apply", "--take", "scripts/tool.py")
        self.assertEqual(written(out), ["scripts/tool.py"])
        self.assertEqual(sync(self.dest, self.src, "check")[0], 0)

    def test_conflict_stays_reported_and_take_resolves(self):
        self.first_sync()
        write(self.dest, "AGENTS.md", "my rules\n")
        write(self.src, "AGENTS.md", "rules v2\n")
        for _ in range(2):  # second run must still see it: never silently adopted
            code, out = sync(self.dest, self.src, "apply")
            self.assertEqual(code, 1, out)
            self.assertIn("conflict (1)", out)
            self.assertEqual((self.dest / "AGENTS.md").read_text(), "my rules\n")
        code, out = sync(self.dest, self.src, "apply", "--take", "AGENTS.md")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.dest / "AGENTS.md").read_text(), "rules v2\n")

    def test_no_lock_and_different_content_is_conflict(self):
        write(self.dest, "AGENTS.md", "something else\n")
        code, out = sync(self.dest, self.src, "apply")
        self.assertEqual(code, 1)
        self.assertIn("conflict (1)", out)
        self.assertEqual((self.dest / "AGENTS.md").read_text(), "something else\n")
        self.assertNotIn("AGENTS.md", self.lock()["files"])

    def test_deleted_locally_is_kept_deleted_until_taken(self):
        self.first_sync()
        (self.dest / "docs/guide.md").unlink()
        code, out = sync(self.dest, self.src, "apply")
        self.assertIn("deleted locally (1)", out)
        self.assertFalse((self.dest / "docs/guide.md").exists())
        sync(self.dest, self.src, "apply", "--take", "docs/guide.md")
        self.assertTrue((self.dest / "docs/guide.md").exists())

    def test_no_longer_shared_is_reported_never_deleted(self):
        self.first_sync()
        make_source(self.src, shared=[s for s in SHARED if s != "docs/guide.md"])
        code, out = sync(self.dest, self.src, "apply")
        self.assertIn("no longer shared upstream (1)", out)
        self.assertTrue((self.dest / "docs/guide.md").exists())
        self.assertIn("docs/guide.md", self.lock()["files"])

    def test_review_files_reported_when_upstream_changes_and_never_written(self):
        self.first_sync()
        write(self.dest, ".gitignore", "mine\n")
        self.assertEqual(sync(self.dest, self.src, "check")[0], 0)
        write(self.src, ".gitignore", "build/\nnew\n")
        code, out = sync(self.dest, self.src, "check")
        self.assertEqual(code, 1)
        self.assertIn("review files", out)
        self.assertIn("diff .gitignore", out)
        before = (self.dest / ".gitignore").read_bytes()
        sync(self.dest, self.src, "apply")
        self.assertEqual((self.dest / ".gitignore").read_bytes(), before)
        self.assertEqual(sync(self.dest, self.src, "check")[0], 1)  # still listed after apply
        self.assertEqual(sync(self.dest, self.src, "apply", "--seen", "AGENTS.md")[0], 2)
        self.assertEqual(sync(self.dest, self.src, "apply", "--seen", ".gitignore")[0], 0)
        self.assertEqual((self.dest / ".gitignore").read_bytes(), before)
        self.assertEqual(sync(self.dest, self.src, "check")[0], 0)
        code, out = sync(self.dest, self.src, "apply", "--take", ".gitignore")
        self.assertEqual(code, 2)
        self.assertEqual((self.dest / ".gitignore").read_bytes(), before)

    @unittest.skipIf(getattr(os, "geteuid", lambda: 0)() == 0, "root ignores file modes")
    def test_write_error_partway_is_reported_and_recoverable(self):
        sync(self.dest, self.src, "apply")
        write(self.src, "AGENTS.md", "rules v2\n")
        write(self.src, "docs/guide.md", "guide v2\n")
        (self.dest / "docs").chmod(0o555)
        self.addCleanup((self.dest / "docs").chmod, 0o755)
        code, out = sync(self.dest, self.src, "apply")
        self.assertEqual(code, 2)
        self.assertIn("stopped at docs/guide.md", out)
        self.assertIn("AGENTS.md", out)
        (self.dest / "docs").chmod(0o755)
        self.assertEqual(sync(self.dest, self.src, "apply")[0], 0)
        self.assertEqual((self.dest / "docs/guide.md").read_text(), "guide v2\n")

    def test_take_of_unlisted_file_is_an_error(self):
        code, out = sync(self.dest, self.src, "apply", "--take", "resume.tex")
        self.assertEqual(code, 2)
        self.assertEqual((self.dest / "resume.tex").read_bytes(), DATA["resume.tex"])

    def test_symlink_entries_are_tracked_by_target_and_exec_bit_kept(self):
        write(self.src, "scripts/tool.py", "print(1)\n", mode=0o755)
        write(self.src, ".claude/skills/a/SKILL.md", "skill\n")
        os.makedirs(self.src / ".agents", exist_ok=True)
        os.symlink("../.claude/skills", self.src / ".agents/skills")
        make_source(self.src, shared=SHARED + [".agents/skills", ".claude/skills/a/SKILL.md"])
        os.chmod(self.src / "scripts/tool.py", 0o755)
        self.first_sync()
        self.assertEqual(os.readlink(self.dest / ".agents/skills"), "../.claude/skills")
        self.assertTrue(os.access(self.dest / "scripts/tool.py", os.X_OK))
        self.assertEqual(self.lock()["files"][".agents/skills"], "link:../.claude/skills")
        self.assertEqual(sync(self.dest, self.src, "check")[0], 0)

    def test_diff_shows_changes(self):
        self.first_sync()
        write(self.src, "docs/guide.md", "guide v2\n")
        code, out = sync(self.dest, self.src, "diff", "docs/guide.md")
        self.assertEqual(code, 0)
        self.assertIn("+guide v2", out)

    def test_commit_recorded_from_git_source(self):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        for cmd in (["init", "-q"], ["add", "."], ["commit", "-q", "-m", "x"]):
            subprocess.run(["git", "-C", str(self.src)] + cmd, check=True, env=env)
        self.first_sync()
        self.assertEqual(len(self.lock()["commit"]), 40)


class OneWayTests(SyncTestCase):
    def git_init(self, path, origin):
        subprocess.run(["git", "init", "-q", str(path)], check=True)
        subprocess.run(["git", "-C", str(path), "remote", "add", "origin", origin], check=True)

    def test_personal_copy_refused_as_source(self):
        write(self.src, "framework-lock.json", "{}")
        before = tree_hash(self.dest)
        for command in ("check", "apply"):
            self.assertEqual(sync(self.dest, self.src, command)[0], 2)
        self.assertEqual(before, tree_hash(self.dest))

    def test_source_equal_to_destination_refused(self):
        self.assertEqual(sync(self.src, self.src, "check")[0], 2)

    def test_apply_refused_inside_the_framework_but_check_works(self):
        for origin in (UPSTREAM, "git@github.com:example-owner/example-framework",
                       "ssh://git@github.com/example-owner/example-framework.git/"):
            with self.subTest(origin=origin):
                framework = self.tmp / "fw"
                if framework.exists():
                    subprocess.run(["rm", "-rf", str(framework)], check=True)
                framework.mkdir()
                make_dest(framework)
                self.git_init(framework, origin)
                before = tree_hash(framework)
                code, out = sync(framework, self.src, "apply")
                self.assertEqual(code, 2)
                self.assertIn("framework itself", out)
                code, out = sync(framework, self.src, "check")
                self.assertIn("framework itself", out)
                self.assertEqual(before, tree_hash(framework))

    def test_other_origin_is_not_the_framework(self):
        self.git_init(self.dest, "https://github.com/someone/private-copy.git")
        self.assertEqual(sync(self.dest, self.src, "apply")[0], 0)


if __name__ == "__main__":
    unittest.main()
