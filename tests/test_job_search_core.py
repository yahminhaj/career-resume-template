"""Tests for the built-in job-search core modules and Chrome/upload helpers."""

import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / "scripts" / "job_search" / "core"
BROWSER = ROOT / "scripts" / "job_search" / "browser"
sys.path.insert(0, str(CORE))
sys.path.insert(0, str(BROWSER))

import apply_queue  # noqa: E402
import gate  # noqa: E402
import launch_chrome  # noqa: E402
import mock_inbox  # noqa: E402
import notify  # noqa: E402
import posting_time  # noqa: E402
import prefs_yaml  # noqa: E402
import run_state  # noqa: E402
import sync_status  # noqa: E402
import tracker_csv  # noqa: E402
import upload_guard  # noqa: E402
import writecheck  # noqa: E402

UTC = dt.timezone.utc


class CoreModulesTests(unittest.TestCase):
    def test_prefs_yaml_reads_repo_template(self):
        path = ROOT / "scripts/job_search/templates/preferences.yaml"
        data = prefs_yaml.load(path)
        self.assertEqual(data["browser"]["mode"], "dedicated")
        self.assertFalse(data["auto_submit"])
        self.assertTrue(data["dry_run"])
        self.assertIn("Senior", data["exclude_title_words"])

    def test_posting_time_objectid_and_checkpoint(self):
        ts = posting_time.first_seen("670000000000000000000000")
        self.assertIsNotNone(ts)
        self.assertIsNone(posting_time.first_seen("not-an-oid"))
        now = dt.datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
        w = posting_time.window({"job_key": "abc", "publish_time": "2026-12-25T10:00:00+00:00"}, now, max_hours=24)
        self.assertFalse(w["full_window"])
        self.assertEqual(w["stop_at"], "abc")
        items, hit = posting_time.cut_at_checkpoint(["1", "2", "abc", "3"], "abc")
        self.assertTrue(hit)
        self.assertEqual(items, ["1", "2"])

    def test_gate_rules_and_caps(self):
        prefs = {
            "target_roles": ["Machine Learning Engineer"],
            "exclude_title_words": ["Principal"],
            "locations": ["Seattle"],
            "remote_ok": True,
            "pay_floor": {"amount": 120000, "unit": "year", "missing_pay": "allow"},
            "companies_to_skip": ["CurrentCo"],
            "freshness": {"employer_max_days": 30},
            "genai_restriction": "flag",
            "prior_check": {"fail_closed": True, "sources": ["tracker"]},
            "caps": {"per_company_default": 2, "best_per_company": 1},
        }
        now = dt.datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
        good = {
            "company": "Fernway", "title": "Machine Learning Engineer", "req_id": "R1",
            "location": "Remote", "pay_text": "$140,000 - $160,000 / year",
            "employer_published": "2026-12-20T00:00:00+00:00", "link": "https://jobs.example.com/1",
            "prior_check": {"tracker": "clear"}, "fit": 9,
        }
        sibling = dict(good, req_id="R2", title="Machine Learning Engineer II", fit=5)
        bad_linkedin = dict(good, company="Other", req_id="R3", apply_url="https://www.linkedin.com/jobs/view/9")
        bad_skip = dict(good, company="CurrentCo", req_id="R4")
        bad_prior = dict(good, company="NoCheck", req_id="R5", prior_check={})
        res = gate.run([good, sibling, bad_linkedin, bad_skip, bad_prior], prefs, [], apply_queue.empty(), now)
        self.assertEqual([e["req_id"] for e in res["passes"]], ["R1"])
        self.assertEqual([e["req_id"] for e in res["dropped"]], ["R2"])
        self.assertIn("linkedin_only", res["cuts"])
        self.assertIn("skip_list", res["cuts"])
        self.assertEqual(len(res["prior_check_failed"]), 1)
        self.assertIn("1. Passes", gate.report(res))

    def test_apply_queue_lifecycle(self):
        q = apply_queue.empty()
        _, created = apply_queue.add(q, {"company": "Fernway", "title": "ML", "req_id": "1"})
        self.assertTrue(created)
        _, created2 = apply_queue.add(q, {"company": "Fernway Inc.", "title": "ML", "req_id": "1"})
        self.assertFalse(created2)
        self.assertEqual(len(apply_queue.next_batch(q, 5)), 1)
        apply_queue.set_state(q, {"company": "Fernway", "req_id": "1"}, "FILLED")
        self.assertEqual(len(apply_queue.next_batch(q, 5)), 0)
        with self.assertRaises(ValueError):
            apply_queue.remove(q, {"company": "Fernway", "req_id": "1"}, "")
        apply_queue.remove(q, {"company": "Fernway", "req_id": "1"}, "gmail:abc")
        self.assertEqual(len(q["entries"]), 0)
        self.assertEqual(len(q["removed"]), 1)

    def test_tracker_csv_and_sync_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp) / "tracker.csv"
            pdf = Path(tmp) / "Resume.pdf"
            pdf.write_bytes(b"%PDF-1.4\n")
            rows = []
            tracker_csv.record_submit(
                rows, {"company": "Fernway", "role": "ML Engineer", "req_id": "REQ-9"},
                str(pdf), str(Path(tmp) / "rb.json"), receipt_id="gmail:1",
            )
            tracker_csv.save(tpath, rows)
            self.assertEqual(tracker_csv.audit(tracker_csv.load(tpath)), [])

            inbox = Path(tmp) / "inbox"
            mock_inbox.add(inbox, "hr@fernway.example.com", "me@example.com",
                           "Interview invitation for REQ-9 at Fernway",
                           "We would love to schedule a phone screen for REQ-9.",
                           date="2026-12-25T10:00:00+00:00")
            msgs = mock_inbox.load(inbox)
            plan = sync_status.plan(msgs, tracker_csv.load(tpath))
            self.assertEqual(len(plan["changes"]), 1)
            self.assertEqual(plan["changes"][0]["new"], "Interview")
            self.assertEqual(plan["alerts"], ["Interview from Fernway (REQ-9)"])

    def test_upload_guard_and_launch_chrome_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "Jordan-Resume.pdf"
            pdf.write_bytes(b"%PDF-1.4\n" + b"a" * 1024)
            st = Path(tmp) / "gate.json"
            self.assertEqual(upload_guard.stamp(pdf, st, [sys.executable, "-c", "pass"])["verdict"], "PASS")
            self.assertTrue(upload_guard.check(pdf, st)[0])
            self.assertTrue(upload_guard.verify(pdf, "Jordan-Resume.pdf", "1 KB")[0])
            pdf.write_bytes(b"%PDF-1.4\nchanged")
            self.assertFalse(upload_guard.check(pdf, st)[0])

            prof = Path(tmp) / "prof"
            prof.mkdir()
            (prof / launch_chrome.MARKER).write_text(json.dumps({"port": 9333, "pid": os.getpid()}), encoding="utf-8")
            self.assertTrue(launch_chrome.profile_owns_port(prof, 9333))
            self.assertFalse(launch_chrome.profile_owns_port(prof, 9222))

    def test_run_state_and_notify(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "run.lock"
            t0 = dt.datetime(2026, 12, 25, 10, 0, tzinfo=UTC)
            self.assertTrue(run_state.take_lock(lock, 3, now=t0)["locked"])
            self.assertFalse(run_state.take_lock(lock, 3, now=t0 + dt.timedelta(hours=1))["locked"])
            self.assertTrue(run_state.take_lock(lock, 3, now=t0 + dt.timedelta(hours=4))["replaced_stale"])
            run_state.release_lock(lock)

            log = Path(tmp) / "run-log.md"
            self.assertFalse(run_state.record_blocked(log, "screen locked", now=t0)["notify"])
            self.assertTrue(run_state.record_blocked(log, "screen locked", now=t0)["notify"])
            self.assertEqual(run_state.final_lines(["Fernway ML"]), ["READY: Fernway ML ready to review and submit"])

            kind, payload = notify.build_request({"method": "ntfy", "topic": "secret-topic"}, "Title", "Body", None)
            self.assertEqual(kind, "http")
            self.assertIn("secret-topic", payload.full_url)
            self.assertIsNotNone(notify.unsupported_reason({"method": "macos"}, platform="linux"))

    def test_writecheck_single_and_crossform(self):
        clean = writecheck.check("I rebuilt the serving path with a feature cache, cutting p95 latency from 820 ms to 310 ms.")
        self.assertTrue(clean["clean"])
        bad = writecheck.check("I am thrilled to leverage a robust solution — one project that stands out.")
        self.assertFalse(bad["clean"])
        joined = " ".join(bad["problems"])
        for tag in ("DASH", "AI-WORDS", "META", "OPENER"):
            self.assertIn(tag, joined)
        self.assertEqual(writecheck.normalize("“hi”\u200b"), '"hi"')
        dup = writecheck.crossform({
            "q1.txt": "At Quillfield I rebuilt the serving path around a precomputed feature cache.",
            "q2.txt": "At Quillfield I rebuilt the serving path around a precomputed cache too.",
        })
        self.assertFalse(dup["clean"])


if __name__ == "__main__":
    unittest.main()
