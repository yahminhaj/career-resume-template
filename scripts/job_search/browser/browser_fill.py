#!/usr/bin/env python3
"""Guarded browser-fill CLI for job applications. Works in any AI coding agent.

Talks directly to the dedicated job-search Chrome profile over local Chrome DevTools Protocol
(CDP) using Python's standard library only — no Playwright, no Node.js, and no external plugin.

Every mutating action passes through submit_guard.py BEFORE any command reaches Chrome, and every
file upload passes through upload_guard.py to verify its SHA-256 build stamp. By default it also
verifies that launch_chrome.py started the browser on the target port, so it can never drive your
everyday Chrome by mistake.

Commands:
  browser_fill.py pages
  browser_fill.py open --url https://...
  browser_fill.py snapshot --page ID [--out FILE]
  browser_fill.py click --page ID --uid e5
  browser_fill.py type --page ID --uid e3 --text "Jordan" [--clear] [--submit-key Enter]   (dropdown: the exact option)
  browser_fill.py press-key --page ID --key Tab
  browser_fill.py upload --page ID --uid e9 --pdf /abs/Resume.pdf --stamp /abs/gate.json
  browser_fill.py read-back --page ID [--out FILE]
  browser_fill.py screenshot --page ID --out FILE.png
  browser_fill.py eval --page ID --fn "() => document.title"

Exit codes: 0 ok, 1 runtime/browser error, 2 blocked by submit guard or upload guard.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import socket
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import launch_chrome  # noqa: E402
import submit_guard  # noqa: E402
import upload_guard  # noqa: E402

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

INTERACTIVE_ROLES = {
    "button", "link", "textbox", "searchbox", "combobox", "listbox", "option",
    "checkbox", "radio", "switch", "tab", "menuitem", "menuitemcheckbox",
    "menuitemradio", "spinbutton", "slider", "heading", "alert", "status",
}

TEXT_ROLES = {"textbox", "searchbox", "combobox", "listbox", "spinbutton"}

SPECIAL_KEYS = {
    "Tab": ("Tab", "Tab", 9),
    "Enter": ("Enter", "Enter", 13),
    "Return": ("Enter", "Enter", 13),
    "Escape": ("Escape", "Escape", 27),
    "Backspace": ("Backspace", "Backspace", 8),
    "Delete": ("Delete", "Delete", 46),
    "Space": (" ", "Space", 32),
    "ArrowDown": ("ArrowDown", "ArrowDown", 40),
    "ArrowUp": ("ArrowUp", "ArrowUp", 38),
    "ArrowLeft": ("ArrowLeft", "ArrowLeft", 37),
    "ArrowRight": ("ArrowRight", "ArrowRight", 39),
    "Home": ("Home", "Home", 36),
    "End": ("End", "End", 35),
}


class GuardBlocked(Exception):
    """Action refused by submit_guard or upload_guard."""


class CDPError(Exception):
    """Chrome DevTools Protocol transport or command error."""


# ------------------------------------------------------------------ minimal RFC 6455 WebSocket


class CDPClient:
    """Tiny localhost RFC 6455 WebSocket client for Chrome DevTools Protocol (stdlib only)."""

    def __init__(self, ws_url: str, timeout: float = 15.0):
        parsed = urllib.parse.urlparse(ws_url)
        if parsed.scheme != "ws" or parsed.hostname not in ("127.0.0.1", "localhost"):
            raise CDPError(f"refusing non-local WebSocket URL: {ws_url!r}")
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        self.sock = socket.create_connection((parsed.hostname, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = bytearray()
        self._next_id = 0
        self._handshake(parsed.hostname, port, path)

    def _handshake(self, host: str, port: int, path: str) -> None:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self.sock.sendall(req)
        while b"\r\n\r\n" not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise CDPError("WebSocket handshake closed unexpectedly")
            self._buf.extend(chunk)
        head, _, rest = bytes(self._buf).partition(b"\r\n\r\n")
        self._buf = bytearray(rest)
        lines = head.decode("iso-8859-1").split("\r\n")
        if not lines or "101" not in lines[0]:
            raise CDPError(f"WebSocket upgrade failed: {lines[0] if lines else 'empty'}")
        headers = {k.lower().strip(): v.strip() for line in lines[1:] if ":" in line for k, v in [line.split(":", 1)]}
        expected = base64.b64encode(hashlib.sha1((key + WS_GUID).encode("ascii")).digest()).decode("ascii")
        if headers.get("sec-websocket-accept") != expected:
            raise CDPError("WebSocket handshake accept key mismatch")

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise CDPError("WebSocket connection closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        length = len(payload)
        header = bytearray([0x80 | opcode])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> str:
        chunks = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
            if opcode == 0x9:  # ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise CDPError("Chrome closed the DevTools session")
            chunks.append(payload)
            if fin:
                return b"".join(chunks).decode("utf-8")

    def call(self, method: str, params: dict | None = None) -> dict:
        self._next_id += 1
        req_id = self._next_id
        msg = json.dumps({"id": req_id, "method": method, "params": params or {}}).encode("utf-8")
        self._send_frame(0x1, msg)
        while True:
            reply = json.loads(self._recv_message())
            if reply.get("id") != req_id:
                continue
            if "error" in reply:
                err = reply["error"]
                raise CDPError(f"{method}: {err.get('message', err)}")
            return reply.get("result", {})

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass

    def __enter__(self) -> "CDPClient":
        return self

    def __exit__(self, *_exc) -> None:
        self.close()


# ------------------------------------------------------------------ Chrome tab & state helpers


def ensure_dedicated_chrome(port: int, profile: Path | None, allow_unverified: bool) -> None:
    if not launch_chrome.port_alive(port):
        raise CDPError(
            f"cannot reach the job-search Chrome on 127.0.0.1:{port}. If it is not open, start it with "
            "python3 scripts/job_search/browser/launch_chrome.py. If it is open, your agent's sandbox is "
            "blocking it (Codex does this by default): see docs/setup/agent-compatibility.md"
        )
    if allow_unverified:
        return
    prof = profile or (launch_chrome.workspace() / "chrome-profile")
    if not launch_chrome.profile_owns_port(prof, port):
        raise GuardBlocked(
            f"port {port} is not owned by the dedicated job-search Chrome profile ({prof}); "
            "refusing to touch another browser. Start the dedicated profile with launch_chrome.py."
        )


def list_pages(port: int) -> list[dict]:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as resp:
        targets = json.loads(resp.read().decode("utf-8"))
    return [
        {"page_id": t["id"], "title": t.get("title", ""), "url": t.get("url", ""),
         "ws": t.get("webSocketDebuggerUrl", "")}
        for t in targets
        if t.get("type") == "page" and t.get("webSocketDebuggerUrl")
    ]


def open_page(port: int, url: str) -> dict:
    url = url.strip()
    why = submit_guard.refusal("new_page", {"url": url}, {})
    if why:
        raise GuardBlocked(why)
    if not re.match(r"^https?://", url, re.I):
        raise GuardBlocked(f"only http:// or https:// URLs are allowed, got {url!r}")
    endpoint = f"http://127.0.0.1:{port}/json/new?{urllib.parse.quote(url, safe=':/?&=#%+-_.~')}"
    for method in ("PUT", "GET"):
        req = urllib.request.Request(endpoint, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                t = json.loads(resp.read().decode("utf-8"))
                return {"page_id": t["id"], "title": t.get("title", ""), "url": t.get("url", url)}
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "PUT":
                continue
            raise CDPError(f"could not open page: HTTP {exc.code}") from exc
    raise CDPError("could not open page")


def resolve_page(port: int, page_id: str) -> dict:
    pages = list_pages(port)
    exact = [p for p in pages if p["page_id"] == page_id]
    matches = exact or [p for p in pages if p["page_id"].startswith(page_id)]
    if len(matches) != 1:
        raise CDPError(f"page {page_id!r} not found (open pages: {[p['page_id'] for p in pages]})")
    page = matches[0]
    why = submit_guard.refusal("navigate_page", {"url": page["url"]}, {})
    if why:
        raise GuardBlocked(why)
    return page


def _nodes_file(session: str, page_id: str) -> Path:
    s = re.sub(r"\W", "", session) or "cli"
    p = re.sub(r"\W", "", page_id) or "page"
    return submit_guard.memory_dir() / f"nodes-{s}-{p}.json"


def _save_nodes(session: str, page_id: str, url: str, nodes: dict) -> None:
    path = _nodes_file(session, page_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"url": url, "nodes": nodes}, indent=1), encoding="utf-8")


def _load_nodes(session: str, page_id: str) -> dict:
    path = _nodes_file(session, page_id)
    if not path.exists():
        return {"url": "", "nodes": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def _quote(text: str) -> str:
    clean = re.sub(r"\s+", " ", str(text or "")).strip()
    return clean.replace("\\", "\\\\").replace('"', '\\"')


# ------------------------------------------------------------------ snapshot & guarded actions


def take_snapshot(cdp: CDPClient, page_id: str, session: str) -> tuple[str, dict]:
    cdp.call("DOM.enable")
    cdp.call("Accessibility.enable")
    meta = cdp.call(
        "Runtime.evaluate",
        {"expression": "({url: location.href, title: document.title})", "returnByValue": True},
    ).get("result", {}).get("value") or {}
    url = str(meta.get("url") or "")
    title = str(meta.get("title") or "")
    why = submit_guard.refusal("navigate_page", {"url": url}, {})
    if why:
        raise GuardBlocked(why)

    ax_nodes = cdp.call("Accessibility.getFullAXTree").get("nodes") or []
    lines = [f'uid=e0 RootWebArea "{_quote(title)}" url="{_quote(url)}"']
    node_map: dict[str, dict] = {}
    seen_backend: set[int] = set()
    counter = 0

    for node in ax_nodes:
        if node.get("ignored"):
            continue
        role = str((node.get("role") or {}).get("value") or "")
        if role.lower() not in INTERACTIVE_ROLES:
            continue
        backend_id = node.get("backendDOMNodeId")
        if not isinstance(backend_id, int):
            continue
        name = str((node.get("name") or {}).get("value") or "")
        value = str((node.get("value") or {}).get("value") or "")
        props = {p.get("name"): (p.get("value") or {}).get("value") for p in node.get("properties") or []}
        if props.get("disabled"):
            continue
        counter += 1
        uid = f"e{counter}"
        seen_backend.add(backend_id)
        node_map[uid] = {"backend_node_id": backend_id, "role": role, "name": name}
        flags = []
        if value:
            flags.append(f'value="{_quote(value[:120])}"')
        if props.get("checked") in (True, "true"):
            flags.append("checked")
        if props.get("required"):
            flags.append("required")
        if props.get("focusable"):
            flags.append("focusable")
        if props.get("focused"):
            flags.append("focused")
        suffix = (" " + " ".join(flags)) if flags else ""
        lines.append(f'  uid={uid} {role} "{_quote(name)}"{suffix}')

    # Also surface <input type="file"> nodes that Chrome's AXTree often marks ignored/hidden.
    doc = cdp.call("DOM.getDocument", {"depth": -1})
    root_id = (doc.get("root") or {}).get("nodeId")
    if root_id:
        file_ids = cdp.call("DOM.querySelectorAll", {"nodeId": root_id, "selector": 'input[type="file"]'}).get("nodeIds") or []
        for nid in file_ids:
            desc = cdp.call("DOM.describeNode", {"nodeId": nid}).get("node") or {}
            bid = desc.get("backendNodeId")
            if not isinstance(bid, int) or bid in seen_backend:
                continue
            resolved = cdp.call("DOM.resolveNode", {"backendNodeId": bid}).get("object", {}).get("objectId")
            label = ""
            if resolved:
                label = str(cdp.call(
                    "Runtime.callFunctionOn",
                    {
                        "objectId": resolved,
                        "functionDeclaration": (
                            "function() {"
                            " const l = (this.labels && this.labels[0] && this.labels[0].innerText)"
                            "   || this.getAttribute('aria-label') || this.name || this.id || '';"
                            " const p = this.closest('[id]');"
                            " return (l + (p && p.id && !l.includes(p.id) ? ' [' + p.id + ']' : '')).trim() || 'file input';"
                            "}"
                        ),
                        "returnByValue": True,
                    },
                ).get("result", {}).get("value") or "file input")
            counter += 1
            uid = f"e{counter}"
            seen_backend.add(bid)
            node_map[uid] = {"backend_node_id": bid, "role": "input", "name": label, "is_file": True}
            lines.append(f'  uid={uid} input "{_quote(label)}" file')

    # Elements inside embedded pages are not listed, so point to the form's own address.
    frames = cdp.call("Runtime.evaluate", {
        "expression": "Array.from(document.querySelectorAll('iframe')).filter(f => f.offsetWidth > 200 && f.offsetHeight > 200)"
                      ".map(f => f.src).filter(s => s.startsWith('http'))", "returnByValue": True,
    }).get("result", {}).get("value")
    for src in frames if isinstance(frames, list) else []:
        lines.append(f"  embedded page, not listed here; open it in its own tab: {_quote(src)}")

    text = "\n".join(lines)
    mem = submit_guard.memory_file(session)
    labels = submit_guard.load_labels(mem)
    submit_guard.remember_text(text, page_id, mem, labels, is_snapshot=True)
    _save_nodes(session, page_id, url, node_map)
    return text, node_map


def _element_center(cdp: CDPClient, backend_id: int) -> tuple[float, float]:
    cdp.call("DOM.enable")
    try:
        cdp.call("DOM.scrollIntoViewIfNeeded", {"backendNodeId": backend_id})
    except CDPError:
        pass
    try:
        quad = cdp.call("DOM.getBoxModel", {"backendNodeId": backend_id})["model"]["content"]
        xs = quad[0::2]
        ys = quad[1::2]
        return (sum(xs) / len(xs), sum(ys) / len(ys))
    except (CDPError, KeyError, ZeroDivisionError):
        obj_id = cdp.call("DOM.resolveNode", {"backendNodeId": backend_id})["object"]["objectId"]
        rect = cdp.call(
            "Runtime.callFunctionOn",
            {
                "objectId": obj_id,
                "functionDeclaration": (
                    "function() { const r = this.getBoundingClientRect();"
                    " return {x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height}; }"
                ),
                "returnByValue": True,
            },
        )["result"]["value"]
        if not rect or (rect["w"] == 0 and rect["h"] == 0):
            raise CDPError("element has zero size or is hidden; take a new snapshot")
        return float(rect["x"]), float(rect["y"])


def live_element(cdp: CDPClient, page_id: str, uid: str, session: str, tool: str) -> dict:
    """The element behind a uid, checked by the guard against the label it has right now.

    uids repeat between tabs and a page can rename a button after the snapshot, so this uses the
    page's own snapshot to find the element and asks Chrome for its current role and label.
    """
    info = _load_nodes(session, page_id)["nodes"].get(uid)
    if not info:
        raise GuardBlocked(f"element {uid} is unknown for this page; take a new snapshot first")
    try:
        nodes = cdp.call("Accessibility.getPartialAXTree",
                         {"backendNodeId": info["backend_node_id"], "fetchRelatives": False}).get("nodes") or []
    except CDPError as exc:
        raise GuardBlocked(f"element {uid} is gone; take a new snapshot first") from exc
    if not nodes or (nodes[0].get("ignored") and not info.get("is_file")):
        raise GuardBlocked(f"element {uid} is no longer on the page; take a new snapshot first")
    if not info.get("is_file"):
        info["role"] = str((nodes[0].get("role") or {}).get("value") or "")
        info["name"] = str((nodes[0].get("name") or {}).get("value") or "")
    why = submit_guard.refusal(tool, {"uid": uid}, {uid: [info["role"], info["name"]]})
    if why:
        raise GuardBlocked(why)
    return info


def _call_on(cdp: CDPClient, backend_id: int, function: str, *args):
    obj_id = cdp.call("DOM.resolveNode", {"backendNodeId": backend_id})["object"]["objectId"]
    return cdp.call("Runtime.callFunctionOn", {
        "objectId": obj_id, "functionDeclaration": function, "returnByValue": True,
        "arguments": [{"value": a} for a in args],
    }).get("result", {}).get("value")


# The other control, if any, that a click at this point would press (a sticky Submit bar, for example).
COVERED_BY_JS = """function(x, y) { /* covered */
  const hit = this.getRootNode().elementFromPoint(x, y);
  if (!hit || this.contains(hit)) return '';
  const label = hit.closest('label');
  if (label && label.control === this) return '';
  const other = (label && label.control) || hit.closest('button, a, input, select, textarea, [role="button"], [role="link"]');
  if (!other || other === this || other.contains(this)) return '';
  return (other.innerText || other.value || other.name || other.tagName).trim().slice(0, 80) || 'another control';
}"""

HAS_FOCUS_JS = """function() { /* focus */
  const active = this.getRootNode().activeElement;
  return !!active && (active === this || this.contains(active));
}"""

# Native dropdowns open an operating system menu that cannot be clicked, so the option is set directly.
SELECT_JS = """function(text) { /* select */
  if (this.tagName !== 'SELECT') return null;
  const names = Array.from(this.options).map(o => o.text.trim());
  const at = names.indexOf(text.trim());
  if (at < 0) return {options: names.slice(0, 60)};
  this.selectedIndex = at;
  this.dispatchEvent(new Event('input', {bubbles: true}));
  this.dispatchEvent(new Event('change', {bubbles: true}));
  return {value: names[at]};
}"""


def _guarded_click(cdp: CDPClient, info: dict) -> None:
    x, y = _element_center(cdp, info["backend_node_id"])
    other = _call_on(cdp, info["backend_node_id"], COVERED_BY_JS, x, y)
    if other:
        raise GuardBlocked(f'"{info["name"]}" is covered by "{other}", which would get the click; scroll or close it first')
    _dispatch_click(cdp, x, y)


def _dispatch_click(cdp: CDPClient, x: float, y: float) -> None:
    cdp.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
    cdp.call("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
    cdp.call("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})


def _dispatch_key(cdp: CDPClient, key_spec: str) -> None:
    parts = [p.strip() for p in key_spec.split("+") if p.strip()]
    modifiers = 0
    mod_map = {"alt": 1, "control": 2, "ctrl": 2, "meta": 4, "command": 4, "cmd": 4, "shift": 8}
    while len(parts) > 1 and parts[0].lower() in mod_map:
        modifiers |= mod_map[parts.pop(0).lower()]
    key_name = parts[0] if parts else key_spec
    if key_name in SPECIAL_KEYS:
        key, code, vk = SPECIAL_KEYS[key_name]
    elif len(key_name) == 1:
        key, code, vk = key_name, f"Key{key_name.upper()}", ord(key_name.upper())
    else:
        key, code, vk = key_name, key_name, 0
    base = {"key": key, "code": code, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk, "modifiers": modifiers}
    cdp.call("Input.dispatchKeyEvent", dict(base, type="rawKeyDown"))
    cdp.call("Input.dispatchKeyEvent", dict(base, type="keyUp"))


def do_click(cdp: CDPClient, page_id: str, uid: str, session: str) -> dict:
    why = submit_guard.check_action("click", {"uid": uid}, session_id=session)
    if why:
        raise GuardBlocked(why)
    info = live_element(cdp, page_id, uid, session, "click")
    before = str(cdp.call("Runtime.evaluate", {"expression": "location.href", "returnByValue": True})["result"]["value"])
    _guarded_click(cdp, info)
    after = str(cdp.call("Runtime.evaluate", {"expression": "location.href", "returnByValue": True})["result"]["value"])
    return {"ok": True, "uid": uid, "role": info["role"], "name": info["name"], "url": after, "url_changed": after != before}


def do_type(cdp: CDPClient, page_id: str, uid: str, text: str, clear: bool, submit_key: str, session: str) -> dict:
    why = submit_guard.check_action("fill", {"uid": uid, "value": text}, session_id=session, consume_skills=False)
    if why:
        raise GuardBlocked(why)
    why = submit_guard.check_action(
        "type_text",
        {"pageId": page_id, "text": text, "submitKey": submit_key or ""},
        session_id=session,
        consume_skills=True,
    )
    if why:
        raise GuardBlocked(why)
    info = live_element(cdp, page_id, uid, session, "fill")
    if info["role"].lower() not in TEXT_ROLES:
        raise GuardBlocked(f'"{info["name"]}" is a {info["role"]}, not a text field')
    bid = info["backend_node_id"]
    chosen = _call_on(cdp, bid, SELECT_JS, text)
    if chosen:
        if "options" in chosen:
            raise CDPError(f"no option {text!r}; use one of {chosen['options']}")
        return {"ok": True, "uid": uid, "selected": chosen["value"]}
    _guarded_click(cdp, info)
    if not _call_on(cdp, bid, HAS_FOCUS_JS):
        raise CDPError(f"{uid} did not take the cursor, so nothing was typed; take a new snapshot")
    obj_id = cdp.call("DOM.resolveNode", {"backendNodeId": bid})["object"]["objectId"]
    if clear:
        cdp.call(
            "Runtime.callFunctionOn",
            {"objectId": obj_id, "functionDeclaration": "function() { this.focus(); if (this.select) this.select(); }"},
        )
        _dispatch_key(cdp, "Backspace")
    cdp.call("Input.insertText", {"text": text})
    if submit_key:
        # Only reachable when submit_guard approved the one-shot Workday skills Enter exception.
        _dispatch_key(cdp, submit_key)
    readback = cdp.call(
        "Runtime.callFunctionOn",
        {
            "objectId": obj_id,
            "functionDeclaration": "function() { return 'value' in this ? String(this.value) : String(this.textContent || ''); }",
            "returnByValue": True,
        },
    ).get("result", {}).get("value", "")
    return {"ok": True, "uid": uid, "typed": len(text), "value": readback}


def do_press_key(cdp: CDPClient, key: str, session: str) -> dict:
    why = submit_guard.check_action("press_key", {"key": key}, session_id=session)
    if why:
        raise GuardBlocked(why)
    _dispatch_key(cdp, key)
    return {"ok": True, "key": key}


def do_upload(cdp: CDPClient, page_id: str, uid: str, pdf_path: str, stamp_path: str, session: str) -> dict:
    pdf = Path(pdf_path).expanduser()
    stamp = Path(stamp_path).expanduser()
    try:
        ok, why_stamp = upload_guard.check(pdf, stamp)
    except ValueError as exc:
        raise GuardBlocked(str(exc)) from exc
    if not ok:
        raise GuardBlocked(why_stamp)

    mem = submit_guard.memory_file(session)
    labels = submit_guard.load_labels(mem)
    if uid not in labels:
        raise GuardBlocked(f"element {uid} is unknown; take a new snapshot first")
    why = submit_guard.check_action("upload_file", {"uid": uid}, session_id=session)
    if why:
        raise GuardBlocked(why)
    saved = _load_nodes(session, page_id)
    info = saved["nodes"].get(uid)
    if not info:
        raise GuardBlocked(f"element {uid} is unknown for this page; take a new snapshot first")
    cdp.call("DOM.enable")
    cdp.call("DOM.setFileInputFiles", {"files": [str(pdf)], "backendNodeId": info["backend_node_id"]})
    return {"ok": True, "uid": uid, "pdf": str(pdf), "name": pdf.name, "size": pdf.stat().st_size}


READBACK_JS = """() => {
  const labelFor = (el) => {
    if (el.labels && el.labels.length) return Array.from(el.labels).map(l => l.innerText.trim()).join(' ');
    return el.getAttribute('aria-label') || el.placeholder || el.name || el.id || '';
  };
  const fields = [];
  for (const el of document.querySelectorAll('input, textarea, select')) {
    const type = (el.type || el.tagName).toLowerCase();
    if (type === 'hidden') continue;
    const group = el.closest('fieldset, [role="radiogroup"], [role="group"]');
    const legend = group && (group.querySelector('legend') || document.getElementById(group.getAttribute('aria-labelledby')));
    const item = {...(legend && {question: legend.innerText.trim()}), label: labelFor(el), tag: el.tagName.toLowerCase(), type, required: !!el.required || el.getAttribute('aria-required') === 'true'};
    if (type === 'checkbox' || type === 'radio') {
      item.checked = !!el.checked;
      item.value = el.value;
    } else if (type === 'file') {
      item.files = Array.from(el.files || []).map(f => ({name: f.name, size: f.size}));
    } else if (el.tagName === 'SELECT') {
      item.value = el.options[el.selectedIndex] ? el.options[el.selectedIndex].text : el.value;
    } else {
      item.value = el.value;
    }
    if (el.getAttribute('aria-invalid') === 'true') item.invalid = true;
    fields.push(item);
  }
  const errors = Array.from(document.querySelectorAll('[role="alert"], .error, .field-error, [aria-invalid="true"]'))
    .map(el => (el.innerText || '').trim()).filter(Boolean);
  return {url: location.href, title: document.title, fields, errors};
}"""


def do_read_back(cdp: CDPClient) -> dict:
    return cdp.call(
        "Runtime.evaluate",
        {"expression": f"({READBACK_JS})()", "returnByValue": True},
    ).get("result", {}).get("value") or {}


def do_screenshot(cdp: CDPClient, out_path: Path) -> dict:
    b64 = cdp.call("Page.captureScreenshot", {"format": "png"}).get("data", "")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(base64.b64decode(b64))
    return {"ok": True, "path": str(out_path), "bytes": out_path.stat().st_size}


def do_eval(cdp: CDPClient, fn: str, session: str) -> dict:
    why = submit_guard.check_action("evaluate_script", {"function": fn}, session_id=session)
    if why:
        raise GuardBlocked(why)
    res = cdp.call("Runtime.evaluate", {"expression": f"({fn})()", "returnByValue": True})
    if "exceptionDetails" in res:
        raise CDPError(str(res["exceptionDetails"]))
    return {"ok": True, "value": (res.get("result") or {}).get("value")}


# ------------------------------------------------------------------ CLI


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=int(os.environ.get("JOB_AGENT_CHROME_PORT", 9333)))
    ap.add_argument("--profile", default=os.environ.get("JOB_AGENT_CHROME_PROFILE"))
    ap.add_argument("--session", default="", help="guard session id (default: cli-<port>)")
    ap.add_argument("--allow-unverified-port", action="store_true", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("pages", help="list open tabs in the dedicated Chrome window")

    p_open = sub.add_parser("open", help="open a new tab (blocks javascript: and linkedin.com)")
    p_open.add_argument("--url", required=True)

    p_snap = sub.add_parser("snapshot", help="snapshot accessibility tree and record guard labels")
    p_snap.add_argument("--page", required=True)
    p_snap.add_argument("--out")

    p_click = sub.add_parser("click", help="guarded real click on a snapshot uid")
    p_click.add_argument("--page", required=True)
    p_click.add_argument("--uid", required=True)

    p_type = sub.add_parser("type", help="guarded real typing into a snapshot uid")
    p_type.add_argument("--page", required=True)
    p_type.add_argument("--uid", required=True)
    p_type.add_argument("--text", required=True)
    p_type.add_argument("--clear", action="store_true", help="select existing text and clear before typing")
    p_type.add_argument("--submit-key", default="", help="only allowed in Workday's focused skills box")

    p_key = sub.add_parser("press-key", help="guarded key press (Enter/Return always blocked)")
    p_key.add_argument("--page", required=True)
    p_key.add_argument("--key", required=True)

    p_up = sub.add_parser("upload", help="guarded PDF upload (verifies SHA-256 build stamp first)")
    p_up.add_argument("--page", required=True)
    p_up.add_argument("--uid", required=True)
    p_up.add_argument("--pdf", required=True)
    p_up.add_argument("--stamp", required=True)

    p_rb = sub.add_parser("read-back", help="read back all visible form fields and validation errors")
    p_rb.add_argument("--page", required=True)
    p_rb.add_argument("--out")

    p_shot = sub.add_parser("screenshot", help="save a PNG screenshot of the page")
    p_shot.add_argument("--page", required=True)
    p_shot.add_argument("--out", required=True)

    p_eval = sub.add_parser("eval", help="run a guarded read-only JS function")
    p_eval.add_argument("--page", required=True)
    p_eval.add_argument("--fn", required=True)

    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    session = args.session or f"cli-{args.port}"
    profile = Path(args.profile).expanduser() if args.profile else None

    try:
        ensure_dedicated_chrome(args.port, profile, args.allow_unverified_port)
        if args.cmd == "pages":
            pages = [{k: v for k, v in p.items() if k != "ws"} for p in list_pages(args.port)]
            print(json.dumps(pages, indent=1))
            return 0
        if args.cmd == "open":
            print(json.dumps(open_page(args.port, args.url), indent=1))
            return 0

        page = resolve_page(args.port, args.page)
        with CDPClient(page["ws"]) as cdp:
            if args.cmd == "snapshot":
                text, _nodes = take_snapshot(cdp, page["page_id"], session)
                if args.out:
                    out = Path(args.out).expanduser()
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(text + "\n", encoding="utf-8")
                print(text)
                return 0
            if args.cmd == "click":
                print(json.dumps(do_click(cdp, page["page_id"], args.uid, session), indent=1))
                return 0
            if args.cmd == "type":
                print(json.dumps(
                    do_type(cdp, page["page_id"], args.uid, args.text, args.clear, args.submit_key, session),
                    indent=1,
                ))
                return 0
            if args.cmd == "press-key":
                print(json.dumps(do_press_key(cdp, args.key, session), indent=1))
                return 0
            if args.cmd == "upload":
                print(json.dumps(do_upload(cdp, page["page_id"], args.uid, args.pdf, args.stamp, session), indent=1))
                return 0
            if args.cmd == "read-back":
                rb = do_read_back(cdp)
                if args.out:
                    out = Path(args.out).expanduser()
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_text(json.dumps(rb, indent=2) + "\n", encoding="utf-8")
                print(json.dumps(rb, indent=2))
                return 0
            if args.cmd == "screenshot":
                print(json.dumps(do_screenshot(cdp, Path(args.out).expanduser()), indent=1))
                return 0
            if args.cmd == "eval":
                print(json.dumps(do_eval(cdp, args.fn, session), indent=1))
                return 0
    except GuardBlocked as exc:
        print(f"Blocked by submit guard: {exc}", file=sys.stderr)
        return 2
    except (CDPError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
