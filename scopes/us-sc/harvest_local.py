"""
Harvest South Carolina county and city meeting records before a research sweep (scope us-sc).

South Carolina's Public Service Commission certifies a utility's plants (Utility Facility Siting Act), but a data center campus with on-site
generation, a merchant plant or a county-negotiated fee-in-lieu-of-tax deal first shows in a county council, planning commission, zoning appeals
or development board agenda, and then in an air permit. What was found on 2026-12-10, no login (attempts are in scopes/us-sc/access_attempts.jsonl):

  CivicClerk (Beaufort, Georgetown, Jasper, Pickens, York, Lancaster and McCormick counties, the cities of Columbia, Florence and Spartanburg): the
  portal is a JavaScript app, but its own data call is open JSON, https://<tenant>.api.civicclerk.com/v1/Events with an OData filter on
  startDateTime (15 events a call, $skip pages). Each event carries publishedFiles (agenda, agenda packet, minutes), each a fileId; the file is at
  https://<tenant>.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=<id>,plainText=false). Ask for events up to today: the default order
  puts scheduled meetings ahead first, and those hold no files.
  Index pages (CivicPlus AgendaCenter, Berkeley County's agendas.berkeleycountysc.gov list, Colleton, Cherokee, Darlington and plain PDF lists):
  the page is fetched through the fetch ladder (Berkeley, Aiken, Orangeburg and Spartanburg counties answer a Cloudflare challenge to plain curl and
  open through the Chrome clearance step), then up to six sub-lists it links to, and every link that looks like an agenda, packet, minutes or
  resolution file dated 2024 or later is kept (sc_lib.crawl_index).

Steps:
  1. Read every body's meeting list (CivicClerk JSON or index page).
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or data
     center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-sc/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body, date,
     kind, title, url, named, leads and sentences, by_plant), and list every body no script could read with what a person asks the clerk for.

Offline: `python scopes/us-sc/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-sc/work/local/, with no network.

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
import sc_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-sc"
STATE = "South Carolina"
UA = {"User-Agent": lib.UA}

# key: (label, tenant). Tenants that returned events with files on 2026-12-10.
CIVICCLERK = {
    "beaufort-county": ("Beaufort County Council and committees", "beaufortcosc"),
    "georgetown-county": ("Georgetown County Council (Winyah Generating Station)", "georgetowncosc"),
    "jasper-county": ("Jasper County Council (Jasper power station, Hardeeville)", "jaspercosc"),
    "pickens-county": ("Pickens County Council (W S Lee area)", "pickenscosc"),
    "york-county": ("York County Council (data center leads, Catawba)", "yorkcosc"),
    "lancaster-county": ("Lancaster County boards and councils", "lancastercosc"),
    "columbia-city": ("City of Columbia council and committees", "columbiasc"),
    "florence-city": ("City of Florence boards and council", "florencesc"),
    "spartanburg-city": ("City of Spartanburg and boards (Valara)", "spartanburgsc"),
}
# key: (label, [index pages]). Addresses read or linked on 2026-12-10; Berkeley, Aiken, Orangeburg and Spartanburg counties need the Chrome step.
INDEX_PAGES = {
    "berkeley-county": ("Berkeley County Council and planning (Bushy Park, Canadys corridor, Cross, data center campuses)", ["https://agendas.berkeleycountysc.gov/meeting_list.php"]),
    "colleton-county": ("Colleton County Council (Canadys power station, Colleton County hearing)", ["https://colletoncounty.org/county-council/agendas-minutes"]),
    "cherokee-county": ("Cherokee County Council (Broad River, Mill Creek, Cherokee cogeneration)", ["https://cherokeecountysc.gov/county-council-administration/meeting-agendas-approved-minutes/"]),
    "darlington-county": ("Darlington County Council (Darlington County power station)", ["https://www.darcosc.com/government/county_council/agendas_minutes_videos/index.php"]),
    "spartanburg-county": ("Spartanburg County Council (Valara)", ["https://www.spartanburgcounty.gov/AgendaCenter"]),
    "aiken-county": ("Aiken County Council and planning (Urquhart, data center campuses)", ["https://www.aikencountysc.gov/AgendaCenter"]),
    "orangeburg-county": ("Orangeburg County Council (Cope Station)", ["https://www.orangeburgcounty.org/AgendaCenter"]),
    "greenville-county": ("Greenville County Council", ["http://www.greenvillecounty.org/apps/DirectoryListings/countycouncilagendas/"]),
    "richland-county": ("Richland County Council (Columbia energy center area, McMeekin)", ["https://www.richlandcountysc.gov/Government/Elected-Offices/County-Council"]),
    "dorchester-county": ("Dorchester County Council", ["https://www.dorchestercountysc.gov/our-county/public-meetings-2686"]),
    "anderson-county": ("Anderson County Council and Planning Commission (Anderson natural gas plant, Rainey, Lee)", ["https://www.andersoncountysc.org/work-live/about/about-anderson-county/county-council/", "https://www.andersoncountysc.org/departments-a-z/planning-commission/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried and what a person asks for. The sweep name-searches
# them by hand for the plants and leads in their county only.
NOT_SCRIPTED = {
    "Lexington County Council (McMeekin Station, data center leads)":
        "lexingtoncountysc.gov does not answer and www.lex-co.com returns 404 for its agenda paths; the county uses lex-co.com. The sweep searches the county's site by hand and asks the clerk for agendas that name a data center or generator",
    "Kershaw County Council (Project Ballast, Bethune Energy)": "kershaw.sc.gov answers 200 but its council pages list no dated files; ask the clerk for 2025 and 2026 agendas and minutes naming Project Ballast or Bethune Energy",
    "Fairfield and Calhoun counties (Parr, Columbia energy center)": "fairfieldsc.com lists news items only and calhouncounty.sc.gov does not answer; ask the clerks",
    "Charleston County and the Charleston, Goose Creek and Moncks Corner councils (Bushy Park, Hagood, data centers)":
        "the agenda pages build file lists by script; the sweep reads them by name search and the permit system is eplweb.charlestoncounty.gov/energov_prod/selfservice",
    "Santee Cooper board of directors": "https://www.santeecooper.com/about/leadership/board-meetings/ lists the schedule, agendas and minutes; the sweep reads it by hand (it is a state agency, so its board packets name the Canadys, Winyah and Cross plans)",
    "Economic development: SC Department of Commerce, county development boards and fee-in-lieu agreements": "no single announcement list was found; county council ordinances name the project codes. The sweep searches Berkeley, Colleton, Lexington, Aiken and Anderson ordinances for data center project names",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Stack Infrastructure|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Compass Datacenters|Meta Platforms|Amazon Data Services|"
                        r"VoltaGrid|Bloom Energy|hyperscale|Crusoe|CoreWeave|xAI|OpenAI|Stargate|Project Ballast|Canadys|Winyah|Anderson County combined|"
                        r"Santee Cooper|Dominion Energy South Carolina|Central Electric|Valara|fee[- ]in[- ]lieu", re.I)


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
    plants = [p for p in lib.load_plants(STATE) if not re.search(r"IRP power station", p["name"])]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "South Carolina", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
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
    lib.write_local_outputs(hv, "South Carolina", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
