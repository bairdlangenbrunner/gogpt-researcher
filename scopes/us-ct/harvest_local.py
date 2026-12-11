"""
Harvest Connecticut local planning and meeting records before a research sweep (scope us-ct).

Towns and cities with a GEM plant or a lead post council, planning and zoning, and inland wetlands agendas, packets and minutes. A town
agenda names data center generator fleets, fuel cell projects and plant changes long before a state permit exists. What was found on
2026-12-09 (CivicPlus Agenda Center, the same reader Arkansas, South Dakota and Arizona use): Milford (milfordct.us), Middletown
(middletownct.gov) and Bristol (bristolct.gov) answer /AgendaCenter with category lists a script can read.

Steps:
  1. For each body in AGENDA_CENTERS read the category list, then each category's meetings since --since (default 2024-01-01), at most
     --max-files meetings per category.
  2. Download each agenda (and minutes when linked), extract the text, keep the sentences that name a GEM plant, a lead (LEAD_TERMS) or
     power with a size or fuel.
  3. Write batches/us-ct/harvest/local_records.json (bodies, records, by_plant, the shape build_state_brief.py reads) and local_records.md.

Bodies no script could list are in NOT_SCRIPTED with what was tried; the sweep name-searches them by hand for the leads in their town.
Offline: `python scopes/us-ct/harvest_local.py --match-only` rescans the saved texts, no network.
A full run reads about 150 files and takes about 20 minutes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module, scope_work  # noqa: E402
from harvest_lib import REPO  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-ct"
STATE = "Connecticut"

# key: (label, base, {category id: name} or None to read the category list from the page)
AGENDA_CENTERS = {
    "milford": ("Milford city boards and commissions (New Haven County: Devon, Milford Power, GenConn Devon)", "https://www.milfordct.us", None),
    "middletown": ("Middletown city boards and commissions (Middlesex County: Kleen, Middletown power, GenConn Middletown)", "https://www.middletownct.gov", None),
    "bristol": ("Bristol city boards and commissions (Hartford County; the fuel cell data center proposal)", "https://www.bristolct.gov", None),
}
# Bodies no script listed on 2026-12-09. One real attempt each (the fetch ladder on the home page and /AgendaCenter); the sweep name-searches them by hand.
NOT_SCRIPTED = {
    "Wallingford, Windsor Locks, Bridgeport, Killingly, Waterbury, Plainfield, New Britain, Montville": "the town sites load but /AgendaCenter answers 404, so they use another agenda host (Municode, CivicClerk, Destiny or loose PDF pages) that was not identified in the time allowed",
    "Hartford and New Haven": "hartfordct.gov and newhavenct.gov answer 403 to a plain request; not yet tried through the Chrome step",
    "Oxford (CPV Towantic)": "oxfordct.gov fails to connect from here",
    "Eastern Connecticut Council of Governments and Northeastern Connecticut planning bodies (Killingly, Plainfield)": "not listed; name-search by hand for NTE, Vitis, SMART Technology Systems and the Plainfield trash-to-energy petition",
}
LEAD_TERMS = re.compile(r"Killingly Energy|NTE\b|Vitis|Towantic|SMART Technology|trash-to-energy|Plainfield Renewable|NE Edge|Millstone|Dominion Energy|"
                        r"fuel cell|FuelCell|Bloom Energy|data cent|hyperscale|Alpha Generation|GenConn|Kleen Energy", re.I)


def log(msg):
    print(msg, flush=True)


def plant_patterns(plants):
    ps = load_scope_module("us-ct", "harvest_psc")
    rules = ps.plant_rules(plants)
    return {pid: [r["rx"]] for pid, r in rules.items()}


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
    L.write_local(hv, STATE, bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
