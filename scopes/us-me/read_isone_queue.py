"""
Read the ISO New England public interconnection queue for Maine (scope us-me). pull_queues.py has no ISO-NE reader, so this lists what
the settings file says is read by hand.

The file is https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx (no sign-in), sheet
"Public Queue", header on row 3 (STATUS, CLUSTER, REQUESTED, QUEUE POSTION, PROJECT TYPE, SERVICE TYPE, ..., FUEL TYPE, MW columns,
COUNTY, STATE, LOAD ZONE, INTERCONNECTION LOCATION, ..., dates). On 2026-12-10 Maine held 16 requests: solar, wind and batteries only.

    python scopes/us-me/read_isone_queue.py [--state ME] [--file saved.xlsx]

Writes scopes/us-me/work/queue_me.json and .md under the scope folder (gitignored) and the download log entry. `needs_answer` lists every
request that is not solar, wind, battery, hydro or an elective transmission upgrade, so a gas, oil, biomass or unknown fuel request is
answered in coverage.json under `queues` as "market ISO-NE <queue position>". Batteries are never staged (CLAUDE.md).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import scope_work  # noqa: E402
from harvest_lib import REPO, log_download  # noqa: E402

URL = "https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
NOT_THERMAL = {"SUN", "WND", "BAT", "WAT", "N/A", "HYD", "SOL"}


def parse_queue(rows, state="ME"):
    """rows: the sheet's rows as tuples. Returns [{queue_position, status, cluster, type, fuel, mw_summer, county, location, in_service}]."""
    hdr = next((i for i, r in enumerate(rows[:10]) if r and any(c and str(c).strip().upper() == "STATE" for c in r)), None)
    if hdr is None:
        return []
    H = [str(c).strip().upper() if c else "" for c in rows[hdr]]
    ix = {k: H.index(k) for k in ("STATE", "FUEL TYPE", "QUEUE POSTION", "COUNTY") if k in H}
    if len(ix) < 4:
        return []
    def col(r, name):
        return r[H.index(name)] if name in H and H.index(name) < len(r) else None
    out = []
    for r in rows[hdr + 1:]:
        if not r or str(r[ix["STATE"]] or "").strip().upper() != state:
            continue
        out.append({"queue_position": col(r, "QUEUE POSTION"), "status": col(r, "STATUS"), "cluster": col(r, "CLUSTER"), "type": col(r, "PROJECT TYPE"),
                    "facility_type": col(r, "GENERATING FACILITY TYPE"), "fuel": col(r, "FUEL TYPE"), "mw_summer": col(r, "REQUESTED NET SUMMER NR/NI MW"),
                    "mw_capacity": col(r, "REQUESTED NET SUMMER CNR/CNI MW"), "county": col(r, "COUNTY"),
                    "location": col(r, "INTERCONNECTION LOCATION"), "in_service": str(col(r, "IN SERVICE DATE") or "")[:10]})
    return out


def needs_answer(entries):
    return [e for e in entries if str(e["fuel"] or "").strip().upper() not in NOT_THERMAL and str(e["type"] or "").upper() != "ETU"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default="us-me")
    ap.add_argument("--state", default="ME")
    ap.add_argument("--file", help="a saved copy of the workbook (offline)")
    args = ap.parse_args()
    import openpyxl
    folder = scope_work(args.scope)
    folder.mkdir(parents=True, exist_ok=True)
    path = Path(args.file) if args.file else folder / "isone_public_queue.xlsx"
    if not args.file:
        r = requests.get(URL, headers=UA, timeout=300)
        r.raise_for_status()
        path.write_bytes(r.content)
        log_download(path, URL, "read_isone_queue: ISO-NE public queue workbook")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb["Public Queue"].iter_rows(values_only=True))
    entries = parse_queue(rows, args.state)
    need = needs_answer(entries)
    data = {"read": time.strftime("%Y-%m-%d"), "source": URL, "state": args.state, "entries": entries, "needs_answer": need}
    (folder / f"queue_{args.state.lower()}.json").write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
    lines = [f"# ISO-NE public queue, {args.state}, read {data['read']}", "", f"{len(entries)} requests, {len(need)} need an answer (not solar, wind, battery or hydro).", ""]
    lines += [f"- {e['queue_position']} {e['status']} {e['fuel']} {e['mw_summer']} MW, {e['county']} County, {e['location']}, in service {e['in_service']}" for e in entries]
    (folder / f"queue_{args.state.lower()}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(entries)} requests, {len(need)} need an answer")


if __name__ == "__main__":
    main()
