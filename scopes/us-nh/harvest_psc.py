"""
Harvest New Hampshire Public Utilities Commission (PUC) and Site Evaluation Committee (SEC) dockets before a research sweep (scope us-nh).

Since December 2025 every active SEC docket (the state's siting body for energy facilities of 30 MW and over, and for transmission lines)
is in the PUC Virtual File Room with the prefix SEC. The PUC dockets (DE electric, DG gas, IR investigations, DW water) are there too. What
was found on 2026-12-10, no login:

  1. Docket book. https://www.puc.nh.gov/VirtualFileRoom/DocketBook.aspx?DocketYear=<yyyy>, one static table per year: docket number,
     petitioner, description, and "CLOSED" at the end of a closed docket.
  2. Docket page. Docket.aspx?DocketNumber=<DE 26-001>: every filing with its tab, date, filer and a ShowDocument.aspx?DocumentId=<guid> link
     (PDF). Confidential material is listed without a link.
  New Hampshire electric utilities no longer file electric least cost integrated resource plans (only gas utilities do: Northern Utilities
  and Liberty EnergyNorth), so the plans are read from the gas dockets and from ISO New England (see irp_plans.json). Older SEC dockets
  (before 2025) are on www.nhsec.nh.gov/projects/<yyyy-nn>/ pages and in a Box folder (https://nhsftp.app.box.com/s/176e0jud4i42uolma762j81xl1o276t4).

Steps:
  1. Read the docket books for --since year (default 2022) to the current year and keep the dockets that look like generation, siting, plans,
     ownership changes or large loads (nh_lib.GEN_DOCKET without NOT_GEN_DOCKET), plus every docket whose text names a GEM plant.
  2. Read the docket page of each kept docket and download up to --docs PDFs (the petition or application first) into the docket cache.
  3. Match to the scope's plants and write batches/us-nh/harvest/psc_dockets.json (the shape build_state_brief.py reads) and psc_dockets.md.

Offline: `python scopes/us-nh/harvest_psc.py --match-only` rebuilds the json and md from the saved json and saved texts, no network.
A full run reads about 7 docket books, 30 docket pages and 60 PDFs, under 15 minutes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, docket_cache, get, merge_facts  # noqa: E402

H = load_scope_module("us-nh", "nh_lib")
NE = H.NE
SCOPE = "us-nh"
STATE = "New Hampshire"
# GEM plant name -> pattern for a docket title or petitioner
PLANT_RX = {
    "Essential Power Newington station": r"essential power newington|newington energy",
    "Granite Ridge power station": r"granite ridge",
    "Newington power station": r"gsp newington|newington station|granite shore",
}


def is_key(d):
    blob = f"{d['docket']} {d['petitioner']} {d['description']}"
    if d["docket"].startswith("SEC"):
        return not re.search(r"rulemaking", blob, re.I)
    return bool(H.GEN_DOCKET.search(blob) and not H.NOT_GEN_DOCKET.search(blob))


def match_docket(plant, d, rules=None):
    rx = (rules or {}).get(plant["id"], {}).get("rx")
    head = f"{d.get('petitioner', '')} {d.get('title', '')} {d.get('description', '')}"
    if rx and re.search(rx, head, re.I):
        return "plant name or owner in the docket title"
    return None


def plant_rules(plants):
    return NE.resolve_rules(plants, dict(PLANT_RX))


def pick_filings(filings, limit):
    """Linked filings, the petition, application, testimony and orders first."""
    rank = lambda f: (0 if re.search(r"petition|application|plan|order|testimony|report", f["label"], re.I) else 1)  # noqa: E731
    linked = [f for f in filings if f["url"]]
    return sorted(linked, key=rank)[:limit]


def saved_text(folder, url):
    p = folder / (NE.slug(url.rsplit("=", 1)[-1]) + ".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def read_documents(folder, filings):
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for f in filings:
        name = NE.slug(f["url"].rsplit("=", 1)[-1])
        state, _ = NE.get_pdf(f["url"], folder / (name + ".pdf"), "harvest_psc: PUC Virtual File Room filing")
        out.append({"label": f["label"], "url": f["url"], "state": state, "date": f["date"]})
    return out


def docket_record(rec, cache):
    d = dict(rec)
    folder = cache / NE.slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f["url"])
        if text.strip():
            f["facts"] = NE.docket_facts(text)
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts) if parts else {}
    d["text_blob"] = " ".join(blob)
    d.setdefault("filings", [])
    d.setdefault("title", f"{d.get('petitioner', '')}: {d.get('description', '')}")
    d.setdefault("utility", d.get("petitioner", ""))
    d.setdefault("status", "closed" if d.get("closed") else "open")
    return d


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    rules = plant_rules(plants)
    return NE.write_psc(hv, "New Hampshire PUC and Site Evaluation Committee dockets", since, dockets, plants, stamp,
                        lambda p, d: match_docket(p, d, rules), is_key, harvested)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2022", help="first docket year to read")
    ap.add_argument("--docs", type=int, default=4, help="PDFs read per docket")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many dockets (smoke run)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild from the saved json and saved texts, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = NE.load_plants(STATE)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        NE.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched")
        return
    years = range(int(args.since), time.localtime().tm_year + 1)
    book = H.read_docket_books(years)
    rules = plant_rules(plants)
    want = [d for d in book if is_key(d) or any(match_docket(p, d, rules) for p in plants)]
    NE.log(f"{len(book)} dockets in the books, {len(want)} kept")
    if args.limit:
        want = want[: args.limit]
    records = []
    for d in want:
        rec = dict(d)
        rec["filed"] = ""
        rec["filings"] = []
        if not args.no_docs:
            p = get(d["url"], timeout=180)
            page = H.parse_docket_page(p.text) if p.status == "200" else {"title": "", "filings": []}
            rec["filed"] = min((f["date"] for f in page["filings"] if f["date"]), default="")
            rec["document_count"] = len(page["filings"])
            rec["filings"] = read_documents(cache / NE.slug(d["docket"]), pick_filings(page["filings"], args.docs))
        records.append(rec)
        NE.log(f"{d['docket']}: {d['description'][:80]}")
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    NE.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    NE.log("done")


if __name__ == "__main__":
    main()
