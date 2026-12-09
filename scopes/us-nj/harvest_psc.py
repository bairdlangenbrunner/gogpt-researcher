"""
Harvest New Jersey Board of Public Utilities (BPU) dockets before a research sweep (scope us-nj).

New Jersey is a restructured state: the utilities (PSE&G, JCP&L, Atlantic City Electric, Rockland Electric) own no large
generation and the Board does not site power plants (siting is local zoning plus the air permit). What does reach the Board is
generation-adjacent: the Energy Master Plan, resource adequacy and large load (data center) tariff dockets, solar and storage
programs, nuclear and offshore wind orders, and the occasional utility petition about a plant or a fuel cell. What was found
on 2026-12-09:

  1. The Public Document Search, https://publicaccess.bpu.state.nj.us/Search.aspx, is an ASP.NET WebForms page that answers
     without a login when read with curl_cffi (a Chrome fingerprint); plain requests and curl are redirected or blocked by Imperva.
     POST the form with the page's own hidden fields (__VIEWSTATE and the others) and the radio value:
       Keyword  -> SearchDocResults.aspx: every document whose text holds the words (docket, title, folder, date, a text fragment).
       DocumentTitle, PartyName, CaseNumber -> the same page or SearchResults.aspx (one row per docket, 30 a page).
  2. CaseSummary.aspx?case_id=<id> gives the docket number, open date, status, caption and the first documents.
  3. DocumentHandler.ashx?document_id=<id> serves the filed PDF with no login.

Steps:
  1. Run every search word (plants, owners, project words) through the keyword search, keep the hits posted on or after --since,
     group them by docket (case id).
  2. Read the case page of every docket with a hit or a seed.
  3. Download up to --docs PDFs of each docket that is about generation, a plant, resource adequacy or a large load (the
     application, order, petition and notice first), into scopes/us-nj/work/psc/<docket>/, extract text with pdftotext and keep
     the megawatt, equipment, in-service and retirement lines. The cap keeps a full run under about an hour.
  4. Match every docket to the scope's GEM plants and write batches/us-nj/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads: dockets with docket, utility, filed, title, facts and matched, by_plant, unmatched_generation)
     and psc_dockets.md.

Offline: `python scopes/us-nj/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts
under scopes/us-nj/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

SCOPE = "us-nj"
STATE = "New Jersey"
BASE = "https://publicaccess.bpu.state.nj.us/"

# Dockets known on 2026-12-09, read whether or not a search finds them. Keys are case ids; values say why.
SEEDS = {
    "2114623": "Data Center Fair Share Act implementation (EO26080463): large data center tariffs, comments through 2026-12-08",
}
# Search words: a phrase the document text is likely to hold.
TERMS = [
    "Bayonne Energy Center", "Bergen Generating", "Camden Plant Holding", "Clayville", "Cumberland Energy Center",
    "Deepwater", "Eagle Point Power", "Gilbert Generating", "Howard Down", "Linden Cogeneration", "Linden Generating",
    "Mickleton", "Middlesex Energy Center", "Lakewood Cogeneration", "Ocean Peaking", "Newark Bay Cogeneration",
    "Newark Energy Center", "Burlington Generating", "Essex Generating", "Kearny Generating", "Sewaren", "Parlin",
    "Pedricktown", "Red Oak Power", "Sayreville Cogeneration", "Sherman Avenue", "West Deptford Energy", "Woodbridge Energy Center",
    "peaker", "combustion turbine", "natural gas-fired", "combined cycle", "generating station", "resource adequacy",
    "Energy Master Plan", "data center", "Data Center Fair Share", "large load", "behind-the-meter", "fuel cell", "Bloom Energy",
    "DataOne", "Vineland Municipal Electric", "deactivation", "capacity auction", "reliability must run", "nuclear", "Salem Hope Creek",
    "State Agreement Approach", "dispatchable", "Garden State Energy Storage", "Forked River", "Gibbstown",
]
KEEP_DOC = re.compile(r"petition|order|application|notice|letter|comment|report|plan|testimony|exhibit|agenda|tariff|filing|rfp|"
                      r"straw|study|memo", re.I)
MIN_DATE = "2022-01-01"


def log(msg):
    print(msg, flush=True)


# --------------------------------------------------------------- network ---

def session():
    from curl_cffi import requests as cr
    return cr.Session(impersonate="chrome")


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def search(s, kind, text, tries=3):
    """POST one search and return the result page HTML ('' after three failures)."""
    last = ""
    for i in range(tries):
        try:
            t = s.get(BASE + "Search.aspx", timeout=60).text

            def hid(n):
                m = re.search(r'name="%s"[^>]*value="([^"]*)"' % re.escape(n), t)
                return m.group(1) if m else ""
            d = {k: hid(k) for k in ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__VIEWSTATEENCRYPTED", "__EVENTVALIDATION")}
            d.update({"ctl00$ContentPlaceHolder1$searchFilter$searchType": kind,
                      "ctl00$ContentPlaceHolder1$searchFilter$SearchText": text,
                      "ctl00$ContentPlaceHolder1$searchFilter$btnSearch": "Search"})
            r = s.post(BASE + "Search.aspx", data=d, timeout=90)
            if r.status_code == 200 and "Incapsula" not in r.text[:3000]:
                return r.text
            last = f"status {r.status_code}"
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(BASE + "Search.aspx", "000", f"keyword search '{text}' failed three times: {last}")
    return ""


def parse_doc_results(html):
    """Rows of the keyword result table: case id, docket, document id, title, folder, posted date, fragment."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cid = re.search(r"CaseSummary\.aspx\?case_id=(\d+)", tr)
        did = re.search(r"DocumentHandler\.ashx\?document_id=(\d+)", tr)
        if not (cid and did):
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 6:
            continue
        rows.append({"case_id": cid.group(1), "docket": clean_ws(clean(tds[0])), "document_id": did.group(1),
                     "title": clean_ws(clean(tds[1])), "folder": clean_ws(clean(tds[2])), "date": us_date(clean_ws(clean(tds[5]))),
                     "fragment": clean_ws(clean(tds[6]))[:300] if len(tds) > 6 else ""})
    return rows


def parse_case(html):
    """Docket number, open date, status, caption and the documents listed on one case page."""
    text = clean(html)
    cap = re.search(r"Case Caption\s*:\s*(.*?)\s*Documents Parties", text)
    num = re.search(r"Docket #\s*:\s*(\S+)", text)
    opened = re.search(r"Open Date\s*:\s*(\d\d/\d\d/\d{4})", text)
    status = re.search(r"Case Status\s*:\s*(.*?)\s*(?:Last Update|Case Caption)", text)
    docs = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        did = re.search(r"DocumentHandler\.ashx\?document_id=(\d+)", tr)
        if not did:
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) >= 6:
            docs.append({"document_id": did.group(1), "title": clean_ws(clean(tds[1])), "folder": clean_ws(clean(tds[2])),
                         "date": us_date(clean_ws(clean(tds[5])))})
    return {"docket": num.group(1) if num else "", "opened": us_date(opened.group(1)) if opened else "",
            "status": clean_ws(status.group(1)) if status else "", "title": clean_ws(cap.group(1)) if cap else "", "docs": docs}


def case_page(s, case_id):
    for i in range(3):
        try:
            r = s.get(f"{BASE}CaseSummary.aspx?case_id={case_id}", timeout=90)
            if r.status_code == 200 and "Case Caption" in r.text:
                return parse_case(r.text)
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * (i + 1))
    report_failure(f"{BASE}CaseSummary.aspx?case_id={case_id}", "000", "case page failed three times")
    return None


def save_pdf(s, doc_id, path):
    """Download one filed PDF into the cache (reused on a later run); True when a PDF is on disk."""
    if path.exists():
        return True
    url = f"{BASE}DocumentHandler.ashx?document_id={doc_id}"
    for i in range(3):
        try:
            r = s.get(url, timeout=240)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_psc: BPU filed PDF")
                return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * (i + 1))
    return False


def read_docket(s, rec, cache, docs_limit):
    """Download and read the filings that matter in one docket (newest of the keyword hits first, then the first filings)."""
    folder = cache / lib.slug(rec["case_id"])
    folder.mkdir(parents=True, exist_ok=True)
    todo = [d for d in rec["docs"] if KEEP_DOC.search(d["title"] + " " + d["folder"])]
    todo = sorted(todo, key=lambda d: d["date"], reverse=True)[:docs_limit]
    out = []
    for d in todo:
        path = folder / f"{d['document_id']}.pdf"
        ok = save_pdf(s, d["document_id"], path)
        text = ""
        if ok:
            text = lib.pdf_text(path)
            t = path.with_suffix(".txt")
            t.write_text(text, encoding="utf-8")
            log_download(t, f"{BASE}DocumentHandler.ashx?document_id={d['document_id']}", "harvest_psc: text of the saved PDF")
        out.append({"description": d["title"][:200], "folder": d["folder"], "date": d["date"], "id": d["document_id"],
                    "url": f"{BASE}DocumentHandler.ashx?document_id={d['document_id']}", "file": f"{d['document_id']}.txt" if ok else "",
                    "state": "read" if text.strip() else ("saved, no text layer" if ok else "not downloaded"),
                    "facts": lib.doc_facts(text) if text.strip() else {}})
    return out


def make_record(case_id, info, hits, terms):
    d = {"docket": f"{info['docket'] or case_id}".rstrip("-") + ("" if info["docket"] else ""), "case_id": case_id, "utility": "",
         "filed": info["opened"], "title": info["title"], "status": info["status"], "url": f"{BASE}CaseSummary.aspx?case_id={case_id}",
         "terms": sorted(terms), "terms_hold_plant_name": True, "seed": SEEDS.get(case_id, ""), "docs": info["docs"][:60],
         "hits": [{"title": h["title"], "date": h["date"], "document_id": h["document_id"], "fragment": h["fragment"]} for h in hits[:8]]}
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default=MIN_DATE, help="keep documents posted on or after this date")
    ap.add_argument("--docs", type=int, default=5, help="filings read per docket")
    ap.add_argument("--max-dockets", type=int, default=60, help="dockets read in full (the rest are listed only)")
    ap.add_argument("--terms", help="comma-separated search words instead of the built-in list")
    ap.add_argument("--no-docs", action="store_true", help="dockets and hits only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    terms = [t.strip() for t in args.terms.split(",")] if args.terms else TERMS
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, "New Jersey Board of Public Utilities", saved.get("since", args.since), saved.get("terms") or terms,
                                                    dockets, plants, pats, time.strftime("%Y-%m-%d"), set(SEEDS.values()), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    s = session()
    hits = {}
    for t in terms:
        rows = parse_doc_results(search(s, "Keyword", t))
        new = 0
        for r in rows:
            if r["date"] and r["date"] < args.since:
                continue
            h = hits.setdefault(r["case_id"], {"terms": set(), "rows": []})
            h["terms"].add(t)
            if r["document_id"] not in {x["document_id"] for x in h["rows"]}:
                h["rows"].append(r)
                new += 1
        log(f"{t}: {len(rows)} rows, {new} kept")
    for cid in SEEDS:
        hits.setdefault(cid, {"terms": set(), "rows": []})

    dockets = []
    for n, (cid, h) in enumerate(sorted(hits.items())):
        info = case_page(s, cid)
        if not info:
            dockets.append({"docket": cid, "case_id": cid, "error": "case page not read after three tries", "terms": sorted(h["terms"])})
            continue
        rec = make_record(cid, info, h["rows"], h["terms"])
        power = bool(lib.GEN_STYLE.search(rec["title"] + " " + " ".join(x["title"] for x in h["rows"]))) or cid in SEEDS
        if power and not args.no_docs and n < args.max_dockets:
            rec["filings"] = read_docket(s, {"case_id": cid, "docs": info["docs"]}, cache, args.docs)
        dockets.append(lib.docket_record(rec, cache))
        log(f"{rec['docket']}: {rec['title'][:90]} ({'power' if power else 'other'})")
    by_plant, unmatched = lib.write_psc_outputs(hv, "New Jersey Board of Public Utilities", args.since, terms, dockets, plants, pats,
                                                time.strftime("%Y-%m-%d"), set(SEEDS.values()))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


# Hand-checked name patterns that replace the automatic ones (the automatic pattern is the plant name without generic words).
PLANT_EXTRA = {
    "L100000402215": [r"\bkearny\b"],
    "L100000402216": [r"\blinden gener", r"psegfp linden|pseg fossil.{0,20}linden"],
    "L100000402481": [r"linden cogen", r"cogen tech"],
    "L100000402217": [r"\bsewaren\b"],
    "L100000401743": [r"bayonne energy"],
    "L100000402212": [r"bergen gener"],
    "L100000402213": [r"burlington gener"],
    "L100000401603": [r"red oak"],
    "L100000402367": [r"west deptford energy"],
    "L100000402387": [r"woodbridge energy"],
    "L100000401585": [r"newark energy cent"],
    "L100000401813": [r"clayville"],
    "L100000401814": [r"howard (m\.? )?down"],
    "L100000401772": [r"sherman av"],
}


if __name__ == "__main__":
    main()
