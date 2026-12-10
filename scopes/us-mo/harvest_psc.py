"""
Harvest Missouri Public Service Commission cases before a research sweep (scope us-mo).

The commission's electronic filing system, https://efis.psc.mo.gov (EFIS), is an ASP.NET site behind an Incapsula
bot check. fetch.py earns the clearance cookie through a real Chrome once and the cookie then works from plain
`requests` (checked 2026-12-10), so this script borrows it (fetch._clearance_cookie) and drives the site's own
calls with a requests session. What was found:

  1. Case search. GET /Case/NewSearch gives the form and an anti-forgery token (a hidden field and a cookie).
     POST /Case with the form fields (X-Requested-With: XMLHttpRequest) returns JSON whose searchGridResultContent
     is an HTML table, one row per case (case number, link /Case/Display/<id>, type of case, utility type, date
     filed, subject companies, status) followed by the style of the case. Fields used: UtilityTypeList[0].Id (5 is
     Electric), CaseTypeList[0].Id (4 application for certificate, 8 certificate of convenience and necessity,
     19 merger, sale or transfer, 21 other, 22 other closed, 36 securitization), Description (a word in the title of
     any filing), FromDateFiled and ToDateFiled (m/d/yyyy), GridResultOptions.SelectedResultLimit (up to 3000).
  2. Docket sheet. GET /Case/Display/<id> lists every filing: item number, link /Case/FilingDisplay/<filing id>,
     date, type of filing, title and who filed it.
  3. Filing. GET /Case/FilingDisplay/<filing id> lists the attachments as /Document/Display/<document id>. A public
     attachment is the PDF itself (Content-Type application/pdf); a confidential one is marked in its Security column.
     Those addresses are citable as they stand.

Steps:
  1. Run the searches in QUERIES (electric cases by type since --since, and by words in a filing title: certificate,
     generating station, combustion turbine, combined cycle, natural gas, large load, data center, resource plan and
     every GEM plant name) and keep the electric cases whose number starts with EA, EO, EM, EW, EU or EF, or a seed.
  2. Read each key case's docket sheet (up to --docs filings: the application, orders, resource plan filings and
     direct testimony first), download the public attachments and extract text with pdftotext.
  3. Match every case to the scope's GEM plants (plant names in the title or filing text) and write
     batches/us-mo/harvest/psc_dockets.json (the shared list shape build_state_brief.py reads: dockets with facts and
     matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-mo/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved
filing texts under scopes/us-mo/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, docket_cache, log_download, merge_facts,  # noqa: E402
                         report_failure, sentences)

SCOPE = "us-mo"
BASE = "https://efis.psc.mo.gov"
UA_FALLBACK = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
               "Chrome/124 Safari/537.36")

# Dockets known on 2026-12-10, read whether or not a search lists them.
SEEDS = {
    "EO-2027-0098": "Ameren Missouri 2026 utility resource filing (the triennial integrated resource plan, filed 2026)",
    "EO-2024-0020": "Ameren Missouri 2023 utility resource filing (integrated resource plan; the 2025 change in preferred plan added the Sioux 2,100 MW and 1,200 MW combined cycle and 1,200 MW of combustion turbines)",
    "EO-2025-0235": "Ameren Missouri notice of a change in its preferred resource plan (February 2025)",
    "EO-2026-0088": "Ameren Missouri 2025 integrated resource plan annual update report",
    "EO-2026-0188": "Evergy Missouri Metro 2026 integrated resource plan annual update",
    "EO-2026-0189": "Evergy Missouri West 2026 integrated resource plan annual update",
    "EO-2025-0250": "Evergy Missouri Metro 2025 integrated resource plan annual update",
    "EO-2025-0251": "Evergy Missouri West 2025 integrated resource plan annual update",
    "EO-2024-0153": "Evergy Missouri Metro 2024 triennial integrated resource plan",
    "EO-2024-0154": "Evergy Missouri West 2024 triennial integrated resource plan",
    "EO-2024-0280": "Liberty (Empire District Electric) 2025 triennial integrated resource plan",
    "EO-2026-0230": "Liberty (Empire District Electric) 2026 annual update to its integrated resource plan",
    "EA-2026-0226": "Ameren Missouri application for certificates for a natural gas electrical generation facility (March 2026)",
    "EA-2025-0075": "Evergy Missouri West and Metro application for certificates for natural gas electrical production facilities (September 2024)",
    "EA-2026-0343": "Evergy Metro and Missouri West application for certificates for a natural gas production facility and a battery (June 2026)",
    "EA-2025-0299": "Liberty application for a certificate to support resource adequacy (April 2025)",
    "EO-2025-0154": "Evergy Metro and Missouri West joint application of November 2024",
    "EA-2027-0112": "Ameren Transmission Company of Illinois certificate (read for generation connected to it)",
    "EA-2027-0113": "Ameren Missouri permission and approval application filed 2026-10-14 (the fuel cell request)",
    "EA-2027-0163": "Ameren Missouri application of 2026-12-03 for certificates for renewable generation and battery storage (read for gas or retirements)",
}
KEY_NUMBER = re.compile(r"^(EA|EO|EM|EW|EU|EF|EC|EE)-\d{4}-\d{4}$")
GEN_STYLE = re.compile(r"generat|power plant|power station|energy center|combined[- ]cycle|combustion|peaker|peaking|resource plan|"
                       r"resource filing|integrated resource|certificate|convenience and necessity|data cent|natural gas|gas[- ]fired|"
                       r"large load|megawatt|\bMW\b|retire|retirement|repower|conversion|acquisition|purchase and sale|"
                       r"self[- ]generation|behind[- ]the[- ]meter|securiti", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission|convert", re.I)
KEY_TYPES = ("Order", "Application", "Integrated Resource Planning", "Report", "Testimony", "Notice", "Exhibit", "Comments", "Response")
MATCH_BLOB_MIN = 6

# (label, form fields). Electric is utility type 5. Dates are m/d/yyyy.
def queries(since_us):
    base = {"UtilityTypeList[0].Id": "5", "FromDateFiled": since_us}
    q = [(f"electric, case type {name}", {**base, "CaseTypeList[0].Id": cid})
         for cid, name in (("4", "application for certificate"), ("8", "certificate of convenience and necessity (closed)"),
                           ("19", "merger, sale or transfer"), ("21", "other"), ("22", "other (closed)"), ("36", "securitization"))]
    words = ["Certificate of Convenience", "generating", "combustion turbine", "combined cycle", "natural gas", "large load",
             "data center", "Integrated Resource", "Resource Plan", "Utility Resource Filing", "retire", "Energy Center",
             "power station", "Castle Bluff", "Big Hollow", "Mullin Creek", "White Cloud", "Turney", "Blue Valley", "McCartney",
             "West Alton", "Buchanan Bluffs", "State Line", "Sioux", "Rush Island", "Labadie", "Thomas Hill", "Montrose",
             "Sibley", "Iatan", "New Madrid", "Hannibal", "Marshall Energy", "Associated Electric", "City Utilities",
             "Independence Power", "Large Load Customer", "Amazon", "Google", "Meta", "Microsoft", "QTS", "Diode"]
    q += [(f"electric, filing title has '{w}'", {**base, "Description": w}) for w in words]
    return q


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


# ---------------------------------------------------------------- parsers ---

def parse_search(payload):
    """Cases of an EFIS search reply (the JSON dict or its searchGridResultContent HTML): number, id, address, type, utility,
    filed (YYYY-MM-DD), companies, status and style."""
    t = payload.get("searchGridResultContent", "") if isinstance(payload, dict) else (payload or "")
    out = []
    for blk in re.split(r'<tr>\s*<td data-label="Case No\.">', t)[1:]:
        m = re.search(r'href="(?:https://efis\.psc\.mo\.gov)?/Case/Display/(\d+)"[^>]*>\s*([A-Z]{2}-\d{4}-\d{4})\s*<', blk)
        if not m:
            continue
        cell = lambda label: text_of((re.search(r'data-label="%s"[^>]*>(.*?)</td>' % re.escape(label), blk, re.S) or [None, ""])[1])
        style = re.search(r"Style of Case:.*?</span>\s*<br[^>]*/>\s*(.*?)\s*</div>", blk, re.S)
        comps = [text_of(c) for c in re.findall(r'<li>\s*(.*?)</li>', (re.search(r'data-label="Subject Companies"[^>]*>(.*?)</td>', blk, re.S) or [None, ""])[1], re.S)]
        out.append({"docket": m.group(2), "case_id": m.group(1), "url": f"{BASE}/Case/Display/{m.group(1)}", "type": cell("Type of Case"),
                    "utility_type": cell("Utility Type"), "filed": us_date(cell("Date Filed")), "companies": [c for c in comps if c],
                    "status": cell("Status"), "title": text_of(style.group(1)) if style else ""})
    return out


def parse_docket_sheet(html):
    """Filings of a /Case/Display page: item, filing id, address, date, type, title and filer, newest first."""
    out = []
    for tr in re.findall(r'<tr class="trFiling"[^>]*>(.*?)</tr>', html, re.S):
        m = re.search(r'href="/Case/FilingDisplay/(\d+)"[^>]*>\s*(\d+)\s*<', tr)
        if not m:
            continue
        cell = lambda label: text_of((re.search(r'data-label="%s"[^>]*>(.*?)</td>' % re.escape(label), tr, re.S) or [None, ""])[1])
        sort = re.search(r'class="sortText"[^>]*>\s*([\d-]+)', tr)
        out.append({"filing_id": m.group(1), "item": int(m.group(2)), "url": f"{BASE}/Case/FilingDisplay/{m.group(1)}",
                    "filed": sort.group(1) if sort else us_date(cell("Date Filed")), "doctype": cell("Type of Filing"),
                    "title": cell("Title of Filing"), "note": cell("Filed on Behalf of")})
    return out


def parse_filing(html):
    """Attachments of a /Case/FilingDisplay page: document id, address, file name and security (Public or not)."""
    out = []
    for m in re.finditer(r'<a [^>]*href="/Document/Display/(\d+)"[^>]*>(.*?)</a>(.*?)(?=<a [^>]*href="/Document/Display/|</table>|$)', html, re.S):
        tail = text_of(m.group(3))
        sec = re.search(r"\b(Public|Confidential|Highly Confidential|Proprietary)\b", tail)
        out.append({"document_id": m.group(1), "url": f"{BASE}/Document/Display/{m.group(1)}", "name": text_of(m.group(2)),
                    "security": sec.group(1) if sec else ""})
    return out


def title_of(text):
    """The 'In the Matter of ...' sentence of a filing's first pages, or ''."""
    t = re.sub(r"\s+", " ", text or "")
    m = re.search(r"(In the Matter of .{20,320}?)(?: File No\.| Case No\.| Docket| Re:|\bDear\b|$)", t, re.I)
    return m.group(1).strip() if m else ""


# ---------------------------------------------------------------- network ---

class Efis:
    """One EFIS session: the clearance cookie from fetch.py, the anti-forgery token, and paced calls."""

    def __init__(self):
        sys.path.insert(0, str(REPO / "scripts"))
        import fetch
        self.fetch = fetch
        self.s = requests.Session()
        self.token = ""
        self.ua = UA_FALLBACK
        self.refresh()

    def refresh(self):
        ck, ua = self.fetch._clearance_cookie(BASE + "/")
        if not ck:
            self.fetch.fetch_page(BASE + "/", timeout=120)      # earns the cookie through a real Chrome
            ck, ua = self.fetch._clearance_cookie(BASE + "/")
        self.ua = ua or UA_FALLBACK
        self.s = requests.Session()
        self.s.headers["User-Agent"] = self.ua
        for kv in (ck or "").split("; "):
            k, _, v = kv.partition("=")
            if k:
                self.s.cookies.set(k, v, domain="efis.psc.mo.gov")
        r = self.s.get(BASE + "/Case/NewSearch", timeout=120)
        m = re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', r.text)
        self.token = m.group(1) if m else ""
        if not self.token:
            report_failure(BASE + "/Case/NewSearch", r.status_code, "no anti-forgery token (clearance cookie missing or refused)")

    def get(self, path, tries=3):
        for i in range(tries):
            try:
                r = self.s.get(BASE + path if path.startswith("/") else path, timeout=180)
                if r.status_code == 200 and "Incapsula" not in r.text[:3000]:
                    return r
                if r.status_code in (403, 429) and i == 1:
                    self.refresh()
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        report_failure(BASE + path, "000", "EFIS GET failed three times")
        return None

    def search(self, fields, limit="1000", tries=3):
        data = {"__RequestVerificationToken": self.token, "GridResultOptions.SelectedResultLimit": limit, "IncludeOnlyActiveCases": "false", **fields}
        for i in range(tries):
            try:
                r = self.s.post(BASE + "/Case", data=data, headers={"X-Requested-With": "XMLHttpRequest"}, timeout=240)
                if r.status_code == 200:
                    return r.json()
                if r.status_code in (400, 403) and i == 0:
                    self.refresh()
                    data["__RequestVerificationToken"] = self.token
            except (requests.RequestException, ValueError):
                pass
            time.sleep(4 * (i + 1))
        report_failure(BASE + "/Case", "000", "EFIS case search failed three times")
        return None


def pdf_text_pages(path, first=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(first)] if first else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def save_attachment(efis, att, folder, max_mb=120):
    """Download one public attachment into the cache (reused on a later run) and write its text. Returns (text, state)."""
    name = slug(f"{att['document_id']}_{att['name']}")
    path, txt = folder / (name.removesuffix(".pdf") + ".pdf"), folder / (name.removesuffix(".pdf") + ".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    if att.get("security") and att["security"] != "Public":
        return "", f"not read ({att['security']})"
    if not path.exists():
        r = None
        for i in range(3):
            try:
                r = efis.s.get(att["url"], timeout=300)
                if r.status_code == 200 and r.content[:4] == b"%PDF" and len(r.content) < max_mb * 1_000_000:
                    path.write_bytes(r.content)
                    log_download(path, att["url"], "harvest_psc: EFIS public attachment")
                    break
                if r.status_code in (403, 429):
                    efis.refresh()
                r = None
            except requests.RequestException:
                r = None
            time.sleep(3 * (i + 1))
        if r is None:
            report_failure(att["url"], "000", "EFIS attachment download failed three times, or it is not a PDF under the size cap")
            return "", "not read (download failed, not a PDF, or over the size cap)"
    text = pdf_text_pages(path, 120)
    state = "read" if text.strip() else "saved, no text layer"
    txt.write_text(text, encoding="utf-8")
    log_download(txt, att["url"], "harvest_psc: text of the saved PDF")
    return text, state


def pick_filings(filings, limit):
    """The filings worth reading, in the order of KEY_TYPES then newest first, at most `limit`."""
    def rank(f):
        t = f["doctype"]
        r = next((i for i, k in enumerate(KEY_TYPES) if t.lower().startswith(k.lower())), len(KEY_TYPES))
        if re.search(r"direct testimony|application|certificate|plan|order", f["title"], re.I):
            r -= 0.5
        return (r, f["filed"] and -int(f["filed"].replace("-", "")))
    return sorted(filings, key=rank)[:limit]


def read_docket(efis, rec, cache, docs_limit):
    """Docket sheet, then the key filings' public attachments as text. Returns the filings list (each with url, state, text_file)."""
    folder = cache / slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    page = efis.get(f"/Case/Display/{rec['case_id']}")
    if page is None:
        return [], "docket sheet not read"
    sheet = parse_docket_sheet(page.text)
    (folder / "_sheet.json").write_text(json.dumps(sheet, indent=1), encoding="utf-8")
    out = []
    for f in pick_filings(sheet, docs_limit):
        fp = efis.get(f"/Case/FilingDisplay/{f['filing_id']}")
        atts = parse_filing(fp.text) if fp is not None else []
        read = None
        for a in atts:
            if not a["name"].lower().endswith(".pdf"):
                continue
            text, state = save_attachment(efis, a, folder)
            if text.strip():
                read = {"doctype": f["doctype"], "filed": f["filed"], "note": f"{f['title']} ({f['note']})", "url": a["url"],
                        "filing_url": f["url"], "state": state,
                        "text_file": slug(f"{a['document_id']}_{a['name']}").removesuffix(".pdf") + ".txt"}
                break
        out.append(read or {"doctype": f["doctype"], "filed": f["filed"], "note": f"{f['title']} ({f['note']})", "url": f["url"],
                            "filing_url": f["url"], "state": "listed, no public PDF read" if atts else "listed"})
    return out, f"{len(sheet)} filings on the sheet"


# ------------------------------------------------------- matching, facts ---

# Words of a case title or filing text that tie a case to a GEM plant, by GEM location ID.
PLANT_PATTERNS = {
    "L100001088998": [r"amazon data services", r"stl ?100", r"new florence"],
    "L100000402335": [r"audrain (generating|power|county)"],
    "L100001047875": [r"big hollow"],
    "L100000104014": [r"blue valley"],
    "L100001088986": [r"buchanan bluffs"],
    "L100001023661": [r"castle bluff"],
    "L100000401549": [r"dogwood (energy|facility)"],
    "L100000401905": [r"empire energy center|riverton"],
    "L100000401725": [r"essex (power|plant)"],
    "L100000409240": [r"fairgrounds"],
    "L100000402030": [r"greenwood (power|energy|station)"],
    "L100000104016": [r"hawthorn"],
    "L100000401726": [r"holden"],
    "L100000104019": [r"james river"],
    "L100000104029": [r"twitty"],
    "L100000104021": [r"lake road"],
    "L100000401817": [r"mccartney"],
    "L100000104022": [r"meramec"],
    "L100000409232": [r"mexico (power|energy|station)"],
    "L100000409231": [r"moberly (power|energy|station)"],
    "L100000409230": [r"moreau"],
    "L100001042998": [r"mullin creek"],
    "L100000401727": [r"nodaway (power|energy|station)"],
    "L100000409246": [r"northeast (power|station|generating)"],
    "L100000402339": [r"peno creek"],
    "L100000402032": [r"ralph green"],
    "L100000402033": [r"south harper"],
    "L100000401728": [r"st\.? francis"],
    "L100000401555": [r"state line (combined|power|energy|generating)"],
    "L100001023583": [r"turney"],
    "L100001047876": [r"west alton|sioux (energy|power|2|combined|plant).{0,40}(2,?100|combined cycle)|2,?100 ?(MW|megawatt)"],
    "L100001088958": [r"white cloud"],
}
GEN_ONLY = re.compile(r"generat|power plant|power station|energy center|combined[- ]cycle|combustion|peaker|data cent|self[- ]generation|resource plan|resource filing|integrated resource", re.I)


def load_plants(csv_path=None):
    plants, seen = [], set()
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Missouri" or r["Country/Area"] != "United States" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "owners": (r.get("Owner(s)") or "").lower(),
                           "county": r.get("Local area (taluk, county)") or ""})
    return plants


def pick_lines(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    """Contract facts of one filing: megawatts, equipment, in_service, retirement and location lines."""
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, missouri|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, filing):
    t = folder / filing.get("text_file", "")
    return t.read_text(encoding="utf-8", errors="replace") if filing.get("text_file") and t.exists() else ""


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A case in the shared shape: docket, utility, filed, title, url plus facts from the saved filing texts."""
    d = dict(rec)
    d["utility"] = d.get("utility") or "; ".join(d.get("companies") or []) or d.get("company", "")
    d["filed"] = d.get("filed") or d.get("first_filed", "")
    d["url"] = d.get("url") or (f"{BASE}/Case/Display/{d['case_id']}" if d.get("case_id") else "")
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f)
        if text.strip():
            f["facts"] = doc_facts(text)
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    if not d.get("title") and blob:
        d["title"] = title_of(blob[0][:6000])
    return d


def is_key(d):
    t = d.get("title") or ""
    if d["docket"] in SEEDS:
        return True
    if WIRES.search(t) and not GEN_ONLY.search(t):
        return False
    return bool(GEN_STYLE.search(t))


def match_docket(plant, d, others_by_title=False):
    facts = " ".join(x for v in (d.get("facts") or {}).values() for x in v)
    head = " ".join([d.get("title", ""), d.get("seed", ""), " ".join(f.get("note", "") for f in d.get("filings") or []), facts]).lower()
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the case title or a filing title"
    if others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the filings read, check the case is about this plant" if n >= MATCH_BLOB_MIN else None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants)
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, dockets, plants, stamp, harvested=None, failed=()):
    """psc_dockets.json (shared list shape) and psc_dockets.md."""
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d)
    unmatched = [d["docket"] for d in dockets if d.get("key") and d["docket"] not in matched]
    # build_state_brief.load_harvest reads "companies" as a list of dicts (Wyoming); here it is a list of names, already joined into "utility"
    slim = [{k: v for k, v in d.items() if k not in ("text_blob", "companies")} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "failed_queries": list(failed), "dockets": slim, "by_plant": by_plant,
                                                    "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Missouri Public Service Commission cases, {stamp}", "",
         f"Electric cases with a generation, plan, certificate or large-load title filed since {since}, plus seeds: {len(dockets)}. "
         "Case and attachment addresses below (efis.psc.mo.gov) are citable as they stand.", "",
         "## Cases matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation cases that match no GEM plant", ""]
    L += [f"- {k}: {(by_id[k].get('title') or 'title not read')[:260]} ({by_id[k].get('url', '')})" for k in unmatched] or ["None."]
    L += ["", "## Searches that failed", ""] + ([f"- {w}" for w in failed] or ["None."]) + ["", "## All cases read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r.get('title') or 'not read'}",
              f"- {r.get('type', '')}, {r.get('utility_type', '')}, filed {r.get('filed') or 'date not shown'}, status {r.get('status') or 'not shown'}; {r.get('utility') or ''}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r["matched"]]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in r.get("filings", []):
            if f.get("url"):
                L.append(f"- Filing {f['doctype']} on {f['filed']} ({f.get('state', 'listed')}): {f['url']} {f.get('note', '')[:80]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01", help="search cases with filings on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filings read per key case")
    ap.add_argument("--max-read", type=int, default=60, help="key cases whose filings are downloaded (seeds always)")
    ap.add_argument("--dockets", help="comma-separated case numbers to read as well")
    ap.add_argument("--no-docs", action="store_true", help="case lists only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"),
                                            saved.get("harvested"), saved.get("failed_queries") or [])
        log(f"{sum(1 for v in by_plant.values() if v)} plants with cases; {len(unmatched)} unmatched generation cases")
        return

    efis = Efis()
    since_us = dt.date.fromisoformat(args.since).strftime("%m/%d/%Y").lstrip("0").replace("/0", "/")
    seen, failed = {}, []
    for label, fields in queries(since_us):
        j = efis.search(fields)
        if not j or not j.get("isValid"):
            failed.append(label)
            continue
        found = parse_search(j)
        new = 0
        for c in found:
            if c["utility_type"] and c["utility_type"] != "Electric":
                continue
            if c["docket"] not in seen:
                seen[c["docket"]] = {**c, "queries": [label]}
                new += 1
            else:
                seen[c["docket"]]["queries"].append(label)
        log(f"{label}: {len(found)} cases, {new} new")
    seeds = dict(SEEDS)
    for d in [x.strip() for x in (args.dockets or "").split(",") if x.strip()]:
        seeds.setdefault(d, "named on the command line")
    for k in seeds:
        if k not in seen:
            j = efis.search({"SubmissionNumber": k})
            for c in parse_search(j or {}):
                if c["docket"] == k:
                    seen[k] = {**c, "queries": ["seed"]}
            if k not in seen:
                failed.append(f"seed {k} not found")
    cands = {k: v for k, v in seen.items() if k in seeds or (KEY_NUMBER.match(k) and (GEN_STYLE.search(v.get("title") or "") or v["docket"][:2] in ("EA",)))}
    log(f"{len(seen)} electric cases found, {len(cands)} key")
    out, n_read = [], 0
    for k, rec in sorted(cands.items(), key=lambda kv: kv[1].get("filed") or "", reverse=True):
        rec = {**rec, "seed": seeds.get(k, "")}
        if not args.no_docs and (n_read < args.max_read or k in seeds):
            rec["filings"], note = read_docket(efis, rec, cache, args.docs)
            n_read += 1
        else:
            rec["filings"] = []
        out.append(docket_record(rec, cache))
        log(f"{k}: {(out[-1].get('title') or 'title not read')[:90]}")
    by_plant, unmatched = write_outputs(hv, args.since, out, plants, time.strftime("%Y-%m-%d"), failed=failed)
    log(f"{sum(1 for v in by_plant.values() if v)} plants with cases; {len(unmatched)} unmatched generation cases")
    log("done")


if __name__ == "__main__":
    main()
