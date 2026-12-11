"""Interconnection queues that touch Alabama, gas and oil only (pre-sweep step for scope us-al).

A queue entry is a lead, not proof. Alabama has no regional market. The queues that matter are:

  Southern Company (the Southern Balancing Authority area: Alabama Power, Georgia Power, Mississippi Power). The public list is the Power BI
  report "Active OATT Generator Interconnection Requests" published on
  https://www.southerncompany.info/power-bi/transmission-policy-services/index.html . This script reuses the Mississippi reader
  (scopes/us-ms/pull_queues_mississippi.py: embed key, layout, querydata call, row decoding; the Georgia script's way of loading it) and keeps
  the rows whose generator location ends in ", AL" or names Alabama (the file spells some counties wrong, so the state test is on the state part).
  Tables read: Active, Inactive (withdrawn), COD (in service) and Surplus. Alabama Power's own requests and every merchant request on its
  system are in it.
  TVA (north Alabama, Colbert, Widows Creek area): the queue is behind an OATI OASIS sign-in (oasis.oati.com/TVA). pull_queues.py reads TVA
  requests from the Berkeley Lab Queued Up file through queues.json lbnl_entities (the file ends in 2025), exactly as Tennessee does; run
  pull_queues.py --state AL for that market. Requests filed after the file's cutoff are answered by hand under queues, key market TVA, from the
  posted TVA queue list and the TVA generator interconnection programmatic review.
  PowerSouth Energy Cooperative: posts its requests on its own OASIS (OATI) page; no public file and the PowerSouth site was down (Cloudflare 526)
  on 2026-12-10. NO READER: a person with the OASIS open saves the queue; pass it with --powersouth-file (a CSV whose header has "Queue" and a
  county, state or location column). Answer it in coverage.json under queues, key market PowerSouth.

Output (batches/us-al/harvest/): queues.json and queues.md in the shape pull_queues.py writes and build_state_brief.py and the `queues`
gate read. Downloads stay out of the repo. `--match-only FILE` re-matches a saved queues.json with no network.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pull_queues as pq  # noqa: E402
from harvest_lib import clean_ws  # noqa: E402

SOUTHERN_PAGE = "https://www.southerncompany.info/power-bi/transmission-policy-services/index.html"
POWERSOUTH_OASIS = "https://www.oasis.oati.com/"
TVA_OASIS = "https://www.oasis.oati.com/tva/"
AL_LOC = re.compile(r",\s*AL\b|alabama", re.I)
GAS_OIL = pq.GAS_OIL
NOT_FOSSIL = pq.NOT_FOSSIL
SETTINGS = json.loads((HERE / "queues.json").read_text(encoding="utf-8"))


def log(msg):
    print(f"[queues-al] {msg}", file=sys.stderr, flush=True)


def load_ms_module():
    """The Mississippi queue reader, loaded by path under its own name (Power BI decoding is the same for every Southern state)."""
    sys.path.insert(0, str(ROOT / "scopes" / "us-ms"))
    spec = importlib.util.spec_from_file_location("ms_queue_reader_for_al", ROOT / "scopes" / "us-ms" / "pull_queues_mississippi.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ms_queue_reader_for_al"] = mod
    spec.loader.exec_module(mod)
    return mod


def al_county(loc):
    return re.sub(r"\s+(County|Couty|Cnty)\b.*$", "", str(loc or "").split(",")[0], flags=re.I).strip()


def southern_entry(ms, row, kind):
    """One normalized entry from a Southern table row, with Alabama's state test."""
    e = ms.southern_entry(row, kind)
    loc = row.get("Gen Facility Location") or ""
    e["state"] = "AL" if AL_LOC.search(loc) else ""
    e["county"] = al_county(loc)
    return e


def southern_entries(ms, tables):
    out = []
    for kind, rows in tables.items():
        for row in rows:
            if AL_LOC.search(str(row.get("Gen Facility Location") or "")):
                out.append(southern_entry(ms, row, kind))
    return out


def powersouth_file_entries(path):
    """Alabama rows of a table saved from the PowerSouth OASIS queue document (CSV with a Queue column)."""
    out = []
    for r in csv.DictReader(Path(path).open(newline="", errors="replace")):
        low = {k.lower().strip(): (v or "").strip() for k, v in r.items() if k}
        qid = next((v for k, v in low.items() if k.startswith("queue") or k.startswith("request")), "")
        loc = " ".join(v for k, v in low.items() if "county" in k or "state" in k or "location" in k)
        if loc and not AL_LOC.search(loc + " AL") and "alabama" not in loc.lower():
            continue
        fuel = next((v for k, v in low.items() if "fuel" in k or "type" in k), "")
        try:
            mw = float(next((v for k, v in low.items() if "mw" in k), "") or "")
        except ValueError:
            mw = None
        out.append({"source": "PowerSouth", "queue_id": qid, "project_name": next((v for k, v in low.items() if "name" in k), ""),
                    "county": al_county(next((v for k, v in low.items() if "county" in k), "")), "state": "AL", "fuel": fuel or "(not shown)",
                    "facility_type": "", "mw": mw, "status": next((v for k, v in low.items() if "status" in k or "phase" in k), ""),
                    "stage": "", "queue_date": next((v for k, v in low.items() if "date" in k), ""), "in_service": "", "withdrawn": "",
                    "poi": next((v for k, v in low.items() if "poi" in k or "interconnection" in k), ""), "owner": "PowerSouth",
                    "note": clean_ws(", ".join(f"{k}: {v}" for k, v in low.items() if v))[:300], "url": POWERSOUTH_OASIS,
                    "gas_oil": bool(GAS_OIL.search(fuel)) and not NOT_FOSSIL.search(fuel), "fuel_unknown": not fuel})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scope", default="us-al")
    ap.add_argument("--out")
    ap.add_argument("--powersouth-file", action="append", default=[], help="queue table saved from the PowerSouth OASIS (CSV)")
    ap.add_argument("--tables", help="saved Southern tables JSON (from an earlier run), no network")
    ap.add_argument("--match-only", metavar="QUEUES_JSON", help="re-match a saved queues.json, no network")
    a = ap.parse_args()
    out_dir = Path(a.out) if a.out else ROOT / "batches" / a.scope / "harvest"
    plants = pq.load_plants(SETTINGS["name"], SETTINGS["known"])
    today = dt.date.today().isoformat()
    sources, entries = [], []
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text())
        entries, sources = saved["entries"], saved["sources"]
    else:
        try:
            ms = load_ms_module()
            tables = json.loads(Path(a.tables).read_text()) if a.tables else ms.fetch_southern()
            ss = southern_entries(ms, tables)
            entries += ss
            sources.append(pq.source_record(
                "Southern Company active, inactive, in-service and surplus lists", "Southern", SOUTHERN_PAGE,
                "Power BI published-to-web report queried directly; " + ", ".join(f"{k} {len(v)} rows" for k, v in tables.items())
                + f"; {len(ss)} in Alabama",
                rows=sum(len(v) for v in tables.values()), state_rows=len(ss), entries=ss))
        except Exception as e:  # noqa: BLE001
            log(f"Southern failed: {e}")
            sources.append(pq.source_record("Southern Company", "Southern", SOUTHERN_PAGE, f"NOT REACHED: {e}"))
        if a.powersouth_file:
            ge = [x for f in a.powersouth_file for x in powersouth_file_entries(f)]
            entries += ge
            sources.append(pq.source_record("PowerSouth saved queue file", "PowerSouth", POWERSOUTH_OASIS,
                                            f"{', '.join(a.powersouth_file)}: {len(ge)} Alabama rows", rows=len(ge), state_rows=len(ge), entries=ge))
        else:
            sources.append(pq.source_record(
                "PowerSouth Energy Cooperative", "PowerSouth", POWERSOUTH_OASIS,
                "NO READER: the queue is inside the OATI OASIS application and no public file or address was found (see the module notes); "
                "pass --powersouth-file with a saved copy. Answer it in coverage.json under queues, key \"market PowerSouth\""))
        sources.append(pq.source_record(
            "TVA", "TVA", TVA_OASIS,
            "NO LIVE READER: the queue is inside the OATI OASIS application. pull_queues.py --state AL reads TVA requests from the Berkeley Lab "
            "Queued Up file (queues.json lbnl_entities); answer requests filed after that file's cutoff in coverage.json under queues, key "
            "\"market TVA\", from the posted TVA queue list"))
    by_plant, matched = pq.match_all(plants, entries)
    unmatched, unknown = pq.write_outputs(out_dir, SETTINGS["name"], plants, entries, by_plant, matched, sources, today)
    log(f"{len(entries)} entries; {sum(1 for e in entries if e['gas_oil'])} gas or oil; {len(matched)} matched; {len(unmatched)} unmatched gas or oil")
    log(f"requests to answer in coverage.json under queues: {len(pq.needs_answer(entries))}")


if __name__ == "__main__":
    main()
