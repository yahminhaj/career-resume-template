#!/usr/bin/env python3
"""Find jobs on public job boards and write a scan file for the job-agent plugin.

  discover.py boards                      collect company boards from the SimplifyJobs list (run once)
  discover.py scan [--limit 25] [--all]   fetch, filter, check each posting, write state/scan-*.json
  discover.py mark --scan FILE            after judging a scan: never show these postings again

Reads the public posting APIs of Greenhouse, Ashby and Lever, job lists on GitHub, amazon.jobs, and
the structured data in public job pages, only where robots.txt allows it. No login, no browser, and
nothing is ever submitted. Titles, places, age and other limits come from profile/preferences.yaml;
the places to look come from profile/job-sources.json. Standard library only.
"""

import argparse
import concurrent.futures as cf
import datetime as dt
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path

from common import HOME, PREFS, STATE, plugin_modules

UA = {"User-Agent": "job-search-helper/1.0"}
UTC = dt.timezone.utc
SEEN = STATE / "discover-seen.json"
SOURCES, EXTRA = HOME / "profile/job-sources.json", HOME / "profile/extra-boards.json"
SIMPLIFY = "https://raw.githubusercontent.com/SimplifyJobs/New-Grad-Positions/dev/.github/scripts/listings.json"
US = re.compile(r"\b(us|usa|u\.s\.?|united states|americas|north america)\b", re.I)
YEARS = re.compile(r"(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:-|–|—|to)\s*(\d{1,2})\s*\+?)?\s*(?:years|yrs)\b", re.I)
blocked_hosts, robots = {}, {}


def get(url):
    host = urllib.parse.urlparse(url).netloc
    if host in blocked_hosts:
        raise OSError(f"skipped, {host} answered {blocked_hosts[host]}")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            blocked_hosts[host] = e.code   # respect it: no more requests to this host in this run
        raise


def allowed(url):
    host = urllib.parse.urlparse(url).netloc
    if host not in robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.parse(get(f"https://{host}/robots.txt").splitlines())
            robots[host] = rp
        except OSError:
            robots[host] = None
    return bool(robots[host]) and robots[host].can_fetch(UA["User-Agent"], url)


def text_of(markup):
    markup = re.sub(r"(?i)<(br|/p|/li|/h\d|/div)[^>]*>", "\n", html.unescape(markup or ""))
    return re.sub(r"[ \t\xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


def iso(value):
    if isinstance(value, (int, float)):
        return dt.datetime.fromtimestamp(value / (1000 if value > 1e11 else 1), UTC).isoformat()
    return value or ""


def job(source, company, title, loc, url, req, published, **extra):
    return dict(source=source, company=company, title=(title or "").strip(), location=re.sub(r"\bSF\b", "San Francisco", loc or ""),
                link=url, apply_url=url, req_id=str(req), employer_published=iso(published), **extra)


def table_date(text, now=None):
    """'3d', '15h', '14m' (minutes), '2w', '1mo' or 'Dec 21' -> ISO date; '' when unknown."""
    now = now or dt.datetime.now(UTC)
    m = re.fullmatch(r"(\d+)\s*(mo|m|h|d|w)\w*(?: ago)?", text.strip().lower())
    if m:
        n = int(m.group(1))
        return (now - {"mo": dt.timedelta(days=30 * n), "m": dt.timedelta(minutes=n), "h": dt.timedelta(hours=n),
                       "d": dt.timedelta(days=n), "w": dt.timedelta(weeks=n)}[m.group(2)]).isoformat()
    try:
        d = dt.datetime.strptime(f"{text.strip()} {now.year}", "%b %d %Y").replace(tzinfo=UTC)
        return (d.replace(year=d.year - 1) if d > now + dt.timedelta(days=2) else d).isoformat()
    except ValueError:
        return ""


def url_id(u, ats):
    m = (re.search(r"[?&]gh_jid=(\d+)", u) or re.search(r"/jobs?/(\d{6,})", u) or re.search(r"_([A-Za-z]{0,4}-?\d{4,}(?:-\d+)?)(?:[/?]|$)", u)
         or re.search(r"([0-9a-f]{8}-[0-9a-f-]{27})", u) or re.search(r"/info/([0-9a-f]{24})", u))
    return re.sub(r"-\d$", "", m.group(1)) if m and ats == "workday" else m.group(1) if m else u.split("?")[0]


def host_kind(u):
    host = urllib.parse.urlparse(u).netloc
    return next((a for k, a in (("myworkday", "workday"), ("greenhouse", "greenhouse"), ("ashbyhq", "ashby"), ("lever.co", "lever"),
                                ("icims", "icims"), ("smartrecruiters", "smartrecruiters"), ("oraclecloud", "oracle")) if k in host), host)


def read_table(s):
    """Job tables in a GitHub README (markdown or HTML rows). The first link that is not an image, a homepage or the list's own site wins."""
    out, cols, company = [], {}, ""
    strip = lambda c: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"<br ?/?>", "; ", re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", c)))).replace("*", "").replace("\u2060", "")).strip()
    for line in get(s["url"]).splitlines():
        line = line.strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
        elif line.startswith("<tr>"):
            cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", line)
        else:
            continue
        names = [strip(c).lower() for c in cells]
        if "company" in names:
            cols = {"title": next((i for i, n in enumerate(names) if n in ("role", "job title", "position", "title")), None),
                    "company": names.index("company"), "location": next((i for i, n in enumerate(names) if n == "location"), None),
                    "date": next((i for i, n in enumerate(names) if n in ("posted", "date posted", "age", "date added")), None),
                    "pay": next((i for i, n in enumerate(names) if n == "salary"), None)}
            continue
        if not cols or cols["title"] is None or len(cells) <= cols["title"] or set("".join(cells)) <= set("-: "):
            continue
        name = strip(cells[cols["company"]])
        name = re.sub(r"^[^\w(]+", "", name) if name != "\u21b3" else name
        company = company if name in ("\u21b3", "") else name
        links = re.findall(r"\]\((https?://[^)\s]+)\)|href=\"(https?://[^\"]+)\"", " ".join(c for i, c in enumerate(cells) if i != cols["company"]))
        links = [html.unescape(a or b) for a, b in links]
        links = [u for u in links if not re.search(r"\.(?:png|svg|gif)|imgur|" + (s.get("ignore") or "(?!)"), u)]
        if not company or not links:
            continue
        u = re.sub(r"[?&](?:utm_[a-z]+|ref|cmpid)=[^&]*", "", links[0])
        u = u if "?" in u else u.replace("&", "?", 1)
        texts = [strip(c) for c in cells]
        posted = texts[cols["date"]] if cols["date"] is not None and cols["date"] < len(texts) else ""
        posted = table_date(posted) or next(filter(None, map(table_date, texts[2:])), "")
        pay = next((x for x in texts[2:] if re.match(r"\$\d", x)), "")
        ats = host_kind(u)
        out.append(job(s["name"], company, texts[cols["title"]], texts[cols["location"]] if cols["location"] is not None else "", u, url_id(u, ats), posted, ats=ats, pay_text=pay))
    if not out:
        raise ValueError("no job rows found: the table layout may have changed")
    return out


def read_source(s):
    kind, name = s["kind"], s["name"]
    if kind == "greenhouse":
        base = f"https://boards-api.greenhouse.io/v1/boards/{s['board']}/jobs"
        return [job(name, name, p["title"], (p.get("location") or {}).get("name"), p["absolute_url"], p["id"],
                    p.get("first_published"), ats="greenhouse", api=f"{base}/{p['id']}?pay_transparency=true") for p in json.loads(get(base))["jobs"]]
    if kind == "ashby":
        out = []
        for p in json.loads(get(f"https://api.ashbyhq.com/posting-api/job-board/{s['board']}?includeCompensation=true"))["jobs"]:
            if p.get("isListed") is False:
                continue
            locs = [p.get("location") or ""] + [x.get("location", "") for x in p.get("secondaryLocations") or []]
            if p.get("isRemote") and US.search(" ".join(locs) + json.dumps(p.get("address") or {})):
                locs.append("Remote US")
            c = p.get("compensation") or {}
            out.append(job(name, name, p["title"], "; ".join(locs), p["jobUrl"], p["id"], p.get("publishedAt"), ats="ashby",
                           pay_text=c.get("scrapeableCompensationSalarySummary") or c.get("compensationTierSummary") or "",
                           jd=p.get("descriptionPlain") or text_of(p.get("descriptionHtml"))))
        return out
    if kind == "lever":
        out = []
        for p in json.loads(get(f"https://api.lever.co/v0/postings/{s['board']}?mode=json")):
            c, r = p.get("categories") or {}, p.get("salaryRange") or {}
            jd = "\n".join([p.get("descriptionPlain") or ""] + [x.get("text", "") + "\n" + text_of(x.get("content")) for x in p.get("lists") or []]
                           + [p.get("additionalPlain") or ""])
            out.append(job(name, name, p["text"], "; ".join(c.get("allLocations") or [c.get("location") or ""]), p["hostedUrl"], p["id"],
                           p.get("createdAt"), ats="lever", jd=jd, pay_text=f"${r['min']:,} - ${r['max']:,} per year" if r.get("min") else ""))
        return out
    if kind == "simplify":
        out = []
        for p in json.loads(get(s["url"])):
            if not p.get("active") or p.get("is_visible") is False:
                continue
            u = p["url"]
            ats, req = host_kind(u), url_id(u, host_kind(u))
            req = p["id"] if req.startswith("http") else req
            out.append(job(s["name"], p["company_name"], p["title"], "; ".join(p.get("locations") or []), u.split("?utm")[0], req, p.get("date_posted"), ats=ats))
        return out
    if kind == "github_table":
        return read_table(s)
    if kind == "amazon":   # public search on amazon.jobs, allowed by its robots.txt
        out = {}
        for q in s["queries"]:
            for start in range(0, 600, 100):
                u = ("https://www.amazon.jobs/en/search.json?" + urllib.parse.urlencode({"base_query": q, "sort": "recent", "result_limit": 100, "offset": start,
                     "country[]": s.get("country", "USA")}))   # preferences.yaml narrows the place
                if not allowed(u):
                    raise OSError("robots.txt does not allow it")
                page = json.loads(get(u))["jobs"]
                for p in page:
                    when = dt.datetime.strptime(re.sub(r"\s+", " ", p["posted_date"]), "%B %d, %Y").replace(tzinfo=UTC).isoformat()
                    jd = text_of("\n".join(p.get(k) or "" for k in ("description", "basic_qualifications", "preferred_qualifications")))
                    out[p["id_icims"]] = job(name, "Amazon", p["title"], p.get("normalized_location") or p.get("location"), "https://www.amazon.jobs" + p["job_path"],
                                             p["id_icims"], when, ats="amazon", jd=jd)
                if len(page) < 100:
                    break
        return list(out.values())
    raise ValueError(f"unknown kind {kind!r}")


def detail(j):
    """Read the employer's own posting: open or closed, description, pay, date."""
    url, ats = j["link"], j["ats"]
    if j.get("jd"):
        j["open_verified"] = True
        return
    if ats == "greenhouse":
        m = re.search(r"greenhouse\.io/(?:embed/job_app\?for=)?([\w-]+)/jobs/(\d+)", url)
        api = j.get("api") or (m and f"https://boards-api.greenhouse.io/v1/boards/{m.group(1)}/jobs/{m.group(2)}?pay_transparency=true")
        if api:
            p = json.loads(get(api))
            j["jd"], j["employer_published"] = text_of(p.get("content")), p.get("first_published") or j["employer_published"]
            r = (p.get("pay_input_ranges") or [{}])[0]
            if r.get("min_cents"):
                j["pay_text"] = f"${r['min_cents'] // 100:,} - ${r['max_cents'] // 100:,}" + (" per year" if r["min_cents"] > 2000000 else " per hour")
            j["open_verified"] = True
            return
    if ats == "lever":
        m = re.search(r"lever\.co/([\w-]+)/([0-9a-f-]{36})", url)
        if m:
            p = json.loads(get(f"https://api.lever.co/v0/postings/{m.group(1)}/{m.group(2)}"))
            j["jd"] = "\n".join([p.get("descriptionPlain") or ""] + [text_of(x.get("content")) for x in p.get("lists") or []])
            j["open_verified"] = True
            return
    if not allowed(url):
        j["check_note"] = "page not readable by script (robots or block); open it in the browser"
        return
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', get(url), re.S):
        try:
            p = json.loads(block)
        except ValueError:
            continue
        for q in p if isinstance(p, list) else [p]:
            if isinstance(q, dict) and q.get("@type") == "JobPosting":
                j["jd"], j["employer_published"] = text_of(q.get("description")), q.get("datePosted") or j["employer_published"]
                j["open_verified"] = True
                return
    j["check_note"] = "no job data on the page; it may be closed or need a browser"


PHD = r"ph\.?\s?d\b|doctora(?:te|l)|post-?doc"
MASTER = r"master['\u2019]?s?\b|\bM\.?S\.?c?\b(?=[ ,/)]*(?:or|in|degree|and|/|ph))"
BACHELOR = (r"bachelor|undergrad|\bB\.?S\.?c?\b|\bB\.?A\.?\b|any degree"
            r"|equivalent (?:practical |work |industry |professional )?experience|or equivalent")
SOFT = re.compile(r"prefer|plus\b|bonus|nice to have|ideal|desired|scrum|webmaster", re.I)


def degree_too_high(title, jd, highest="bachelor"):
    """True when the posting asks for more than `highest` and never accepts less. Unclear postings stay in."""
    if highest == "phd":
        return False
    above, enough = (PHD, BACHELOR + "|" + MASTER) if highest == "master" else (PHD + "|" + MASTER, BACHELOR)
    if re.search(PHD if highest == "master" else PHD + r"|\(master", title, re.I):
        return True
    if re.search(enough, jd, re.I):
        return False
    lines = [x for x in jd.splitlines() if re.search(above, x, re.I)
             and re.search(r"degree|ph\.?d|required|must|currently|graduat", x, re.I)]
    return any(not SOFT.search(x) for x in lines) and not re.search(r"preferred qualifications|nice to have", jd, re.I)


def annotate(j, screen):
    jd = j.get("jd") or ""
    if not j.get("pay_text"):
        m = re.search(r"\$\s?\d{2,3},\d{3}(?:\.\d\d)?\s*(?:-|–|—|to|and)\s*\$?\s?\d{2,3},\d{3}", jd)
        j["pay_text"] = m.group(0) + " per year" if m else ""
    figs = [int(a) for a, _ in YEARS.findall(jd) if int(a) <= 15]
    j["years_mentioned"] = sorted(set(figs))
    notes = []
    if figs and min(figs) > (screen.get("max_years_asked") or 99):
        notes.append(f"asks for {min(figs)}+ years")
    if degree_too_high(j["title"], jd, screen.get("highest_degree") or "bachelor"):
        notes.append("asks for a higher degree")
    if re.search(r"(graduat|degree)[^.\n]{0,60}20\d\d|20\d\d (new grad|university grad)", j["title"] + "\n" + jd, re.I):
        notes.append("check the graduation date rule")
    if re.search(r"security clearance|u\.?s\.? citizen", jd, re.I):
        notes.append("mentions citizenship or clearance")
    notes += [f"mentions {w!r}" for w in screen.get("flag_words") or [] if w.lower() in jd.lower()]
    j["screen_notes"] = notes


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def scan(args):
    gate, prefs_yaml, tracker_csv = plugin_modules()
    prefs = prefs_yaml.load(PREFS)
    if not prefs.get("target_roles") or not (prefs.get("locations") or prefs.get("remote_ok")):
        sys.exit(f"Fill in target_roles and locations in {PREFS} first.")
    tracker = tracker_csv.load(Path(prefs["tracker"]["csv_path"]).expanduser())
    seen = {} if args.all else load(SEEN, {})
    now, stats, kept, keys, urls = dt.datetime.now(UTC), {}, [], {}, set()
    counts = dict(discovered=0, title=0, location=0, too_old=0, skip_list=0, duplicate=0, previously_seen=0, already_applied=0)
    title_key = lambda c, t: tracker_csv.norm_company(c) + "|" + re.sub(r"[^a-z0-9]+", "", t.lower())
    applied = {title_key(r["company"], r["role"]) for r in tracker}
    fit = prefs["role_fit"]
    targets = gate._words(prefs["target_roles"]) + gate._words(fit["tailored_title_words"] or [])
    cutwords = gate._words(prefs["exclude_title_words"] or []) + gate._words(fit["cut_title_words"] or [])
    skip = {tracker_csv.norm_company(c) for c in prefs["companies_to_skip"] or []}
    places = [p.lower() for p in prefs["locations"] or []]
    # employer boards first, so they win over the aggregator when both list a job
    listed = load(SOURCES, {"sources": []})["sources"]
    have = {(s["kind"], s.get("board", "").lower()) for s in listed}
    extra, gone = load(EXTRA, {"sources": []}), 0
    listed += [s for s in extra["sources"] if (s["kind"], s["board"].lower()) not in have]
    sources = [s for s in listed if s.get("enabled", True) and (not args.only or s["kind"] in args.only.split(","))]
    pool = cf.ThreadPoolExecutor(max_workers=16)
    reads = [(s, pool.submit(read_source, s)) for s in sorted(sources, key=lambda s: s["kind"] in ("simplify", "github_table"))]
    for s, future in reads:
        try:
            jobs = future.result()
        except Exception as e:  # one broken source never stops the scan
            if getattr(e, "code", 0) == 404 and s in extra["sources"]:   # the company left this job board
                s["enabled"], gone = False, gone + 1
                continue
            stats[s["name"]] = f"FAILED: {e}"
            continue
        n = 0
        counts["discovered"] += len(jobs)
        for j in jobs:
            t, loc = j["title"], j["location"].lower()
            pub = gate._time(j["employer_published"])
            remote_us = "remote" in loc and (US.search(loc) or loc.strip() in ("remote", "fully remote"))
            key = f"{tracker_csv.norm_company(j['company'])}|{tracker_csv.norm_text(j['req_id'])}"
            if any(gate._has_word(t, w) for w in cutwords) or not any(gate._has_role(t, w) for w in targets):
                counts["title"] += 1
            elif not any(p in loc for p in places) and not (prefs["remote_ok"] and remote_us):
                counts["location"] += 1
            elif tracker_csv.norm_company(j["company"]) in skip:
                counts["skip_list"] += 1
            elif pub and (now - pub).days > prefs["freshness"]["employer_max_days"]:
                counts["too_old"] += 1
            elif title_key(j["company"], t) in applied or tracker_csv.find(tracker, j["company"], j["req_id"]):
                counts["already_applied"] += 1
            elif key in keys or j["link"] in urls:
                counts["duplicate"] += 1
            elif key in seen:
                counts["previously_seen"] += 1
            else:
                keys[key] = 1
                urls.add(j["link"])
                j["job_key"], j["primary"] = key, any(gate._has_role(t, w) for w in prefs["target_roles"])
                kept.append(j)
                n += 1
        stats[s["name"]] = f"ok: {len(jobs)} read, {n} new matches"
    kept.sort(key=lambda j: not j["primary"])                            # tie-break: primary roles first
    kept.sort(key=lambda j: str(j["employer_published"])[:10], reverse=True)   # newest day first
    nth, rank = {}, {}   # at most 4 per company up front, so one employer cannot fill a scan; the rest move to the end
    for j in kept:
        c = tracker_csv.norm_company(j["company"])
        nth[c] = nth.get(c, 0) + 1
        rank[id(j)] = nth[c] > 4
    kept.sort(key=lambda j: rank[id(j)])
    items, rejected, closed = [], [], 0
    checks = [(j, pool.submit(detail, j)) for j in kept[:args.limit]]
    for j, future in checks:
        try:
            future.result()
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                closed += 1
                seen.setdefault(j["job_key"], now.date().isoformat())
                continue
            j["check_note"] = f"could not verify: HTTP {e.code}"
        except Exception as e:
            j["check_note"] = f"could not verify: {e}"
        annotate(j, prefs.get("screen") or {})
        if any(n.startswith("asks for") for n in j["screen_notes"]):
            rejected.append({k: j[k] for k in ("job_key", "company", "title", "link", "screen_notes")})
            continue
        jd = j.pop("jd", "")
        j.pop("api", None)
        if jd:
            path = STATE / "jd" / (re.sub(r"[^a-z0-9]+", "-", j["job_key"]) + ".txt")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"{j['company']} | {j['title']}\n{j['link']}\n\n{jd}\n")
            j["jd_path"] = str(path)
        hit = tracker_csv.find(tracker, j["company"], j["req_id"])
        j.update(first_seen=now.isoformat(), prior_check={"tracker": "found" if hit else "clear"}, open_verified=j.get("open_verified", False))
        items.append(j)
    if gone:
        EXTRA.write_text(json.dumps(extra, indent=1), encoding="utf-8")
        print(f"turned off {gone} company boards that no longer exist", file=sys.stderr)
    if not args.all:
        SEEN.write_text(json.dumps(seen, indent=0))
    keep = load(STATE / "blocked.json", {})
    for j in items:   # postings this script could not read are saved on the side, never dropped
        if not j["open_verified"]:
            keep.setdefault(j["job_key"], {k: j.get(k) or "" for k in ("company", "title", "req_id", "location", "link", "check_note")}
                            | {"saved": now.date().isoformat()})
    (STATE / "blocked.json").write_text(json.dumps(keep, indent=1))
    out = STATE / f"scan-{now.astimezone():%Y%m%d-%H%M%S}.json"
    out.write_text(json.dumps({"window": f"postings up to {prefs['freshness']['employer_max_days']} days old", "sources": stats, "counts": counts,
                               "closed": closed, "waiting_for_next_run": max(len(kept) - args.limit, 0), "rejected_experience": rejected, "items": items}, indent=1))
    print(json.dumps({"scan": str(out), "sources_read": sum(v.startswith("ok") for v in stats.values()),
                      "sources_failed": {k: v for k, v in stats.items() if not v.startswith("ok")}, "counts": counts, "closed": closed, "rejected": len(rejected), "new_matches": len(kept), "in_this_scan": len(items),
                      "waiting_for_next_run": max(len(kept) - args.limit, 0)}, indent=1))
    for j in items:
        print(f"- {j['company']} | {j['title']} | {j['location'][:60]} | {j['pay_text'] or 'no pay'} | {str(j['employer_published'])[:10]} | {j['ats']} | "
              f"years {j['years_mentioned']} | {'open' if j['open_verified'] else j.get('check_note')} | {'; '.join(j['screen_notes'])}")


def boards(args):
    """Company boards linked from the SimplifyJobs list, so a scan can read each company directly."""
    known = load(EXTRA, {"sources": []})["sources"]
    have = {(s["kind"], s["board"].lower()) for s in known + load(SOURCES, {"sources": []})["sources"] if s.get("board")}
    found = {}
    for p in json.loads(get(SIMPLIFY)):
        for kind, pattern in (("greenhouse", r"greenhouse\.io/(?:embed/job_app\?for=)?([\w-]+)(?:/jobs/|&)"),
                              ("ashby", r"jobs\.ashbyhq\.com/([^/?#]+)/"), ("lever", r"jobs\.lever\.co/([^/?#]+)/")):
            m = re.search(pattern, p.get("url") or "")
            if m and (kind, m.group(1).lower()) not in have:
                found[(kind, m.group(1).lower())] = dict(name=p["company_name"], kind=kind, board=m.group(1), enabled=True)
    EXTRA.write_text(json.dumps({"_help": "Made by discover.py boards. Set enabled to false to skip a company.",
                                 "sources": known + list(found.values())}, indent=1), encoding="utf-8")
    print(f"{len(found)} company boards added, {len(known) + len(found)} in {EXTRA}")


def mark(args):
    seen = load(SEEN, {})
    data = json.loads(Path(args.scan).expanduser().read_text())
    items = data["items"] + data.get("rejected_experience", [])
    for j in items:
        seen.setdefault(j["job_key"], dt.date.today().isoformat())
    SEEN.write_text(json.dumps(seen, indent=0))
    print(f"marked {len(items)}; {len(seen)} postings remembered")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("boards")
    p = sub.add_parser("scan")
    p.add_argument("--limit", type=int, default=25)
    p.add_argument("--only", help="comma-separated source kinds, e.g. simplify,github_table")
    p.add_argument("--all", action="store_true", help="ignore what was seen before (testing)")
    p = sub.add_parser("mark")
    p.add_argument("--scan", required=True)
    a = ap.parse_args()
    {"boards": boards, "scan": scan, "mark": mark}[a.cmd](a)
