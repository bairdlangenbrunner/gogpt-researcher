"""
Harvest Arizona air permits before a research sweep.

Arizona has no single public air permit archive. The record is six sources read together (probed 2026-12-01,
notes in scopes/us-az/plan.md). None needs a sign-in; two need a browser fingerprint or a rendered page.

  1. ADEQ public notices (azdeq.gov/PublicNotices, needs curl_cffi, which fetch.py routes as cf_impersonate). The list
     holds one line per notice ("MM/DD/YY - Air Quality Permit Renewal | Facility | View Details"). Each air notice
     page names the permit class and number, the permittee, the county and the comment dates, and links the notice,
     draft permit, technical support document and application as PDFs at static.azdeq.gov/pn/.
  2. ADEQ AZURITE (legacy.azdeq.gov/cgi-bin/databases/ltf.pl), the license application tracker. It answers HTML tables
     with the applicant, place, category, status and recent steps (received, complete, substantive review). It lists
     applications before any notice. The search is a GET with the form's own names and a page number; a
     Cloudflare cookie from the clearance store is needed (fetch.py adds it). Every Class I and Class II
     application is read, so a new plant is seen when it is received.
  3. ADEQ MegaSearch (megasearch.azdeq.gov, airPermitCompliance/list): the equipment list of each air permit by place
     name (generators, turbines, engines). A POST with a JSON body and the form's session cookie; it needs the
     same clearance cookie, so it goes through curl_cffi. Searched by each GEM plant name, lead and owner.
  4. Maricopa County Air Quality: the notices table (/1624), the weekly "All Apps" lists and the monthly permits issued
     reports (/2427). The county's own permit system (the AQD portal) is a login; that is the human wall.
  5. Pima County DEQ public notices (pima.gov/454). The plain page is empty script; it needs fetch.py's rendered fetch.
  6. Pinal County Air Quality: the Title V list (/370), the industrial permit list (/368) and one page per facility
     (company, facility, permit number, address, documents, dates). Needs cf_impersonate.
  7. EPA ECHO (air_rest_services, SIC 4911 in Arizona): a cross-check only; its latitude and longitude help place a site.

A permit PDF that answers a page instead of a PDF is detected by its first bytes, then the newest Wayback copy is tried;
a give-up goes to report_failure so access_audit.py retries it. Documents are saved under
scopes/us-az/work/permits/docs/<key>/ and read with pdftotext -layout (OCR when a scan has no text). Units, makers,
models, MW and kW sizes, fuels, hour limits and dates are pulled out. Every save is logged with log_download.

Output in scopes/us-az/work/permits/: <GEM location id>.md and .json, _leads.md, _owners.md, _unmatched.md (power-like
facilities with no GEM match; data_center_fleets.py reads it), _notices.md, _applications.md, _county.md, _epa.md,
index.json. batches/us-az/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and
harvest_summary.md.

    python scopes/us-az/harvest_permits.py --batch batches/us-az              # everything
    python scopes/us-az/harvest_permits.py --only L100000401234 --limit 3     # one plant, 3 documents
    python scopes/us-az/harvest_permits.py --dry-run                          # list reads and matches, no writes
    python scopes/us-az/harvest_permits.py --no-docs                          # lists and matches only
"""
import argparse
import datetime as dt
import io
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, merge_facts, norm_county,  # noqa: E402
                         pick, report_failure, sentences, wayback_url)

SCOPE = "us-az"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
ADEQ = "https://azdeq.gov"
NOTICES = ADEQ + "/PublicNotices"
AZURITE = "https://legacy.azdeq.gov/cgi-bin/databases/ltf.pl"
MEGA = "https://megasearch.azdeq.gov/megasearch/"
MARICOPA = "https://www.maricopa.gov"
MC_NOTICES = MARICOPA + "/1624"
MC_REPORTS = MARICOPA + "/2427"
PIMA = "https://www.pima.gov"
PIMA_NOTICES = PIMA + "/454/Public-Comments-for-Air-Quality-Permits"
PINAL = "https://www.pinal.gov"
PINAL_LISTS = [PINAL + "/370", PINAL + "/368"]
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911"]
FROM_YEAR = 2024

LEADS = {"steele": ["Steele Energy Center", "Steele"], "sunridge": ["Sunridge"], "saguaro-aps": ["Saguaro"],
         "marigold": ["Marigold"], "eagle-eye": ["Eagle Eye"], "pegasus": ["Pegasus"], "mariposa": ["Mariposa"],
         "desert-sun": ["Desert Sun"], "gila-bend": ["Gila Bend"], "redhawk": ["Redhawk"], "sundance": ["Sundance"],
         "coolidge": ["Coolidge Generating"], "copper-crossing": ["Copper Crossing"], "desert-basin": ["Desert Basin"]}
OWNERS = ["Arizona Public Service", "Salt River Project", "Tucson Electric Power", "UNS Electric",
          "Arizona Electric Power Cooperative", "Electrical District", "Pinnacle West", "Southwest Gas", "Calpine",
          "NRG", "Tenaska", "Vistra", "Intersect", "Nextera", "Constellation", "Sempra", "Navopache", "Trico", "Mohave"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|\bplant\b|\bstation\b|data ?cent|hyperscal|compute|"
                        r"server|cloud|colocation|crypto|bitcoin|\bAPS\b|\bSRP\b|\bTEP\b|\bUNS\b|AEPCO|microgrid|"
                        r"peaker|compressor", re.I)
POWER_DROP = re.compile(r"landfill|hospital|school|university|asphalt|concrete|rock|gravel|sand|quarry|mine\b|mining|"
                        r"brick|cement|mortuary|crematory|dry clean|printing|bakery|frito|kohler|hexcel|plastics|"
                        r"container|foundation building|marine corps|airport|water (company|treatment)|sewer", re.I)
REPORT_POWER = re.compile(r"turbine|power plant|power station|generating (station|facility)|data ?cent|hyperscal|microgrid|"
                          r"cogen|energy (center|park|storage|project|facility)|\bLLC\b.*\b(energy|power)\b|peaker|bitcoin|crypto", re.I)
EQUIP = re.compile(r"turbine|engine|generator|\bgen\b|boiler|duct burner|hrsg|combined cycle|simple cycle|rice\b", re.I)
GEN_EQUIP = re.compile(r"turbine|engine|generator|\bGEN\b|boiler", re.I)
SKIP_EQUIP = re.compile(r"batch plant|crusher|screen|concrete|asphalt|storage tank|paint|degreas|wood|fuel dispens|"
                        r"gasoline|conveyor|stockpile|haul|cooling tower|wash", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|natural gas[- ]fired|gas[- ]fired|diesel|emergency (generator|engine)", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW)\b", re.I | re.S)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|twenty)\s+"
                   r"(\([\d]+\)\s+)?(emergency |standby |diesel |natural gas[- ]fired |combustion )*"
                   r"(turbines?|engines?|generators?|gensets?|boilers?)\b", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating "
                   r"hours|limited to)", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|approved|amended)\b"
                   r".{0,60}\b(20[12]\d)\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address"
                      r"|\bsection \d+|township|parcel", re.I)
LATLON = re.compile(r"\b(3[1-7]\.\d{3,})[\s,;/°N-]{1,12}(109\.\d{3,}|11[0-5]\.\d{3,})\b")
READ_FIRST = re.compile(r"permit|technical|support|draft|application|summary|evaluation|review", re.I)
LOW_VALUE = re.compile(r"notice|transmittal|letter|cover|presentation|hearing|comment|aviso", re.I)
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]


def iso_date(s):
    s = (s or "").strip()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    if m:
        y = int(m.group(3))
        return f"{2000 + y if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    m = re.match(r"(\d{1,2})-([A-Z]{3})-(\d{2})", s, re.I)
    if m:
        mon = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"].index(m.group(2).upper()) + 1
        return f"20{m.group(3)}-{mon:02d}-{int(m.group(1)):02d}"
    m = re.search(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?, (\d{4})", s)
    if m:
        mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(m.group(1)) + 1
        return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"
    return ""


def soup(html):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(html or "", "html.parser")
    for x in s(["script", "style"]):
        x.decompose()
    return s


def text_of(html):
    return clean_ws(soup(html).get_text(" "))


# ---------------------------------------------------------------- parsers ---

def parse_adeq_notices(html):
    """Air quality lines of the ADEQ notice list: [{date, type, facility, url}]. Other programs are left out."""
    out, seen = [], set()
    for d in soup(html).find_all("div"):
        t = clean_ws(d.get_text(" "))
        if "View Details" not in t or len(t) > 300 or t in seen:
            continue
        seen.add(t)
        m = re.match(r"(\d{1,2}/\d{1,2}/\d{2})\s*[–—-]\s*(.+?)\s*\|\s*(.+?)\s*\|\s*View Details", t)
        a = d.find("a", href=re.compile(r"/node/\d+"))
        if m and a and re.search(r"air quality|title v|class (i|ii)|air permit", m.group(2), re.I):
            out.append({"date": iso_date(m.group(1)), "type": m.group(2), "facility": m.group(3).strip(),
                        "url": urljoin(ADEQ, a["href"])})
    return out


def parse_adeq_node(html, base=ADEQ):
    """One ADEQ air notice page: permit class and number, permittee, facility, county, comment dates, documents."""
    t = text_of(html)
    out = {"permit_class": "", "permit_no": "", "permittee": "", "facility": "", "county": "", "comment_ends": "",
           "comment_starts": "", "docs": []}
    m = re.search(r"(Class [IVX]+|General|Title V)[^.]{0,40}?(?:Permit )?No\.? ?(\w+)", t)
    if m:
        out["permit_class"], out["permit_no"] = m.group(1), m.group(2)
    for key, rx in (("permittee", r"Permittee: (.+?) Facility:"), ("facility", r"Facility: (.+?)(?: [A-Z0-9][^ ]* [A-Z][a-z]+,? Arizona| Arizona| The facility)")):
        m = re.search(rx, t)
        if m:
            out[key] = m.group(1).strip()
    m = re.search(r"([A-Z][a-z]+) County The facility", t) or re.search(r"located in ([A-Z][a-z]+) County", t)
    if m:
        out["county"] = m.group(1)
    m = re.search(r"comment period ends (?:on )?([A-Z][a-z]+\.? \d{1,2}, \d{4})", t)
    if m:
        out["comment_ends"] = iso_date(m.group(1))
    m = re.search(r"On ([A-Z][a-z]+\.? \d{1,2}, \d{4}), the comment period begins", t)
    if m:
        out["comment_starts"] = iso_date(m.group(1))
    for a in soup(html).find_all("a", href=True):
        h = a["href"]
        if re.search(r"static\.azdeq\.gov/.+\.pdf", h, re.I):
            kind = ("notice" if h.endswith("_pn.pdf") else "draft permit" if h.endswith("_dp.pdf") else
                    "technical support document" if h.endswith("_tsd.pdf") else "application" if h.endswith("_app.pdf")
                    else "document")
            out["docs"].append({"name": kind, "url": h if h.startswith("http") else urljoin(base, h)})
    return out


def parse_azurite(html):
    """AZURITE result tables as [{application_id, applicant, place, category, status, staff, activities, date}]
    and the total ('Results 1 - 25 of 61' gives 61)."""
    s = soup(html)
    out, cur = [], None
    for tb in s.find_all("table"):
        cells = [clean_ws(c.get_text(" ")) for c in tb.find_all(["td", "th"])]
        cells = [c for c in cells if c]
        if "Application ID" in cells:
            def val(label):
                return cells[cells.index(label) + 1] if label in cells and cells.index(label) + 1 < len(cells) else ""
            staff = val("ADEQ Staff Assigned")
            cur = {"application_id": val("Application ID"), "applicant": val("Applicant"), "place": val("Place"),
                   "category": val("License Category"), "status": val("Current Status"),
                   "staff": clean_ws(re.sub(r"\S+@\S+|\[email[^\]]*\]|;|\(\d{3}\) \d{3}-\d{4}", "", staff)), "activities": []}
            out.append(cur)
        elif "Recent Activities" in cells and cur is not None:
            rows = cells[cells.index("Date") + 1:] if "Date" in cells else []
            for i in range(0, len(rows) - 1, 2):
                if re.match(r"\d{1,2}-[A-Z]{3}-\d{2}", rows[i + 1]):
                    cur["activities"].append({"step": rows[i], "date": iso_date(rows[i + 1])})
    for r in out:
        r["date"] = max((a["date"] for a in r["activities"]), default="")
    m = re.search(r"Results \d+ - \d+ of (\d+)", text_of(html))
    return out, int(m.group(1)) if m else len(out)


def parse_mega(data):
    """MegaSearch rows grouped by place: {plcIdno: {name, address, city, equipment: [descriptions]}}."""
    out = {}
    for r in (data or {}).get("airPermitCompliance") or []:
        g = out.setdefault(r.get("plcIdno"), {"name": r.get("plcName") or "", "address": r.get("address") or "",
                                               "city": r.get("city") or "", "ltf": r.get("ltfIdno"), "equipment": []})
        d = clean_ws(r.get("description") or "")
        if d and d not in g["equipment"]:
            g["equipment"].append(d)
    return out


def parse_maricopa_notices(html, base=MARICOPA):
    """Rows of the county's public notice table: [{type, starts, ends, facility_no, permit_no, name, address, url}]."""
    out = []
    for tr in soup(html).find_all("tr"):
        tds = {td.get("data-th", "").replace("​", "").strip().lower(): td for td in tr.find_all("td")}
        if not tds:
            continue
        keys = list(tds)
        def td(prefix):
            return next((tds[k] for k in keys if k.startswith(prefix)), None)
        fac, who, docs = td("facility"), td("permittee"), td("documents")
        if fac is None or who is None:
            continue
        ft = [clean_ws(x) for x in fac.stripped_strings]
        wt = [clean_ws(x.replace("​", "")) for x in who.stripped_strings]
        a = docs.find("a", href=True) if docs is not None else None
        out.append({"type": clean_ws(td("notice").get_text(" ")) if td("notice") is not None else "",
                    "starts": iso_date(td("start").get_text(" ")) if td("start") is not None else "",
                    "ends": iso_date(td("end").get_text(" ")) if td("end") is not None else "",
                    "facility_no": ft[0] if ft else "", "permit_no": ft[1] if len(ft) > 1 else "",
                    "name": wt[0] if wt else "", "address": ", ".join(wt[1:]), "url": urljoin(base, a["href"]) if a else ""})
    return out


def parse_report_links(html, base=MARICOPA):
    """Weekly 'All Apps' lists and monthly permits issued reports: [{name, url}], newest first as the page lists them."""
    out = []
    for a in soup(html).find_all("a", href=True):
        n = clean_ws(a.get_text(" "))
        if re.search(r"DocumentCenter/View/\d+", a["href"]) and re.search(r"All Apps|Permits Issued", n):
            out.append({"name": n, "url": urljoin(base, a["href"].split("?")[0])})
    return out


def parse_pima(text):
    """Pima County's notice page text: notice sections and the permit lines under each:
    [{section, permit_no, name}]. 'None at this time.' sections give nothing."""
    t = clean_ws(text)
    out = []
    parts = re.split(r"(Air Quality (?:New Proposed Permit|General Permit|Permit Renewal|Permit Revision) Public Notices)", t)
    for i in range(1, len(parts) - 1, 2):
        body = parts[i + 1].split("Public Comment Form")[0]
        for m in re.finditer(r"Air Quality Permit #(\d+) (.+?) (?=Public notice|Draft permit|Air Quality Permit #|$)", body):
            out.append({"section": parts[i], "permit_no": m.group(1), "name": m.group(2).strip()})
    return out


def parse_pinal_list(html, base=PINAL):
    """Facility page links on a Pinal permit list: [{name, url}]. Navigation links are dropped by name."""
    out, seen = [], set()
    for a in soup(html).find_all("a", href=True):
        n = clean_ws(a.get_text(" "))
        if re.match(r"/\d+/[A-Za-z]", a["href"]) and n and n not in ("Link to page",) and a["href"] not in seen:
            if re.search(r"Offices|Board|Commissions|Notification|Records|Postings|Terms|Permitting|Industrial|"
                         r"Air Quality|Our County|^Live$|^Work$|Dust|Burn|Title V", n, re.I) and not POWER_NAME.search(n):
                continue
            seen.add(a["href"])
            out.append({"name": n, "url": urljoin(base, a["href"])})
    return out


def parse_pinal_facility(html, base=PINAL):
    """A Pinal facility page: company, facility, permit number, address, type of operation, dates and PDF links."""
    s = soup(html)
    block = s.find(class_="fr-view") or s
    t = clean_ws(block.get_text(" "))
    out = {"company": "", "facility": "", "permit_no": "", "address": "", "operation": "", "dates": {}, "docs": []}
    for key, rx in (("company", r"Company Name:\s*(.+?)\s+Facility Name:"), ("facility", r"Facility Name:\s*(.+?)\s+Permit Number:"),
                    ("permit_no", r"Permit Number:\s*(\S+)"), ("address", r"Facility Address:\s*(.+?)\s+Type of Operation:"),
                    ("operation", r"Type of Operation:\s*(.+?)\s+Documents:")):
        m = re.search(rx, t)
        if m:
            out[key] = m.group(1).strip()
    for label in ("Effective Date", "Revision Date", "Expiration Date"):
        m = re.search(label + r"\s*:?\s*([A-Z][a-z]+ \d{1,2}, \d{4})", t)
        if m:
            out["dates"][label.split()[0].lower()] = iso_date(m.group(1))
    for a in block.find_all("a", href=True):
        if re.search(r"DocumentCenter/View/\d+", a["href"]):
            out["docs"].append({"name": clean_ws(a.get_text(" ")), "url": urljoin(base, a["href"])})
    return out


def parse_echo(data):
    """ECHO facilities as [{name, source_id, address, city, county, lat, lon, naics, programs, status}]."""
    out = []
    for f in ((data or {}).get("Results") or {}).get("Facilities") or []:
        def num(x):
            try:
                return float(x)
            except (TypeError, ValueError):
                return None
        out.append({"name": f.get("AIRName") or "", "source_id": f.get("SourceID") or "", "address": f.get("AIRStreet") or "",
                    "city": f.get("AIRCity") or "", "county": f.get("AIRCounty") or "", "lat": num(f.get("FacLat")),
                    "lon": num(f.get("FacLong")), "naics": f.get("AIRNAICSDescs") or "", "programs": f.get("AIRPrograms") or "",
                    "status": f.get("AIRStatus") or "", "registry_id": f.get("RegistryID") or ""})
    return out


# ----------------------------------------------------------------- plants ---

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "arizona", "generating",
           "county", "solar", "desert", "apache", "valencia"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|energy facility|energy center|energy project|energy park|plant|power facility)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((az|arizona)\)", "", n, flags=re.I)
    terms, core = {n.lower()}, n
    for _ in range(3):
        nc = SUFFIX.sub("", core).strip()
        if nc == core:
            break
        core = nc
    if core and len(core) >= 5:
        terms.add(core.lower())
    return [t for t in sorted(terms, key=len, reverse=True) if not (len(t.split()) == 1 and (t in GENERIC or len(t) < 5))]


def term_in(term, text):
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", (text or "").lower()))


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Arizona"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                    "owner": clean_ws(str(r.get("Owner(s)", "") or "")), "county": norm_county(str(r.get("Local area (taluk, county)", "") or "")),
                    "city": clean_ws(str(r.get("City", "") or ""))})
    return out


def power_like(fac):
    """True when a facility could be a power plant or a fleet of generators: its name, its codes or its equipment say so."""
    n = fac.get("name") or ""
    if POWER_DROP.search(n) and not re.search(r"power|electric|generat|turbine|data ?cent", n, re.I):
        return False
    return bool(POWER_NAME.search(n) or fac.get("sic") == "4911" or "4911" in " ".join(fac.get("codes") or [])
                or any(GEN_EQUIP.search(e) and not SKIP_EQUIP.search(e) for e in fac.get("equipment") or []))


def match(fac, plants):
    """(plants matched, leads matched, owners matched, how). Name match is a lead for the researcher to confirm."""
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"])]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower(), text) for n in names)]
    mo = [o for o in OWNERS if term_in(o.lower(), text)]
    return mp, ml, mo


# ------------------------------------------------------------------- net ---

class Net:
    """Reads pages through fetch.py's ladder, JSON and the MegaSearch session through curl_cffi, and PDFs by curl."""

    def __init__(self, offline=False):
        self.offline = offline
        self.mega_session = None
        self.calls = 0

    def page(self, url, render=False, timeout=90):
        if self.offline:
            return None
        self.calls += 1
        for i in range(2):
            try:
                p = fetch.fetch_page(url, timeout=timeout, force_render=render)
            except Exception as e:  # noqa: BLE001
                log(f"{url}: {str(e)[:80]}")
                continue
            if p.status == "200" and (p.text or "").strip():
                return p.text
            time.sleep(2)
        report_failure(url, "000", "page did not load through the fetch ladder")
        return None

    def json_get(self, url, params=None):
        if self.offline:
            return None
        self.calls += 1
        try:
            r = requests.get(url, params=params, timeout=120, headers={"User-Agent": CHROME_UA})
            return r.json() if r.status_code == 200 else None
        except (requests.RequestException, ValueError):
            report_failure(url, "000", "ECHO request failed")
            return None

    def mega(self, name):
        """MegaSearch air equipment rows for a place name, or None when the session cannot be opened."""
        if self.offline:
            return None
        try:
            from curl_cffi import requests as cr
            if self.mega_session is None:
                ck, ua = fetch._clearance_cookie(MEGA)
                cookies = dict(p.strip().split("=", 1) for p in (ck or "").split(";") if "=" in p)
                self.mega_session = cr.Session(impersonate="chrome", cookies=cookies)
                self.mega_session.get(MEGA, headers={"User-Agent": ua or CHROME_UA}, timeout=60)
            body = json.dumps({"facilityName": name, "uniqueId": "", "address": "", "city": "", "zip": "", "apc": True})
            self.calls += 1
            r = self.mega_session.post(MEGA + "airPermitCompliance/list", data=body, timeout=90,
                                       headers={"Content-Type": "application/json; charset=utf-8"})
            return r.json() if r.status_code == 200 else None
        except Exception as e:  # noqa: BLE001
            log(f"megasearch {name}: {str(e)[:80]}")
            return None

    def download(self, url, dest):
        """PDF at dest, or '' when it fails; falls back to the newest Wayback copy and logs a give-up."""
        if dest.exists() and dest.stat().st_size > 500:
            return str(url)
        for u in (url, wayback_url(url) or ""):
            if not u:
                continue
            try:
                fetch.download(u, dest, timeout=240)
                head = dest.read_bytes()[:5]
                if dest.stat().st_size > 500 and head.startswith(PDF_OK):
                    log_download(dest, u, "harvest_permits: permit document")
                    return u
            except Exception as e:  # noqa: BLE001
                log(f"{u}: {str(e)[:80]}")
            dest.unlink(missing_ok=True)
        report_failure(url, "000", "permit document did not download (not a PDF, and no Wayback copy)")
        return ""


def pdf_text(path):
    t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if len(t.strip()) < 300:
        try:
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def xlsx_text(path):
    """One line per row of a workbook (the county's All Apps lists are xlsx files), cells joined by ' | '."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(Path(path).read_bytes()), read_only=True, data_only=True)
    except Exception as e:  # noqa: BLE001
        log(f"{path}: not a readable workbook ({str(e)[:60]})")
        return ""
    lines = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            cells = [clean_ws(str(c)) for c in row if c not in (None, "")]
            if cells:
                lines.append(" | ".join(cells))
    return "\n".join(lines)


def doc_text(path):
    """Text of a downloaded document: a workbook (PK header) by openpyxl, anything else as a PDF."""
    return xlsx_text(path) if Path(path).read_bytes()[:2] == b"PK" else pdf_text(path)


def doc_facts(text):
    """Sentences that state units, makers, models, sizes, fuels, hour limits, dates and place."""
    return {"units": [f"{a} {clean_ws(b)[:80]} {c} {d}" for a, b, c, d in UNITS.findall(text)][:12],
            "counts": sorted({clean_ws(m.group(0)) for m in COUNT.finditer(text)})[:10],
            "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
            "equipment_maker_model": pick(text, DOCKET_MAKER, 8),
            "megawatts": pick(text, DOCKET_SIZE, 8), "fuel": pick(text, FUEL, 4), "limits": pick(text, LIMIT, 6),
            "dates": pick(text, DATES, 6), "location": pick(text, LOCATION, 5),
            "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3]}


# --------------------------------------------------------------- building ---

def new_fac(key, name, source, **kw):
    f = {"key": key, "name": clean_ws(name), "source": source, "company": "", "county": "", "city": "", "address": "",
         "codes": [], "hint": "", "lat": None, "lon": None, "found_by": [source], "links": [], "permits": [],
         "applications": [], "docs": [], "equipment": []}
    f.update(kw)
    return f


def fold(facs, f):
    """Merge a new facility record into the dict by key, or by a close name."""
    k = f["key"]
    if k not in facs:
        for o in facs.values():
            if slug(o["name"]) == slug(f["name"]) and slug(f["name"]):
                k = o["key"]
                break
    if k not in facs:
        facs[k] = f
        return f
    o = facs[k]
    for field in ("company", "county", "city", "address", "hint", "lat", "lon"):
        if not o.get(field) and f.get(field):
            o[field] = f[field]
    for field in ("codes", "found_by", "links", "permits", "applications", "docs", "equipment"):
        for x in f.get(field) or []:
            if x not in o[field]:
                o[field].append(x)
    return o


def collect_adeq(net, facs, since):
    html = net.page(NOTICES)
    n = 0
    for row in parse_adeq_notices(html or ""):
        if row["date"] and row["date"] < since:
            continue
        node = parse_adeq_node(net.page(row["url"]) or "")
        name = row["facility"] or node["facility"]
        f = new_fac("adeq-" + slug(name), name, "ADEQ public notices", company=node["permittee"], county=node["county"],
                    permits=[{"number": node["permit_no"], "type": node["permit_class"] or row["type"], "status": "notice",
                              "step": f"notice {row['date']}", "comment_ends": node["comment_ends"]}],
                    links=[{"kind": "ADEQ notice page", "url": row["url"]}], docs=[{**d, "number": node["permit_no"]} for d in node["docs"]])
        fold(facs, f)
        n += 1
    return n


def collect_azurite(net, facs, since):
    n = 0
    for cat in ("Class I", "Class II", "General"):
        page, total = 1, 0
        while True:
            url = (f"{AZURITE}?Application+ID=&Applicant=&Place+Name=&Place+City=&Category={quote_plus(cat)}"
                   f"&pagenum={page}&cgifunction=Search")
            html = net.page(url)
            rows, total = parse_azurite(html or "")
            if not rows:
                break
            for r in rows:
                if r["date"] and r["date"] < since:
                    continue
                name = r["place"] or r["applicant"]
                fold(facs, new_fac("az-" + slug(r["applicant"] + "-" + r["place"]), name, "ADEQ AZURITE", company=r["applicant"],
                                   applications=[{"number": r["application_id"], "type": r["category"], "status": r["status"],
                                                  "step": f"{r['activities'][0]['step']} {r['activities'][0]['date']}" if r["activities"] else "",
                                                  "received": next((a["date"] for a in r["activities"] if a["step"].startswith("Receipt")), "")}],
                                   links=[{"kind": "AZURITE search", "url": url}]))
                n += 1
            if page * 25 >= total or page > 40:
                break
            page += 1
    return n


def collect_mega(net, facs, plants):
    """Equipment lists by place name for each plant, lead and owner name."""
    names = sorted({t for p in plants for t in p["terms"]} | {n.lower() for ns in LEADS.values() for n in ns})
    n = 0
    for name in names:
        data = net.mega(name)
        for pid, g in parse_mega(data).items():
            eq = [e for e in g["equipment"] if not SKIP_EQUIP.search(e)]
            fold(facs, new_fac("mega-" + str(pid), g["name"], "ADEQ MegaSearch", address=g["address"], city=g["city"],
                               equipment=eq, found_by=[f"ADEQ MegaSearch name: {name}"],
                               links=[{"kind": "MegaSearch place id", "url": MEGA + f"#place-{pid}"}]))
            n += 1
    return n


def collect_maricopa(net, facs, since):
    n = 0
    for r in parse_maricopa_notices(net.page(MC_NOTICES) or ""):
        fold(facs, new_fac("mc-" + slug(r["facility_no"] or r["name"]), r["name"], "Maricopa County notices", company=r["name"],
                           county="Maricopa", address=r["address"],
                           permits=[{"number": r["permit_no"], "type": r["type"], "status": "notice", "step": f"comment {r['starts']} to {r['ends']}",
                                     "comment_ends": r["ends"]}],
                           links=[{"kind": "Maricopa notice documents", "url": r["url"]}] if r["url"] else []))
        n += 1
    return n


def collect_maricopa_reports(net, keep=4):
    """Lines of the newest weekly and monthly reports that look like power or generator sites: [{report, line}]."""
    out = []
    links = parse_report_links(net.page(MC_REPORTS) or "")
    weekly = [l for l in links if "All Apps" in l["name"]][:keep]
    monthly = [l for l in links if "Permits Issued" in l["name"]][:2]
    for l in weekly + monthly:
        dest = DOCS / "maricopa" / (slug(l["name"]) + ".bin")
        dest.parent.mkdir(parents=True, exist_ok=True)
        got = net.download(l["url"], dest)
        if not got:
            continue
        for line in doc_text(dest).splitlines():
            if REPORT_POWER.search(line) and not POWER_DROP.search(line) and len(line.strip()) > 20:
                out.append({"report": l["name"], "url": l["url"], "line": clean_ws(line)[:260]})
    return out


def collect_pima(net, facs):
    n = 0
    html = net.page(PIMA_NOTICES, render=True)
    for r in parse_pima(text_of(html or "")):
        fold(facs, new_fac("pima-" + r["permit_no"], r["name"], "Pima County notices", county="Pima",
                           permits=[{"number": r["permit_no"], "type": r["section"], "status": "notice", "step": "on the county notice page"}],
                           links=[{"kind": "Pima notice page", "url": PIMA_NOTICES}]))
        n += 1
    return n


def collect_pinal(net, facs, limit_pages=80):
    n = 0
    seen = set()
    for lst in PINAL_LISTS:
        for item in parse_pinal_list(net.page(lst) or "")[:limit_pages]:
            if item["url"] in seen or (lst.endswith("/368") and not POWER_NAME.search(item["name"])):
                continue
            seen.add(item["url"])
            d = parse_pinal_facility(net.page(item["url"]) or "")
            if not d["permit_no"] and not d["company"]:
                continue
            fold(facs, new_fac("pinal-" + slug(d["permit_no"] or item["name"]), d["facility"] or item["name"], "Pinal County permits",
                               company=d["company"], county="Pinal", address=d["address"], hint=d["operation"],
                               permits=[{"number": d["permit_no"], "type": "Title V" if d["permit_no"].upper().startswith("V") else "Pinal permit",
                                         "status": "issued", "step": " ".join(f"{k} {v}" for k, v in d["dates"].items()),
                                         "comment_ends": ""}],
                               links=[{"kind": "Pinal facility page", "url": item["url"]}], docs=[{**x, "number": d["permit_no"]} for x in d["docs"]]))
            n += 1
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "AZ", "p_sic": sic, "p_act": "Y"})
        qid = (((j or {}).get("Results") or {}).get("QueryID"))
        if not qid:
            continue
        page = net.json_get(ECHO + ".get_qid", {"output": "JSON", "qid": qid, "pageno": 1, "pagesize": 500, "qcolumns": ECHO_COLS})
        for e in parse_echo(page):
            fold(facs, new_fac("echo-" + e["source_id"], e["name"], "EPA ECHO", county=e["county"], city=e["city"], address=e["address"],
                               codes=[f"SIC {sic}", e["naics"]], hint=e["programs"], lat=e["lat"], lon=e["lon"],
                               links=[{"kind": "ECHO facility", "url": f"https://echo.epa.gov/detailed-facility-report?fid={e['registry_id']}"}]))
            n += 1
    return n


def read_documents(net, facs, keys, cap):
    """Download and read the permit documents of the given facilities (best first, at most `cap` each)."""
    for k in keys:
        f = facs[k]
        docs = sorted(f["docs"], key=lambda d: (bool(LOW_VALUE.search(d["name"])), not READ_FIRST.search(d["name"])))[:cap]
        for d in docs:
            dest = DOCS / slug(k) / (slug(d.get("number") or "doc") + "_" + slug(d["name"]) + ".pdf")
            dest.parent.mkdir(parents=True, exist_ok=True)
            got = net.download(d["url"], dest)
            d["saved"] = str(dest.relative_to(REPO)) if got else ""
            if got:
                txt = doc_text(dest)
                if txt.strip():
                    tp = dest.with_suffix(".txt")
                    tp.write_text(txt, encoding="utf-8")
                    log_download(tp, got, "harvest_permits: text of the permit document")
                    d["facts"] = {a: b for a, b in doc_facts(txt).items() if b}
            else:
                d["state"] = "not downloaded; open the address by hand"


# ---------------------------------------------------------------- output ---

def slim(f):
    keep = ("key", "name", "source", "company", "county", "city", "address", "codes", "hint", "lat", "lon", "found_by", "links",
            "permits", "applications", "docs", "equipment")
    return {k: f.get(k) for k in keep}


def fac_md(f, how=""):
    L = [f"- {f['name']} ({', '.join(x for x in (f['city'], f['county']) if x) or 'place not shown'}; {f['source']})"]
    if how:
        L.append(f"    - match: {how}")
    if f["company"]:
        L.append(f"    - company: {f['company']}")
    for p in f["permits"]:
        L.append(f"    - permit: {p['number']} {p['type']} {p['status']} {p['step']}".rstrip())
    for a in f["applications"]:
        L.append(f"    - application: {a['number']} {a['type']}, {a['status']}, {a['step']}")
    if f["equipment"]:
        L.append("    - equipment on the ADEQ list: " + "; ".join(f["equipment"][:12]))
    for l in f["links"][:3]:
        L.append(f"    - {l['kind']}: {l['url']}")
    for d in f["docs"]:
        L.append(f"    - document {d['name']}: {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else "")
                 + (f" ({d['state']})" if d.get("state") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    return L


def write_outputs(facs, plants, report_lines, batch_dir, today, calls, ok):
    WORK.mkdir(parents=True, exist_ok=True)
    matches, leads, owners, unmatched, matched = {}, {k: [] for k in LEADS}, {}, [], []
    for f in facs.values():
        mp, ml, mo = match(f, plants)
        for p in mp:
            matches.setdefault(p["id"], {"name": p["name"], "facilities": []})["facilities"].append(
                {"key": f["key"], "name": f["name"], "how": "matched by name, check it is this plant"})
        for k in ml:
            leads[k].append(f["key"])
        for o in mo:
            owners.setdefault(o, []).append(f["key"])
        if mp or ml:
            matched.append(slim(f))
        elif power_like(f):
            unmatched.append(slim(f))
    for pid, m in matches.items():
        L = [f"# {m['name']} ({pid}): Arizona permit records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (WORK / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (WORK / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (WORK / "_unmatched.md").write_text(
        "# Arizona facilities that look like power or data center sites but match no GEM plant or lead\n\n"
        "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a "
        "power plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only; 20 MW in the EU and UK).\n\n"
        + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (WORK / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (WORK / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    apps = [f for f in facs.values() if f["applications"]]
    (WORK / "_applications.md").write_text("# Open license applications (ADEQ AZURITE)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in apps if power_like(f)) + "\n", encoding="utf-8")
    (WORK / "_notices.md").write_text("# Public notices by source\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "notice" for p in f["permits"])) + "\n", encoding="utf-8")
    (WORK / "_county.md").write_text("# Maricopa County weekly and monthly report lines that look like power sites\n\n" + "\n".join(
        f"- {r['report']}: {r['line']} ({r['url']})" for r in report_lines) + "\n", encoding="utf-8")
    (WORK / "_epa.md").write_text("# EPA ECHO Arizona SIC 4911 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched,
            "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (WORK / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches),
                                                 "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# Arizona permit harvest, {today}\n\n{len(facs)} facilities from ADEQ notices, AZURITE, MegaSearch, Maricopa, Pima, Pinal and ECHO. "
        f"{len(matches)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-az")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    args = ap.parse_args(argv)
    net = Net()
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    facs, ok = {}, True
    for label, fn in (("ADEQ notices", lambda: collect_adeq(net, facs, args.since)), ("AZURITE", lambda: collect_azurite(net, facs, args.since)),
                      ("MegaSearch", lambda: collect_mega(net, facs, plants)), ("Maricopa notices", lambda: collect_maricopa(net, facs, args.since)),
                      ("Pima", lambda: collect_pima(net, facs)), ("Pinal", lambda: collect_pinal(net, facs)), ("ECHO", lambda: collect_echo(net, facs))):
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    report_lines = [] if args.dry_run else collect_maricopa_reports(net)
    if not args.no_docs and not args.dry_run:
        keys = [k for k, f in facs.items() if f["docs"] and (any(match(f, plants)[:2]) or power_like(f))]
        read_documents(net, facs, keys, args.limit or 3)
    if args.dry_run:
        for f in facs.values():
            mp, ml, mo = match(f, plants)
            print(f"{f['source'][:22]:22} {f['name'][:50]:50} {[p['name'] for p in mp][:2]} {ml}")
        return 0
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = write_outputs(facs, plants, report_lines, out, dt.date.today().isoformat(), net.calls, ok)
    print(f"wrote {out}/facilities.json: {len(facs)} facilities, {len(data['matches'])} plants matched, {len(data['unmatched'])} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
