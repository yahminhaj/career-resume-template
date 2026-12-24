#!/usr/bin/env python3
"""Set up the job search workspace, or check it.

  setup_workspace.py --vault DIR   create what is missing; existing files are never overwritten
  setup_workspace.py --check       report what is ready and what is left, change nothing

Creates ~/.job-agent (settings, answers, state), the tracker and notes in --vault (any folder; open
it in Obsidian if you like), and registers the submit guard in .claude/settings.local.json, which
Git ignores. It installs nothing, needs no network and never touches your résumé or history.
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

from common import HOME, PREFS, tracker_path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SETTINGS = REPO / ".claude/settings.local.json"
TOOLS = "mcp__job-agent-dedicated__.*"
PLUGIN_BROWSER = "mcp__plugin_job-agent_job-agent-browser"  # drives everyday Chrome and skips the guard
GMAIL_WRITES = ["mcp__claude_ai_Gmail__" + name for name in (  # replies are searched and read, nothing else
    "send_message", "reply", "forward", "create_draft", "update_draft", "delete_draft", "trash_message", "trash_thread",
    "mark_message_spam", "mark_thread_spam", "label_message", "label_thread", "unlabel_message", "unlabel_thread",
    "update_message_labels", "apply_sensitive_message_label", "apply_sensitive_thread_label", "create_label", "update_label", "delete_label")]
HEADER = "company,role,req_id,link,date,resume_used,status,receipt_id,notes,applied_at,pay,location\n"
# "|| exit 2": if Python or the guard file is missing, the browser call is blocked instead of allowed.
GUARD = "python3 %s || exit 2" % shlex.quote(str(HERE / "submit_guard.py"))
BROWSER = ("claude mcp add --scope local job-agent-dedicated -- npx -y chrome-devtools-mcp@1.10.1 "
           "--browser-url=http://127.0.0.1:9333 --no-usage-statistics --workspace=%s" % shlex.quote(str(HOME)))


def put(path, text):
    if path.exists():
        print("kept     %s" % path)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print("created  %s" % path)


def guard_settings(settings):
    """Add the guard hooks and the deny rules. Everything else in the settings stays."""
    hooks = settings.setdefault("hooks", {})
    for event in ("PreToolUse", "PostToolUse"):
        groups = [g for g in hooks.get(event, []) if "submit_guard.py" not in json.dumps(g)]
        hooks[event] = groups + [{"matcher": TOOLS, "hooks": [{"type": "command", "command": GUARD, "timeout": 20}]}]
    deny = settings.setdefault("permissions", {}).setdefault("deny", [])
    deny += [tool for tool in [PLUGIN_BROWSER] + GMAIL_WRITES if tool not in deny]
    return settings


def create(vault):
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name in ("state/jd", "resumes/tailored"):
        (HOME / name).mkdir(parents=True, exist_ok=True)
    templates = HERE / "templates"
    for name in ("preferences.yaml", "standing-answers.yaml", "job-sources.json", "corrections.md"):
        text = (templates / name).read_text(encoding="utf-8")
        text = text.replace("{{TRACKER}}", str(vault / "tracker.csv")).replace("{{RESUME}}", str(REPO / "resume.tex"))
        put(HOME / "profile" / name, text)
    vault = tracker_path().parent  # settings that were already there decide
    put(vault / "tracker.csv", HEADER)
    for name in ("Home.md", "Applications.base"):
        put(vault / name, (templates / name).read_text(encoding="utf-8"))
    (vault / "Applications").mkdir(exist_ok=True)

    old = SETTINGS.read_text(encoding="utf-8") if SETTINGS.exists() else ""
    new = json.dumps(guard_settings(json.loads(old or "{}")), indent=2) + "\n"
    if new != old:
        if old:
            shutil.copy(SETTINGS, HOME / "state" / "settings.local.backup.json")
        SETTINGS.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS.write_text(new, encoding="utf-8")
        print("guard registered in %s; restart Claude Code to load it" % SETTINGS)


def output(*command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, cwd=str(REPO))
        return result.stdout + result.stderr if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def guard_works():
    """Run the registered command on a pretend page: Submit must be blocked and Next allowed."""
    with tempfile.TemporaryDirectory() as folder:
        def call(event, tool, **more):
            data = dict(session_id="check", hook_event_name=event, tool_name="mcp__job-agent-dedicated__" + tool, **more)
            return subprocess.run(["sh", "-c", GUARD], input=json.dumps(data), text=True, capture_output=True,
                                  env=dict(os.environ, JOB_AGENT_HOME=folder)).returncode
        page = [{"type": "text", "text": 'uid=1_1 button "Submit application"\nuid=1_2 button "Next"'}]
        call("PostToolUse", "take_snapshot", tool_input={}, tool_response=page)
        return call("PreToolUse", "click", tool_input={"uid": "1_1"}) == 2 and call("PreToolUse", "click", tool_input={"uid": "1_2"}) == 0


def chrome_open():
    try:
        with urllib.request.urlopen("http://127.0.0.1:9333/json/version", timeout=3) as reply:
            return bool(reply.read())
    except OSError:
        return False


def check():
    ready = True

    def line(ok, name, fix):
        nonlocal ready
        ready = ready and bool(ok)
        print("%-8s %s%s" % ("OK" if ok else "TO DO", name, "" if ok else ": " + fix))

    prefs = PREFS.read_text(encoding="utf-8") if PREFS.exists() else ""
    answers = HOME / "profile/standing-answers.yaml"
    text = answers.read_text(encoding="utf-8") if answers.exists() else ""
    node = [int(x) for x in re.findall(r"\d+", output("node", "--version"))[:2]]
    try:
        from common import plugin
        found = plugin()
    except SystemExit:
        found = None
    settings = SETTINGS.read_text(encoding="utf-8") if SETTINGS.exists() else ""
    line(prefs and tracker_path().exists(), "workspace and tracker", "run setup_workspace.py --vault DIR")
    line(node >= [20, 19], "Node.js 20.19 or later", "install it from https://nodejs.org")
    line(found, "job-agent plugin", "claude plugin marketplace add azizu06/job-agent && claude plugin install job-agent@job-agent")
    line(settings.count("submit_guard.py") >= 2 and guard_works(), "submit guard", "run setup_workspace.py --vault DIR, then restart Claude Code")
    line("job-agent-dedicated" in output("claude", "mcp", "get", "job-agent-dedicated"), "browser connection", BROWSER)
    line(chrome_open(), "job search Chrome", "python3 %s" % ((found or Path("<plugin>/skills")) / "job-setup/scripts/launch_chrome.py"))
    line(prefs and not re.search(r"^target_roles: \[\]", prefs, re.M), "target roles", "fill in %s" % PREFS)
    line(text and not re.search(r'^  (full_name|email|authorized_to_work): ""', text, re.M), "standing answers", "fill in %s" % answers)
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
