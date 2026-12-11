"""
Harvest Delaware city and county meeting records before a research sweep (scope us-de).

Delaware has no state siting board for a gas plant, and DNREC permits only the air emissions. A data center, a campus fleet of
generators or a plant first shows in a county council, levy court, planning commission or city council agenda. Starwood's
Project Washington data center campus in Delaware City (252 three-megawatt generators in its first phase, a Coastal Zone Act ruling
in 2026) and the New Castle County data center rules are the live examples. What was found on 2026-12-09, with no login:

  Index pages (Dover city meetings and archive, Delaware City minutes and agendas and planning commission, Kent County Levy Court
  and Regional Planning Commission agendas, Sussex County meeting calendar, Smyrna mayor and council, Millsboro town council, New
  Castle County): the page is fetched through the fetch ladder, then up to six sub-lists it links to (agendas, minutes, packets,
  archive, meeting detail), and every link that looks like an agenda, packet, minutes or resolution file dated 2024 or later is kept.
  newcastlede.gov and kentcountyde.gov answer a Cloudflare challenge to plain curl; the ladder clears them or the body is listed below.

Steps:
  1. Read every body's index and keep the agenda, packet, minutes and resolution files.
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-de/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body,
     date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read.

Offline: `python scopes/us-de/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-de/work/local/, with no network.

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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-de"
STATE = "Delaware"

# key: (label, [index pages]). Pages read on 2026-12-09.
INDEX_PAGES = {
    "dover": ("Dover city council and boards (Garrison, Energy Center Dover, McKee Run)", [
        "https://www.cityofdover.com/commissions-and-boards-minutes", "https://www.cityofdover.com/archived-meeting-information",
        "https://www.cityofdover.com/meetings"]),
    "delaware-city": ("Delaware City mayor and council and planning commission (Delaware City refinery power plant, Starwood data center)", [
        "https://www.delawarecity.org/minutes-and-agendas", "https://www.delawarecity.org/planning-commission"]),
    "kent-county": ("Kent County Levy Court and Regional Planning Commission", [
        "https://www.kentcountyde.gov/My-Government/Meeting-Agendas", "https://www.kentcountyde.gov/Minutes-and-agenda/Levy-Court-Boards-Commission-Meetings"]),
    "sussex-county": ("Sussex County council, planning and zoning and board of adjustment (Indian River)", ["https://sussexcountyde.gov/meeting-calendar"]),
    "smyrna": ("Smyrna mayor and council (Warren F. Sam Beasley station)", ["https://www.smyrna.delaware.gov/250/Mayor-Council"]),
    "millsboro": ("Millsboro town council (Indian River power plant site)", ["https://www.millsboro.org/government/town_council.php"]),
    "new-castle-county": ("New Castle County council and planning board (Edge Moor, Hay Road, Delaware City, data center rules)", [
        "https://www.newcastlede.gov/AgendaCenter", "https://www.newcastlede.gov/"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-09, with what was tried. The sweep name-searches them by hand for
# the plants and leads in their town only.
NOT_SCRIPTED = {
    "Wilmington city council and planning commission (Edge Moor, Hay Road are in New Castle County outside the city; JPMorgan and bank generator permits)":
        "cityofwilmington.com loads but no agenda archive link was found on its home page; not probed further in the time allowed",
    "Delaware Coastal Zone Industrial Control Board (Starwood appeal)": "its decisions are on documents.dnrec.delaware.gov and listed by DNREC CCE notices, which harvest_permits.py reads; board hearing agendas are on publicmeetings.delaware.gov, a script-rendered calendar not scripted",
    "Delaware public meeting calendar (publicmeetings.delaware.gov)": "single page app; not scripted",
}
LEAD_TERMS = re.compile(r"Starwood|Project Washington|Delaware City data|DaSTOR|Indian River|Bloom Energy|fuel cell|Blue Hen|PBF|"
                        r"NRG|Calpine|Garrison|hyperscale|data cent(er|re) (campus|rules|ordinance)|Brightfields", re.I)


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
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = lib.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = lib.write_local_outputs(hv, "Delaware", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
                                           NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []
    year = int(args.since[:4])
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
        log(f"{key}: {len(links)} file links")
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
    log(f"bodies read: {[b['id'] for b in bodies]}")
    lib.write_local_outputs(hv, "Delaware", bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


# Hand-checked name patterns (the docket harvester keeps the same list).
PLANT_EXTRA = {
    "L100000402448": [r"delaware city (refining|plant)"],
    "L100000103818": [r"edge ?moor"],
    "L100000402436": [r"energy center dover|ec dover"],
    "L100000401964": [r"garrison energy|garrison dover"],
    "L100000401768": [r"hay road"],
    "L100000401541": [r"mckee run"],
    "L100000401844": [r"beasley|delaware municipal electric|demec"],
}


if __name__ == "__main__":
    main()
