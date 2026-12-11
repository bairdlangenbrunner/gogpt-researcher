"""
Harvest the South Carolina Public Service Commission (PSC) dockets that name power plants, before a research sweep (scope us-sc).

The PSC's filing system is the Docket Management System (DMS), https://dms.psc.sc.gov/Web. What was found on 2026-12-10, no sign-in, plain GET:

  1. A docket page, /Web/Dockets/Detail/<id>, is open HTML: "Detail for 2026-231-E", the date opened, status, industry, the summary, and one table
     of Matters (every filing: id, type, summary, filer, date, and its attachments as /Attachments/Matter/<guid>) and one of Orders
     (/Attachments/Order/<guid>). Attachments are plain PDFs. The id is an internal counter, not the docket number: it runs about
     118,500 for March 2023 and 119,880 for December 2026 (the docket number and the id are both on the page).
  2. The docket search form (/Web/Dockets/Search) needs a reCAPTCHA token, so it is not used. The id range is scanned instead
     (--scan-from to --scan-to, 8 pages at a time, cached in work/psc/scan.json), which finds every docket by number, industry and title.
  3. A docket number is year, sequence and industry letter: 2025-323-E is Santee Cooper's and Dominion's Canadys application, 2026-18-E is
     Santee Cooper's 2026 triennial resource plan. Electric ones end in E (EG for electric and gas).

Steps:
  1. Scan the id range and keep every electric docket whose title says generation, a certificate, a resource plan, a large load, a data center,
     a named plant, or names Duke Energy Carolinas, Duke Energy Progress, Dominion Energy South Carolina, Santee Cooper, Central Electric or a
     municipal supplier. The list goes to batches/us-sc/harvest/psc_index.json.
  2. Read the seed dockets (SEEDS, by docket number) and every key docket in full: every matter, its filer and its attachments.
  3. Download the filings that look like they name a plant or a decision (application, testimony, orders, workbooks, data request answers),
     strong ones first, up to --max-downloads a docket and --max-mb a file; extract the text and keep the megawatt, equipment, in service and
     retirement lines.
  4. Write batches/us-sc/harvest/psc_dockets.json and .md in the shape build_state_brief.py reads, and psc_index.json.

Duke's Carolinas Resource Plan documents and docket numbers (the North Carolina and South Carolina versions share one plan) come from
scopes/us-nc/duke_lib.py, imported, not copied.

Offline: `python scopes/us-sc/harvest_psc.py --match-only` rebuilds the shared files from the saved docket records and saved texts, no network.

Nothing here is cited; the docket and attachment addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import html as htmllib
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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nc"))
import sc_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

try:  # Duke-wide readers built for this scope (scopes/us-nc/duke_lib.py); the harvest still runs without them
    import duke_lib  # noqa: E402
except ImportError:  # pragma: no cover
    duke_lib = None
sys.path.remove(str(Path(__file__).resolve().parents[1] / "us-nc"))  # keep North Carolina's module names (harvest_psc, nc_lib) off the path

SCOPE = "us-sc"
STATE = "South Carolina"
DMS = "https://dms.psc.sc.gov"
DOCKET_PAGE = DMS + "/Web/Dockets/Detail/{n}"
UA = {"User-Agent": lib.UA}

# Docket numbers read in full whatever their title says. The scan resolves each number to its page id.
SEEDS = {
    "2025-323-E": "Santee Cooper's and Dominion Energy South Carolina's joint application for the Canadys advanced class combined cycle plant (Utility Facility Siting Act certificate; hearing notice with the Colleton County hearing).",
    "2026-18-E": "Santee Cooper's 2026 triennial integrated resource plan.",
    "2026-9-E": "Dominion Energy South Carolina's 2026 integrated resource plan.",
    "2026-8-E": "Duke Energy Progress's 2026 integrated resource plan (South Carolina filing of the Carolinas Resource Plan).",
    "2026-10-E": "Duke Energy Carolinas's 2026 integrated resource plan (South Carolina filing of the Carolinas Resource Plan).",
    "2025-250-E": "Joint application of Duke Energy Carolinas, North Carolina Electric Membership Corporation and Central Electric Cooperative for a certificate for a new combined cycle plant (check whether this is the Anderson County plant, GEM's Anderson Natural Gas Plant Project, 1,365 MW; the same project is in North Carolina Utilities Commission docket E-7 Sub 1357).",
    "2025-246-E": "Santee Cooper's certificate for two dual-fuel aeroderivative combustion turbines at a brownfield site (check against Winyah CT 1 and 2).",
    "2026-30-E": "Duke Energy Carolinas and Duke Energy Progress certificates for new gas plants in Person and Catawba Counties, North Carolina, serving South Carolina customers.",
    "2026-138-E": "Generic docket on large load additions (data centers).",
    "2023-189-E": "Santee Cooper's acquisition of the Cherokee County cogeneration plant.",
    "2023-222-E": "Santee Cooper certificate application (check the facility named).",
}
TERMS = ["Certificate", "Siting", "Integrated Resource Plan", "Resource Plan", "Large Load", "Generating", "Generation", "Plant", "Unit",
         "Combustion Turbine", "Combined Cycle", "Data Center", "Duke Energy", "Dominion Energy", "Santee Cooper", "Central Electric", "Canadys",
         "Anderson", "Winyah", "Request for Proposal", "Capacity", "Power Purchase", "Natural Gas"]
KEY_TITLE = re.compile("|".join(re.escape(t) for t in TERMS), re.I)
KEY_FILING = re.compile(r"certif|application|testimony|order|stipulat|workbook|capacity expansion|integrated resource|\bIRP\b|appendix|exhibit|"
                        r"summary|supplement|petition|RFP|request for proposal|data center|large load|generat|plant|unit\b|retire|"
                        r"decision|motion|notice|report|response|data request|staff", re.I)
STRONG_FILING = re.compile(r"certif|application|testimony|order|stipulat|workbook|integrated resource|\bIRP\b|appendix|"
                           r"request for proposal|\bRFP\b|decision|data center|large load|exhibit", re.I)
SKIP_FILING = re.compile(r"intervene|intervention|proof of publication|certificate of service|affidavit of publication|withdraw|notice of appearance|"
                         r"notice of electronic filing|cover sheet", re.I)
PLANT_EXTRA = lib.PLANT_EXTRA
SKIP_PLANT = re.compile(r"IRP power station", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ parsers ---

def _text(h):
    return clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", h or "", flags=re.S))))


def parse_docket_header(page_html):
    """{docket, opened, status, industry, title} from a docket page, or {} when the page has no docket."""
    t = _text(page_html)
    m = re.search(r"Detail for (\S+) .*?Opened (.*?) Status (\w+) Industry (\w+) Summary (.*?) (?:Service List|Email List|Docket Card|Labels|Matters Orders)", t)
    if not m:
        return {}
    return {"docket": m.group(1), "opened": m.group(2).strip(), "status": m.group(3), "industry": m.group(4), "title": m.group(5).strip()}


def us_date(s):
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def parse_matters(page_html):
    """[{id, type, description, filer, date, attachments: [{url, name}]}] from the Matters table, newest first as the page gives them."""
    out = []
    for row in re.findall(r"<tr>\s*<td>\s*<a href=\"javascript:showMatterDetail\(.*?</tr>", page_html or "", re.S):
        mid = re.search(r"showMatterDetail\('Matter - (\d+)'", row)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if not mid or len(cells) < 5:
            continue
        who = re.search(r"On behalf of:\s*(.*?)</em>", cells[2], re.S)
        desc = _text(re.sub(r"<br />.*", "", cells[2], flags=re.S))
        atts = [{"url": DMS + href, "name": _text(name) or "attachment"}
                for href, name in re.findall(r'<a class="attlink" href="(/Attachments/Matter/[^"]+)"[^>]*>(.*?)</a>', cells[4], re.S)]
        out.append({"id": mid.group(1), "type": _text(cells[1]), "description": desc, "filer": _text(who.group(1)) if who else "",
                    "date": us_date(_text(cells[3])), "attachments": atts})
    return out


def parse_orders(page_html):
    """[{number, type, description, date, attachments}] from the Orders table."""
    out = []
    for row in re.findall(r"<tr>\s*<td class=\"nowrap\">\s*<a href=\"javascript:showOrderDetail\(.*?</tr>", page_html or "", re.S):
        num = re.search(r"showOrderDetail\('Order - ([^']+)'", row)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if not num or len(cells) < 6:
            continue
        atts = [{"url": DMS + href, "name": "Order " + num.group(1)} for href in re.findall(r'<a class="attlink" href="(/Attachments/Order/[^"]+)"', cells[5])]
        out.append({"id": "order-" + num.group(1), "type": _text(cells[1]), "description": f"Order {num.group(1)}: " + _text(cells[2]), "filer": "Commission",
                    "date": us_date(_text(cells[3])), "attachments": atts})
    return out


def select_filings(docs, limit):
    """The filings to download: those with attachments that are not an appearance or a cover sheet, strong ones first, newest first."""
    pool = [d for d in docs if d["attachments"] and not SKIP_FILING.search(d["description"])]
    key = [d for d in pool if KEY_FILING.search(d["description"] + " " + d["type"])]
    key.sort(key=lambda d: (not STRONG_FILING.search(d["description"] + " " + d["type"]), -int(d["date"].replace("-", "") or 0)))
    return key[:limit]


def is_electric_key(h):
    return h.get("industry", "").lower() in ("electric", "electric and gas") and bool(KEY_TITLE.search(h.get("title", "")))


# ------------------------------------------------------------------ network ---

def http_get(url, timeout=90, tries=3):
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            if r.status_code == 200:
                return r
            last = r.status_code
            if last == 404:
                break
        except requests.RequestException as e:
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(url, last or "error", f"harvest_psc {SCOPE}")
    return None


def scan_one(n):
    r = http_get(DOCKET_PAGE.format(n=n), timeout=40, tries=2)
    if r is None:
        return n, None
    return n, parse_docket_header(r.text)


def scan(lo, hi, cache_file, workers=8):
    """{page id: header} for lo..hi (cached). A header of {} means no docket at that id."""
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    todo = [n for n in range(lo, hi) if str(n) not in cache]
    log(f"scan: {len(cache)} cached, {len(todo)} to read")
    with cf.ThreadPoolExecutor(workers) as ex:
        for i, (n, h) in enumerate(ex.map(scan_one, todo)):
            if h is not None:
                cache[str(n)] = h
            if i and i % 300 == 0:
                cache_file.write_text(json.dumps(cache))
                log(f"  scanned {i} of {len(todo)}")
    cache_file.write_text(json.dumps(cache))
    return cache


def fetch_docket(page_id, folder, max_dl, max_mb, since, fetch_file=None):
    """One docket record (shared shape: docket, title, utility, filed, status, url, filings[{date, description, url, file, state}])."""
    r = http_get(DOCKET_PAGE.format(n=page_id))
    head = parse_docket_header(r.text) if r is not None else {}
    if not head:
        return {"docket": str(page_id), "title": "", "url": DOCKET_PAGE.format(n=page_id), "error": "docket page did not load", "filings": []}
    docs = parse_matters(r.text) + parse_orders(r.text)
    docs.sort(key=lambda d: d["date"], reverse=True)
    rec = {"docket": head["docket"], "page_id": str(page_id), "title": head["title"], "industry": head["industry"], "filed": head["opened"],
           "status": head["status"], "url": DOCKET_PAGE.format(n=page_id), "documents": len(docs), "filings": [],
           "utility": ", ".join(sorted({d["filer"] for d in docs if re.search(r"duke|dominion|santee|electric|power|energy", d["filer"], re.I)}))[:200]}
    rec["filings"] = [{"date": d["date"], "description": d["description"][:200], "url": (d["attachments"][0]["url"] if d["attachments"] else rec["url"]),
                       "document_id": d["id"], "filer": d["filer"], "attachments": [dict(a) for a in d["attachments"]]} for d in docs][:400]
    by_id = {f["document_id"]: f for f in rec["filings"]}
    cache = folder / lib.slug(head["docket"])
    cache.mkdir(parents=True, exist_ok=True)
    for d in select_filings(docs, max_dl):
        f = by_id[d["id"]]
        text, state = read_filing(d, cache, max_mb, fetch_file)
        f["state"] = state
        if text.strip():
            fn = f"{lib.slug(d['id'])}.txt"
            (cache / fn).write_text(text, encoding="utf-8")
            log_download(cache / fn, f["url"], "harvest_psc: text of the filing's attachments")
            f["file"] = fn
    return rec


def read_filing(doc, cache, max_mb, fetch_file=None):
    """(text, state) of one filing: its attachments downloaded (size capped), PDFs and zips turned into text."""
    parts, states = [], []
    for a in doc["attachments"]:
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", a["name"])[-70:] or "file"
        path = cache / f"{lib.slug(doc['id'])}_{name}"
        text, state = (fetch_file or download_text)(a["url"], path, max_mb)
        states.append(state)
        if text.strip():
            parts.append(f"## {a['name']}\n{text}")
    return "\n\n".join(parts), ("read" if parts else (states[0] if states else "no attachment"))


def download_text(url, path, max_mb):
    """Download one attachment (size capped) and return (text, state)."""
    tp = path.with_suffix(path.suffix + ".txt")
    if tp.exists():
        return tp.read_text(encoding="utf-8", errors="replace"), "read"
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
    tp.write_text(text, encoding="utf-8")
    log_download(tp, url, "harvest_psc: text of the saved attachment")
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
            out.append({"docket": h["docket"], "page_id": n, "title": h["title"], "opened": h["opened"], "status": h["status"], "url": DOCKET_PAGE.format(n=n)})
    return out


def resolve_seeds(cache):
    """{docket number: page id} for the seeds found in the scan."""
    by_num = {h["docket"]: n for n, h in cache.items() if h}
    return {num: by_num[num] for num in SEEDS if num in by_num}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--scan-from", type=int, default=118450, help="page id of the first 2023 docket (about)")
    ap.add_argument("--scan-to", type=int, default=119950)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--max-downloads", type=int, default=120, help="filings downloaded per docket")
    ap.add_argument("--max-mb", type=int, default=60, help="largest attachment downloaded")
    ap.add_argument("--only", help="comma-separated page ids, skips the scan")
    ap.add_argument("--match-only", action="store_true", help="rebuild the shared files from the saved docket records, no network")
    args = ap.parse_args()
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    cache = docket_cache(args.scope)
    plants = load_plants()
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    records_file = cache / "records.json"
    if args.match_only:
        recs = [lib.docket_record(r, cache) for r in json.loads(records_file.read_text(encoding="utf-8"))]
    else:
        if args.only:
            ids = args.only.split(",")
            seed_ids = {}
        else:
            scanned = scan(args.scan_from, args.scan_to, cache / "scan.json")
            idx = index_entries(scanned)
            (hv / "psc_index.json").write_text(json.dumps({"scanned": f"page ids {args.scan_from} to {args.scan_to}", "electric_key_dockets": idx}, indent=1))
            seed_ids = resolve_seeds(scanned)
            log(f"{len(idx)} electric dockets with a key title; seeds found: {sorted(seed_ids)}")
            ids = list(seed_ids.values()) + [e["page_id"] for e in idx if e["page_id"] not in seed_ids.values()]
        recs = []
        for n in ids:
            log(f"docket page {n}")
            rec = fetch_docket(n, cache, args.max_downloads, args.max_mb, args.since)
            if rec.get("docket") in SEEDS:
                rec["seed"] = SEEDS[rec["docket"]]
            rec["terms"] = ["seed"] if rec.get("seed") else ["title scan"]
            recs.append(rec)
        records_file.write_text(json.dumps(recs, indent=1), encoding="utf-8")
        recs = [lib.docket_record(r, cache) for r in recs]
    by_plant, unmatched = lib.write_psc_outputs(hv, "South Carolina PSC", args.since, TERMS, recs, plants, pats, time.strftime("%Y-%m-%d"),
                                                seeds=tuple(SEEDS), base_note="DMS dockets and attachments are open without a sign-in.")
    log(f"{len(recs)} dockets, {sum(1 for v in by_plant.values() if v)} plants matched, {len(unmatched)} generation dockets match no plant")


if __name__ == "__main__":
    main()
