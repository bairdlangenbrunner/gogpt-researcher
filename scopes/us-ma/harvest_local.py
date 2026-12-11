"""
Harvest Massachusetts local planning and meeting records before a research sweep (scope us-ma).

Cities and towns with a GEM plant or a lead post select board, city council, planning board, zoning board and conservation commission
agendas, packets and minutes. They name data center generator fleets, battery and peaker projects and plant changes long before a
state permit exists. What was found on 2026-12-09 (CivicPlus Agenda Center, the reader Arkansas, South Dakota and Arizona use):
Blackstone, Agawam, Sandwich, Taunton, Dartmouth, Weymouth, Charlton, Pittsfield, Braintree, Salem, Lowell and Tewksbury answer
/AgendaCenter with category lists a script can read.

Steps:
  1. For each body in AGENDA_CENTERS read the category list, then each category's meetings since --since (default 2024-01-01), at most
     --max-files meetings per category.
  2. Download each agenda (and minutes when linked), extract the text, keep the sentences that name a GEM plant, a lead (LEAD_TERMS) or
     power with a size or fuel.
  3. Write batches/us-ma/harvest/local_records.json (bodies, records, by_plant, the shape build_state_brief.py reads) and local_records.md.

Bodies no script could list are in NOT_SCRIPTED with what was tried; the sweep name-searches them by hand for the leads in their town.
Offline: `python scopes/us-ma/harvest_local.py --match-only` rescans the saved texts, no network.
A full run reads about 400 files and takes about 40 minutes (the --max-files cap keeps it there).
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
SCOPE = "us-ma"
STATE = "Massachusetts"

AGENDA_CENTERS = {
    "blackstone": ("Blackstone boards (Worcester County: ANP Blackstone)", "https://www.townofblackstone.org", None),
    "agawam": ("Agawam boards (Hampden County: Berkshire power station)", "https://www.agawam.ma.us", None),
    "sandwich": ("Sandwich boards (Barnstable County: Canal Station and the Canal 3 unit)", "https://www.sandwichmass.org", None),
    "taunton": ("Taunton boards (Bristol County: Cleary Flood)", "https://www.taunton-ma.gov", None),
    "dartmouth": ("Dartmouth boards (Bristol County: Dartmouth Power Associates)", "https://www.dartmouthma.gov", None),
    "weymouth": ("Weymouth boards (Norfolk County: Fore River)", "https://www.weymouth.ma.us", None),
    "charlton": ("Charlton boards (Worcester County: Millennium)", "https://www.townofcharlton.net", None),
    "pittsfield": ("Pittsfield boards (Berkshire County: Pittsfield Generating)", "https://www.pittsfieldma.gov", None),
    "braintree": ("Braintree boards (Norfolk County: Potter Station)", "https://www.braintreema.gov", None),
    "salem": ("Salem boards (Essex County: Salem Harbor Station)", "https://www.salemma.gov", None),
    "lowell": ("Lowell boards (Middlesex County: Tanner Street)", "https://www.lowellma.gov", None),
    "tewksbury": ("Tewksbury boards (Middlesex County: the Hillman 125 MW battery petition at the Siting Board)", "https://www.tewksbury-ma.gov", None),
}
NOT_SCRIPTED = {
    "Bellingham, Dighton, West Springfield, Milford, Ludlow, Peabody": "bellinghamma.org and dighton-ma.gov time out from here, townofwestspringfield and milfordma.com fail to connect, ludlow.ma.us answers 403 to a plain request, peabody-ma.gov answers 404 on /AgendaCenter; not yet tried through the Chrome step",
    "Medway, Cambridge, Boston, Everett, Springfield": "the sites load but /AgendaCenter answers 404 or the city uses CivicClerk or its own meeting site; Boston and Cambridge post agendas on their own pages not listed by a script",
    "Everett (the Mystic site redevelopment) and Boston Planning and Development Agency": "not listed; name-search by hand for Mystic, the Everett Marine Terminal and any data center proposal",
}
LEAD_TERMS = re.compile(r"Mystic|Everett Marine|Footprint|Brayton Point|Canal 3|Hillman|Trimount|Moraga|data cent|hyperscale|Constellation|Calpine|"
                        r"NRG|JERA|peaker|MMWEC|Eversource|National Grid|battery energy storage|Weymouth compressor|backup generator", re.I)


def log(msg):
    print(msg, flush=True)


def plant_patterns(plants):
    ps = load_scope_module("us-ma", "harvest_psc")
    rules = ps.plant_rules(plants)
    return {pid: [r["rx"]] for pid, r in rules.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=12, help="meetings read per category")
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
