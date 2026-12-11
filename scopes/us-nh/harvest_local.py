"""
Harvest New Hampshire local planning and meeting records before a research sweep (scope us-nh).

Towns with a GEM plant or a lead post select board, planning board and zoning board agendas, packets and minutes. A town agenda names data
center generator fleets and plant changes long before a state permit exists. What was found on 2026-12-10 (CivicPlus Agenda Center, the same
reader Connecticut and Massachusetts use): Londonderry (Granite Ridge), Newington (Newington Station, Essential Power Newington), Merrimack and
Bow (Merrimack Station and the data center talks of September 2026) and Hampton (near Seabrook) answer /AgendaCenter with category lists.

Steps:
  1. For each body in AGENDA_CENTERS read the category list, keep the categories named in CATEGORY_RX (planning, zoning, select board, council,
     conservation), then each category's meetings since --since (default 2024-01-01), at most --max-files meetings per category.
  2. Download each agenda (and minutes when linked), extract the text, keep the sentences that name a GEM plant, a lead (LEAD_TERMS) or power
     with a size or fuel.
  3. Write batches/us-nh/harvest/local_records.json (bodies, records, by_plant, the shape build_state_brief.py reads) and local_records.md.

Bodies no script could list are in NOT_SCRIPTED with what was tried; the sweep name-searches them by hand for the leads in their town.
Offline: `python scopes/us-nh/harvest_local.py --match-only` rescans the saved texts, no network.
A full run reads about 120 files and takes about 20 minutes.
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
from harvest_lib import REPO, get  # noqa: E402

H = load_scope_module("us-nh", "nh_lib")
NE = H.NE
SCOPE = "us-nh"
STATE = "New Hampshire"

# key: (label, base, {category id: name} or None to read the category list from the page)
AGENDA_CENTERS = {
    "londonderry": ("Londonderry town boards (Rockingham County: Granite Ridge)", "https://www.londonderrynh.gov", None),
    "newington": ("Newington town boards (Rockingham County: Newington Station, Essential Power Newington)", "https://www.newingtonnh.gov", None),
    "merrimack": ("Merrimack town boards (Hillsborough County: a data center and generation lead area)", "https://www.merrimacknh.gov", None),
    "bow": ("Bow town boards (Merrimack County: Merrimack Station and the September 2026 data center proposal)", "https://www.bownh.gov", None),
    "hampton": ("Hampton town boards (next to Seabrook Station)", "https://www.hamptonnh.gov", None),
}
CATEGORY_RX = re.compile(r"planning|zoning|select|council|conservation|board of adjust|site plan|economic|energy", re.I)
NOT_SCRIPTED = {
    "Portsmouth (Schiller Station), Seabrook, Berlin (Burgess Biopower), Manchester, Rochester, Nottingham": "the town sites load but /AgendaCenter answers 404 or the town uses another agenda host (Portsmouth, Manchester) that was not identified on 2026-12-10",
    "Granite State planning commissions (Rockingham, Southern New Hampshire, Central New Hampshire)": "not listed; name-search by hand for Granite Shore Power, Bow data center and Nottingham data center",
}
LEAD_TERMS = re.compile(r"Granite Shore|Merrimack Station|Schiller|Seabrook|Burgess|Nottingham|data cent|hyperscale|Granite Ridge|Newington Station|Vistra|"
                        r"Essential Power|Nautilus|fuel cell|Bloom Energy|backup generat|emergency generat", re.I)


def log(msg):
    print(msg, flush=True)


def plant_patterns(plants):
    ps = load_scope_module("us-nh", "harvest_psc")
    return {pid: [r["rx"]] for pid, r in ps.plant_rules(plants).items()}


def categories(base):
    """{category id: name} of an Agenda Center page, filtered to CATEGORY_RX; None when the page did not load."""
    page = get(base + "/AgendaCenter", timeout=180)
    if page.status != "200" or not page.text:
        return None
    cats = NE.parse_agenda_center_cats(page.text)
    return {k: v for k, v in cats.items() if CATEGORY_RX.search(v)} or cats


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
    plants = NE.load_plants(STATE)
    pats = plant_patterns(plants)
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = NE.from_saved(saved, cache, pats, LEAD_TERMS)
        by_plant = NE.write_local(hv, STATE, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    only = set(args.only.split(",")) if args.only else None
    bodies, records, failed = [], [], []
    for key, (label, base, cats) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        cats = cats or categories(base)
        if cats is None:
            failed.append(f"{label}: Agenda Center not read")
            continue
        meetings, err = NE.read_agenda_center(label, base, cats, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = NE.scan_meetings(key, label, meetings, cache, pats, LEAD_TERMS, args.max_files * 3)
        b["index"] = base + "/AgendaCenter"
        bodies.append(b)
        records += rs
    NE.write_local(hv, STATE, bodies, records, plants, args.since, failed, NOT_SCRIPTED, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
