"""
Read the ISO New England interconnection queue for one state (scope us-ri; written so Maine and New Hampshire can reuse it).

pull_queues.py has no ISO-NE reader. Two public sources, no sign-in (checked 2026-12-10):
  1. The cluster queue file https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx
     (sheet "Public Queue", two header rows, 47 rows on 2026-12-10, only requests in the 2026 customer engagement window).
  2. The IRTT public report https://irtt.iso-ne.com/reports/external (an ASP.NET page that sets a cookie and redirects once; a
     plain curl follows it with a cookie jar, harvest_lib.get does not). One 3.6 MB table of 1,750 requests, every queue position
     since 1996 with status (Status: A active, C commercial, W withdrawn), fuel type, MW, county, state, dates.

    python scopes/us-ri/isone_queue.py --state RI
    python scopes/us-ri/isone_queue.py --state ME --offline     # reuse the saved page

Writes scopes/us-<st>/work/isone_queue_<st>.json and .md: every row of the state, the live gas, oil or fuel-not-shown requests
first (what pull_queues.py would list as needs_answer), then the rest. Batteries are listed but never staged.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import REPO, log_download  # noqa: E402

IRTT = "https://irtt.iso-ne.com/reports/external"
COLS = ["cluster", "qp", "updated", "type", "requested", "name", "unit", "fuel", "net_mw", "summer_mw", "winter_mw", "county", "state", "op_date",
        "sync_date", "wd_date", "poi", "serv", "sis", "i39", "to_report", "dev", "zone", "fs", "sis2", "os", "fac", "ia", "project_status", "status", "jurisdiction"]
GAS_OIL = re.compile(r"\b(NG|DFO|RFO|OIL|N/A|WO|UR)\b|FO\d", re.I)   # fuel codes: gas, distillate, residual, oil, unknown
LIVE = {"A"}   # IRTT Project Status: A active; C commercial (built); W withdrawn


def parse_irtt(page):
    """The IRTT report HTML -> [dict per request], using the 31-cell data rows (the first is the header)."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cells = [re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) == len(COLS) and cells[1] != "QP":
            rows.append(dict(zip(COLS, cells)))
    return rows


def fetch(path):
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"})
    r = s.get(IRTT, timeout=300)
    if r.status_code != 200 or "IRTT" not in r.text[:5000]:
        r = s.get(IRTT, timeout=300)   # the first answer is the cookie redirect
    if r.status_code != 200:
        raise SystemExit(f"IRTT not read (status {r.status_code})")
    path.write_text(r.text, encoding="utf-8")
    log_download(path, IRTT, "isone_queue: IRTT public report")
    return r.text


def needs_answer(row):
    """A live or just-built request that is gas, oil or fuel not shown (storage and renewables are not)."""
    return bool(GAS_OIL.search(row["fuel"] or "")) and row["status"] in LIVE | {"C"} and not row["wd_date"]


def write(rows, st, out_dir, stamp):
    mine = [r for r in rows if r["state"] == st]
    live = [r for r in mine if needs_answer(r) and r["status"] in LIVE]
    built_recent = [r for r in mine if needs_answer(r) and r["status"] == "C" and (r["op_date"][-4:] or "0") >= "2020"]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"isone_queue_{st.lower()}.json").write_text(json.dumps({"stamp": stamp, "source": IRTT, "state": st, "rows": mine, "needs_answer": live,
                                                                       "recently_built_gas": built_recent}, indent=1), encoding="utf-8")
    fmt = lambda r: (f"- QP {r['qp']} {r['name']}: {r['fuel']} {r['unit']}, {r['summer_mw'] or r['net_mw'] or '?'} MW summer, {r['county']} County, status {r['status']}, "  # noqa: E731
                     f"requested {r['requested']}, op date {r['op_date']}, withdrawn {r['wd_date'] or 'no'}, point {r['poi'][:90]}")
    L = [f"# ISO New England queue, {st}, read {stamp}", "", f"{len(mine)} requests for {st} in the IRTT public report ({IRTT}). Batteries are listed but never staged.", "",
         "## Live gas, oil or fuel-not-shown requests (every one is answered in coverage.json under queues)", ""] + ([fmt(r) for r in live] or ["None."])
    L += ["", "## Gas or oil requests built since 2020 (check against GEM)", ""] + ([fmt(r) for r in built_recent] or ["None."])
    L += ["", "## All other requests", ""] + [fmt(r) for r in mine if r not in live and r not in built_recent]
    (out_dir / f"isone_queue_{st.lower()}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return mine, live, built_recent


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--state", required=True, help="two-letter state: RI, ME, NH, CT, MA, VT")
    ap.add_argument("--offline", action="store_true", help="reuse the saved page")
    args = ap.parse_args()
    st = args.state.upper()
    work = REPO / "scopes" / f"us-{st.lower()}" / "work"
    work.mkdir(parents=True, exist_ok=True)
    saved = work / "irtt_external.html"
    page = saved.read_text(encoding="utf-8") if args.offline and saved.exists() else fetch(saved)
    mine, live, built = write(parse_irtt(page), st, work, time.strftime("%Y-%m-%d"))
    print(f"{len(mine)} requests for {st}; {len(live)} live gas, oil or fuel-not-shown; {len(built)} built since 2020")


if __name__ == "__main__":
    main()
