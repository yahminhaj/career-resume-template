"""Tests for scripts/build_resume.py. Log parsing is tested on sample text; engine tests are
skipped when no LaTeX engine is installed."""

import contextlib
import hashlib
import io
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_resume as br  # noqa: E402

SAMPLE_LOG = r"""
Overfull \hbox (2.3pt too wide) in paragraph at lines 10--12
Overfull \hbox (12.5pt too wide) in paragraph at lines 44--46
Overfull \hbox (5.0pt too wide) in alignment at lines 50--50
Overfull \vbox (3.1pt too high) has occurred while \output is active
! LaTeX Error: File `missing.sty' not found.
Output written on resume.pdf (2 pages, 41234 bytes).
"""
ONE_PAGE = "\\documentclass{article}\n\\begin{document}\nHello, Jordan Rivera.\n\\end{document}\n"
THREE_PAGES = ONE_PAGE.replace("Hello, Jordan Rivera.", "A\\newpage B\\newpage C")
BROKEN = ONE_PAGE.replace("Hello", "\\undefinedmacrothatdoesnotexist Hello")


class LogParsingTests(unittest.TestCase):
    def test_parse_log(self):
        parsed = br.parse_log(SAMPLE_LOG)
        self.assertEqual(parsed["pages"], 2)
        self.assertEqual(parsed["overfull_big"], [(12.5, 44)])
        self.assertEqual(parsed["overfull_small"], 2)  # 2.3pt and exactly 5.0pt
        self.assertEqual(parsed["overfull_vbox"], 1)
        self.assertEqual(len(parsed["errors"]), 1)
        located = br.parse_log("./resume.tex:12: Undefined control sequence.\nl.12 \\oops")
        self.assertEqual(located["errors"], ["./resume.tex:12: Undefined control sequence."])

    def test_single_page_wording(self):
        self.assertEqual(br.parse_log("Output written on a.pdf (1 page, 10 bytes).")["pages"], 1)
        self.assertIsNone(br.parse_log("nothing here")["pages"])

    def test_engine_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.tex"
            path.write_text("% !TEX program = XeLaTeX\n\\documentclass{article}\n")
            self.assertEqual(br.engine_hint(path), "xelatex")
            path.write_text("\\documentclass{article}\n")
            self.assertIsNone(br.engine_hint(path))

    def test_out_of_bounds(self):
        pages = [(612, 792, [(10, 10, 100, 20)]), (612, 792, [(600, 10, 640, 20)])]
        self.assertEqual(br.out_of_bounds(pages), [2])

    def test_build_dir_mirrors_relative_directory(self):
        root = Path("/tmp/example-root")
        self.assertEqual(br.build_dir_for(root / "applications/acme/resume.tex", root),
                         root / "build/applications/acme")
        self.assertEqual(br.build_dir_for(root / "resume.tex", root), root / "build")


class NoEngineTests(unittest.TestCase):
    def test_missing_tex_and_missing_engine_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(br.main([str(Path(tmp) / "nope.tex"), "--root", tmp]), 2)
                (Path(tmp) / "resume.tex").write_text(ONE_PAGE)
                with mock.patch.object(br, "tex_dirs", lambda: []):
                    self.assertEqual(br.main(["--root", tmp, str(Path(tmp) / "resume.tex")]), 2)
            self.assertIn("no LaTeX engine", err.getvalue())


@unittest.skipUnless(br.choose_engines(Path("x.tex")), "no LaTeX engine installed")
class EngineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def build(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = br.main(list(args) + ["--root", str(self.root)])
        return code, out.getvalue()

    def listing(self, directory):
        return sorted(p.name for p in Path(directory).iterdir())

    def test_build_writes_only_under_build(self):
        tex = self.write("resume.tex", ONE_PAGE)
        before = self.listing(self.root)
        code, out = self.build(str(tex))
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  page count", out)
        self.assertEqual(self.listing(self.root), sorted(before + ["build"]))
        self.assertTrue((self.root / "build/resume.pdf").is_file())
        self.assertTrue((self.root / "build/resume.log").is_file())

    def test_subdirectory_output_mirrors_path_and_leaves_source_dir_alone(self):
        tex = self.write("applications/acme/resume.tex", ONE_PAGE)
        before = self.listing(tex.parent)
        code, out = self.build(str(tex))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.listing(tex.parent), before)
        self.assertTrue((self.root / "build/applications/acme/resume.pdf").is_file())

    def test_existing_pdf_untouched_without_write(self):
        tex = self.write("resume.tex", ONE_PAGE)
        pdf = self.root / "resume.pdf"
        pdf.write_bytes(b"precious existing pdf")
        code, out = self.build(str(tex))
        self.assertEqual(code, 0, out)
        self.assertEqual(pdf.read_bytes(), b"precious existing pdf")

    def test_write_creates_then_says_it_replaces(self):
        tex = self.write("resume.tex", ONE_PAGE)
        code, out = self.build(str(tex), "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("creates", out)
        self.assertTrue((self.root / "resume.pdf").read_bytes().startswith(b"%PDF"))
        code, out = self.build(str(tex), "--write")
        self.assertIn("replaces the existing", out)
        self.assertEqual(self.listing(self.root), ["build", "resume.pdf", "resume.tex"])

    def test_warns_when_the_finished_pdf_is_out_of_date(self):
        tex = self.write("resume.tex", ONE_PAGE)
        self.build(str(tex), "--write")
        if br.extract_pdf(self.root / "resume.pdf")[0] is None:
            self.skipTest("no PDF text extractor installed")
        self.assertIn("PASS  existing PDF current", self.build(str(tex))[1])
        stale = (self.root / "resume.pdf").read_bytes()
        self.write("resume.tex", ONE_PAGE.replace("Hello", "Goodbye"))
        code, out = self.build(str(tex))
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  existing PDF current", out)
        self.assertEqual((self.root / "resume.pdf").read_bytes(), stale)

    def test_page_limit_failure_blocks_write(self):
        tex = self.write("resume.tex", THREE_PAGES)
        code, out = self.build(str(tex), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  page count", out)
        self.assertFalse((self.root / "resume.pdf").exists())
        self.assertEqual(self.build(str(tex), "--max-pages", "3")[0], 0)

    def test_broken_latex_fails_and_blocks_write(self):
        tex = self.write("resume.tex", BROKEN)
        code, out = self.build(str(tex), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  log error", out)
        self.assertIn("ndefined control sequence", out)
        self.assertEqual(out.count("FAIL  engine"), 1, out)
        self.assertEqual(out.count("FAIL  log error"), 1, out)
        self.assertFalse((self.root / "resume.pdf").exists())

    def test_failed_build_leaves_no_stale_pdf(self):
        tex = self.write("resume.tex", ONE_PAGE)
        self.build(str(tex))
        self.assertTrue((self.root / "build/resume.pdf").is_file())
        self.write("resume.tex", BROKEN)
        self.assertEqual(self.build(str(tex))[0], 1)
        self.assertFalse((self.root / "build/resume.pdf").exists())

    def test_fallback_engine_is_never_written_unasked(self):
        tex = self.write("resume.tex", ONE_PAGE)
        broken = self.write("bin/pdflatex", "#!/bin/sh\nexit 1\n")
        broken.chmod(0o755)
        good = br.choose_engines(tex)
        with mock.patch.object(br, "choose_engines", lambda *_a: [("pdflatex", str(broken))] + good):
            self.assertEqual(self.build(str(tex))[0], 0)
            code, out = self.build(str(tex), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("Not written", out)
        self.assertFalse((self.root / "resume.pdf").exists())

    def test_relative_path_from_another_directory(self):
        self.write("applications/acme/resume.tex", ONE_PAGE)
        before = os.getcwd()
        self.addCleanup(os.chdir, before)
        os.chdir(self.root / "applications")
        code, out = self.build("acme/resume.tex", "--write")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.root / "applications/acme/resume.pdf").is_file())

    def test_optional_sections_compile(self):
        source = (Path(__file__).resolve().parent.parent / "resume.tex").read_text(encoding="utf-8")
        switched, count = re.subn(r"(\\newif\\if(resume\w+)\s*)\\\2false", r"\1\\\2true", source)
        if not count:
            self.skipTest("this resume.tex has no optional-section switches")
        tex = self.write("resume.tex", switched)
        code, out = self.build(str(tex), "--max-pages", "2")
        self.assertEqual(code, 0, out)

    def test_source_hash_is_reported_unchanged(self):
        tex = self.write("resume.tex", ONE_PAGE)
        digest = hashlib.sha256(tex.read_bytes()).hexdigest()
        self.build(str(tex))
        self.assertEqual(hashlib.sha256(tex.read_bytes()).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
