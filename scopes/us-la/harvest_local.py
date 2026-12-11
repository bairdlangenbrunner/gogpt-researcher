"""
Harvest Louisiana parish, city and state-board meeting records before a research sweep (scope us-la).

Louisiana parishes (police juries and parish councils) and cities have no siting board for a plant of any size, and the state's Industrial Tax
Exemption Program (ITEP) is the one statewide record that names new industrial plants, captive power and data centers early: every ITEP
application is on a Board of Commerce and Industry agenda (Louisiana Economic Development, opportunitylouisiana.gov) with the company, the
parish, the project and the investment, a year or more before an air permit. What was found on 2026-12-10, no login (the attempts are in
scopes/us-la/access_attempts.jsonl):

  Board of Commerce and Industry (ITEP, Quality Jobs, Enterprise Zone): https://www.opportunitylouisiana.gov/boards-reports-and-rules/
  louisiana-board-of-commerce-and-industry lists each meeting's agenda and minutes as PDFs under admin.opportunitylouisiana.gov/wp-content/
  uploads/<yyyy>/<mm>/ (read through the fetch ladder). The agendas are the public list of applications.
  CivicClerk (Ascension Parish): the portal is a JavaScript app, but its own data call is open JSON, https://<tenant>.api.civicclerk.com/v1/Events
  with an OData filter on startDateTime; each event carries publishedFiles (agenda, agenda packet, minutes), each a fileId at
  https://<tenant>.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=<id>,plainText=false).
  Index pages (CivicPlus Agenda Center for Baton Rouge, Plaquemines, St. James and Jefferson; Lafayette's council page, the Cameron Parish
  Police Jury, the Bossier Parish Police Jury, the St. Charles Parish Council, the Terrebonne Parish Council on Granicus, the New Orleans
  City Council and its committees, the Caddo Commission): the page is fetched through the fetch ladder, then up to six sub-lists it links to,
  and every link that looks like an agenda, packet, minutes or resolution file dated 2024 or later is kept (la_lib.crawl_index).

Steps:
  1. Read every body's meeting list (CivicClerk JSON or index page).
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-la/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date,
     kind, title, url, named, leads and sentences, by_plant), and list every body no script could read with what a person asks the clerk for.

Offline: `python scopes/us-la/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-la/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import la_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-la"
STATE = "Louisiana"
UA = {"User-Agent": lib.UA}

# key: (label, tenant). Read on 2026-12-10.
CIVICCLERK = {
    "ascension-council": ("Ascension Parish Council and planning bodies (Clean Hydrogen Works LA-2, Donaldsonville, Geismar plants)", "ascensionparishla"),
}
INDEX_PAGES = {
    "ci-board-itep": ("Louisiana Board of Commerce and Industry (every ITEP, Quality Jobs and Enterprise Zone application; the statewide early record of "
                      "new industrial plants, captive power and data centers)",
                      ["https://www.opportunitylouisiana.gov/boards-reports-and-rules/louisiana-board-of-commerce-and-industry"]),
    "ebr-metro": ("East Baton Rouge Metro Council and Planning Commission (ExxonMobil Baton Rouge, Louisiana 1 and 2)",
                  ["https://www.brla.gov/AgendaCenter"]),
    "plaquemines": ("Plaquemines Parish Council and planning (Plaquemines LNG, Venture Global)", ["https://www.plaqueminesparish.gov/AgendaCenter"]),
    "st-james": ("St. James Parish Council (industrial and data center projects)", ["https://www.stjamesla.com/agendacenter"]),
    "jefferson": ("Jefferson Parish Council (Nine Mile Point)", ["https://www.jeffparish.gov/AgendaCenter",
                                                               "http://jp-appserver.jeffparish.net/agendadisplay/"]),
    "cameron-pj": ("Cameron Parish Police Jury (Calcasieu Pass, CP2, Commonwealth LNG)", ["https://cameronpj.org/police-jury/agendas-minutes/"]),
    "bossier-pj": ("Bossier Parish Police Jury (data center leads)", ["https://www.bossierparishla.gov/police-jury/meetings-and-agendas/meeting-minutes",
                                                                   "https://www.bossierparishla.gov/police-jury/meetings-and-agendas/upcoming-meeting-agenda"]),
    "terrebonne": ("Terrebonne Parish Consolidated Government council (Houma industrial leads)", ["https://tpcg.granicus.com/ViewPublisher.php?view_id=1"]),
    "caddo": ("Caddo Parish Commission (SWEPCO Arsenal Hill, Lieberman, Stall)", ["https://caddo.gov/commission-clerks-office/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried and what a person asks for.
LEGISTAR = {"stcharlesgov": ("St. Charles Parish Council (Little Gypsy, Waterford, St. Charles, Dow, Taft)", "stcharlesgov")}


def read_legistar(tenant, since, until, limit, http=None):
    """Events of a Legistar tenant since a date, newest first, keeping those with an agenda or minutes file. The web API answers an
    anonymous JSON call (https://webapi.legistar.com/v1/<tenant>/events). Returns (rows, error)."""
    http = http or (lambda u: requests.get(u, headers=UA, timeout=120))
    rows, skip, err = [], 0, ""
    while len(rows) < limit * 4:
        url = (f"https://webapi.legistar.com/v1/{tenant}/events?$filter=EventDate ge datetime'{since}' and EventDate le datetime'{until}'"
               f"&$orderby=EventDate desc&$top=100&$skip={skip}")
        try:
            r = http(url)
        except requests.RequestException as e:
            return rows, f"Legistar API not read ({e.__class__.__name__})"
        if r.status_code != 200:
            return rows, f"Legistar API answered {r.status_code}"
        page = r.json()
        for e in page:
            files = [(e.get(k), n) for k, n in (("EventAgendaFile", "Agenda"), ("EventMinutesFile", "Minutes")) if e.get(k)]
            if files:
                rows.append({"date": (e.get("EventDate") or "")[:10], "body": e.get("EventBodyName") or "", "files": files})
        if len(page) < 100:
            break
        skip += 100
    return rows, err


NOT_SCRIPTED = {
    "New Orleans City Council full-council and committee meeting pages (Entergy New Orleans, New Orleans Power Station)":
        "council.nola.gov/meetings lists meeting pages whose documents sit on a sub page without a file list; the utility dockets are read in full by harvest_psc.py, and the sweep name-searches the meeting pages for the plants",
    "Lafayette City-Parish Council (Lafayette Utilities System plants, Bonin, Hargis-Hebert, Labbe)":
        "apps.lafayettela.gov/obcouncil is an OnBase script page with no static file list; the sweep opens it in the browser render and searches by plant name",
    "Calcasieu Parish Police Jury, Lake Charles and Sulphur councils (Lake Charles, Calcasieu, Woodside Louisiana LNG, Westlake, Nelson, Acadia nearby)":
        "calcasieuparish.gov answers no connection (status 000) to curl, the fetch ladder and the http variant; the sweep reads the Wayback copy and asks the Police Jury clerk for agendas that name the plants",
    "Richland Parish Police Jury (Franklin Farms, Meta Hyperion, Rayville)":
        "no working Police Jury website was found (richlandparish.org is a parked domain); ask the clerk for 2025 and 2026 agendas and minutes naming Meta, Hyperion, Entergy or Franklin Farms",
    "Iberville, Pointe Coupee, St. Mary, Lafourche, Ouachita and Evangeline police juries (Plaquemine, Carville, Big Cajun, Teche, Argent LNG, Perryville, Coughlin)":
        "their sites list no dated files in a static page; the sweep name-searches them by plant and asks the clerk",
    "Washington Parish, Acadia Parish, Jefferson Davis and Allen police juries": "no website a script can read was found; ask the clerk",
    "Louisiana Department of Natural Resources Office of Conservation and the Louisiana Mineral Board (LNG terminal and pipeline orders)":
        "SONRIS pages load but are not searched here; the sweep reads them by name for each LNG terminal",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Stack Infrastructure|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Compass Datacenters|Meta Platforms|Hyperion|"
                        r"Amazon Data Services|VoltaGrid|Bloom Energy|hyperscale|Crusoe|CoreWeave|xAI|OpenAI|Stargate|"
                        r"Venture Global|Cheniere|Woodside|Commonwealth LNG|Argent LNG|Lake Charles LNG|Energy Transfer|NextEra|"
                        r"cogeneration|combined[- ]cycle", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ CivicClerk ---

def civicclerk_url(tenant, skip, since, until):
    flt = quote(f"startDateTime ge {since}T00:00:00Z and startDateTime le {until}T23:59:59Z", safe="")
    return (f"https://{tenant}.api.civicclerk.com/v1/Events?$filter={flt}&$orderby={quote('startDateTime desc')}&$top=15&$skip={skip}")


def civicclerk_file_url(tenant, file_id):
    return f"https://{tenant}.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId={file_id},plainText=false)"


def parse_civicclerk(data, tenant):
    """[{date, title, files: [{label, url, kind}]}] from one Events response (events with no published file are dropped)."""
    out = []
    for e in (data or {}).get("value") or []:
        files = [{"label": f"{e.get('eventName', '')} {f.get('name', '')}".strip(), "kind": (f.get("type") or "record").lower(),
                  "url": civicclerk_file_url(tenant, f["fileId"])} for f in e.get("publishedFiles") or [] if f.get("fileId")]
        if files:
            out.append({"date": (e.get("startDateTime") or "")[:10], "title": clean_title(e), "files": files})
    return out


def clean_title(e):
    return f"{e.get('eventName', '')} ({e.get('categoryName', '')})".strip()


def read_civicclerk(tenant, since, until, max_events, http=None):
    """Events with files, newest first, paging with $skip until `max_events` or the list ends."""
    http = http or (lambda u: requests.get(u, headers=UA, timeout=90))
    rows, skip, err = [], 0, ""
    while len(rows) < max_events:
        try:
            r = http(civicclerk_url(tenant, skip, since, until))
            if r.status_code != 200:
                err = f"events call returned {r.status_code}"
                break
            data = r.json()
        except (requests.RequestException, ValueError) as e:
            err = f"events call failed: {type(e).__name__}"
            break
        got = (data or {}).get("value") or []
        rows += parse_civicclerk(data, tenant)
        if len(got) < 15:
            break
        skip += 15
        time.sleep(0.2)
    return rows[:max_events], err


# ------------------------------------------------------------------ records ---

def civicclerk_records(key, tenant, rows, cache, pats, max_files):
    recs, read = [], 0
    for ev in rows:
        for f in ev["files"]:
            if read >= max_files:
                return recs, read
            text, state = lib.read_file(get, log_download, f["url"], cache)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ev["date"], f"{f['label']}"[:200], f["url"], text, state, pats, LEAD_TERMS)
                rec["kind"] = {"agenda packet": "packet", "agenda": "agenda", "minutes": "minutes"}.get(f["kind"], rec["kind"])
                if rec["sentences"]:
                    recs.append(rec)
    return recs, read




def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=30, help="files read per body")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()
    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    plants = [p for p in lib.load_plants(STATE) if not lib.PLACEHOLDER.search(p["name"])]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Louisiana", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, stamp)
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    for key, (label, tenant) in CIVICCLERK.items():
        if only and key not in only:
            continue
        rows, err = read_civicclerk(tenant, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = civicclerk_records(key, tenant, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "civicclerk", "index": f"https://{tenant}.portal.civicclerk.com/",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
    for key, (label, tenant) in LEGISTAR.items():
        if only and key not in only:
            continue
        rows, err = read_legistar(tenant, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        read = 0
        for row in rows:
            for url, kind in row["files"]:
                if read >= args.max_files:
                    break
                text, state = lib.read_file(get, log_download, url, cache)
                if text.strip():
                    read += 1
                    rec = lib.make_record(key, row["date"], f"{row['body']} {kind}", url, text, state, pats, LEAD_TERMS)
                    if rec["sentences"]:
                        records.append(rec)
        bodies.append({"id": key, "name": label, "county": "", "reader": "legistar", "index": f"https://{tenant}.legistar.com/Calendar.aspx",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
    for key, (label, urls) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        links, seen = [], set()
        for u in urls:
            got, err = lib.crawl_index(get, u, year)
            if err:
                failed.append(f"{label}: {err}")
            for x in got:
                if x["url"] not in seen:
                    seen.add(x["url"])
                    links.append(x)
        read = 0
        for ln in links[:args.max_files]:
            text, state = lib.read_file(get, log_download, ln["url"], cache)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ln.get("date", ""), ln["label"], ln["url"], text, state, pats, LEAD_TERMS)
                if rec["sentences"]:
                    records.append(rec)
        bodies.append({"id": key, "name": label, "county": "", "reader": "index", "index": urls[0], "listed": len(links), "read": read,
                       "state": f"{len(links)} file links listed since {args.since}, {read} files read"})
        log(f"{key}: {len(links)} file links, {read} read")
    lib.write_local_outputs(hv, "Louisiana", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
