"""Tests for scripts/job_search/browser/browser_fill.py.

Includes:
  1. Fast deterministic tests using a local mock HTTP + RFC 6455 WebSocket CDP server.
  2. Real headless Chrome end-to-end test against a local HTML application form (runs automatically
     when Chrome is installed on the machine).
"""

import base64
import contextlib
import hashlib
import http.server
import io
import json
import os
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROWSER = ROOT / "scripts" / "job_search" / "browser"
sys.path.insert(0, str(BROWSER))
import browser_fill as bf  # noqa: E402
import launch_chrome  # noqa: E402
import upload_guard  # noqa: E402


# ------------------------------------------------------------------ minimal local mock CDP server


def _ws_read_frame(conn):
    def exact(n):
        buf = bytearray()
        while len(buf) < n:
            chunk = conn.recv(n - len(buf))
            if not chunk:
                return None
            buf.extend(chunk)
        return bytes(buf)

    hdr = exact(2)
    if not hdr:
        return None, None
    opcode = hdr[0] & 0x0F
    masked = bool(hdr[1] & 0x80)
    length = hdr[1] & 0x7F
    if length == 126:
        length = struct.unpack("!H", exact(2))[0]
    elif length == 127:
        length = struct.unpack("!Q", exact(8))[0]
    mask = exact(4) if masked else b""
    payload = exact(length)
    if masked:
        payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
    return opcode, payload


def _ws_send_text(conn, text):
    data = text.encode("utf-8")
    hdr = bytearray([0x81])
    if len(data) < 126:
        hdr.append(len(data))
    elif len(data) < 65536:
        hdr.append(126)
        hdr.extend(struct.pack("!H", len(data)))
    else:
        hdr.append(127)
        hdr.extend(struct.pack("!Q", len(data)))
    conn.sendall(bytes(hdr) + data)


class MockCDPServer:
    """Serves /json/version, /json/list, /json/new, and a ws://.../devtools/page/P1 endpoint."""

    def __init__(self, url="https://jobs.example.com/apply", ax_nodes=None):
        self.url = url
        self.title = "Apply — Fernway"
        self.calls = []
        self.values = {101: "old@example.com"}
        self.uploaded = []
        self.ax_nodes = ax_nodes or [
            {"role": {"value": "textbox"}, "name": {"value": "Email"}, "value": {"value": "old@example.com"},
             "backendDOMNodeId": 101, "properties": [{"name": "focusable", "value": {"value": True}}]},
            {"role": {"value": "button"}, "name": {"value": "Save and Continue"}, "backendDOMNodeId": 102, "properties": []},
            {"role": {"value": "button"}, "name": {"value": "Submit application"}, "backendDOMNodeId": 103, "properties": []},
            {"role": {"value": "checkbox"}, "name": {"value": "I agree to the privacy policy"}, "backendDOMNodeId": 104, "properties": []},
            {"role": {"value": "button"}, "name": {"value": ""}, "backendDOMNodeId": 105, "properties": []},
        ]
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.sock.listen(16)
        self._stop = False
        self._thread = threading.Thread(target=self._serve, daemon=True)
        self._thread.start()

    def close(self):
        self._stop = True
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        while not self._stop:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                break
            threading.Thread(target=self._handle, args=(conn,), daemon=True).start()

    def _handle(self, conn):
        try:
            raw = b""
            while b"\r\n\r\n" not in raw:
                chunk = conn.recv(4096)
                if not chunk:
                    return
                raw += chunk
            head = raw.split(b"\r\n\r\n", 1)[0].decode("iso-8859-1")
            lines = head.split("\r\n")
            method, path, _ = lines[0].split(" ", 2)
            headers = {k.lower(): v.strip() for l in lines[1:] if ":" in l for k, v in [l.split(":", 1)]}
            if headers.get("upgrade", "").lower() == "websocket":
                key = headers["sec-websocket-key"]
                accept = base64.b64encode(hashlib.sha1((key + bf.WS_GUID).encode()).digest()).decode()
                conn.sendall(
                    f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                    f"Sec-WebSocket-Accept: {accept}\r\n\r\n".encode("ascii")
                )
                self._ws_loop(conn)
                return
            if path.startswith("/json/version"):
                body = json.dumps({"Browser": "MockChrome"}).encode()
            elif path.startswith("/json/list"):
                body = json.dumps([{
                    "id": "P1", "type": "page", "title": self.title, "url": self.url,
                    "webSocketDebuggerUrl": f"ws://127.0.0.1:{self.port}/devtools/page/P1",
                }]).encode()
            elif path.startswith("/json/new"):
                body = json.dumps({"id": "P2", "title": "", "url": self.url}).encode()
            else:
                conn.sendall(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n")
                return
            conn.sendall(
                f"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n".encode() + body
            )
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def _ws_loop(self, conn):
        while True:
            opcode, payload = _ws_read_frame(conn)
            if opcode is None or opcode == 0x8:
                break
            req = json.loads(payload.decode("utf-8"))
            rid, method, params = req["id"], req["method"], req.get("params") or {}
            self.calls.append((method, params))
            result = self._dispatch(method, params)
            _ws_send_text(conn, json.dumps({"id": rid, "result": result}))

    def _dispatch(self, method, params):
        if method == "Runtime.evaluate":
            expr = params.get("expression", "")
            if "location.href" in expr and "document.title" in expr and "fields" not in expr:
                return {"result": {"value": {"url": self.url, "title": self.title}}}
            if expr == "location.href":
                return {"result": {"value": self.url}}
            if "fields" in expr:
                return {"result": {"value": {"url": self.url, "title": self.title,
                                             "fields": [{"label": "Email", "value": self.values[101]}], "errors": []}}}
            return {"result": {"value": self.title}}
        if method == "Accessibility.getFullAXTree":
            return {"nodes": self.ax_nodes}
        if method == "Accessibility.getPartialAXTree":
            return {"nodes": [n for n in self.ax_nodes if n["backendDOMNodeId"] == params["backendNodeId"]]
                    or [{"ignored": True}]}
        if method == "DOM.getDocument":
            return {"root": {"nodeId": 1}}
        if method == "DOM.querySelectorAll":
            return {"nodeIds": [201, 202]}
        if method == "DOM.describeNode":
            nid = params["nodeId"]
            return {"node": {"backendNodeId": nid}}
        if method == "DOM.resolveNode":
            return {"object": {"objectId": f"obj-{params['backendNodeId']}"}}
        if method == "Runtime.callFunctionOn":
            oid = params["objectId"]
            fn = params["functionDeclaration"]
            if "/* covered */" in fn:
                return {"result": {"value": ""}}
            if "/* focus */" in fn:
                return {"result": {"value": True}}
            if "/* select */" in fn:
                return {"result": {"value": None}}
            if "labels" in fn:
                return {"result": {"value": "Resume upload" if oid == "obj-201" else "Autofill with resume"}}
            if "value" in fn:
                return {"result": {"value": self.values.get(101, "")}}
            return {"result": {"value": None}}
        if method == "DOM.getBoxModel":
            return {"model": {"content": [10, 10, 50, 10, 50, 30, 10, 30]}}
        if method == "Input.insertText":
            self.values[101] = params["text"]
            return {}
        if method == "DOM.setFileInputFiles":
            self.uploaded.append((params["backendNodeId"], params["files"]))
            return {}
        if method == "Page.captureScreenshot":
            return {"data": base64.b64encode(b"\x89PNG\r\n\x1a\n").decode()}
        return {}


class MockCDPBrowserFillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.profile = self.home / "chrome-profile"
        self.profile.mkdir()
        self.server = MockCDPServer()
        self.addCleanup(self.server.close)
        # Write ownership marker for our mock server port using our own live PID
        (self.profile / launch_chrome.MARKER).write_text(
            json.dumps({"port": self.server.port, "pid": os.getpid()}), encoding="utf-8"
        )
        self.old_env = os.environ.get("JOB_AGENT_HOME")
        os.environ["JOB_AGENT_HOME"] = str(self.home)
        self.addCleanup(self._restore_env)

    def _restore_env(self):
        if self.old_env is None:
            os.environ.pop("JOB_AGENT_HOME", None)
        else:
            os.environ["JOB_AGENT_HOME"] = self.old_env

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = bf.main(["--port", str(self.server.port), "--profile", str(self.profile)] + list(args))
        return code, out.getvalue(), err.getvalue()

    def test_refuses_unowned_port_by_default(self):
        (self.profile / launch_chrome.MARKER).unlink()
        code, _out, err = self.run_cli("pages")
        self.assertEqual(code, 2)
        self.assertIn("not owned", err)

    def test_open_blocks_linkedin_and_javascript(self):
        self.assertEqual(self.run_cli("open", "--url", "https://www.linkedin.com/jobs/view/1")[0], 2)
        self.assertEqual(self.run_cli("open", "--url", "javascript:alert(1)")[0], 2)
        code, out, _ = self.run_cli("open", "--url", "https://jobs.example.com/apply")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["page_id"], "P2")

    def test_snapshot_guarded_click_type_key_eval_and_upload(self):
        # Click before snapshot -> blocked, zero CDP mouse events
        self.assertEqual(self.run_cli("click", "--page", "P1", "--uid", "e2")[0], 2)
        self.assertEqual([c for c in self.server.calls if c[0].startswith("Input.")], [])

        code, snap, _ = self.run_cli("snapshot", "--page", "P1")
        self.assertEqual(code, 0)
        self.assertIn('uid=e2 button "Save and Continue"', snap)
        self.assertIn('uid=e3 button "Submit application"', snap)
        self.assertIn('uid=e6 input "Resume upload" file', snap)
        self.assertIn('uid=e7 input "Autofill with resume" file', snap)

        # Blocked clicks: Submit (e3), Privacy checkbox (e4), Blank button (e5)
        for uid in ("e3", "e4", "e5"):
            with self.subTest(blocked_uid=uid):
                before = len(self.server.calls)
                c, _o, e = self.run_cli("click", "--page", "P1", "--uid", uid)
                self.assertEqual(c, 2, e)
                self.assertEqual(len(self.server.calls), before)  # guard stopped BEFORE CDP

        # Allowed click: Save and Continue (e2)
        c, o, e = self.run_cli("click", "--page", "P1", "--uid", "e2")
        self.assertEqual(c, 0, e)
        self.assertTrue(json.loads(o)["ok"])

        # Blocked typing: Enter submit key, consent checkbox
        self.assertEqual(self.run_cli("type", "--page", "P1", "--uid", "e1", "--text", "a", "--submit-key", "Enter")[0], 2)
        self.assertEqual(self.run_cli("type", "--page", "P1", "--uid", "e4", "--text", "x")[0], 2)

        # Allowed typing with --clear
        c, o, e = self.run_cli("type", "--page", "P1", "--uid", "e1", "--text", "jordan@example.com", "--clear")
        self.assertEqual(c, 0, e)
        self.assertEqual(json.loads(o)["value"], "jordan@example.com")

        # Keys: Enter blocked, Tab allowed
        self.assertEqual(self.run_cli("press-key", "--page", "P1", "--key", "Enter")[0], 2)
        self.assertEqual(self.run_cli("press-key", "--page", "P1", "--key", "Tab")[0], 0)

        # Eval: mutating blocked, read-only allowed
        self.assertEqual(self.run_cli("eval", "--page", "P1", "--fn", "() => document.forms[0].submit()")[0], 2)
        c, o, _ = self.run_cli("eval", "--page", "P1", "--fn", "() => document.title")
        self.assertEqual(c, 0)
        self.assertEqual(json.loads(o)["value"], "Apply — Fernway")

        # Upload: unstamped PDF blocked, autofill trap blocked, stamped PDF allowed
        pdf = self.home / "Jordan-Resume.pdf"
        pdf.write_bytes(b"%PDF-1.4\nfake resume\n")
        stamp = self.home / "gate.json"
        self.assertEqual(self.run_cli("upload", "--page", "P1", "--uid", "e6", "--pdf", str(pdf), "--stamp", str(stamp))[0], 2)
        res = upload_guard.stamp(pdf, stamp, [sys.executable, "-c", "print('ok')"])
        self.assertEqual(res["verdict"], "PASS")
        self.assertEqual(self.run_cli("upload", "--page", "P1", "--uid", "e7", "--pdf", str(pdf), "--stamp", str(stamp))[0], 2)
        c, o, e = self.run_cli("upload", "--page", "P1", "--uid", "e6", "--pdf", str(pdf), "--stamp", str(stamp))
        self.assertEqual(c, 0, e)
        self.assertEqual(self.server.uploaded, [(201, [str(pdf)])])

        # Read-back & screenshot
        c, o, _ = self.run_cli("read-back", "--page", "P1")
        self.assertEqual(c, 0)
        self.assertEqual(json.loads(o)["fields"][0]["value"], "jordan@example.com")
        shot = self.home / "shot.png"
        self.assertEqual(self.run_cli("screenshot", "--page", "P1", "--out", str(shot))[0], 0)
        self.assertTrue(shot.read_bytes().startswith(b"\x89PNG"))


FORM_HTML = b"""<!doctype html>
<html><head><meta charset="utf-8"><title>Fernway Application</title></head>
<body>
  <h1>Senior ML Platform Engineer</h1>
  <form id="app" onsubmit="event.preventDefault(); document.getElementById('status').textContent='SUBMITTED';">
    <label for="name">Full Name</label>
    <input id="name" name="name" type="text" value="Prefilled" required><br>
    <label for="email">Email</label>
    <input id="email" name="email" type="email" required><br>
    <label for="resume">Resume PDF</label>
    <input id="resume" name="resume" type="file"><br>
    <label><input id="privacy" type="checkbox"> I agree to the privacy policy</label><br>
    <fieldset><legend>Can you work in the US?</legend><label><input type="radio" name="us"> Yes</label></fieldset>
    <label for="years">Years</label>
    <select id="years"><option>Choose</option><option>2-4</option></select>
    <button id="later" type="submit">Next</button>
    <button id="save" type="button" onclick="document.getElementById('status').textContent='DRAFT_SAVED'">Save Draft</button>
    <button id="submit" type="submit">Submit application</button>
  </form>
  <div id="status">OPEN</div>
</body></html>
"""


OTHER_HTML = b"<!doctype html><title>Other</title>" + b"<button type=button>Extra</button>" * 20


@unittest.skipUnless(launch_chrome.find_chrome(), "Google Chrome / Chromium is not installed")
class HeadlessChromeE2ETest(unittest.TestCase):
    def test_real_chrome_fill_upload_and_block_submit(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            profile = home / "chrome-profile"
            # Pick two free local ports: one for the form server, one for Chrome CDP.
            with socket.socket() as s1, socket.socket() as s2:
                s1.bind(("127.0.0.1", 0))
                s2.bind(("127.0.0.1", 0))
                form_port = s1.getsockname()[1]
                cdp_port = s2.getsockname()[1]

            class Handler(http.server.BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html")
                    self.end_headers()
                    self.wfile.write(OTHER_HTML if self.path == "/other" else FORM_HTML)

                def log_message(self, *_args):
                    pass

            httpd = http.server.HTTPServer(("127.0.0.1", form_port), Handler)
            self.addCleanup(httpd.shutdown)
            self.addCleanup(httpd.server_close)
            threading.Thread(target=httpd.serve_forever, daemon=True).start()

            env = dict(os.environ, JOB_AGENT_HOME=str(home))
            launch = subprocess.run(
                [sys.executable, str(BROWSER / "launch_chrome.py"), "--port", str(cdp_port),
                 "--profile", str(profile), "--headless"],
                capture_output=True, text=True, env=env,
            )
            self.assertEqual(launch.returncode, 0, launch.stdout + launch.stderr)
            marker = json.loads((profile / launch_chrome.MARKER).read_text(encoding="utf-8"))

            def cleanup_chrome():
                try:
                    os.killpg(os.getpgid(marker["pid"]), signal.SIGTERM)
                except OSError:
                    try:
                        os.kill(marker["pid"], signal.SIGTERM)
                    except OSError:
                        pass

            self.addCleanup(cleanup_chrome)

            def cli(*args):
                return subprocess.run(
                    [sys.executable, str(BROWSER / "browser_fill.py"), "--port", str(cdp_port),
                     "--profile", str(profile)] + list(args),
                    capture_output=True, text=True, env=env,
                )

            opened = cli("open", "--url", f"http://127.0.0.1:{form_port}/")
            self.assertEqual(opened.returncode, 0, opened.stderr)
            page_id = json.loads(opened.stdout)["page_id"]

            # Wait briefly for Chrome to finish parsing the local HTML page
            snap_text = ""
            for _ in range(10):
                snap = cli("snapshot", "--page", page_id)
                if snap.returncode == 0 and "Full Name" in snap.stdout:
                    snap_text = snap.stdout
                    break
                time.sleep(0.2)
            self.assertIn("Full Name", snap_text)

            def find_uid(needle):
                for line in snap_text.splitlines():
                    if needle in line:
                        return line.strip().split()[0].split("=", 1)[1]
                self.fail(f"{needle!r} not in snapshot:\n{snap_text}")

            name_uid = find_uid('"Full Name"')
            email_uid = find_uid('"Email"')
            file_uid = find_uid('"Resume PDF"')
            privacy_uid = find_uid("privacy policy")
            save_uid = find_uid('"Save Draft"')
            submit_uid = find_uid('"Submit application"')

            # Fill name (with --clear so 'Prefilled' is replaced) and email
            self.assertEqual(cli("type", "--page", page_id, "--uid", name_uid, "--text", "Jordan Rivera", "--clear").returncode, 0)
            self.assertEqual(cli("type", "--page", page_id, "--uid", email_uid, "--text", "jordan@example.com").returncode, 0)

            # Stamp and upload PDF
            pdf = home / "Jordan-Resume.pdf"
            pdf.write_bytes(b"%PDF-1.4\n% fictional\n")
            stamp = home / "gate.json"
            self.assertEqual(upload_guard.stamp(pdf, stamp, [sys.executable, "-c", "print('pass')"])["verdict"], "PASS")
            up = cli("upload", "--page", page_id, "--uid", file_uid, "--pdf", str(pdf), "--stamp", str(stamp))
            self.assertEqual(up.returncode, 0, up.stderr)

            # Safe click works; consent checkbox, Submit button, and Enter are blocked
            self.assertEqual(cli("click", "--page", page_id, "--uid", save_uid).returncode, 0)
            self.assertEqual(cli("click", "--page", page_id, "--uid", privacy_uid).returncode, 2)
            self.assertEqual(cli("click", "--page", page_id, "--uid", submit_uid).returncode, 2)
            self.assertEqual(cli("press-key", "--page", page_id, "--key", "Enter").returncode, 2)

            # Ways around the label check: typing into the button, Space, and a dropdown
            self.assertEqual(cli("type", "--page", page_id, "--uid", submit_uid, "--text", "x").returncode, 2)
            self.assertEqual(cli("press-key", "--page", page_id, "--key", "Space").returncode, 2)
            years_uid = find_uid('"Years"')
            self.assertEqual(cli("type", "--page", page_id, "--uid", years_uid, "--text", "9").returncode, 1)
            self.assertEqual(cli("type", "--page", page_id, "--uid", years_uid, "--text", "2-4").returncode, 0)

            # A second tab reuses the same uids for other controls: the first tab's button stays blocked
            other = json.loads(cli("open", "--url", f"http://127.0.0.1:{form_port}/other").stdout)["page_id"]
            for _ in range(10):
                if f"uid={submit_uid} button" in cli("snapshot", "--page", other).stdout:
                    break
                time.sleep(0.2)
            else:
                self.fail("the second tab did not load")
            self.assertEqual(cli("click", "--page", page_id, "--uid", submit_uid).returncode, 2)

            # A button renamed after the snapshot, and a button covered by another one
            def rename(script):
                with bf.CDPClient(bf.resolve_page(cdp_port, page_id)["ws"]) as cdp:
                    cdp.call("Runtime.evaluate", {"expression": script})
            rename("document.getElementById('later').innerText = 'Submit application'")
            self.assertEqual(cli("click", "--page", page_id, "--uid", find_uid('button "Next"')).returncode, 2)
            rename("document.getElementById('submit').style.cssText = 'position:fixed;inset:0;width:100%;height:100%'")
            self.assertEqual(cli("click", "--page", page_id, "--uid", save_uid).returncode, 2)

            # Verify read-back and that the form was NEVER submitted
            rb = cli("read-back", "--page", page_id)
            self.assertEqual(rb.returncode, 0, rb.stderr)
            fields = {f["label"]: f for f in json.loads(rb.stdout)["fields"]}
            self.assertEqual(fields["Full Name"]["value"], "Jordan Rivera")
            self.assertEqual(fields["Email"]["value"], "jordan@example.com")
            self.assertEqual(fields["Resume PDF"]["files"][0]["name"], "Jordan-Resume.pdf")
            self.assertFalse(fields["I agree to the privacy policy"]["checked"])
            self.assertEqual(fields["Yes"]["question"], "Can you work in the US?")
            self.assertIn("2-4", [f.get("value") for f in fields.values()])

            status = cli("eval", "--page", page_id, "--fn", "() => document.getElementById('status').textContent")
            self.assertEqual(json.loads(status.stdout)["value"], "DRAFT_SAVED")


if __name__ == "__main__":
    unittest.main()
