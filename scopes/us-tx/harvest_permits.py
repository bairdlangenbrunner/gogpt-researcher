"""
Harvest Texas air permit records before a research sweep.

Texas has one air permit authority, the Texas Commission on Environmental Quality (TCEQ). Probed 2026-12-10 (details in
scopes/us-tx/plan.md and scopes/us-tx/access_attempts.jsonl). TCEQ announced a cyber incident: www.tceq.texas.gov shows a
temporary homepage, and records.tceq.texas.gov, www2, www14 and www15 time out. So every TCEQ page read below falls back to
the newest Wayback copy, and the Central Registry open data on data.texas.gov (which stayed up) carries the load.

  1. Central Registry open data, data.texas.gov (Socrata, five regional datasets, JSON, no sign-in). One row per regulated
     entity and program ID: the RN (regulated entity number), the site name, county, city, the customer (principal) name, the
     industry code and, for program AIRNSR, the air permit or standard permit registration number, its status and the date it
     was registered; AIROP is the Title V and federal operating permit. This is the join key for the RN that every Texas plant
     needs in Notes. Read two ways: a bulk read of every new power or data center registration since --since, and a search by
     name of every GEM plant, every lead and every owner (name, customer name and legal name).
  2. The TCEQ pending permits datatable (www.tceq.texas.gov/assets/public/comm_exec/permits/permit-datatables.html): every
     application on public notice, with the applicant, place, permit numbers, reason and links to the notice, the application
     and the draft permit. Read for air permits (type "Air Quality Permit Number ..."). The Title V pending list
     (.../air/reports/applications/titlev-pending-permits.html) and the NSR pending list are read the same way.
  3. TCEQ Records Online (records.tceq.texas.gov): the document images behind a site's RN (the application, the technical
     review, the permit). Searched by RN for every matched plant and every power-like pending facility; the newest documents
     are downloaded and read. Document addresses (dID=...) are stable; the search result addresses are session links and rot, so
     only the dID addresses and their Wayback copies are written down.
  4. EPA ECHO (air_rest_services, SIC 4911, 4931 and 7374 in Texas): coordinates and a second list of facilities.

A document that answers a page instead of a PDF is detected by its first bytes, then the newest Wayback copy is tried; a
give-up goes to report_failure so access_audit.py retries it. Documents are saved under scopes/us-tx/work/permits/docs/<key>/
and read with pdftotext -layout (OCR when a scan has no text). Every save is logged with log_download.

Output in scopes/us-tx/work/permits/: <GEM location id>.md and .json (with the RNs found, ready for a Notes line),
_leads.md, _owners.md, _unmatched.md (power-like facilities with no GEM match; data_center_fleets.py reads it),
_applications.md, _rn_table.md (every plant and the RNs matched), _epa.md, index.json; and batches/us-tx/harvest/facilities.json
(build_state_brief.py --harvest and data_center_fleets.py read it) and harvest_summary.md.

    python scopes/us-tx/harvest_permits.py --batch batches/us-tx            # everything
    python scopes/us-tx/harvest_permits.py --only L100000402144 --limit 3   # one plant, 3 documents
    python scopes/us-tx/harvest_permits.py --dry-run                        # list matches, no writes
    python scopes/us-tx/harvest_permits.py --no-docs                        # lists and matches only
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
from urllib.parse import quote, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, norm_county, pick,  # noqa: E402
                         report_failure, sentences, wayback_url)

SCOPE = "us-tx"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
SOCRATA = "https://data.texas.gov/resource/{}.json"
REGISTRY = {"msah-s2rv": "Central Texas", "5eqq-7nad": "North Texas", "9iad-hrn8": "Border and Permian Basin",
            "t34q-qzi3": "Dallas and Fort Worth", "tzyg-j7q4": "Coastal and East Texas"}
TCEQ = "https://www.tceq.texas.gov"
PENDING_PAGES = [("TCEQ pending permits datatable", TCEQ + "/assets/public/comm_exec/permits/permit-datatables.html"),
                 ("TCEQ Title V pending applications", TCEQ + "/assets/public/permitting/air/reports/applications/titlev-pending-permits.html"),
                 ("TCEQ NSR pending applications", TCEQ + "/assets/public/permitting/air/reports/applications/nsr-pending-permits.html")]
RECORDS = "https://records.tceq.texas.gov/cs/idcplg"
CRPUB = "https://www15.tceq.texas.gov/crpub/index.cfm?fuseaction=regent.RNDetails&pgm_area=&ref_no={rn}"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
FROM_YEAR = 2024
POWER_NAICS = ("2211", "518210", "237130", "221330")

# Hand-checked projects the research must settle (name patterns searched in registrations and pending lists).
LEADS = {"stargate-abilene": ["Stargate", "Crusoe", "Lancium", "Abilene"], "fermi-america": ["Fermi America", "Project Matador", "Hypergrid"],
         "gw-ranch": ["GW Ranch", "Pacifico"], "project-horizon": ["Poolside", "Project Horizon"], "voltagrid": ["VoltaGrid"],
         "vantage-frontier": ["Vantage", "Frontier"], "cloudburst": ["CloudBurst"], "enchanted-rock": ["Enchanted Rock"],
         "et-genco": ["ET Genco", "Energy Transfer"], "tef-loans": ["Texas Energy Fund"], "fort-worth-power-core": ["Fort Worth Power Core"],
         "meta-el-paso": ["Meta Platforms", "El Paso Electric"], "openai-shackelford": ["Shackelford", "Vantage"]}
OWNERS = ["NRG", "Vistra", "Luminant", "Calpine", "Constellation", "Talen", "NextEra", "Entergy Texas", "CPS Energy", "City of San Antonio",
          "Austin Energy", "LCRA", "Lower Colorado River", "Brazos Electric", "Golden Spread", "Rayburn Country", "Southwestern Public Service",
          "Xcel", "AEP Texas", "Southwestern Electric Power", "El Paso Electric", "Oncor", "CenterPoint", "Tenaska", "Cogentrix", "Panda", "Invenergy",
          "ProEnergy", "LS Power", "Kinder Morgan", "Energy Transfer", "Dow Chemical", "ExxonMobil", "Chevron", "Shell", "Formosa", "Air Products",
          "Calumet", "Enchanted Rock", "Atlas Power", "Solaris Energy", "Williams Companies", "NET Power", "Garland Power", "Bryan Texas Utilities",
          "Denton Municipal", "Lubbock Power", "New Braunfels Utilities", "City of Georgetown", "Texas Municipal Power"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|\bplant\b|\bstation\b|data ?cent|hyperscal|compute|server|cloud|"
                        r"colocation|crypto|bitcoin|microgrid|peaker|campus|\bEGU\b|genco|\bGEN\b", re.I)
POWER_DROP = re.compile(r"landfill|hospital|school|university|asphalt|concrete|rock crush|gravel|sand|quarry|\bmine\b|brick|cement|mortuary|"
                        r"crematory|dry clean|printing|bakery|well pad|tank battery|gas plant|compressor station|water (company|treatment)|"
                        r"sewer|wal-?mart|walmart|h-?e-?b\b|supercenter|grocery|store\b", re.I)
GEN_EQUIP = re.compile(r"turbine|engine|generator|\bgen\b|boiler", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"natural gas[- ]fired|gas[- ]fired|diesel|emergency (generator|engine)", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW)\b", re.I | re.S)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|twenty)\s+(\([\d]+\)\s+)?"
                   r"(emergency |standby |diesel |natural gas[- ]fired |combustion )*(turbines?|engines?|generators?|gensets?|boilers?)\b", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating hours|limited to)", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|approved|amended)\b.{0,60}\b(20[12]\d)\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|\bsection \d+|parcel|"
                      r"\bFM \d+|\bCR \d+|\bHwy\b|highway", re.I)
LATLON = re.compile(r"\b(2[5-9]\.\d{3,}|3[0-6]\.\d{3,})[\s,;/°N-]{1,12}-?(9[3-9]\.\d{3,}|10[0-6]\.\d{3,})\b")
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")
READ_FIRST = re.compile(r"permit|technical|review|application|summary|evaluation|registration|standard permit|PI-1|PBR|authorization", re.I)
LOW_VALUE = re.compile(r"notice|transmittal|letter|cover|presentation|hearing|comment|response to|email|affidavit|receipt|fee", re.I)
PENDING_TYPE = re.compile(r"air quality permit|standard permit|\bAIR\b", re.I)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def newest_wayback(url):
    """The newest saved copy of an address (id_ form, original bytes), from the Wayback availability API, or '' (harvest_lib.wayback_url
    returns the oldest of five rows, which for a list page that changes weekly is years stale)."""
    try:
        j = requests.get("http://archive.org/wayback/available", params={"url": url.split("://", 1)[-1]}, timeout=60).json()
        c = (j.get("archived_snapshots") or {}).get("closest") or {}
        if c.get("available") and c.get("timestamp"):
            return f"https://web.archive.org/web/{c['timestamp']}id_/{url}"
    except (requests.RequestException, ValueError):
        pass
    return wayback_url(url)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]


def title_county(s):
    s = re.sub(r"(?i)\s*county\s*$", "", str(s or "").strip())
    if s.lower() in ("nan", "none"):
        return ""
    return norm_county(s).title()


def iso_date(s):
    s = (s or "").strip()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    if m:
        y = int(m.group(3))
        return f"{2000 + y if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    return m.group(0) if m else ""


def soup(html):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(html or "", "html.parser")
    for x in s(["script", "style"]):
        x.decompose()
    return s


# ---------------------------------------------------------------- parsers ---

PROGRAM_LABEL = {"AIRNSR": "New Source Review air permit or standard permit registration", "AIROP": "air operating permit (Title V or federal operating permit)",
                 "AIREI": "air emissions inventory account"}


def parse_registry(rows, region=""):
    """Central Registry rows as [{rn, name, company, legal, cn, county, city, address, program, number, status, since, naics, naics_name, desc}]."""
    out = []
    for r in rows or []:
        rn = r.get("ref_num_txt") or ""
        if not rn:
            continue
        since = iso_date(r.get("affil_begin_dt") or "")
        out.append({"rn": rn, "name": clean_ws(r.get("reg_ent_name")), "company": clean_ws(r.get("princ_name")),
                    "legal": clean_ws(r.get("princ_legal_name")), "cn": r.get("ref_num_txt_1") or "",
                    "county": clean_ws(r.get("re_phys_loc_addr_county")).title(), "city": clean_ws(r.get("re_phys_loc_city")).title(),
                    "address": clean_ws(r.get("re_phys_loc_addr_line_1") or r.get("re_phys_loc_desc")), "program": r.get("program_code") or "",
                    "number": clean_ws(r.get("additional_id_text")), "status": clean_ws(r.get("additional_id_status")).lower(),
                    "since": since if not since.startswith("1800") else "", "naics": r.get("indus_typ_cd") or "",
                    "naics_name": clean_ws(r.get("indus_typ_name") or r.get("indus_type_cd_name")), "desc": clean_ws(r.get("reg_ent_desc_txt")),
                    "region": region})
    return out


def parse_pending(html, source_url=""):
    """Rows of a TCEQ pending list as [{applicant, place, city, county, numbers, kind, reason, links, docs}]; the datatable has five
    columns (applicant, location, permit type and number, reason, documents), the Title V list four plus a link."""
    out = []
    s = soup(html)
    for t in s.find_all("table"):
        rows = t.select("tr")
        if not rows:
            continue
        head = [clean_ws(c.get_text(" ")).lower() for c in rows[0].find_all(["th", "td"])]
        for r in rows[1:]:
            tds = r.find_all("td")
            cells = [clean_ws(c.get_text(" ")) for c in tds]
            links = [a["href"] for a in r.find_all("a", href=True)]
            if head[0] == "applicant" and len(head) > 1 and head[1] == "location":
                if len(cells) < 4:
                    continue
                kind = cells[2]
                m = re.search(r"Permit Numbers?\s+(.+)$", kind, re.I)
                nums = [x.strip() for x in re.split(r",|\band\b", m.group(1)) if x.strip()] if m else [kind]
                place = cells[1]
                county = re.search(r"([A-Za-z .'-]+?) County", place)
                city = place.split(",")[0].strip() if "," in place else ""
                out.append({"applicant": cells[0], "place": place, "city": city.title() if city and "County" not in city else "",
                            "county": county.group(1).strip().title() if county else "", "numbers": nums, "kind": kind, "reason": cells[3],
                            "docs_text": cells[4] if len(cells) > 4 else "", "links": links, "list": "datatable"})
            elif head and head[0].startswith("applicant name"):
                if len(cells) < 4 or not cells[1] and not cells[2]:
                    continue
                out.append({"applicant": cells[0], "place": cells[1], "city": "", "county": "", "numbers": [cells[2]], "kind": "Title V air operating permit",
                            "reason": f"received {iso_date(cells[3]) or cells[3]}; {cells[4] if len(cells) > 4 else ''}".strip("; "),
                            "docs_text": cells[4] if len(cells) > 4 else "", "links": links, "list": "titlev"})
    return out


def parse_records_results(html, base=RECORDS):
    """Documents in a TCEQ Records Online result page as [{id, title, url, date}], by the dID in each file link. Falls back to links
    that carry dID=...; the table columns are read when the page has the usual headings."""
    out, seen = [], set()
    s = soup(html)
    for a in s.find_all("a", href=True):
        m = re.search(r"dID=(\d+)", a["href"])
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        row = a.find_parent("tr")
        cells = [clean_ws(c.get_text(" ")) for c in row.find_all("td")] if row else []
        date = next((iso_date(c) for c in cells if iso_date(c)), "")
        title = clean_ws(a.get_text(" ")) or (max(cells, key=len) if cells else "")
        out.append({"id": m.group(1), "title": title[:200], "date": date, "url": doc_url(m.group(1)),
                    "row": " | ".join(cells)[:300]})
    return out


def doc_url(did):
    return f"{RECORDS}?IdcService=TCEQ_EXTERNAL_SEARCH_GET_FILE&Rendition=Web&dID={did}"


def records_search_url(rn):
    q = f"dSecurityGroup <matches> `Public`<AND>(<ftx>{rn}</ftx>)"
    return (f"{RECORDS}?IdcService=TCEQ_PERFORM_SEARCH&IsExternalSearch=1&PageNumber=1&QueryText={quote(q)}&ResultCount=50"
            "&SearchEngineName=ELASTICSEARCH&SearchQueryFormat=UNIVERSAL&SortField=xBeginDate&SortOrder=Desc&listTemplateId=SearchResultsHeadline"
            "&newSearch=1&searchFormType=standard&sortSearch=1")


def parse_echo(data):
    out = []
    for f in ((data or {}).get("Results") or {}).get("Facilities") or []:
        def num(x):
            try:
                return float(x)
            except (TypeError, ValueError):
                return None
        out.append({"name": f.get("AIRName") or "", "source_id": f.get("SourceID") or "", "address": f.get("AIRStreet") or "",
                    "city": f.get("AIRCity") or "", "county": f.get("AIRCounty") or "", "lat": num(f.get("FacLat")), "lon": num(f.get("FacLong")),
                    "naics": f.get("AIRNAICSDescs") or "", "programs": f.get("AIRPrograms") or "", "status": f.get("AIRStatus") or "",
                    "registry_id": f.get("RegistryID") or ""})
    return out


# ----------------------------------------------------------------- plants ---

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "generating", "county", "solar", "texas",
           "data", "gas", "natural", "peaker", "peaking", "power plant", "valley"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating facility|energy facility|"
                    r"energy center|energy project|energy park|energy station|power generation station|data center power (plant|station)|"
                    r"power generation|generation plant|plant|station|power facility|peaker plant|peaking power plant)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((tx|texas)\)", "", n, flags=re.I)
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
    df = df[df["State/Province"] == "Texas"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                    "owner": clean_ws(str(r.get("Owner(s)", "") or "")), "county": title_county(str(r.get("Local area (taluk, county)", "") or "")).lower(),
                    "city": clean_ws(str(r.get("City", "") or "")), "statuses": sorted(set(rows["Status"].astype(str)))})
    return out


def power_like(fac):
    n = fac.get("name") or ""
    if POWER_DROP.search(n) and not re.search(r"power|electric|generat|turbine|data ?cent", n, re.I):
        return False
    codes = " ".join(fac.get("codes") or [])
    return bool(POWER_NAME.search(n) or any(c in codes for c in POWER_NAICS) or "4911" in codes or "7374" in codes
                or any(GEN_EQUIP.search(e) for e in fac.get("equipment") or []))


def match(fac, plants):
    """(plants matched, leads matched, owners matched). A name match is a lead for the researcher to confirm."""
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"])]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower(), text) for n in names)]
    mo = [o for o in OWNERS if term_in(o.lower(), text)]
    return mp, ml, mo


# ------------------------------------------------------------------- net ---

class Net:
    """Reads Socrata and ECHO JSON through requests, TCEQ pages through fetch.py's ladder then Wayback, and PDFs by download.
    `responder(kind, url, params)` replaces every call in tests."""

    def __init__(self, offline=False, responder=None):
        self.offline = offline
        self.responder = responder
        self.calls = 0
        self.failed = []

    def _fake(self, kind, url, params=None):
        self.calls += 1
        return self.responder(kind, url, params)

    def json_get(self, url, params=None, retries=3):
        if self.responder:
            return self._fake("json", url, params)
        if self.offline:
            return None
        self.calls += 1
        for i in range(retries):
            try:
                r = requests.get(url, params=params, timeout=120, headers={"User-Agent": CHROME_UA})
                if r.status_code == 200:
                    return r.json()
            except (requests.RequestException, ValueError) as e:
                log(f"{url}: {str(e)[:80]}")
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "JSON request failed")
        self.failed.append(url)
        return None

    def socrata(self, dataset, where, select=None, page=5000, cap=60000):
        rows, off = [], 0
        while off < cap:
            p = {"$where": where, "$limit": page, "$offset": off, "$order": "ref_num_txt"}
            if select:
                p["$select"] = select
            got = self.json_get(SOCRATA.format(dataset), p)
            if got is None:
                return rows or None
            rows += got
            if len(got) < page:
                break
            off += page
        return rows

    def page(self, url, wayback=True):
        """A page body: through the fetch ladder, then the newest Wayback copy (TCEQ is in an outage), or None."""
        if self.responder:
            return self._fake("page", url)
        if self.offline:
            return None
        self.calls += 1
        for i in range(2):
            try:
                p = fetch.fetch_page(url, timeout=60)
                if p.status == "200" and (p.text or "").strip() and "temporary homepage" not in p.text[:3000]:
                    return p.text
            except Exception as e:  # noqa: BLE001
                log(f"{url}: {str(e)[:80]}")
            time.sleep(2)
        if wayback:
            w = newest_wayback(url)
            if w:
                try:
                    r = requests.get(w, timeout=120, headers={"User-Agent": CHROME_UA})
                    if r.status_code == 200 and r.text.strip():
                        log(f"{url}: read the Wayback copy {w}")
                        return r.text
                except requests.RequestException:
                    pass
        report_failure(url, "000", "page did not load through the fetch ladder or Wayback")
        self.failed.append(url)
        return None

    def download(self, url, dest):
        if self.responder:
            return self._fake("download", url, str(dest)) or ""
        if dest.exists() and dest.stat().st_size > 500:
            return str(url)
        for u in (url, newest_wayback(url) or ""):
            if not u:
                continue
            try:
                fetch.download(u, dest, timeout=240)
                if dest.stat().st_size > 500 and dest.read_bytes()[:5].startswith(PDF_OK):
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
    return xlsx_text(path) if Path(path).read_bytes()[:2] == b"PK" else pdf_text(path)


def doc_facts(text):
    return {"units": [f"{a} {clean_ws(b)[:80]} {c} {d}" for a, b, c, d in UNITS.findall(text)][:12],
            "counts": sorted({clean_ws(m.group(0)) for m in COUNT.finditer(text)})[:10],
            "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
            "equipment_maker_model": pick(text, DOCKET_MAKER, 8), "megawatts": pick(text, DOCKET_SIZE, 8), "fuel": pick(text, FUEL, 4),
            "limits": pick(text, LIMIT, 6), "dates": pick(text, DATES, 6), "location": pick(text, LOCATION, 5),
            "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3]}


# --------------------------------------------------------------- building ---

def new_fac(key, name, source, **kw):
    f = {"key": key, "name": clean_ws(name), "source": source, "company": "", "county": "", "city": "", "address": "", "codes": [], "hint": "",
         "lat": None, "lon": None, "found_by": [source], "links": [], "permits": [], "applications": [], "docs": [], "equipment": [], "rn": ""}
    f.update(kw)
    return f


def fold(facs, f):
    k = f["key"]
    if k not in facs:
        for o in facs.values():
            if slug(o["name"]) == slug(f["name"]) and slug(f["name"]) and (not o.get("county") or not f.get("county") or o["county"] == f["county"]):
                k = o["key"]
                break
    if k not in facs:
        facs[k] = f
        return f
    o = facs[k]
    for field in ("company", "county", "city", "address", "hint", "lat", "lon", "rn"):
        if not o.get(field) and f.get(field):
            o[field] = f[field]
    for field in ("codes", "found_by", "links", "permits", "applications", "docs", "equipment"):
        for x in f.get(field) or []:
            if x not in o[field]:
                o[field].append(x)
    return o


# -------------------------------------------------------------- collectors ---

def search_terms(plants):
    terms = set()
    for p in plants:
        terms.update(t for t in p["terms"] if len(t) >= 5)
    for names in LEADS.values():
        terms.update(x.lower() for x in names if len(x) >= 5)
    terms.update(o.lower() for o in OWNERS if len(o) >= 5)
    return sorted(t.replace("'", "''").upper() for t in terms)


def where_terms(terms):
    ors = []
    for t in terms:
        for col in ("reg_ent_name", "princ_name", "princ_legal_name"):
            ors.append(f"upper({col}) like '%{t}%'")
    return "(" + " OR ".join(ors) + ")"


def registry_fac(r):
    f = new_fac("rn-" + r["rn"], r["name"], f"TCEQ Central Registry ({r['region']})", company=r["company"], county=r["county"], city=r["city"],
                address=r["address"], rn=r["rn"], codes=[r["rn"], r["cn"]] + ([f"NAICS {r['naics']}"] if r["naics"] else []),
                hint=" ".join(x for x in (r["desc"], r["naics_name"], r["legal"]) if x))
    f["links"] = [{"kind": "TCEQ Central Registry entry (RN)", "url": CRPUB.format(rn=r["rn"])},
                  {"kind": "TCEQ Records Online search for the RN", "url": records_search_url(r["rn"])}]
    if r["number"] and r["program"] in PROGRAM_LABEL:
        f["permits"].append({"number": r["number"], "type": PROGRAM_LABEL[r["program"]], "status": r["status"] or "listed",
                             "step": f"customer affiliated with the site since {r['since']}" if r["since"] else "affiliation date not shown"})
    return f


def collect_registry(net, facs, plants, since, term_batch=15):
    """Bulk read of power and data center air registrations since a date, then a name search for every plant, lead and owner."""
    n = 0
    naics = " OR ".join(f"indus_typ_cd like '{c}%'" for c in POWER_NAICS)
    bulk = (f"program_code in ('AIRNSR','AIROP') AND affil_begin_dt >= '{since}T00:00:00' AND (({naics}) OR upper(reg_ent_name) like '%EGU%' OR "
            "upper(reg_ent_name) like '%DATA CENTER%' OR upper(reg_ent_name) like '%POWER%' OR upper(reg_ent_name) like '%GENERAT%')")
    terms = search_terms(plants)
    for ds, region in REGISTRY.items():
        rows = net.socrata(ds, bulk) or []
        for r in parse_registry(rows, region):
            fold(facs, registry_fac(r))
            n += 1
        for i in range(0, len(terms), term_batch):
            where = "program_code in ('AIRNSR','AIROP') AND " + where_terms(terms[i:i + term_batch])
            for r in parse_registry(net.socrata(ds, where) or [], region):
                fold(facs, registry_fac(r))
                n += 1
    return n


def collect_pending(net, facs):
    n = 0
    for label, url in PENDING_PAGES:
        html = net.page(url)
        if not html:
            continue
        for e in parse_pending(html, url):
            if not PENDING_TYPE.search(e["kind"]) and e["list"] != "titlev":
                continue
            links = [{"kind": label, "url": url}]
            docs = [{"name": f"{e['reason']} {l.rsplit('=', 1)[-1][:20]}", "url": l, "date": "", "number": ""} for l in e["links"]
                    if re.search(r"records\.tceq|\.pdf|CHK_ITEM_ID", l, re.I)][:4]
            fold(facs, new_fac("pend-" + slug(e["applicant"] + "-" + e["place"]), e["applicant"], label, company=e["applicant"], county=e["county"],
                               city=e["city"], hint=e["place"], applications=[{"number": ", ".join(e["numbers"]), "type": e["kind"], "status": "pending",
                                                                                "step": e["reason"]}], links=links, docs=docs))
            n += 1
    return n


def collect_records(net, facs, keys, per_fac=8):
    """Records Online document lists by RN for the given facilities (a down site gives none; the give-up is logged)."""
    n = 0
    for k in keys:
        f = facs[k]
        if not f["rn"]:
            continue
        html = net.page(records_search_url(f["rn"]), wayback=False)
        if not html:
            continue
        for d in parse_records_results(html)[:per_fac]:
            fold(facs, new_fac(k, f["name"], "TCEQ Records Online", docs=[{"name": d["title"], "url": d["url"], "date": d["date"], "number": d["id"]}]))
            n += 1
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "TX", "p_sic": sic, "p_act": "Y"})
        qid = (((j or {}).get("Results") or {}).get("QueryID"))
        if not qid:
            continue
        page = net.json_get(ECHO + ".get_qid", {"output": "JSON", "qid": qid, "pageno": 1, "pagesize": 1000, "qcolumns": ECHO_COLS})
        for e in parse_echo(page):
            fold(facs, new_fac("echo-" + e["source_id"], e["name"], "EPA ECHO", county=e["county"].title(), city=e["city"].title(), address=e["address"],
                               codes=[f"SIC {sic}", e["naics"]], hint=e["programs"], lat=e["lat"], lon=e["lon"],
                               links=[{"kind": "ECHO facility", "url": f"https://echo.epa.gov/detailed-facility-report?fid={e['registry_id']}"}]))
            n += 1
    return n


def read_documents(net, facs, keys, cap):
    for k in keys:
        f = facs[k]
        docs = sorted(f["docs"], key=lambda d: (bool(LOW_VALUE.search(d["name"])), not READ_FIRST.search(d["name"]), d.get("date", "")))[:cap]
        for d in docs:
            if "records.tceq" not in d["url"] and not d["url"].lower().endswith(".pdf"):
                continue
            dest = DOCS / slug(k) / (slug(d.get("number") or "doc") + "_" + slug(d["name"]) + ".pdf")
            dest.parent.mkdir(parents=True, exist_ok=True)
            got = net.download(d["url"], dest)
            d["saved"] = str(dest.relative_to(REPO)) if got and dest.exists() else ""
            if got and dest.exists():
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
    keep = ("key", "name", "source", "company", "county", "city", "address", "codes", "hint", "lat", "lon", "found_by", "links", "permits",
            "applications", "docs", "equipment", "rn")
    return {k: f.get(k) for k in keep}


def fac_md(f, how=""):
    L = [f"- {f['name']} ({', '.join(x for x in (f['city'], f['county']) if x) or 'place not shown'}; {f['source']})"]
    if how:
        L.append(f"    - match: {how}")
    if f.get("rn"):
        L.append(f"    - TCEQ regulated entity number: {f['rn']}")
    if f["company"]:
        L.append(f"    - company: {f['company']}")
    for p in f["permits"]:
        L.append(f"    - permit: {p['number']} {p['type']} {p['status']} {p['step']}".rstrip())
    for a in f["applications"]:
        L.append(f"    - application: {a['number']} {a['type']}, {a['status']}, {a['step']}")
    for l in f["links"][:3]:
        L.append(f"    - {l['kind']}: {l['url']}")
    for d in f["docs"]:
        L.append(f"    - document {d['name']}: {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else "") + (f" ({d['state']})" if d.get("state") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    return L


def how_match(f, p):
    same = p["county"] and f.get("county") and norm_county(f["county"]) == p["county"]
    return "matched by name and county, check it is this plant" if same else "matched by name only (county differs or is blank), check it is this plant"


def write_outputs(facs, plants, batch_dir, today, calls, ok, work=None):
    work = work or WORK
    work.mkdir(parents=True, exist_ok=True)
    matches, leads, owners, unmatched, matched = {}, {k: [] for k in LEADS}, {}, [], []
    for f in facs.values():
        mp, ml, mo = match(f, plants)
        for p in mp:
            matches.setdefault(p["id"], {"name": p["name"], "facilities": []})["facilities"].append({"key": f["key"], "name": f["name"], "how": how_match(f, p)})
        for k in ml:
            leads[k].append(f["key"])
        for o in mo:
            owners.setdefault(o, []).append(f["key"])
        if mp or ml:
            matched.append(slim(f))
        elif power_like(f):
            unmatched.append(slim(f))
    for pid, m in matches.items():
        rns = sorted({facs[x["key"]]["rn"] for x in m["facilities"] if facs[x["key"]]["rn"]})
        L = [f"# {m['name']} ({pid}): Texas permit records", ""]
        if rns:
            L += [f"RNs found by name (confirm each is this plant before it goes in Notes): {', '.join(rns)}", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (work / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (work / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "rns": rns, "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    (work / "_rn_table.md").write_text(
        "# Texas plants and the RNs the harvest matched by name\n\nEvery Texas plant needs its RN in Notes. A blank row means the Central Registry "
        "search found no regulated entity by name; search the Central Registry by county and owner.\n\n" + "\n".join(
            f"- {p['name']} ({p['id']}, {p['county'] or 'county blank'}): " + (", ".join(sorted({facs[x['key']]['rn'] for x in matches.get(p['id'], {}).get('facilities', []) if facs[x['key']]['rn']})) or "no RN matched")
            for p in plants) + "\n", encoding="utf-8")
    (work / "_unmatched.md").write_text(
        "# Texas facilities that look like power or data center sites but match no GEM plant or lead\n\nEach may be a plant outside this batch, a plant GEM lacks, "
        "a backup generator fleet at a data center or another site, or not a power plant at all. Check engines or turbines of 50 MW or more in total (electrical "
        "generating capacity only; 20 MW in the EU and UK).\n\n" + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (work / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (work / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    (work / "_applications.md").write_text("# Pending air permit applications (TCEQ lists)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["applications"] and (power_like(f) or match(f, plants)[0] or match(f, plants)[1])) + "\n", encoding="utf-8")
    (work / "_epa.md").write_text("# EPA ECHO Texas SIC 4911, 4931 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO" and power_like(f)) + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched, "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (work / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches), "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# Texas permit harvest, {today}\n\n{len(facs)} facilities from the Central Registry open data, TCEQ pending lists, Records Online and ECHO. "
        f"{len(matches)} of {len(plants)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed (TCEQ was in a cyber incident outage on 2026-12-10); run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def run(net, plants, args, work, batch_dir, today):
    facs, ok = {}, True
    steps = (("Central Registry open data", lambda: collect_registry(net, facs, plants, args.since)),
             ("TCEQ pending lists", lambda: collect_pending(net, facs)), ("ECHO", lambda: collect_echo(net, facs)))
    for label, fn in steps:
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    if net.failed:
        ok = False
    keys = [k for k, f in facs.items() if f["rn"] and (match(f, plants)[0] or match(f, plants)[1])]
    if not args.no_docs and not args.dry_run:
        log(f"Records Online: {collect_records(net, facs, keys)} documents listed")
        read_documents(net, facs, [k for k in keys if facs[k]["docs"]], args.limit or 3)
    if args.dry_run:
        for f in facs.values():
            mp, ml, mo = match(f, plants)
            print(f"{f['source'][:22]:22} {f['name'][:50]:50} {f['rn']} {[p['name'] for p in mp][:2]} {ml}")
        return None
    return write_outputs(facs, plants, batch_dir, today, net.calls, ok, work)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-tx")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    args = ap.parse_args(argv)
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = run(Net(), plants, args, WORK, out, dt.date.today().isoformat())
    if data:
        print(f"wrote {out}/facilities.json: {len(data['matched']) + len(data['unmatched'])} facilities kept, {len(data['matches'])} plants matched, {len(data['unmatched'])} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
