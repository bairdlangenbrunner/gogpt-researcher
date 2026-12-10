"""
Harvest Arkansas city and county meeting records before a research sweep (scope us-ar).

Arkansas has no state siting body for most plants, so a data center or gas project first shows in a
city council, county quorum court, planning commission or economic development agenda. What was
found on 2026-12-08:

  Legistar web API (Jonesboro): https://webapi.legistar.com/v1/jonesboro/events answers an anonymous
  GET with JSON (OData filters work). Each event has the body, date, agenda and minutes PDF links and
  an id; /events/<id>/eventitems lists the agenda items with their titles. Little Rock, Pulaski
  County, North Little Rock, Pine Bluff, Conway, Fayetteville and Springdale answer 403 "Access
  Denied" on the same API (Akamai), and littlerock.legistar.com answers 403 through the fetch ladder's
  Chrome step too.
  Index pages (Conway, Pulaski County quorum court and planning, Jonesboro's CivicPlus Agenda
  Center, Clarksville): the page is fetched through the fetch ladder and every link that looks like
  an agenda, packet, minutes, ordinance or resolution file dated 2024 or later is kept.

Steps:
  1. Read every event since --since from the Legistar API, keep those with an agenda or minutes file.
  2. Read each index page, keep the file links.
  3. Download each file (PDF), extract text with pdftotext, search it for every GEM plant, lead and
     power or data center term, keep the matching sentences with the file address.
  4. Write batches/us-ar/harvest/local_records.md and .json in the shared shape build_state_brief.py reads
     (bodies list, records with body, date, kind, title, url, named, leads and sentences, by_plant), and list every
     body that could not be read (so a person or the sweep searches it by hand for the leads in its county).

Offline: `python scopes/us-ar/harvest_local.py --match-only` rebuilds the json and md from the saved json and the
saved texts under scopes/us-ar/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean, clean_ws, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-ar"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept": "application/json"}

LEGISTAR = {"jonesboro": "Jonesboro City Council and committees (Craighead County)"}
INDEX_PAGES = {
    "conway-meetings": ("Conway city council and commissions (Faulkner County)", "https://conwayarkansas.gov/meetings/"),
    "pulaski-quorum-court": ("Pulaski County Quorum Court (ordinances, resolutions, minutes)", "https://www.pulaskicounty.net/quorum-court"),
    "pulaski-meetings": ("Pulaski County meetings and events", "https://www.pulaskicounty.net/meetings-events"),
    "pulaski-planning": ("Pulaski County planning and development", "https://www.pulaskicounty.net/planning-development"),
    "jonesboro-agenda-center": ("Jonesboro Agenda Center (CivicPlus)", "https://www.jonesboroar.gov/AgendaCenter"),
}
# Bodies that could not be read by a script on 2026-12-08, with what was tried. The sweep name-searches
# them by hand for the leads in their county only.
NOT_SCRIPTED = {
    "Little Rock board and planning (Pulaski County)": "littlerock.legistar.com and its web API answer 403 to curl, the impersonation step and Chrome",
    "North Little Rock, Sherwood, Wrightsville, Redfield, White Hall (Jefferson and Pulaski counties)": "no agenda archive a script can list",
    "Jefferson County Quorum Court and Pine Bluff": "jeffcoar.org, cityofpinebluff.com and cityofpinebluffar.gov fail to connect",
    "Union County and El Dorado": "eldoradoar.gov fails to connect",
    "Miller County and Texarkana": "millercountyar.gov answers 520",
    "Johnson County, Clarksville and Franklin County, Ozark": "clarksvillear.gov loads but lists no agenda archive; Franklin County posts none",
    "Hot Spring County, Malvern and Hempstead County, Hope": "no agenda archive found",
    "Mississippi County, Osceola, Blytheville and Independence County, Newark": "no agenda archive found",
}
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Entergy|SWEPCO|AECC|Arkansas Electric Coop|Liberty|Empire District|"
                         r"Oklahoma Gas|hyperscale|crypto|bitcoin|backup generator|on-?site generation|energy center", re.I)
LEAD_TERMS = re.compile(r"AVAIO|Jefferson Power|Ironwood|Lake Catherine|White Bluff|Independence (gas|plant|station)|Solaris|"
                        r"Syntex|Mattison|Fitzhugh|Magnet Cove|Union Power|Hot Spring Generating|Pine Bluff Energy|"
                        r"Oswald|McClellan|Carl Bailey|Benthaus|Fort Chadbourne|Project Big Pine|Google|West Memphis|"
                        r"Wrightsville|Naples", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# --------------------------------------------------------------- parsers ---

def parse_legistar_events(events, since):
    """Events with an agenda or minutes file, newest first. since is yyyy-mm-dd."""
    out = []
    for e in events or []:
        date = (e.get("EventDate") or "")[:10]
        if date < since:
            continue
        files = [u for u in (e.get("EventAgendaFile"), e.get("EventMinutesFile"), e.get("EventAgendaFile")) if u]
        out.append({"id": e.get("EventId"), "body": e.get("EventBodyName") or "", "date": date,
                    "agenda": e.get("EventAgendaFile") or "", "minutes": e.get("EventMinutesFile") or "",
                    "page": e.get("EventInSiteURL") or "", "files": sorted(set(files))})
    return sorted(out, key=lambda x: x["date"], reverse=True)


def parse_event_items(items):
    return [clean_ws(i.get("EventItemTitle") or "") for i in items or [] if i.get("EventItemTitle")]


def parse_links(html, base, min_year=2024):
    """File links on an index page that look like a meeting record dated min_year or later."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', html, re.S | re.I):
        text = clean_ws(clean(label))
        url = urljoin(base, href.replace("&amp;", "&"))
        blob = text + " " + url
        if not url.startswith("http") or not FILE_LINK.search(blob) or url in seen:
            continue
        years = [int(y) for y in re.findall(r"(20[12]\d)", blob)]
        if years and max(years) < min_year:
            continue
        if not re.search(r"\.pdf|ViewFile|DocumentCenter|Download|agenda|minutes", url, re.I):
            continue
        seen.add(url)
        out.append({"label": text[:140], "url": url})
    return out


def search_text(text, plant_terms):
    """Sentences that name a lead or a power or data center term, with which term."""
    hits = []
    for s in sentences(text):
        if len(s) < 25 or len(s) > 500:
            continue
        lead, power = LEAD_TERMS.search(s), POWER_TERMS.search(s)
        plant = next((t for t in plant_terms if t.lower() in s.lower()), "")
        if lead or plant or (power and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant", s, re.I)):
            hits.append({"term": (lead.group(0) if lead else plant or power.group(0)), "sentence": s})
    return hits[:12]


# ----------------------------------------------------------------- reads ---

def legistar_events(tenant, since):
    url = f"https://webapi.legistar.com/v1/{tenant}/events"
    params = {"$filter": f"EventDate ge datetime'{since}'", "$orderby": "EventDate desc", "$top": 1000}
    for i in range(3):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=120)
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(3 * (i + 1))
    report_failure(url, "000", "Legistar API GET failed three times")
    return None


def legistar_items(tenant, event_id):
    url = f"https://webapi.legistar.com/v1/{tenant}/events/{event_id}/eventitems"
    try:
        r = requests.get(url, headers=UA, timeout=120)
        return r.json() if r.status_code == 200 else []
    except (requests.RequestException, ValueError):
        return []


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def read_file(url, folder):
    """Download one file into the cache, return (text, state)."""
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    if not path.exists():
        ok = False
        for i in range(3):
            try:
                r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=180)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, url, "harvest_local: meeting record PDF")
                    ok = True
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            page = get(url, timeout=300)
            if page.status == "200" and page.text.strip():
                t = path.with_suffix(".txt")
                t.write_text(page.text, encoding="utf-8")
                log_download(t, url, "harvest_local: record read through the fetch ladder")
                return page.text, "read through the fetch ladder"
            return "", "not read after three tries and the fetch ladder"
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_local: text of the saved PDF")
    return text, "read" if text.strip() else "saved, no text layer"


def plant_terms():
    import csv
    sys.path.insert(0, str(REPO / "scripts"))
    from harvest_lib import CSV
    names = set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] == "Arkansas" and "IRP" not in r["Plant name"]:
                names.add(r["Plant name"])
    return sorted(n for n in names if len(n) > 4)


# ------------------------------------------------- records and matching ---

def plant_patterns():
    """{plant_id: [regex]} for the scope's named GEM plants (the docket harvester's list; plan placeholders have none)."""
    return dict(load_scope_module(SCOPE, "harvest_psc").PLANT_PATTERNS)


def load_plants():
    import csv
    plants = []
    seen = set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Arkansas" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "county": r.get("Local area (taluk, county)") or ""})
    return plants


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "ordinance", "resolution", "staff report"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, county_plants=()):
    """Plants and leads a record names, the sentences about them or about power and data center projects."""
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for m in LEAD_TERMS.finditer(s):
            leads.add(m.group(0).title() if m.group(0).isupper() else m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant", s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [],
            "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats))
    return r


def cached_text(cache, url):
    """The saved text of one downloaded file (harvest_local names it after the address), or ''."""
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats):
    """The saved local_records.json of either shape as (bodies, records). The first harvest wrote bodies as a dict with
    a list of hits each; hits of one address become one record, rescanned from the saved text when it is there."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    if isinstance(bodies, dict):
        old, bodies, records = bodies, [], []
        for key, b in old.items():
            bodies.append({"id": key, "name": b["label"], "county": "", "reader": "legistar" if key in LEGISTAR else "index",
                           "index": b.get("index", ""), "listed": b.get("files", b.get("events", 0)), "read": b.get("files", b.get("events", 0)),
                           "state": f"{b.get('files', b.get('events', 0))} {'files' if 'files' in b else 'events'} read"})
            groups = {}
            for h in b["hits"]:
                groups.setdefault((h["url"], h["date"]), []).append(h)
            for (url, date), hs in groups.items():
                text = cached_text(cache, url) or " ".join(h["sentence"] for h in hs)
                records.append(make_record(key, date, hs[0]["body"], url, text, "read", pats))
    else:
        for r in records:
            text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
            r.update(findings(text, pats))
    return bodies, [r for r in records if r["sentences"]]


def write_outputs(hv, bodies, records, plants, since, failed, stamp):
    pats = plant_patterns()
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_read": failed, "not_scripted": NOT_SCRIPTED,
            "not_posted": [{"name": k, "why": v} for k, v in NOT_SCRIPTED.items()]}
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        L += [f"  - \"{x[:300]}\"" for x in r["sentences"][:5]]
        return L

    L = [f"# Arkansas local records, {stamp}", "",
         f"Records filed since {since}. Every file address below is citable as it stands. A record is a lead: open it and cite it there.",
         "", "## Bodies read", ""]
    L += [f"- {b['name']}: {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for pid, idx in by_plant.items():
        if idx:
            L += [f"### {names.get(pid, pid)} ({pid})", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions", ""]
    for r in records:
        if not r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Not read by a script", ""] + [f"- {x}" for x in failed] + [f"- {k}: {v}" for k, v in NOT_SCRIPTED.items()]
    (hv / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=60, help="files read per body")
    ap.add_argument("--only", help="comma-separated body keys (jonesboro, or an INDEX_PAGES key)")
    ap.add_argument("--match-only", action="store_true",
                    help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    terms = plant_terms()
    plants, pats = load_plants(), plant_patterns()
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = from_saved(saved, cache, pats)
        by_plant = write_outputs(hv, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    result, failed = {}, []

    for tenant, label in LEGISTAR.items():
        if only and tenant not in only:
            continue
        events = legistar_events(tenant, args.since)
        if events is None:
            failed.append(f"{label}: Legistar API not read")
            continue
        ev = parse_legistar_events(events, args.since)
        log(f"{tenant}: {len(ev)} events with files")
        rec = {"label": label, "events": len(ev), "hits": []}
        n = 0
        for e in ev:
            for t in parse_event_items(legistar_items(tenant, e["id"])):
                if LEAD_TERMS.search(t) or POWER_TERMS.search(t):
                    rec["hits"].append({"date": e["date"], "body": e["body"], "url": e["page"], "term": "agenda item", "sentence": t[:300]})
            for u in e["files"][: 1]:
                if n >= args.max_files:
                    break
                text, state = read_file(u, cache)
                n += 1
                for h in search_text(text, terms):
                    rec["hits"].append({"date": e["date"], "body": e["body"], "url": u, **h})
        result[tenant] = rec

    for key, (label, url) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        page = get(url, timeout=180)
        if page.status != "200" or not page.text:
            failed.append(f"{label}: index page {url} not read (status {page.status})")
            continue
        links = parse_links(page.text, url)
        log(f"{key}: {len(links)} file links")
        rec = {"label": label, "index": url, "files": len(links), "hits": []}
        for ln in links[: args.max_files]:
            text, state = read_file(ln["url"], cache)
            for h in search_text(text, terms):
                rec["hits"].append({"date": "", "body": ln["label"], "url": ln["url"], **h})
        result[key] = rec

    # the live run keeps its hit lists, then goes through the same conversion as --match-only
    saved = {"since": args.since, "bodies": result, "not_read": failed}
    bodies, records = from_saved(saved, cache, pats)
    write_outputs(hv, bodies, records, plants, args.since, failed, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
