#!/usr/bin/env python3
"""Set up the self-contained job-search workspace and cross-agent submit guards, or check them.

  setup_workspace.py --vault DIR   create what is missing; existing files are never overwritten
  setup_workspace.py --check       report what is ready and what is left, change nothing

Creates ~/.job-agent (settings, standing answers, state), the tracker and Obsidian notes in
--vault (outside this repository), and registers submit-guard hooks for:
  - Claude Code (.claude/settings.local.json)
  - Cursor      (.cursor/hooks.json)
  - Codex       (.codex/hooks.json)

All three local hook files are git-ignored. Every agent can also fill forms directly with
scripts/job_search/browser/browser_fill.py, which enforces the exact same submit_guard.py rules
in-process with Python's standard library only.
"""

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from common import BROWSER, HOME, PREFS, tracker_path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CLAUDE_SETTINGS = REPO / ".claude/settings.local.json"
CURSOR_HOOKS = REPO / ".cursor/hooks.json"
CODEX_HOOKS = REPO / ".codex/hooks.json"

TOOLS = "mcp__job-agent-dedicated__.*"
CODEX_MATCHER = "mcp__job-agent-dedicated__.*|mcp__.*browser.*|mcp__.*gmail.*"
PLUGIN_BROWSER = "mcp__plugin_job-agent_job-agent-browser"
GMAIL_WRITES = ["mcp__claude_ai_Gmail__" + name for name in (
    "send_message", "reply", "forward", "create_draft", "update_draft", "delete_draft", "trash_message", "trash_thread",
    "mark_message_spam", "mark_thread_spam", "label_message", "label_thread", "unlabel_message", "unlabel_thread",
    "update_message_labels", "apply_sensitive_message_label", "apply_sensitive_thread_label", "create_label", "update_label", "delete_label")]
HEADER = "company,role,req_id,link,date,resume_used,status,receipt_id,notes,applied_at,pay,location\n"

# Fail closed with non-empty stderr if Python or submit_guard.py is missing/crashes; preserve exit 2 verbatim.
GUARD_SCRIPT = BROWSER / "submit_guard.py"
GUARD = (
    "python3 %s; s=$?; [ $s -eq 0 ] && exit 0; [ $s -eq 2 ] && exit 2; "
    "echo 'submit guard failed to run' >&2; exit 2" % shlex.quote(str(GUARD_SCRIPT))
)
MCP_BROWSER_CMD = (
    "claude mcp add --scope local job-agent-dedicated -- npx -y chrome-devtools-mcp@1.10.1 "
    "--browser-url=http://127.0.0.1:9333 --no-usage-statistics --workspace=%s" % shlex.quote(str(HOME))
)


def put(path, text):
    if path.exists():
        print("kept     %s" % path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("created  %s" % path)


def guard_settings(settings):
    """Add Claude Code guard hooks and deny rules. Existing settings stay intact."""
    hooks = settings.setdefault("hooks", {})
    for event in ("PreToolUse", "PostToolUse"):
        groups = [g for g in hooks.get(event, []) if "submit_guard.py" not in json.dumps(g)]
        hooks[event] = groups + [{"matcher": TOOLS, "hooks": [{"type": "command", "command": GUARD, "timeout": 20}]}]
    deny = settings.setdefault("permissions", {}).setdefault("deny", [])
    deny += [tool for tool in [PLUGIN_BROWSER] + GMAIL_WRITES if tool not in deny]
    return settings


def cursor_hook_settings(settings):
    """Add fail-closed Cursor hooks (before/afterMCPExecution and pre/postToolUse)."""
    settings.setdefault("version", 1)
    hooks = settings.setdefault("hooks", {})
    for event, fail_closed in (
        ("beforeMCPExecution", True),
        ("afterMCPExecution", False),
        ("preToolUse", True),
        ("postToolUse", False),
    ):
        entries = [e for e in hooks.get(event, []) if "submit_guard.py" not in json.dumps(e)]
        item = {"command": GUARD, "timeout": 20}
        if fail_closed:
            item["failClosed"] = True
        hooks[event] = entries + [item]
    return settings


def codex_hook_settings(settings):
    """Add Codex PreToolUse and PostToolUse guard hooks."""
    hooks = settings.setdefault("hooks", {})
    for event in ("PreToolUse", "PostToolUse"):
        groups = [g for g in hooks.get(event, []) if "submit_guard.py" not in json.dumps(g)]
        groups.append({
            "matcher": CODEX_MATCHER,
            "hooks": [{"type": "command", "command": GUARD, "timeout": 20, "statusMessage": "Checking submit guard"}],
        })
        hooks[event] = groups
    return settings


def _write_json_with_backup(path, updater, backup_name):
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = json.dumps(updater(json.loads(old or "{}")), indent=2) + "\n"
    if new != old:
        if old:
            backup = HOME / "state" / backup_name
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, backup)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new, encoding="utf-8")
        return True
    return False


def create(vault):
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name in ("state/jd", "state/submissions", "resumes/tailored"):
        (HOME / name).mkdir(parents=True, exist_ok=True)
    templates = HERE / "templates"
    for name in ("preferences.yaml", "standing-answers.yaml", "job-sources.json", "corrections.md"):
        text = (templates / name).read_text(encoding="utf-8")
        text = text.replace("{{TRACKER}}", str(vault / "tracker.csv")).replace("{{RESUME}}", str(REPO / "resume.tex"))
        put(HOME / "profile" / name, text)
    vault = tracker_path().parent  # settings already on disk decide
    put(vault / "tracker.csv", HEADER)
    for name in ("Home.md", "Applications.base"):
        put(vault / name, (templates / name).read_text(encoding="utf-8"))
    (vault / "Applications").mkdir(exist_ok=True)

    if _write_json_with_backup(CLAUDE_SETTINGS, guard_settings, "settings.local.backup.json"):
        print("guard registered in %s (restart Claude Code to load)" % CLAUDE_SETTINGS)
    if _write_json_with_backup(CURSOR_HOOKS, cursor_hook_settings, "cursor.hooks.backup.json"):
        print("guard registered in %s (restart/reload Cursor to load)" % CURSOR_HOOKS)
    if _write_json_with_backup(CODEX_HOOKS, codex_hook_settings, "codex.hooks.backup.json"):
        print("guard registered in %s (review and trust with /hooks in Codex)" % CODEX_HOOKS)


def output(*command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, cwd=str(REPO))
        return result.stdout + result.stderr if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def guard_works():
    """Verify submit_guard.py blocks Submit and allows Next across Claude/Codex and Cursor hook shapes."""
    with tempfile.TemporaryDirectory() as folder:
        env = dict(os.environ, JOB_AGENT_HOME=folder)

        def call(payload):
            return subprocess.run(["sh", "-c", GUARD], input=json.dumps(payload), text=True,
                                  capture_output=True, env=env)

        page = [{"type": "text", "text": 'uid=1_1 button "Submit application"\nuid=1_2 button "Next"'}]
        # Claude Code / Codex protocol
        call({"session_id": "chk", "hook_event_name": "PostToolUse",
              "tool_name": "mcp__job-agent-dedicated__take_snapshot", "tool_input": {}, "tool_response": page})
        c_block = call({"session_id": "chk", "hook_event_name": "PreToolUse",
                        "tool_name": "mcp__job-agent-dedicated__click", "tool_input": {"uid": "1_1"}})
        c_allow = call({"session_id": "chk", "hook_event_name": "PreToolUse",
                        "tool_name": "mcp__job-agent-dedicated__click", "tool_input": {"uid": "1_2"}})

        # Cursor protocol
        call({"conversation_id": "cur", "hook_event_name": "afterMCPExecution",
              "mcp_server_name": "job-agent-dedicated", "tool_name": "take_snapshot",
              "tool_input": "{}", "result_json": json.dumps(page)})
        k_block = call({"conversation_id": "cur", "hook_event_name": "beforeMCPExecution",
                        "mcp_server_name": "job-agent-dedicated", "tool_name": "click",
                        "tool_input": '{"uid": "1_1"}'})
        k_allow = call({"conversation_id": "cur", "hook_event_name": "beforeMCPExecution",
                        "mcp_server_name": "job-agent-dedicated", "tool_name": "click",
                        "tool_input": '{"uid": "1_2"}'})

        return (
            c_block.returncode == 2 and bool(c_block.stderr.strip()) and c_allow.returncode == 0
            and k_block.returncode == 2 and '"deny"' in k_block.stdout
            and k_allow.returncode == 0 and '"allow"' in k_allow.stdout
        )


def chrome_open(port=9333):
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/json/version" % port, timeout=3) as reply:
            return bool(reply.read())
    except OSError:
        return False


def check():
    ready = True

    def line(ok, name, fix, optional=False):
        nonlocal ready
        if not optional:
            ready = ready and bool(ok)
        tag = "OK" if ok else ("OPTIONAL" if optional else "TO DO")
        print("%-8s %s%s" % (tag, name, "" if ok else ": " + fix))

    prefs = PREFS.read_text(encoding="utf-8") if PREFS.exists() else ""
    answers = HOME / "profile/standing-answers.yaml"
    text = answers.read_text(encoding="utf-8") if answers.exists() else ""
    claude_cfg = CLAUDE_SETTINGS.read_text(encoding="utf-8") if CLAUDE_SETTINGS.exists() else ""
    cursor_cfg = CURSOR_HOOKS.read_text(encoding="utf-8") if CURSOR_HOOKS.exists() else ""
    codex_cfg = CODEX_HOOKS.read_text(encoding="utf-8") if CODEX_HOOKS.exists() else ""

    line(prefs and tracker_path().exists(), "workspace and tracker", "run setup_workspace.py --vault DIR")
    line(guard_works(), "submit guard script", "check scripts/job_search/browser/submit_guard.py")
    line(claude_cfg.count("submit_guard.py") >= 2, "Claude Code hooks",
         "run setup_workspace.py --vault DIR, then restart Claude Code")
    line(cursor_cfg.count("submit_guard.py") >= 2, "Cursor hooks",
         "run setup_workspace.py --vault DIR, then reload Cursor")
    line(codex_cfg.count("submit_guard.py") >= 2, "Codex hooks",
         "run setup_workspace.py --vault DIR, then trust with /hooks in Codex")
    line(chrome_open(), "job-search Chrome",
         "python3 scripts/job_search/browser/launch_chrome.py")
    line(prefs and not re.search(r"^target_roles: \[\]", prefs, re.M), "target roles", "fill in %s" % PREFS)
    line(text and not re.search(r'^  (full_name|email|authorized_to_work): ""', text, re.M),
         "standing answers", "fill in %s" % answers)
    line("job-agent-dedicated" in output("claude", "mcp", "get", "job-agent-dedicated"),
         "MCP browser server (optional; browser_fill.py needs no MCP)", MCP_BROWSER_CMD, optional=True)
    return ready


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--vault", type=Path, help="folder for tracker.csv and the notes; keep it out of this repository")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        sys.exit(0 if check() else 1)
    vault = args.vault.expanduser().resolve()
    if vault == REPO or REPO in vault.parents:
        sys.exit("Pick a folder outside this repository, so your applications cannot be committed by accident.")
    create(vault)
    print("\nNext: python3 scripts/job_search/setup_workspace.py --check")


if __name__ == "__main__":
    main()
