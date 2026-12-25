"""Paths and small helpers shared by the job-search scripts. Standard library only."""

import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE / "core"
BROWSER = HERE / "browser"

HOME = Path(os.environ.get("JOB_AGENT_HOME") or Path.home() / ".job-agent").expanduser()
STATE = HOME / "state"
PREFS = HOME / "profile" / "preferences.yaml"


def norm(text):
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def core_modules():
    """Return this repository's built-in filter, YAML reader, and tracker modules."""
    if str(CORE) not in sys.path:
        sys.path.insert(0, str(CORE))
    import gate
    import prefs_yaml
    import tracker_csv
    return gate, prefs_yaml, tracker_csv


def tracker_path():
    """tracker.csv, as set in preferences.yaml. Its folder is the vault."""
    if not PREFS.exists():
        sys.exit("No settings at %s. Run scripts/job_search/setup_workspace.py first." % PREFS)
    match = re.search(r"^\s+csv_path:[ \t]*(.+?)[ \t]*(?:#.*)?$", PREFS.read_text(encoding="utf-8"), re.M)
    if not match:
        sys.exit("tracker.csv_path is missing in %s" % PREFS)
    return Path(match.group(1).strip("\"'")).expanduser()
