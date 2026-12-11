"""
Harvest Indiana Utility Regulatory Commission (IURC) cases on generation before a research sweep.

The commission rules on every certificate of public convenience and necessity (a "Certificate of
Need" petition, IC 8-1-8.5), clean energy project, integrated resource plan review, retirement,
large load and economic development matter of Duke Energy Indiana, NIPSCO, AES Indiana, CenterPoint
Energy Indiana South, Indiana Michigan Power, Hoosier Energy, Wabash Valley and the municipal
utilities that come before it. Nothing needs a sign-in. What was found (2026-12-10):

  1. The IURC Online Services Portal (https://iurc.portal.in.gov/, a Power Apps portal) draws its
     search page from a companion web service,
     https://zus1iurcprodd365companionappmaster-appservice.azurewebsites.net, and the page's reCAPTCHA
     is checked only in the browser: the JSON calls the page makes answer a plain request.
       POST /api/search/advanced  {txtCause, txtSubDocket, ddlPetitionType, ddlCaseStatus, ddlIndustry,
         txtParties, ddlUtilities, txtDateBegin, txtDateEnd, txtFilingDateBegin, txtFilingDateEnd,
         txtOrderDateBegin, txtOrderDateEnd, txtPageNumber}
       gives ten cases a page (cause number, sub docket, industry, petition type, status, petition date,
       parties and iurc_legalcaseid). Every field is sent, blank when unused. Dates need both ends
       (txtDateBegin and txtDateEnd, m/d/yyyy). A search answers at most 5,000 cases, so the year is the
       window. The pick lists are GET /api/list/petitiontypes and /api/list/industrytypes/all (values are
       GUIDs).
       POST /api/document/filings|orders|exhibits, /api/list/hearings|parties  {"txtPageNumber": n, "Id": legalcaseid}
       list a case's filings (twenty a page), orders, exhibits, hearings and parties.
  2. The case page, https://iurc.portal.in.gov/docketed-case-details/?id=<legalcaseid>, holds the
     caption (the full title of the petition), which the search does not return.
  3. A filing's link, https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/<guid>/<guid>?file=<name>,
     returns the PDF with no sign-in. That address is what a note cites.
  4. The IURC's own integrated resource plan pages
     (https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans) hold each
     utility's plan, the comments and the director's report; irp_plans.json lists them.

Steps:
  1. Read every case filed from --from-year (default 2021) year by year, cached in work/psc/years/
     (the current and previous year are read again), and keep the electric ones.
  2. Read each electric case's caption (cached in work/psc/captions.json) and keep the ones about
     generation, a resource plan, a retirement, a large load or economic development, plus the
     hand-checked list KNOWN_CASES.
  3. For each key case read its parties, hearings and orders, list its filings, and download the
     petition, testimony, orders and plans (capped, newest first after the petition) into
     scopes/us-in/work/psc/<case>/ (not committed), keeping the lines that give technology,
     megawatts, maker and model, in-service and retirement years and location.
  4. Match cases to the Indiana plants in the scoped GEM export: the hand-checked list, a plant's name
     in the caption (strong), or in the documents read five or more times; an IRP placeholder plant
     matches the cases of its utility.

Output, in batches/us-in/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; one
entry per case, "docket" is the cause number) and psc_dockets.md. Public comment writers and
filer names are not kept. Nothing here stages a record.

Usage (from the repo root):
    python scopes/us-in/harvest_psc.py                     # from 2021, read key documents
    python scopes/us-in/harvest_psc.py --no-docs           # list cases, download nothing
    python scopes/us-in/harvest_psc.py --cases 46443       # only these cause numbers
    python scopes/us-in/harvest_psc.py --match-only batches/us-in/harvest/psc_dockets.json
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download,  # noqa: E402
                         merge_facts, report_failure, sentences)

from paths import load_scope_module  # noqa: E402

_permits = load_scope_module("us-in", "harvest_permits")
load_plants, words = _permits.load_plants, _permits.words

PORTAL = "https://iurc.portal.in.gov"
API = "https://zus1iurcprodd365companionappmaster-appservice.azurewebsites.net"
CASE = PORTAL + "/docketed-case-details/?id={cid}"
IRP_PAGE = "https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans"
OUT = REPO / "batches" / "us-in" / "harvest"
WORK = docket_cache("us-in")

ELECTRIC = re.compile(r"electric", re.I)
BLANK = {"txtCause": "", "txtSubDocket": "", "ddlPetitionType": "", "ddlCaseStatus": "", "ddlIndustry": "",
         "txtParties": "", "ddlUtilities": "", "txtDateBegin": "", "txtDateEnd": "", "txtFilingDateBegin": "",
         "txtFilingDateEnd": "", "txtOrderDateBegin": "", "txtOrderDateEnd": "", "txtPageNumber": "1"}

# Cases read whatever the lists say, with the GEM plants each is about (hand-checked 2026-12-10). An
# empty list means the case is read and matched by name. Cause numbers; a sub docket case is named
# "<cause> <sub docket>".
KNOWN_CASES = {
    "46443": ["L100000103895"],     # I&M, 1,520 MW Rockport NGCC certificate of public convenience and necessity
    "46301": [],                    # EGR (electric generation resources) petitions
    "46215": [],                    # I&M 2024 integrated resource plan
    "46155": [],                    # Duke Energy Indiana 2024 integrated resource plan
    "46172": [],                    # NIPSCO 2024 integrated resource plan
    "46317": [],                    # AES Indiana 2025 integrated resource plan
    "46333": [],                    # CenterPoint (SIGECO) 2025 integrated resource plan
    "46489": [],                    # Hoosier Energy 2026 integrated resource plan
    "46036": [],                    # Hoosier Energy 2023 integrated resource plan
    "46067": [],                    # Wabash Valley 2023 integrated resource plan
    "46395": [],                    # IMPA certificate of need, filed 2026-04-22
    "46398": [],                    # IMPA merger petition, filed 2026-04-27
    "46505": [],                    # Wabash Valley certificate of need, filed 2026-11-25
}

# Placeholder plants named "<owner> <year> IRP power station N": the words that find the owner's
# cases (lower case), and the plants named in a plant's own name are matched like any other.
PLACEHOLDER_OWNER = {
    "aes indiana": r"aes indiana|indianapolis power",
    "nipsco": r"nipsco|northern indiana public service",
    "hoosier energy": r"hoosier energy",
    "impa": r"indiana municipal power|\bimpa\b",
    "wvpa": r"wabash valley",
    "indiana michigan power": r"indiana michigan power|\bi ?& ?m\b",
}

# GEM plant -> regexes over a case's caption and documents (lower case).
PSC_KNOWN = {pid: list(v.get("names", [])) for pid, v in _permits.KNOWN.items()}
for pid, pats in {
    "L100000103895": [r"rockport"], "L100000103885": [r"edwardsport"], "L100000103880": [r"\bcayuga\b"],
    "L100000103889": [r"\bgibson\b"], "L100000103893": [r"petersburg"], "L100000103891": [r"\bmerom\b"],
    "L100000103896": [r"schahfer"], "L100000103886": [r"culley"], "L100000103878": [r"\bbrown (generating|station|unit|plant)", r"a\.? ?b\.? brown"],
    "L100000401876": [r"henry county"], "L100000401879": [r"wheatland"], "L100000401878": [r"noblesville"],
    "L100000402134": [r"sugar creek"], "L100000402012": [r"\banderson (station|power|generating)"],
    "L100000401562": [r"lawrence (county )?(generating|station)"], "L100000402005": [r"worthington"],
    "L100000401550": [r"vermillion (energy|generating|station)"], "L100000103883": [r"eagle valley"],
    "L100000402014": [r"harding street"], "L100000401563": [r"georgetown"],
    "L100000402036": [r"montpelier"], "L100000402521": [r"whiting clean energy"],
    "L100001023645": [r"sycamore riverside"], "L100001025708": [r"maple creek"],
}.items():
    PSC_KNOWN.setdefault(pid, [])
    PSC_KNOWN[pid] = list(dict.fromkeys(PSC_KNOWN[pid] + pats))

GEN = re.compile(r"generat|power plant|certificate(s)? of public convenience|\bCPCN\b|\bCPCN\b|8-1-8\.5|8-1-8\.8|"
                 r"clean energy project|merchant|capacity|turbine|combined[- ]cycle|simple[- ]cycle|peak|"
                 r"acqui|purchase of .{0,60}(facilit|plant|station)|integrated resource|\bIRP\b|resource plan|"
                 r"request for proposal|\bRFP\b|data cent|large load|economic development|retire|"
                 r"cogenerat|megawatt|\bMW\b|energy center|power station|\bgas[- ]fired|special contract|"
                 r"electric generation resource|\bEGR\b|8-1-8\.4|rate base preapproval|reliability|dispatchable|"
                 r"fuel supply|steam|conversion|repower|co-?fir", re.I)
WIRES = re.compile(r"transmission|\bkv\b|substation|\bline\b|right[- ]of[- ]way|distribution|tdsic|meter|rate case|"
                   r"tariff|storm|vegetation|customer", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage|ev charging|electric vehicle", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined[- ]cycle|simple[- ]cycle|peak|reciprocating|generat|"
                 r"power plant|energy center|power station|data cent|large load|resource plan|"
                 r"integrated resource|\bIRP\b|request for proposal|\bRFP\b|convenience|"
                 r"acqui|retire|capacity|special contract|8-1-8\.5|8-1-8\.8|\bEGR\b|co-?fir|conversion", re.I)
KEY_TYPES = {"Certificate of Need", "Clean Energy Project", "Integrated Resource Plan (IRP)", "EGR", "LLC Project",
             "Rate Base Preapproval", "Economic Development", "Environmental Compliance", "Federal Mandate",
             "Relinquishment"}
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir|co-?fir|"
                  r"gas conversion|convert(ed|ing)? to (natural )?gas|NGCC|CCGT", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"commence(ment of)? construction|construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? indiana|"
                      r"latitude|longitude|acres? (site|parcel|tract)", re.I)
LATLON = re.compile(r"\b(3[7-9]\.\d{3,}|4[0-2]\.\d{3,})[\s,;/°N-]{1,12}(8[4-8]\.\d{3,})\b")
DOC_PRIORITY = re.compile(r"petition|application|testimony|order|report|settlement|stipulation|exhibit|"
                          r"resource plan|\bIRP\b|request for proposal|\bRFP\b|supplement|notice of|"
                          r"construction|commencement|siting|site|certificate", re.I)
DOC_SKIP = re.compile(r"appearance|certificate of service|affidavit|proof of publication|transcript|"
                      r"motion (for|to) (confidential|intervene|withdraw|deviat|extend|leave)|confidential|"
                      r"exhibit list|witness list|hearing video|cover letter|letter of counsel|"
                      r"notice of (appearance|substitution)|proposed order|response to docket", re.I)


def log(msg):
    print(f"[harvest-in-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    s = str(s or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def case_name(row):
    """46443, or '45557 TDSIC 10' when the case has a sub docket."""
    sub = (row.get("iurc_subdocketnumber") or "").strip()
    return f"{row['iurc_docketnumber']}" + (f" {sub}" if sub and sub.upper() != "NONE" else "")


def parties_of(s):
    """['Indiana Michigan Power Company', 'Office of the Utility Consumer Counselor', ...] from the search string."""
    s = re.sub(r",\s*(Inc|LLC|L\.L\.C|LP|L\.P|Co|Corp|Ltd)\b", r" \1", re.sub(r"[​]", "", s or ""))
    return [clean_ws(p) for p in re.split(r",\s*[​\s]*(?=[A-Z])", s) if clean_ws(p)]


INTERVENOR = re.compile(r"citizens action|consumer counselor|attorney general|industrial group|industrial customers|"
                        r"steel dynamics|sierra club|earthjustice|clean grid|nucor|walmart|kroger|hoosier environmental|"
                        r"vote solar|advanced energy|ecoamerica|big box|alliance for|coalition|city of|town of|county", re.I)


def petitioner(parties):
    """The party that filed: the first one that is not a consumer advocate, industrial group or other intervenor."""
    for p in parties:
        if not INTERVENOR.search(p):
            return p
    return parties[0] if parties else ""


def case_row(row, industry_names):
    parties = parties_of(row.get("iurc_forpetionersearch"))
    return {"docket": case_name(row), "cause": row["iurc_docketnumber"], "sub": row.get("iurc_subdocketnumber") or "",
            "id": row["iurc_legalcaseid"], "service": row.get("iurc_industry") or "", "category": row.get("iurc_petitiontypeid") or "",
            "status": row.get("iurc_casestatustype") or "", "filed": iso(row.get("iurc_petitiondate")),
            "utility": petitioner(parties), "parties": parties[:8], "title": ""}


def parse_caption(text):
    m = re.search(r"Caption/Description\s*(.*?)\s*Parties\b", re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text or ""))))
    return clean_ws(m.group(1)) if m else ""


class Iurc:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA})
        self.failed = []
        self.picklists = {}

    def _try(self, fn, what, url):
        err = ""
        for attempt in range(3):
            try:
                r = fn()
                if r.status_code == 200:
                    return r
                err = str(r.status_code)
            except requests.RequestException as e:
                err = "000"
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        self.failed.append(url)
        report_failure(url, err, f"{what} failed three times")
        return None

    def post(self, ep, body):
        r = self._try(lambda: self.s.post(f"{API}/api/{ep}", json=body, timeout=120), "commission call", f"{API}/api/{ep}")
        try:
            return r.json() if r is not None else None
        except ValueError:
            return None

    def get_json(self, ep):
        r = self._try(lambda: self.s.get(f"{API}/api/{ep}", timeout=120), "commission call", f"{API}/api/{ep}")
        try:
            return r.json() if r is not None else None
        except ValueError:
            return None

    def search(self, **kw):
        """Every case matching the filters, page by page (ten a page; 5,000 is the most one search returns)."""
        rows, page, total = [], 1, None
        while True:
            body = {**BLANK, **kw, "txtPageNumber": str(page)}
            d = self.post("search/advanced", body)
            if not d or not isinstance(d, dict):
                return rows if rows else None
            total = d.get("recordsTotal", 0)
            rows += d.get("data") or []
            if not d.get("data") or len(rows) >= total or page >= 500:
                return rows
            page += 1

    def rows(self, ep, cid, pages=40):
        """Every row of a paged case list (filings and exhibits come twenty a page, a list in one)."""
        out, seen = [], set()
        for page in range(1, pages + 1):
            d = self.post(ep, {"txtPageNumber": page, "Id": cid})
            data = d if isinstance(d, list) else (d or {}).get("data") or []
            new = [x for x in data if json.dumps(x, sort_keys=True) not in seen]
            if not new:
                break
            for x in new:
                seen.add(json.dumps(x, sort_keys=True))
            out += new
            if isinstance(d, list) or len(out) >= (d or {}).get("TotalRecords", 0):
                break
        return out

    def caption(self, cid):
        r = self._try(lambda: self.s.get(CASE.format(cid=cid), timeout=120), "case page", CASE.format(cid=cid))
        return parse_caption(r.text) if r is not None else ""

    def download(self, url, path, max_bytes):
        try:
            with self.s.get(url, timeout=300, stream=True) as r:
                if r.status_code != 200:
                    report_failure(url, r.status_code, "commission document")
                    return False
                buf = b""
                for chunk in r.iter_content(1 << 16):
                    buf += chunk
                    if len(buf) > max_bytes:
                        log(f"  skipped, larger than {max_bytes // 1_000_000} MB: {url}")
                        return False
        except requests.RequestException as e:
            report_failure(url, "000", f"commission document: {str(e)[:80]}")
            return False
        if buf[:5] != b"%PDF-":
            report_failure(url, "200", "commission document is not a PDF")
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(buf)
        log_download(path, url, "harvest_psc: plain request")
        return True


def year_cases(iurc, year, refresh):
    cache = WORK / "years" / f"{year}.json"
    if cache.exists() and not refresh:
        return json.loads(cache.read_text())
    rows = iurc.search(txtDateBegin=f"01/01/{year}", txtDateEnd=f"12/31/{year}")
    if rows is None:
        return None
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(rows))
    log_download(cache, f"{API}/api/search/advanced (petition dates in {year})", "harvest_psc: site api")
    return rows


# ------------------------------------------------------------ classifying ---

CONFIDENTIAL = re.compile(r"certain information (contained|submitted|filed)|confidential(ity)? (treatment|information)|"
                          r"determination .{0,40}confidential|trade secret|protective order", re.I)


def classify(d):
    """(relevant, key, reasons): relevant = an electric case about generation; key = one whose
    documents are read (not only wires, wind or solar)."""
    title = f"{d.get('title', '')}"
    reasons = []
    if CONFIDENTIAL.search(title) and d["docket"] not in KNOWN_CASES:
        return False, False, reasons
    if d["docket"] in KNOWN_CASES or d.get("cause") in KNOWN_CASES:
        reasons.append("on the hand-checked list")
    if d.get("category") in KEY_TYPES:
        reasons.append(f"petition type {d['category']}")
    gen = bool(GEN.search(title)) and bool(ELECTRIC.search(d.get("service", "") or "electric"))
    if gen:
        reasons.append("its caption is about generation, a resource plan, a retirement or a large load")
    wires_only = bool(WIRES.search(title)) and not re.search(
        r"generat|plant|station|energy center|turbine|resource plan|convenience and necessity|8-1-8\.5|8-1-8\.8|"
        r"clean energy project|data cent|large load", title, re.I)
    ws_only = bool(WIND_SOLAR.search(title)) and not re.search(
        r"\bgas\b|turbine|combined|peak|generating station|resource plan|integrated resource|\bIRP\b|data cent", title, re.I)
    relevant = bool(reasons) and not (wires_only and not d["docket"] in KNOWN_CASES)
    typed = d.get("category") in KEY_TYPES and bool(GAS.search(title) or not title)
    key = d["docket"] in KNOWN_CASES or d.get("cause") in KNOWN_CASES or (
        (gen or typed) and bool(GAS.search(title) or d.get("category") in KEY_TYPES) and not wires_only and not ws_only)
    return relevant, key, reasons


# ---------------------------------------------------------- document facts ---

def pick(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
        "equipment_maker_model": pick(text, DOCKET_MAKER, 8),
        "megawatts": pick(text, DOCKET_SIZE, 10),
        "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}({INSERVICE.pattern})?", re.I), 6),
        "retirement": pick(text, re.compile(f"({RETIRE.pattern}){yr}({RETIRE.pattern})?", re.I), 8),
        "location": pick(text, LOCATION, 6),
        "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3],
    }


def pdf_text(path):
    """Plain text of a PDF; a scanned one goes through OCR."""
    try:
        t = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        t = ""
    if len(t.strip()) < 300:
        import fetch
        try:
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def doc_url(link):
    return urllib.parse.urljoin(PORTAL, link or "")


def doc_name(link):
    m = re.search(r"[?&]file=([^&]+)", link or "")
    return urllib.parse.unquote(m.group(1)) if m else ""


def filing_docs(rows, tab):
    """Document dicts from the filings, exhibits and orders lists."""
    out = []
    for n, f in enumerate(rows):
        link = f.get("iurc_documentLink") or ""
        if not link:
            continue
        date = iso(f.get("iurc_datefiled") or f.get("iurc_orderdate"))
        desc = clean_ws(f.get("iurc_description") or f.get("iurc_ordertype") or "")
        out.append({"name": doc_name(link), "url": doc_url(link), "description": desc, "date": date,
                    "filer": "", "tab": tab, "row": n, "filing": desc})
    return out


def pick_docs(docs, cap):
    """PDFs only, ranked: the petition and the orders first, then testimony, plans and reports,
    newest first within a rank. Never appearances, confidential versions, service certificates,
    proposed orders or cover letters."""
    scored = []
    for d in docs:
        own = f"{d['name']} {d['description']}"
        if not re.search(r"\.pdf$", d["name"], re.I) or DOC_SKIP.search(own):
            continue
        s = 2 if DOC_PRIORITY.search(own) else 0
        if d["tab"] == "orders":
            s += 9
        elif re.match(r"(verified |amended |supplemental )?petition|application", d["description"], re.I):
            s += 8
        elif re.search(r"direct testimony|testimony", own, re.I):
            s += 3
        elif d["tab"] == "exhibits":
            s -= 1
        scored.append((-s, "".join(chr(255 - ord(c)) for c in d["date"]), d))
    return [d for *_, d in sorted(scored, key=lambda x: x[:2])][:cap]


def doc_file(folder, doc):
    base = re.sub(r"[^A-Za-z0-9._-]+", "_", doc["name"])[-120:] or "document.pdf"
    return folder / f"{doc['date'] or 'nodate'}_{base}"


def read_doc(iurc, doc, folder, max_bytes):
    pdf = doc_file(folder, doc)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(errors="replace"), txt
    text = ""
    if (pdf.exists() and pdf.read_bytes()[:5] == b"%PDF-") or iurc.download(doc["url"], pdf, max_bytes):
        text = pdf_text(pdf)
    if text.strip():
        txt.write_text(text)
        log_download(txt, doc["url"], "harvest_psc: text of the downloaded document")
    return text, txt


def read_case(iurc, d, cap, max_bytes, read_docs=True):
    """The case page's lists; then the key documents."""
    cid = d["id"]
    d["url"] = CASE.format(cid=cid)
    if not d.get("title"):
        d["title"] = iurc.caption(cid)
    # The filings list is the slow call (about 9 seconds a page of 20). Without documents one page gives the
    # newest filing; with documents the whole list is read, because the petition is the oldest row.
    filings = iurc.rows("document/filings", cid, pages=40 if read_docs else 1)
    orders = iurc.rows("document/orders", cid)
    hearings = iurc.rows("list/hearings", cid, pages=1)
    exhibits = iurc.rows("document/exhibits", cid)
    parties = iurc.rows("list/parties", cid, pages=1)
    d["filings_listed"] = len(filings)
    d["latest_filing"] = max((iso(f.get("iurc_datefiled")) for f in filings), default="")
    d["hearings"] = [iso(h.get("iurc_hearingstartdate")) for h in hearings if h.get("iurc_hearingstartdate")]
    d["orders"] = [{"date": iso(o.get("iurc_orderdate")), "title": clean_ws(f"{o.get('iurc_ordertype', '')} {o.get('iurc_remarks', '')}")[:200],
                    "url": doc_url(o.get("iurc_documentLink"))} for o in orders if o.get("iurc_documentLink")][:12]
    d["parties"] = [p.get("iurc_partyname") for p in parties if p.get("iurc_partytype") != "Consumer"][:12] or d.get("parties", [])
    d["post"] = []
    d["public_comments"] = {"count": 0, "newest": ""}
    if not read_docs:
        return
    folder = WORK / re.sub(r"[^A-Za-z0-9._-]+", "_", d["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    cands = filing_docs(filings, "filings") + filing_docs(orders, "orders") + filing_docs(exhibits, "exhibits")
    for doc in pick_docs(cands, cap):
        text, txt = read_doc(iurc, doc, folder, max_bytes)
        rec = {"title": (doc["description"] or doc["name"])[:200], "file": doc["name"][:120],
               "kind": "order" if doc["tab"] == "orders" else "filing", "date": doc["date"],
               "url": doc["url"], "saved": str(txt.relative_to(REPO)) if txt.exists() else "",
               "read": len(text.strip()) >= 300}
        if rec["read"]:
            rec["facts"] = doc_facts(text)
            parts.append(rec["facts"])
        docs.append(rec)
        time.sleep(0.3)
    d["documents"], d["facts"] = docs, merge_facts(parts)
    d["store_state"] = f"{len(filings)} filings listed, {len(orders)} orders"
    d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt")))


# ------------------------------------------------------------------ match ---

def placeholder_owner(plant):
    n = plant["name"].lower()
    if not plant.get("placeholder"):
        return None
    for key, rx in PLACEHOLDER_OWNER.items():
        if n.startswith(key):
            return rx
    return None


def match_docket(plant, d, others_by_title=False):
    """How a case matches a plant, or None: the hand-checked list, the plant's name in the case
    caption or an order (strong), for an IRP placeholder the owner's own resource plan cases, or,
    for a case with no hand-checked plants and no plant in its caption, in the documents read five
    or more times. An application or resource plan names every plant the utility owns, so document
    mentions alone never add a plant to a case that already has its plants."""
    known = KNOWN_CASES.get(d["docket"], KNOWN_CASES.get(d.get("cause", "")))
    if plant["id"] in (known or []):
        return "on the hand-checked case list"
    head = f"{d.get('title', '')} {' '.join(o.get('title', '') for o in d.get('orders', []))}".lower()
    owner = placeholder_owner(plant)
    if owner:
        who = f"{d.get('utility', '')} {head}".lower()
        if re.search(owner, who) and (d.get("category") in ("Integrated Resource Plan (IRP)", "EGR", "Certificate of Need", "Clean Energy Project")):
            return "an IRP placeholder matched to its utility's resource plan or generation case, check which project it is"
        return None
    pats = PSC_KNOWN.get(plant["id"])
    if not pats:
        ws = plant["name_words"]
        return "name words in the case caption, check it is this plant" if ws and ws <= words(head) else None
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the case caption or an order"
    if known or others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the documents read, check the case is about this plant" if n >= 5 else None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants if not p.get("placeholder"))
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


# ----------------------------------------------------------------- output ---

def docket_block(d, full=True):
    L = [f"- **{d['docket']}**, {d.get('utility') or 'utility not shown'}: {(d.get('title') or d.get('category') or '')[:300]}",
         f"  - {d.get('service') or 'service not shown'}, {d.get('category') or 'petition type not shown'}, "
         f"{d.get('status') or 'status not shown'}; filed {d.get('filed') or 'unknown'}"
         + (f"; newest filing {d['latest_filing']}" if d.get("latest_filing") else "")
         + (f"; hearings {', '.join(d['hearings'][-4:])}" if d.get("hearings") else "")
         + f"; link {d.get('url') or CASE.format(cid=d.get('id', ''))}"]
    for o in d.get("orders", [])[:6]:
        L.append(f"  - order ({o['date']}): {o['title'][:140]}, {o['url']}")
    if full and d.get("facts"):
        f = d["facts"]
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"),
                         ("equipment_maker_model", "Equipment"), ("in_service", "In service"),
                         ("retirement", "Retirements"), ("location", "Location"), ("coords", "Coordinates")]:
            if f.get(k):
                L.append(f"  - {label}: " + " | ".join(f[k][:4]))
    for doc in d.get("documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['kind']}, {doc['date']}): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if k not in ("text_blob",)} for d in dockets]
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim,
            "by_plant": by_plant, "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Indiana Utility Regulatory Commission cases on generation ({today})", "",
         f"Electric cases filed {from_year} or later whose captions are about generation, a resource plan, a "
         "retirement or a large load, plus the hand-checked list. A document's iurc.portal.in.gov address "
         "(_entity/sharepointdocumentlocation/...) is a stable public link and can be cited. Copies of documents read "
         "are in scopes/us-in/work/psc/ and are not committed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}, {p['county'] or 'county blank'} County", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No case matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L += docket_block(d)
            L.append(f"  - Match: {next(m['how'] for m in d['matched'] if m['plant_id'] == p['id'])}")
        L.append("")
    L += ["## Generation cases that match no GEM plant (possible new plants, data center loads, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other generation-related cases (lines, wind, solar; not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2021)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--cases", help="comma-separated cause numbers: read only these (no year lists)")
    ap.add_argument("--docs-per-docket", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=80, help="skip documents larger than this")
    ap.add_argument("--no-docs", action="store_true", help="list cases and read their pages, download nothing")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    a = ap.parse_args()
    plants = load_plants(argparse.Namespace(plants=a.plants))
    today = dt.date.today()
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text())
        dockets = saved["dockets"]
        for d in dockets:
            folder = WORK / re.sub(r"[^A-Za-z0-9._-]+", "_", d["docket"])
            d["text_blob"] = " ".join(p.read_text(errors="replace") for p in sorted(folder.glob("*.txt"))) \
                if folder.exists() else ""
        by_plant, matched = match_all(plants, dockets)
        write_outputs(Path(a.out), plants, dockets, by_plant, matched, saved["sources"], today.isoformat(),
                      saved.get("from_year", a.from_year))
        return

    iurc = Iurc()
    cases, years_read, years_failed = {}, [], []
    cap_file = WORK / "captions.json"
    captions = json.loads(cap_file.read_text()) if cap_file.exists() else {}
    if a.cases:
        want = {k.strip() for k in a.cases.split(",")}
        for year in range(a.from_year, today.year + 1):
            for r in year_cases(iurc, year, refresh=False) or []:
                if r["iurc_docketnumber"] in want:
                    c = case_row(r, None)
                    cases[c["docket"]] = c
    else:
        for year in range(a.from_year, today.year + 1):
            rows = year_cases(iurc, year, refresh=year >= today.year - (1 if today.month == 1 else 0))
            if rows is None:
                years_failed.append(str(year))
                continue
            years_read.append(f"{year} ({len(rows)} cases)")
            for r in rows:
                c = case_row(r, None)
                cases[c["docket"]] = c
        # the hand-checked cases may be older than --from-year
        for k in KNOWN_CASES:
            if k not in cases:
                for r in iurc.search(txtCause=k) or []:
                    c = case_row(r, None)
                    cases.setdefault(c["docket"], c)
    log(f"year lists: {', '.join(years_read) or 'none'}; {len(cases)} cases")

    electric = [c for c in cases.values() if ELECTRIC.search(c["service"]) or c["docket"] in KNOWN_CASES or c["cause"] in KNOWN_CASES]
    for n, c in enumerate(electric, 1):
        if c["id"] in captions:
            c["title"] = captions[c["id"]]
        elif not a.match_only:
            c["title"] = iurc.caption(c["id"])
            captions[c["id"]] = c["title"]
            if n % 50 == 0:
                log(f"  captions read {n} of {len(electric)}")
                cap_file.parent.mkdir(parents=True, exist_ok=True)
                cap_file.write_text(json.dumps(captions))
    cap_file.parent.mkdir(parents=True, exist_ok=True)
    cap_file.write_text(json.dumps(captions))

    dockets = []
    for d in electric:
        d["relevant"], d["key"], d["reasons"] = classify(d)
        if a.cases:
            d["relevant"] = d["key"] = True
            d["reasons"].append("named on the command line")
        elif not d["key"] and not WIRES.search(d["title"]) and any(
                match_docket(p, {**d, "text_blob": ""}) for p in plants if not p.get("placeholder")):
            d["relevant"] = d["key"] = True
            d["reasons"].append("its caption names a GEM plant")
        if d["relevant"]:
            dockets.append(d)
    log(f"{len(dockets)} generation related; {sum(1 for d in dockets if d['key'])} key")

    for n, d in enumerate(dockets, 1):
        d.setdefault("documents", [])
        d.setdefault("facts", {})
        d["text_blob"] = ""
        if not d["key"]:
            d["url"] = CASE.format(cid=d["id"])
            continue
        read_case(iurc, d, a.docs_per_docket, int(a.max_mb * 1e6), read_docs=not a.no_docs)
        log(f"({n}/{len(dockets)}) {d['docket']}: {d['title'][:90]}; {len(d['documents'])} documents")

    sources = [
        {"name": "IURC Online Services Portal case search (companion API)", "url": API + "/api/search/advanced",
         "how": ("skipped, cases named on the command line" if a.cases else
                 f"every year from {a.from_year}: {', '.join(years_read)}")
                + (f"; years that did not load: {', '.join(years_failed)}" if years_failed else "")},
        {"name": "IURC case pages and their filings, orders, exhibits, hearings and parties lists", "url": PORTAL + "/docketed-case-details/",
         "how": f"every key case, up to {a.docs_per_docket} documents read per case"
                + ("; documents not downloaded (--no-docs)" if a.no_docs else "")
                + (f"; calls that failed: {len(iurc.failed)}" if iurc.failed else "")}]
    by_plant, matched = match_all(plants, dockets)
    unmatched = write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, today.isoformat(), a.from_year)
    log(f"{len(matched)} cases matched to plants; {len(unmatched)} key cases unmatched")
    for p in plants:
        if by_plant[p["id"]]:
            log(f"  {p['name']}: {', '.join(by_plant[p['id']])}")


if __name__ == "__main__":
    main()
