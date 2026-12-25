#!/usr/bin/env python3
"""Compile a LaTeX résumé safely and check the result.

    python3 scripts/build_resume.py [TEX] [--write] [--max-pages N] [--engine NAME] [--text]

TEX defaults to resume.tex in the repository root. The engine runs in a temporary directory, so
nothing is written beside your source. The PDF and log land in build/<same relative dir>/.
Only with --write is the PDF copied next to the .tex, and only if no check failed and the usual
engine built it.

Prints one PASS / WARN / FAIL / SKIP line per check.
Exit codes: 0 ok, 1 a check failed, 2 could not run (no file, no engine).
"""

import argparse
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINES = ("latexmk", "pdflatex", "xelatex", "tectonic")
EXTRA_BIN_DIRS = ["/Library/TeX/texbin"] + sorted(
    glob.glob(os.path.expanduser("~/Library/TinyTeX/bin/*"))
    + glob.glob(os.path.expanduser("~/.TinyTeX/bin/*")))
OVERFULL_LIMIT_PT = 5.0
TIMEOUT_SECONDS = 300


# ----------------------------------------------------------------------- finding tools


def tex_dirs():
    override = os.environ.get("RESUME_TEX_BIN")
    return ([override] if override else []) + os.environ.get("PATH", "").split(os.pathsep) \
        + EXTRA_BIN_DIRS


def find_tool(name):
    for directory in tex_dirs():
        candidate = os.path.join(directory, name)
        if directory and os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def engine_hint(tex_path):
    """Return the engine named by a '% !TEX program = NAME' line in the first lines, if any."""
    try:
        head = Path(tex_path).read_text(encoding="utf-8", errors="replace").splitlines()[:20]
    except OSError:
        return None
    for line in head:
        match = re.match(r"^\s*%\s*!TEX\s+program\s*=\s*(\w+)", line, re.I)
        if match:
            return match.group(1).lower()
    return None


def choose_engines(tex_path, requested=None):
    """Engines to try, in order, as (name, path) for those that exist."""
    if requested:
        names = [requested]
    else:
        hint = engine_hint(tex_path)
        names = ([hint] if hint else []) + [n for n in ENGINES if n != hint]
    found = []
    for name in names:
        # latexmk drives pdflatex, so it needs both
        if name == "latexmk" and not find_tool("pdflatex"):
            continue
        path = find_tool(name)
        if path:
            found.append((name, path))
    return found


# --------------------------------------------------------------------------- running


def sha256(path):
    path = Path(path)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def run_engine(name, path, tex_path, outdir):
    """Run one engine with cwd = the .tex directory and all output in `outdir`.

    Returns (exit_code, log_text, stderr_tail).
    """
    tex_path = Path(tex_path)
    stem = tex_path.stem
    env = dict(os.environ)
    env["PATH"] = os.path.dirname(path) + os.pathsep + env.get("PATH", "")
    flags = ["-interaction=nonstopmode", "-halt-on-error", "-file-line-error"]
    if name == "latexmk":
        runs = [[path, "-pdf", "-outdir=" + str(outdir)] + flags + [tex_path.name]]
    elif name == "tectonic":
        runs = [[path, "--outdir", str(outdir), "--keep-logs", tex_path.name]]
    else:
        runs = [[path, "-output-directory", str(outdir)] + flags + [tex_path.name]] * 2
    stderr = ""
    code = 0
    for command in runs:
        done = subprocess.run(command, cwd=str(tex_path.parent), env=env, capture_output=True,
                              text=True, errors="replace", timeout=TIMEOUT_SECONDS)
        code, stderr = done.returncode, (done.stderr or done.stdout)[-1500:]
        if code != 0:
            break
    log = Path(outdir) / (stem + ".log")
    log_text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    return code, log_text, stderr


# ----------------------------------------------------------------------- log parsing


def parse_log(text):
    """Pull the facts we check out of a TeX log."""
    pages = None
    match = re.search(r"Output written on .*?\((\d+) pages?", text)
    if match:
        pages = int(match.group(1))
    errors = [line[:200] for line in text.splitlines() if line.startswith("!")]
    errors += [line[:200] for line in text.splitlines()
               if re.match(r"^(error:|[^\s:][^:]*\.(tex|sty|cls):\d+: )", line)
               and "==> Fatal error" not in line]
    big, small = [], 0
    for match in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)[^\n]*?lines? (\d+)", text):
        if float(match.group(1)) > OVERFULL_LIMIT_PT:
            big.append((float(match.group(1)), int(match.group(2))))
        else:
            small += 1
    vbox = [int(m.group(1)) for m in
            re.finditer(r"Overfull \\vbox \([\d.]+pt too high\)[^\n]*?lines? (\d+)", text)]
    vbox_count = len(re.findall(r"Overfull \\vbox", text))
    return {"pages": pages, "errors": errors, "overfull_big": big, "overfull_small": small,
            "overfull_vbox": vbox_count, "overfull_vbox_lines": vbox}


# --------------------------------------------------------------------- PDF extraction


def extract_pdf(pdf):
    """Return (tool, text, pages) where pages is [(width, height, [(x0, y0, x1, y1)])].

    tool is None when no extractor is available.
    """
    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        text = subprocess.run([pdftotext, str(pdf), "-"], capture_output=True, text=True,
                              errors="replace").stdout
        html = subprocess.run([pdftotext, "-bbox", str(pdf), "-"], capture_output=True, text=True,
                              errors="replace").stdout
        pages = []
        for chunk in html.split("<page ")[1:]:
            size = re.match(r'width="([\d.]+)" height="([\d.]+)"', chunk)
            boxes = [tuple(float(v) for v in m.groups()) for m in re.finditer(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)"', chunk)]
            pages.append((float(size.group(1)), float(size.group(2)), boxes))
        return "pdftotext", text, pages
    try:
        import pymupdf as fitz  # PyMuPDF >= 1.24.3
    except ImportError:
        try:
            import fitz  # older PyMuPDF
        except ImportError:
            return None, "", []
    with fitz.open(str(pdf)) as doc:
        text = "".join(page.get_text() for page in doc)
        pages = [(page.rect.width, page.rect.height,
                  [tuple(w[:4]) for w in page.get_text("words")]) for page in doc]
    return "PyMuPDF", text, pages


def same_text(pdf_a, pdf_b):
    """True/False if both PDFs hold the same words; None when they can't be compared."""
    try:
        tool, text_a, _pages = extract_pdf(pdf_a)
        return text_a.split() == extract_pdf(pdf_b)[1].split() if tool else None
    except Exception:  # an unreadable PDF must not break the build check
        return None


def out_of_bounds(pages, tolerance=1.0):
    bad = []
    for number, (width, height, boxes) in enumerate(pages, 1):
        for x0, y0, x1, y1 in boxes:
            if x0 < -tolerance or y0 < -tolerance or x1 > width + tolerance \
                    or y1 > height + tolerance:
                bad.append(number)
                break
    return bad


# ----------------------------------------------------------------------------- main


class Report:
    def __init__(self):
        self.lines = []

    def add(self, status, name, detail=""):
        self.lines.append((status, name, detail))
        print("%-5s %s%s" % (status, name, ": " + detail if detail else ""))

    def failed(self):
        return any(status == "FAIL" for status, _n, _d in self.lines)


def build_dir_for(tex_path, root):
    try:
        relative = Path(tex_path).resolve().parent.relative_to(Path(root).resolve())
    except ValueError:
        relative = Path("external") / Path(tex_path).resolve().parent.name
    return Path(root) / "build" / relative


def main(argv=None, root=None):
    parser = argparse.ArgumentParser(description="Compile and check a LaTeX résumé.")
    parser.add_argument("tex", nargs="?", help="path to the .tex file (default: resume.tex)")
    parser.add_argument("--write", action="store_true",
                        help="copy the PDF next to the .tex if every check passes")
    parser.add_argument("--max-pages", type=int, default=1, help="page limit (default 1)")
    parser.add_argument("--engine", choices=list(ENGINES) + ["lualatex"], help="force one engine")
    parser.add_argument("--text", action="store_true", help="print the extracted PDF text")
    parser.add_argument("--root", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = Path(args.root or root or ROOT).resolve()

    tex = Path(args.tex) if args.tex else root / "resume.tex"
    if not tex.is_file():
        print("error: %s not found" % tex, file=sys.stderr)
        return 2
    tex = tex.resolve()
    engines = choose_engines(tex, args.engine)
    if not engines:
        print("error: no LaTeX engine found (tried %s). Install TinyTeX, MacTeX or tectonic, "
              "or set RESUME_TEX_BIN to the directory that holds them." % ", ".join(
                  [args.engine] if args.engine else ENGINES), file=sys.stderr)
        return 2

    pdf_beside = tex.with_suffix(".pdf")
    before = (sha256(tex), sha256(pdf_beside))
    report = Report()
    pdf_out = log_text = failed_log = None
    failures = []
    target = build_dir_for(tex, root)
    pdf_built = target / (tex.stem + ".pdf")
    if pdf_built.exists():
        pdf_built.unlink()  # never leave an older render that could be mistaken for this run's
    with tempfile.TemporaryDirectory(prefix="resume-build-") as tmp:
        for name, path in engines:
            outdir = Path(tmp) / name
            outdir.mkdir()
            try:
                code, log_text, stderr = run_engine(name, path, tex, outdir)
            except (OSError, subprocess.SubprocessError) as exc:
                failures.append((name, "could not run: %s" % exc))
                log_text = ""
                continue
            produced = outdir / (tex.stem + ".pdf")
            if code == 0 and produced.is_file():
                report.add("PASS", "engine", "%s built %s" % (name, tex.name))
                pdf_out = produced
                break
            if failed_log is None and parse_log(log_text)["errors"]:
                failed_log = log_text  # the first engine's errors are the ones to report
            last_line = ([line.strip() for line in stderr.splitlines() if line.strip()] or [""])[-1]
            detail = (parse_log(log_text)["errors"] or [last_line])[0][:200]
            failures.append((name, "exit %d. %s" % (code, detail)))
            if args.engine:
                break
        # A failed engine is only a FAIL if no other engine could build the file.
        if pdf_out:
            for name, detail in failures:
                report.add("WARN", "engine " + name, detail + " (fell back to the next engine)")
        else:
            log_text = failed_log or log_text
            report.add("FAIL", "engine", "%s did not build with %s" % (
                tex.name, ", ".join(name for name, _d in failures)))
        parsed = parse_log(log_text or "")
        if not pdf_out and not parsed["errors"]:
            for name, detail in failures:
                report.add("FAIL", "engine " + name, detail)
        for error in ([] if pdf_out else parsed["errors"][:5]):
            report.add("FAIL", "log error", error)
        target.mkdir(parents=True, exist_ok=True)
        if log_text:
            (target / (tex.stem + ".log")).write_text(log_text, encoding="utf-8")
        if pdf_out:
            shutil.copyfile(pdf_out, pdf_built)

    if pdf_out:
        check_pdf(report, parsed, pdf_built, args)
        if pdf_beside.is_file() and not args.write:
            check_up_to_date(report, pdf_beside, pdf_built, tex.name)
    after = (sha256(tex), sha256(pdf_beside))
    if before == after:
        report.add("PASS", "source untouched", "%s and any sibling PDF are unchanged" % tex.name)
    else:
        report.add("FAIL", "source untouched", "the build changed %s or its PDF" % tex.name)

    if report.failed():
        print("\nResult: FAIL. Nothing was written beside the source.")
        return 1
    if not args.write:
        print("\nResult: ok. PDF is at %s (use --write to copy it next to %s)." % (
            os.path.relpath(pdf_built, root), tex.name))
        return 0
    if failures and not args.engine:
        print("\nNot written: the usual engine failed and another one built the PDF, so it may look "
              "different.\nFix the first engine, or accept the other with --engine NAME.")
        return 1
    skipped = [name for status, name, _d in report.lines if status == "SKIP"]
    if skipped:
        print("\nNOT CHECKED (no PDF tool): %s. Look at the page before using it." % ", ".join(skipped))
    action = "replaces the existing" if pdf_beside.exists() else "creates"
    print("\n--write %s %s" % (action, pdf_beside))
    tmp_copy = pdf_beside.with_name(".%s.tmp" % pdf_beside.name)
    shutil.copyfile(pdf_built, tmp_copy)
    os.replace(tmp_copy, pdf_beside)
    return 0


def check_pdf(report, parsed, pdf, args):
    tool, text, pages = extract_pdf(pdf)
    count = parsed["pages"] or (len(pages) if pages else None)
    if count is None:
        report.add("SKIP", "page count", "not in the log and no PDF reader available")
    elif count > args.max_pages:
        report.add("FAIL", "page count", "%d pages, limit is %d" % (count, args.max_pages))
    else:
        report.add("PASS", "page count", "%d (limit %d)" % (count, args.max_pages))
    if parsed["overfull_big"]:
        lines = ", ".join("%d (%.1fpt)" % (line, pt) for pt, line in parsed["overfull_big"])
        report.add("WARN", "overfull hbox", "over %gpt at line(s) %s" % (OVERFULL_LIMIT_PT, lines))
    else:
        report.add("PASS", "overfull hbox", "none over %gpt; %d minor ignored" % (
            OVERFULL_LIMIT_PT, parsed["overfull_small"]))
    if parsed["overfull_vbox"]:
        lines = ", ".join(str(n) for n in parsed["overfull_vbox_lines"]) or "unknown"
        report.add("WARN", "overfull vbox", "%d, line(s) %s" % (parsed["overfull_vbox"], lines))
    if tool is None:
        hint = "brew install poppler, or run: uv run --with pymupdf python3 scripts/build_resume.py"
        report.add("SKIP", "text extraction", "no pdftotext or PyMuPDF. " + hint)
        report.add("SKIP", "text within page", "needs text extraction")
        return
    if text.strip():
        report.add("PASS", "text extraction", "%d characters via %s" % (len(text.strip()), tool))
    else:
        report.add("FAIL", "text extraction", "PDF has no extractable text (ATS cannot read it)")
    bad = out_of_bounds(pages)
    if bad:
        report.add("FAIL", "text within page", "text outside the page on page(s) %s" % bad)
    else:
        report.add("PASS", "text within page", "all words inside the page edges")
    if args.text:
        print("\n----- extracted text -----\n%s\n----- end -----\n" % text)


def check_up_to_date(report, existing, built, tex_name):
    """Warn when the finished PDF no longer matches its source (it is never updated here)."""
    same = same_text(existing, built)
    if same is None:
        report.add("SKIP", "existing PDF current", "could not compare the text")
    elif same:
        report.add("PASS", "existing PDF current", "%s has the same text" % existing.name)
    else:
        report.add("WARN", "existing PDF current", "the text of %s differs from %s; rerun with "
                   "--write if the change was intended" % (existing.name, tex_name))


if __name__ == "__main__":
    sys.exit(main())
