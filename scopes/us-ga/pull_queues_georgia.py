"""Interconnection queues that touch Georgia, gas and oil only (pre-sweep step for scope us-ga).

A queue entry is a lead, not proof. Georgia has no regional market. The queues that matter are:

  Southern Company (the Southern Balancing Authority area: Georgia Power, Alabama Power, Mississippi Power). The public list is the Power BI
  report "Active OATT Generator Interconnection Requests" published on
  https://www.southerncompany.info/power-bi/transmission-policy-services/index.html . This script reuses the Mississippi reader
  (scopes/us-ms/pull_queues_mississippi.py: embed key, layout, querydata call, row decoding) and keeps the rows whose generator location
  ends in ", GA" or names Georgia (the Southern file spells some counties wrong, for example "Talbot Couty, GA", so the state test is on
  the state part). Tables read: Active, Inactive (withdrawn), COD (in service) and Surplus.
  Georgia Transmission Corporation (GTC), MEAG and Dalton Utilities run their own requests (queue numbers GTC-GI-nnn) on the OATI OASIS at
  https://www.oasis.oati.com/GTC/ , an application in a frame, like TVA's. NO READER: the queue is a document inside the application.
  Tried 2026-12-10: fetch.py on the OASIS home page (an empty frame shell), the webSmartOASIS home page (300 KB of script and no menu text),
  guessed document addresses under woa/docs/GTC/GTCdocs/ (404 or empty), gatransmission.com (no queue link). A person with the OASIS open
  saves the queue document; pass it with --gtc-file (a CSV whose header has "Queue" and a Georgia county or state column). The
  interconnection.fyi pages for Georgia Transmission copy the list and start a search, but are never cited.
  TVA (a small part of north Georgia): same wall as Mississippi, see the Mississippi script. NO READER.

Output (batches/us-ga/harvest/): queues.json and queues.md in the shape pull_queues.py writes and build_state_brief.py and the `queues`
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
GTC_OASIS = "https://www.oasis.oati.com/GTC/"
TVA_OASIS = "https://www.oasis.oati.com/tva/"
GA_LOC = re.compile(r",\s*GA\b|georgia", re.I)
GAS_OIL = pq.GAS_OIL
NOT_FOSSIL = pq.NOT_FOSSIL
SETTINGS = json.loads((HERE / "queues.json").read_text(encoding="utf-8"))


def log(msg):
    print(f"[queues-ga] {msg}", file=sys.stderr, flush=True)


def load_ms_module():
    """The Mississippi queue reader, loaded by path under its own name (Power BI decoding is the same for every Southern state)."""
    sys.path.insert(0, str(ROOT / "scopes" / "us-ms"))
    spec = importlib.util.spec_from_file_location("ms_queue_reader_for_ga", ROOT / "scopes" / "us-ms" / "pull_queues_mississippi.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ms_queue_reader_for_ga"] = mod
    spec.loader.exec_module(mod)
    return mod


def ga_county(loc):
    return re.sub(r"\s+(County|Couty|Cnty)\b.*$", "", str(loc or "").split(",")[0], flags=re.I).strip()


def southern_entry(ms, row, kind):
    """One normalized entry from a Southern table row, with Georgia's state test."""
    e = ms.southern_entry(row, kind)
    loc = row.get("Gen Facility Location") or ""
    e["state"] = "GA" if GA_LOC.search(loc) else ""
    e["county"] = ga_county(loc)
    return e


def southern_entries(ms, tables):
    out = []
    for kind, rows in tables.items():
        for row in rows:
            if GA_LOC.search(str(row.get("Gen Facility Location") or "")):
                out.append(southern_entry(ms, row, kind))
    return out


def gtc_file_entries(path):
    """Georgia rows of a table saved from the GTC OASIS queue document (CSV with a Queue column)."""
    out = []
    for r in csv.DictReader(Path(path).open(newline="", errors="replace")):
        low = {k.lower().strip(): (v or "").strip() for k, v in r.items() if k}
        qid = next((v for k, v in low.items() if k.startswith("queue") or k.startswith("request")), "")
        loc = " ".join(v for k, v in low.items() if "county" in k or "state" in k or "location" in k)
        if loc and not GA_LOC.search(loc + " GA") and "georgia" not in loc.lower():
            continue
        fuel = next((v for k, v in low.items() if "fuel" in k or "type" in k), "")
        try:
            mw = float(next((v for k, v in low.items() if "mw" in k), "") or "")
        except ValueError:
            mw = None
        out.append({"source": "Georgia Transmission", "queue_id": qid, "project_name": next((v for k, v in low.items() if "name" in k), ""),
                    "county": ga_county(next((v for k, v in low.items() if "county" in k), "")), "state": "GA", "fuel": fuel or "(not shown)",
                    "facility_type": "", "mw": mw, "status": next((v for k, v in low.items() if "status" in k or "phase" in k), ""),
                    "stage": "", "queue_date": next((v for k, v in low.items() if "date" in k), ""), "in_service": "", "withdrawn": "",
                    "poi": next((v for k, v in low.items() if "poi" in k or "interconnection" in k), ""), "owner": "Georgia Transmission",
                    "note": clean_ws(", ".join(f"{k}: {v}" for k, v in low.items() if v))[:300], "url": GTC_OASIS,
                    "gas_oil": bool(GAS_OIL.search(fuel)) and not NOT_FOSSIL.search(fuel), "fuel_unknown": not fuel})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scope", default="us-ga")
    ap.add_argument("--out")
    ap.add_argument("--gtc-file", action="append", default=[], help="queue table saved from the Georgia Transmission OASIS (CSV)")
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
                + f"; {len(ss)} in Georgia",
                rows=sum(len(v) for v in tables.values()), state_rows=len(ss), entries=ss))
        except Exception as e:  # noqa: BLE001
            log(f"Southern failed: {e}")
            sources.append(pq.source_record("Southern Company", "Southern", SOUTHERN_PAGE, f"NOT REACHED: {e}"))
        if a.gtc_file:
            ge = [x for f in a.gtc_file for x in gtc_file_entries(f)]
            entries += ge
            sources.append(pq.source_record("Georgia Transmission saved queue file", "Georgia Transmission", GTC_OASIS,
                                            f"{', '.join(a.gtc_file)}: {len(ge)} Georgia rows", rows=len(ge), state_rows=len(ge), entries=ge))
        else:
            sources.append(pq.source_record(
                "Georgia Transmission (with MEAG and Dalton)", "Georgia Transmission", GTC_OASIS,
                "NO READER: the queue is inside the OATI OASIS application and no address for it was found (see the module notes); "
                "pass --gtc-file with a saved copy. Answer it in coverage.json under queues, key \"market Georgia Transmission\""))
        sources.append(pq.source_record(
            "TVA", "TVA", TVA_OASIS,
            "NO READER: the queue is inside the OASIS application (see scopes/us-ms/pull_queues_mississippi.py for the files found); only a "
            "small part of north Georgia is in TVA's area. Answer it in coverage.json under queues, key \"market TVA\""))
    by_plant, matched = pq.match_all(plants, entries)
    unmatched, unknown = pq.write_outputs(out_dir, SETTINGS["name"], plants, entries, by_plant, matched, sources, today)
    log(f"{len(entries)} entries; {sum(1 for e in entries if e['gas_oil'])} gas or oil; {len(matched)} matched; {len(unmatched)} unmatched gas or oil")
    log(f"requests to answer in coverage.json under queues: {len(pq.needs_answer(entries))}")


if __name__ == "__main__":
    main()
