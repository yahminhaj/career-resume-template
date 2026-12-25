"""Tests for the self-contained job-search workspace setup, discovery, and record/vault pipeline."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts" / "job_search"
sys.path.insert(0, str(SCRIPTS))
import discover  # noqa: E402
import setup_workspace  # noqa: E402


class DiscoverTests(unittest.TestCase):
    def test_reads_markdown_and_html_tables(self):
        page = ("| Company | Role | Location | Apply | Age |\n|---|---|---|---|---|\n"
                "| **[Fernway](https://fernway.example.com)** | ML Engineer | SF | [Apply](https://jobs.lever.co/fernway/"
                "0a1b2c3d-1111-2222-3333-444455556666?utm_source=x) | 3d |\n"
                "| \u21b3 | Data Engineer | Remote | [Apply](https://boards.greenhouse.io/fernway/jobs/1234567) | 1mo |\n")
        with mock.patch.object(discover, "get", return_value=page):
            jobs = discover.read_table({"name": "list", "url": "x"})
        self.assertEqual([(j["company"], j["title"], j["ats"], j["req_id"]) for j in jobs],
                         [("Fernway", "ML Engineer", "lever", "0a1b2c3d-1111-2222-3333-444455556666"),
                          ("Fernway", "Data Engineer", "greenhouse", "1234567")])
        self.assertEqual(jobs[0]["location"], "San Francisco")
        self.assertTrue(jobs[0]["employer_published"])

    def test_degree_filter(self):
        check = discover.degree_too_high
        self.assertTrue(check("Scientist", "PhD in computer science required"))
        self.assertTrue(check("Engineer", "Master's degree required"))
        self.assertFalse(check("Engineer", "Master's degree required", "master"))
        self.assertTrue(check("Scientist, PhD", "", "master"))
        self.assertFalse(check("Scientist", "PhD required", "phd"))
        self.assertFalse(check("Engineer", "Bachelor's or Master's degree required"))
        self.assertFalse(check("Engineer", "A PhD is preferred"))


class SetupTests(unittest.TestCase):
    def test_claude_guard_settings_keep_the_rest_and_do_not_repeat(self):
        mine = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": []}]}, "permissions": {"deny": ["X"]}, "model": "m"}
        once = json.loads(json.dumps(setup_workspace.guard_settings(json.loads(json.dumps(mine)))))
        twice = setup_workspace.guard_settings(json.loads(json.dumps(once)))
        self.assertEqual(once, twice)
        self.assertEqual(once["model"], "m")
        self.assertEqual(once["hooks"]["PreToolUse"][0]["matcher"], "Bash")
        self.assertEqual(once["permissions"]["deny"], ["X", setup_workspace.PLUGIN_BROWSER] + setup_workspace.GMAIL_WRITES)

    def test_cursor_hooks_are_fail_closed_and_idempotent(self):
        mine = {"version": 1, "hooks": {"beforeShellExecution": [{"command": "echo hi"}]}}
        once = json.loads(json.dumps(setup_workspace.cursor_hook_settings(json.loads(json.dumps(mine)))))
        twice = setup_workspace.cursor_hook_settings(json.loads(json.dumps(once)))
        self.assertEqual(once, twice)
        self.assertEqual(once["hooks"]["beforeShellExecution"], [{"command": "echo hi"}])
        self.assertTrue(once["hooks"]["beforeMCPExecution"][-1]["failClosed"])
        self.assertTrue(once["hooks"]["preToolUse"][-1]["failClosed"])
        self.assertIn("submit_guard.py", once["hooks"]["afterMCPExecution"][-1]["command"])

    def test_codex_hooks_are_idempotent(self):
        mine = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": []}]}}
        once = json.loads(json.dumps(setup_workspace.codex_hook_settings(json.loads(json.dumps(mine)))))
        twice = setup_workspace.codex_hook_settings(json.loads(json.dumps(once)))
        self.assertEqual(once, twice)
        self.assertEqual(len(once["hooks"]["PreToolUse"]), 2)
        self.assertEqual(once["hooks"]["PreToolUse"][0]["matcher"], "Bash")
        self.assertIn("job-agent-dedicated", once["hooks"]["PreToolUse"][1]["matcher"])

    def test_guard_works_helper_passes(self):
        self.assertTrue(setup_workspace.guard_works())

    def test_templates_never_enable_submitting(self):
        text = (SCRIPTS / "templates/preferences.yaml").read_text(encoding="utf-8")
        for setting in ("auto_submit: false", "dry_run: true", "credential_mode: false", "mode: dedicated"):
            self.assertIn(setting, text)
        json.loads((SCRIPTS / "templates/job-sources.json").read_text(encoding="utf-8"))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home, self.vault = Path(folder.name) / "home", Path(folder.name) / "my vault"
        (self.home / "profile").mkdir(parents=True)
        self.vault.mkdir()
        prefs = (SCRIPTS / "templates/preferences.yaml").read_text(encoding="utf-8")
        (self.home / "profile/preferences.yaml").write_text(
            prefs.replace("{{TRACKER}}", str(self.vault / "tracker.csv")), encoding="utf-8")
        (self.vault / "tracker.csv").write_text(setup_workspace.HEADER, encoding="utf-8")

    def script(self, name, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / name)] + list(args), capture_output=True, text=True,
                              env=dict(os.environ, JOB_AGENT_HOME=str(self.home)))

    def record(self, **fields):
        return self.script("record.py", json.dumps(dict(company="Fernway Labs", role="ML Engineer", req_id="123", **fields)))

    def row(self):
        with (self.vault / "tracker.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_record_sync_and_status_from_the_note(self):
        result = self.record(status="Ready", link="https://example.com/1", notes="first", fit_notes="strong: same work",
                             employer_published="2026-12-01")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotEqual(self.record(status="Submitted").returncode, 0)  # no receipt
        self.assertEqual(self.row()["status"], "Ready")
        self.assertEqual(self.record(status="Submitted", receipt_id="site confirmation", notes="second").returncode, 0)
        self.assertEqual(self.row()["notes"], "first | second")
        (note,) = (self.vault / "Applications").glob("*.md")
        text = note.read_text(encoding="utf-8")
        self.assertIn("posted: 2026-12-01", text)
        note.write_text(text.replace("set_status:", "set_status: Interview") + "call on Monday\n", encoding="utf-8")
        self.assertEqual(self.script("sync_vault.py").returncode, 0)
        self.assertEqual(self.row()["status"], "Interview")
        self.assertIn("call on Monday", note.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
