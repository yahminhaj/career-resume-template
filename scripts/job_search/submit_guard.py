#!/usr/bin/env python3
"""Claude Code hook: the agent cannot press the control that sends an application.

After each browser call it remembers the label of every element (uid) in the page snapshot.
Before each call it denies: clicks on submit-like controls or on elements it has not seen, consent
and signature boxes, Enter, scripts that click or send, and browser tools it does not know.
One exception: Workday's skills box only searches on Enter, so typing there may end with one Enter,
and only straight after a snapshot that shows the cursor in that box on a Workday page.
Your own clicks in Chrome are not affected. Any error in the guard also blocks the call.

It is a safety net on top of the written rules, not a guarantee: a site can give a submit button a
misleading label. setup_workspace.py registers it in .claude/settings.local.json.
"""

import json
import os
import re
import sys
from pathlib import Path

MEMORY = Path(os.environ.get("JOB_AGENT_HOME") or Path.home() / ".job-agent").expanduser() / "state/guard"
FINAL = re.compile(r"^\W*(submit|send|finish|complete|apply|confirm|i agree|agree|accept|sign)\b", re.I)
ANYWHERE = re.compile(r"\bsubmit\b|(send|complete|finish|finali[sz]e)\s+(my\s+|your\s+|the\s+)?application"
                      r"|\be-?sign(ed|ing|ature)?\b|signature", re.I)
SAFE = re.compile(r"^\W*(apply manually|apply filters?|complete later|accept (all )?cookies|send feedback)\W*$", re.I)
CLICKABLE = {"button", "link", "menuitem", "tab", "generic", "statictext", "image", "input", ""}
TICKABLE = {"checkbox", "switch", "radio"}
LEGAL = re.compile(r"certif|attest|\bi (have read|agree|acknowledge|consent|understand)|acknowledg|signature"
                   r"|true and (correct|complete)|terms (and|&|of)|privacy (policy|notice)", re.I)
LINE = re.compile(r'uid=(\S+)\s+(\S+)(?:\s+"((?:[^"\\]|\\.)*)")?')
SCRIPT = re.compile(r"\.\s*click|submit|dispatchEvent|\[\s*['\"`]|KeyboardEvent|MouseEvent|PointerEvent|fetch"
                    r"|XMLHttpRequest|sendBeacon|\beval\b|(?-i:\bFunction\s*\()|atob\s*\(\s*[^)'\"]*\+", re.I)
SKILLS = re.compile(r'^\s*uid=\S+ textbox "Type to Add Skills"(?=.*\sfocused\b)', re.M)
WORKDAY = re.compile(r'RootWebArea\b.*\burl="https://[\w.-]+\.myworkdayjobs\.com/')
# Tools that only look, wait, or handle tabs and files.
HARMLESS = re.compile(r"^(list|get|take|wait|performance|lighthouse)_|^(select|resize|close)_page$"
                      r"|^(hover|emulate|upload_file)$")


def remember(data, tool, args, memory, labels):
    response = data.get("tool_response")
    parts = response.get("content", response) if isinstance(response, dict) else response
    if isinstance(parts, str):
        text = parts
    elif isinstance(parts, list):
        text = "\n".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in parts)
    else:
        text = json.dumps(parts)
    if tool == "take_snapshot" and args.get("filePath"):  # saved to a file: read the labels there
        text += "\n" + Path(args["filePath"]).read_text(encoding="utf-8")
    labels.update({m[0]: [m[1], m[2]] for m in LINE.findall(text)})
    if tool == "take_snapshot":
        plain = re.sub(r'(description|value)="(?:[^"\\]|\\.)*"', "", text)  # page text cannot fake "focused"
        ready = WORKDAY.search(text) and SKILLS.search(plain)
        labels["@skills"] = str(args.get("pageId")) if ready else ""
    MEMORY.mkdir(parents=True, exist_ok=True)
    memory.write_text(json.dumps(labels), encoding="utf-8")


def refusal(tool, args, labels, skills_page=""):
    """Why this call is not allowed, or None. skills_page: the page whose cursor is in Workday's skills box."""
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
                    return ("element %s has no label, so it cannot be told apart from Submit; click a "
                            "labelled element or leave it for the person" % uid)
                if FINAL.search(name) or ANYWHERE.search(name):
                    return '"%s" may send or sign the application; that click belongs to the person' % name
    elif tool in ("fill", "fill_form"):
        for element in args.get("elements") or [args]:
            if element.get("uid") not in labels:
                return "element %s is unknown; take a new snapshot first" % element.get("uid")
            role, name = labels[element["uid"]]
            if role.lower() in TICKABLE and LEGAL.search(name):
                return '"%s" is a consent, attestation or signature box; the person decides' % name[:80]
    elif tool == "press_key":
        if re.search(r"enter|return", str(args.get("key", "")), re.I):
            return "Enter can submit a form; click the option instead"
    elif tool == "type_text":
        one_line = not re.search(r"[\r\n]", str(args.get("text", "")))
        if skills_page and skills_page == str(args.get("pageId")) and args.get("submitKey") == "Enter" and one_line:
            return None
        if args.get("submitKey") or re.search(r"[\r\n]$", str(args.get("text", ""))):
            return "typing with a submit key can send the form"
    elif tool == "evaluate_script":
        if SCRIPT.search(str(args.get("function", ""))):
            return "scripts that click, submit, send or fire events are not allowed; read-only scripts are"
    elif tool in ("navigate_page", "new_page"):
        if args.get("initScript") or str(args.get("url", "")).strip().lower().startswith("javascript:"):
            return "injected scripts are not allowed"
    elif tool == "handle_dialog":
        if args.get("action") == "accept":
            return "accepting a page dialog can confirm a submission; the person decides"
    elif not HARMLESS.search(tool):
        return "the guard does not know the browser tool %r" % tool
    return None


def main():
    data = json.load(sys.stdin)
    tool, args = data.get("tool_name", "").split("__")[-1], data.get("tool_input") or {}
    memory = MEMORY / (re.sub(r"\W", "", data.get("session_id", "x")) + ".json")
    labels = json.loads(memory.read_text(encoding="utf-8")) if memory.exists() else {}
    if data.get("hook_event_name") == "PostToolUse":
        return remember(data, tool, args, memory, labels)
    skills_page = labels.get("@skills", "")
    if skills_page:  # good for the very next action only
        labels["@skills"] = ""
        memory.write_text(json.dumps(labels), encoding="utf-8")
    return refusal(tool, args, labels, skills_page)


if __name__ == "__main__":
    try:
        why = main()
    except Exception as error:  # fail closed
        why = "guard error: %s" % error
    if why:
        print("submit guard: " + why, file=sys.stderr)
        sys.exit(2)
