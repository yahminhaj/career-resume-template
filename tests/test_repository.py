"""Repository consistency tests. They run in the framework and in a personal copy.

Checks that skills are well formed, the manifest matches reality, documentation links resolve,
and shared documentation does not depend on files that are not shared.
"""

import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sync_framework as sf  # noqa: E402

MANIFEST = json.loads((ROOT / "framework.json").read_text(encoding="utf-8"))
SHARED = MANIFEST["shared"]
IS_FRAMEWORK = not (ROOT / "framework-lock.json").exists()
SKIP_PARTS = {"__pycache__", ".DS_Store"}


def read(path):
    return Path(path).read_text(encoding="utf-8")


def skill_files():
    return sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md"))


def frontmatter(path):
    """Return the simple key: value pairs between the leading --- lines."""
    lines = read(path).splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    values, key = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            return values
        match = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if match:
            key = match.group(1)
            values[key] = match.group(2).strip().strip("'\"")
        elif key and line.strip():
            values[key] += " " + line.strip()
    return None


def doc_files():
    """Markdown the framework ships: AGENTS.md, CLAUDE.md, docs and skills (shared only)."""
    return [ROOT / rel for rel in SHARED if rel.endswith(".md") and (ROOT / rel).is_file()]


class SkillTests(unittest.TestCase):
    def test_there_are_eight_skills(self):
        self.assertEqual([p.parent.name for p in skill_files()],
                         ["career-gap-analysis", "career-update", "cover-letter", "job-search", "resume-audit",
                          "resume-build", "resume-tailor", "resume-update"])

    def test_frontmatter_is_valid(self):
        for path in skill_files():
            with self.subTest(skill=path.parent.name):
                meta = frontmatter(path)
                self.assertIsNotNone(meta, "missing or unterminated frontmatter")
                self.assertEqual(meta.get("name"), path.parent.name)
                self.assertRegex(meta["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertTrue(meta.get("description"))
                self.assertLessEqual(len(meta["description"]), 1024)

    def test_agents_skills_is_the_same_directory(self):
        link = ROOT / ".agents" / "skills"
        self.assertTrue(link.is_symlink(), ".agents/skills must be a symlink")
        self.assertEqual(link.resolve(), (ROOT / ".claude" / "skills").resolve())
        self.assertEqual(sorted(p.name for p in link.glob("*/SKILL.md")) or [],
                         ["SKILL.md"] * len(skill_files()))


class ManifestTests(unittest.TestCase):
    def test_manifest_basics(self):
        for key in ("name", "version", "upstream", "shared", "review"):
            self.assertIn(key, MANIFEST)
        self.assertRegex(MANIFEST["version"], r"^\d+\.\d+\.\d+$")
        self.assertIn("framework.json", SHARED)
        self.assertEqual(len(set(SHARED + MANIFEST["review"])), len(SHARED + MANIFEST["review"]))

    def test_no_globs_and_nothing_protected(self):
        for rel in SHARED + MANIFEST["review"]:
            with self.subTest(path=rel):
                self.assertEqual(sf.normalise(rel), rel)
                self.assertFalse(sf.is_protected(rel), "protected path in the manifest")

    def test_every_shared_path_exists(self):
        for rel in SHARED:
            with self.subTest(path=rel):
                self.assertTrue(os.path.lexists(ROOT / rel))

    @unittest.skipUnless(IS_FRAMEWORK, "framework repository only")
    def test_every_framework_file_is_listed(self):
        for folder in ("docs", "scripts", "tests", ".claude/skills"):
            for path in sorted((ROOT / folder).rglob("*")):
                if path.is_dir() or SKIP_PARTS & set(path.parts) or path.suffix == ".pyc":
                    continue
                rel = path.relative_to(ROOT).as_posix()
                with self.subTest(path=rel):
                    self.assertIn(rel, SHARED, "file is not listed in framework.json")


class DocumentationTests(unittest.TestCase):
    LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
    MENTION = re.compile(r"(?<![\w/.:-])((?:docs|scripts)/[\w.-]+(?:/[\w.-]+)*\.\w+)")

    def relative_links(self, path):
        for target in self.LINK.findall(read(path)):
            if re.match(r"^([a-z][a-z0-9+.-]*:|#)", target, re.I):
                continue
            yield target.split("#")[0]

    def test_relative_links_exist(self):
        for path in doc_files():
            for target in self.relative_links(path):
                with self.subTest(file=path.name, link=target):
                    self.assertTrue((path.parent / target).exists())

    def test_mentioned_docs_and_scripts_exist(self):
        for path in doc_files():
            for mention in sorted(set(self.MENTION.findall(read(path)))):
                with self.subTest(file=path.relative_to(ROOT).as_posix(), mention=mention):
                    self.assertTrue((ROOT / mention).exists())

    def test_shared_markdown_links_only_to_shared_files(self):
        # Review files (.gitignore, .vscode/*) exist in every copy, so linking them is safe.
        shared = set(SHARED) | set(MANIFEST["review"])
        for path in doc_files():
            for target in self.relative_links(path):
                resolved = (path.parent / target).resolve()
                try:
                    rel = resolved.relative_to(ROOT.resolve()).as_posix()
                except ValueError:
                    self.fail("%s links outside the repository: %s" % (path.name, target))
                with self.subTest(file=path.name, link=target):
                    inside = rel in shared or any(s.startswith(rel.rstrip("/") + "/")
                                                  for s in shared)
                    self.assertTrue(inside, "link to a file that is not shared; use an absolute "
                                            "GitHub URL instead")

    def test_latex_macros_in_docs_are_defined_in_resume_tex(self):
        tex = read(ROOT / "resume.tex")
        defined = set(re.findall(r"\\(?:re)?newcommand\*?\{?\\(resume\w+)", tex))
        if "resumeSubheading" not in defined:
            self.skipTest("resume.tex uses its own design, not the reference macro set")
        for switch in re.findall(r"\\newif\s*\\if(resume\w+)", tex):
            defined |= {switch + "true", switch + "false"}
        for path in doc_files():
            for macro in sorted(set(re.findall(r"\\(resume[A-Za-z]+)", read(path)))):
                if macro.endswith(("true", "false")) and not IS_FRAMEWORK:
                    continue  # the optional-section switches; a personal résumé may not have them
                with self.subTest(file=path.relative_to(ROOT).as_posix(), macro=macro):
                    self.assertIn(macro, defined)


if __name__ == "__main__":
    unittest.main()
