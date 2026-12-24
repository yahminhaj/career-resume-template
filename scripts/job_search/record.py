#!/usr/bin/env python3
"""Record one application in the queue, the tracker and the notes, in one step.

  record.py '{"company": "Fernway Labs", "role": "ML Engineer", "req_id": "123", "status": "Ready",
              "link": "https://...", "resume_used": "/abs/Resume.pdf", "pay": "...", "location": "...",
              "fit_notes": "strong: ...", "employer_published": "2026-12-01", "source": "..."}'

A second call for the same company and req_id updates the record: send only what changed. "notes" are
added to the old ones. Statuses: Ready, "Needs you: <reason>", Submitted, Assessment, Interview,
Offer, Rejected, Ghosted, Withdrawn. Submitted needs a "receipt_id", such as gmail:<message id>,
"site confirmation" or "told by the person": a filled form is not a submitted one.
"""

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

from common import STATE, plugin, tracker_path

FIELDS = ("link", "date", "resume_used", "status", "receipt_id", "notes", "pay", "location")


def run(script, *args):
    result = subprocess.run([sys.executable, str(plugin() / script)] + list(args), capture_output=True, text=True)
    if result.returncode:
        sys.exit((result.stdout + result.stderr).strip())


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    job = json.loads(sys.argv[1])
    missing = [k for k in ("company", "role", "req_id", "status") if not job.get(k)]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    sys.path.insert(0, str(plugin() / "tracker/scripts"))
    import tracker_csv

    tracker, queue, status = tracker_path(), str(STATE / "queue.json"), job["status"]
    old = tracker_csv.find(tracker_csv.load(tracker), job["company"], job["req_id"])
    if status == "Submitted" and not (job.get("receipt_id") or (old or {}).get("receipt_id")):
        sys.exit("Submitted needs a receipt_id: an email, a confirmation page, or the person's word")
    entry = {k: v for k, v in job.items() if k not in ("status", "role", "notes", "receipt_id")}
    entry.update(title=job["role"], discovered=job.get("discovered") or dt.date.today().isoformat())
    run("job-gate/scripts/apply_queue.py", "--queue", queue, "add", "--json", json.dumps(entry))  # no-op when queued
    if not old or (status == "Submitted" and old["status"] != "Submitted"):
        job.setdefault("date", dt.date.today().isoformat())
    if old and old["notes"] and job.get("notes"):
        job["notes"] = old["notes"] + " | " + job["notes"]
    ident = ["--company", job["company"], "--req-id", job["req_id"]]
    options = [x for f in FIELDS if job.get(f) for x in ("--" + f.replace("_", "-"), job[f])]
    run("tracker/scripts/tracker_csv.py", "--file", str(tracker), "update" if old else "add",
        *(ident + ["--role", job["role"]] + options))
    state = "NEEDS YOU: " + status.partition(": ")[2] if status.startswith("Needs you") else "FILLED"
    run("job-gate/scripts/apply_queue.py", "--queue", queue, "set", *(ident + ["--state", state]))
    print("%s: %s | %s | %s" % ("updated" if old else "added", job["company"], job["role"], status))
    sys.exit(subprocess.run([sys.executable, str(Path(__file__).with_name("sync_vault.py"))]).returncode)


if __name__ == "__main__":
    main()
