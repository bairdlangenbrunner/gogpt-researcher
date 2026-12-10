"""
Harvest State Corporation Commission of Virginia (SCC) dockets on generation before a research sweep.
(The file name keeps the `build_state_brief.py --harvest` contract.)

The SCC docket search (www.scc.virginia.gov/docketsearch) is a single-page app on an open Breeze OData
API. Plain GET, no session, no sign-in. What was proven (2026-11-24, re-proved 2026-11-25):

  1. Case list: DocketSearchAPI/breeze/CASES_ESTABDATE/GetCasesEstDate with $filter, $select, $top, $skip.
     One query ($filter=Case_Number ge 'PUR-2021-00000' and Case_Number lt 'PUS', $top=3000) returns every
     PUR case since 2021 (about 1,360) with Case_Number, Case_Name, Case_Caption, established date, STATUS
     and MATTER_NO. This harvester reads that list and classifies the captions itself.
  2. Case detail: CaseDetails/GetDetail?$filter=MATTER_NO eq <n> (status, disposition, final order date).
  3. Documents: CaseDetails/GetDocuments?$filter=MATTER_NO eq <n>&$select=Document_Name,Date_Filed,DocID,FileName
     (the $select is required).
  4. Download: https://www.scc.virginia.gov/docketsearch/DOCS/<FileName>. A FileName holds "!" and often "#"
     ("8#p101!.PDF"). Both must be percent-encoded (%21, %23); an unescaped "#" answers an HTML page.
     A FileName holding "%" ("8b%401!.PDF", about 55 since 2021) cannot be downloaded by anyone: the
     server answers 404 to the %25 escape, and the SCC's own page builds the same address (checked
     2026-11-25 against App/viewmodels/caseDocs.js, which uses encodeURIComponent). No Wayback copy
     exists. Such a document goes to a person, who asks the SCC Clerk's Office for it.
     The files are PDFs with a text layer, some above 50 MB.
  5. Full-text search: GET /DocketSearch/Home/FilterPdfSearch with keyword, keyword2, keywordPrefix (1),
     rowStart, value (5), numberRecords, sort (20), sortDir (1), caseNum, caseName, docNum, docName, fromDate,
     toDate, caption, caseType and section (all sent, blank when unused). It answers JSON
     {"Records": [{"DocNum", "DocName", "Matter_ID", "DocType", "DateFiled"}], "Total": n}; a quoted phrase
     answers the string "false". It matches a document's text but is loose (stemmed, any year), so this
     harvester keeps only hits in PUR cases from --from-year and treats them as leads, never as proof.

Steps: (1) list the PUR cases; (2) keep the ones whose caption names generation, a certificate, a retirement,
a rate adjustment clause, a resource plan, a data center tariff or contract, a large load or an acquisition,
or names a GEM Virginia plant, a lead or an owner, plus the hand list ALWAYS; (3) run the full-text search for
each plant and lead name; (4) for each key case list the documents and download the application, testimony
that describes a plant, the hearing examiner's report, the final order and data request answers (a
download that is HTML, not %PDF, falls back to Wayback); (5) extract with pdftotext -layout and keep the lines
that give technology, megawatts, maker and model, years, location and owner; (6) match cases to plants.

Output: batches/<batch>/harvest/psc_dockets.json (read by build_state_brief.py --harvest) and psc_dockets.md.
Documents are saved in scopes/us-va/work/psc/<case>/ (not committed). Nothing here stages a record.

Usage (from the repo root):
    python scopes/us-va/harvest_psc.py                       # full harvest
    python scopes/us-va/harvest_psc.py --dry-run             # list and classify cases, download nothing, write nothing
    python scopes/us-va/harvest_psc.py --only PUR-2026-00151 # only the named cases (no full-text search)
    python scopes/us-va/harvest_psc.py --limit 5             # read the documents of 5 key cases only
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download, merge_facts,  # noqa: E402
                         report_failure, sentences, wayback_url)

SITE = "https://www.scc.virginia.gov"
API = SITE + "/DocketSearchAPI/breeze"
CASES_URL = API + "/CASES_ESTABDATE/GetCasesEstDate"
DETAIL_URL = API + "/CaseDetails/GetDetail"
DOCS_URL = API + "/CaseDetails/GetDocuments"
FT_URL = SITE + "/DocketSearch/Home/FilterPdfSearch"
DOWNLOAD = SITE + "/docketsearch/DOCS/{name}"
CASE_PAGE = SITE + "/docketsearch#caseDetails/{matter}"
SCOPE = "us-va"
WORK = docket_cache(SCOPE)
HEADERS = {"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9"}

# Cases read whatever the captions say (plan.md, SCC docket search bullet).
ALWAYS = ["PUR-2023-00066", "PUR-2024-00184", "PUR-2025-00184", "PUR-2026-00163", "PUR-2025-00037",
          "PUR-2026-00022", "PUR-2026-00102", "PUR-2026-00121", "PUR-2026-00151", "PUR-2026-00091",
          "PUR-2024-00144", "PUR-2022-00051"]
OWNERS = ["Dominion", "Virginia Electric and Power", "Appalachian Power", "ODEC", "Old Dominion Electric",
          "Tenaska", "Expedition", "Excursion", "Tallmadge", "Hyperscale", "Rappahannock", "NOVEC", "NRG",
          "LS Power", "Doswell"]
# Leads in the plan's "Known leads" that are not (or not yet) GEM plants.
LEADS = ["Chesterfield Energy Reliability Center", "Cumberland Energy Center", "Expedition", "Excursion",
         "Tallmadge", "Stack Danville", "Doswell", "Hyperscale Generation", "Possum Point", "Louisa",
         "Marsh Run", "Gordonsville", "Buchanan Generation", "Low Moor", "Northern Neck",
         "Commonwealth Chesapeake", "Bear Garden", "Clinch River", "Remington", "Takanock"]

# Caption keywords: generation, certificate, retirement, rate adjustment clause, resource plan, data
# center tariff or contract, large load, acquisition.
GEN = re.compile(
    r"generat|power station|power plant|energy center|reliability center|certificates? of public convenience|"
    r"\bp-?c-?n\b|capacity|turbine|combined[- ]cycle|simple[- ]cycle|peak(er|ing)|acqui|purchase of|"
    r"integrated resource|resource plan|\birp\b|data cent|large (load|customer)|\bGS-5\b|retire|cogenerat|"
    r"megawatt|\bMW\b|gas[- ]fired|natural gas|\bLNG\b|reciprocating|conversion|rate adjustment clause|"
    r"\brider\b|\bRAC\b|affiliate|hyperscal|load growth|energy reliability|cumberland|possum point|"
    r"chesterfield|clover|greensville|brunswick|doswell|bear garden|marsh run|louisa|clinch river", re.I)
GAS = re.compile(r"\bgas\b|turbine|combined[- ]cycle|simple[- ]cycle|peak|reciprocating|generating (facility|station)|"
                 r"power (plant|station)|energy center|reliability center|data cent|large (load|customer)|"
                 r"resource plan|\birp\b|acqui|retire|\bLNG\b|rate adjustment|"
                 r"certificate|hyperscal|load growth|\brider (cerc|b|bw|gv|u)\b", re.I)
WIRES = re.compile(r"transmission|\bkv\b|substation|\bline\b|right[- ]of[- ]way|pipeline|distribution", re.I)
WIND_SOLAR = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage|hydro|net metering|energy efficiency|"
                        r"demand response|renewable portfolio|\brps\b", re.I)
# Cases about other utilities and services: telephone and fiber certificates, gas distribution and water
# companies, retail licenses. Read only when a plant or lead is named or the case is on the hand list.
OTHER_SERVICE = re.compile(r"local exchange|telecommunication|telephone|communications|\bfiber\b|broadband|aggregator|"
                           r"licen[sc]|water (company|service)|sewer|virginia natural gas|columbia gas|washington gas|"
                           r"roanoke gas|gas company|\bSAVE\b|\bETC\b|\bCLEC\b|\bcsp\b|\brggi\b|"
                           r"eligible telecommunications|cable|wireless|\bnetworks?\b", re.I)
GAS_OVERRIDE = re.compile(r"\bgas\b|turbine|combined|peak|generating station|reciprocating|data cent|"
                          r"resource plan|integrated resource|reliability center|energy center", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|frame turbine|natural gas[- ]fired|gas[- ]fired|duct[- ]fir", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|"
                       r"construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? virginia|"
                      r"\bsection \d+|parcel|tax map|latitude|longitude", re.I)
LATLON = re.compile(r"\b(3[6-9]\.\d{3,})\s*[,;/ ]\s*-?\s*(7[5-9]\.\d{3,}|8[0-4]\.\d{3,})\b")
# Document choice: the application, testimony that describes a plant, the hearing examiner's report, the final
# order and data request answers. Notices, service lists and similar are never read.
DOC_APPLICATION = re.compile(r"application|petition|\bIRP\b|integrated resource plan|resource plan update|"
                             r"affiliate agreement|\bagreement\b|\bcontract\b|\btariff\b", re.I)
DOC_TESTIMONY = re.compile(r"testimony", re.I)
DOC_REPORT = re.compile(r"hearing examiner'?s? report|report of the hearing examiner|examiner'?s? report", re.I)
DOC_ORDER = re.compile(r"final order|order granting|order approving|order on|order issuing|order establishing|"
                       r"order authorizing|order for|\border\b", re.I)
DOC_DATAREQ = re.compile(r"data request|response to|responses to|interrogator|answers? to|staff'?s? request", re.I)
DOC_UNIT = re.compile(r"unit|turbine|plant|station|facility|generat|capacity|combustion|engine|site|CERC|"
                      r"energy center", re.I)
DOC_SKIP = re.compile(r"notice of (appearance|withdrawal|removal|participation|hearing|filing|public)|"
                      r"certificate of service|affidavit|proof of (publication|notice)|transcript|public comment|"
                      r"comments? (of|from)|letter from|cover letter|motion (for|to)|protective|errata|"
                      r"sufficiency review|service list|counsel|appearance|withdraw|extension|"
                      r"scheduling|procedural|subpoena|stipulation of|request for (hearing|leave)|"
                      r"\bcomments?\b$|public witness|\bhearing notice\b|affidavit|cover letter", re.I)


def log(msg):
    print(f"[psc-va] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- urls ---

def doc_url(file_name):
    """Download address of an SCC filing. Every character outside A-Z a-z 0-9 . _ ~ - is escaped,
    so '!' becomes %21 and '#' becomes %23 ('8#p101!.PDF' -> '8%23p101%21.PDF')."""
    return DOWNLOAD.format(name=quote(str(file_name), safe=""))


def odata_filter(**kw):
    return {k: v for k, v in kw.items() if v is not None}


def parse_odata(text):
    """The JSON array of an OData answer, or []. A bare string (the server's 'false') is []."""
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return []
    return d if isinstance(d, list) else []


def case_year(case):
    m = re.fullmatch(r"PUR-(\d{4})-\d{5}", str(case).strip())
    return int(m.group(1)) if m else 0


def us_date(s):
    """'09/16/2026' or '9/16/2026' or '2026-09-16T00:00:00.000' to 2026-09-16, or ''."""
    s = s or ""
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    return m.group(1) if m else ""


def utility_of(caption, name=""):
    """The applicant: the text before ' - ' in the caption, else the case name."""
    head = re.split(r"\s+[-–—]\s+", caption or "", maxsplit=1)[0]
    return clean_ws(head if 3 < len(head) < 120 else name)


# ------------------------------------------------------------ plant names ---

GENERIC_CORE = {"county", "energy", "power", "data", "center", "plant", "virginia", "generation", "facility",
                "station", "dominion", "innovation", "campus", "hub", "north", "south"}
SUFFIX = re.compile(r"\s*\((va|virginia)\)|\s+(power station|power plant|generating station|generation facility|"
                    r"generating facility|cogeneration power station|energy power station|energy center|"
                    r"data center power station|data center|campus|plant)\s*$", re.I)


def name_terms(name):
    """Lower-case phrases a case caption could use for a plant: the full name and the name without its
    generic ending. A placeholder name (an IRP row) gives nothing. Single generic words are dropped."""
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    terms = {n.lower()}
    core = n
    for _ in range(3):
        nc = SUFFIX.sub("", core).strip()
        if nc == core:
            break
        core = nc
    core = re.sub(r"\s+(power station|cogeneration)$", "", core, flags=re.I).strip()
    if core and len(core) >= 5:
        terms.add(core.lower())
    out = []
    for t in sorted(terms, key=len, reverse=True):
        words = t.split()
        if len(words) == 1 and (t in GENERIC_CORE or len(t) < 5):
            continue
        out.append(t)
    return out


def term_in(term, caption):
    """The term as whole words in the caption (lower case)."""
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", caption))


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Virginia"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        plants.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                       "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


# --------------------------------------------------------------- classify ---

def classify(case, plants, leads=LEADS, owners=OWNERS, always=ALWAYS):
    """(relevant, key, reasons, matched_plants, matched_leads).
    relevant: the caption is about generation or a large load, names a plant, lead or owner, or is on the hand
    list. key: the documents are read: on the hand list, names a plant or lead, or is about gas generation,
    a data center or a resource plan (not wires, wind, solar or storage only). An owner alone is relevant,
    never key."""
    cap = f"{case.get('Case_Caption') or ''} {case.get('Case_Name') or ''}".lower()
    num = case.get("Case_Number", "")
    reasons = []
    mp = [p for p in plants if any(term_in(t, cap) for t in p["terms"])]
    ml = [x for x in leads if term_in(x.lower(), cap)]
    mo = [x for x in owners if term_in(x.lower(), cap)]
    if num in always:
        reasons.append("on the hand-checked list")
    if mp:
        reasons.append("its caption names a GEM plant")
    if ml:
        reasons.append("its caption names a lead")
    if mo:
        reasons.append("its caption names an owner")
    gen = bool(GEN.search(cap))
    if gen:
        reasons.append("its caption is about generation, a certificate, a resource plan, a data center or a large load")
    wires_only = bool(WIRES.search(cap)) and not re.search(r"generat|power station|energy center|turbine|resource plan", cap)
    ws_only = bool(WIND_SOLAR.search(cap)) and not GAS_OVERRIDE.search(cap)
    relevant = bool(reasons)
    other = bool(OTHER_SERVICE.search(cap)) and not (mp or ml)
    key = (num in always or ((bool(mp) or bool(ml) or bool(GAS.search(cap))) and gen and not wires_only
                             and not ws_only and not other))
    return relevant, key, reasons, mp, ml


def match_note(plant, case):
    return "name in the case caption, check it is this plant and not a county or town"


# -------------------------------------------------------------- documents ---

def doc_kind(name):
    """application | testimony | report | order | data_request | '' for a filing name."""
    n = name or ""
    if DOC_REPORT.search(n):
        return "report"
    if DOC_SKIP.search(n) and not DOC_ORDER.search(n):
        return ""
    if DOC_TESTIMONY.search(n):
        return "testimony"
    if re.search(r"final order|\border\b", n, re.I) and not re.search(
            r"order for notice|protective|scheduling|procedural|extending|order setting", n, re.I):
        return "order"
    if DOC_DATAREQ.search(n) and DOC_UNIT.search(n):
        return "data_request"
    if DOC_APPLICATION.search(n):
        return "application"
    return ""


def pick_docs(docs, cap, max_bytes=None):
    """The filings to read, best first: the application (and the plan or agreement itself), the final order, the
    hearing examiner's report, testimony that describes a plant, then data request answers that name a unit.
    Files named only as appendix or exhibit pieces rank low. At most `cap`."""
    rank = {"application": 0, "order": 1, "report": 1, "testimony": 2, "data_request": 3}
    scored = []
    for d in docs:
        name = d.get("Document_Name") or ""
        kind = doc_kind(name)
        if not kind or not d.get("FileName"):
            continue
        if not re.search(r"\.pdf$", str(d["FileName"]), re.I) or re.search(r"confidential version", name, re.I):
            continue
        pen = 1 if re.search(r"appendix|exhibit|attachment|errata|redacted|confidential", name, re.I) else 0
        public = 0 if re.search(r"public version", name, re.I) or not re.search(r"confidential", name, re.I) else 1
        scored.append((rank[kind] + pen, public, -(len(name) < 25), us_date(d.get("Date_Filed")), d["DocID"], kind, d))
    scored.sort(key=lambda x: x[:5])
    out = []
    for s in scored[:cap]:
        out.append({**s[-1], "kind": s[-2]})
    return out


# ------------------------------------------------------------------ facts ---

FACT_JUNK = re.compile(r"certificate of service|service list|notice of (hearing|appearance|filing)|"
                       r"noise|flood ?plain|\bTables? \d-\d|please (contact|direct)|sincerely|\bpage \d+ of \d+|"
                       r"Document Control Center|Tyler Building", re.I)
PLACE = re.compile(r"\b[A-Z][a-z]+ County\b|\bCity of [A-Z]|\bTown of [A-Z]|"
                   r"\b\d{2,5} [A-Z][\w.]*( [A-Z][\w.]*)? (Road|Rd|Street|St|Avenue|Ave|Drive|Dr|Highway|Hwy|Lane|Way)\b|"
                   r"parcel|tax map|latitude|longitude", re.I)
EQUIP = re.compile(r"\b(units?|turbines?|engines?|CTs?|generators?|plant|station|facility|project|center|boilers?)\b", re.I)
COST = re.compile(r"\$\s?\d[\d,.]*(\s?(million|billion))?", re.I)
COST_CUE = re.compile(r"cost|capital|estimated|budget|price|investment", re.I)
OWNER = re.compile(r"\b(owned|operated|developed|applicant|applies|seeks|requests|joint(ly)? own|acquire[sd]?|"
                   r"purchase[sd]? (of|a|the)|will own|ownership)\b", re.I)


def pick(text, rx, limit, lo=20, hi=420, need=None):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out and not FACT_JUNK.search(s) and (need is None or need.search(s)):
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    """Sentences that state plant facts: size, equipment, fuel, dates, cost, owner and place."""
    yr = r"(?:.*\b20[2-5]\d\b|\b20[2-5]\d\b.*)"
    return {
        "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
        "equipment_maker_model": pick(text, DOCKET_MAKER, 8, need=re.compile(r"\b[A-Z]{2,}\b|\d")),
        "megawatts": pick(text, DOCKET_SIZE, 10),
        "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}({INSERVICE.pattern})?", re.I), 6,
                           need=re.compile(EQUIP.pattern + r"|commercial operation|construction", re.I)),
        "retirement": pick(text, re.compile(f"({RETIRE.pattern}){yr}({RETIRE.pattern})?", re.I), 8, need=EQUIP),
        "location": pick(text, LOCATION, 6, need=PLACE),
        "cost": pick(text, COST, 6, need=COST_CUE),
        "owner": pick(text, OWNER, 4, need=re.compile(r"\b(LLC|Inc\.?|Company|Corporation|Cooperative|Energy|Power|Electric|Utilit\w+)\b")),
        "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3],
    }


def pdf_text(path):
    """Plain text of a PDF (pdftotext -layout); a scanned one goes through fetch.py's OCR."""
    t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if len(t.strip()) < 300:
        try:
            import fetch
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def is_pdf(data):
    return bytes(data[:5]) == b"%PDF-"


# ------------------------------------------------------------------ fetch ---

class Scc:
    """The SCC docket API and its documents. A browser User-Agent is enough."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update(HEADERS)

    def odata(self, url, params, retries=2):
        for i in range(retries + 1):
            try:
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return parse_odata(r.text)
            except requests.RequestException as e:
                log(f"retry {i + 1}: {str(e)[:80]}")
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "SCC OData")
        return None

    def cases(self, from_year, top=500):
        """Every PUR case from `from_year`, paged."""
        out, skip = [], 0
        flt = f"Case_Number ge 'PUR-{from_year}-00000' and Case_Number lt 'PUS'"
        while True:
            page = self.odata(CASES_URL, {"$filter": flt, "$select": "MATTER_NO,Case_Number,Case_Name,Case_Caption,"
                                          "Case_Established_Date,STATUS", "$top": top, "$skip": skip,
                                          "$orderby": "Case_Number asc"})
            if page is None:
                return out, False
            out += page
            if len(page) < top:
                return out, True
            skip += top

    def case_by_number(self, number):
        rows = self.odata(CASES_URL, {"$filter": f"Case_Number eq '{number}'", "$select": "MATTER_NO,Case_Number,"
                                      "Case_Name,Case_Caption,Case_Established_Date,STATUS"})
        return rows[0] if rows else None

    def detail(self, matter):
        rows = self.odata(DETAIL_URL, {"$filter": f"MATTER_NO eq {matter}"})
        return rows[0] if rows else {}

    def documents(self, matter):
        return self.odata(DOCS_URL, {"$filter": f"MATTER_NO eq {matter}",
                                     "$select": "Document_Name,Date_Filed,DocID,FileName"}) or []

    def fulltext(self, term, pages=2, size=100):
        """Hits of the SCC's document text search: [{case, doc_num, doc_name, doc_type, date}] and the total.
        A GET. A quoted phrase answers 'false', so the term is sent bare."""
        hits, total = [], 0
        for p in range(pages):
            params = {"keyword": term, "keyword2": "", "keywordPrefix": "1", "rowStart": p * size, "value": "5",
                      "numberRecords": size, "sort": "20", "sortDir": "1", "caseNum": "", "caseName": "", "docNum": "",
                      "docName": "", "fromDate": "", "toDate": "", "caption": "", "caseType": "", "section": ""}
            try:
                r = self.s.get(FT_URL, params=params, timeout=120)
                d = r.json() if r.status_code == 200 else None
            except (requests.RequestException, ValueError):
                d = None
            if not isinstance(d, dict) or d.get("Records") is None:
                break
            total = d.get("Total", total)
            hits += parse_fulltext(d)
            if len(d["Records"]) < size:
                break
            time.sleep(0.3)
        return hits, total

    def _fetch(self, url, dest, max_bytes):
        """Save url to dest when it is a PDF under the cap. Returns (True, '') or (False, reason)."""
        try:
            r = self.s.get(url, timeout=300, stream=True)
            if r.status_code != 200:
                return False, f"status {r.status_code}"
            if int(r.headers.get("content-length") or 0) > max_bytes:
                return False, "above the size cap"
            data = b""
            for chunk in r.iter_content(1 << 20):
                data += chunk
                if len(data) > max_bytes:
                    return False, "above the size cap"
            if not is_pdf(data):
                return False, f"not a PDF ({r.headers.get('content-type', '')[:30]})"
            dest.write_bytes(data)
            log_download(dest, url, "harvest_psc: SCC docket document")
            return True, ""
        except requests.RequestException as e:
            return False, str(e)[:100]

    def download(self, file_name, dest, max_bytes):
        """The document as a PDF at dest, or False. An HTML answer (or any non-%PDF body) falls back to the
        newest Wayback copy; a give-up is logged for access_audit.py. Returns (ok, address read)."""
        url = doc_url(file_name)
        ok, why = self._fetch(url, dest, max_bytes)
        if ok:
            return True, url
        if why == "above the size cap":
            return False, url
        wb = wayback_url(url)
        if wb:
            ok2, why2 = self._fetch(wb, dest, max_bytes)
            if ok2:
                return True, wb
            why = f"{why}; Wayback {why2}"
        else:
            why += "; no Wayback copy"
        report_failure(url, "000", why[:140])
        return False, url


def parse_fulltext(d):
    """Hits of a FilterPdfSearch answer."""
    return [{"case": r.get("Matter_ID") or "", "doc_num": str(r.get("DocNum") or ""), "doc_name": (r.get("DocName") or "")[:240],
             "doc_type": r.get("DocType") or "", "date": us_date(r.get("DateFiled"))} for r in (d.get("Records") or [])]


def fulltext_terms(plants, leads=LEADS):
    """The names the full-text search is run for: each plant's longest usable name and each lead."""
    seen, out = set(), []
    for t in [p["terms"][-1] if p["terms"] else "" for p in plants] + [x.lower() for x in leads]:
        # the short (core) form, for plants; a placeholder row has no terms
        if t and t not in seen and len(t) >= 5:
            seen.add(t)
            out.append(t)
    return out


# ---------------------------------------------------------------- reading ---

def read_case(scc, d, cap, max_bytes):
    """List a case's documents, download the ones picked, extract and read them."""
    folder = WORK / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    cache = folder / "documents.json"
    docs_all = json.loads(cache.read_text()) if cache.exists() else scc.documents(d["matter_no"])
    if docs_all:
        cache.write_text(json.dumps(docs_all))
    d["documents_listed"] = len(docs_all)
    picked = pick_docs(docs_all, cap, max_bytes)
    docs, parts = [], []
    for f in picked:
        txt = folder / f"{f['DocID']}.txt"
        raw = folder / f"{f['DocID']}.pdf"
        text = txt.read_text(errors="replace") if txt.exists() else ""
        read_from = doc_url(f["FileName"])
        if not text:
            ok = raw.exists() and is_pdf(raw.read_bytes()[:5])
            if not ok:
                ok, read_from = scc.download(f["FileName"], raw, max_bytes)
            if ok:
                text = pdf_text(raw)
                if text.strip():
                    txt.write_text(text)
        out = {"doc_id": str(f["DocID"]), "title": (f.get("Document_Name") or "")[:200], "kind": f["kind"],
               "date": us_date(f.get("Date_Filed")), "url": doc_url(f["FileName"]), "read_from": read_from,
               "saved": str(txt.relative_to(REPO)) if text.strip() else "", "read": len(text.strip()) >= 300}
        if out["read"]:
            out["facts"] = doc_facts(text)
            parts.append(out["facts"])
        docs.append(out)
        time.sleep(0.3)
    return docs, merge_facts(parts)


# ------------------------------------------------------------------ match ---

def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        for p in plants:
            if p["id"] in d.get("_plants", []):
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": match_note(p, d)})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


# ----------------------------------------------------------------- output ---

def docket_block(d, full=True):
    L = [f"- **{d['docket']}**, {d.get('utility') or 'applicant not shown'}: {(d.get('title') or 'title not read')[:300]}",
         f"  - {d.get('status') or 'status not shown'}; opened {d.get('filed') or 'unknown'}"
         + (f"; {d['documents_listed']} filings listed" if d.get("documents_listed") else "") + f"; link {d['url']}"]
    if d.get("leads"):
        L.append("  - Leads named: " + ", ".join(d["leads"]))
    if d.get("fulltext_terms"):
        L.append("  - Full-text search hits for: " + ", ".join(d["fulltext_terms"]))
    if full and d.get("facts"):
        f = d["facts"]
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"),
                         ("in_service", "In service"), ("retirement", "Retirements"), ("location", "Location"),
                         ("coords", "Coordinates")]:
            if f.get(k):
                L.append(f"  - {label}: " + " | ".join(f[k][:4]))
    for doc in d.get("documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['kind']}, {doc['date']}): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year, fulltext):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if not k.startswith("_")} for d in dockets]
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim, "fulltext": fulltext,
            "by_plant": by_plant, "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# State Corporation Commission of Virginia dockets on generation ({today})", "",
         f"PUR cases from {from_year} on. A document's www.scc.virginia.gov/docketsearch/DOCS address is a stable "
         "public link and can be cited. Copies of documents read are in scopes/us-va/work/psc/ and are not committed.",
         "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']})", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No case matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L += docket_block(d)
            L.append(f"  - Match: {next(m['how'] for m in d['matched'] if m['plant_id'] == p['id'])}")
        L.append("")
    L += ["## Key cases that match no GEM plant (leads, possible new plants, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other relevant cases (wires, solar, storage, owner-only; not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    L += ["", "## Full-text search", ""]
    for t, v in fulltext.items():
        L.append(f"- {t}: {v['total']} documents in all years; {sum(v['cases'].values())} hits in PUR cases from {from_year} "
                 f"({', '.join(f'{c} x{n}' for c, n in sorted(v['cases'].items())[:12]) or 'none'})")
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


# ------------------------------------------------------------------- main ---

def build_dockets(cases, plants, only=None):
    """Classified docket records from the case list."""
    dockets = []
    for c in cases:
        num = c["Case_Number"]
        if only and num not in only:
            continue
        relevant, key, reasons, mp, ml = classify(c, plants)
        if only:
            relevant = key = True
            reasons = reasons or ["named on the command line"]
        if not relevant:
            continue
        dockets.append({"docket": num, "matter_no": c["MATTER_NO"], "utility": utility_of(c.get("Case_Caption"), c.get("Case_Name")),
                        "title": clean_ws(c.get("Case_Caption") or c.get("Case_Name")), "filed": us_date(c.get("Case_Established_Date")),
                        "status": c.get("STATUS") or "", "relief_type": "", "url": CASE_PAGE.format(matter=c["MATTER_NO"]),
                        "relevant": relevant, "key": key, "reasons": reasons, "leads": ml,
                        "_plants": [p["id"] for p in mp], "documents": [], "facts": {}})
    return dockets


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2021)
    ap.add_argument("--batch", default="us-va", help="batch folder name: output goes to batches/<batch>/harvest")
    ap.add_argument("--only", help="comma-separated case numbers: read only these (no full-text search)")
    ap.add_argument("--limit", type=int, help="read the documents of this many key cases only")
    ap.add_argument("--dry-run", action="store_true", help="list and classify cases, download nothing, write nothing")
    ap.add_argument("--docs-per-case", type=int, default=12)
    ap.add_argument("--max-mb", type=float, default=80, help="skip documents larger than this")
    ap.add_argument("--no-fulltext", action="store_true")
    a = ap.parse_args()
    out_dir = REPO / "batches" / a.batch / "harvest"
    plants = load_plants()
    today = dt.date.today()
    only = {x.strip() for x in a.only.split(",") if x.strip()} if a.only else None
    scc = Scc()
    cases, ok = scc.cases(a.from_year)
    log(f"{len(cases)} PUR cases from {a.from_year}" + ("" if ok else " (the list stopped early)"))
    have = {c["Case_Number"] for c in cases}
    for n in (only or set()) | set(ALWAYS):
        if n not in have:
            c = scc.case_by_number(n)
            if c:
                cases.append(c)
            else:
                log(f"case {n} not found")
    dockets = build_dockets(cases, plants, only)
    for d in dockets:
        if d["docket"] in ALWAYS:
            d["key"], d["relevant"] = True, True
    log(f"{len(dockets)} relevant; {sum(1 for d in dockets if d['key'])} key")
    if a.dry_run:
        for d in dockets:
            print(f"{'KEY  ' if d['key'] else 'other'} {d['docket']} {d['title'][:110]}")
        return

    fulltext = {}
    if not a.no_fulltext and not only:
        by_case = {d["docket"]: d for d in dockets}
        for term in fulltext_terms(plants):
            hits, total = scc.fulltext(term)
            mine = [h for h in hits if case_year(h["case"]) >= a.from_year]
            counts = {}
            for h in mine:
                counts[h["case"]] = counts.get(h["case"], 0) + 1
            fulltext[term] = {"total": total, "cases": counts, "hits": mine[:20]}
            for c in counts:
                if c in by_case:
                    by_case[c].setdefault("fulltext_terms", []).append(term)
            log(f"full text {term!r}: {total} documents, {len(mine)} in PUR cases from {a.from_year}")
            time.sleep(0.3)

    n = 0
    for d in dockets:
        if not d["key"] or (a.limit is not None and n >= a.limit):
            continue
        n += 1
        det = scc.detail(d["matter_no"])
        d["disposition"] = det.get("Disposition") or ""
        d["final_order_date"] = us_date(det.get("Final_Order_Date") or "")
        d["status"] = det.get("Status") or d["status"]
        log(f"reading {d['docket']}: {d['title'][:90]}")
        d["documents"], d["facts"] = read_case(scc, d, a.docs_per_case, int(a.max_mb * 1e6))
    by_plant, matched = match_all(plants, dockets)
    sources = [
        {"name": "SCC case list (Breeze OData)", "url": CASES_URL, "how": f"{len(cases)} PUR cases from {a.from_year}"},
        {"name": "SCC case details and documents", "url": DOCS_URL,
         "how": f"up to {a.docs_per_case} filings read per key case"},
        {"name": "SCC full-text search", "url": FT_URL,
         "how": "skipped" if (a.no_fulltext or only) else f"{len(fulltext)} plant and lead names searched; hits are leads, not proof"}]
    unmatched = write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today.isoformat(), a.from_year, fulltext)
    log(f"{len(matched)} cases matched to plants; {len(unmatched)} key cases unmatched; wrote {out_dir}")


if __name__ == "__main__":
    main()
