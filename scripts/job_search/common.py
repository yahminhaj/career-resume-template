"""Paths and small helpers shared by the job search scripts. Standard library only."""

import glob
import os
import re
import sys
from pathlib import Path

HOME = Path(os.environ.get("JOB_AGENT_HOME") or Path.home() / ".job-agent").expanduser()
STATE = HOME / "state"
PREFS = HOME / "profile" / "preferences.yaml"


def norm(text):
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def plugin():
    """Folder of the job-agent plugin's skills: $JOB_AGENT_PLUGIN, Claude Code's cache, or a clone."""
    def version(path):
        return [int(x) if x.isdigit() else 0 for x in Path(path).parent.name.split(".")]

    options = []
    if os.environ.get("JOB_AGENT_PLUGIN"):
        options.append(Path(os.environ["JOB_AGENT_PLUGIN"]).expanduser() / "skills")
    cache = str(Path.home() / ".claude/plugins/cache/job-agent/job-agent/*/skills")
    options += [Path(p) for p in sorted(glob.glob(cache), key=version, reverse=True)]
    options.append(HOME / "plugin" / "skills")
    for path in options:
        if (path / "tracker/scripts/tracker_csv.py").exists():
            return path
    sys.exit("The job-agent plugin was not found. See docs/agent-setup.md, step 5.")


def plugin_modules():
    """The plugin's filter, settings reader and tracker, used as they are."""
    skills = plugin()
    for name in ("job-gate", "tracker"):
        sys.path.insert(0, str(skills / name / "scripts"))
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
