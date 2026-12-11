"""
Harvest the Georgia Public Service Commission (PSC) dockets that name power plants, before a research sweep (scope us-ga).

The PSC's filing system is FACTS (https://psc.ga.gov/search/). What was found on 2026-12-10, no sign-in, plain GET works:

  1. A docket page, /search/facts-docket/?docketId=<n>, shows the docket's title, industry, date and status in its HTML. The docket number
     is the docketId. Docket numbers run in one series for every industry, so most numbers are damage-prevention cases (industry GUFPA);
     the electric ones are the ones that matter.
  2. The document list is JSON: /search/service-facts-docket/?docketId=<n>&sortDirection=DESC&sortColumn=Filed&searchText=&pageSize=500&pageNumber=1
     gives resultsCount and resultsItems (documentId, description, filedDateString, filer, hasAttachment). The page's own script
     sends sortColumn=Filed and a pageNumber; leave them out and the answer is empty.
  3. A document page, /search/facts-document/?documentId=<id>, lists its attachments as
     https://services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/<documentId>/<attachmentId>. The file is a PDF, an Excel
     workbook or a zip of them (the 2025 plan's capacity expansion workbook is document 221233, and the full plan is a 100 MB zip).

Steps:
  1. Scan docket numbers --scan-from to --scan-to (default 55000 to 58000, about 3,000 pages, 8 at a time, cached in work/psc/scan.json) and
     keep every electric docket whose title says generation, certification, a resource plan, a large load, a data center or names a utility
     or plant. The list goes to batches/us-ga/harvest/psc_index.json.
  2. Read the seed dockets in full (56002, the 2025 resource plan, 56003, the 2025 certification and demand-side management application, 56298 and 56310, the all-source certification, 55378, the 2023 plan update) and every
     scanned key docket: every document, its filer and its attachments.
  3. Download the filings that look like they name a plant or a decision (the application, testimony, orders, data request answers, the
     capacity expansion workbook), newest first, up to --max-downloads a docket and --max-mb a file, extract the text (a zip's PDFs are
     unpacked, a workbook is listed by sheet and read as text with openpyxl when it is installed) and keep the megawatt, equipment, in service
     and retirement lines.
  4. Write batches/us-ga/harvest/psc_dockets.json and .md in the shape build_state_brief.py reads, and psc_index.json.

Offline: `python scopes/us-ga/harvest_psc.py --match-only` rebuilds the shared files from the saved docket records and saved texts, no network.

Nothing here is cited; the docket and document addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ga_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, docket_cache, log_download, report_failure  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-ga"
STATE = "Georgia"
PSC = "https://psc.ga.gov"
DOCKET_PAGE = PSC + "/search/facts-docket/?docketId={n}"
DOC_LIST = PSC + "/search/service-facts-docket/?docketId={n}&sortDirection=DESC&sortColumn=Filed&searchText=&pageSize=500&pageNumber=1"
DOC_PAGE = PSC + "/search/facts-document/?documentId={d}"
UA = {"User-Agent": lib.UA}

# Dockets read in full whatever their title says.
SEEDS = {
    "56002": "Georgia Power's 2025 Integrated Resource Plan (approved July 2025; the capacity expansion workbook is document 221233).",
    "56003": "Georgia Power's 2025 application for certification, decertification and the amended demand-side management plan (filed with the 2025 plan; the demand-side management part is the live one).",
    "56298": "Georgia Power's all-source request for proposals and certification of the resources it picked (about 10 GW of mostly gas, battery and purchased power; the order was filed 2025-12-30).",
    "56310": "Georgia Power's supplemental resources certification request.",
    "55378": "Georgia Power's 2023 Integrated Resource Plan update.",
}
TERMS = ["Certification", "Certificate", "Integrated Resource Plan", "Large Load", "Generating", "Generation", "Plant", "Unit",
         "Combustion Turbine", "Combined Cycle", "Data Center", "Georgia Power", "Oglethorpe", "MEAG", "Southern", "Tenaska", "Request for Proposal",
         "All-Source", "Capacity", "Power Purchase"]
KEY_TITLE = re.compile("|".join(re.escape(t) for t in TERMS), re.I)
# Filings worth downloading: the plan or application itself, testimony, orders, stipulations, workbooks, data request answers.
KEY_FILING = re.compile(r"certif|application|testimony|order|stipulat|workbook|capacity expansion|integrated resource|\bIRP\b|appendix|exhibit|"
                        r"summary|supplement|petition|RFP|request for proposal|all-source|data center|large load|generat|plant|unit\b|retire|"
                        r"decision|motion|notice|report|response|data request|commission staff", re.I)
STRONG_FILING = re.compile(r"certif|application|testimony|order|stipulat|workbook|capacity expansion|integrated resource|\bIRP\b|appendix|"
                           r"all-source|request for proposal|\bRFP\b|decision|data center|large load", re.I)
SKIP_FILING = re.compile(r"intervene|intervention|proof of publication|certificate of service|affidavit of publication|withdraw", re.I)

# Hand-checked name patterns (GEM plant id -> regexes) are in ga_lib.PLANT_EXTRA, shared with harvest_local.py. A plant not listed is matched by its name words. The Georgia Power IRP placeholder
# plants are left out of matching: the sweep resolves them against dockets 56002 and 56003 directly.
PLANT_EXTRA = lib.PLANT_EXTRA
SKIP_PLANT = re.compile(r"IRP (CC|CT) power station", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ parsers ---

def parse_docket_header(page_html):
    """{title, industry, opened, status} from a docket page's text, or {} when the page has no docket."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", page_html, flags=re.S)))
    m = re.search(r"Title:\s*(.*?)\s*Industry:\s*(\S+)\s*Date:\s*([\d/]+)\s*Status:\s*(\w+)", text)
    if not m:
        return {}
    return {"title": m.group(1).strip(), "industry": m.group(2), "opened": m.group(3), "status": m.group(4)}


def filed_iso(item):
    return (item.get("filedDate") or "")[:10]


def parse_doc_list(data):
    """[{id, date, description, filer, has_attachment}] from the document list JSON, newest first."""
    out = []
    for it in (data or {}).get("resultsItems") or []:
        out.append({"id": it["documentId"], "date": filed_iso(it), "description": clean_ws(it.get("description") or ""),
                    "filer": ", ".join(c.get("companyName", "") for c in it.get("companyDetailsVm") or []),
                    "has_attachment": bool(it.get("hasAttachment"))})
    out.sort(key=lambda x: x["date"], reverse=True)
    return out


def parse_attachments(page_html):
    """[{url, name}] from a document page: the DownloadFile links with their file names."""
    out = []
    for href, name in re.findall(r'<a href="(https://services\.psc\.ga\.gov/api/v1/External/Public/Get/Document/DownloadFile/\d+/\d+)">(.*?)</a>',
                                 page_html, re.S):
        out.append({"url": href, "name": clean_ws(re.sub(r"<[^>]+>|&nbsp;", " ", name))})
    return out


def select_filings(docs, limit):
    """The filings to download: attachments that are not an intervention or a proof of publication, key ones first, newest first."""
    pool = [d for d in docs if d["has_attachment"] and not SKIP_FILING.search(d["description"])]
    key = [d for d in pool if KEY_FILING.search(d["description"])]
    # the plan, application, testimony and orders first (newest first within each group), then the rest to fill the limit
    key.sort(key=lambda d: (not STRONG_FILING.search(d["description"]), -int(d["date"].replace("-", "") or 0)))
    return key[:limit]


def is_electric_key(h):
    return h.get("industry", "").lower() in ("electric",) and bool(KEY_TITLE.search(h.get("title", "")))


# ------------------------------------------------------------------ network ---

def http_get(url, timeout=90, tries=3, stream=False):
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout, stream=stream)
            if r.status_code == 200:
                return r
            last = r.status_code
            if last == 404:
                break
        except requests.RequestException as e:
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(url, last or "error", "harvest_psc")
    return None


def scan_one(n):
    r = http_get(DOCKET_PAGE.format(n=n), timeout=40, tries=2)
    if r is None:
        return n, None
    return n, parse_docket_header(r.text)


def scan(lo, hi, cache_file, workers=8):
    """{docket number: header} for lo..hi (cached). A header of {} means no docket at that number."""
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    todo = [n for n in range(lo, hi) if str(n) not in cache]
    log(f"scan: {len(cache)} cached, {len(todo)} to read")
    with cf.ThreadPoolExecutor(workers) as ex:
        for i, (n, h) in enumerate(ex.map(scan_one, todo)):
            if h is not None:
                cache[str(n)] = h
            if i and i % 500 == 0:
                cache_file.write_text(json.dumps(cache))
                log(f"  scanned {i} of {len(todo)}")
    cache_file.write_text(json.dumps(cache))
    return cache


def fetch_docket(n, folder, max_dl, max_mb, since, fetch_file=None):
    """One docket record: header, every document, and the downloaded and read filings (shared shape: docket, title, utility, filed, status,
    url, filings[{date, description, url, file, state}])."""
    r = http_get(DOCKET_PAGE.format(n=n))
    head = parse_docket_header(r.text) if r is not None else {}
    lr = http_get(DOC_LIST.format(n=n), timeout=120)
    docs = parse_doc_list(lr.json()) if lr is not None else []
    rec = {"docket": str(n), "title": head.get("title", ""), "industry": head.get("industry", ""), "filed": head.get("opened", ""),
           "status": head.get("status", ""), "url": DOCKET_PAGE.format(n=n), "utility": "",
           "documents": len(docs), "filings": []}
    if not head and not docs:
        rec["error"] = "docket page and document list did not load"
        return rec
    rec["utility"] = ", ".join(sorted({d["filer"] for d in docs if re.search(r"power|energy|electric|oglethorpe|meag|southern", d["filer"], re.I)}))[:200]
    rec["filings"] = [{"date": d["date"], "description": d["description"][:200], "url": DOC_PAGE.format(d=d["id"]), "document_id": d["id"],
                       "filer": d["filer"]} for d in docs if d["date"] >= since or True][:400]
    by_id = {f["document_id"]: f for f in rec["filings"]}
    cache = folder / lib.slug(str(n))
    cache.mkdir(parents=True, exist_ok=True)
    for d in select_filings(docs, max_dl):
        f = by_id[d["id"]]
        text, state, atts = read_filing(d["id"], cache, max_mb, fetch_file)
        f["state"] = state
        f["attachments"] = atts
        if text.strip():
            fn = f"{d['id']}.txt"
            (cache / fn).write_text(text, encoding="utf-8")
            log_download(cache / fn, DOC_PAGE.format(d=d["id"]), "harvest_psc: text of the filing's attachments")
            f["file"] = fn
    return rec


def read_filing(doc_id, cache, max_mb, fetch_file=None):
    """(text, state, attachments) of one filing: the document page's attachments downloaded (a size cap), PDFs and zips turned into text."""
    r = http_get(DOC_PAGE.format(d=doc_id), timeout=60)
    atts = parse_attachments(r.text) if r is not None else []
    parts, states = [], []
    for a in atts:
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", a["name"])[-90:] or "file"
        path = cache / f"{doc_id}_{name}"
        text, state = (fetch_file or download_text)(a["url"], path, max_mb)
        a["state"] = state
        states.append(state)
        if text.strip():
            parts.append(f"## {a['name']}\n{text}")
    state = "read" if parts else (states[0] if states else "no attachment")
    return "\n\n".join(parts), state, [{"url": a["url"], "name": a["name"], "state": a.get("state", "")} for a in atts]


def download_text(url, path, max_mb):
    """Download one attachment (size capped) and return (text, state). PDFs and zips of PDFs give text, a workbook gives its sheet names."""
    if path.with_suffix(path.suffix + ".txt").exists():
        return path.with_suffix(path.suffix + ".txt").read_text(encoding="utf-8", errors="replace"), "read"
    try:
        r = requests.get(url, headers=UA, timeout=300, stream=True)
    except requests.RequestException as e:
        report_failure(url, type(e).__name__, "harvest_psc")
        return "", f"not read: {type(e).__name__}"
    if r.status_code != 200:
        report_failure(url, r.status_code, "harvest_psc")
        return "", f"not read: status {r.status_code}"
    size = int(r.headers.get("content-length") or 0)
    if size > max_mb * 1_000_000:
        r.close()
        return "", f"not downloaded: {size // 1_000_000} MB is over the {max_mb} MB cap (address kept, a person or --max-mb opens it)"
    data = b"".join(r.iter_content(1 << 20))
    path.write_bytes(data)
    log_download(path, url, "harvest_psc: PSC filing attachment")
    text = file_text(path, data)
    t = path.with_suffix(path.suffix + ".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_psc: text of the saved attachment")
    return text, "read" if text.strip() else "saved, no text layer"


def file_text(path, data):
    if data[:4] == b"%PDF":
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    if data[:2] == b"PK":
        try:
            z = zipfile.ZipFile(path)
        except zipfile.BadZipFile:
            return ""
        names = [n for n in z.namelist() if not n.endswith("/")]
        if any(n.startswith("word/") for n in names):
            return lib.docx_text(data)
        if any(n.startswith("xl/") for n in names):
            return xlsx_text(path)
        out = [f"Zip holds {len(names)} files: " + "; ".join(names[:40])]
        folder = path.parent / (path.stem + "_unzipped")
        for n in names:
            if re.search(r"\.pdf$", n, re.I):
                z.extract(n, folder)
                out.append(f"### {n}\n" + subprocess.run(["pdftotext", "-layout", str(folder / n), "-"], capture_output=True, text=True,
                                                          timeout=600).stdout)
            elif re.search(r"\.xlsx?$", n, re.I):
                z.extract(n, folder)
                out.append(f"### {n}\n" + xlsx_text(folder / n))
        return "\n".join(out)
    return ""


def xlsx_text(path):
    """Sheet names and cell text of an Excel workbook (openpyxl, when installed); the sweep opens the file for the numbers."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except Exception as e:  # noqa: BLE001
        return f"(workbook not read here: {type(e).__name__})"
    out = [f"Workbook sheets: {', '.join(wb.sheetnames)}"]
    for ws in wb.worksheets[:12]:
        out.append(f"# sheet {ws.title}")
        for i, row in enumerate(ws.iter_rows(values_only=True)):
            if i > 400:
                break
            cells = [str(c) for c in row if c is not None]
            if cells:
                out.append(" | ".join(cells)[:300])
    return "\n".join(out)


# --------------------------------------------------------------------- main ---

def load_plants():
    return [p for p in lib.load_plants(STATE) if not SKIP_PLANT.search(p["name"])]


def index_entries(cache):
    out = []
    for n, h in sorted(cache.items(), key=lambda kv: int(kv[0])):
        if h and is_electric_key(h):
            out.append({"docket": n, "title": h["title"], "opened": h["opened"], "status": h["status"], "url": DOCKET_PAGE.format(n=n)})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--scan-from", type=int, default=55000)
    ap.add_argument("--scan-to", type=int, default=58000)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--max-downloads", type=int, default=150, help="filings downloaded per docket")
    ap.add_argument("--max-mb", type=int, default=60, help="largest attachment downloaded")
    ap.add_argument("--only", help="comma-separated docket numbers, skips the scan")
    ap.add_argument("--match-only", action="store_true", help="rebuild the shared files from the saved docket records, no network")
    args = ap.parse_args()
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    cache = docket_cache(args.scope)
    plants = load_plants()
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    records_file = cache / "records.json"
    if args.match_only:
        recs = json.loads(records_file.read_text(encoding="utf-8"))
        recs = [lib.docket_record(r, cache) for r in recs]
    else:
        if args.only:
            numbers = args.only.split(",")
            scanned = {}
        else:
            scanned = scan(args.scan_from, args.scan_to, cache / "scan.json")
            idx = index_entries(scanned)
            (hv / "psc_index.json").write_text(json.dumps({"scanned": f"{args.scan_from} to {args.scan_to}", "electric_key_dockets": idx}, indent=1))
            log(f"{len(idx)} electric dockets with a key title")
            numbers = list(SEEDS) + [e["docket"] for e in idx if e["docket"] not in SEEDS]
        recs = []
        for n in numbers:
            log(f"docket {n}")
            rec = fetch_docket(n, cache, args.max_downloads, args.max_mb, args.since)
            if n in SEEDS:
                rec["seed"] = SEEDS[n]
            rec["terms"] = ["seed"] if n in SEEDS else ["title scan"]
            recs.append(rec)
        records_file.write_text(json.dumps(recs, indent=1), encoding="utf-8")
        recs = [lib.docket_record(r, cache) for r in recs]
    by_plant, unmatched = lib.write_psc_outputs(hv, "Georgia PSC", args.since, TERMS, recs, plants, pats, time.strftime("%Y-%m-%d"),
                                                seeds=tuple(SEEDS), base_note="FACTS filings are open without a sign-in.")
    log(f"{len(recs)} dockets, {sum(1 for v in by_plant.values() if v)} plants matched, {len(unmatched)} generation dockets match no plant")


if __name__ == "__main__":
    main()
