"""Tests for the optional job search. No network, no browser; everything runs in a temporary folder.

Tests that need the job-agent plugin are skipped when it isn't installed.
"""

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
import common  # noqa: E402
import discover  # noqa: E402
import setup_workspace  # noqa: E402
import submit_guard  # noqa: E402

try:
    common.plugin()
    HAS_PLUGIN = True
except SystemExit:
    HAS_PLUGIN = False


class GuardTests(unittest.TestCase):
    LABELS = {"submit": ["button", "Submit application"], "review": ["button", "Review & submit"], "apply": ["button", "Apply"],
              "text": ["StaticText", "Submit"], "blank": ["generic", ""], "esign": ["button", "E-sign document"],
              "privacy": ["checkbox", "I agree to the privacy policy"], "next": ["button", "Save and Continue"],
              "name": ["textbox", "First Name"], "design": ["button", "Years of design or architecture experience"],
              "manual": ["link", "Apply Manually"], "python": ["checkbox", "Python"]}

    def refused(self, tool, **args):
        return bool(submit_guard.refusal(tool, args, self.LABELS))

    def test_blocked(self):
        for uid in ("submit", "review", "apply", "text", "blank", "esign", "privacy", "never-seen"):
            with self.subTest(click=uid):
                self.assertTrue(self.refused("click", uid=uid))
        for tool, args in (("click", {}), ("fill", {"uid": "privacy", "value": "true"}), ("fill", {"uid": "never-seen", "value": "x"}),
                           ("fill_form", {"elements": [{"uid": "name", "value": "x"}, {"uid": "privacy", "value": "true"}]}),
                           ("press_key", {"key": "Enter"}), ("press_key", {"key": "Control+Enter"}),
                           ("type_text", {"text": "a", "submitKey": "Enter"}), ("type_text", {"text": "a\n"}),
                           ("evaluate_script", {"function": "() => document.forms[0].submit()"}),
                           ("evaluate_script", {"function": "(e) => e.click()"}), ("handle_dialog", {"action": "accept"}),
                           ("new_page", {"url": "javascript:x"}), ("some_new_tool", {})):
            with self.subTest(tool=tool, args=args):
                self.assertTrue(self.refused(tool, **args))

    def test_allowed(self):
        for uid in ("next", "name", "design", "manual", "python"):
            with self.subTest(click=uid):
                self.assertFalse(self.refused("click", uid=uid))
        for tool, args in (("fill", {"uid": "name", "value": "Jordan"}), ("press_key", {"key": "Tab"}), ("type_text", {"text": "abc"}),
                           ("evaluate_script", {"function": "() => document.title"}), ("new_page", {"url": "https://example.com"}),
                           ("take_snapshot", {}), ("list_pages", {}), ("upload_file", {"uid": "next"}), ("close_page", {})):
            with self.subTest(tool=tool, args=args):
                self.assertFalse(self.refused(tool, **args))

    def test_hook_remembers_labels_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            def call(stdin):
                return subprocess.run([sys.executable, str(SCRIPTS / "submit_guard.py")], input=stdin, text=True, capture_output=True,
                                      env=dict(os.environ, JOB_AGENT_HOME=folder)).returncode
            page = Path(folder) / "page.txt"
            page.write_text('uid=1_1 button "Submit"\nuid=1_2 button "Next"\n', encoding="utf-8")
            base = {"session_id": "t", "hook_event_name": "PreToolUse", "tool_name": "mcp__job-agent-dedicated__click"}
            self.assertEqual(call(json.dumps(dict(base, tool_input={"uid": "1_2"}))), 2)  # nothing seen yet
            self.assertEqual(call(json.dumps(dict(base, hook_event_name="PostToolUse", tool_name="mcp__job-agent-dedicated__take_snapshot",
                                                  tool_input={"filePath": str(page)}, tool_response=[{"type": "text", "text": "Saved"}]))), 0)
            self.assertEqual(call(json.dumps(dict(base, tool_input={"uid": "1_1"}))), 2)
            self.assertEqual(call(json.dumps(dict(base, tool_input={"uid": "1_2"}))), 0)
            self.assertEqual(call("not json"), 2)

    def test_enter_only_in_the_focused_workday_skills_box(self):
        url = "https://fernway.wd1.myworkdayjobs.com/x"
        box = 'uid=1_1 textbox "Type to Add Skills" focusable focused'
        cases = [(url, box, 1, "Python", 0), ("https://example.com", box, 1, "Python", 2), (url, box, 2, "Python", 2),
                 (url, box.replace(" focused", ""), 1, "Python", 2), (url, box, 1, "a\nb", 2),
                 (url, 'uid=1_1 textbox "Type to Add Skills" value="is focused now"', 1, "Python", 2),
                 (url, box.replace("Type to Add Skills", "School"), 1, "Python", 2)]
        for address, line, page, text, expected in cases:
            with self.subTest(address=address, line=line, page=page, text=text), tempfile.TemporaryDirectory() as folder:
                def call(event, tool, **more):
                    data = dict(session_id="t", hook_event_name=event, tool_name="mcp__job-agent-dedicated__" + tool, **more)
                    return subprocess.run([sys.executable, str(SCRIPTS / "submit_guard.py")], input=json.dumps(data), text=True,
                                          capture_output=True, env=dict(os.environ, JOB_AGENT_HOME=folder)).returncode
                call("PostToolUse", "take_snapshot", tool_input={"pageId": 1},
                     tool_response=[{"type": "text", "text": 'uid=1_0 RootWebArea "Apply" url="%s"\n  %s' % (address, line)}])
                enter = dict(tool_input={"pageId": page, "text": text, "submitKey": "Enter"})
                self.assertEqual(call("PreToolUse", "type_text", **enter), expected)
                self.assertEqual(call("PreToolUse", "type_text", **enter), 2)  # used up after one action

    def test_registered_command_blocks_when_the_guard_is_missing(self):
        command = setup_workspace.GUARD.replace("submit_guard.py", "missing.py")
        self.assertEqual(subprocess.run(["sh", "-c", command], input="{}", text=True, capture_output=True).returncode, 2)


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
    def test_guard_settings_keep_the_rest_and_do_not_repeat(self):
        mine = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": []}]}, "permissions": {"deny": ["X"]}, "model": "m"}
        once = json.loads(json.dumps(setup_workspace.guard_settings(json.loads(json.dumps(mine)))))
        twice = setup_workspace.guard_settings(json.loads(json.dumps(once)))
        self.assertEqual(once, twice)
        self.assertEqual(once["model"], "m")
        self.assertEqual(once["hooks"]["PreToolUse"][0]["matcher"], "Bash")
        self.assertEqual(once["permissions"]["deny"], ["X", setup_workspace.PLUGIN_BROWSER] + setup_workspace.GMAIL_WRITES)

    def test_templates_never_enable_submitting(self):
        text = (SCRIPTS / "templates/preferences.yaml").read_text(encoding="utf-8")
        for setting in ("auto_submit: false", "dry_run: true", "credential_mode: false", "mode: dedicated"):
            self.assertIn(setting, text)
        json.loads((SCRIPTS / "templates/job-sources.json").read_text(encoding="utf-8"))


@unittest.skipUnless(HAS_PLUGIN, "the job-agent plugin is not installed")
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
