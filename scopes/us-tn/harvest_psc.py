"""
Harvest the Tennessee Valley Authority's plant record before a research sweep (scope us-tn).

TVA is a federal corporation: no state commission regulates it, so Tennessee has no docket system for its generation. The public record
is TVA's own website, read by tva_lib.py (shared with the Alabama, Mississippi and Kentucky scopes). What was found on 2026-12-10:

  1. Environmental reviews, https://www.tva.com/environment/environmental-stewardship/environmental-reviews: one list of 301 reviews, each
     with a page that carries the notice of intent, scoping report, draft and final environmental impact statement or assessment, record of
     decision and board action. Every new combustion turbine, combined cycle or engine project has one (Kingston, Cumberland, Cheatham County,
     Allen and Johnsonville aeroderivatives, New Caledonia, Paradise and Colbert).
  2. The 2026 integrated resource plan page (approved by the Board in August 2026) and the Board meeting pages (agenda, presentation, minutes,
     board action), which carry the new-build approvals ("3,770 megawatts under construction", the August 2026 budget).
  3. The Memphis and Tennessee air permits and the queue are separate: see harvest_permits.py and queues.json.

Steps:
  1. Read the review list, then every review page whose title is not plainly ash, water, wires or solar (and every seed).
  2. Keep the generation reviews that name Tennessee (or any seed). Download the best documents of each (record of decision, final
     statement, supplement, board action) into scopes/us-tn/work/psc/<review>/ and extract text with pdftotext.
  3. Read the Board meeting pages since --board-since and the plan page; keep each meeting's agenda, presentation and minutes text.
  4. Match every review and meeting to the scope's GEM plants and write batches/us-tn/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads: dockets with docket, utility, filed, title, facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-tn/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-tn/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "us-nj"))
import njde_lib as lib  # noqa: E402
import tva_lib as tva  # noqa: E402
from fetch import download  # noqa: E402
from harvest_lib import REPO, docket_cache, get, log_download  # noqa: E402

SCOPE = "us-tn"
STATE = "Tennessee"
STATES = ("TN",)
SINCE = "2024-01-01"

# Reviews read whether or not a title test passes (slug under /nepa-detail/): the new-build reviews of this state and its neighbors.
SEEDS = {
    "kingston-fossil-plant-retirement": "Kingston Reservation Operations: combined cycle, aeroderivatives, 2026 supplement keeps all nine coal units",
    "cumberland-fossil-plant-retirement": "Cumberland Reservation Operations: combined cycle units, 2026 supplement keeps both coal units",
    "cheatham-county-generation-site": "Cheatham County Generation Site: 900 MW simple cycle plant and battery",
    "allen-aeroderivative-combustion-turbine-project": "Allen aeroderivative project: six turbines, about 200 MW, record of decision 2025",
    "johnsonville-aeroderivative-combustion-turbine-project": "Johnsonville aeroderivative turbines",
    "continued-operation-of-johnsonville-combustion-turbine-units-1-through-10": "Johnsonville combustion turbine units 1 to 10",
    "memphis-regional-megasite-power-supply": "Power supply for the Memphis Regional Megasite",
    "paradise-and-colbert-combustion-turbine-plants": "Paradise (Kentucky) and Colbert (Alabama) combustion turbines",
    "new-caledonia-gas-plant": "New Caledonia gas plant (Mississippi)",
    "generator-interconnection-programmatic-environmental-impact-statement": "TVA generator interconnection programmatic review (how the queue is studied)",
}
# Name patterns that replace the automatic ones (hand-checked against the review titles on 2026-12-10).
PLANT_EXTRA = {
    "L100000104184": [r"\ballen\b"],
    "L100000402314": [r"brownsville"],
    "L100001025926": [r"cheatham county", r"\bchg\b"],
    "L100001047326": [r"\bxai\b|x\.ai", r"colossus"],
    "L100000104186": [r"cumberland (fossil|reservation|steam|combined|energy)", r"\bcuf\b|\bcug\b"],
    "L100000104187": [r"gallatin"],
    "L100000402317": [r"gleason"],
    "L100000104188": [r"john sevier"],
    "L100001023646": [r"johnsonville (aero|combustion|ct|gas)"],
    "L100000104189": [r"johnsonville"],
    "L100001047059": [r"kingston (fossil|reservation|energy|combined|gas)", r"\bkif\b"],
    "L100000402321": [r"lagoon creek"],
    "L100001089353": [r"project river"],
    "L100001061896": [r"integrated resource plan|2026 irp"],
    "L100001061898": [r"integrated resource plan|2026 irp"],
    "L100001061899": [r"integrated resource plan|2026 irp"],
    "L100001061900": [r"integrated resource plan|2026 irp"],
}
LABEL = "TVA environmental reviews and board meetings"


def log(m):
    print(m, file=sys.stderr, flush=True)


def irp_docket(get_):
    """The plan page as one docket so the briefs see the final plan's documents."""
    r = get_(tva.IRP_FINAL, timeout=180)
    if r.status != "200" or not r.text:
        return {"docket": "tva-irp-2026", "case_id": "tva-irp-2026", "error": f"plan page not read (status {r.status})", "terms": []}
    docs = tva.parse_irp_page(r.text)
    return {"docket": "tva-irp-2026", "case_id": "tva-irp-2026", "utility": tva.UTILITY, "filed": "2026-08-20",
            "title": "TVA Final 2026 Integrated Resource Plan, approved by the Board in August 2026 (plan, environmental impact statement, data tables)",
            "status": "approved", "url": tva.IRP_FINAL, "terms": [], "seed": "plan",
            "filings": [{"description": d["label"], "date": "", "url": d["url"], "kind": d["kind"], "state": "listed", "file": ""} for d in docs]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--since", default=SINCE, help="keep reviews and meetings dated on or after this date")
    ap.add_argument("--board-since", default="2025-01-01")
    ap.add_argument("--docs", type=int, default=4, help="documents read per review")
    ap.add_argument("--max-reviews", type=int, default=60)
    ap.add_argument("--all-states", action="store_true", help="keep generation reviews of every state (the shared TVA list)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and texts, no network")
    args = ap.parse_args()

    cache = docket_cache(SCOPE)
    hv = REPO / "batches" / SCOPE / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    note = ("TVA is not regulated by a state commission; these are TVA's own environmental review pages, board meeting pages and plan page. "
            "A review page address is citable; open the record of decision or the final statement and cite that.")
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, LABEL, saved.get("since", args.since), saved.get("terms") or [], dockets, plants,
                                                    pats, time.strftime("%Y-%m-%d"), set(SEEDS.values()), saved.get("harvested"), note)
        log(f"{sum(1 for v in by_plant.values() if v)} plants with TVA records; {len(unmatched)} unmatched generation records")
        return

    reviews, errors = tva.fetch_reviews(get, () if args.all_states else STATES, set(SEEDS), log)
    reviews = reviews[:args.max_reviews]
    dockets = []
    for rev in reviews:
        rec = tva.docket_from_review(rev)
        rec["seed"] = SEEDS.get(rev["slug"], "")
        rec["megawatts_on_page"] = rev.get("megawatts", [])
        rec["location"] = rev.get("location", "")
        rec["summary"] = rev.get("summary", "")[:700]
        if not args.no_docs:
            rec["filings"] = tva.read_review_documents(rev, cache, args.docs, log_download, get, download)
        dockets.append(lib.docket_record(rec, cache))
        log(f"{rec['docket']}: {rec['status']}")
    meetings, merr = tva.fetch_board_meetings(get, args.board_since, 6, log)
    errors += merr
    for m in meetings:
        d = tva.board_docket(m, cache, log_download, get, download) if not args.no_docs else None
        if d:
            dockets.append(lib.docket_record(d, cache))
    dockets.append(lib.docket_record(irp_docket(get), cache))
    by_plant, unmatched = lib.write_psc_outputs(hv, LABEL, args.since, ["tva environmental reviews", "tva board meetings", "tva irp"], dockets,
                                                plants, pats, time.strftime("%Y-%m-%d"), set(SEEDS.values()), None, note)
    if errors:
        (hv / "psc_dockets_errors.txt").write_text("\n".join(errors) + "\n", encoding="utf-8")
    log(f"{sum(1 for v in by_plant.values() if v)} plants with TVA records; {len(unmatched)} unmatched generation records; {len(errors)} pages not read")
    log("done")


if __name__ == "__main__":
    main()
