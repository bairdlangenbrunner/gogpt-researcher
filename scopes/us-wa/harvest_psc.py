"""
Harvest Washington Utilities and Transportation Commission (UTC) dockets and Energy Facility Site Evaluation Council (EFSEC)
records before a research sweep (scope us-wa).

Two bodies hold what a commission holds in other states.

  UTC (https://www.utc.wa.gov). Investor-owned utilities (Puget Sound Energy, Avista, PacifiCorp as Pacific Power) file electric
  integrated resource plans, clean energy implementation plans, all-source requests for proposals, resource acquisitions and
  large-load tariffs. Consumer-owned utilities (public utility districts, city utilities) do not file with the UTC. What was found on
  2026-12-10, no login:
    1. Docket list: GET /documents-and-proceedings/dockets?combine=<words>&company_name=<name>&page=<n> returns an HTML table of
       dockets (number, company, type, status, last order, industry, description, 25 or so a page).
    2. Docket documents: /casedocket/<year>/<number>/docsets lists every filing (type, date, description) with direct PDF links at
       https://apiproxy.utc.wa.gov/cases/GetDocument?docID=<n>&year=<year>&docketNumber=<number>, no login.
  EFSEC (https://efsec.wa.gov). The council certifies large energy facilities (thermal plants of 350 MW or more, and any facility that
  opts in). Its site is Drupal: /facilities lists every facility with its node number (data-drupal-link-system-path="node/<n>"), and
  /document-search?nid=<n>&page=<p> lists every document filed for the facility (20 a page, type, date, direct file link), no login.

Steps:
  1. Search the UTC docket list for every word in TERMS (plants, owners, project words), keep the electric dockets opened in 2022 or
     later, and add the SEEDS.
  2. Read the document list of every docket kept (up to --max-dockets) and download up to --docs filings of each docket that is about
     generation, resource plans or large loads into scopes/us-wa/work/psc/<docket>/, extract text with pdftotext and keep the
     megawatt, equipment, in-service and retirement lines.
  3. Read EFSEC's facility list, then each facility's document list (all pages); download the newest permit, application and
     order files of thermal facilities (Chehalis, Grays Harbor, and any new thermal or data center project).
  4. Match every docket to the scope's GEM plants and write batches/us-wa/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads: dockets with docket, utility, filed, title, facts and matched, by_plant, unmatched_generation) and
     psc_dockets.md.

Offline: `python scopes/us-wa/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts under
scopes/us-wa/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

SCOPE = "us-wa"
STATE = "Washington"
UTC = "https://www.utc.wa.gov"
EFSEC = "https://efsec.wa.gov"
UA = {"User-Agent": lib.UA}
MIN_YEAR = 22   # docket numbers start with the two-digit year they were opened

# Dockets and facilities known on 2026-12-10, read whether or not a search finds them. Keys are UTC docket numbers; values say why.
SEEDS = {
    "260073": "Puget Sound Energy 2026 request for proposals for utility-scale CETA-compliant energy and capacity",
    "230806": "Puget Sound Energy 2025 electric integrated resource plan work plan (the 2025 plan became the 2027 integrated system plan)",
    "230812": "PacifiCorp 2025 draft electric integrated resource plan (Washington review)",
    "230793": "Avista 2025 draft electric integrated resource plan (Washington review)",
    "250746": "Avista 2025 clean energy implementation plan",
    "250155": "Avista 2025 all-source request for proposals, resource need from the 2025 plan",
    "250150": "Avista 2025 all-source request for proposals",
    "260069": "PacifiCorp 2029 integrated resource plan work plan",
    "240532": "Puget Sound Energy 2024 voluntary all-source request for proposals",
    "240734": "Puget Sound Energy 2024 mid-term firm energy and capacity request for proposals",
}
TERMS = [
    "Centralia", "TransAlta", "Chehalis", "Mint Farm", "Frederickson", "Encogen", "Sumas", "Whitehorn", "Fredonia", "Ferndale",
    "Goldendale", "Grays Harbor", "River Road", "Northeast combustion", "Colstrip", "Kettle Falls", "Lower Snake River",
    "peaker", "natural gas", "combined cycle", "combustion turbine", "reciprocating", "all-source", "request for proposals",
    "data center", "large load", "behind-the-meter", "resource adequacy", "Integrated Resource Plan", "Clean Energy Implementation Plan",
    "Integrated System Plan", "resource acquisition", "power purchase agreement", "Microsoft", "Quincy", "Wenatchee", "Tacoma LNG",
    "Clean Energy Transformation Act", "Pacific Power", "Puget Sound Energy", "Avista", "bridge to bridge", "hydrogen",
]
KEEP_DOC = re.compile(r"petition|order|application|notice|letter|comment|report|plan|testimony|exhibit|agenda|tariff|filing|rfp|"
                      r"request for proposal|study|memo|permit|approval|recommendation|declaration|draft", re.I)
POWER = re.compile(r"generat|power plant|power station|resource plan|integrated|request for proposal|rfp|all-source|combined cycle|"
                   r"combustion|peaking|peaker|natural gas|data cent|large load|resource acquisition|implementation plan|"
                   r"energy facility|thermal|certification|adjudication", re.I)
THERMAL_FAC = re.compile(r"chehalis|grays harbor|centralia|goldendale|kalama|gas|thermal|natural|data center|compute|hydrogen", re.I)


def log(msg):
    print(msg, flush=True)


def fetch(url, tries=3, **kw):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=kw.pop("timeout", 150), **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed {tries} times: {last}")
    return None


# --------------------------------------------------------------------- UTC ---

def parse_utc_list(html):
    """Docket list rows: docket number, company, type, status, last order, industry, description, address."""
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html or "", re.S):
        cells = [clean_ws(clean(c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        m = re.search(r'href="(/casedocket/(\d{4})/(\d+))"', tr)
        if m and len(cells) >= 7:
            out.append({"number": m.group(3), "year": m.group(2), "company": cells[1], "type": cells[2], "status": cells[3], "last_order": cells[4],
                        "industry": cells[5], "description": cells[6], "url": UTC + m.group(1)})
    return out


def utc_search(term, max_pages=4):
    rows = []
    for page in range(max_pages):
        r = fetch(f"{UTC}/documents-and-proceedings/dockets", params={"combine": term, "company_name": "", "page": page})
        got = parse_utc_list(r.text) if r else []
        if not got:
            break
        rows += got
        if len(got) < 10:
            break
    return rows


def parse_docsets(html, year, number):
    """One docket's filing list page: metadata and the documents (type, date, description, file name, address)."""
    meta = {}
    for k, v in re.findall(r'<div class="docket-metadata"><strong>([^<:]+):</strong>\s*(.*?)</div>', html or "", re.S):
        meta[clean_ws(unescape(k))] = clean_ws(clean(v))
    head = re.search(r"<h2>Filing ([A-Z]{2}) - (\d+)</h2>", html or "")
    docs = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html or "", re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 3:
            continue
        files = [{"name": clean_ws(clean(n)), "url": u.replace("&amp;", "&")} for u, n in re.findall(r'<a href="([^"]*GetDocument[^"]*)"[^>]*>(.*?)</a>', tds[2], re.S)]
        desc = clean_ws(clean(re.sub(r"<div id=\"docset.*", "", tds[2], flags=re.S)))
        docs.append({"type": clean_ws(clean(tds[0])), "date": us_date(clean_ws(clean(tds[1]))), "description": desc[:300], "files": files})
    return {"prefix": head.group(1) if head else "", "number": head.group(2) if head else number, "meta": meta, "docs": docs}


def us_date(s):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", s or "")
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""


def utc_record(row, info, terms, seeds):
    meta = info["meta"]
    prefix = info["prefix"] or ("UE" if row.get("industry") == "Electric" else "")
    opened = us_date((meta.get("Dates (Opened & Effective)") or "").split("&")[0].strip())
    return {"docket": f"{prefix}-{row['number']}" if prefix else row["number"], "utility": meta.get("Company") or row.get("company", ""),
            "filed": opened, "title": clean_ws((meta.get("Summary") or row.get("description", "")))[:500],
            "status": meta.get("Case Status") or row.get("status", ""), "type": meta.get("Filing Type") or row.get("type", ""),
            "url": f"{UTC}/casedocket/{row['year']}/{row['number']}", "documents_url": f"{UTC}/casedocket/{row['year']}/{row['number']}/docsets",
            "terms": sorted(terms), "terms_hold_plant_name": True, "seed": seeds.get(row["number"], ""),
            "all_docs": [{"type": d["type"], "date": d["date"], "description": d["description"], "files": d["files"]} for d in info["docs"]][:120]}


def read_utc_docket(rec, cache, docs_limit):
    """Download and read the filings that matter (newest first)."""
    folder = cache / lib.slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    cand = []
    for d in rec["all_docs"]:
        for f in d["files"]:
            if f["name"].lower().endswith((".pdf", ".docx")) or True:
                cand.append((d["date"], d, f))
    cand = [c for c in cand if KEEP_DOC.search(c[1]["type"] + " " + c[1]["description"] + " " + c[2]["name"])]
    cand.sort(key=lambda c: c[0], reverse=True)
    out = []
    for date, d, f in cand[:docs_limit]:
        m = re.search(r"docID=(\d+)", f["url"])
        did = m.group(1) if m else lib.slug(f["name"])
        path = folder / f"{did}.pdf"
        ok = path.exists()
        if not ok:
            for i in range(3):
                try:
                    r = requests.get(f["url"], headers=UA, timeout=240)
                    if r.status_code == 200 and r.content[:4] == b"%PDF":
                        path.write_bytes(r.content)
                        log_download(path, f["url"], "harvest_psc: UTC filed PDF")
                        ok = True
                        break
                except requests.RequestException:
                    pass
                time.sleep(3 * (i + 1))
        text = ""
        if ok:
            text = lib.pdf_text(path)
            t = path.with_suffix(".txt")
            t.write_text(text, encoding="utf-8")
            log_download(t, f["url"], "harvest_psc: text of the saved PDF")
        out.append({"description": (d["description"][:160] + " | " + f["name"])[:260], "folder": d["type"], "date": date, "id": did, "url": f["url"],
                    "file": f"{did}.txt" if ok else "", "state": "read" if text.strip() else ("saved, no text layer" if ok else "not downloaded"),
                    "facts": lib.doc_facts(text) if text.strip() else {}})
    return out


# ------------------------------------------------------------------- EFSEC ---

def parse_efsec_facilities(html):
    """[{nid, slug, name, url}] from the facility menu links of the /facilities page."""
    out, seen = [], set()
    for slug, nid, name in re.findall(r'<a href="/facilities/([^"/?#]+)"[^>]*data-drupal-link-system-path="node/(\d+)"[^>]*>\s*([^<]+?)\s*</a>', html or ""):
        if nid not in seen:
            seen.add(nid)
            out.append({"nid": nid, "slug": slug, "name": clean_ws(clean(name)), "url": f"{EFSEC}/facilities/{slug}"})
    return out


def parse_efsec_docs(html):
    """One page of the document search: total, and rows (facility, status, date, title, type, address)."""
    total = re.search(r"Search results \((\d+)\)", html or "")
    rows = []
    for blk in re.findall(r'<div class="views-row">(.*?)(?=<div class="views-row">|$)', html or "", re.S):
        a = re.search(r'<a href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not a:
            continue
        fac = re.search(r'views-field-field-parent"><div class="field-content"><strong>(.*?)</strong>\s*-\s*([^<]*)', blk, re.S)
        date = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', blk)
        typ = re.search(r'views-field-field-document-type"><div class="field-content">([^<]*)', blk)
        rows.append({"facility": clean_ws(clean(fac.group(1))).rstrip("*") if fac else "", "status": clean_ws(clean(fac.group(2))).rstrip("*") if fac else "",
                     "date": date.group(1) if date else "", "title": clean_ws(clean(a.group(2))), "type": clean_ws(clean(typ.group(1))) if typ else "",
                     "url": urljoin(EFSEC + "/", a.group(1).replace("&amp;", "&"))})
    return {"total": int(total.group(1)) if total else 0, "rows": rows}


def read_efsec_facility(fac):
    docs, page = [], 0
    while page < 12:
        r = fetch(f"{EFSEC}/document-search", params={"combine": "", "nid": fac["nid"], "page": page})
        got = parse_efsec_docs(r.text) if r else {"total": 0, "rows": []}
        docs += got["rows"]
        if not got["rows"] or len(docs) >= got["total"]:
            break
        page += 1
    return docs


def efsec_record(fac, docs):
    status = next((d["status"] for d in docs if d["status"]), "")
    newest = max((d["date"] for d in docs), default="")
    return {"docket": f"EFSEC {fac['name']}", "utility": "", "filed": newest, "title": f"{fac['name']} (EFSEC facility, {status or 'status not shown'}), {len(docs)} documents",
            "status": status, "type": "EFSEC facility", "url": fac["url"], "documents_url": f"{EFSEC}/document-search?combine=&nid={fac['nid']}",
            "terms": ["EFSEC facility list"], "terms_hold_plant_name": True, "seed": "", "nid": fac["nid"],
            "all_docs": [{"type": d["type"], "date": d["date"], "description": d["title"], "files": [{"name": d["title"], "url": d["url"]}]} for d in docs][:200]}


def read_efsec_files(rec, cache, docs_limit):
    folder = cache / lib.slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    cand = sorted([d for d in rec["all_docs"] if re.search(r"permit|application|order|recommendation|notice|report|study|environmental|certificat|draft", d["type"] + " " + d["description"], re.I)
                   and d["files"][0]["url"].lower().split("?")[0].endswith(".pdf")], key=lambda d: d["date"], reverse=True)[:docs_limit]
    out = []
    for d in cand:
        f = d["files"][0]
        did = lib.slug(f["url"].split("/")[-1])[-80:]
        path = folder / did
        ok = path.exists()
        if not ok:
            for i in range(2):
                try:
                    r = requests.get(f["url"], headers=UA, timeout=240)
                    if r.status_code == 200 and r.content[:4] == b"%PDF":
                        path.write_bytes(r.content)
                        log_download(path, f["url"], "harvest_psc: EFSEC document PDF")
                        ok = True
                        break
                except requests.RequestException:
                    pass
                time.sleep(3 * (i + 1))
        text = lib.pdf_text(path) if ok else ""
        if ok:
            t = path.with_suffix(".txt")
            t.write_text(text, encoding="utf-8")
            log_download(t, f["url"], "harvest_psc: text of the saved PDF")
        out.append({"description": d["description"][:200], "folder": d["type"], "date": d["date"], "id": did, "url": f["url"],
                    "file": did.rsplit(".", 1)[0] + ".txt" if ok else "", "state": "read" if text.strip() else ("saved, no text layer" if ok else "not downloaded"),
                    "facts": lib.doc_facts(text) if text.strip() else {}})
    return out


def docket_view(rec, filings):
    """The shared record: filings in the shape build_state_brief reads, the full document list kept under all_docs."""
    d = dict(rec)
    d["filings"] = filings
    return d


# -------------------------------------------------------------------- main ---

PLANT_EXTRA = {
    "L100000104247": [r"centralia (power|steam|coal|unit|gas|generat)|transalta"],
    "L100000402185": [r"chehalis gener|chehalis power"],
    "L100000402239": [r"encogen"],
    "L100000402240": [r"ferndale (gener|power|plant)"],
    "L100000401559": [r"frederickson (power|1\b)"],
    "L100000402241": [r"frederickson (gener|peak|plant|unit)"],
    "L100000402242": [r"fredonia"],
    "L100000402243": [r"goldendale (gener|energy center|power|station)"],
    "L100000402022": [r"grays harbor (energy|gener|power)"],
    "L100001047723": [r"puget sound refin|anacortes refin"],
    "L100000402244": [r"mint farm"],
    "L100000401735": [r"northeast (combust|turbine|ct\b|gener)|\bnect\b"],
    "L100000402237": [r"river road gener"],
    "L100000402245": [r"sumas (power|energy|cogen|gener)|sumas plant"],
    "L100000402246": [r"whitehorn"],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--docs", type=int, default=5, help="filings read per docket")
    ap.add_argument("--max-dockets", type=int, default=70, help="UTC dockets read (the rest are listed only)")
    ap.add_argument("--terms", help="comma-separated search words instead of the built-in list")
    ap.add_argument("--no-docs", action="store_true", help="dockets and document lists only, no PDF downloads")
    ap.add_argument("--no-efsec", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    terms = [t.strip() for t in args.terms.split(",")] if args.terms else TERMS
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    label = "Washington UTC and EFSEC"
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, label, saved.get("since", "2022"), saved.get("terms") or terms, dockets, plants, pats,
                                                    time.strftime("%Y-%m-%d"), set(SEEDS.values()), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    hits = {}
    for t in terms:
        new = 0
        for row in utc_search(t):
            if int(row["year"][2:]) < MIN_YEAR or row["industry"] not in ("Electric", ""):
                continue
            h = hits.setdefault(row["number"], {"row": row, "terms": set()})
            new += 0 if t in h["terms"] else 1
            h["terms"].add(t)
        log(f"{t}: {new} electric dockets since 20{MIN_YEAR}")
    for num in SEEDS:
        if num not in hits:
            hits[num] = {"row": {"number": num, "year": "20" + num[:2], "company": "", "type": "", "status": "", "industry": "Electric", "description": "",
                                 "url": f"{UTC}/casedocket/20{num[:2]}/{num}"}, "terms": set()}
    dockets = []
    for n, (num, h) in enumerate(sorted(hits.items(), reverse=True)):
        row = h["row"]
        r = fetch(f"{UTC}/casedocket/{row['year']}/{num}/docsets")
        if not r:
            dockets.append({"docket": num, "error": "docket documents page not read after three tries", "terms": sorted(h["terms"]), "url": row["url"]})
            continue
        rec = utc_record(row, parse_docsets(r.text, row["year"], num), h["terms"], SEEDS)
        power = bool(POWER.search(rec["title"] + " " + rec["type"])) or num in SEEDS
        filings = read_utc_docket(rec, cache, args.docs) if power and not args.no_docs and n < args.max_dockets else []
        dockets.append(lib.docket_record(docket_view(rec, filings), cache))
        log(f"{rec['docket']}: {rec['title'][:80]} ({'power' if power else 'other'})")
    if not args.no_efsec:
        r = fetch(f"{EFSEC}/facilities")
        for fac in parse_efsec_facilities(r.text if r else ""):
            docs = read_efsec_facility(fac)
            rec = efsec_record(fac, docs)
            filings = read_efsec_files(rec, cache, args.docs) if THERMAL_FAC.search(fac["name"]) and not args.no_docs else []
            dockets.append(lib.docket_record(docket_view(rec, filings), cache))
            log(f"EFSEC {fac['name']}: {len(docs)} documents")
    by_plant, unmatched = lib.write_psc_outputs(hv, label, f"20{MIN_YEAR}-01-01", terms, dockets, plants, pats, time.strftime("%Y-%m-%d"), set(SEEDS.values()))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


if __name__ == "__main__":
    main()
