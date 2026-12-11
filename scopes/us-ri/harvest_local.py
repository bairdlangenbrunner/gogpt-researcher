"""
Harvest Rhode Island local planning and meeting records before a research sweep (scope us-ri).

Towns with a GEM plant or a lead post council, planning board and zoning board agendas, packets and minutes. A town agenda names data
center generator fleets and plant changes long before a state permit exists. What was found on 2026-12-10:

  - CivicPlus Agenda Center (the same reader Connecticut, Arkansas and Arizona use): Burrillville (burrillvilleri.gov, Ocean State Power and
    the Clear River Energy Center site, 16 categories) and Woonsocket (woonsocketri.gov, 6 categories) answer /AgendaCenter with category
    lists a script can read. Johnston and Tiverton answer it with no categories (see NOT_SCRIPTED).
  - Providence City Council: a Legistar site (providenceri.legistar.com) whose public web API
    https://webapi.legistar.com/v1/providenceri/events answers without a token. Each event row names its agenda and minutes files.

Steps:
  1. For each body in AGENDA_CENTERS read the category list, then each category's meetings since --since (default 2024-01-01), at most
     --max-files meetings per category; for Providence read the event list from the API.
  2. Download each agenda (and minutes when linked), extract the text, keep the sentences that name a GEM plant, a lead (LEAD_TERMS) or
     power with a size or fuel.
  3. Write batches/us-ri/harvest/local_records.json (bodies, records, by_plant, the shape build_state_brief.py reads) and local_records.md.

Bodies no script could list are in NOT_SCRIPTED with what was tried. Offline: `python scopes/us-ri/harvest_local.py --match-only` rescans
the saved texts, no network. A full run reads about 250 files and takes about 25 minutes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module, scope_work  # noqa: E402
from harvest_lib import REPO  # noqa: E402

R = load_scope_module("us-ri", "ri_lib")
L = R.NE
SCOPE = "us-ri"
STATE = "Rhode Island"

AGENDA_CENTERS = {
    "burrillville": ("Burrillville town council, planning board and zoning board (Providence County: Ocean State Power, Clear River Energy Center site)", "https://www.burrillvilleri.gov", None),
    "woonsocket": ("Woonsocket city council and boards (Providence County)", "https://www.woonsocketri.gov", None),
}
NOT_SCRIPTED = {
    "Johnston (Rhode Island State energy center, Central Landfill) and Tiverton (Tiverton power plant) town councils, planning boards and zoning boards": "/AgendaCenter opens but has no categories, the Document Center and Archive Center open but hold only schedules and policies, and the calendar RSS feed lists meetings with no agenda links; agendas are posted somewhere not identified on 2026-12-10, so a person or the Chrome step name-searches each town for Constellation, Rhode Island State Energy Center, Tiverton Power, data center and generator",
    "Quonset Development Corporation board (North Kingstown: the 208 MW battery application and any data center or gas load)": "quonset.com loads, but board agendas are posted as loose PDF links; name-search by hand for GDQ ESS, data center and generator",
    "Cranston, Pawtucket, East Providence, Lincoln, North Smithfield": "the town sites answer 404 or no connection at /AgendaCenter, so they use another agenda host that was not identified; name-search by hand for Johnston Central Landfill gas, data centers and emergency generators",
    "Providence zoning board and city plan commission": "the Legistar API lists City Council events; the plan commission and zoning board post on providenceri.gov, not scripted",
    "Smithfield town council and planning board (the 2026 data center proposal and moratorium)": "/AgendaCenter answers 403 through every route including a Chrome load; only the planning board materials page opens (coverage.json smithfield-planning-board); read it and the town Meetings page by hand",
    "Block Island (New Shoreham) town council and planning board": "not listed; the Block Island Utility District is covered in coverage.json",
}
LEAD_TERMS = re.compile(r"Clear River|Invenergy|Burrillville.*(?:power|energy)|Ocean State Power|Manchester Street|Rhode Island State Energy|RISEC|Constellation|Tiverton Power|"
                        r"Central Landfill|Resource Recovery|LFG Genco|GDQ|Quonset.*(?:data|power)|data cent|hyperscale|fuel cell|Bloom Energy|Algonquin|compressor station", re.I)


def log(msg):
    print(msg, flush=True)


def plant_patterns(plants):
    ps = load_scope_module("us-ri", "harvest_psc")
    return {pid: [r["rx"]] for pid, r in ps.plant_rules(plants).items()}


def read_providence(since, rows=None):
    """Providence City Council events from the Legistar web API."""
    if rows is None:
        url = f"{R.LEGISTAR}/events?$filter=EventDate ge datetime'{since}'&$orderby=EventDate desc&$top=400"
        r = requests.get(url, headers={"User-Agent": L.UA["User-Agent"]}, timeout=120)
        if r.status_code != 200:
            return None, f"Providence Legistar API not read (status {r.status_code})"
        rows = r.json()
    return R.legistar_events(rows, since), ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=30, help="meetings read per category")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rescan the saved texts and rebuild the files, no network")
    args = ap.parse_args()
    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    pats = plant_patterns(plants)
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = L.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = L.write_local(hv, STATE, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    only = set(args.only.split(",")) if args.only else None
    bodies, records, failed = [], [], []
    for key, (label, base, cats) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        meetings, err = L.read_agenda_center(label, base, cats, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = L.scan_meetings(key, label, meetings, cache, pats, LEAD_TERMS, args.max_files * 3)
        b["index"] = base + "/AgendaCenter"
        bodies.append(b)
        records += rs
    if not only or "providence" in only:
        meetings, err = read_providence(args.since)
        if meetings is None:
            failed.append(err)
        else:
            log(f"providence: {len(meetings)} council events")
            b, rs = L.scan_meetings("providence", "Providence City Council and committees (Legistar)", meetings, cache, pats, LEAD_TERMS, args.max_files * 3)
            b["index"] = "https://providenceri.legistar.com/Calendar.aspx"
            bodies.append(b)
            records += rs
    L.write_local(hv, STATE, bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
