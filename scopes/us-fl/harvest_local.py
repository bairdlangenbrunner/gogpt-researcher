"""
Harvest Florida county and city meeting records before a research sweep (scope us-fl).

Florida's Power Plant Siting Act covers plants of 75 MW and up (the Siting Coordination Office and the Public Service Commission, read by harvest_psc.py).
Everything else, a data center campus with on-site generation, a 50 to 74 MW plant, a backup engine fleet, first shows in a county commission, planning
commission, zoning board, city council or development authority agenda (a rezoning, a special exception, a development agreement, a tax abatement), and then
in a Department of Environmental Protection air permit. What was found on 2026-12-10, no login (the attempts are in scopes/us-fl/access_attempts.jsonl):

  Legistar (Jacksonville City Council, Miami-Dade, Broward, Polk, Alachua, Palm Beach, Fort Lauderdale and Martin counties): an open JSON API,
  https://webapi.legistar.com/v1/<client>/events?$filter=EventDate ge datetime'<date>'&$orderby=EventDate desc, needs a browser User-Agent (the default
  client string gets 403). Each event carries EventAgendaFile and EventMinutesFile (PDF addresses).
  CivicClerk (Seminole, Lake and Okeechobee counties): https://<tenant>.api.civicclerk.com/v1/Events with an OData filter, files by fileId.
  Index pages (CivicPlus AgendaCenter, Granicus, plain PDF lists): fetched through the fetch ladder, then up to six sub-lists they link to; every link that
  looks like an agenda, packet, minutes or resolution file dated 2024 or later is kept (fl_lib.crawl_index).

Steps:
  1. Read every body's meeting list.
  2. Download each file, extract text with pdftotext, search it for every GEM plant, lead and power or data center term, keep the matching sentences with the
     file address. The cap is --max-files per body, newest first.
  3. Write batches/us-fl/harvest/local_records.md and .json in the shared shape build_state_brief.py reads, and list every body no script could read.

Offline: `python scopes/us-fl/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under scopes/us-fl/work/local/.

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
import fl_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-fl"
STATE = "Florida"
UA = {"User-Agent": lib.UA}

# key: (label, legistar client). Clients that answered the bodies call on 2026-12-10.
LEGISTAR = {
    "jacksonville-council": ("Jacksonville City Council and committees (JEA: Northside, Kennedy, Brandy Branch, Greenland, Power Island)", "jaxcityc"),
    "miamidade-bcc": ("Miami-Dade County Commission (Turkey Point)", "miamidade"),
    "broward-bcc": ("Broward County Commission (Lauderdale, Port Everglades)", "broward"),
    "polk-bocc": ("Polk County Commission (Bartow, Hines, Polk, Osprey, Tiger Bay, Mulberry, McIntosh)", "polkcountyfl"),
    "alachua-bocc": ("Alachua County Commission (Deerhaven, Kelly, University of Florida)", "alachua"),
    "palmbeach-bcc": ("Palm Beach County Commission (Riviera, West County)", "pbc"),
    "fortlauderdale-council": ("City of Fort Lauderdale Commission", "fortlauderdale"),
    "martin-bocc": ("Martin County Commission (Martin Point, Indiantown)", "martin"),
}
CIVICCLERK = {
    "seminole-bocc": ("Seminole County Commission (Sanford is a Volusia plant; Seminole County data center leads)", "seminolefl"),
    "lake-bocc": ("Lake County Commission (data center leads)", "lakecountyfl"),
    "okeechobee-bocc": ("Okeechobee County Commission (Okeechobee Clean Energy Center)", "okeechobeefl"),
}
# key: (label, [index pages]). The first group answered 200 with agenda links on 2026-12-10; the rest are best guesses the ladder tries.
INDEX_PAGES = {
    "desoto-bocc": ("DeSoto County Commission (DCIP data center on the former Arcadia plant site)", ["https://www.desotobocc.com/AgendaCenter"]),
    "santarosa-bocc": ("Santa Rosa County Commission (Santa Rosa energy center)", ["https://www.santarosa.fl.gov/AgendaCenter"]),
    "sumter-bocc": ("Sumter County Commission (data center leads)", ["https://www.sumtercountyfl.gov/AgendaCenter"]),
    "pinellas-bcc": ("Pinellas County Commission (Bayboro, P L Bartow)", ["https://pinellas.granicus.com/ViewPublisher.php?view_id=2"]),
    "manatee-bocc": ("Manatee County Commission (Manatee power station)", ["https://www.mymanatee.org/"]),
    "tampa-council": ("City of Tampa Council and Clerk (South Tampa Resilience, Bayside)", ["https://www.tampa.gov/city-clerk"]),
    "citrus-bocc": ("Citrus County Commission (Crystal River, Duke Energy)", ["https://www.citrusbocc.com/"]),
    "hernando-bocc": ("Hernando County Commission (data center leads)", ["https://www.hernandocounty.us/"]),
    "okaloosa-bocc": ("Okaloosa County Commission", ["https://www.myokaloosa.com/"]),
    "hardee-bocc": ("Hardee County Commission (Hardee, Midulla, Vandolah)", ["https://www.hardeecounty.net/"]),
    "highlands-bocc": ("Highlands County Commission (Duke Avon Park to Vandolah line, data center leads)", ["https://www.highlandsfl.gov/"]),
    "baycounty-bocc": ("Bay County Commission (Lansing Smith)", ["https://www.baycountyfl.gov/"]),
    "pasco-bocc": ("Pasco County Commission (Anclote, Shady Hills)", ["https://www.pascocountyfl.net/AgendaCenter"]),
    "marion-bocc": ("Marion County Commission", ["https://www.marioncountyfl.org/AgendaCenter"]),
    "charlotte-bocc": ("Charlotte County Commission", ["https://www.charlottecountyfl.gov/AgendaCenter"]),
    "hillsborough-bocc": ("Hillsborough County Commission and Planning Commission (Big Bend, Bayside, Polk-adjacent)", ["https://www.hillsboroughcounty.org/en/government/board-of-county-commissioners/meetings"]),
    "leon-bcc": ("Leon County Commission (Hopkins)", ["https://cms.leoncountyfl.gov/Home/Government/Board-of-County-Commissioners"]),
    "lee-bocc": ("Lee County Commission (Fort Myers)", ["https://www.leegov.com/bocc/Pages/Agendas.aspx"]),
    "collier-bcc": ("Collier County Commission", ["https://www.colliercountyfl.gov/government/board-of-county-commissioners/agendas"]),
    "brevard-bocc": ("Brevard County Commission (Cape Canaveral, Indian River, Oleander)", ["https://www.brevardfl.gov/BoardOfCountyCommissioners"]),
    "volusia-council": ("Volusia County Council (DeBary, Sanford)", ["https://www.volusia.gov/county-council/"]),
    "osceola-bcc": ("Osceola County Commission (Cane Island, Intercession City, Osceola)", ["https://www.osceola.org/agencies-departments/board-of-county-commissioners/"]),
    "orange-bcc": ("Orange County Commission (Stanton, Sand Lake, Central Energy Plant)", ["https://www.ocfl.net/AgendaCenter"]),
    "jea-board": ("JEA Board (Power Island, Northside)", ["https://www.jea.com/About/Public_Meetings/"]),
    "fmpa-board": ("Florida Municipal Power Agency Executive Committee and Board", ["https://www.fmpa.com/about-fmpa/board-meetings/"]),
    "putnam-bocc": ("Putnam County Commission (Seminole Generating Station)", ["https://www.putnam-fl.gov/"]),
    "escambia-bcc": ("Escambia County Commission (Gulf Clean Energy Center, Pensacola)", ["https://www.myescambia.com/"]),
    "stlucie-bcc": ("St. Lucie County Commission (Treasure Coast)", ["https://www.stlucieco.gov/"]),
    "suwannee-bocc": ("Suwannee County Commission (Suwannee River)", ["https://www.suwanneeco.org/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what a person asks for.
NOT_SCRIPTED = {
    "Orange County, Osceola, Brevard, Volusia, Hillsborough, Lee, Collier, Leon and Marion county commissions":
        "their index pages answer a 403 or 404 to curl, or build the file list by script; the fetch ladder is tried at harvest time, and the sweep name-searches the county's own agenda site for the plants and leads in that county",
    "Lakeland, Gainesville, Tallahassee, Kissimmee, Orlando and Reedy Creek (Central Florida Tourism Oversight District) governing boards":
        "city commission and utility board agendas, read by name search; ask the clerk for any agenda that names a generator, turbine, engine or data center load",
    "Development authorities (county economic development councils, DeSoto, Hardee, Highlands, Polk, Lake, Sumter)":
        "no common platform; the sweep searches each lead's county for rezonings, special exceptions, development agreements and tax abatements",
    "Local air programs: Miami-Dade, Broward, Hillsborough EPC, Pinellas, Duval (Jacksonville Environmental Quality Division) and Orange":
        "each keeps its own permit records for minor sources; the sweep searches them by plant name for backup engine fleets and small plants that the DEP search does not hold",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Stack Infrastructure|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Compass Datacenters|Meta Platforms|"
                        r"Amazon Data Services|Bloom Energy|hyperscale|Prologis|DCIP|DeSoto|Crusoe|CoreWeave|xAI|OpenAI|Stargate|"
                        r"Power Island|Big Bend|Martin County|Okeechobee|Vandolah|Seminole Electric|combined cycle|peaker", re.I)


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



# ------------------------------------------------------------------ Legistar ---

LEG_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def legistar_url(client, since, until, top=200):
    flt = quote(f"EventDate ge datetime'{since}' and EventDate le datetime'{until}'", safe="")
    return f"https://webapi.legistar.com/v1/{client}/events?$filter={flt}&$orderby={quote('EventDate desc')}&$top={top}"


def parse_legistar(data):
    """[{date, title, files: [{label, url, kind}]}] from one events response (events with no agenda or minutes file are dropped)."""
    out = []
    for e in data or []:
        files = []
        for key, kind in (("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")):
            if e.get(key):
                files.append({"label": f"{e.get('EventBodyName', '')} {kind}".strip(), "kind": kind, "url": e[key]})
        if files:
            out.append({"date": (e.get("EventDate") or "")[:10], "title": f"{e.get('EventBodyName', '')}", "files": files})
    return out


def read_legistar(client, since, until, max_events, http=None):
    http = http or (lambda u: requests.get(u, headers=LEG_UA, timeout=90))
    try:
        r = http(legistar_url(client, since, until, top=max(max_events * 2, 50)))
        if r.status_code != 200:
            return [], f"events call returned {r.status_code}"
        return parse_legistar(r.json())[:max_events], ""
    except (requests.RequestException, ValueError) as e:
        return [], f"events call failed: {type(e).__name__}"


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


def legistar_records(key, rows, cache, pats, max_files):
    recs, read = [], 0
    for ev in rows:
        for f in ev["files"]:
            if read >= max_files:
                return recs, read
            text, state = lib.read_file(get, log_download, f["url"], cache)
            if text.strip():
                read += 1
                rec = lib.make_record(key, ev["date"], f"{ev['title']} {f['kind']}"[:200], f["url"], text, state, pats, LEAD_TERMS)
                rec["kind"] = f["kind"]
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
    plants = [p for p in lib.load_plants(STATE) if not re.search(r"IRP power station", p["name"], re.I)]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Florida", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, stamp)
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    for key, (label, client) in LEGISTAR.items():
        if only and key not in only:
            continue
        rows, err = read_legistar(client, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = legistar_records(key, rows, cache, pats, args.max_files)
        records += recs
        bodies.append({"id": key, "name": label, "county": "", "reader": "legistar", "index": f"https://{client}.legistar.com/Calendar.aspx",
                       "listed": sum(len(r["files"]) for r in rows), "read": read,
                       "state": f"{len(rows)} meetings with files since {args.since}, {read} files read"})
        log(f"{key}: {len(rows)} meetings, {read} files read")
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
    lib.write_local_outputs(hv, "Florida", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
