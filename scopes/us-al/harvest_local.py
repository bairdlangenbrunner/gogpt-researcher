"""
Harvest Alabama county and city meeting records before a research sweep (scope us-al).

Alabama has no state siting board for a plant of any size and no county zoning in most counties, so a data center campus with on-site
generation or a new gas plant first shows in a city council, planning commission, county commission or industrial development board
agenda, an annexation or rezoning, a tax abatement or an incentive agreement, and later in an air permit (ADEM, Jefferson County or the
City of Huntsville). What was found on 2026-12-10, no login (the attempts are in scopes/us-al/access_attempts.jsonl):

  CivicClerk (Mobile city, Decatur, Tuscaloosa, Opelika, Vestavia Hills, Madison city): the portal is a JavaScript app, but its own data call is
  open JSON, https://<tenant>.api.civicclerk.com/v1/Events with an OData filter on startDateTime (15 events a call, $skip pages). Each event
  carries publishedFiles (agenda, agenda packet, minutes), each a fileId; the file is at
  https://<tenant>.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=<id>,plainText=false). The reader is Georgia's
  (scopes/us-ga/harvest_local.py, imported by path, never edited).
  Index pages (CivicPlus Agenda Center, WordPress and Revize document lists, plain PDF folders): fetched through the fetch ladder, then up to
  six sub-lists, and every link that looks like an agenda, packet, minutes or resolution dated 2024 or later is kept (al_lib.crawl_index):
  Shelby (109 links), Calhoun (186), Autauga (59), Mobile County (435, agenda PDFs by meeting date), Florence (76).

Steps:
  1. Read every body's meeting list (CivicClerk JSON or index page).
  2. Download each file, extract text with pdftotext, search it for every GEM plant, lead and power or data center term, keep the matching
     sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-al/harvest/local_records.md and .json in the shared shape build_state_brief.py reads, and list every body no script
     could read with what a person asks the clerk for.

Offline: `python scopes/us-al/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-al/work/local/, with no network.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import al_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

_ga = load_scope_module("us-ga", "harvest_local", alias="ga_harvest_local_loaded_for_us_al")  # the CivicClerk reader and record builder

SCOPE = "us-al"
STATE = "Alabama"

# key: (label, tenant). Tenants that answered an Events call on 2026-12-10.
CIVICCLERK = {
    "mobile-city": ("City of Mobile City Council and planning bodies (Barry area, Theodore cogeneration, Hog Bayou, Longleaf Energy Hub)", "mobileal"),
    "decatur": ("City of Decatur council and planning commission (Decatur Energy Center, Morgan Energy Center)", "decatural"),
    "tuscaloosa": ("City of Tuscaloosa council and planning commission (data center leads)", "tuscaloosaal"),
    "opelika": ("City of Opelika council and planning commission (Lee County: H Allen Franklin, Walton Discover)", "opelikaal"),
    "vestavia-hills": ("City of Vestavia Hills council (Jefferson County)", "vestaviahillsal"),
    "madison-city": ("City of Madison council and planning commission (Madison and Limestone data center leads)", "madisonal"),
}
# key: (label, [index pages]). Addresses that listed 2025 and 2026 meeting files on 2026-12-10.
INDEX_PAGES = {
    "shelby-county": ("Shelby County Commission (Gaston Steam Plant)", ["https://www.shelbyal.com/AgendaCenter"]),
    "calhoun-county": ("Calhoun County Commission (Calhoun energy center)", ["https://calhouncounty.org/"]),
    "autauga-county": ("Autauga County Commission (Lindsay Hill, Central Alabama, E B Harris)", ["https://www.autaugaco.org/Default.asp"]),
    "mobile-county": ("Mobile County Commission, agendas by meeting date (Barry, Theodore, Hog Bayou, Longleaf)", ["https://www.mobilecountyal.gov/"]),
    "florence": ("City of Florence council (Colbert and Lauderdale area, TVA)", ["https://florenceal.org/"]),
    "colbert-county": ("Colbert County Commission (Colbert Fossil Plant, TVA turbines)", ["https://www.colbertcounty.org/"]),
    "huntsville-council": ("City of Huntsville City Council agendas archive (Meta, DC Blox and other data center leads)",
                           ["https://www.huntsvilleal.gov/government/city-council/agendas-archives/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-10, with what was tried and what a person asks for. The sweep name-searches
# them by hand for the plants and leads in their county only.
NOT_SCRIPTED = {
    "Madison County Commission (Meta Huntsville, Redstone and Limestone line data center leads)":
        "madisoncountyal.gov loads through the fetch ladder (plain curl is blocked) but the page lists no agenda files; the sweep reads the county commission's minutes by search and the clerk is the fallback",
    "Jefferson County Commission and the Bessemer city council (Miller Steam Plant, Bessemer data center lead)":
        "jccal.org and bessemeral.org load through the ladder; their agenda lists are built by script or sit on a document host; Bessemer posts notices as PDFs on a Webflow content host. A data center lead at Bessemer is the one to settle by hand",
    "Montgomery city council and Montgomery County Commission":
        "montgomeryal.gov loads through the ladder with no agenda list in the static page; ask the clerk for agendas naming data centers or generators",
    "Washington County, Covington County, Lee County, Tallapoosa County, Greene County and Limestone County commissions (Lowman, McIntosh, McWilliams, Franklin, Hillabee, Greene County, Limestone leads)":
        "no website a script could open was found at the guessed county addresses (connection errors); find the real county address by web search at run time, or ask the probate judge's office or commission clerk for agendas and minutes that name a plant, generator or data center",
    "Jackson County Commission and Bridgeport, Stevenson and Scottsboro (Widows Creek, Google Bridgeport)":
        "jacksoncountyal.com answers a hijacked page, not the county; the real county and city addresses were not found; ask the clerks",
    "City of Huntsville Planning Commission and Board of Zoning Adjustment": "huntsvilleal.gov posts agendas by script; the sweep searches the planning commission page by name for Meta, DC Blox and generator terms",
    "Industrial development boards and the Alabama Department of Commerce (incentive and abatement announcements)":
        "county industrial development boards post resolutions as PDFs or not at all; the Alabama Department of Commerce news page is read by the sweep by search",
}
LEAD_TERMS = re.compile(r"data ?cent(er|re)s?[^.]{0,60}(generat|turbine|engine)|backup generat|on-?site generation|behind-the-meter|"
                        r"Stack Infrastructure|Vantage Data|Aligned Data|QTS|CyrusOne|EdgeConneX|Compass Datacenters|Meta Platforms|Facebook|"
                        r"Amazon Data Services|VoltaGrid|Bloom Energy|hyperscale|Prologis|DC Blox|Google|Project Marvel|Logistic Land|"
                        r"Crusoe|CoreWeave|xAI|OpenAI|Stargate|Tenaska|Longleaf|Lindsay Hill|Barry|Gaston|Lowman|PowerSouth|McWilliams|Widows Creek", re.I)


def log(msg):
    print(msg, flush=True)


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
    plants = [p for p in lib.load_all_plants() if not re.search(r"IRP power station", p["name"])]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Alabama", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, stamp)
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
    for key, (label, tenant) in CIVICCLERK.items():
        if only and key not in only:
            continue
        rows, err = _ga.read_civicclerk(tenant, args.since, stamp, args.max_files)
        if err:
            failed.append(f"{label}: {err}")
        recs, read = _ga.civicclerk_records(key, tenant, rows, cache, pats, args.max_files)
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
    lib.write_local_outputs(hv, "Alabama", bodies, records, plants, args.since, failed, NOT_SCRIPTED, stamp)
    log("done")


if __name__ == "__main__":
    main()
