#!/usr/bin/env python3
"""Cross-agent submit guard: the agent cannot press the control that sends an application.

Works in three ways from one rule set:
  1. Native hook for Claude Code (.claude/settings.local.json: PreToolUse / PostToolUse)
  2. Native hook for Cursor (.cursor/hooks.json: beforeMCPExecution / afterMCPExecution,
     preToolUse / postToolUse)
  3. Native hook for Codex (.codex/hooks.json: PreToolUse / PostToolUse)
  4. Imported directly by scripts/job_search/browser/browser_fill.py (usable by any agent)

After each snapshot it remembers the role and label of every element (uid).
Before each action it denies:
  - clicks on submit-like controls, unlabelled controls, or elements not seen in a snapshot
  - clicking or filling consent, attestation, terms, privacy, or signature controls
  - Next-type buttons without a fresh snapshot, in hooks (pages rename Next to Submit;
    browser_fill.py reads the current label itself)
  - filling or typing into a button or link, which would press it
  - Enter, Return or Space (Enter with one strict exception: Workday's focused "Type to Add Skills" box,
    for one single-line action straight after a snapshot on *.myworkdayjobs.com)
  - scripts that click, submit, dispatch events, or send network requests
  - navigating to javascript: URLs or linkedin.com
  - accepting browser dialogs, uploading to "Autofill/Import profile" traps, unknown browser tools
  - unguarded browser MCP servers and Gmail write tools (when invoked on Cursor/Codex hooks)

Your own clicks in Chrome are never affected. Any error in the guard also blocks the action
(exit code 2). It is a safety net on top of the written rules, not a guarantee: always review
every form and press Submit yourself.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

FINAL = re.compile(r"^\W*(submit|send|finish|complete|apply|confirm|i agree|agree|accept|sign)\b", re.I)
ANYWHERE = re.compile(
    r"\bsubmit\b|(send|complete|finish|finali[sz]e)\s+(my\s+|your\s+|the\s+)?application"
    r"|\be-?sign(ed|ing|ature)?\b|signature",
    re.I,
)
SAFE = re.compile(r"^\W*(apply manually|apply filters?|complete later|accept (all )?cookies|send feedback)\W*$", re.I)
CLICKABLE = {"button", "link", "menuitem", "tab", "generic", "statictext", "image", "input", ""}
PRESSABLE = {"button", "link", "menuitem", "tab"}
ADVANCE = re.compile(r"\b(next|continue|proceed|review|save)\b", re.I)
CHANGES = {"click", "drag", "fill", "fill_form", "press_key", "type_text", "navigate_page", "handle_dialog", "upload_file"}
TICKABLE = {"checkbox", "switch", "radio"}
LEGAL = re.compile(
    r"certif|attest|\bi (have read|agree|acknowledge|consent|understand)|acknowledg|signature"
    r"|true and (correct|complete)|terms (and|&|of)|privacy (policy|notice)",
    re.I,
)
AUTOFILL_TRAP = re.compile(r"import\s+(your\s+)?profile|autofill\s+(with|from)\s+resume", re.I)
LINKEDIN = re.compile(r"^https?://([a-z0-9-]+\.)*linkedin\.com(/|$|\?|#)", re.I)
LINE = re.compile(r'uid=(\S+)\s+(\S+)(?:\s+"((?:[^"\\]|\\.)*)")?')
SCRIPT = re.compile(
    r"\.\s*click|submit|dispatchEvent|\[\s*['\"`]|KeyboardEvent|MouseEvent|PointerEvent|fetch"
    r"|XMLHttpRequest|sendBeacon|\beval\b|(?-i:\bFunction\s*\()|atob\s*\(\s*[^)'\"]*\+",
    re.I,
)
SKILLS = re.compile(r'^\s*uid=\S+ textbox "Type to Add Skills"(?=.*\sfocused\b)', re.M)
WORKDAY = re.compile(r'RootWebArea\b.*\burl="https://[\w.-]+\.myworkdayjobs\.com/')
HARMLESS = re.compile(
    r"^(list|get|take|wait|performance|lighthouse)_|^(select|resize|close)_page$"
    r"|^(hover|emulate|upload_file)$"
)

GUARDED_SERVER = "job-agent-dedicated"
UNGUARDED_BROWSER_SERVERS = re.compile(
    r"(plugin_job-agent_)?job-agent-browser|chrome-devtools|playwright|puppeteer|browser",
    re.I,
)
GMAIL_WRITE_ACTIONS = {
    "send_message", "reply", "forward", "create_draft", "update_draft", "delete_draft",
    "trash_message", "trash_thread", "mark_message_spam", "mark_thread_spam",
    "label_message", "label_thread", "unlabel_message", "unlabel_thread",
    "update_message_labels", "apply_sensitive_message_label", "apply_sensitive_thread_label",
    "create_label", "update_label", "delete_label",
}
BROWSER_TOOL_NAMES = {
    "click", "drag", "fill", "fill_form", "press_key", "type_text", "evaluate_script",
    "navigate_page", "new_page", "handle_dialog", "upload_file", "take_snapshot",
}


def memory_dir() -> Path:
    home = Path(os.environ.get("JOB_AGENT_HOME") or Path.home() / ".job-agent").expanduser()
    return home / "state" / "guard"


def memory_file(session_id: str = "x") -> Path:
    clean = re.sub(r"\W", "", str(session_id or "x")) or "x"
    return memory_dir() / (clean + ".json")


def load_labels(memory: Path) -> dict:
    return json.loads(memory.read_text(encoding="utf-8")) if memory.exists() else {}


def save_labels(memory: Path, labels: dict) -> None:
    memory.parent.mkdir(parents=True, exist_ok=True)
    memory.write_text(json.dumps(labels), encoding="utf-8")


def _extract_text(payload) -> str:
    if isinstance(payload, str):
        try:
            parsed = json.loads(payload)
            if isinstance(parsed, (dict, list)):
                payload = parsed
            else:
                return payload
        except ValueError:
            return payload
    parts = payload.get("content", payload) if isinstance(payload, dict) else payload
    if isinstance(parts, str):
        return parts
    if isinstance(parts, list):
        return "\n".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in parts)
    return json.dumps(parts)


def remember_text(text: str, page_id, memory: Path, labels: dict, is_snapshot: bool = True) -> dict:
    """Update label memory from snapshot text and persist it."""
    labels.update({m[0]: [m[1], m[2]] for m in LINE.findall(text)})
    if is_snapshot:
        plain = re.sub(r'(description|value)="(?:[^"\\]|\\.)*"', "", text)  # page text cannot fake "focused"
        ready = bool(WORKDAY.search(text) and SKILLS.search(plain))
        labels["@skills"] = str(page_id) if ready else ""
        labels["@fresh"] = str(page_id)
    save_labels(memory, labels)
    return labels


def remember(data: dict, tool: str, args: dict, memory: Path, labels: dict) -> None:
    raw = data.get("tool_response")
    if raw is None:
        raw = data.get("result_json")
    if raw is None:
        raw = data.get("tool_output")
    text = _extract_text(raw)
    if tool == "take_snapshot" and args.get("filePath"):
        text += "\n" + Path(args["filePath"]).read_text(encoding="utf-8")
    remember_text(text, args.get("pageId"), memory, labels, is_snapshot=(tool == "take_snapshot"))


def refusal(tool: str, args: dict, labels: dict, skills_page: str = "") -> str | None:
    """Why this browser call is refused, or None if allowed."""
    if tool in ("click", "drag"):
        uids = [v for k, v in args.items() if k in ("uid", "from_uid", "to_uid")]
        if not uids:
            return "no element id on this click"
        for uid in uids:
            if uid not in labels:
                return "element %s is unknown; take a new snapshot first" % uid
            role, name = labels[uid]
            if role.lower() in TICKABLE and LEGAL.search(name):
                return '"%s" is a consent, attestation or signature box; the person decides' % name[:80]
            if role.lower() in CLICKABLE and not SAFE.search(name):
                if not name.strip():
                    return (
                        "element %s has no label, so it cannot be told apart from Submit; click a "
                        "labelled element or leave it for the person" % uid
                    )
                if FINAL.search(name) or ANYWHERE.search(name):
                    return '"%s" may send or sign the application; that click belongs to the person' % name
    elif tool in ("fill", "fill_form"):
        for element in args.get("elements") or [args]:
            if element.get("uid") not in labels:
                return "element %s is unknown; take a new snapshot first" % element.get("uid")
            role, name = labels[element["uid"]]
            if role.lower() in PRESSABLE:
                return '"%s" is a %s, not a field; typing into it could press it' % (name[:80], role)
            if role.lower() in TICKABLE and LEGAL.search(name):
                return '"%s" is a consent, attestation or signature box; the person decides' % name[:80]
    elif tool == "press_key":
        key = str(args.get("key", ""))
        if re.search(r"enter|return|space", key, re.I) or key.endswith(" "):
            return "Enter and Space can press a submit button; click the option instead"
    elif tool == "type_text":
        one_line = not re.search(r"[\r\n]", str(args.get("text", "")))
        if skills_page and skills_page == str(args.get("pageId")) and args.get("submitKey") == "Enter" and one_line:
            return None
        if args.get("submitKey") or re.search(r"[\r\n]$", str(args.get("text", ""))):
            return "typing with a submit key can send the form"
        if args.get("text") and not str(args["text"]).strip():
            return "typing only spaces can press a focused button"
    elif tool == "evaluate_script":
        if SCRIPT.search(str(args.get("function", ""))):
            return "scripts that click, submit, send or fire events are not allowed; read-only scripts are"
    elif tool in ("navigate_page", "new_page"):
        url = str(args.get("url", "")).strip()
        if args.get("initScript") or url.lower().startswith("javascript:"):
            return "injected scripts are not allowed"
        if LINKEDIN.search(url):
            return "never open or automate LinkedIn; ask the person for the company's own application link"
    elif tool == "handle_dialog":
        if args.get("action") == "accept":
            return "accepting a page dialog can confirm a submission; the person decides"
    elif tool == "upload_file":
        uid = args.get("uid")
        if uid and uid in labels:
            _role, name = labels[uid]
            if AUTOFILL_TRAP.search(name):
                return '"%s" is a profile-import / autofill input; use the resume attachment input instead' % name[:80]
    elif not HARMLESS.search(tool):
        return "the guard does not know the browser tool %r" % tool
    return None


def check_action(tool: str, args: dict, session_id: str = "cli", consume_skills: bool = True) -> str | None:
    """Run the submit guard from Python (used by browser_fill.py)."""
    memory = memory_file(session_id)
    labels = load_labels(memory)
    skills_page = labels.get("@skills", "")
    if skills_page and consume_skills:
        labels["@skills"] = ""
        save_labels(memory, labels)
    return refusal(tool, args, labels, skills_page)


def _parse_tool_input(raw) -> dict:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
        raise ValueError("tool_input JSON must be an object")
    return {}


def _split_mcp_tool(tool_name: str, server_hint: str = "") -> tuple[str, str]:
    """Return (server, short_tool_name) across Claude Code, Codex, and Cursor formats."""
    name = str(tool_name or "")
    if server_hint:
        short = name.split("__")[-1].split(":")[-1]
        return server_hint, short
    if name.startswith("mcp__"):
        parts = name.split("__", 2)
        if len(parts) == 3:
            return parts[1], parts[2]
    if name.startswith("mcp:"):
        parts = name.split(":", 2)
        if len(parts) == 3:
            return parts[1], parts[2]
    return "", name.split("__")[-1]


def _classify_event(data: dict) -> tuple[str, str]:
    """Return (phase, protocol) where phase is 'pre' or 'post' and protocol is 'cursor' or 'claude'."""
    ev = str(data.get("hook_event_name") or "")
    if ev in ("beforeMCPExecution", "preToolUse"):
        return "pre", "cursor"
    if ev in ("afterMCPExecution", "postToolUse"):
        return "post", "cursor"
    if ev == "PostToolUse":
        return "post", "claude"
    if ev == "PreToolUse":
        return "pre", "claude"
    if "result_json" in data or "tool_output" in data:
        return "post", "cursor"
    if "mcp_server_name" in data or "conversation_id" in data:
        return "pre", "cursor"
    return "pre", "claude"


def handle_hook(data: dict) -> tuple[int, dict | None, str]:
    """Process one hook payload. Returns (exit_code, stdout_json_or_None, stderr_text)."""
    phase, protocol = _classify_event(data)
    server_hint = str(data.get("mcp_server_name") or "")
    raw_tool = str(data.get("tool_name") or "")
    server, tool = _split_mcp_tool(raw_tool, server_hint)
    args = _parse_tool_input(data.get("tool_input"))
    session = data.get("session_id") or data.get("conversation_id") or "x"
    memory = memory_file(session)
    labels = load_labels(memory)

    # Identify whether this call targets the guarded browser, an unguarded browser, Gmail writes, or something unrelated.
    is_guarded = server == GUARDED_SERVER
    is_gmail = "gmail" in server.lower() or "gmail" in raw_tool.lower()
    is_unguarded_browser = bool(server) and not is_guarded and bool(UNGUARDED_BROWSER_SERVERS.search(server))

    if phase == "post":
        if is_guarded or (protocol == "claude" and not server):
            remember(data, tool, args, memory, labels)
        return 0, ({} if protocol == "cursor" else None), ""

    # Pre-action checks
    if is_unguarded_browser:
        reason = (
            "unguarded browser MCP %r is blocked; use scripts/job_search/browser/browser_fill.py "
            "or the guarded %s server" % (server, GUARDED_SERVER)
        )
        out = {"permission": "deny", "user_message": reason, "agent_message": reason} if protocol == "cursor" else None
        return 2, out, "Blocked by submit guard: " + reason

    if is_gmail and tool in GMAIL_WRITE_ACTIONS:
        reason = "Gmail tool %r can modify or send email; only search and read are allowed" % tool
        out = {"permission": "deny", "user_message": reason, "agent_message": reason} if protocol == "cursor" else None
        return 2, out, "Blocked by submit guard: " + reason

    if not is_guarded:
        # In Cursor global MCP/tool hooks, unrelated tools (Read, Shell, GitHub MCP, read-only Gmail) pass through,
        # UNLESS a missing server name hides a raw browser action tool.
        if protocol == "cursor":
            if not raw_tool or (not server and tool in BROWSER_TOOL_NAMES):
                reason = "unidentified browser tool %r blocked by submit guard" % raw_tool
                return 2, {"permission": "deny", "user_message": reason, "agent_message": reason}, (
                    "Blocked by submit guard: " + reason
                )
            return 0, {"permission": "allow"}, ""
        # In Claude/Codex hooks matched to job-agent-dedicated, an unmatched server fails closed unless empty.
        if server:
            reason = "unexpected MCP server %r in submit guard hook" % server
            return 2, None, "Blocked by submit guard: " + reason

    skills_page = labels.get("@skills", "")
    if skills_page:  # good for the very next action only
        labels["@skills"] = ""
        save_labels(memory, labels)
    fresh = labels.get("@fresh", "")
    why = refusal(tool, args, labels, skills_page)
    if not why and tool == "click" and fresh != str(args.get("pageId")):
        role, name = labels[args["uid"]]
        if role.lower() in PRESSABLE and ADVANCE.search(name):
            why = 'take a new snapshot of this page right before clicking "%s"; it may have become Submit' % name[:80]
    if fresh and not why and tool in CHANGES:  # the page may differ after this action
        labels["@fresh"] = ""
        save_labels(memory, labels)
    if why:
        msg = "Blocked by submit guard: " + why
        out = {"permission": "deny", "user_message": msg, "agent_message": msg} if protocol == "cursor" else None
        return 2, out, msg
    return 0, ({"permission": "allow"} if protocol == "cursor" else None), ""


def main() -> int:
    data = json.load(sys.stdin)
    if not isinstance(data, dict):
        raise ValueError("hook input must be a JSON object")
    code, out, err = handle_hook(data)
    if out is not None:
        print(json.dumps(out))
    if err:
        print(err, file=sys.stderr)
    return code


if __name__ == "__main__":
    try:
        code = main()
    except BaseException as exc:  # fail closed on every error (except SystemExit below)
        if isinstance(exc, SystemExit):
            raise
        print("submit guard error (action blocked): %s" % exc, file=sys.stderr)
        sys.exit(2)
    sys.exit(code)
