#!/usr/bin/env python3
"""Write one Markdown note per application from tracker.csv, for Obsidian or any editor.

tracker.csv is the main copy. A status you set in a note (the `set_status` property) is moved into
the tracker first. Your text under "## My notes" and your `follow_up` date are always kept.
"""

import csv
import datetime as dt
import json
import re
import subprocess
import sys

from common import STATE, norm, plugin, tracker_path

MARK = "## My notes"
SENT = ("Submitted", "Assessment", "Interview", "Offer", "Rejected", "Ghosted")
PLAIN = ("posted", "discovered", "applied", "follow_up")  # dates stay unquoted so Obsidian sees dates


def rows(tracker):
    with tracker.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def prop(text, name):
    match = re.search(r"^%s:[ \t]*(.*)$" % name, text.split("\n---", 1)[0], re.M)
    value = match.group(1).strip() if match else ""
    return json.loads(value) if value.startswith('"') else value


def note_path(folder, row):
    name = "%s - %s" % (row["company"], row["role"]) + (" (%s)" % row["req_id"][:12] if row["req_id"] else "")
    return folder / (re.sub(r'[\\/:*?"<>|#^\[\]]+', " ", name).strip()[:140] + ".md")


def take_statuses(tracker, folder):
    """Move statuses set in the notes into the tracker. Returns the notes that failed."""
    failed = set()
    for row in rows(tracker):
        path = note_path(folder, row)
        want = prop(path.read_text(encoding="utf-8"), "set_status") if path.exists() else ""
        if not want or want == row["status"]:
            continue
        command = [sys.executable, str(plugin() / "tracker/scripts/tracker_csv.py"), "--file", str(tracker), "update",
                   "--company", row["company"], "--req-id", row["req_id"], "--role", row["role"], "--status", want]
        if want == "Submitted":
            notes = " | ".join(n for n in (row["notes"], "marked as submitted in the notes") if n)
            command += ["--date", dt.date.today().isoformat(), "--notes", notes]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode:
            failed.add(path)
            print("%s: %r not applied: %s" % (path.name, want, (result.stdout + result.stderr).strip()))
        else:
            print("status from the notes: %s | %s -> %s" % (row["company"], row["role"], want))
    return failed


def write_notes(tracker, folder, failed):
    queue_file = STATE / "queue.json"
    queue = json.loads(queue_file.read_text(encoding="utf-8")) if queue_file.exists() else {}
    info = {(norm(e.get("company")), norm(e.get("req_id"))): e for e in queue.get("entries", []) + queue.get("removed", [])}
    for row in rows(tracker):
        entry, path = info.get((norm(row["company"]), norm(row["req_id"])), {}), note_path(folder, row)
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        fit, (status, _, needs) = entry.get("fit_notes") or "", row["status"].partition(": ")
        fields = {
            "company": row["company"], "role": row["role"], "status": status, "needs": needs,
            "set_status": prop(old, "set_status") if path in failed else "",
            "match": fit.split(":")[0], "location": row["location"], "pay": row["pay"],
            "posted": str(entry.get("employer_published") or "")[:10], "discovered": entry.get("discovered") or row["date"],
            "applied": row["date"] if row["status"] in SENT else "", "follow_up": prop(old, "follow_up"),
            "source": entry.get("source", ""), "req_id": row["req_id"], "link": row["link"],
            "resume": row["resume_used"], "receipt": row["receipt_id"],
        }
        front = "\n".join(("%s: %s" % (k, json.dumps(v, ensure_ascii=False) if v and k not in PLAIN else v)).rstrip()
                          for k, v in fields.items())
        body = "---\n%s\n---\n\n[Open the application](%s)\n\n" % (front, row["link"])
        body += "**Why it matched:** %s\n\n" % fit if fit else ""
        body += "**Agent notes:** %s\n\n" % row["notes"] if row["notes"] else ""
        body += MARK + (old.split(MARK, 1)[1] if MARK in old else "\n\n")
        if body != old:
            path.write_text(body, encoding="utf-8")


def main():
    tracker = tracker_path()
    if not tracker.exists():
        sys.exit("no tracker at %s" % tracker)
    folder = tracker.parent / "Applications"
    folder.mkdir(parents=True, exist_ok=True)
    write_notes(tracker, folder, take_statuses(tracker, folder))
    table = rows(tracker)
    print("%d applications, %d waiting for you" % (len(table), sum(r["status"].startswith(("Needs you", "Ready")) for r in table)))


if __name__ == "__main__":
    main()
