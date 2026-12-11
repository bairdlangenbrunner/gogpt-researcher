"""
Read the Bonneville Power Administration (BPA) interconnection request queue for Washington (scope us-wa).

BPA runs its own transmission interconnection queue (no regional market covers it). pull_queues.py reads the Berkeley Lab Queued Up
file for BPA, which ends in December 2025. BPA's own workbook is public, no login, and is rewritten daily (found 2026-12-10):

  https://www.bpa.gov/-/media/Aep/transmission-media-documents/InterconnectionQueueOutput.xlsx   (linked from
  https://www.bpa.gov/energy-and-services/transmission/interconnection)

One sheet, a title block, then a header row that starts "Request Number": request date, project name, requestor, connection type (GI is a
generator, LL a line and load request, which is where large data center loads appear), state, county, status, in-service dates, summer
and winter MW, up to three generator type and fuel source pairs with nameplate MW, point of interconnection and cluster.

Writes scopes/us-wa/work/queues/bpa_queue.xlsx (the saved download), batches/us-wa/harvest/bpa_queue.json and bpa_queue.md: every
Washington request that is a gas or oil generator, has no fuel shown, or is a large line and load request (100 MW or more), grouped as
`generators` and `loads`. A queue row is a lead, not proof; nothing here is cited except the BPA workbook address itself.

Offline: `python scopes/us-wa/harvest_bpa_queue.py --file path.xlsx` reads a saved workbook.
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
from harvest_lib import REPO, log_download, report_failure  # noqa: E402

SCOPE = "us-wa"
URL = "https://www.bpa.gov/-/media/Aep/transmission-media-documents/InterconnectionQueueOutput.xlsx"
PAGE = "https://www.bpa.gov/energy-and-services/transmission/interconnection"
GAS_OIL = re.compile(r"natural gas|\bgas\b|oil|diesel|fuel cell|biofuel|other|propane|syngas", re.I)


def clean_header(x):
    return re.sub(r"\s+", " ", str(x or "")).strip()


def read_rows(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    i = next((k for k, r in enumerate(rows) if r and str(r[0]).strip() == "Request Number"), None)
    if i is None:
        raise ValueError("no header row starting 'Request Number'")
    hdr = [clean_header(x) for x in rows[i]]
    return [dict(zip(hdr, r)) for r in rows[i + 1:] if r and r[0]]


def day(v):
    return v.strftime("%Y-%m-%d") if hasattr(v, "strftime") else (str(v) if v else "")


def entry(r):
    fuels = [clean_header(r.get(f"Fuel Source {n}")) for n in (1, 2, 3) if r.get(f"Fuel Source {n}")]
    types = [clean_header(r.get(f"Generator Type {n}")) for n in (1, 2, 3) if r.get(f"Generator Type {n}")]
    return {"queue_id": str(r.get("Request Number")), "request_date": day(r.get("Request Date")), "project_name": clean_header(r.get("Project Name")),
            "requestor": clean_header(r.get("Requestor")), "connection_type": clean_header(r.get("Connection Type")), "state": clean_header(r.get("State")),
            "county": clean_header(r.get("County")), "status": clean_header(r.get("Status")), "fuel": ", ".join(fuels), "generator_type": ", ".join(types),
            "mw": r.get("Nameplate MW Total") or r.get("Max Summer Interconnection Service MW"), "in_service": day(r.get("Agreed To: (Blank=TBD)") or r.get("Original Requested In-Service Date")),
            "poi": clean_header(r.get("Point of Interconnection")), "comments": clean_header(r.get("Comments"))[:200], "cluster": clean_header(r.get("Cluster")), "url": PAGE}


def classify(rows, state="WA"):
    gens, loads = [], []
    for r in rows:
        if clean_header(r.get("State")) != state:
            continue
        e = entry(r)
        if e["connection_type"] == "LL":
            try:
                big = float(e["mw"] or 0) >= 100
            except (TypeError, ValueError):
                big = False
            if big and e["status"] != "WITHDRAWN":
                loads.append(e)
        elif e["connection_type"] == "GI" and (not e["fuel"] or GAS_OIL.search(e["fuel"])):
            gens.append(e)
    return gens, loads


def write(out_dir, gens, loads, total, state):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "bpa_queue.json").write_text(json.dumps({"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "source": URL, "state": state, "rows_in_file": total,
                                                         "generators": gens, "loads": loads}, indent=1), encoding="utf-8")
    L = [f"# BPA interconnection queue, {state}, {time.strftime('%Y-%m-%d')}", "",
         f"Source: {URL} (page {PAGE}). {total} requests in the file. A request is a lead, not proof of a plant. "
         "Gas, oil, biofuel, other and fuel-not-shown generator requests, then line and load requests of 100 MW or more that are not withdrawn.", "",
         f"## Generators ({len(gens)})", ""]
    for e in sorted(gens, key=lambda x: x["request_date"], reverse=True):
        L.append(f"- {e['queue_id']} {e['project_name']}, {e['requestor']}, {e['county']} County, {e['fuel'] or 'fuel not shown'} {e['generator_type']}, {e['mw']} MW, "
                 f"{e['status']}, requested {e['request_date']}, in service {e['in_service'] or 'TBD'}, point {e['poi'] or 'not shown'}")
    L += ["", f"## Large line and load requests ({len(loads)})", ""]
    for e in sorted(loads, key=lambda x: float(x["mw"] or 0), reverse=True):
        L.append(f"- {e['queue_id']} {e['project_name']}, {e['requestor']}, {e['county']} County, {e['mw']} MW, {e['status']}, requested {e['request_date']}, "
                 f"point {e['poi'] or 'not shown'}")
    (out_dir / "bpa_queue.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--state", default="WA")
    ap.add_argument("--file", help="read this saved workbook instead of downloading")
    args = ap.parse_args()
    work = REPO / "scopes" / args.scope / "work" / "queues"
    work.mkdir(parents=True, exist_ok=True)
    path = Path(args.file) if args.file else work / "bpa_queue.xlsx"
    if not args.file:
        r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0 (Macintosh) Chrome/124"}, timeout=180)
        if r.status_code != 200 or r.content[:2] != b"PK":
            report_failure(URL, r.status_code, "BPA queue workbook did not download")
            sys.exit(f"BPA queue download failed: status {r.status_code}")
        path.write_bytes(r.content)
        log_download(path, URL, "harvest_bpa_queue: BPA interconnection queue workbook")
    rows = read_rows(path)
    gens, loads = classify(rows, args.state)
    write(REPO / "batches" / args.scope / "harvest", gens, loads, len(rows), args.state)
    print(f"{len(rows)} rows, {len(gens)} generators, {len(loads)} large loads in {args.state}")


if __name__ == "__main__":
    main()
