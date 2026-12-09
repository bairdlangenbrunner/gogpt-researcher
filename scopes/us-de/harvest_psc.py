"""
Harvest Delaware Public Service Commission (PSC) dockets before a research sweep (scope us-de).

The commission's DelaFile docket system, https://delafile.delaware.gov/, answers without a login when read with curl_cffi (a Chrome
fingerprint). Delaware has no state power plant siting board for gas plants: the PSC sees Delmarva Power's integrated resource plan,
its fuel cell tariff (Bloom Energy), standard offer service supply, renewable portfolio filings, large-load and data center tariffs,
and the Energy Facility (certificate) dockets. What was found on 2026-12-09:

  1. Docket search. GET AdvancedSearch/AdvancedSearchDocket.aspx, then POST the same page with its hidden fields, the From Date
     (txt_DcktFromDate, mm/dd/yyyy), the utility type (drpDcktUtilitType: 3 Electric, 16 Community Energy Facility, 7 Renewable,
     6 Other) and the Search button. The reply holds page 1 (10 dockets) and hdnTotalPageCount.
  2. More pages. POST AdvancedSearch/AdvancedSearchDocket.aspx/GetDockets as JSON {"pageIndex": n, "pageCount": N} on the same
     session; the answer is {"d": "<NewDataSet><Dockets>...</Dockets>...</NewDataSet>"} with MatterID, MatterNo, DocketCaption, FilingDate,
     DocketStatus, UtilityDesc, CompanyName, DocketName and DocketSubName.
  3. Docket sheet. GET CaseManagement/DocketSheet.aspx?MatterNo=<no>&MatterId=<guid>&Type=Docket&ViewDocketPage=ViewDocketPage&Search=Y lists
     every filed document (type, received date, filer, description) and an attachment link ViewFileNetDocument.aspx?Id=<guid>&Type=Docket.
  4. Document. GET CaseManagement/ViewFileNetDocument.aspx?Id=<guid>&Type=Docket on the same session serves the PDF (the docket sheet
     page must be read first on that session).

Steps:
  1. Read every Electric, Community Energy Facility and Renewable docket filed on or after --since (default 2024-01-01).
  2. Keep the dockets whose caption is about generation, a plant, a resource plan, a fuel cell, a large load or a data center, and the seeds.
  3. Read the docket sheet of each, download up to --docs documents (the application, order, testimony and plan first), extract the
     text with pdftotext and keep megawatt, equipment, in-service and retirement lines.
  4. Match every docket to the scope's GEM plants and write batches/us-de/harvest/psc_dockets.json (the shared list shape build_state_brief.py
     reads) and psc_dockets.md.

Offline: `python scopes/us-de/harvest_psc.py --match-only` rebuilds the json and md from the saved json and saved filing texts under
scopes/us-de/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

SCOPE = "us-de"
STATE = "Delaware"
BASE = "https://delafile.delaware.gov/"
SEARCH = BASE + "AdvancedSearch/AdvancedSearchDocket.aspx"
UTILITY_TYPES = {"3": "Electric", "16": "Community Energy Facility", "7": "Renewable"}
# Dockets known on 2026-12-09, read whether or not the caption looks like generation. Keys are docket numbers.
SEEDS = {
    "25-0484": "Delmarva Power qualified fuel cell provider project tariff (Bloom Energy fuel cell, compliance filing)",
}
KEEP_DOC = re.compile(r"application|order|testimony|plan|report|petition|notice|memo|comment|exhibit|filing|tariff|rfp|study|response", re.I)
WANT_CAPTION = re.compile(r"generat|power plant|resource plan|integrated resource|fuel cell|large load|data cent|energy facility|"
                          r"interconnect|capacity|retire|peaking|combustion|natural gas|bloom|self-generation|demand response|"
                          r"offshore|energy storage|battery|load flexib|electric integrated|reliab", re.I)


def log(msg):
    print(msg, flush=True)


def session():
    from curl_cffi import requests as cr
    return cr.Session(impersonate="chrome")


def hidden(t, name):
    m = re.search(r'name="%s"[^>]*value="([^"]*)"' % re.escape(name), t)
    return m.group(1) if m else ""


def parse_first_page(html):
    """Rows of the first result page: matter id, docket, caption, company, type, utility, filing date, status."""
    rows = []
    for tr in re.findall(r'<tr class="(?:alt)?rowstyle">(.*?)</tr>', html, re.S):
        mid = re.search(r'class="hide Data1">([^<]+)<', tr)
        no = re.search(r'class="hide Data9">([^<]+)<', tr)
        if not (mid and no):
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        cells = [clean_ws(clean(x)) for x in tds]
        if len(cells) < 11:
            continue
        rows.append({"matter_id": mid.group(1).strip(), "docket": no.group(1).strip(), "caption": cells[4], "company": cells[5],
                     "type": cells[6], "utility": cells[7], "filed": us_date(cells[9]), "status": cells[10]})
    return rows


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def parse_page_xml(payload):
    """GetDockets answer -> rows (the same keys as parse_first_page)."""
    try:
        inner = json.loads(payload)["d"]
        root = ET.fromstring(inner)
    except (ValueError, KeyError, ET.ParseError):
        return []
    rows = []
    for d in root.findall("Dockets"):
        g = lambda k: clean_ws((d.findtext(k) or ""))  # noqa: E731
        rows.append({"matter_id": g("MatterID"), "docket": g("MatterNo"), "caption": g("DocketCaption"), "company": g("CompanyName"),
                     "type": g("DocketName"), "utility": g("UtilityDesc"), "filed": us_date(g("FilingDate")), "status": g("DocketStatus")})
    return rows


def read_utility(s, code, since_us):
    """Every docket of one utility type filed since a date (mm/dd/yyyy)."""
    last = ""
    for i in range(3):
        try:
            t = s.get(SEARCH, timeout=60).text
            d = {k: hidden(t, k) for k in ("__EVENTTARGET", "__EVENTARGUMENT", "__LASTFOCUS", "__VIEWSTATE", "__VIEWSTATEGENERATOR",
                                           "__VIEWSTATEENCRYPTED", "__EVENTVALIDATION", "ctl00$hdnNonSession")}
            d.update({"ctl00$cphMaster$rdbtn_Search": "0", "ctl00$cphMaster$txt_DcktFromDate": since_us, "ctl00$cphMaster$drpDcktUtilitType": code,
                      "ctl00$cphMaster$btn_DcktSearch": "Search", "ctl00$cphMaster$txt_DcktTodate": "", "ctl00$cphMaster$txtDocketNo": "",
                      "ctl00$cphMaster$txtDcktKeyword": ""})
            r = s.post(SEARCH, data=d, timeout=180)
            if r.status_code != 200:
                last = f"status {r.status_code}"
                continue
            rows = parse_first_page(r.text)
            pages = int((re.search(r'hdnTotalPageCount"[^>]*value="(\d+)"', r.text) or [0, 1])[1])
            for p in range(2, pages + 1):
                got = []
                for _ in range(3):
                    g = s.post(SEARCH + "/GetDockets", data=json.dumps({"pageIndex": p, "pageCount": pages}),
                               headers={"Content-Type": "application/json; charset=utf-8"}, timeout=120)
                    got = parse_page_xml(g.text) if g.status_code == 200 else []
                    if got:
                        break
                    time.sleep(3)
                rows += got
            return rows
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(SEARCH, "000", f"docket search for utility type {code} failed three times: {last}")
    return []


def sheet_url(row):
    return f"{BASE}CaseManagement/DocketSheet.aspx?MatterNo={row['docket']}&MatterId={row['matter_id']}&Type=Docket&ViewDocketPage=ViewDocketPage&Search=Y"


def parse_sheet(html):
    """Documents on a docket sheet: type, received date, filer, description, attachment guid."""
    docs = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        att = re.search(r"ViewFileNetDocument\.aspx\?Id=([0-9a-f-]{36})", tr)
        if not att:
            continue
        cells = [clean_ws(clean(x)) for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) < 6:
            continue
        docs.append({"guid": att.group(1), "type": cells[1], "date": us_date(cells[2]), "filer": cells[3], "org": cells[4],
                     "description": cells[5][:200]})
    return docs


def read_sheet(s, row):
    for i in range(3):
        try:
            r = s.get(sheet_url(row), timeout=90)
            if r.status_code == 200 and "Supporting Documents" in r.text:
                return parse_sheet(r.text)
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * (i + 1))
    report_failure(sheet_url(row), "000", "docket sheet failed three times")
    return None


def save_pdf(s, guid, path):
    if path.exists():
        return True
    url = f"{BASE}CaseManagement/ViewFileNetDocument.aspx?Id={guid}&Type=Docket"
    for i in range(3):
        try:
            r = s.get(url, timeout=240)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_psc: DelaFile filed PDF")
                return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(3 * (i + 1))
    return False


def read_docket(s, row, docs, cache, limit):
    folder = cache / lib.slug(row["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    todo = [d for d in docs if KEEP_DOC.search(d["type"] + " " + d["description"])]
    todo = sorted(todo, key=lambda d: d["date"])
    todo = (todo[:limit // 2] + todo[-(limit - limit // 2):]) if len(todo) > limit else todo
    out = []
    for d in todo:
        path = folder / f"{d['guid']}.pdf"
        ok = save_pdf(s, d["guid"], path)
        text = ""
        if ok:
            text = lib.pdf_text(path)
            t = path.with_suffix(".txt")
            t.write_text(text, encoding="utf-8")
            log_download(t, f"{BASE}CaseManagement/ViewFileNetDocument.aspx?Id={d['guid']}&Type=Docket", "harvest_psc: text of the saved PDF")
        out.append({"description": f"{d['type']}: {d['description']}"[:200], "date": d["date"], "filer": d["filer"],
                    "url": f"{BASE}CaseManagement/ViewFileNetDocument.aspx?Id={d['guid']}&Type=Docket", "file": f"{d['guid']}.txt" if ok else "",
                    "state": "read" if text.strip() else ("saved, no text layer" if ok else "not downloaded"),
                    "facts": lib.doc_facts(text) if text.strip() else {}})
    return out


def make_record(row, docs, terms):
    return {"docket": row["docket"], "matter_id": row["matter_id"], "utility": row["company"], "filed": row["filed"], "title": row["caption"],
            "status": row["status"], "url": sheet_url(row), "terms": sorted(terms), "seed": SEEDS.get(row["docket"], ""),
            "docs": [{"type": d["type"], "date": d["date"], "description": d["description"], "filer": d["filer"]} for d in (docs or [])][:60]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="keep dockets filed on or after this date")
    ap.add_argument("--docs", type=int, default=5, help="filings read per docket")
    ap.add_argument("--max-dockets", type=int, default=40, help="dockets whose filings are downloaded")
    ap.add_argument("--utilities", default=",".join(UTILITY_TYPES), help="comma-separated utility type codes")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    terms = ["utility type " + UTILITY_TYPES.get(c, c) for c in args.utilities.split(",")]
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, "Delaware Public Service Commission", saved.get("since", args.since), saved.get("terms") or terms,
                                                    dockets, plants, pats, time.strftime("%Y-%m-%d"), set(SEEDS), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    s = session()
    y, m, d = args.since.split("-")
    since_us = f"{m}/{d}/{y}"
    rows = {}
    for code in args.utilities.split(","):
        got = read_utility(s, code, since_us)
        log(f"utility type {UTILITY_TYPES.get(code, code)}: {len(got)} dockets")
        for r in got:
            rows.setdefault(r["docket"], r)
    for sd in SEEDS:  # a seed the date filter missed is searched by number
        if sd not in rows:
            log(f"seed {sd} not in the date window; add it with --since an earlier date")
    dockets, n_read = [], 0
    for no, row in sorted(rows.items()):
        wanted = bool(WANT_CAPTION.search(row["caption"])) or no in SEEDS
        if not wanted:
            continue
        docs = read_sheet(s, row)
        rec = make_record(row, docs, {"utility type " + row["utility"]})
        if docs and not args.no_docs and n_read < args.max_dockets:
            rec["filings"] = read_docket(s, row, docs, cache, args.docs)
            n_read += 1
        dockets.append(lib.docket_record(rec, cache))
        log(f"{no}: {row['caption'][:90]}")
    by_plant, unmatched = lib.write_psc_outputs(hv, "Delaware Public Service Commission", args.since, terms, dockets, plants, pats,
                                                time.strftime("%Y-%m-%d"), set(SEEDS))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


# Hand-checked name patterns (a plant's docket caption or filing names it).
PLANT_EXTRA = {
    "L100000402448": [r"delaware city (refining|plant)"],
    "L100000103818": [r"edge ?moor"],
    "L100000402436": [r"energy center dover|ec dover"],
    "L100000401964": [r"garrison energy|garrison dover"],
    "L100000401768": [r"hay road"],
    "L100000401541": [r"mckee run"],
    "L100000401844": [r"beasley|delaware municipal electric|demec"],
}


if __name__ == "__main__":
    main()
