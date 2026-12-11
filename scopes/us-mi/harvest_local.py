"""
Harvest Michigan county, township and city meeting records before a research sweep (scope us-mi).

Michigan has no state siting board for a gas plant under 100 MW or a data center generator fleet, and a township must rezone or issue a special
land use permit first. A DTE or Consumers Energy plant, a data center campus or a developer's plant therefore shows in a township board,
planning commission or county board agenda long before an air permit (Hampton and Thetford Townships for Consumers, Handy and Milan Townships
for DTE, Saline Township for the Oracle campus, Van Buren Township for Google, Marshall for MEC). What was found on 2026-12-10, no login (the
attempts are in scopes/us-mi/access_attempts.jsonl):

  CivicClerk (Washtenaw, St. Clair, Monroe, Calhoun, Eaton, Van Buren, Cass and Kalamazoo counties, the cities of Marquette, Jackson, Lansing,
  Marshall, Midland, Bay City, Oakland, Macomb and Lenawee counties; Wyandotte's tenant answers an empty list and is not read): the portal is a JavaScript app, but its own data call is open JSON,
  https://<tenant>.api.civicclerk.com/v1/Events with an OData filter on startDateTime (15 events a call, $skip pages). Each event carries
  publishedFiles (agenda, agenda packet, minutes), each a fileId; the file is at
  https://<tenant>.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=<id>,plainText=false).
  eScribe (Livingston County, which governs Handy Township's county): a POST to https://<host>/MeetingsCalendarView.aspx/GetCalendarMeetings
  with a start and end date answers every meeting with MeetingDocumentLink rows; a file is https://<host><Url>.
  Legistar (Genesee County, Detroit): https://webapi.legistar.com/v1/<client>/events answers JSON only to a browser User-Agent (curl's gets an
  Akamai "Access Denied", and so does a client name that does not exist); EventAgendaFile and EventMinutesFile are the files.
  Index pages (WordPress and Revize township sites, CivicPlus pages): the page is fetched through the fetch ladder, then up to six sub-lists
  it links to, and every link that looks like an agenda, packet, minutes or notice file dated 2024 or later is kept (mi_lib.crawl_index).

Steps:
  1. Read every body's meeting list (JSON call or index page).
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-mi/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date,
     kind, title, url, named, leads and sentences, by_plant), and list every body no script could read with what a person asks the clerk for.

Offline: `python scopes/us-mi/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-mi/work/local/, with no network.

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
import mi_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-mi"
STATE = "Michigan"
UA = {"User-Agent": lib.UA}

# key: (label, tenant). Tenants answered an open Events call on 2026-12-10.
CIVICCLERK = {
    "washtenaw-co": ("Washtenaw County Board of Commissioners and planning (Saline, Lima, Pittsfield and Ypsilanti data center and gas leads)", "washtenawcomi"),
    "stclair-co": ("St. Clair County Board of Commissioners (Belle River, Blue Water, Dean, Greenwood)", "stclaircomi"),
    "monroe-co": ("Monroe County Board of Commissioners (Milan Township DTE plant, Monroe coal replacement, Frenchtown)", "monroecomi"),
    "calhoun-co": ("Calhoun County Board of Commissioners (MEC North and South near Marshall)", "calhouncomi"),
    "eaton-co": ("Eaton County Board of Commissioners (Delta Energy Park, Lansing BWL)", "eatoncomi"),
    "vanburen-co": ("Van Buren County Board of Commissioners (New Covert)", "vanburencomi"),
    "cass-co": ("Cass County Board of Commissioners (Indeck Niles)", "casscomi"),
    "kalamazoo-co": ("Kalamazoo County Board of Commissioners (Kalamazoo River generating station)", "kalamazoocomi"),
    "marquette-city": ("City of Marquette Commission and Board of Light and Power (Marquette Energy Center)", "marquettemi"),
    "jackson-city": ("City of Jackson council and planning (Jackson generating station)", "jacksonmi"),
    "lansing-city": ("City of Lansing council and Board of Water and Light items (Delta Energy Park)", "lansingmi"),
    "marshall-city": ("City of Marshall council and planning (MEC North and South)", "marshallmi"),
    "midland-city": ("City of Midland council and planning (Midland Cogeneration Venture)", "midlandmi"),
    "baycity-city": ("City of Bay City commission (Karn site neighbor, Bay County power station)", "baycitymi"),
    "oakland-co": ("Oakland County Board of Commissioners (data center leads)", "oaklandcomi"),
    "macomb-co": ("Macomb County Board of Commissioners (data center leads)", "macombcomi"),
    "lenawee-co": ("Lenawee County Board of Commissioners (data center leads)", "lenaweecomi"),
}
# key: (label, host). eScribe tenants.
ESCRIBE = {
    "livingston-co": ("Livingston County Board of Commissioners (Handy Township DTE plant, Howell and Fowlerville data center leads)", "pub-livingston.escribemeetings.com"),
}
# key: (label, Legistar client). The Web API answers a browser User-Agent only.
LEGISTAR = {
    "genesee-co": ("Genesee County Board of Commissioners (Thetford Township Consumers plant, Genesee County power station)", "geneseecountymi"),
    "detroit-council": ("Detroit City Council and its committees (Delray, DTE sites, data center leads)", "detroit"),
}
# key: (label, [index pages]). Addresses confirmed to list 2025 and 2026 meeting files on 2026-12-10.
INDEX_PAGES = {
    "hampton-twp": ("Hampton Township board and planning commission, Bay County (Consumers Karn site, Bay County power station)",
                    ["https://hamptontownshipmi.gov/board-of-trustees/", "https://hamptontownshipmi.gov/planning-commission/"]),
    "handy-twp": ("Handy Township board and planning commission, Livingston County (DTE Livingston County Project, Handy Township power station)",
                  ["https://www.handytownship.org/government/boards_and_commissions/township_board.php",
                   "https://www.handytownship.org/government/boards_and_commissions/planning_commission.php"]),
    "milan-twp": ("Milan Township board and planning commission, Monroe County (DTE Monroe County Project, Milan Township power station)",
                  ["https://milantownship.org/agenda-and-minutes/", "https://milantownship.org/planning-commission-agenda-and-minutes/"]),
    "thetford-twp": ("Thetford Township board, planning commission and zoning appeals, Genesee County (Consumers Thetford site, Genesee County power station)",
                     ["https://thetfordtwpmi.gov/board-of-trustees/", "https://thetfordtwpmi.gov/planning-commission/",
                      "https://thetfordtwpmi.gov/zoning-board-of-appeals/"]),
    "bay-co": ("Bay County Board of Commissioners (Karn and Weadock site, Bay County power station)",
               ["https://www.baycountymi.gov/departments/board_of_commissioners/index.php"]),
    "saline-twp": ("Saline Township board, planning commission and the data center page, Washtenaw County (Oracle and Related Digital campus)",
                   ["https://salinetownship.org/board-of-trustees/", "https://salinetownship.org/planning-commission/",
                    "https://salinetownship.org/data-center-update/", "https://salinetownship.org/documents/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried and what a person asks for. The sweep name-searches
# them by hand for the plants and leads in their county only.
NOT_SCRIPTED = {
    "China Township, St. Clair County (Belle River)":
        "chinatwp.net loads (agendas page https://chinatwp.net/home/agendas-minutes-synopsis-and-videos/) but its files sit in a Documents-On-Demand tree at chinatwpmi.documents-on-demand.com that loads through the fetch ladder as a script shell with no file list and a Cloudflare Turnstile script; a person asks the clerk for board and planning minutes that name DTE or Belle River",
    "Fowlerville and Howell Township, Livingston County": "no township site answered at howelltownship.org or fowlervillemi.org; Livingston County's eScribe covers county items",
    "Van Buren Township, Wayne County (Google data center, DTE contract)": "VBTmi.gov (Revize) loads but its agenda page was not probed beyond the home page; the sweep name-searches it",
    "Lyon Township, Oakland County and Lima Township, Washtenaw County (data center and gas moratorium leads)": "lyontwp.org is a Revize site; Lima Township's site was not found. The sweep name-searches them",
    "Holland Board of Public Works and Holland city council (Holland Energy Park, 48th Street)": "cityofholland.civicweb.net lists meetings as a file tree that needs a script session; BPW agendas are not read. Ask the BPW for packets that name new generation",
    "Lansing Board of Water and Light board (Delta Energy Park 110 MW unit)": "lbwl.com posts board packets as separate documents; the Lansing CivicClerk covers the council only. The sweep reads the 2026 IRP report and BWL news",
    "Wayne County, Allegan County and City of Dearborn, Niles and Monroe (city)": "waynecounty.com timed out, allegancounty.org answers 403 to scripts, dearborn.gov and monroemi.gov (IQM2) list files by script",
    "Michigan Strategic Fund and MEDC data center sales tax exemption approvals": "michiganbusiness.org board packets are not scripted; a search of news for each approval names the site",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Related Digital|Oracle|OpenAI|Stargate|Google|Switch|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Microsoft|Meta Platforms|"
                        r"Amazon Data Services|VoltaGrid|Bloom Energy|hyperscale|Prologis|Crusoe|CoreWeave|xAI|"
                        r"Karn|Weadock|Thetford|Handy Township|Milan Township|Belle River|Monroe (Power )?Plant|MEC (North|South)|Development Partners|"
                        r"simple[- ]cycle|combined[- ]cycle|peaker|natural gas (plant|turbine|generat)", re.I)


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


# ------------------------------------------------------------------ eScribe ---

def escribe_body(since, until):
    return {"calendarStartDate": f"{since}T00:00:00-05:00", "calendarEndDate": f"{until}T23:59:59-05:00"}


def parse_escribe(data, host):
    """[{date, title, files: [{label, url, kind}]}] from one GetCalendarMeetings answer (the `d` list), meetings with no file dropped."""
    out = []
    for m in (data or {}).get("d") or []:
        files, seen = [], set()
        for f in m.get("MeetingDocumentLink") or []:
            u = f.get("Url") or ""
            typ = (f.get("Type") or "").lower()
            if not u or "video" in typ or u in seen or (f.get("Format") or "").lower() not in (".pdf", ".docx", ".doc", ""):
                continue
            seen.add(u)
            files.append({"label": f"{m.get('MeetingName', '')} {f.get('Title', '')}".strip(),
                          "kind": "minutes" if "minute" in typ else "packet" if "packet" in typ else "agenda",
                          "url": u if u.startswith("http") else f"https://{host}{u}"})
        if files:
            out.append({"date": (m.get("StartDate") or "")[:10].replace("/", "-"), "title": m.get("MeetingName", ""), "files": files})
    return out


def read_escribe(host, since, until, max_events, http=None):
    """Meetings with files, newest first. One POST per calendar year, since the answer is the whole window."""
    http = http or (lambda body: requests.post(f"https://{host}/MeetingsCalendarView.aspx/GetCalendarMeetings", json=body,
                                               headers={**UA, "Content-Type": "application/json; charset=utf-8"}, timeout=120))
    rows, err = [], ""
    for year in range(int(until[:4]), int(since[:4]) - 1, -1):
        try:
            r = http(escribe_body(max(since, f"{year}-01-01"), min(until, f"{year}-12-31")))
            if r.status_code != 200:
                err = f"calendar call returned {r.status_code}"
                continue
            rows += parse_escribe(r.json(), host)
        except (requests.RequestException, ValueError) as e:
            err = f"calendar call failed: {type(e).__name__}"
    rows.sort(key=lambda x: x["date"], reverse=True)
    rows = [r for r in rows if r["date"] <= until]
    return rows[:max_events], err


# ------------------------------------------------------------------ Legistar ---

def legistar_url(client, skip, since, until):
    flt = quote(f"EventDate ge datetime'{since}' and EventDate le datetime'{until}'", safe="")
    return f"https://webapi.legistar.com/v1/{client}/events?$filter={flt}&$orderby={quote('EventDate desc')}&$top=100&$skip={skip}"


def parse_legistar(data):
    """[{date, title, files}] from one events answer (a JSON list)."""
    out = []
    for e in data if isinstance(data, list) else []:
        files = []
        for key, kind in (("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")):
            if e.get(key):
                files.append({"label": f"{e.get('EventBodyName', '')} {kind}".strip(), "kind": kind, "url": e[key]})
        if files:
            out.append({"date": (e.get("EventDate") or "")[:10], "title": e.get("EventBodyName", ""), "files": files})
    return out


def read_legistar(client, since, until, max_events, http=None):
    http = http or (lambda u: requests.get(u, headers={**UA, "Accept": "application/json"}, timeout=90))
    rows, skip, err = [], 0, ""
    while len(rows) < max_events:
        try:
            r = http(legistar_url(client, skip, since, until))
            if r.status_code != 200 or not r.text.lstrip().startswith("["):
                err = f"events call returned {r.status_code} (not JSON)"
                break
            data = r.json()
        except (requests.RequestException, ValueError) as e:
            err = f"events call failed: {type(e).__name__}"
            break
        rows += parse_legistar(data)
        if len(data) < 100:
            break
        skip += 100
        time.sleep(0.2)
    return rows[:max_events], err


# ------------------------------------------------------------------ records ---

def meeting_records(key, rows, cache, pats, max_files):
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
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Michigan", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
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
        recs, read = meeting_records(key, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "civicclerk", "index": f"https://{tenant}.portal.civicclerk.com/",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
    for key, (label, host) in ESCRIBE.items():
        if only and key not in only:
            continue
        rows, err = read_escribe(host, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = meeting_records(key, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "escribe", "index": f"https://{host}/",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
    for key, (label, client) in LEGISTAR.items():
        if only and key not in only:
            continue
        rows, err = read_legistar(client, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = meeting_records(key, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "legistar", "index": f"https://{client}.legistar.com/Calendar.aspx",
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
    lib.write_local_outputs(hv, "Michigan", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
