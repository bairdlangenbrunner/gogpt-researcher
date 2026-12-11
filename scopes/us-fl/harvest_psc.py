"""
Harvest Florida Public Service Commission dockets and the Department of Environmental Protection's siting cases before a research sweep (scope us-fl).

What was found on 2026-12-10, no sign-in:

  1. The commission's docket site (floridapsc.com) is an Angular page; its data lives in an open JSON API at https://pscweb.floridapsc.com/api/ClerkOffice/ :
       SearchDocketsByDocketNumber?docketNumber=<prefix>        the docket numbers that start with the prefix (100 at most, so ask for 202600, 202601, ...).
       DocketDetailsByDocketsNo?pageNumber=1&pageSize=1&sortFieldName=&sortingOrder=&docketNo=<n>&searchKey=    the docket title and schedule events.
       PSCDocketFilingsDetails?pageNumber=&pageSize=&sortFieldName=&sortingOrder=&docketNumber=<n>&documentType=   every filing: document number, date,
                                                                  description and the file link (https://www.floridapsc.com/pscfiles/library/filings/<year>/<doc>/<doc>.pdf).
       DocketDetailsByDocketsTitle misses some dockets (the JEA need case is not in its index), so this script scans numbers instead.
     A docket number is the year and four digits (20260087). The suffix (-EM municipal or cooperative, -EI investor-owned, -EU, -EG) is not in the API.
  2. The Ten-Year Site Plans are PDFs in an open directory listing, https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/<year>/.
     They are read by irp_plans.py (scopes/us-fl/irp_plans.json), not here.
  3. The Siting Coordination Office (floridadep.gov/water/siting-coordination-office) lists the Power Plant Siting Act applications in process and every certified
     facility with its conditions of certification; the documents are at publicfiles.dep.state.fl.us/Siting/Outgoing/. This script reads the in-process page and
     every document it links to (the JEA St. Johns River Power Park unit 3 application and the Tampa Electric Big Bend unit 4 modification petition on 2026-12-10).

Steps: scan the docket numbers of every year since --since, keep the dockets whose title is about generation, a need determination, a power plant, a large load,
a purchase, a retirement or a site plan, read every filing list, download the petitions, testimony, orders and recommendations (a size cap), turn them into text,
then match to GEM plants. Output (batches/us-fl/harvest/): psc_dockets.json and psc_dockets.md in the shared shape build_state_brief.py reads, psc_index.json (every
electric docket with a key title).

Usage (from the repo root):
    python scopes/us-fl/harvest_psc.py                   # about 15 minutes
    python scopes/us-fl/harvest_psc.py --only 20260087   # one docket
    python scopes/us-fl/harvest_psc.py --match-only      # rebuild from the saved records, no network
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fl_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, docket_cache, log_download, report_failure  # noqa: E402

SCOPE = "us-fl"
STATE = "Florida"
API = "https://pscweb.floridapsc.com/api/ClerkOffice/"
DOCKET_URL = "https://www.floridapsc.com/ClerkOffice/DocketFiling?docketNo={n}"
SITING = "https://floridadep.gov/water/siting-coordination-office/content/projects-process"
UA = {"User-Agent": lib.UA}

SEEDS = {
    "20260087": "JEA's petition for a determination of need for a 675 MW combined cycle unit at the St. Johns River Power Park site (docket 20260087-EM; the commission found need in August 2026).",
    "20260053": "Review of the 2024-2025 outage of Tampa Electric's Bayside steam turbine unit 2 (Bayside is a GEM plant).",
}
TERMS = ["determination of need", "generating", "combined cycle", "power plant", "large load", "purchased power agreement", "ten-year site plan",
         "retire", "acquisition of", "Florida Power & Light", "Duke Energy Florida", "Tampa Electric", "JEA", "Seminole Electric", "Orlando Utilities",
         "Gainesville Regional", "Lakeland", "Tallahassee", "Florida Municipal Power Agency", "Gulf Power"]
KEY_TITLE = re.compile(r"need|generat|power plant|combined|combustion|site plan|data center|large load|retire|resource|purchased power|siting|unit\b|units\b|"
                       r"repower|acquisition of|ten-year|outage|plant\b|energy center", re.I)
UTILITY = re.compile(r"florida power|duke energy florida|progress energy|tampa electric|\bjea\b|seminole|orlando util|gainesville|lakeland|tallahassee|"
                     r"municipal power|gulf power|florida public utilities|kissimmee|reedy creek|undocketed|ten-year", re.I)
DROP_TITLE = re.compile(r"water|wastewater|telecom|natural gas division|gas company|surveillance report|AFUDC|confidential", re.I)
KEY_FILING = re.compile(r"petition|testimony|order|application|recommendation|prehearing|stipulation|settlement|exhibit|report|need|study|final|"
                        r"data request|response", re.I)
STRONG_FILING = re.compile(r"petition|application|testimony|order|recommendation|stipulation", re.I)
SKIP_FILING = re.compile(r"notice of appearance|certificate of service|request for confidential|motion for confidential|notice of intervention|"
                         r"notice of rescheduling|proof of publication|returning confidential", re.I)
POWER_FILER = re.compile(r"power|energy|electric|jea|seminole|duke|tampa|fmpa|municipal", re.I)


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- parsers ---

def parse_numbers(data):
    return [str(x) for x in ((data or {}).get("result") or [])]


def parse_header(data):
    """{title, status_event, due} from a DocketDetailsByDocketsNo response, or {} when there is no docket."""
    try:
        ev = data["result"]["result"]["docketEventDetails"]
    except (KeyError, TypeError):
        return {}
    if not ev:
        return {}
    return {"title": clean_ws(ev[0].get("docketTitle") or ""), "event": ev[0].get("description") or "", "due": (ev[0].get("dueDate") or "")[:10],
            "events": len(ev)}


def parse_filings(data):
    """[{id, date, description, files: [url]}] from a PSCDocketFilingsDetails response, newest first."""
    out = []
    for it in ((data or {}).get("result") or {}).get("result") or []:
        files = [f["link"] for f in it.get("files") or [] if f.get("link")]
        out.append({"id": it.get("documentNumber") or "", "date": (it.get("documentFiledDate") or "")[:10],
                    "description": clean_ws(it.get("description") or ""), "files": files})
    out.sort(key=lambda x: x["date"], reverse=True)
    return out


def select_filings(filings, limit):
    pool = [f for f in filings if f["files"] and not SKIP_FILING.search(f["description"])]
    key = [f for f in pool if KEY_FILING.search(f["description"])]
    key.sort(key=lambda f: (not STRONG_FILING.search(f["description"]), -int(f["date"].replace("-", "") or 0)))
    return key[:limit]


def is_key(title):
    return bool(title) and bool(KEY_TITLE.search(title)) and (bool(UTILITY.search(title)) or bool(re.search(r"need", title, re.I))) and not DROP_TITLE.search(title)


# ---------------------------------------------------------------- network ---

def api(path, params, tries=3):
    last = None
    for i in range(tries):
        try:
            r = requests.get(API + path, params=params, headers=UA, timeout=90)
            if r.status_code == 200:
                return r.json()
            last = r.status_code
        except (requests.RequestException, ValueError) as e:
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(API + path + "?" + "&".join(f"{k}={v}" for k, v in params.items()), last or "error", "harvest_psc")
    return None


def docket_numbers(years):
    nums = []
    for y in years:
        for i in range(0, 5):
            got = parse_numbers(api("SearchDocketsByDocketNumber", {"docketNumber": f"{y}0{i}"}) or {})
            nums += got
    return sorted(set(nums))


def header_of(n):
    d = api("DocketDetailsByDocketsNo", {"pageNumber": 1, "pageSize": 1, "sortFieldName": "", "sortingOrder": "", "docketNo": n, "searchKey": ""})
    return n, (parse_header(d) if d is not None else None)


def scan(years, cache_file, workers=8):
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    nums = [n for n in docket_numbers(years) if n not in cache or cache[n] is None]
    log(f"scan: {len(cache)} cached, {len(nums)} to read")
    with cf.ThreadPoolExecutor(workers) as ex:
        for n, h in ex.map(header_of, nums):
            if h is not None:
                cache[n] = h
    cache_file.write_text(json.dumps(cache))
    return cache


def list_filings(n, limit=400):
    out, page = [], 1
    while len(out) < limit:
        d = api("PSCDocketFilingsDetails", {"pageNumber": page, "pageSize": 100, "sortFieldName": "", "sortingOrder": "", "docketNumber": n, "documentType": ""})
        if not d:
            break
        out += parse_filings(d)
        if not d["result"].get("hasNextPage"):
            break
        page += 1
    return out


def download_text(url, path, max_mb):
    t = path.with_suffix(path.suffix + ".txt")
    if t.exists():
        return t.read_text(encoding="utf-8", errors="replace"), "read"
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
        return "", f"not downloaded: {size // 1_000_000} MB is over the {max_mb} MB cap (address kept)"
    data = b"".join(r.iter_content(1 << 20))
    path.write_bytes(data)
    log_download(path, url, "harvest_psc: PSC filing")
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout if data[:4] == b"%PDF" else ""
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_psc: text of the saved filing")
    return text, "read" if text.strip() else "saved, no text layer"


def fetch_docket(n, head, folder, max_dl, max_mb, fetch_file=None):
    filings = list_filings(n)
    rec = {"docket": n, "title": head.get("title", ""), "industry": "electric", "filed": "", "status": head.get("event", ""), "url": DOCKET_URL.format(n=n),
           "utility": ", ".join(sorted({u for u in re.findall(r"by ([^.]+)\.?\s*$", head.get("title", ""))}))[:200], "documents": len(filings), "filings": []}
    if filings:
        rec["filed"] = filings[-1]["date"]
    rec["filings"] = [{"date": f["date"], "description": f["description"][:200], "url": f["files"][0] if f["files"] else DOCKET_URL.format(n=n),
                       "document_id": f["id"], "filer": ""} for f in filings][:400]
    by_id = {f["document_id"]: f for f in rec["filings"]}
    cache = folder / lib.slug(n)
    cache.mkdir(parents=True, exist_ok=True)
    for f in select_filings(filings, max_dl):
        text, state = (fetch_file or download_text)(f["files"][0], cache / f"{f['id']}.pdf", max_mb)
        rec_f = by_id[f["id"]]
        rec_f["state"] = state
        if text.strip():
            (cache / f"{f['id']}.txt").write_text(text, encoding="utf-8")
            rec_f["file"] = f"{f['id']}.txt"
            log_download(cache / f"{f['id']}.txt", f["files"][0], "harvest_psc: text of the filing")
    return rec


# ---------------------------------------------------------------- siting ---

def siting_links(page_html):
    """[(label, url)] of every publicfiles.dep.state.fl.us Siting document linked from the in-process page."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"]*publicfiles\.dep\.state\.fl\.us/Siting[^"]*)"[^>]*>(.*?)</a>', page_html, re.S | re.I):
        if href not in seen:
            seen.add(href)
            out.append((clean_ws(re.sub(r"<[^>]+>|&nbsp;", " ", label)) or href.rsplit("/", 1)[-1], href.replace("&amp;", "&")))
    return out


def siting_text(page_html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page_html, flags=re.S)
    t = clean_ws(re.sub(r"<[^>]+>|&nbsp;", " ", t))
    i = t.find("Applications in Process")
    return t[i:i + 3000] if i >= 0 else t[:3000]


def siting_record(folder, max_mb, fetch_file=None, page=None):
    if page is None:
        r = requests.get(SITING, headers=UA, timeout=90)
        page = r.text if r.status_code == 200 else ""
        if not page:
            report_failure(SITING, r.status_code, "harvest_psc")
    links = siting_links(page)
    rec = {"docket": "DEP-SITING", "title": "Florida DEP Siting Coordination Office: power plant applications and modifications in process. " + siting_text(page)[:1200],
           "industry": "electric", "filed": "", "status": "in process", "url": SITING, "utility": "", "documents": len(links), "filings": []}
    cache = folder / "DEP-SITING"
    cache.mkdir(parents=True, exist_ok=True)
    for label, url in links[:12]:
        text, state = (fetch_file or download_text)(url, cache / lib.slug(url.rsplit("/", 1)[-1]), max_mb)
        f = {"date": "", "description": label[:200], "url": url, "document_id": lib.slug(url.rsplit("/", 1)[-1]), "filer": "", "state": state}
        if text.strip():
            fn = f"{f['document_id']}.txt"
            (cache / fn).write_text(text, encoding="utf-8")
            f["file"] = fn
        rec["filings"].append(f)
    return rec


# ------------------------------------------------------------------ main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--max-downloads", type=int, default=25, help="filings downloaded per docket")
    ap.add_argument("--max-mb", type=int, default=40)
    ap.add_argument("--only", help="comma-separated docket numbers, skips the scan")
    ap.add_argument("--match-only", action="store_true")
    args = ap.parse_args()
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    cache = docket_cache(args.scope)
    plants = [p for p in lib.load_plants(STATE) if not re.search(r"IRP power station", p["name"], re.I)]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    records_file = cache / "records.json"
    if args.match_only:
        recs = [lib.docket_record(r, cache) for r in json.loads(records_file.read_text(encoding="utf-8"))]
    else:
        years = list(range(int(args.since[:4]), int(time.strftime("%Y")) + 1))
        if args.only:
            heads = {n: header_of(n)[1] or {} for n in args.only.split(",")}
            numbers = list(heads)
        else:
            heads = scan(years, cache / "scan.json")
            idx = [{"docket": n, "title": h["title"], "event": h.get("event"), "url": DOCKET_URL.format(n=n)} for n, h in sorted(heads.items()) if h and is_key(h["title"])]
            (hv / "psc_index.json").write_text(json.dumps({"scanned": f"{years[0]} to {years[-1]}", "electric_key_dockets": idx}, indent=1))
            numbers = list(dict.fromkeys(list(SEEDS) + [e["docket"] for e in idx]))
            log(f"{len(heads)} dockets scanned, {len(idx)} with a key title")
        recs = []
        for n in numbers:
            log(f"docket {n}")
            rec = fetch_docket(n, heads.get(n) or {}, cache, args.max_downloads, args.max_mb)
            if n in SEEDS:
                rec["seed"] = SEEDS[n]
            rec["terms"] = ["seed"] if n in SEEDS else ["title scan"]
            recs.append(rec)
        if not args.only:
            try:
                s = siting_record(cache, args.max_mb)
                s["terms"] = ["siting office page"]
                recs.append(s)
            except requests.RequestException as e:
                report_failure(SITING, type(e).__name__, "harvest_psc")
        records_file.write_text(json.dumps(recs, indent=1), encoding="utf-8")
        recs = [lib.docket_record(r, cache) for r in recs]
    by_plant, unmatched = lib.write_psc_outputs(hv, "Florida PSC", args.since, TERMS, recs, plants, pats, time.strftime("%Y-%m-%d"),
                                                seeds=tuple(SEEDS) + ("DEP-SITING",), base_note="The docket API and the siting documents are open without a sign-in.")
    log(f"{len(recs)} dockets, {sum(1 for v in by_plant.values() if v)} plants matched, {len(unmatched)} generation dockets match no plant")


if __name__ == "__main__":
    main()
