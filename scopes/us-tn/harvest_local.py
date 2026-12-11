"""
Harvest Tennessee local government records before a research sweep (scope us-tn).

A Tennessee data center or gas plant that is not TVA's first shows in a county commission, city council, planning commission or
industrial development board agenda, then in an air permit (and since the 2026 self-generation law, sometimes in no state permit at all).
TVA's own plants are county sites too: the review pages name the county. What was found on 2026-12-10, no login:

  Legistar web API (Metro Nashville): https://webapi.legistar.com/v1/nashville/events lists every meeting with its agenda and minutes file.
      (memphis and shelbycountytn answer the API with Access Denied: Memphis posts its agendas as PDFs on memphistn.gov instead.)
  CivicPlus Agenda Center (Shelby County): /AgendaCenter, category lists at /AgendaCenter/UpdateCategoryList?year=&catID=.
  Index pages (Memphis City Council agendas, and the commission or council pages of Haywood, Cheatham, Weakley, Hawkins, Humphreys, Roane,
      Bradley, Hamilton, Knox, Sumner, Anderson counties and the cities of Gallatin, Cleveland): fetched through the fetch ladder, then the
      sub-lists they link to, and every agenda, packet, minutes or resolution file dated 2024 or later is kept (njde_lib.crawl_index).

Steps:
  1. Read every body's list and keep the files dated on or after --since (newest first, --max-files per body).
  2. Download each file, extract text with pdftotext, search it for every GEM plant, lead and power or data center term, keep the matching
     sentences with the file address.
  3. Write batches/us-tn/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date, kind,
     title, url, named, leads and sentences, by_plant) and list every body no script could read.

Offline: `python scopes/us-tn/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-tn/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "us-nj"))
import njde_lib as lib  # noqa: E402
import requests  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, log_download, report_failure  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-tn"
STATE = "Tennessee"

# GEM plant -> patterns for a meeting record (hand-checked; a bare county or city name is not enough).
PLANT_EXTRA = {
    "L100000104184": [r"\ballen (fossil|combustion|aero|plant|cts?)"],
    "L100000402314": [r"brownsville (peaking|combustion|plant|power)"],
    "L100001025926": [r"cheatham county (generation|power|plant|site)", r"\bcheatham\b.{0,40}\b(combustion|gas|peaker)"],
    "L100001047326": [r"\bxai\b|x\.ai", r"colossus"],
    "L100000104186": [r"cumberland (fossil|steam|reservation|combined)"],
    "L100000104187": [r"gallatin (fossil|plant|steam|power)"],
    "L100000402317": [r"gleason (generating|plant|power|combustion)"],
    "L100000104188": [r"john sevier"],
    "L100001023646": [r"johnsonville (aero|combustion|ct|gas|plant|fossil)"],
    "L100000104189": [r"johnsonville (aero|combustion|ct|gas|plant|fossil)"],
    "L100001047059": [r"kingston (fossil|reservation|energy|combined|gas|plant)"],
    "L100000402321": [r"lagoon creek"],
    "L100001089353": [r"project river"],
}
LEAD_TERMS = re.compile(r"data cent\w*|datacenter|hyperscale|xAI|x\.AI|Colossus|Project River|behind[- ]the[- ]meter|self[- ]generation|"
                        r"on-?site (?:generation|power)|gas turbines?|natural gas (?:plant|power|generat)\w*|combined cycle|\bpeaker|"
                        r"Tennessee Valley Authority|\bTVA\b|bitcoin|crypto\w*|megasite|Vantage|QTS|Crusoe|Meta Platforms|Google|Amazon", re.I)

# key: (label, reader, argument, counties/places for the "nearby plants" hint)
LEGISTAR = {"nashville": ("Metro Nashville and Davidson County (council, planning commission, zoning appeals)", "nashville")}
# Shelby County's Agenda Center page loads but holds no categories and every category list call answers 404 (probed 2026-12-10), and its Legistar
# calendar and API refuse a script. The reader stays for counties whose center works; Shelby County is listed in NOT_SCRIPTED.
AGENDA_CENTERS = {}
BODY_RX = re.compile(r"commission|council|planning|zoning|board of|committee|industrial|development", re.I)
INDEX_PAGES = {
    "memphis-council": ("Memphis City Council agendas and documents (xAI, Allen, Colossus, Southaven)", ["https://www.memphistn.gov/city-council-meeting-agenda"]),
    "haywood-brownsville": ("Haywood County and Brownsville (Lagoon Creek, Brownsville Peaking, the megasite power supply)", ["https://www.brownsvilletn.gov/"]),
    "cheatham": ("Cheatham County commission and planning (Cheatham County Generation Site)", ["https://www.cheathamcountytn.gov/"]),
    "weakley": ("Weakley County (Gleason)", ["https://www.weakleycountytn.gov/"]),
    "hawkins": ("Hawkins County (John Sevier)", ["https://www.hawkinscountytn.gov/"]),
    "humphreys": ("Humphreys County (Johnsonville)", ["https://www.humphreyscountytn.gov/"]),
    "roane": ("Roane County commission (Kingston)", ["https://www.roanecountytn.gov/"]),
    "bradley": ("Bradley County commission and planning (Project River)", ["https://www.bradleycountytn.gov/"]),
    "cleveland": ("City of Cleveland council and planning commission (Project River)", ["https://www.clevelandtn.gov/"]),
    "hamilton": ("Hamilton County commission", ["https://www.hamiltontn.gov/"]),
    "knox": ("Knox County commission", ["https://www.knoxcounty.org/commission/"]),
    "sumner": ("Sumner County commission and the City of Gallatin (Gallatin)", ["https://www.sumnercountytn.gov/", "https://www.gallatintn.gov/"]),
    "anderson": ("Anderson County commission (Bull Run site)", ["https://www.andersoncountytn.gov/"]),
}
# Bodies no script reads, with the routes tried (the plan lists the person step).
NOT_SCRIPTED = {
    "Shelby County Commission and committees (xAI, Allen, Colossus, the Memphis megasite)": "the Agenda Center page has no categories and the Legistar API and calendar refuse a script (Access Denied); read the commission agendas at shelbycountytn.gov by hand and the county's own news page",
    "Stewart County and Cumberland City (Cumberland Fossil Plant, the combined cycle units)": "stewartcountytn.org and stewartcountytn.gov did not connect on 2026-12-10 (fetch ladder, host variants); find the county's real site and retry",
    "Haywood County commission": "haywoodcountytn.gov and haywoodcounty-tn.org did not connect; only the City of Brownsville site is read",
    "Shelby County Land Use Control Board and Memphis and Shelby County Office of Planning and Development (rezonings, special use permits)": "no board page was found by search; its recommendations are inside the Memphis City Council planning and zoning packets that the Memphis index reads",
    "Chattanooga city council and Hamilton County planning": "not yet read by a script; see the plan",
}


def log(m):
    print(m, file=sys.stderr, flush=True)


# ---------------------------------------------------------- Agenda Center ---

def parse_agenda_center(page, base, since, body=""):
    """Rows of a CivicPlus Agenda Center category list: date, label and the agenda and minutes file addresses of each meeting."""
    out = []
    for m in re.finditer(r'<tr[^>]*class="catAgendaRow"[^>]*>(.*?)</tr>', page or "", re.S):
        row = m.group(1)
        link = re.search(r'href="(/AgendaCenter/ViewFile/Agenda/_(\d{2})(\d{2})(\d{4})-(\d+))"[^>]*>(.*?)</a>', row, re.S)
        if not link:
            continue
        href, mm, dd, yy, _id, label = link.groups()
        date = f"{yy}-{mm}-{dd}"
        if date < since:
            continue
        files = [urljoin(base, href)]
        mins = re.search(r'href="(/AgendaCenter/ViewFile/Minutes/[^"]+)"', row)
        if mins:
            files.append(urljoin(base, mins.group(1)))
        out.append({"date": date, "title": clean_ws(clean(label))[:200], "body": body, "files": files})
    return out


def parse_agenda_center_cats(page):
    """{category id: name} of an Agenda Center page (each category is an h2 followed by its category-panel-<id>)."""
    cats = {}
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", page or "", re.S):
        near = re.search(r"category-panel-(\d+)", page[m.end(): m.end() + 8000])
        name = clean_ws(clean(m.group(1)))
        if near and name and name not in ("Tools", "Loading") and not name.startswith("Search Agendas"):
            cats.setdefault(int(near.group(1)), name)
    return cats


def read_agenda_center(label, base, since, max_files):
    page = get(base + "/AgendaCenter", timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: Agenda Center not read (status {page.status})"
    cats = {k: v for k, v in parse_agenda_center_cats(page.text).items() if BODY_RX.search(v)}
    if not cats:
        # The page lists its categories by script; probe the category numbers for the newest year and keep those that return meetings.
        for cid in range(1, 41):
            r = get(f"{base}/AgendaCenter/UpdateCategoryList?year={time.localtime().tm_year}&catID={cid}&startDate=&endDate=&term=&prevVersionScreen=false", timeout=120)
            if r.status == "200" and r.text and "catAgendaRow" in r.text:
                cats[cid] = f"category {cid}"
    rows = []
    for cid, name in cats.items():
        for year in range(int(since[:4]), time.localtime().tm_year + 1):
            r = get(f"{base}/AgendaCenter/UpdateCategoryList?year={year}&catID={cid}&startDate=&endDate=&term=&prevVersionScreen=false", timeout=180)
            if r.status == "200" and r.text:
                rows += parse_agenda_center(r.text, base, since, name)
    seen, out = set(), []
    for r in sorted(rows, key=lambda x: x["date"], reverse=True):
        if r["files"][0] not in seen:
            seen.add(r["files"][0])
            out.append(r)
    return out[:max_files * max(1, len(cats))], ""


# ---------------------------------------------------------------- Legistar ---

def parse_legistar_events(events, since, body_rx=BODY_RX):
    """Meetings of a Legistar events reply: date, body, agenda and minutes file addresses (cancelled meetings and other bodies dropped)."""
    out = []
    for e in events or []:
        date = (e.get("EventDate") or "")[:10]
        body = e.get("EventBodyName") or ""
        if date < since or not body_rx.search(body) or str(e.get("EventAgendaStatusName", "")).lower() == "cancelled":
            continue
        files = [f for f in (e.get("EventAgendaFile"), e.get("EventMinutesFile")) if f]
        if files:
            out.append({"date": date, "title": f"{body.strip()} {date}", "body": body.strip(), "files": files})
    return out


def read_legistar(label, client, since, max_files):
    out, skip = [], 0
    while True:
        url = (f"https://webapi.legistar.com/v1/{client}/events?$filter=EventDate ge datetime'{since}'&$orderby=EventDate desc&$top=1000&$skip={skip}")
        r = requests.get(url, headers={"User-Agent": lib.UA}, timeout=180)
        if r.status_code != 200:
            report_failure(url, r.status_code, "Legistar API call failed")
            return (out or None), f"{label}: Legistar API answered {r.status_code}"
        batch = r.json()
        out += parse_legistar_events(batch, since)
        if len(batch) < 1000:
            break
        skip += 1000
    return out[:max_files * 3], ""


# ------------------------------------------------------------- findings ---

def plant_patterns(plants):
    return lib.plant_patterns(plants, PLANT_EXTRA)


def findings(text, pats):
    return lib.findings(text, pats, LEAD_TERMS)


def make_record(body, date, title, url, text, state, pats):
    return lib.make_record(body, date, title, url, text, state, pats, LEAD_TERMS)


def from_saved(saved, cache, pats):
    return lib.from_saved(saved, cache, pats, LEAD_TERMS)


def write_outputs(hv, bodies, records, plants, since, failed, stamp):
    return lib.write_local_outputs(hv, "Tennessee", bodies, records, plants, since, failed, NOT_SCRIPTED, stamp)


def scan_meetings(key, label, meetings, cache, pats, max_files):
    records = []
    for m in meetings[:max_files]:
        for url in m["files"][:2]:
            text, state = lib.read_file(get, log_download, url, cache)
            records.append(make_record(key, m["date"], m["title"], url, text, state, pats))
    return records


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=8, help="newest files read per body")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and texts, no network")
    args = ap.parse_args()
    hv = REPO / "batches" / SCOPE / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    cache = scope_work(SCOPE) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    pats = plant_patterns(plants)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = from_saved(saved, cache, pats)
        by_plant = write_outputs(hv, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], stamp)
        log(f"{len(records)} records; {sum(1 for v in by_plant.values() if v)} plants named")
        return
    only = set(args.only.split(",")) if args.only else None
    bodies, records, failed = [], [], []
    for key, (label, client) in LEGISTAR.items():
        if only and key not in only:
            continue
        meetings, err = read_legistar(label, client, args.since, args.max_files)
        if err:
            failed.append(err)
        recs = scan_meetings(key, label, meetings or [], cache, pats, args.max_files * 3)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "legistar", "listed": len(meetings or []), "read": len(recs),
                       "state": err or f"{len(meetings or [])} meetings listed since {args.since}"})
        log(f"{key}: {len(recs)} files")
    for key, (label, base) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        meetings, err = read_agenda_center(label, base, args.since, args.max_files)
        if err:
            failed.append(err)
        recs = scan_meetings(key, label, meetings or [], cache, pats, args.max_files * 3)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "agenda center", "listed": len(meetings or []), "read": len(recs),
                       "state": err or f"{len(meetings or [])} meetings listed since {args.since}"})
        log(f"{key}: {len(recs)} files")
    for key, (label, urls) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        links, errs = [], []
        for u in urls:
            got, err = lib.crawl_index(get, u, int(args.since[:4]))
            links += got
            if err:
                errs.append(err)
        failed += errs
        links = sorted({x["url"]: x for x in links}.values(), key=lambda x: x["date"], reverse=True)
        recs = []
        for x in links[:args.max_files]:
            text, state = lib.read_file(get, log_download, x["url"], cache)
            recs.append(make_record(key, x["date"], x["label"], x["url"], text, state, pats))
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "index", "listed": len(links), "read": len(recs),
                       "state": "; ".join(errs) or f"{len(links)} file links listed since {args.since}, {len(recs)} files read"})
        log(f"{key}: {len(links)} links, {len(recs)} read")
    records = [r for r in records if r["sentences"]]
    by_plant = write_outputs(hv, bodies, records, plants, args.since, failed, stamp)
    log(f"{len(records)} records; {sum(1 for v in by_plant.values() if v)} plants named; {len(failed)} bodies not read")


if __name__ == "__main__":
    main()
