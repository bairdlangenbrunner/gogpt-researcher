"""
Harvest West Virginia air permits before a research sweep.

West Virginia has one air permit authority, the Department of Environmental Protection's Division of Air Quality
(DAQ), and it posts its records in four places that need no sign-in (probed 2026-12-08, notes in scopes/us-wv/plan.md):

  1. The NSR Permit Applications page (dep.wv.gov/daq/permitting/Pages/NSR-Permit-Applications.aspx). One block per
     large construction permit (45CSR13 and 45CSR14 PSD) with the permit number, facility ID, type, last day to comment
     and every application, preliminary determination, draft permit and modeling file as a PDF at apps.dep.wv.gov.
  2. The "all active applications" list DEP publishes from that page as a Google Sheet (CSV). Every open construction
     permit, general permit and modification, with the permittee, facility name, received date, notice date and the last
     day to comment. A project shows here the day DAQ logs the application, before any notice.
  3. The Title V operating permit page (dep.wv.gov/daq/permitting/titlevpermits). A table by company with each
     facility's ID number, final permits, fact sheets, drafts and modifications.
  4. The folders behind those links. apps.dep.wv.gov/Documents/DAQ/NSRPermits/<facility id>/Draft|Final/ and
     .../TitleVPermits/<facility id>/ are plain file listings, so a document the page does not link is found there.

  5. The DEP public notice archive (apps.dep.wv.gov/listserv, a JSON call api.cfc?method=searchArchive on the "DEP Public Notice"
     list). Every air quality notice since the start date, with the county and company in the subject.

Two more are read for cross-checks. The ESS public query (apps.dep.wv.gov/webapp/_dep/securearea/public_query) is a form
that answers without a sign-in; it holds the electronically filed applications (general permits, emergency generator
registrations, asbestos) by applicant name. EPA ECHO (air_rest_services, SIC 4911, 4931 and 7374 in West Virginia) gives
coordinates and a second list of facilities. The DAQ document database "Application Enhancer" (documents.dep.wv.gov)
needs a login; DEP posts a shared guest login on its own pages, but no script uses it (see the plan's human walls).

A permit PDF that answers a page instead of a PDF is detected by its first bytes, then the newest Wayback copy is tried;
a give-up goes to report_failure so access_audit.py retries it. Documents are saved under
scopes/us-wv/work/permits/docs/<key>/ and read with pdftotext -layout (OCR when a scan has no text). Units, makers,
models, MW and kW sizes, fuels, hour limits and dates are pulled out. Every save is logged with log_download.

Output in scopes/us-wv/work/permits/: <GEM location id>.md and .json, _leads.md, _owners.md, _unmatched.md (power-like
facilities with no GEM match; data_center_fleets.py reads it), _notices.md, _applications.md, _epa.md, index.json.
batches/us-wv/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and
harvest_summary.md.

    python scopes/us-wv/harvest_permits.py --batch batches/us-wv              # everything
    python scopes/us-wv/harvest_permits.py --only L100000402402 --limit 3     # one plant, 3 documents
    python scopes/us-wv/harvest_permits.py --dry-run                          # list reads and matches, no writes
    python scopes/us-wv/harvest_permits.py --no-docs                          # lists and matches only
"""
import argparse
import csv
import datetime as dt
import io
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, merge_facts, norm_county,  # noqa: E402
                         pick, report_failure, sentences, wayback_url)

SCOPE = "us-wv"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
DEP = "https://dep.wv.gov"
APPS = "https://apps.dep.wv.gov"
NSR_PAGE = DEP + "/daq/permitting/Pages/NSR-Permit-Applications.aspx"
NSR_SHEET = ("https://docs.google.com/spreadsheets/d/e/2PACX-1vTtj2tn7oplRSeLVeOxbJz9Vg6RX6eOLxPPKdiEJ7EUCOcSwoXR-9tMXEjxnm2fo5-"
             "t69FNfCrYxHik/pub?output=csv")
TV_PAGE = DEP + "/daq/permitting/titlevpermits/Pages/default.aspx"
NSR_DIR = APPS + "/Documents/DAQ/NSRPermits/"
TV_DIR = APPS + "/Documents/DAQ/TitleVPermits/"
ESS = APPS + "/webapp/_dep/securearea/public_query/"
NOTICE_API = APPS + "/listserv/api.cfc"
NOTICE_PAGE = APPS + "/listserv/?window=archive&listID=1&keyword=Division%20of%20Air%20Quality"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
FROM_YEAR = 2024

# DEP facility IDs start with the county's three-digit FIPS code (053-00136 is Mason County).
COUNTY_BY_CODE = {f"{2 * i + 1:03d}": n for i, n in enumerate([
    "Barbour", "Berkeley", "Boone", "Braxton", "Brooke", "Cabell", "Calhoun", "Clay", "Doddridge", "Fayette", "Gilmer", "Grant",
    "Greenbrier", "Hampshire", "Hancock", "Hardy", "Harrison", "Jackson", "Jefferson", "Kanawha", "Lewis", "Lincoln", "Logan",
    "McDowell", "Marion", "Marshall", "Mason", "Mercer", "Mineral", "Mingo", "Monongalia", "Monroe", "Morgan", "Nicholas", "Ohio",
    "Pendleton", "Pleasants", "Pocahontas", "Preston", "Putnam", "Raleigh", "Randolph", "Ritchie", "Roane", "Summers", "Taylor",
    "Tucker", "Tyler", "Upshur", "Wayne", "Webster", "Wetzel", "Wirt", "Wood", "Wyoming"])}

LEADS = {"monarch-point-pleasant": ["Monarch Cloud", "Monarch Cloud Campus", "Point Pleasant Campus", "Power Pleasant"],
         "adams-fork": ["Adams Fork", "TransGas", "Twisted Gun", "Harless"], "ridgeline": ["Ridgeline", "Fundamental Data"],
         "mount-storm-cc": ["Mount Storm", "Mt. Storm", "Mt Storm"], "terraspark": ["TerraSpark", "Terra Spark"],
         "fort-martin": ["Fort Martin", "Ft. Martin"], "cpv-shay": ["CPV Shay", "Shay Clean"], "wolf-summit": ["Wolf Summit"],
         "moundsville": ["Moundsville Power", "Calpine Mid-Atlantic"], "empire-green": ["Empire Green"],
         "longview": ["Longview Power", "Longview Plant"], "harrison-gas": ["Harrison Power"],
         "cumulus-buffalo": ["Cumulus Group"], "mountaineer": ["Mountaineer"], "amos": ["John E. Amos", "Amos Plant"],
         "mitchell": ["Mitchell Plant", "Mitchell Power"], "ceredo": ["Ceredo"]}
OWNERS = ["Appalachian Power", "Monongahela Power", "Mon Power", "Potomac Edison", "Allegheny Energy", "FirstEnergy",
          "Dominion Energy", "Virginia Electric", "Longview Power", "Calpine", "Constellation", "Vistra", "Luminant",
          "Wheeling Power", "Kentucky Power", "Fundamental Data", "TransGas", "Monarch Cloud", "CPV", "Empire Green",
          "Mountain State Clean Energy", "Wolf Summit", "Westlake", "Axiall", "Ohio Valley Electric", "Pleasants Energy"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|\bplant\b|\bstation\b|data ?cent|hyperscal|compute|"
                        r"server|cloud|colocation|crypto|bitcoin|microgrid|peaker|compressor|campus|\bAEP\b|\bAPCo\b", re.I)
POWER_DROP = re.compile(r"landfill|hospital|school|university|asphalt|concrete|rock|gravel|sand|quarry|mine\b|mining|"
                        r"brick|cement|mortuary|crematory|dry clean|printing|bakery|well pad|wellpad|tank battery|"
                        r"preparation plant|coal prep|water (company|treatment)|sewer|asbestos|demolition|renovation", re.I)
REPORT_POWER = POWER_NAME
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
                      r"|\bsection \d+|district|parcel", re.I)
LATLON = re.compile(r"\b(3[7-9]\.\d{3,}|40\.[0-6]\d{2,})[\s,;/°N-]{1,12}-?(7[7-9]\.\d{3,}|8[0-2]\.\d{3,})\b")
READ_FIRST = re.compile(r"permit|technical|support|draft|application|summary|evaluation|review|determination", re.I)
LOW_VALUE = re.compile(r"notice|transmittal|letter|cover|presentation|hearing|comment|response to|email", re.I)
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")
ESS_SKIP = re.compile(r"asbestos|storm water|npdes|sewage", re.I)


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


def county_of(facility_id):
    return COUNTY_BY_CODE.get((facility_id or "")[:3], "")


# ---------------------------------------------------------------- parsers ---

def parse_nsr_page(html):
    """One entry per block of the NSR Permit Applications page:
    [{name, company, facility, permit_no, facility_id, type, comment_ends, docs: [{name, url}]}]."""
    out = []
    for det in soup(html).find_all("details"):
        h4 = det.find("h4")
        if not h4 or det.find("details"):
            continue
        title = clean_ws(h4.get_text(" "))
        txt = det.get_text("\n")

        def field(label):
            m = re.search(label + r"\s*:\s*([^\n]*)", txt)
            return clean_ws(m.group(1)) if m else ""
        company, _, facility = title.partition(";")
        docs = []
        for a in det.find_all("a", href=True):
            if re.search(r"\.(pdf|docx?|xlsx?)(\?|$)", a["href"], re.I) or "/Documents/" in a["href"]:
                url = urljoin(APPS + "/", a["href"].replace(" ", "%20"))
                if url not in [d["url"] for d in docs]:
                    docs.append({"name": clean_ws(a.get_text(" ")) or clean_ws(a.get("title", "")), "url": url})
        out.append({"name": clean_ws(facility) or clean_ws(company), "company": clean_ws(company), "facility": clean_ws(facility),
                    "permit_no": field("Permit Number"), "facility_id": field("Facility ID"), "type": field("Permit Type"),
                    "comment_ends": iso_date(field("Last Day to Comment")), "docs": docs})
    return out


def parse_sheet(text):
    """Rows of DEP's published list of active applications: [{received, type, permit_no, facility_id, permittee, facility,
    start_up, notice_date, comment_ends, at_the_fence}]. The engineer's name is not kept."""
    out = []
    for r in csv.DictReader(io.StringIO((text or "").lstrip("﻿"))):
        if not (r.get("Permit Number") or "").strip():
            continue
        out.append({"received": iso_date(r.get("Date Received", "")), "type": clean_ws(r.get("Permit Type", "")),
                    "permit_no": clean_ws(r.get("Permit Number", "")), "facility_id": clean_ws(r.get("Facility ID", "")),
                    "permittee": clean_ws(r.get("Permittee", "")), "facility": clean_ws(r.get("Facility Name", "")),
                    "start_up": clean_ws(r.get("Proposed Start-Up Date", "")), "notice_date": iso_date(r.get("DAQ Public Notice Date", "")),
                    "comment_ends": iso_date(r.get("Last Day to Comment", "")), "at_the_fence": clean_ws(r.get("AtF", ""))})
    return out


def sheet_link(html):
    """The CSV address of the published sheet linked from the NSR page, or ''."""
    m = re.search(r"https://docs\.google\.com/spreadsheets/d/e/([\w-]+)/pubhtml", html or "")
    return f"https://docs.google.com/spreadsheets/d/e/{m.group(1)}/pub?output=csv" if m else ""


def parse_titlev(html):
    """Rows of the Title V table: [{company, facility, facility_id, docs: [{name, url, section}]}]."""
    out = []
    heads = ["company", "facility", "id", "draft", "comment", "final", "modification"]
    for tr in soup(html).find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 7:
            continue
        docs = []
        for td, col in zip(tds, heads):
            for a in td.find_all("a", href=True):
                if "/Documents/" in a["href"] or a["href"].lower().endswith(".pdf"):
                    docs.append({"name": clean_ws(a.get_text(" ")) or clean_ws(a.get("title", "")),
                                 "url": urljoin(APPS + "/", a["href"].replace(" ", "%20")), "section": col})
        out.append({"company": clean_ws(tds[0].get_text(" ")), "facility": clean_ws(tds[1].get_text(" ")),
                    "facility_id": clean_ws(tds[2].get_text(" ")), "docs": docs})
    return out


def parse_ess(html):
    """Rows of an ESS applications table: [{applicant, type, seq, permit_id, url, submitted, facility, status, closed}]."""
    out = []
    for tr in soup(html).find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 8:
            continue
        a = tds[3].find("a", href=True)
        c = [clean_ws(t.get_text(" ")) for t in tds]
        out.append({"applicant": c[0], "type": c[1], "seq": c[2], "permit_id": c[3], "url": urljoin(ESS, a["href"]) if a else "",
                    "submitted": iso_date(c[4]), "facility": c[5], "status": c[6], "closed": iso_date(c[7])})
    return out


def parse_notices(data):
    """Messages of the DEP Public Notice mailing list archive (api.cfc searchArchive):
    [{id, date, subject, type, county, company}]. A subject reads 'DEP Public Notice - <type> - <County> County - <Company>'."""
    out = []
    for m in (data or {}).get("MESSAGES") or []:
        subj = clean_ws(m.get("SUBJECT"))
        parts = [x.strip() for x in subj.split(" - ")]
        county = next((re.sub(r"\s+County$", "", x) for x in parts if x.endswith(" County")), "")
        company = parts[-1] if len(parts) >= 3 else ""
        kind = " - ".join(x for x in parts[1:-1] if not x.endswith(" County"))
        d = re.search(r"([A-Z][a-z]+), (\d{1,2}) (\d{4})", m.get("DATESENT") or "")
        date = iso_date(f"{d.group(1)[:3]} {d.group(2)}, {d.group(3)}") if d else ""
        out.append({"id": m.get("ID"), "date": date, "subject": subj, "type": kind, "county": county, "company": company})
    return out


def parse_dir(html, base):
    """A plain file listing (nginx autoindex): [{name, url, is_dir}]."""
    out = []
    for m in re.finditer(r'<a href="([^"?]+)">', html or ""):
        href = m.group(1)
        if href.startswith("../") or href.startswith("/"):
            continue
        from urllib.parse import unquote
        out.append({"name": unquote(href).rstrip("/"), "url": urljoin(base, href), "is_dir": href.endswith("/")})
    return out


# ---- ECHO rows ---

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


# ----------------------------------------------------------------- plants ---

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "generating",
           "county", "solar", "west", "virginia", "plant", "mountain", "ohio", "valley"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|energy facility|energy center|energy project|energy park|plant|power facility)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((wv|west virginia)\)", "", n, flags=re.I)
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
    df = df[df["State/Province"] == "West Virginia"]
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

# ------------------------------------------------------------------- net ---

class Net:
    """Reads pages through fetch.py's ladder, ECHO JSON and the ESS form through requests, and PDFs by download."""

    def __init__(self, offline=False):
        self.offline = offline
        self.ess_session = None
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

    def text(self, url, timeout=120):
        """A plain text or CSV body (the published sheet), or None."""
        if self.offline:
            return None
        self.calls += 1
        for i in range(2):
            try:
                r = requests.get(url, timeout=timeout, headers={"User-Agent": CHROME_UA})
                if r.status_code == 200 and r.text.strip():
                    return r.text
            except requests.RequestException as e:
                log(f"{url}: {str(e)[:80]}")
            time.sleep(2)
        report_failure(url, "000", "text list did not load")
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

    def notices(self, query, since, count=500):
        """Every message of the DEP Public Notice archive that matches `query` since a date, paged; None when it fails."""
        if self.offline:
            return None
        out, offset, total = [], 0, None
        while total is None or offset < total:
            data = self.json_get(NOTICE_API, {"method": "searchArchive", "query": query, "listID": 1, "startDate": since,
                                              "endDate": (dt.date.today() + dt.timedelta(days=1)).isoformat(), "sort": "DESC",
                                              "offset": offset, "count": count})
            if not data:
                return out or None
            out += data.get("MESSAGES") or []
            total = int(data.get("TOTAL") or 0)
            offset = int(data.get("NEXTOFFSET") or (offset + count))
            if offset > 5000:
                break
        return {"MESSAGES": out, "TOTAL": total}

    def ess(self, term):
        """ESS applications whose applicant name contains `term`, air office only, or None when the form fails.
        The form is public: a GET of publicLogin.cfm sets the session cookie, a POST to ApQuery.cfm answers the table."""
        if self.offline:
            return None
        try:
            if self.ess_session is None:
                self.ess_session = requests.Session()
                self.ess_session.headers["User-Agent"] = CHROME_UA
                self.ess_session.get(ESS + "publicLogin.cfm", timeout=60)
            self.calls += 1
            r = self.ess_session.post(ESS + "ApQuery.cfm", timeout=120, headers={"Referer": ESS + "publicLogin.cfm"}, data={
                "selectOffice": "OAQ ", "selectAppStatus": "ALL", "app_searchcriteria": term, "StartOrContains": "containing",
                "appbtn": "Go", "permit_searchcriteria": "", "countyDD": "Barbour", "option": "Applicant"})
            return r.text if r.status_code == 200 else None
        except requests.RequestException as e:
            log(f"ESS {term}: {str(e)[:80]}")
            report_failure(ESS + "ApQuery.cfm", "000", f"ESS applicant search {term} failed")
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


# ------------------------------------------------------------ documents ---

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



# -------------------------------------------------------------- collectors ---

def collect_nsr(net, facs, since):
    """The NSR page's blocks and DEP's published list of active applications."""
    n = 0
    html = net.page(NSR_PAGE)
    for e in parse_nsr_page(html or ""):
        fid = e["facility_id"]
        f = new_fac("dep-" + (fid or slug(e["name"])), e["name"], "DAQ NSR applications page", company=e["company"],
                    county=county_of(fid), codes=[f"facility {fid}"] if fid else [],
                    permits=[{"number": e["permit_no"], "type": e["type"], "status": "in review",
                              "step": f"comment ends {e['comment_ends']}" if e["comment_ends"] else "no comment date shown"}],
                    links=[{"kind": "DAQ NSR applications page", "url": NSR_PAGE}],
                    docs=[{**d, "number": e["permit_no"]} for d in e["docs"]])
        fold(facs, f)
        n += 1
    csv_url = sheet_link(html or "") or NSR_SHEET
    for r in parse_sheet(net.text(csv_url) or ""):
        if r["received"] and r["received"] < since:
            continue
        step = "; ".join(x for x in (f"received {r['received']}" if r["received"] else "", f"public notice {r['notice_date']}" if r["notice_date"] else "",
                                     f"comment ends {r['comment_ends']}" if r["comment_ends"] else "") if x)
        fid = r["facility_id"]
        f = new_fac("dep-" + (fid or slug(r["facility"])), r["facility"], "DAQ list of active applications", company=r["permittee"],
                    county=county_of(fid), codes=[f"facility {fid}"] if fid else [], hint=f"proposed start-up {r['start_up']}" if r["start_up"] else "",
                    applications=[{"number": r["permit_no"], "type": r["type"], "status": "active application", "step": step}],
                    links=[{"kind": "DAQ list of active applications (published sheet)", "url": csv_url}])
        fold(facs, f)
        n += 1
    return n


def collect_nsr_dirs(net, facs):
    """The document folders under NSRPermits/<facility id>/ (Draft, Final) for every facility DEP lists there."""
    n = 0
    for d in parse_dir(net.page(NSR_DIR) or "", NSR_DIR):
        if not d["is_dir"]:
            continue
        key = "dep-" + d["name"]
        docs = []
        for sub in parse_dir(net.page(d["url"]) or "", d["url"]):
            files = parse_dir(net.page(sub["url"]) or "", sub["url"]) if sub["is_dir"] else [sub]
            docs += [{"name": x["name"], "url": x["url"], "number": ""} for x in files if not x["is_dir"] and re.search(r"\.(pdf|docx?|xlsx?)$", x["name"], re.I)]
        if key not in facs:
            fold(facs, new_fac(key, d["name"], "DAQ NSR document folders", county=county_of(d["name"]), codes=[f"facility {d['name']}"]))
        fold(facs, new_fac(key, facs[key]["name"], "DAQ NSR document folders", docs=docs,
                           links=[{"kind": "DAQ NSR document folder", "url": d["url"]}]))
        n += len(docs)
    return n


def collect_titlev(net, facs):
    n = 0
    for r in parse_titlev(net.page(TV_PAGE) or ""):
        fid = r["facility_id"]
        if not fid:
            continue
        fold(facs, new_fac("dep-" + fid, r["facility"] or r["company"], "DAQ Title V permits page", company=r["company"], county=county_of(fid),
                           codes=[f"facility {fid}", "Title V"],
                           permits=[{"number": fid, "type": "Title V operating permit", "status": "listed", "step": f"{len(r['docs'])} documents"}],
                           links=[{"kind": "DAQ Title V permits page", "url": TV_PAGE}],
                           docs=[{"name": f"{d['section']}: {d['name']}", "url": d["url"], "number": fid} for d in r["docs"]]))
        n += 1
    return n


def ess_terms(plants):
    terms = []
    for names in LEADS.values():
        terms += [x for x in names if len(x) >= 4]
    terms += [o for o in OWNERS]
    for p in plants:
        terms += [t for t in p["terms"] if len(t) >= 5]
    return sorted({t.lower() for t in terms})


def collect_ess(net, facs, plants, since, cap=60):
    """Electronically filed air applications by applicant name (general permits, emergency generator registrations)."""
    n = 0
    for term in ess_terms(plants)[:cap]:
        for r in parse_ess(net.ess(term) or ""):
            if ESS_SKIP.search(r["type"]) or (r["submitted"] and r["submitted"] < since):
                continue
            f = new_fac("ess-" + slug(r["applicant"] + "-" + r["facility"]), r["facility"] or r["applicant"], "DEP ESS public query",
                        company=r["applicant"], applications=[{"number": r["permit_id"], "type": r["type"], "status": r["status"],
                                                               "step": f"submitted {r['submitted']}" + (f", closed {r['closed']}" if r["closed"] else "")}],
                        links=[{"kind": "ESS application", "url": r["url"]}] if r["url"] else [])
            fold(facs, f)
            n += 1
    return n


def collect_notices(net, facs, since):
    """The DEP public notice archive (the mailing list that carries every air quality notice), air notices since `since`."""
    n = 0
    for r in parse_notices(net.notices("Air Quality", since)):
        if not r["company"] or r["company"].lower().startswith("dep public notice"):
            continue
        fold(facs, new_fac("notice-" + slug(r["company"]), r["company"], "DEP public notice archive", company=r["company"], county=r["county"],
                           permits=[{"number": "", "type": r["type"], "status": "notice", "step": f"notice {r['date']} (message {r['id']})"}],
                           links=[{"kind": "DEP public notice archive (search by company)", "url": NOTICE_PAGE}]))
        n += 1
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "WV", "p_sic": sic, "p_act": "Y"})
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
        L.append("    - equipment on the permit list: " + "; ".join(f["equipment"][:12]))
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
        L = [f"# {m['name']} ({pid}): West Virginia permit records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (WORK / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (WORK / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (WORK / "_unmatched.md").write_text(
        "# West Virginia facilities that look like power or data center sites but match no GEM plant or lead\n\n"
        "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a "
        "power plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only; 20 MW in the EU and UK).\n\n"
        + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (WORK / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (WORK / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    apps = [f for f in facs.values() if f["applications"]]
    (WORK / "_applications.md").write_text("# Open applications (DAQ list, ESS)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in apps if power_like(f)) + "\n", encoding="utf-8")
    (WORK / "_notices.md").write_text("# Public notices by source\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "notice" for p in f["permits"])) + "\n", encoding="utf-8")
    (WORK / "_epa.md").write_text("# EPA ECHO West Virginia SIC 4911, 4931 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched,
            "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (WORK / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches),
                                                 "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# West Virginia permit harvest, {today}\n\n{len(facs)} facilities from the DAQ NSR page and active applications list, the document folders, Title V, the public notice archive, ESS and ECHO. "
        f"{len(matches)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-wv")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    ap.add_argument("--ess-terms", type=int, default=60, help="applicant names searched in ESS (default 60)")
    args = ap.parse_args(argv)
    net = Net()
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    facs, ok = {}, True
    for label, fn in (("NSR page and active applications", lambda: collect_nsr(net, facs, args.since)),
                      ("NSR document folders", lambda: collect_nsr_dirs(net, facs)), ("Title V page", lambda: collect_titlev(net, facs)),
                      ("DEP public notice archive", lambda: collect_notices(net, facs, args.since)),
                      ("ESS applicant search", lambda: collect_ess(net, facs, plants, args.since, args.ess_terms)),
                      ("ECHO", lambda: collect_echo(net, facs))):
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    report_lines = []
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
