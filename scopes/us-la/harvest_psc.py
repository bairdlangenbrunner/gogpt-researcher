"""
Harvest Louisiana Public Service Commission dockets and New Orleans City Council utility dockets before a research sweep (scope us-la).

The Louisiana Public Service Commission (LPSC) document portal, https://lpscpubvalence.lpsc.louisiana.gov (a Valence portal with Kendo grids),
answers plain POSTs with no login (probed 2026-12-10; attempts in scopes/us-la/access_attempts.jsonl):

  - POST /portal/PSC/DocketSearch with sort=DateFiled-desc&page=1&pageSize=100&group=&filter= and paramSet.DocketNumber, StartDate, EndDate,
    CompanyName (all four fields must be sent, empty or not; an empty sort gives a 500). JSON: Data[{MatterId, MatterNumber, DateFiled,
    Description}], Total. Dates are "/Date(ms)/".
  - POST /portal/PSC/DocumentSearch (sort=DateFiled-desc) with paramSet.FullText, DocketNumber, StartDate, EndDate, CompanyName, IsBulletin:
    one row per filing with its docket list. FullText searches the filings' text.
  - POST /portal/PSC/OrderSearch (sort=OrderDate-desc) with paramSet.OrderNumber, FullText, DocketNumber, CompanyName, StartDate, EndDate:
    commission orders with a synopsis.
  - GET /portal/PSC/DocketDetails?docketId=<MatterId> (the docket page: number, dates, status, description, a synopsis, companies) and
    POST /portal/PSC/Docket_Documents with sort=&page=1&pageSize=100&group=&filter=&docketId=<MatterId> (every filing with file ids).
  - GET /portal/PSC/ViewFile?fileId=<FileId, url-encoded> is the PDF itself. The address of a docket page is citable as it stands.

The City Council of New Orleans regulates Entergy New Orleans on its own (council utility dockets UD-yy-nn). Its committee page
https://council.nola.gov/committees/utility-cable-telecommunications-and-technology/ links one page per docket with a description and the
resolutions and filings as PDFs; each is read here the same way.

Steps:
  1. Find dockets since --since: a company search for each utility name and a full-text document search for each generation term.
  2. Read each docket page; for a docket that looks like generation, a data center or a resource plan (or a seed), list its filings and read
     the newest --filings (and the first, which is the application) with pdftotext (PDFs over --max-mb are listed, not read).
  3. Read the New Orleans council docket pages and their PDFs the same way.
  4. Write batches/us-la/harvest/psc_dockets.json and .md in the shared shape build_state_brief.load_harvest reads.

Offline: `python scopes/us-la/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-la/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import la_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, get, log_download, report_failure  # noqa: E402

SCOPE = "us-la"
STATE = "Louisiana"
PORTAL = "https://lpscpubvalence.lpsc.louisiana.gov"
PSC = PORTAL + "/portal/PSC"
COUNCIL = "https://council.nola.gov"
COUNCIL_PAGE = COUNCIL + "/committees/utility-cable-telecommunications-and-technology/"
UA = {"User-Agent": lib.UA}

COMPANIES = ["Entergy Louisiana", "Entergy New Orleans", "Entergy Gulf States", "Cleco Power", "Cleco Cajun", "Southwestern Electric Power",
             "SWEPCO", "Louisiana Generating", "Dixie Electric", "Louisiana Energy and Power Authority", "Lafayette Utilities",
             "Cajun Electric", "Southwest Louisiana Electric", "Valley Electric Membership", "Washington-St. Tammany", "Claiborne Electric",
             "Beauregard Electric", "Jefferson Davis Electric", "Concordia Electric", "Pointe Coupee Electric", "Northeast Louisiana Power",
             "Venture Global", "Meta Platforms", "Hyperion", "Calcasieu Pass", "Plaquemines", "CP2", "Woodside", "Driftwood",
             "Commonwealth LNG", "Sabine Pass", "Cheniere", "Argent LNG", "Lake Charles LNG"]
TERMS = ["combined cycle", "generating facility", "certification of", "power plant", "natural gas-fired", "reciprocating engine",
         "combustion turbine", "data center", "large load", "Hyperion", "Meta Platforms", "Franklin Farms", "Richland Parish",
         "cogeneration", "peaking", "resource plan", "integrated resource", "Waterford", "Nine Mile", "Lake Charles", "Perryville",
         "Westlake", "Pointe Coupee", "Little Gypsy", "Louisiana Generating", "Big Cajun", "Rodemacher", "Brame", "Cleco Cajun",
         "behind-the-meter", "backup generation", "fuel cell", "acquisition of", "repower", "retire"]
SEEDS = {"I-37764": "Entergy Louisiana 2025 integrated resource plan (the December 17, 2025 commission minutes list it)"}
GEN_TITLE = re.compile(r"generat|power plant|power station|combined|combustion|peaking|resource plan|integrated resource|data cent|large load|"
                       r"certification|certificate|acquisition|repower|retire|solar|fuel cell|energy facility|capacity|self-generation|"
                       r"cogeneration|lng", re.I)
SIGNAL = re.compile(r"certif|generat|power station|plant|combined|turbine|data cent|large load|resource plan|resource adequacy|"
                    r"acquisition|build|construct|repower|retire", re.I)


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- network ---

def post_form(path, data, tries=3):
    last = ""
    for i in range(tries):
        try:
            r = requests.post(PSC + path, data=data, headers=UA, timeout=120)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(PSC + path, "000", f"POST failed {tries} times: {last}")
    return None


def date_of(v):
    m = re.search(r"/Date\((-?\d+)\)/", v or "")
    return time.strftime("%Y-%m-%d", time.gmtime(int(m.group(1)) / 1000 + 43200)) if m else ""


def paged(path, sort, params, limit=600):
    out, page = [], 1
    while len(out) < limit:
        d = post_form(path, {"sort": sort, "page": page, "pageSize": 100, "group": "", "filter": "",
                             **{f"paramSet.{k}": v for k, v in params.items()}})
        rows = (d or {}).get("Data") or []
        out += rows
        if not rows or len(out) >= int((d or {}).get("Total") or 0):
            break
        page += 1
    return out


def docket_search(company, since):
    return paged("/DocketSearch", "DateFiled-desc", {"DocketNumber": "", "StartDate": since_us(since), "EndDate": "", "CompanyName": company})


def document_search(term, since):
    return paged("/DocumentSearch", "DateFiled-desc", {"FullText": term, "DocketNumber": "", "StartDate": since_us(since), "EndDate": "",
                                                       "CompanyName": "", "IsBulletin": "false"}, limit=300)


def order_search(term, since):
    return paged("/OrderSearch", "OrderDate-desc", {"OrderNumber": "", "FullText": term, "DocketNumber": "", "CompanyName": "",
                                                    "StartDate": since_us(since), "EndDate": ""}, limit=200)


def since_us(iso):
    y, m, d = iso.split("-")
    return f"{int(m)}/{int(d)}/{y}"


# ---------------------------------------------------------------- parsers ---

def parse_docket_page(html):
    """Docket number, dates, status, description, synopsis and companies from a DocketDetails page."""
    text = clean_ws(clean(re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)))
    def between(a, b):
        m = re.search(re.escape(a) + r"\s*(.*?)\s*" + re.escape(b), text)
        return m.group(1).strip() if m else ""
    return {"docket": between("Docket Number", "Date Opened"), "opened": between("Date Opened", "Status"),
            "status": between("Status", "Date Published"), "published": between("Date Published", "Description"),
            "description": between("Description", "Synopsis"), "synopsis": between("Synopsis", "Companies Involved"),
            "companies": [c.strip() for c in re.split(r"\s*,\s*", between("Companies Involved", "Galvez Building").split("Docket Documents")[0])
                          if c.strip()][:30]}


def parse_filings(d):
    out = []
    for r in (d or {}).get("Data") or []:
        files = [{"file_id": f["FileId"], "name": f["FileName"], "size": f.get("FileSize") or 0} for f in r.get("Files") or []]
        out.append({"date": date_of(r.get("DateFiled")), "description": clean_ws(r.get("Description") or ""), "type": r.get("DocumentType") or "",
                    "document_id": r.get("DocumentId"), "files": files})
    return out


def view_url(file_id):
    return f"{PSC}/ViewFile?fileId={quote(file_id, safe='')}"


def parse_council_index(html):
    """(docket number, title, url) of each docket page the committee page links."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="(/committees/utility-cable-telecommunications-and-technology/dockets/[^"]+)"[^>]*>(.*?)</a>', html, re.S):
        text = clean_ws(clean(label))
        m = re.match(r"(UD[- ]?\d\d-\d\d)\s*:?\s*(.*)", text)
        url = COUNCIL + href
        if m and url not in seen:
            seen.add(url)
            out.append((m.group(1).replace(" ", "-").upper() if "-" in m.group(1) else m.group(1).replace(" ", "-"), m.group(2), url))
    return out


def parse_council_page(html, url):
    text = clean_ws(clean(re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)))
    body = text.split("Home » Committees »")[-1][:3000]
    pdfs, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        if re.search(r"(?i)\.pdf|getattachment", href) and href not in seen:
            seen.add(href)
            pdfs.append({"name": clean_ws(clean(label))[:100], "url": urljoin(COUNCIL, href.replace("&amp;", "&"))})
    return body, pdfs


# ---------------------------------------------------------------- reading ---

def fetch_pdf_text(url, folder, name, max_mb, pages=60):
    """Download a PDF, save its text (first `pages` pages) and delete the PDF. Returns (text, state)."""
    folder.mkdir(parents=True, exist_ok=True)
    txt = folder / (name + ".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read (saved text)"
    pdf = folder / (name + ".pdf")
    try:
        with requests.get(url, headers=UA, timeout=300, stream=True) as r:
            if r.status_code != 200:
                return "", f"not read (status {r.status_code})"
            size = int(r.headers.get("content-length") or 0)
            if size > max_mb * 1e6:
                return "", f"listed, not read: {size / 1e6:.0f} MB is over the {max_mb} MB limit; open the address"
            with open(pdf, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    except requests.RequestException as e:
        return "", f"not read ({type(e).__name__})"
    log_download(pdf, url, "harvest_psc: filing PDF (deleted after its text was saved)")
    try:
        text = subprocess.run(["pdftotext", "-layout", "-l", str(pages), str(pdf), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        text = ""
    pdf.unlink(missing_ok=True)
    if text.strip():
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_psc: text of the filing PDF")
        return text, "read"
    return "", "no text layer (a scan); open the address"


def read_docket(rec, cache, args):
    """List the filings of one LPSC docket and read the first (the application) and the newest ones."""
    d = post_form("/Docket_Documents", {"sort": "", "page": 1, "pageSize": 100, "group": "", "filter": "", "docketId": rec["matter_id"]})
    filings = parse_filings(d)
    rec["filings"] = []
    pdfs = [(f, x) for f in filings for x in f["files"]]
    pdfs.sort(key=lambda fx: fx[0]["date"])
    chosen = pdfs[:1] + [p for p in pdfs[::-1] if re.search(r"application|testimony|petition|certif|report|order|plan|motion|settlement",
                                                            p[0]["description"], re.I)][: args.filings]
    seen = set()
    for f, x in pdfs:
        key = x["file_id"]
        item = {"date": f["date"], "description": f["description"][:200], "url": view_url(x["file_id"]), "state": "listed", "file": "",
                "size": x["size"]}
        if (f, x) in chosen and key not in seen and args.read:
            seen.add(key)
            name = lib.slug(f"{f['date']}_{x['name']}")[:100]
            text, state = fetch_pdf_text(item["url"], cache / lib.slug(rec["docket"]), name, args.max_mb)
            item["state"] = state
            if text.strip():
                item["file"] = name + ".txt"
        rec["filings"].append(item)
    rec["filings"] = rec["filings"][-80:]


def collect(args, cache):
    since = args.since
    found = {}   # matter_number -> {matter_id, terms[]}
    def note(mid, num, desc, term):
        e = found.setdefault(num, {"matter_id": mid, "desc": desc, "terms": []})
        if term not in e["terms"]:
            e["terms"].append(term)
    for c in COMPANIES:
        for r in docket_search(c, since):
            note(r["MatterId"], r["MatterNumber"], r.get("Description", ""), f"company: {c}")
        log(f"company {c}: {len(found)} dockets so far")
    for t in TERMS:
        for r in document_search(t, since):
            for dk in r.get("Dockets") or []:
                note(dk["MatterId"], dk["MatterNumber"], "", f"text: {t}")
        for r in order_search(t, since):
            for dk in r.get("Dockets") or []:
                note(dk["MatterId"], dk["MatterNumber"], r.get("Synopsis") or "", f"order text: {t}")
        log(f"term {t}: {len(found)} dockets so far")
    for num in SEEDS:
        if num not in found:
            rows = paged("/DocketSearch", "DateFiled-desc", {"DocketNumber": num, "StartDate": "", "EndDate": "", "CompanyName": ""}, limit=5)
            for r in rows:
                note(r["MatterId"], r["MatterNumber"], r.get("Description", ""), "seed")
    dockets = []
    for num, e in sorted(found.items()):
        if not re.match(r"[UIX]-", num):  # S (telecom), T (transport) and G dockets are not power
            continue
        try:
            html = requests.get(f"{PSC}/DocketDetails", params={"docketId": e["matter_id"]}, headers=UA, timeout=120).text
        except requests.RequestException:
            dockets.append({"docket": num, "error": "docket page not read"})
            continue
        p = parse_docket_page(html)
        rec = {"docket": num, "matter_id": e["matter_id"], "url": f"{PSC}/DocketDetails?docketId={e['matter_id']}", "utility": ", ".join(p["companies"][:3]),
               "filed": p["opened"], "status": p["status"], "title": clean_ws(f"{p['description']} {p['synopsis']}") or e["desc"],
               "synopsis": p["synopsis"], "terms": e["terms"], "source": "LPSC"}
        if num in SEEDS:
            rec["seed"] = SEEDS[num]
        dockets.append(rec)
    log(f"{len(dockets)} dockets read")
    for rec in dockets:
        if "error" in rec:
            continue
        if GEN_TITLE.search(rec["title"]) or rec.get("seed") or any(t.startswith("text:") and not t.startswith("text: acquisition") for t in rec["terms"]) and SIGNAL.search(rec["title"]):
            read_docket(rec, cache, args)
        else:
            rec["filings"] = []
    return dockets


def collect_council(args, cache):
    out = []
    page = get(COUNCIL_PAGE, timeout=120)
    if page.status != "200":
        return out, f"council committee page not read (status {page.status})"
    for num, title, url in parse_council_index(page.text):
        yr = int(num[3:5]) if re.match(r"UD-\d\d", num) else 0
        if yr < int(args.since[2:4]) - 2:  # keep two docket years before --since (the 2021 and 2024 plans are still current)
            continue
        p = get(url, timeout=120)
        if p.status != "200":
            out.append({"docket": num, "error": f"docket page not read (status {p.status})"})
            continue
        body, pdfs = parse_council_page(p.text, url)
        rec = {"docket": num, "url": url, "utility": "Entergy New Orleans (City Council)", "filed": "", "status": "", "title": f"{title} {body[:600]}",
               "terms": ["council committee page"], "source": "New Orleans City Council", "filings": []}
        for i, x in enumerate(pdfs[:12]):
            item = {"date": "", "description": x["name"], "url": x["url"], "state": "listed", "file": "", "size": 0}
            if args.read and i < args.filings + 2:
                name = lib.slug(x["url"].split("/")[-1])[:100]
                text, state = fetch_pdf_text(x["url"], cache / lib.slug(num), name, args.max_mb)
                item["state"] = state
                if text.strip():
                    item["file"] = name + ".txt"
            rec["filings"].append(item)
        out.append(rec)
    return out, ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--filings", type=int, default=3, help="newest filings read per generation docket (plus the first)")
    ap.add_argument("--max-mb", type=int, default=25, help="PDFs over this size are listed, not read")
    ap.add_argument("--no-read", dest="read", action="store_false", help="docket pages and filing lists only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and texts, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = [p for p in lib.load_plants(STATE) if not lib.PLACEHOLDER.search(p["name"])]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved["dockets"]]
        since = saved.get("since", args.since)
    else:
        dockets = [lib.docket_record(d, cache) for d in collect(args, cache)]
        council, err = collect_council(args, cache)
        dockets += [lib.docket_record(d, cache) for d in council]
        if err:
            log(err)
        since = args.since
    by_plant, unmatched = lib.write_psc_outputs(hv, "Louisiana Public Service Commission and New Orleans City Council", since, COMPANIES + TERMS,
                                                dockets, plants, pats, stamp, seeds=tuple(SEEDS),
                                                base_note="Filed document addresses are LPSC ViewFile links (the PDF) and docket pages.")
    log(f"{len(dockets)} dockets, {sum(1 for v in by_plant.values() if v)} plants matched, {len(unmatched)} generation dockets unmatched")


if __name__ == "__main__":
    main()
