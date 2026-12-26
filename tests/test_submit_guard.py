"""Tests for the cross-agent submit guard (Claude Code, Cursor, Codex hooks, and Python API)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts" / "job_search"
BROWSER = SCRIPTS / "browser"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(BROWSER))
import setup_workspace  # noqa: E402
import submit_guard  # noqa: E402


class GuardRuleTests(unittest.TestCase):
    LABELS = {
        "submit": ["button", "Submit application"],
        "review": ["button", "Review & submit"],
        "apply": ["button", "Apply"],
        "text": ["StaticText", "Submit"],
        "blank": ["generic", ""],
        "esign": ["button", "E-sign document"],
        "privacy": ["checkbox", "I agree to the privacy policy"],
        "autofill": ["input", "Autofill with resume"],
        "next": ["button", "Save and Continue"],
        "name": ["textbox", "First Name"],
        "design": ["button", "Years of design or architecture experience"],
        "manual": ["link", "Apply Manually"],
        "python": ["checkbox", "Python"],
        "resume": ["input", "Resume / CV"],
    }

    def refused(self, tool, **args):
        return bool(submit_guard.refusal(tool, args, self.LABELS))

    def test_blocked_actions(self):
        for uid in ("submit", "review", "apply", "text", "blank", "esign", "privacy", "never-seen"):
            with self.subTest(click=uid):
                self.assertTrue(self.refused("click", uid=uid))
        cases = (
            ("click", {}),
            ("fill", {"uid": "privacy", "value": "true"}),
            ("fill", {"uid": "never-seen", "value": "x"}),
            ("fill_form", {"elements": [{"uid": "name", "value": "x"}, {"uid": "privacy", "value": "true"}]}),
            ("press_key", {"key": "Enter"}),
            ("press_key", {"key": "Control+Enter"}),
            ("type_text", {"text": "a", "submitKey": "Enter"}),
            ("type_text", {"text": "a\n"}),
            ("evaluate_script", {"function": "() => document.forms[0].submit()"}),
            ("evaluate_script", {"function": "(e) => e.click()"}),
            ("handle_dialog", {"action": "accept"}),
            ("new_page", {"url": "javascript:x"}),
            ("new_page", {"url": "https://www.linkedin.com/jobs/view/123"}),
            ("navigate_page", {"url": "https://linkedin.com/feed/"}),
            ("upload_file", {"uid": "autofill"}),
            ("some_new_tool", {}),
        )
        for tool, args in cases:
            with self.subTest(tool=tool, args=args):
                self.assertTrue(self.refused(tool, **args))

    def test_allowed_actions(self):
        for uid in ("next", "name", "design", "manual", "python"):
            with self.subTest(click=uid):
                self.assertFalse(self.refused("click", uid=uid))
        cases = (
            ("fill", {"uid": "name", "value": "Jordan"}),
            ("press_key", {"key": "Tab"}),
            ("type_text", {"text": "abc"}),
            ("evaluate_script", {"function": "() => document.title"}),
            ("new_page", {"url": "https://example.com/apply"}),
            ("take_snapshot", {}),
            ("list_pages", {}),
            ("upload_file", {"uid": "resume"}),
            ("upload_file", {"uid": "next"}),
            ("close_page", {}),
        )
        for tool, args in cases:
            with self.subTest(tool=tool, args=args):
                self.assertFalse(self.refused(tool, **args))


class CrossAgentHookTests(unittest.TestCase):
    def run_guard(self, stdin, folder):
        return subprocess.run(
            [sys.executable, str(BROWSER / "submit_guard.py")],
            input=stdin,
            text=True,
            capture_output=True,
            env=dict(os.environ, JOB_AGENT_HOME=str(folder)),
        )

    def test_claude_and_codex_hook_remembers_labels_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "page.txt"
            page.write_text('uid=1_1 button "Submit"\nuid=1_2 button "Next"\n', encoding="utf-8")
            base = {"session_id": "t", "turn_id": "turn-1", "hook_event_name": "PreToolUse",
                    "tool_name": "mcp__job-agent-dedicated__click"}

            r0 = self.run_guard(json.dumps(dict(base, tool_input={"uid": "1_2"})), folder)
            self.assertEqual(r0.returncode, 2)
            self.assertTrue(r0.stderr.strip())  # Codex requires non-empty stderr on exit 2

            r_snap = self.run_guard(json.dumps(dict(
                base, hook_event_name="PostToolUse", tool_name="mcp__job-agent-dedicated__take_snapshot",
                tool_input={"filePath": str(page)}, tool_response=[{"type": "text", "text": "Saved"}],
            )), folder)
            self.assertEqual(r_snap.returncode, 0)

            r_sub = self.run_guard(json.dumps(dict(base, tool_input={"uid": "1_1"})), folder)
            self.assertEqual(r_sub.returncode, 2)
            self.assertIn("Blocked", r_sub.stderr)

            r_ok = self.run_guard(json.dumps(dict(base, tool_input={"uid": "1_2"})), folder)
            self.assertEqual(r_ok.returncode, 0)

            r_bad = self.run_guard("not json", folder)
            self.assertEqual(r_bad.returncode, 2)
            self.assertTrue(r_bad.stderr.strip())

    def test_cursor_mcp_and_pretool_hooks(self):
        with tempfile.TemporaryDirectory() as folder:
            snap = [{"type": "text", "text": 'uid=e1 button "Submit Application"\nuid=e2 button "Continue"'}]
            r_after = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "afterMCPExecution",
                "mcp_server_name": "job-agent-dedicated",
                "tool_name": "take_snapshot",
                "tool_input": "{}",
                "result_json": json.dumps(snap),
            }), folder)
            self.assertEqual(r_after.returncode, 0)

            r_deny = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "beforeMCPExecution",
                "mcp_server_name": "job-agent-dedicated",
                "tool_name": "click",
                "tool_input": '{"uid": "e1"}',
            }), folder)
            self.assertEqual(r_deny.returncode, 2)
            self.assertEqual(json.loads(r_deny.stdout)["permission"], "deny")

            r_allow = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "beforeMCPExecution",
                "mcp_server_name": "job-agent-dedicated",
                "tool_name": "click",
                "tool_input": '{"uid": "e2"}',
            }), folder)
            self.assertEqual(r_allow.returncode, 0)
            self.assertEqual(json.loads(r_allow.stdout)["permission"], "allow")

            # Unguarded browser MCP servers are blocked
            r_un = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "beforeMCPExecution",
                "mcp_server_name": "playwright",
                "tool_name": "click",
                "tool_input": "{}",
            }), folder)
            self.assertEqual(r_un.returncode, 2)
            self.assertEqual(json.loads(r_un.stdout)["permission"], "deny")

            # Gmail write blocked, Gmail read & unrelated MCP allowed
            r_gw = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "beforeMCPExecution",
                "mcp_server_name": "gmail",
                "tool_name": "send_message",
                "tool_input": "{}",
            }), folder)
            self.assertEqual(r_gw.returncode, 2)

            r_gr = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "beforeMCPExecution",
                "mcp_server_name": "gmail",
                "tool_name": "search_messages",
                "tool_input": "{}",
            }), folder)
            self.assertEqual(r_gr.returncode, 0)
            self.assertEqual(json.loads(r_gr.stdout)["permission"], "allow")

            # Unrelated built-in Cursor tools pass through preToolUse, raw browser tools do not
            r_read = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "preToolUse",
                "tool_name": "Read",
                "tool_input": {"path": "README.md"},
            }), folder)
            self.assertEqual(r_read.returncode, 0)
            self.assertEqual(json.loads(r_read.stdout)["permission"], "allow")

            r_raw = self.run_guard(json.dumps({
                "conversation_id": "c1",
                "hook_event_name": "preToolUse",
                "tool_name": "click",
                "tool_input": {"uid": "e2"},
            }), folder)
            self.assertEqual(r_raw.returncode, 2)

    def test_enter_only_in_the_focused_workday_skills_box(self):
        url = "https://fernway.wd1.myworkdayjobs.com/x"
        box = 'uid=1_1 textbox "Type to Add Skills" focusable focused'
        cases = [
            (url, box, 1, "Python", 0),
            ("https://example.com", box, 1, "Python", 2),
            (url, box, 2, "Python", 2),
            (url, box.replace(" focused", ""), 1, "Python", 2),
            (url, box, 1, "a\nb", 2),
            (url, 'uid=1_1 textbox "Type to Add Skills" value="is focused now"', 1, "Python", 2),
            (url, box.replace("Type to Add Skills", "School"), 1, "Python", 2),
        ]
        for address, line, page, text, expected in cases:
            with self.subTest(address=address, line=line, page=page, text=text), tempfile.TemporaryDirectory() as folder:
                def call(event, tool, **more):
                    data = dict(session_id="t", hook_event_name=event, tool_name="mcp__job-agent-dedicated__" + tool, **more)
                    return self.run_guard(json.dumps(data), folder).returncode

                call("PostToolUse", "take_snapshot", tool_input={"pageId": 1},
                     tool_response=[{"type": "text", "text": 'uid=1_0 RootWebArea "Apply" url="%s"\n  %s' % (address, line)}])
                enter = dict(tool_input={"pageId": page, "text": text, "submitKey": "Enter"})
                self.assertEqual(call("PreToolUse", "type_text", **enter), expected)
                self.assertEqual(call("PreToolUse", "type_text", **enter), 2)  # used up after one action

    def test_next_needs_a_fresh_snapshot_of_that_page(self):
        with tempfile.TemporaryDirectory() as folder:
            def call(event, tool, args, response=None):
                data = {"session_id": "n", "hook_event_name": event, "tool_name": "mcp__job-agent-dedicated__" + tool,
                        "tool_input": args, "tool_response": response}
                return subprocess.run([sys.executable, str(Path(submit_guard.__file__))], input=json.dumps(data), text=True,
                                      capture_output=True, env=dict(os.environ, JOB_AGENT_HOME=folder)).returncode

            def snapshot(page):
                call("PostToolUse", "take_snapshot", {"pageId": page},
                     [{"type": "text", "text": 'uid=1_1 button "Next"\nuid=1_2 textbox "Name"\nuid=1_3 button "Yes"'}])
            click_next = ("PreToolUse", "click", {"pageId": 1, "uid": "1_1"})
            snapshot(1)
            self.assertEqual(call("PreToolUse", "fill", {"pageId": 1, "uid": "1_2", "value": "Jordan"}), 0)
            self.assertEqual(call(*click_next), 2)
            snapshot(2)
            self.assertEqual(call(*click_next), 2)  # a snapshot of another page does not count
            snapshot(1)
            self.assertEqual(call(*click_next), 0)
            self.assertEqual(call(*click_next), 2)
            self.assertEqual(call("PreToolUse", "click", {"pageId": 1, "uid": "1_3"}), 0)

    def test_registered_command_blocks_when_the_guard_is_missing(self):
        command = setup_workspace.GUARD.replace("submit_guard.py", "missing.py")
        res = subprocess.run(["sh", "-c", command], input="{}", text=True, capture_output=True)
        self.assertEqual(res.returncode, 2)
        self.assertTrue(res.stderr.strip())


if __name__ == "__main__":
    unittest.main()
