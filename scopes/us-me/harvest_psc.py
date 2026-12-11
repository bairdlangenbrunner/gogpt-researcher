"""
Harvest Maine Public Utilities Commission (MPUC) cases before a research sweep (scope us-me).

The MPUC keeps every case in its Case and Document Management system (CQM, https://mpuc-cms.maine.gov/CQM.Public.WebUI/). It is an
ASP.NET WebForms site with no sign-in for readers. What was found on 2026-12-10:

  1. Case list. GET Common/AdvanceSearch.aspx?MC=1&FRM=0&SDF=MM/DD/YYYY returns the grid of every case started on or after the date
     (case number, type, utility, subtype, status, start date, title, industry type), 20 a page, newest first. The "Next" link is a
     postback (LnkNext) with the page's hidden fields. The search form's own title field does not filter, so the list is walked and
     filtered here.
  2. Case page. GET Common/CaseMaster.aspx?CaseNumber=YYYY-NNNNN shows the title, utility, start date and the filings table (item,
     date, description, filing party, filed by, attachment count); each filing opens MatterManagement/MatterFilingItem.aspx?
     FilingSeq=N&CaseNumber=... which lists the document titles.
  3. Documents. A document opens through a popup (OpenDocument, ViewDoc.aspx) that returned an empty page to curl, a session and the
     Chrome page load on 2026-12-10, so documents are not downloaded here. The case and filing addresses are citable and the sweep
     opens the documents in the browser step (see the human wall in coverage.json).

Maine has no central siting certificate for generation. Large gas plants go to DEP (air license, site law) and the Commission sees
generation through requests for approval, advisory rulings, contracts and long-term procurements, so the case list is read for those
and for large-load and data center proceedings (2026-00142 is the data center inquiry).

Steps:
  1. Walk the case list from --since (default 2025-01-01) and keep the cases whose title or type looks like generation, a large load,
     a power purchase or a plant owner of the scope; always keep the SEEDS.
  2. Read each kept case page (filings table) and the filing item of the newest --docs filings (document titles).
  3. Match every case to the scope's GEM plants and write batches/us-me/harvest/psc_dockets.json (the shared shape build_state_brief.py
     reads) and psc_dockets.md.

Offline: `python scopes/us-me/harvest_psc.py --match-only` rebuilds the json and md from the saved json, no network.
A full run walks about 40 list pages and reads about 60 cases and 150 filings, under 20 minutes.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, clean, clean_ws  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-me"
STATE = "Maine"
BASE = "https://mpuc-cms.maine.gov/CQM.Public.WebUI/"
LIST_URL = BASE + "Common/AdvanceSearch.aspx?MC=1&FRM=0&SDF={since}"
CASE_URL = BASE + "Common/CaseMaster.aspx?CaseNumber={n}"
FILING_URL = BASE + "MatterManagement/MatterFilingItem.aspx?FilingSeq={seq}&CaseNumber={n}"
NEXT_TARGET = "ctl00$GridPlaceHolder$grdSearchedMatter$LnkNext"
SEEDS = {"2026-00142": "Informal investigation of data center impacts and rate safeguards"}
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

GEN = re.compile(r"generat|power plant|energy center|peak|combustion|turbine|cogeneration|combined cycle|biomass|data cent|large load|large-load|"
                 r"emergency|backup|natural gas|\bMW\b|megawatt|power purchase|long-term contract|resource adequacy|capacity|interconnect|"
                 r"advisory ruling|chapter 324|reliability|procurement|request for proposal|rps eligib|bucksport|rumford|westbrook|wyman|"
                 r"casco bay|androscoggin|jgt2|sentinel|jay\b", re.I)
SKIP = re.compile(r"water|wastewater|sewer|telecommunications|eligible telecommunications|payphone|broadband|propane|taxi", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|turbine|combined cycle|peak|cogeneration|emergency|backup|data cent|biomass|large load", re.I)
# GEM plant name -> pattern for a case title or utility name
PLANT_RX = {
    "Androscoggin energy center": r"androscoggin energy|jgt2|pixelle|sentinel data|jay (?:data|mill)",
    "Bucksport Generation power station": r"bucksport generation|bucksport mill|jera",
    "Maine Independence power station": r"casco bay energy|maine independence",
    "Rumford power station": r"rumford power",
    "Westbrook energy center power plant": r"westbrook energy",
    "William F Wyman Hybrid power station": r"wyman|fpl energy",
}


# ---------------------------------------------------------------- parsers ---

def _cells(row):
    return [clean_ws(clean(c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]


def parse_case_list(page):
    """One page of the case grid -> [{docket, type, utility, subtype, status, filed, title, industry, url}]."""
    out = []
    for m in re.finditer(r'<tr class="t_grid_datain(?:alt)?"[^>]*>(.*?)</tr>', page, re.S):
        c = _cells(m.group(1))
        if len(c) < 7 or not re.match(r"\d{4}-\d{5}$", c[0]):
            continue
        out.append({"docket": c[0], "type": c[1], "utility": c[2], "subtype": c[3], "status": c[4], "filed": us_date(c[5]), "title": c[6],
                    "industry": c[7] if len(c) > 7 else "", "url": CASE_URL.format(n=c[0])})
    return out


def us_date(s):
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def hidden_fields(page):
    return {m.group(1): htmllib.unescape(m.group(2)) for m in re.finditer(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', page)}


def has_next(page):
    return "LnkNext" in page


def parse_case_page(page, number):
    """The case master page -> {title, utility, subtype, filed, filer, filings:[{item, date, description, party, filed_by, docs, seq, url}]}."""
    def span(name):
        m = re.search(rf'<span id="ctl00_GridPlaceHolder_{name}">([^<]*)</span>', page)
        return clean_ws(htmllib.unescape(m.group(1))) if m else ""
    filings = []
    for m in re.finditer(r'<tr class="t_grid_datain(?:alt)?"[^>]*>\s*<td[^>]*><a [^>]*lnkFilingNumber[^>]*FilingSeq=(\d+)[^>]*>(\d+)</a></td>(.*?)</tr>', page, re.S):
        seq, item, rest = m.groups()
        c = _cells(rest)
        if len(c) < 5:
            continue
        filings.append({"item": int(item), "date": us_date(c[0]), "description": c[1], "party": c[2], "filed_by": c[3],
                        "docs": int(c[4]) if c[4].isdigit() else 0, "seq": seq, "url": FILING_URL.format(seq=seq, n=number)})
    return {"title": span("lblCaseTitle"), "utility": span("lblPertainingCompany"), "subtype": span("lblValueUtly"), "filed": us_date(span("lblStartDate")),
            "filer": span("lblInitiatingFiler"), "filings": filings}


def parse_filing_page(page):
    """A filing item page -> [{title, ext, name}] for each attached document (the popup address is not downloadable, see the module doc)."""
    out = []
    for m in re.finditer(r"OpenDocument&#39;,&#39;(.*?)&#39;,&#39;ArchivedDocTitle&#39;\);\">(.*?)</a>", page, re.S):
        q = htmllib.unescape(m.group(1))
        ext = re.search(r"DocExt=(\w+)", q)
        name = re.search(r"DocName=(.*)$", q)
        out.append({"title": clean_ws(clean(m.group(2))), "ext": ext.group(1) if ext else "", "name": name.group(1) if name else ""})
    return out


# ------------------------------------------------------------------ read ---

class Session:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update(UA)

    def get(self, url):
        for i in range(3):
            try:
                r = self.s.get(url, timeout=120)
                if r.status_code == 200:
                    return r
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        return None

    def post(self, url, data):
        for i in range(3):
            try:
                r = self.s.post(url, data=data, timeout=120)
                if r.status_code == 200:
                    return r
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        return None


def walk_case_list(sess, since, max_pages=80, floor=""):
    """Every case started on or after `since` (YYYY-MM-DD), newest first, by the grid's Next postback."""
    y, m, d = since.split("-")
    r = sess.get(LIST_URL.format(since=f"{m}/{d}/{y}"))
    rows, seen = [], set()
    for _ in range(max_pages):
        if r is None:
            break
        got = [x for x in parse_case_list(r.text) if x["docket"] not in seen]
        if not got:
            break
        seen.update(x["docket"] for x in got)
        rows += got
        if not has_next(r.text):
            break
        data = hidden_fields(r.text)
        data["__EVENTTARGET"] = NEXT_TARGET
        r = sess.post(r.url, data)
    return rows


def is_key(d):
    t = f"{d.get('title', '')} {d.get('utility', '')} {d.get('subtype', '')}"
    if d.get("seed") or d["docket"] in SEEDS:
        return True
    if SKIP.search(d.get("industry", "")) and not GAS_WORDS.search(t):
        return False
    return bool(GEN.search(t))


def match_docket(plant, d, rules=None):
    rx = (rules or {}).get(plant["id"], {}).get("rx")
    head = f"{d.get('title', '')} {d.get('utility', '')} {d.get('seed', '')}"
    if rx and re.search(rx, head, re.I):
        return "plant name or owner in the case title or utility"
    return None


def plant_rules(plants):
    return L.resolve_rules(plants, dict(PLANT_RX))


def docket_record(rec, cache=None):
    d = dict(rec)
    d.setdefault("facts", {})
    d.setdefault("filings", [])
    d["text_blob"] = " ".join([d.get("title", ""), d.get("utility", "")] + [f["label"] for f in d["filings"]])
    return d


def read_case(sess, rec, docs):
    n = rec["docket"]
    r = sess.get(CASE_URL.format(n=n))
    rec = dict(rec)
    rec["filings"] = []
    if r is None:
        rec["state"] = "case page not read"
        return rec
    cp = parse_case_page(r.text, n)
    rec["title"] = cp["title"] or rec.get("title", "")
    rec["utility"] = cp["utility"] or rec.get("utility", "")
    rec["filed"] = cp["filed"] or rec.get("filed", "")
    rec["filing_count"] = len(cp["filings"])
    for f in sorted(cp["filings"], key=lambda x: -x["item"]):
        item = {"label": f"item {f['item']}, {f['date']}, {f['description'][:140]}, filed by {f['party']}", "url": f["url"], "state": "filing listed"}
        if len(rec["filings"]) < docs and f["docs"]:
            fr = sess.get(f["url"])
            if fr is not None:
                names = [d["title"] for d in parse_filing_page(fr.text)]
                item["label"] += f" ({'; '.join(names)[:200]})" if names else ""
                item["state"] = "filing page read, documents open only in the browser"
        rec["filings"].append(item)
    return rec


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    rules = plant_rules(plants)
    return L.write_psc(hv, "Maine Public Utilities Commission cases", since, dockets, plants, stamp,
                       lambda p, d: match_docket(p, d, rules), is_key, harvested)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2025-01-01", help="walk cases started on or after this date")
    ap.add_argument("--docs", type=int, default=3, help="filing pages read per case (document titles)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many cases (smoke run)")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json, no network")
    args = ap.parse_args()
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d) for d in saved.get("dockets") or []]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched")
        return
    sess = Session()
    rows = walk_case_list(sess, args.since)
    L.log(f"{len(rows)} cases listed since {args.since}")
    by_no = {r["docket"]: r for r in rows}
    for n, why in SEEDS.items():
        by_no.setdefault(n, {"docket": n, "type": "", "utility": "", "subtype": "", "status": "", "filed": "", "title": why, "industry": "", "url": CASE_URL.format(n=n)})
        by_no[n]["seed"] = why
    rules = plant_rules(plants)
    want = [d for d in by_no.values() if is_key(d) or any(match_docket(p, d, rules) for p in plants)]
    L.log(f"{len(want)} cases kept")
    if args.limit:
        want = want[: args.limit]
    records = []
    for d in sorted(want, key=lambda x: x["docket"], reverse=True):
        records.append(read_case(sess, d, args.docs))
        L.log(f"{d['docket']}: {d['title'][:80]}")
    dockets = [docket_record(r) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    L.log(f"{sum(1 for v in by_plant.values() if v)} plants with cases; {len(unmatched)} unmatched generation cases")
    L.log("done")


if __name__ == "__main__":
    main()
