"""
Harvest New Jersey municipal meeting records before a research sweep (scope us-nj).

New Jersey has no state siting board for a plant of any size. A new engine fleet or gas plant first shows in a township or
city planning board, zoning board or council agenda, and then in an air permit. The DataOne data center in Vineland (32
gas engines, then Bloom fuel cells) and the Monroe Township data center are the live examples. What was found on 2026-12-09, with
no login:

  Index pages (Vineland city council, planning board and zoning board; Monroe Township council agendas, minutes, resolutions
  and planning board; Millville's CivicPlus Agenda Center; Camden council agendas and minutes; Lakewood agendas; Bayonne's
  meeting list; Sayreville's Municode meeting list with its meeting detail pages): the page is fetched through the fetch
  ladder, then up to six sub-lists it links to (agendas, minutes, packets, archive, meeting detail), and every link that looks like an
  agenda, packet, minutes or resolution file dated 2024 or later is kept.

Steps:
  1. Read every body's index and keep the agenda, packet, minutes and resolution files.
  2. Download each file (PDF or Word, or the page itself), extract text with pdftotext, search it for every GEM plant, lead and power or
     data center term, keep the matching sentences with the file address. The cap is --max-files per body, newest first.
  3. Write batches/us-nj/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with body,
     date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read.

Offline: `python scopes/us-nj/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-nj/work/local/, with no network.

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
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, get, log_download  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-nj"
STATE = "New Jersey"

# key: (label, [index pages]). Pages read on 2026-12-09.
INDEX_PAGES = {
    "vineland-council": ("Vineland city council (DataOne data center, Clayville, Howard Down, Sherman Avenue)", ["https://www.vinelandcity.org/city-council/"]),
    "vineland-planning": ("Vineland planning board", ["https://www.vinelandcity.org/planning-board/"]),
    "vineland-zoning": ("Vineland zoning board", ["https://www.vinelandcity.org/zoning-board/"]),
    "monroe-council": ("Monroe Township council (data center ordinances)", [
        "https://monroetownshipnj.org/township-council/regular-council-meeting-agendas/",
        "https://monroetownshipnj.org/township-council/regular-council-meetings/",
        "https://monroetownshipnj.org/township-council/resolutions/", "https://monroetownshipnj.org/township-council/ordinances/"]),
    "monroe-planning": ("Monroe Township planning board and zoning board", [
        "https://monroetownshipnj.org/5boards-and-commissions/planning-board/planning-board-2/",
        "https://monroetownshipnj.org/3-2/zoning-board-of-adjustment/"]),
    "millville": ("Millville commission and planning board (Cumberland Energy Center)", ["https://www.millvillenj.gov/agendacenter"]),
    "sayreville": ("Sayreville council, zoning board and planning board (Red Oak, Sayreville plants, Middlesex Energy Center)",
                   ["https://www.sayreville.com/cn/Meetings/?tpid=8645"]),
    "camden": ("Camden city council (Camden Plant Holdings)", ["https://www.camdennj.gov/council-agendas", "https://www.camdennj.gov/council-minutes"]),
    "lakewood": ("Lakewood Township agendas and minutes (NAEA Lakewood, Ocean Peaking)", ["https://www.lakewoodnj.gov/agendas"]),
    "bayonne": ("Bayonne city council and planning board (Bayonne Energy Center)", ["https://www.bayonnenj.org/meetings"]),
}
# Bodies with a GEM plant or a lead that no script read on 2026-12-09, with what was tried. The sweep name-searches them by hand for
# the plants and leads in their town only.
NOT_SCRIPTED = {
    "Woodbridge Township council and planning board (PSEG Sewaren, Woodbridge Energy Center, Keasbey)":
        "woodbridgenj.org has no meeting list link on its home page; the three routes (fetch ladder, curl_cffi, home page link search) found no agenda archive",
    "Kearny town council (PSEG Kearny)": "kearnynj.gov does not resolve; kearnynj.org was not tried; the sweep searches the town's agendas by hand",
    "Linden city council and planning board (PSEG Linden, Linden cogeneration)": "cityoflinden.org does not resolve; lindennj.gov was not tried",
    "Newark city council and planning board (Newark energy center, Newark Bay cogeneration, Essex)": "newarknj.gov timed out on three tries",
    "West Deptford, Westville, Pennsville, Burlington and Elmwood Park (Eagle Point, West Deptford Energy, Deepwater, PSEG Burlington, Elmwood Park)":
        "no agenda archive link found on the home pages tried (pennsville.com, woodbridgenj.org); the other town sites were not probed in the time allowed",
    "Pinelands Commission (Vineland, Millville and Pinelands towns)": "nj.gov/pinelands loads, but its meeting list was not scripted; the sweep searches commission agendas for DataOne and Vineland",
    "Gloucester County planning board (Monroe Township)": "not probed",
}
LEAD_TERMS = re.compile(r"DataOne|Data One|Vineland data|Nebius|Bloom Energy|fuel cell|Kenilworth|Forked River|Gibbstown|Delaware River Partners|"
                        r"Logan Generating|Chambers Cogeneration|B\.? ?L\.? England|Mercer Generating|Hudson Generating|PurGen|"
                        r"Microsoft|CoreWeave|hyperscale|Sayreville data|Red Oak|Pinelands", re.I)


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
        by_plant = lib.write_local_outputs(hv, "New Jersey", bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [],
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
    lib.write_local_outputs(hv, "New Jersey", bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


# Same hand-checked patterns as the docket harvester (kept in one place there; copied here so this file loads on its own).
PLANT_EXTRA = {
    "L100000402215": [r"\bkearny\b"],
    "L100000402216": [r"\blinden gener"],
    "L100000402481": [r"linden cogen", r"cogen tech"],
    "L100000402217": [r"\bsewaren\b"],
    "L100000401743": [r"bayonne energy"],
    "L100000402212": [r"bergen gener"],
    "L100000402213": [r"burlington gener"],
    "L100000401603": [r"red oak"],
    "L100000402367": [r"west deptford energy"],
    "L100000402387": [r"woodbridge energy"],
    "L100000401585": [r"newark energy cent"],
    "L100000401813": [r"clayville"],
    "L100000401814": [r"howard (m\.? )?down"],
    "L100000401772": [r"sherman av"],
    "L100000401770": [r"cumberland energy"],
}


if __name__ == "__main__":
    main()
