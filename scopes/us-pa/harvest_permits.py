"""
Harvest Pennsylvania air permit records before a research sweep.

Pennsylvania has three air permit authorities, and each posts its records where no sign-in is needed (probed 2026-12-10,
notes in scopes/us-pa/plan.md):

  1. The Department of Environmental Protection (DEP) Bureau of Air Quality covers 64 counties. Every plan approval
     (construction permit) and operating permit that goes to public notice is printed in the Pennsylvania Bulletin, DEP's
     "Applications, actions and special notices" notice, under "AIR QUALITY". The entry gives the permit number, company,
     address, municipality, county, the date the application was received, and what the Department intends to approve
     (units, sizes, fuels, limits). The harvester reads every issue since --since. Issues without an air section are normal:
     DEP spreads its notices over the weeks.
  2. DEP eFACTS (www.ahs.dep.pa.gov/eFACTSWeb) is the permit record system. The facility search takes a name; a facility
     page lists every authorization (plan approval, operating permit, general permit) with its status, permit number and
     date received. The site's certificate chain is incomplete, so requests skip certificate checks for that host only
     (public data, read only). The authorization search by permit number gives the type and decision dates.
  3. Allegheny County Health Department runs its own air program for Allegheny County. Its Public Comment Notices page
     links the newest notice PDF (intent to issue permits, applications received, permits issued). Philadelphia Air
     Management Services runs the program for Philadelphia and posts its permit notices and draft permits as PDFs on one
     phila.gov page.

Two more are read for cross-checks: EPA ECHO (air_rest_services, SIC 4911, 4931 and 7374 in Pennsylvania) for coordinates and a
second facility list, and nothing else. DEP's regional office document pages hold only the files a notice names, so documents
are read from the notice text and from the Allegheny and Philadelphia PDFs.

Output in scopes/us-pa/work/permits/: <GEM location id>.md and .json, _leads.md, _owners.md, _unmatched.md (power-like facilities
with no GEM match; data_center_fleets.py reads it), _notices.md, _applications.md, _epa.md, index.json.
batches/us-pa/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and harvest_summary.md.

    python scopes/us-pa/harvest_permits.py --batch batches/us-pa              # everything
    python scopes/us-pa/harvest_permits.py --only L100000104145 --no-docs      # one plant
    python scopes/us-pa/harvest_permits.py --dry-run                           # list reads and matches, no writes
    python scopes/us-pa/harvest_permits.py --since 2025-06-01 --no-efacts      # Bulletin, county programs and ECHO only
"""
import argparse
import datetime as dt
import json
import re
import urllib.parse
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, urljoin

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)   # eFACTS only; see the docstring
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, norm_county, pick,  # noqa: E402
                         report_failure, sentences, wayback_url)

SCOPE = "us-pa"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
BULLETIN = "https://www.pacodeandbulletin.gov"
BULLETIN_DATA = BULLETIN + "/secure/pabulletin/data/"
EFACTS = "https://www.ahs.dep.pa.gov/eFACTSWeb/"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
ACHD_NOTICES = "https://www.alleghenycounty.us/Services/Health-Department/Legal/Public-Comment-Notices"
ACHD_ROOT = "https://www.alleghenycounty.us"
AMS_NOTICES = "https://www.phila.gov/departments/air-pollution-control-board/air-management-notices/"
FROM_YEAR = 2025

LEADS = {"homer-city": ["Homer City", "Homer City Redevelopment", "Homer City Generation"],
         "shippingport": ["Shippingport", "Bruce Mansfield", "Frontier Group", "Shippingport Power Station"],
         "amazon-susquehanna": ["Amazon Data Services", "Susquehanna", "Talen Energy", "Salem Township", "Falls Township"],
         "five-9s": ["Five 9s Digital", "Aliquippa Data Center", "Midland Data Center"],
         "keystone-connect": ["TECfusions", "Keystone Connect", "Upper Burrell"],
         "hummingbird": ["Hummingbird", "International Electric Power"], "fort-cherry": ["Fort Cherry", "Liberty Energy"],
         "boson": ["Project Boson", "Essential Energy"], "dickson-city": ["Dickson City", "Kriger Construction"],
         "gouldsboro": ["Gouldsboro", "1778 Rich Pike"], "lancaster-dc": ["Greenfield Road Owner", "Lancaster Data Center"],
         "zediker": ["Zediker", "CNX Resources", "Jones Lang"], "south-mon": ["South Mon", "Project South Mon"],
         "springdale": ["Springdale Data Center", "Springdale Energy", "Allegheny Energy Supply"],
         "wyalusing": ["Wyalusing", "KDI Wyalusing"], "montour": ["Montour LLC", "Montour Steam"],
         "brunner-island": ["Brunner Island"], "hickory-run": ["Hickory Run"], "lackawanna-energy": ["Lackawanna Energy Center", "Invenergy"],
         "ironwood": ["Ironwood"], "armstrong": ["Armstrong Power", "Keystone Conemaugh", "Conemaugh"]}
OWNERS = ["Talen", "PPL Electric", "PPL Generation", "Constellation", "Vistra", "Calpine", "LS Power", "Homer City Redevelopment",
          "Kiewit", "EdgeCore", "Amazon Data Services", "CNX", "EQT", "Duquesne Light", "PECO", "FirstEnergy", "Invenergy", "Tenaska",
          "Liberty Energy", "Five 9s", "TECfusions", "Lotus Infrastructure", "NRG", "Ares", "Blackstone", "Hamilton Liberty",
          "Hamilton Patriot", "Shell Chemical Appalachia", "Procter & Gamble", "UGI", "Eddystone", "CPV", "Panda"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|\bplant\b|\bstation\b|data ?cent|hyperscal|compute|"
                        r"server|cloud|colocation|crypto|bitcoin|microgrid|peaker|campus|\bAEP\b", re.I)
POWER_DROP = re.compile(r"landfill|hospital|school|university|asphalt|concrete|rock|gravel|sand|quarry|mine\b|mining|brick|cement|"
                        r"mortuary|crematory|dry clean|printing|bakery|well pad|wellpad|tank battery|water (company|treatment)|"
                        r"sewer|demolition|renovation|church|funeral|veterinar|nursing|senior|college", re.I)
EQUIP = re.compile(r"turbine|engine|generator|\bgen\b|boiler|duct burner|hrsg|combined cycle|simple cycle|rice\b", re.I)
GEN_EQUIP = re.compile(r"turbine|engine|generator|\bGEN\b|boiler", re.I)
NOTICE_POWER = re.compile(r"data ?cent|combustion turbine|combined[- ]cycle|simple[- ]cycle|cogenerat|electric(al)? (generat|power)|"
                          r"power (plant|station|generation|project)|generating (station|facility|unit)|\bEGU\b|"
                          r"emergency (generator|engine)s?|engines? (generating|for electric)|megawatt|\bMW\b|microgrid|peaking", re.I)
SKIP_EQUIP = re.compile(r"batch plant|crusher|screen|concrete|asphalt|storage tank|paint|degreas|wood|fuel dispens|gasoline|conveyor|"
                        r"stockpile|haul|cooling tower|wash", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"natural gas[- ]fired|gas[- ]fired|diesel|emergency (generator|engine)", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW)\b", re.I | re.S)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|twenty)\s+"
                   r"(\([\d]+\)\s+)?(emergency |standby |diesel |natural gas[- ]fired |combustion )*"
                   r"(turbines?|engines?|generators?|gensets?|boilers?)\b", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating hours|limited to)", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|approved|amended)\b"
                   r".{0,60}\b(20[12]\d)\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|parcel", re.I)
LATLON = re.compile(r"\b(39|4[0-2])\D{1,3}(\d{1,2})`?\D{1,3}(\d{1,2})\D{0,3}\s*N\W{1,6}(7[4-9]|80)\D{1,3}(\d{1,2})`?\D{1,3}(\d{1,2})")
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")
PERMIT_ID = re.compile(r"^(?:PA-)?(\d{2})-?(\d{3,5})([A-Z]?)\b")
# DEP county numbers: the first two digits of a permit number
COUNTY_BY_CODE = {f"{i + 1:02d}": n for i, n in enumerate([
    "Adams", "Allegheny", "Armstrong", "Beaver", "Bedford", "Berks", "Blair", "Bradford", "Bucks", "Butler", "Cambria", "Cameron",
    "Carbon", "Centre", "Chester", "Clarion", "Clearfield", "Clinton", "Columbia", "Crawford", "Cumberland", "Dauphin", "Delaware",
    "Elk", "Erie", "Fayette", "Forest", "Franklin", "Fulton", "Greene", "Huntingdon", "Indiana", "Jefferson", "Juniata", "Lackawanna",
    "Lancaster", "Lawrence", "Lebanon", "Lehigh", "Luzerne", "Lycoming", "McKean", "Mercer", "Mifflin", "Monroe", "Montgomery",
    "Montour", "Northampton", "Northumberland", "Perry", "Philadelphia", "Pike", "Potter", "Schuylkill", "Snyder", "Somerset",
    "Sullivan", "Susquehanna", "Tioga", "Union", "Venango", "Warren", "Washington", "Wayne", "Westmoreland", "Wyoming", "York"])}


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


def county_of(permit_id):
    """The county a DEP permit number starts in (32-00055 is Indiana County), or ''."""
    m = PERMIT_ID.match(permit_id or "")
    return COUNTY_BY_CODE.get(m.group(1), "") if m else ""


def facility_base(permit_id):
    """'PA-63-00147A' -> '63-00147' (the facility number a plan approval letter hangs on), or ''."""
    m = re.match(r"^(?:PA-)?(\d{2})-?(\d{3,5})[A-Z]?$", (permit_id or "").strip())   # a whole permit number; 80-0833693-1 (an EIN) is not one
    return f"{m.group(1)}-{m.group(2).zfill(5)}" if m else ""


# ---------------------------------------------------- Pennsylvania Bulletin ---

def parse_bulletin_index(html):
    """(issue date, [(document file, title)] of the Department of Environmental Protection section) from a Bulletin issue contents page."""
    m = re.search(r"Number \d+<br>\s*([A-Z][a-z]+day, [A-Z][a-z]+ \d{1,2}, \d{4})", html or "")
    date = iso_date(re.sub(r"^[A-Za-z]+day, ", "", m.group(1))) if m else ""
    docs = []
    for head, block in re.findall(r"<h3>(.*?)</h3>\s*((?:<p><a href=\"[^\"]+\">[^<]*</a></p>\s*)+)", html or "", re.S | re.I):
        if "ENVIRONMENTAL PROTECTION" in re.sub(r"<[^>]+>", " ", head).upper():
            docs += [(h, clean_ws(t)) for h, t in re.findall(r"href=\"([^\"]+)\">([^<]*)</a>", block, re.I)]
    return date, docs


def parse_bulletin_air(html, doc_url="", issue_date=""):
    """Air quality entries of a DEP 'Applications, actions and special notices' document:
    [{permit, company, address, municipality, county, region, section, received, text, url, issue_date}].
    An entry is a paragraph that starts with a bold permit number and company ('41-00041B: Arxada, LLC' or
    '11-00378, Inter Power Ahlcon Partners, LP')."""
    s = soup(html)
    out, region, section, in_air = [], "", "", False
    for el in s.find_all(["p", "center", "h2", "h3"]):
        txt = clean_ws(el.get_text(" "))
        up = txt.upper()
        if el.name in ("center", "h2", "h3") or (el.name == "p" and el.find("b") and not PERMIT_ID.match(el.find("b").get_text(" ").strip())
                                                  and len(txt) < 160 and txt == clean_ws(el.find("b").get_text(" "))):
            if "AIR QUALITY" in up:
                in_air = True
            elif up in ("WATER", "SAFE DRINKING WATER", "WASTE MANAGEMENT", "MINING") or re.match(r"^(WASTE|WATER|MINING|OIL AND GAS|SAFE DRINKING|COASTAL)", up):
                in_air = False
            if in_air and re.search(r"PLAN APPROVALS|OPERATING PERMITS|PLAN APPROVAL|NOTICE OF INTENT|APPLICATIONS", up):
                section = txt[:160]
            continue
        i = el.find("i")
        if i and re.search(r"Region|Regional Office|Air Quality Program", i.get_text(" ")) and not el.find("b"):
            region = clean_ws(i.get_text(" "))[:200]
            continue
        b = el.find("b")
        if not (in_air and b):
            continue
        head = clean_ws(b.get_text(" "))
        m = re.match(r"^((?:PA-)?\d{2}-?\d{3,5}[A-Z]?)\s*[:,]\s*(.+)$", head)
        if not m:
            continue
        bolds = [clean_ws(x.get_text(" ")) for x in el.find_all("b")]
        county = next((re.sub(r"\s+County$", "", x) for x in reversed(bolds) if x.endswith(" County")), "")
        after = txt[len(head):].lstrip(" ,:")
        parts = [x.strip() for x in after.split(",")]
        address = ", ".join(parts[:3]) if len(parts) >= 3 else ""
        muni = next((x for x in parts if re.search(r"(Township|Borough|City of|Twp\.?)", x)), "")
        rec = re.search(r"Application(?:s)? received[:\s]+([A-Z][a-z]+ \d{1,2}, \d{4})", txt)
        out.append({"permit": m.group(1), "company": m.group(2).strip(), "address": address, "municipality": muni, "county": county or county_of(m.group(1)),
                    "region": region, "section": section, "received": iso_date(rec.group(1)) if rec else "", "text": txt, "url": doc_url,
                    "issue_date": issue_date})
    return out


# ------------------------------------------------------------------ eFACTS ---

def parse_efacts_facilities(html):
    """Rows of an eFACTS facility search: [{name, facility_id, other_id, address, municipality, county, status, program, url}]."""
    out = []
    for tr in soup(html).find_all("tr"):
        a = tr.find("a", href=re.compile(r"searchResults_singleFacility\.aspx\?FacilityID="))
        tds = tr.find_all("td", recursive=False)
        if not a or len(tds) < 3:
            continue
        label = clean_ws(a.get_text(" "))
        m = re.match(r"^(.*?)\s*\((\d+)\)\s*(?:\(([^)]*)\))?$", label)
        spans = [clean_ws(x.get_text(" ")) for x in tds[0].find_all("span")]
        place = spans[1] if len(spans) > 1 else ""
        muni, _, county = place.rpartition(",")
        out.append({"name": m.group(1) if m else label, "facility_id": m.group(2) if m else "", "other_id": (m.group(3) or "") if m else "",
                    "address": spans[0] if spans else "", "municipality": clean_ws(muni), "county": clean_ws(county), "status": clean_ws(tds[1].get_text(" ")),
                    "program": clean_ws(tds[2].get_text(" ")),
                    "url": urljoin(EFACTS, a["href"])})
    return out


def parse_efacts_page_count(html):
    m = re.search(r"Page (\d+) of (\d+)", soup(html).get_text(" "))
    return (int(m.group(1)), int(m.group(2))) if m else (1, 1)


def parse_efacts_facility_auths(html):
    """Authorizations listed on a facility page: [{auth_id, type, status, permit_no, received, url}]."""
    out = []
    t = soup(html).find("table", id="ContentPlaceHolder2_GridView2")
    for tr in (t.find_all("tr") if t else []):
        a = tr.find("a", href=re.compile(r"singleAuth\.aspx\?AuthID="))
        if not a:
            continue
        label = clean_ws(a.get_text(" "))
        m = re.match(r"^(.*?)\s*\((\d+)\)$", label)
        spans = [clean_ws(x.get_text(" ")) for x in tr.find_all("span")]
        out.append({"auth_id": m.group(2) if m else "", "type": m.group(1) if m else label, "status": spans[0] if spans else "",
                    "permit_no": spans[1] if len(spans) > 1 else "", "received": iso_date(spans[2]) if len(spans) > 2 else "",
                    "url": urljoin(EFACTS, a["href"])})
    return out


def parse_efacts_auth_search(html):
    """Rows of an eFACTS authorization search: [{auth_id, client, type, application, received, status, decided, url}]."""
    out = []
    t = soup(html).find("table", id="ContentPlaceHolder2_GridView1")
    for tr in (t.find_all("tr") if t else []):
        a = tr.find("a", href=re.compile(r"singleAuth\.aspx\?AuthID="))
        tds = tr.find_all("td", recursive=False)
        if not a or len(tds) < 6:
            continue
        sp = [clean_ws(x.get_text(" ")) for x in tds[5].find_all("span")]
        out.append({"auth_id": clean_ws(a.get_text(" ")), "client": clean_ws(tds[1].get_text(" ")), "type": clean_ws(tds[2].get_text(" ")),
                    "application": clean_ws(tds[3].get_text(" ")), "received": iso_date(tds[4].get_text(" ")),
                    "status": sp[0] if sp else "", "decided": iso_date(sp[1]) if len(sp) > 1 else "", "url": urljoin(EFACTS, a["href"])})
    return out


# ------------------------------------------------ county and city programs ---

def parse_achd_page(html):
    """Notice PDFs linked from Allegheny County's Public Comment Notices page: [{name, url, number, date}]."""
    out = []
    for href, label in re.findall(r"<a\s[^>]*href=\"([^\"]+\.pdf)\"[^>]*>(.*?)</a>", html or "", re.S | re.I):
        url = urljoin(ACHD_ROOT, href.replace("&amp;", "&"))
        n = re.search(r"notice-(\d+)-(\d{4}-\d{2}-\d{2})", url)
        out.append({"name": clean_ws(re.sub(r"<[^>]+>", " ", label)) or url.rsplit("/", 1)[-1], "url": url,
                    "number": n.group(1) if n else "", "date": n.group(2) if n else ""})
    return out


ACHD_HEAD = re.compile(r"^\s*(INTENT TO ISSUE[A-Z/ ,-]*|APPLICATIONS RECEIVED[A-Z ,-]*|[A-Z/ ,-]*PERMITS? ISSUED[A-Z/ ,-]*|ADMINISTRATIVE AMENDMENTS[A-Z ,-]*"
                       r"|[A-Z/ ,-]*PERMITS? DENIED[A-Z ,-]*|[A-Z/ ,-]*PERMITS? (?:ISSUED|MODIFIED)[A-Z/ ,-]*)\s*$")
ACHD_START = re.compile(r"^([A-Z0-9][A-Z0-9&.,'’\-– /()#]+?)\s+\((\d{4}-[A-Za-z0-9]+)\),?\s*(.*)$")
ACHD_ROW = re.compile(r"^\s{0,2}([A-Z0-9][^ ].*?)\s{2,}([A-Z][A-Z .'-]+?)\s{2,}(IPM?|OPM?|SYN|AA)\s{2,}(.+)$")


def parse_achd_notice(text):
    """Entries of one ACHD air permit notice (text of the PDF): [{company, permit, text, section, municipality, permit_type}].
    Paragraphs read 'COMPANY – PLANT (0011-I002a), 701 Freeport Road, Pittsburgh, PA 15238 to update ...' and wrap over lines;
    the table of applications received is read row by row (company, municipality, permit type, source type)."""
    out, section, cur = [], "", None

    def close():
        nonlocal cur
        if cur:
            cur["text"] = clean_ws(cur["text"])
            out.append(cur)
        cur = None
    for line in (text or "").split("\n"):
        st = line.strip()
        if not st:
            close()
            continue
        if ACHD_HEAD.match(line) and st == st.upper() and len(st) > 12:
            close()
            section = clean_ws(st)
            continue
        if section.upper().startswith("APPLICATIONS RECEIVED"):
            m = ACHD_ROW.match(line)
            if m:
                close()
                cur = {"company": clean_ws(m.group(1)), "permit": "", "permit_type": m.group(3), "municipality": clean_ws(m.group(2)),
                       "text": m.group(4), "section": section}
            elif cur and line.startswith(" " * 10):
                cur["text"] += " " + st
            elif cur and st == st.upper():
                cur["company"] += " " + st
            continue
        m = ACHD_START.match(st)
        if m:
            close()
            cur = {"company": clean_ws(m.group(1)), "permit": m.group(2), "text": m.group(3), "section": section, "municipality": "", "permit_type": ""}
        elif cur:
            cur["text"] += " " + st
    close()
    return out


def parse_ams_page(html):
    """Documents on Philadelphia Air Management Services' notices page: [{name, url, date}] (the date is the upload stamp in the address)."""
    out, seen = [], set()
    for href, label in re.findall(r"<a\s[^>]*href=\"(https://www\.phila\.gov/media/[^\"]+)\"[^>]*>(.*?)</a>", html or "", re.S | re.I):
        if href in seen:
            continue
        seen.add(href)
        m = re.search(r"/media/(\d{4})(\d{2})(\d{2})", href)
        out.append({"name": clean_ws(re.sub(r"<[^>]+>", " ", label)), "url": href, "date": f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else ""})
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

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "generating", "county", "solar",
           "pennsylvania", "data", "campus", "township", "valley", "river", "mountain"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|energy facility|energy center|energy project|energy park|energy station|generation plant|plant|power facility|"
                    r"data center power station|power company station|energy power station)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((pa|pennsylvania)\)", "", n, flags=re.I)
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
    df = df[df["State/Province"] == "Pennsylvania"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                    "owner": clean_ws(str(r.get("Owner(s)", "") or "")), "county": norm_county(str(r.get("Local area (taluk, county)", "") or "")),
                    "city": clean_ws(str(r.get("City", "") or ""))})
    return out


def power_like(fac):
    """True when a facility could be a power plant or a fleet of generators: its name, its codes, its notice text or its equipment say so."""
    n = fac.get("name") or ""
    if POWER_DROP.search(n) and not re.search(r"power|electric|generat|turbine|data ?cent", n, re.I):
        return False
    return bool(POWER_NAME.search(n) or "4911" in " ".join(fac.get("codes") or []) or NOTICE_POWER.search(fac.get("hint") or "")
                or any(GEN_EQUIP.search(e) and not SKIP_EQUIP.search(e) for e in fac.get("equipment") or []))


def match(fac, plants):
    """(plants matched, leads matched, owners matched). A name match is a lead for the researcher to confirm."""
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"])]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower(), text) for n in names)]
    mo = [o for o in OWNERS if term_in(o.lower(), text)]
    return mp, ml, mo


# ------------------------------------------------------------------- net ---

class Net:
    """Pages through fetch.py's ladder (Allegheny County and Philadelphia sit behind a bot wall), the Bulletin and ECHO through
    requests, eFACTS through requests with certificate checks off for that one host, and PDFs by download."""

    def __init__(self, offline=False):
        self.offline = offline
        self.calls = 0
        self.session = requests.Session()
        self.session.headers["User-Agent"] = CHROME_UA
        self.ef = requests.Session()
        self.ef.headers["User-Agent"] = CHROME_UA
        self.ef.verify = False
        self.ef_state = {}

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

    def get(self, url, timeout=90, quiet=False):
        """A plain GET with requests, or None (404 is not a failure when quiet)."""
        if self.offline:
            return None
        self.calls += 1
        for i in range(3):
            try:
                r = self.session.get(url, timeout=timeout)
                if r.status_code == 200 and r.text.strip():
                    return r.text
                if r.status_code == 404 and quiet:
                    return None
            except requests.RequestException as e:
                log(f"{url}: {str(e)[:80]}")
            time.sleep(1.5)
        if not quiet:
            report_failure(url, "000", "page did not load")
        return None

    def json_get(self, url, params=None):
        if self.offline:
            return None
        self.calls += 1
        try:
            r = self.session.get(url, params=params, timeout=120)
            return r.json() if r.status_code == 200 else None
        except (requests.RequestException, ValueError):
            report_failure(url, "000", "ECHO request failed")
            return None

    # eFACTS is an ASP.NET form site; each search is a GET of the form page (hidden fields) then a POST.
    def _ef_form(self, page):
        h = self.ef.get(EFACTS + page, timeout=60).text
        d = {}
        for m in re.finditer(r"<input[^>]*type=\"hidden\"[^>]*name=\"([^\"]+)\"[^>]*value=\"([^\"]*)\"", h):
            d[m.group(1)] = m.group(2).replace("&amp;", "&")
        return d

    def efacts_search(self, page, fields):
        """HTML of the first results page of an eFACTS search form (facility: criteria_facility.aspx, authorization: criteria_auth.aspx)."""
        if self.offline:
            return None
        try:
            self.calls += 1
            d = self._ef_form(page)
            P = "ctl00$ContentPlaceHolder2$"
            if page == "criteria_auth.aspx":
                d.update({P + "ddlAuthType": "-1", P + "ddlApplType": "-1", P + "ddlCounty": "-1", P + "ddlPrograms": "-1"})
            d.update({P + k: v for k, v in fields.items()})
            d[P + "btnSearch"] = "Search"
            r = self.ef.post(EFACTS + page, data=d, timeout=120)
            self.ef_state = {"page": page, "referer": ""}
            return r.text if r.status_code == 200 else None
        except requests.RequestException as e:
            log(f"eFACTS {page}: {str(e)[:80]}")
            report_failure(EFACTS + page, "000", "eFACTS search failed")
            return None

    def efacts_page(self, html, button):
        """Follow a pager button ('NextButton', 'LastButton', 'PreviousButton') of the search whose results `html` shows."""
        if self.offline or not html:
            return None
        try:
            self.calls += 1
            d = {}
            for m in re.finditer(r"<input[^>]*type=\"hidden\"[^>]*name=\"([^\"]+)\"[^>]*value=\"([^\"]*)\"", html):
                d[m.group(1)] = m.group(2).replace("&amp;", "&")
            d["ctl00$ContentPlaceHolder2$" + button] = ""
            action = re.search(r"<form[^>]*action=\"([^\"]+)\"", html)
            url = urljoin(EFACTS, action.group(1) if action else "criteria_auth.aspx")
            # the site answers "session expired" without the Referer of the page the click came from
            r = self.ef.post(url, data=d, timeout=120, headers={"Referer": self.ef_state.get("referer") or EFACTS + self.ef_state.get("page", "criteria_auth.aspx")})
            if r.status_code == 200 and "SessionExpired" not in r.url:
                self.ef_state["referer"] = url
                return r.text
            return None
        except requests.RequestException:
            return None

    def efacts_facility(self, facility_id):
        if self.offline:
            return None
        self.calls += 1
        try:
            r = self.ef.get(EFACTS + f"searchResults_singleFacility.aspx?FacilityID={facility_id}", timeout=90)
            return r.text if r.status_code == 200 else None
        except requests.RequestException:
            report_failure(EFACTS + f"searchResults_singleFacility.aspx?FacilityID={facility_id}", "000", "eFACTS facility page failed")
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
            # a bot wall (Allegheny County, phila.gov) turns plain curl away; Chrome's TLS fingerprint gets through
            got = fetch._impersonate(u, 120, CHROME_UA, None, None)
            if got and got[3][:5] in (b"%PDF-",) and len(got[3]) > 500:
                dest.write_bytes(got[3])
                log_download(dest, u, "harvest_permits: permit document through the browser fingerprint route")
                return u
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


def doc_facts(text):
    """Sentences that state units, makers, models, sizes, fuels, hour limits, dates and place."""
    return {"units": [f"{a} {clean_ws(b)[:80]} {c} {d}" for a, b, c, d in UNITS.findall(text)][:12],
            "counts": sorted({clean_ws(m.group(0)) for m in COUNT.finditer(text)})[:10],
            "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
            "equipment_maker_model": pick(text, DOCKET_MAKER, 8),
            "megawatts": pick(text, DOCKET_SIZE, 8), "fuel": pick(text, FUEL, 4), "limits": pick(text, LIMIT, 6),
            "dates": pick(text, DATES, 6), "location": pick(text, LOCATION, 5)}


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
    for field in ("company", "county", "city", "address", "lat", "lon"):
        if not o.get(field) and f.get(field):
            o[field] = f[field]
    if f.get("hint") and f["hint"] not in o.get("hint", ""):
        o["hint"] = (o.get("hint", "") + " " + f["hint"]).strip()[:3000]
    for field in ("codes", "found_by", "links", "permits", "applications", "docs", "equipment"):
        for x in f.get(field) or []:
            if x not in o[field]:
                o[field].append(x)
    return o


# -------------------------------------------------------------- collectors ---

def bulletin_issues(since):
    """(volume, issue) pairs to read, newest year first. Volume = year - 1970; at most 53 issues a year."""
    y0 = int(since[:4])
    return [(y - 1970, i) for y in range(dt.date.today().year, y0 - 1, -1) for i in range(53, 0, -1)]


def collect_bulletin(net, facs, since, max_issues=0):
    """Every air quality plan approval and operating permit notice in the Bulletin since `since`."""
    n = issues = 0
    for vol, iss in bulletin_issues(since):
        base = f"{BULLETIN_DATA}vol{vol}/{vol}-{iss}/"
        html = net.get(base + "index.html", quiet=True)
        if not html:
            continue
        date, docs = parse_bulletin_index(html)
        if date and date < since:
            break
        issues += 1
        for href, title in docs:
            if not re.search(r"applications, actions|actions and special|plan approval|air quality", title, re.I):
                continue
            doc_url = urljoin(base, href)
            body = net.get(doc_url)
            if not body:
                continue
            for e in parse_bulletin_air(body, doc_url, date):
                fid = facility_base(e["permit"])
                f = new_fac("dep-" + (fid or slug(e["company"])), e["company"], "Pennsylvania Bulletin air quality notice", company=e["company"],
                            county=e["county"], city=e["municipality"], address=e["address"], codes=[f"facility {fid}"] if fid else [],
                            hint=e["text"][:1500],
                            permits=[{"number": e["permit"], "type": e["section"][:100] or "air quality notice", "status": "notice",
                                      "step": f"Bulletin {date}" + (f", application received {e['received']}" if e["received"] else "")}],
                            links=[{"kind": f"Pennsylvania Bulletin, Department of Environmental Protection notice {date}", "url": doc_url}])
                fold(facs, f)
                n += 1
        if max_issues and issues >= max_issues:
            break
    log(f"Bulletin: {issues} issues read")
    return n


def efacts_terms(plants):
    """Name searches for eFACTS: the shortest sensible name of each plant, plus the leads' main names."""
    terms = []
    for p in plants:
        ts = [t for t in p["terms"] if len(t) >= 5]
        if ts:
            terms.append(min(ts, key=len))
    for names in LEADS.values():
        terms += [x.lower() for x in names[:2] if len(x) >= 6]
    return sorted(set(terms))


def collect_efacts(net, facs, plants, since, cap=140, max_pages=6):
    """eFACTS facility name search for every plant and lead. The form ignores its program filter, so every page of the name's
    results (up to max_pages) is read and only rows in the Air Quality program are kept (their other id is often an EIN, not
    the permit number); each such facility page is read for its authorizations, and the air permit prefix (32-00055) comes from those."""
    n = 0
    seen_fac = set()
    for term in efacts_terms(plants)[:cap]:
        html = net.efacts_search("criteria_facility.aspx", {"txtFacilityName": term})
        pages = 0
        while html:
            for r in parse_efacts_facilities(html):
                if "Air" not in r["program"] or r["facility_id"] in seen_fac:
                    continue
                seen_fac.add(r["facility_id"])
                page = net.efacts_facility(r["facility_id"])
                auths = parse_efacts_facility_auths(page or "")
                air = [a for a in auths if re.search(r"plan approval|operating permit|AQ GP|air|major facility|minor facility", a["type"], re.I)]
                recent = [a for a in air if a["received"] >= since]
                keep = recent or air[-6:]
                base = next((facility_base(a["permit_no"]) for a in air if facility_base(a["permit_no"])), "")   # the air permit prefix, 32-00055
                f = new_fac("dep-" + (base or "efacts-" + r["facility_id"]), r["name"], "DEP eFACTS", county=r["county"], city=r["municipality"], address=r["address"],
                            codes=([f"facility {base}"] if base else []) + [f"eFACTS facility {r['facility_id']}", f"other id {r['other_id']}", r["status"]],
                            permits=[{"number": a["permit_no"], "type": a["type"], "status": a["status"], "step": f"received {a['received']}, authorization {a['auth_id']}"}
                                     for a in keep[-12:]],
                            links=[{"kind": "eFACTS facility page", "url": r["url"]}] + [{"kind": "eFACTS authorization", "url": a["url"]} for a in keep[-4:]],
                            hint=f"{r['name']} {r['municipality']} {r['county']}")
                fold(facs, f)
                n += 1
            pages += 1
            nxt = parse_efacts_page_count(html)
            if nxt[0] >= nxt[1] or pages >= max_pages:
                break
            html = net.efacts_page(html, "NextButton")
        time.sleep(0.3)
    return n


def collect_efacts_permits(net, facs, plants, since, cap=60):
    """For every Bulletin or eFACTS facility that matches a GEM plant or lead, the authorizations since `since` by permit prefix:
    the type, the application type and the decision date that the facility page does not show."""
    n = 0
    done = set()
    for f in list(facs.values()):
        if not f["source"].startswith(("Pennsylvania Bulletin", "DEP eFACTS")) or not any(match(f, plants)[:2]):
            continue
        for c in f["codes"]:
            m = re.match(r"facility (\d{2}-\d{5})$", c)
            if not m or m.group(1) in done or len(done) >= cap:
                continue
            done.add(m.group(1))
            for a in efacts_auths_for(net, m.group(1), since):
                fold(facs, new_fac(f["key"], f["name"], "DEP eFACTS",
                                   applications=[{"number": a["auth_id"], "type": f"{a['type']} ({a['application']})", "status": a["status"],
                                                  "step": f"received {a['received']}" + (f", decided {a['decided']}" if a["decided"] else "")}],
                                   links=[{"kind": "eFACTS authorization", "url": a["url"]}]))
                n += 1
    return n


def efacts_auths_for(net, permit_prefix, since, last_pages=2):
    """Authorizations of one facility by permit-number prefix ('32-00055'), newest pages first: [{auth_id, type, application, received, status, decided, url}]."""
    html = net.efacts_search("criteria_auth.aspx", {"txtPermitNumber": permit_prefix})
    if not html:
        return []
    cur, total = parse_efacts_page_count(html)
    rows = []
    if total > 1:
        html = net.efacts_page(html, "LastButton") or html
    for _ in range(last_pages):
        got = parse_efacts_auth_search(html)
        rows += got
        if not got or min((g["received"] for g in got if g["received"]), default="9999") < since:
            break
        html = net.efacts_page(html, "PreviousButton")
        if not html:
            break
    return [r for r in rows if r["received"] >= since]


PERMIT_DOCS = "https://files.dep.state.pa.us/Air/AirQuality/AQPortalFiles/Permits/PermitDocuments/"


def parse_permit_docs(html):
    """The open directory listing of issued air permit PDFs: [{name, url, permit, base, date, size}]. A name is
    <authorization id>[<permit number>]_Issued_v<n>.pdf; the permit number may carry a plan approval letter (13-00003A)."""
    out = []
    for m in re.finditer(r"(\d+/\d+/\d{4})\s+\d+:\d+ [AP]M\s+(\d+)\s*<A HREF=\"([^\"]+)\">([^<]+)</A>", html or "", re.I):
        n = re.match(r"(\d+)\[([^\]]+)\]_Issued_v(\d+)\.pdf$", m.group(4))
        if n:
            out.append({"name": m.group(4), "url": urllib.parse.urljoin(PERMIT_DOCS, urllib.parse.quote(m.group(3), safe="/%:")), "auth_id": n.group(1), "permit": n.group(2),
                        "base": facility_base(n.group(2)) or "", "version": int(n.group(3)), "date": iso_date(m.group(1)), "size": int(m.group(2))})
    return out


def collect_permit_docs(net, facs, plants, cap=4):
    """DEP's folder of issued air permit documents: add the files whose permit number belongs to a facility already found."""
    listing = parse_permit_docs(net.page(PERMIT_DOCS) or "")
    by_base = {}
    for d in listing:
        by_base.setdefault(d["base"], []).append(d)
    n = 0
    for f in facs.values():
        if not (any(match(f, plants)[:2]) or power_like(f)):
            continue
        bases = {facility_base(x.get("number", "")) for x in f["permits"] + f["applications"]} | {facility_base(c) for c in f["codes"]}
        for b in sorted(x for x in bases if x):
            for d in sorted(by_base.get(b, []), key=lambda x: (x["date"], x["version"]), reverse=True)[:cap]:
                if not any(x["url"] == d["url"] for x in f["docs"]):
                    f["docs"].append({"name": f"issued permit document {d['permit']} version {d['version']}", "url": d["url"], "number": d["permit"],
                                      "date": d["date"]})
                    n += 1
    return n


def collect_achd(net, facs, since, docs_dir):
    """Allegheny County Health Department: every notice PDF the Public Comment Notices page links, read for permit entries."""
    n = 0
    html = net.page(ACHD_NOTICES)
    for d in parse_achd_page(html or ""):
        if d["date"] and d["date"] < since:
            continue
        dest = docs_dir / "achd" / f"notice_{d['number'] or slug(d['name'])}.pdf"
        dest.parent.mkdir(parents=True, exist_ok=True)
        got = net.download(d["url"], dest)
        if not got:
            continue
        text = pdf_text(dest)
        tp = dest.with_suffix(".txt")
        tp.write_text(text, encoding="utf-8")
        log_download(tp, got, "harvest_permits: text of the Allegheny County air permit notice")
        for e in parse_achd_notice(text):
            fid = e["permit"].split("-")[0] if e["permit"] else ""
            f = new_fac("achd-" + (fid or slug(e["company"])), e["company"], "Allegheny County Health Department air notice", company=e["company"],
                        county="Allegheny", city=e["municipality"], codes=[f"ACHD installation {fid}"] if fid else [], hint=e["text"][:1500],
                        permits=[{"number": e["permit"], "type": e["section"][:100], "status": "notice", "step": f"notice {d['number']} of {d['date']}"}] if e["permit"] else [],
                        applications=[{"number": "", "type": e["permit_type"], "status": "application received", "step": f"notice {d['number']} of {d['date']}"}] if e["permit_type"] else [],
                        links=[{"kind": f"Allegheny County Health Department air notice {d['number']}", "url": d["url"]}],
                        docs=[{"name": f"notice {d['number']}", "url": d["url"], "number": e["permit"], "saved": str(dest.relative_to(REPO)),
                               "date": d["date"]}])
            fold(facs, f)
            n += 1
    return n


def collect_ams(net, facs, since, docs_dir, cap=12):
    """Philadelphia Air Management Services: permit documents on its notices page since `since` (the rest of the page is regulations and monitoring plans)."""
    n = 0
    html = net.page(AMS_NOTICES)
    keep = [d for d in parse_ams_page(html or "") if d["date"] >= since and re.search(r"permit|plan approval|title v|operating", d["name"], re.I)
            and not re.search(r"comment|transcript|presentation|registration|response|tracker", d["name"], re.I)]
    for d in keep[:cap]:
        dest = docs_dir / "ams" / (slug(d["name"]) + ".pdf")
        dest.parent.mkdir(parents=True, exist_ok=True)
        got = net.download(d["url"], dest)
        text = ""
        if got:
            text = pdf_text(dest)
            tp = dest.with_suffix(".txt")
            tp.write_text(text, encoding="utf-8")
            log_download(tp, got, "harvest_permits: text of the Philadelphia air permit document")
        name = re.sub(r"\s*[–-]\s*(Draft Permit|Public Notice|Review Memo|Street Approval|Plain Language Summary).*$", "", d["name"]).strip()
        fold(facs, new_fac("ams-" + slug(name), name, "Philadelphia Air Management Services notices page", county="Philadelphia", city="Philadelphia",
                           hint=clean_ws(text)[:1500],
                           permits=[{"number": "", "type": d["name"][:100], "status": "notice", "step": f"posted {d['date']}"}],
                           links=[{"kind": "Philadelphia Air Management Services notices page", "url": AMS_NOTICES}],
                           docs=[{"name": d["name"], "url": d["url"], "number": "", "saved": str(dest.relative_to(REPO)) if got else "", "date": d["date"]}]))
        n += 1
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "PA", "p_sic": sic, "p_act": "Y"})
        qid = (((j or {}).get("Results") or {}).get("QueryID"))
        if not qid:
            continue
        for pageno in range(1, 6):
            page = net.json_get(ECHO + ".get_qid", {"output": "JSON", "qid": qid, "pageno": pageno, "pagesize": 500, "qcolumns": ECHO_COLS})
            rows = parse_echo(page)
            for e in rows:
                fold(facs, new_fac("echo-" + e["source_id"], e["name"], "EPA ECHO", county=e["county"], city=e["city"], address=e["address"],
                                   codes=[f"SIC {sic}", e["naics"]], hint=e["programs"], lat=e["lat"], lon=e["lon"],
                                   links=[{"kind": "ECHO facility", "url": f"https://echo.epa.gov/detailed-facility-report?fid={e['registry_id']}"}]))
                n += 1
            if len(rows) < 500:
                break
    return n


def read_documents(net, facs, keys, cap):
    """Download and read the permit documents of the given facilities that are not saved yet (best first, at most `cap` each)."""
    for k in keys:
        f = facs[k]
        for d in [d for d in f["docs"] if not d.get("saved")][:cap]:
            dest = DOCS / slug(k) / (slug(d.get("number") or "doc") + "_" + slug(d["name"]) + ".pdf")
            dest.parent.mkdir(parents=True, exist_ok=True)
            got = net.download(d["url"], dest)
            d["saved"] = str(dest.relative_to(REPO)) if got else ""
            if got:
                txt = pdf_text(dest)
                if txt.strip():
                    tp = dest.with_suffix(".txt")
                    tp.write_text(txt, encoding="utf-8")
                    log_download(tp, got, "harvest_permits: text of the permit document")
                    d["facts"] = {a: b for a, b in doc_facts(txt).items() if b}


def add_notice_facts(facs):
    """The notice text itself states the units, sizes and fuels: keep the sentences as facts and the equipment lines for power_like."""
    for f in facs.values():
        if f["source"].startswith(("Pennsylvania Bulletin", "Allegheny County")) and f.get("hint"):
            facts = {a: b for a, b in doc_facts(f["hint"]).items() if b}
            if facts and not any(d.get("facts") for d in f["docs"]):
                f["docs"] = f["docs"] or []
                f["notice_facts"] = facts
            f["equipment"] = sorted(set(f["equipment"]) | {m.group(0) for m in COUNT.finditer(f["hint"]) if not re.search(r"boiler", m.group(0), re.I)})[:8]


# ---------------------------------------------------------------- output ---

def slim(f):
    keep = ("key", "name", "source", "company", "county", "city", "address", "codes", "hint", "lat", "lon", "found_by", "links",
            "permits", "applications", "docs", "equipment", "notice_facts")
    return {k: f.get(k) for k in keep if k in f}


def fac_md(f, how=""):
    L = [f"- {f['name']} ({', '.join(x for x in (f['city'], f['county']) if x) or 'place not shown'}; {f['source']})"]
    if how:
        L.append(f"    - match: {how}")
    if f["company"] and f["company"] != f["name"]:
        L.append(f"    - company: {f['company']}")
    for p in f["permits"][:12]:
        L.append(f"    - permit: {p['number']} {p['type']} {p['status']} {p['step']}".rstrip())
    for a in f["applications"][:6]:
        L.append(f"    - application: {a['number']} {a['type']}, {a['status']}, {a['step']}")
    if f["equipment"]:
        L.append("    - equipment named: " + "; ".join(f["equipment"][:12]))
    for k, v in (f.get("notice_facts") or {}).items():
        for s in v[:3]:
            L.append(f"    - notice says, {k}: {str(s)[:240]}")
    for l in f["links"][:4]:
        L.append(f"    - {l['kind']}: {l['url']}")
    for d in f["docs"][:8]:
        L.append(f"    - document {d['name']}: {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    return L


def write_outputs(facs, plants, batch_dir, today, calls, ok):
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
        elif power_like(f) and f["source"] != "EPA ECHO" or (f["source"] == "EPA ECHO" and power_like(f)):
            unmatched.append(slim(f))
    for pid, m in matches.items():
        L = [f"# {m['name']} ({pid}): Pennsylvania permit records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (WORK / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (WORK / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (WORK / "_unmatched.md").write_text(
        "# Pennsylvania facilities that look like power or data center sites but match no GEM plant or lead\n\n"
        "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a "
        "power plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only; 20 MW in the EU and UK).\n\n"
        + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (WORK / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (WORK / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    apps = [f for f in facs.values() if f["applications"] or any(p["status"] == "notice" for p in f["permits"])]
    (WORK / "_applications.md").write_text("# Open applications and notices (Bulletin, Allegheny County, Philadelphia)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in apps if power_like(f)) + "\n", encoding="utf-8")
    (WORK / "_notices.md").write_text("# Public notices by source\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "notice" for p in f["permits"])) + "\n", encoding="utf-8")
    (WORK / "_epa.md").write_text("# EPA ECHO Pennsylvania SIC 4911, 4931 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched,
            "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (WORK / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches),
                                                 "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# Pennsylvania permit harvest, {today}\n\n{len(facs)} facilities from the Pennsylvania Bulletin air notices, DEP eFACTS, Allegheny County Health Department "
        f"notices, Philadelphia Air Management Services and ECHO. {len(matches)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-pa")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--no-efacts", action="store_true")
    ap.add_argument("--max-issues", type=int, default=0, help="stop after this many Bulletin issues (testing)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    ap.add_argument("--efacts-terms", type=int, default=140, help="names searched in eFACTS (default 140)")
    args = ap.parse_args(argv)
    net = Net()
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    facs, ok = {}, True
    steps = [("Pennsylvania Bulletin air notices", lambda: collect_bulletin(net, facs, args.since, args.max_issues)),
             ("Allegheny County notices", lambda: collect_achd(net, facs, args.since, DOCS)),
             ("Philadelphia notices", lambda: collect_ams(net, facs, args.since, DOCS)),
             ("ECHO", lambda: collect_echo(net, facs))]
    late = [("DEP issued permit documents", lambda: collect_permit_docs(net, facs, plants))]
    if not args.no_efacts:
        steps.insert(1, ("eFACTS facility search", lambda: collect_efacts(net, facs, plants, args.since, args.efacts_terms)))
        steps.append(("eFACTS authorizations by permit number", lambda: collect_efacts_permits(net, facs, plants, args.since)))
    for label, fn in steps:
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    for label, fn in late:
        try:
            log(f"{label}: {fn()} documents added")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    add_notice_facts(facs)
    if not args.no_docs and not args.dry_run:
        keys = [k for k, f in facs.items() if f["docs"] and (any(match(f, plants)[:2]) or power_like(f))]
        read_documents(net, facs, keys, args.limit or 3)
    if args.dry_run:
        for f in facs.values():
            mp, ml, mo = match(f, plants)
            print(f"{f['source'][:22]:22} {f['name'][:50]:50} {[p['name'] for p in mp][:2]} {ml}")
        return 0
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = write_outputs(facs, plants, out, dt.date.today().isoformat(), net.calls, ok)
    print(f"wrote {out}/facilities.json: {len(facs)} facilities, {len(data['matches'])} plants matched, {len(data['unmatched'])} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
