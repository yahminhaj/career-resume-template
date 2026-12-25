#!/usr/bin/env python3
"""Start a dedicated, isolated Chrome profile for job applications.

Always uses its own --user-data-dir (~/.job-agent/chrome-profile) and --remote-debugging-port
(default 9333), never your everyday browser. If something already answers on the port, the
launcher reuses it only when a marker file proves this launcher started that browser for this
profile. Otherwise it stops.

Works on macOS, Linux, and Windows. Standard library only.

Usage:
  python3 scripts/job_search/browser/launch_chrome.py [--port 9333] [--profile DIR] [--headless]

Security: while this Chrome runs, local programs can reach it on 127.0.0.1:<port>. Quit it when
you are done, and do not sign in to banking or work accounts there.

Adapted from azizu06/job-agent (MIT License; see THIRD_PARTY_NOTICES.md).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def workspace() -> Path:
    return Path(os.environ.get("JOB_AGENT_HOME", Path.home() / ".job-agent")).expanduser()


def candidate_paths() -> list[str]:
    if sys.platform == "darwin":
        apps = [Path("/Applications"), Path.home() / "Applications"]
        names = ["Google Chrome", "Chromium"]
        return [str(a / f"{n}.app" / "Contents" / "MacOS" / n) for a in apps for n in names]
    if sys.platform == "win32":
        roots = [os.environ.get(k, "") for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        return [str(Path(r) / "Google" / "Chrome" / "Application" / "chrome.exe") for r in roots if r]
    found = [shutil.which(b) for b in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")]
    return [f for f in found if f]


def find_chrome() -> str | None:
    if os.environ.get("CHROME_BIN"):
        return os.environ["CHROME_BIN"]
    for path in candidate_paths():
        if Path(path).exists():
            return path
    return None


MARKER = "job-agent-chrome.json"


def pid_alive(pid: int) -> bool:
    if sys.platform == "win32":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in out.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def profile_owns_port(profile: Path, port: int) -> bool:
    """True when this launcher started the Chrome that serves the port, for this profile."""
    try:
        info = json.loads((profile / MARKER).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return info.get("port") == port and isinstance(info.get("pid"), int) and pid_alive(info["pid"])


def port_alive(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1):
            return True
    except OSError:
        return False


def chrome_args(chrome: str, port: int, profile: Path, headless: bool) -> list[str]:
    cmd = [
        chrome,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    if headless:
        cmd += ["--headless=new", "--use-mock-keychain", "--password-store=basic"]
        if sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.append("--no-sandbox")
    return cmd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=int(os.environ.get("JOB_AGENT_CHROME_PORT", 9333)))
    ap.add_argument("--profile", default=os.environ.get("JOB_AGENT_CHROME_PROFILE"))
    ap.add_argument("--headless", action="store_true")
    args = ap.parse_args(argv)

    home = workspace()
    profile = Path(args.profile).expanduser() if args.profile else home / "chrome-profile"
    flag = f"--browser-url=http://127.0.0.1:{args.port}"

    if port_alive(args.port):
        if profile_owns_port(profile, args.port):
            print(f"The job-search Chrome profile is already up on port {args.port}.\nMCP flag: {flag}")
            return 0
        print(f"Another browser already answers on port {args.port} (it may be your main Chrome). "
              "Pick a free port with --port and set browser.port to match.", file=sys.stderr)
        return 1

    chrome = find_chrome()
    if not chrome:
        print("Chrome not found. Set CHROME_BIN to its path.", file=sys.stderr)
        return 1

    home.mkdir(parents=True, exist_ok=True)
    profile.mkdir(parents=True, exist_ok=True)
    cmd = chrome_args(chrome, args.port, profile, args.headless)

    log = open(home / "chrome.log", "ab")
    kwargs: dict = {"stdout": log, "stderr": log, "stdin": subprocess.DEVNULL}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(cmd, **kwargs)
    (profile / MARKER).write_text(json.dumps({"port": args.port, "pid": proc.pid}), encoding="utf-8")

    for _ in range(30):
        if port_alive(args.port):
            print(f"Job-search Chrome profile is up.\nProfile: {profile}\nMCP flag: {flag}")
            return 0
        time.sleep(0.5)
    print(f"Chrome started but port {args.port} did not answer. See {home / 'chrome.log'}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
