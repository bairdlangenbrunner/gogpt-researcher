"""
Harvest Alabama air permits before a research sweep (scope us-al).

Alabama has three air permitting agencies, and each has its own record. What was found on 2026-12-10, no sign-in, no CAPTCHA
(the attempts are in scopes/us-al/access_attempts.jsonl):

  1. ADEM eFile (https://app.adem.alabama.gov/eFile/), the Alabama Department of Environmental Management's complete permit record for
     every state-permitted source (the whole state except Jefferson County and the city of Huntsville). It is an ASP.NET form. The script
     posts the form (hidden fields, Media Area "Air", Facility name, County, Permit Number, "File Name" contains, Category) and pages with
     the grid's Page$n postback; 25 rows a page, newest first, with a "N Documents Found" line. Each row is a Master ID (the facility), name,
     permit number (503-1001 is Barry's Title V permit, the first three digits are the county code), county, date, a document type code and
     a file name that starts with the facility, permit, date and type. The type code is in the file name, so a "File Name" search for PSDA,
     PSDD, PSDP, T5PERM, T5APP, SMOP, ENGA and the like sweeps every new permit and application statewide. The PDF is
     https://lf.adem.alabama.gov/WebLink/ElectronicFile.aspx?docid=<id>&dbid=0 (the row's Download link is a Laserfiche viewer page for the
     same id). A broad search is slow (4 to 30 seconds a page), and the server answers 503 for a few minutes after a burst, so the script
     waits between calls and retries.
  2. ADEM's own notice pages (https://adem.alabama.gov/public-notices) and the "Permit Applications Received" table
     (https://adem.alabama.gov/permit-applications, the last 30 days, with each facility's eFile Master ID link). A notice feed lists only
     what went to public notice; eFile is the record.
  3. Jefferson County Department of Health (https://www.jcdh.org, the Air and Radiation Protection Division), which issues its own permits
     for Jefferson County: a Regulated Air Facilities grid, a Public Notices tab (draft permit and application links) and A to Z public
     records. The City of Huntsville Natural Resources and Environmental Management office issues its own permits for Huntsville: an open
     ArcGIS layer, https://maps.huntsvilleal.gov/server/rest/services/NaturalResources/AirPermits/MapServer/0, 82 permits, each permit PDF an
     attachment (/<objectid>/attachments). A Huntsville data center or engine fleet is permitted there, not in eFile.

Steps:
  1. Sweep eFile by file-name type code newest first back to --since, then search every GEM Alabama plant and every owner and power word by
     name (any date for the newest permit of a matched plant).
  2. Read the ADEM notices page, the 30-day applications table, the JCDH facility grid and notices, and the Huntsville layer.
  3. Match facilities to GEM plants (al_lib.PLANT_EXTRA patterns plus the owner and county), keep the unmatched power and data center
     facilities as leads, download each key permit, draft permit, application and engineering analysis since --since, keep the equipment lines.

Output, in scopes/us-al/work/permits/: one plain-text index per plant (<GEM location id>.md), _unmatched.md, _applications.md, _notices.md,
index.json; the PDFs and text in work/permits/docs/ (never committed). batches/us-al/harvest/facilities.json is the shared shape
data_center_fleets.py and build_state_brief.py read. Nothing here stages a record and nothing is cited; the addresses it prints are the
addresses a note may cite.

Usage (from the repo root):
    python scopes/us-al/harvest_permits.py                  # everything, about an hour
    python scopes/us-al/harvest_permits.py --plants L100000103776
    python scopes/us-al/harvest_permits.py --match-only     # rebuild the outputs from the saved search rows, no network
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import al_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, get, log_download, report_failure  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

_ga = load_scope_module("us-ga", "harvest_permits", alias="ga_harvest_permits_loaded_for_us_al")  # doc_facts, is_power

SCOPE = "us-al"
STATE = "Alabama"
EFILE = "https://app.adem.alabama.gov/eFile/"
LF = "https://lf.adem.alabama.gov/WebLink/ElectronicFile.aspx?docid={id}&dbid=0"
NOTICES = "https://adem.alabama.gov/public-notices"
APPLICATIONS = "https://adem.alabama.gov/permit-applications"
JCDH = "https://www.jcdh.org/SitePages/Programs-Services/Scores-Lists/Air/AirPollutionControl.aspx"
HSV_LAYER = "https://maps.huntsvilleal.gov/server/rest/services/NaturalResources/AirPermits/MapServer/0"
P = "ctl00$ContentPlaceHolder1$"
UA = {"User-Agent": lib.UA}

# Type codes (in the file name) whose documents say what a permit covers. Air library of the eFile document type list.
KEY_CODES = ["PSDP", "PSDD", "PSDA", "T5PERM", "T5APP", "T5SOB", "SMOP", "SMOPA", "SMOPEA", "ENGA", "PMOD", "SOR", "NONAPP", "PNOT"]
KEY_TYPES = set(KEY_CODES) | {"ATO", "T5SUM", "EPADET"}
NAME_WORDS = ["POWER", "ENERGY", "ELECTRIC", "GENERAT", "COGEN", "DATA", "CLOUD", "COMPUTE", "DIGITAL", "META", "GOOGLE", "MICROSOFT", "AMAZON",
              "QTS", "STACK", "VANTAGE", "AIRGAS", "TURBINE", "PEAKING"]
OWNER_WORDS = ["ALABAMA POWER", "POWERSOUTH", "TENNESSEE VALLEY", "SOUTHERN POWER", "TENASKA", "NEXTERA", "ALABAMA MUNICIPAL", "CER GENERATION"]
OWNER_RX = {"L100000103776": "alabama power", "L100000401530": "alabama power", "L100000103780": "alabama power|southern electric",
            "L100000103782": "alabama power", "L100000401620": "alabama power|tenaska", "L100000401621": "alabama power|tenaska",
            "L100000401698": "alabama power", "L100000401697": "alabama power", "L100000401699": "alabama power",
            "L100000103777": "powersouth|nextera", "L100000402210": "powersouth", "L100000402211": "powersouth",
            "L100000103778": "tennessee valley", "L100000103785": "tennessee valley", "L100000402284": "southern power",
            "L100000402286": "southern power", "L100000103781": "alabama power", "L100000103783": "alabama power|powersouth"}
# ADEM county codes (the first three digits of a permit number such as 503-1001) from the eFile county list.
COUNTIES = {"001": "AUTAUGA", "003": "BALDWIN", "005": "BARBOUR", "007": "BIBB", "009": "BLOUNT", "011": "BULLOCK", "013": "BUTLER",
            "015": "CALHOUN", "017": "CHAMBERS", "019": "CHEROKEE", "021": "CHILTON", "023": "CHOCTAW", "025": "CLARKE", "027": "CLAY",
            "029": "CLEBURNE", "031": "COFFEE", "033": "COLBERT", "035": "CONECUH", "037": "COOSA", "039": "COVINGTON", "041": "CRENSHAW",
            "043": "CULLMAN", "045": "DALE", "047": "DALLAS", "049": "DEKALB", "051": "ELMORE", "053": "ESCAMBIA", "055": "ETOWAH",
            "057": "FAYETTE", "059": "FRANKLIN", "061": "GENEVA", "063": "GREENE", "065": "HALE", "067": "HENRY", "069": "HOUSTON",
            "071": "JACKSON", "073": "JEFFERSON", "075": "LAMAR", "077": "LAUDERDALE", "079": "LAWRENCE", "081": "LEE", "083": "LIMESTONE",
            "085": "LOWNDES", "087": "MACON", "089": "MADISON", "091": "MARENGO", "093": "MARION", "095": "MARSHALL", "097": "MOBILE",
            "099": "MONROE", "101": "MONTGOMERY", "103": "MORGAN", "105": "PERRY", "107": "PICKENS", "109": "PIKE", "111": "RANDOLPH",
            "113": "RUSSELL", "115": "ST CLAIR", "117": "SHELBY", "119": "SUMTER", "121": "TALLADEGA", "123": "TALLAPOOSA",
            "125": "TUSCALOOSA", "127": "WALKER", "129": "WASHINGTON", "131": "WILCOX", "133": "WINSTON"}
SKIP_PLANT = re.compile(r"IRP power station", re.I)


def log(msg):
    print(msg, flush=True)


def county_code_of(permit):
    m = re.match(r"(\d{3})-", permit or "")
    return COUNTIES.get(m.group(1), "") if m else ""


# ------------------------------------------------------------------ eFile parsing ---

def hidden_fields(page):
    """The ASP.NET hidden inputs of a page (view state and the like), unescaped."""
    out = {}
    for m in re.finditer(r"<input[^>]*type=\"hidden\"[^>]*>", page):
        n = re.search(r'name="([^"]+)"', m.group(0))
        v = re.search(r'value="([^"]*)"', m.group(0))
        if n:
            out[n.group(1)] = htmllib.unescape(v.group(1)) if v else ""
    return out


def parse_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def parse_results(page):
    """(total, rows) from an eFile results page. A row: id (Laserfiche id), url, master, name, permit, county, date (ISO), type, file."""
    m = re.search(r'MessageLabel">\s*([\d,]+) Documents? Found', page or "")
    total = int(m.group(1).replace(",", "")) if m else 0
    rows = []
    for tr in re.finditer(r'<tr style="background-color:[^"]*;">\s*<td><a href="([^"]+)"[^>]*>Download</a></td>(.*?)</tr>', page or "", re.S):
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", c)).replace("\xa0", " ")) for c in re.findall(r"<td>(.*?)</td>", tr.group(2), re.S)]
        if len(cells) < 7:
            continue
        url = htmllib.unescape(tr.group(1))
        did = re.search(r"id=(\d+)", url)
        rows.append({"id": did.group(1) if did else "", "url": LF.format(id=did.group(1)) if did else url, "master": cells[0], "name": cells[1],
                     "permit": cells[2], "county": cells[3], "date": parse_date(cells[4]), "type": cells[5], "file": cells[6]})
    return total, rows


def parse_applications(page):
    """Rows of ADEM's 'Permit Applications Received' table: facility, master id, site, county, permit description."""
    out = []
    for tr in re.finditer(r"<tr>\s*<td[^>]*><a href=\"([^\"]*MasterID=(\d+)[^\"]*)\"[^>]*>(.*?)</a></td>(.*?)</tr>", page or "", re.S):
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", c))) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr.group(4), re.S)]
        if len(cells) >= 3:
            out.append({"facility": clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", tr.group(3)))), "master": tr.group(2), "site": cells[0],
                        "county": cells[1], "description": cells[2]})
    return out


def parse_notice_links(page, base="https://adem.alabama.gov"):
    """[{label, url}] of the notice pages (/sites/default/files/YYYY-MM/MM-YYname.html) on ADEM's public notices page."""
    out, seen = [], set()
    for m in re.finditer(r'href="(/sites/default/files/\d{4}-\d{2}/[^"]+\.html)"[^>]*>(.*?)</a>', page or "", re.S):
        u = base + m.group(1)
        if u not in seen:
            seen.add(u)
            out.append({"label": clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", m.group(2)))), "url": u})
    return out


def parse_jcdh_notices(page):
    """[{name, begin, end, links}] from the JCDH Public Notices grid (notice, draft permit and application links)."""
    out = []
    i = (page or "").find("APCPublicNotices_gvNotices\"")
    seg = (page or "")[i:i + 40000] if i >= 0 else ""
    seg = seg.split("gvNoticesMobile")[0]
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", seg, re.S):
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", c))) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) >= 3 and re.match(r"\d\d/\d\d/\d\d", cells[1]):
            links = [htmllib.unescape(h) for h in re.findall(r'href="([^"]+)"', tr)]
            out.append({"name": cells[0], "begin": cells[1], "end": cells[2], "links": links})
    return out


def parse_jcdh_facilities(page):
    """[{name, address, city, zip}] from the JCDH Regulated Air Facilities grid."""
    i = (page or "").find("gvAirFacilities")
    seg = (page or "")[i:i + 400000] if i >= 0 else ""
    seg = seg.split("</table>")[0]
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", seg, re.S):
        link = re.search(r'<a href="([^"]*FacNbr=(\d+))"[^>]*>(.*?)</a>', tr, re.S)
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if not link or len(tds) < 4:
            continue
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", c))) for c in tds[1:4]]
        out.append({"name": clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", link.group(3)))).lstrip("("), "fac": link.group(2),
                    "address": cells[0], "city": cells[1], "zip": cells[2]})
    return out


def parse_huntsville(data):
    """[{objectid, type, id, name, address}] from the ArcGIS layer query (f=json)."""
    return [{"objectid": f["attributes"].get("OBJECTID"), "type": f["attributes"].get("PermitType", ""), "id": f["attributes"].get("FacilityID", ""),
             "name": (f["attributes"].get("FacilityName") or "").strip(), "address": (f["attributes"].get("Address") or "").strip()}
            for f in (data or {}).get("features") or []]


# ------------------------------------------------------------------ eFile session ---

class Efile:
    """One eFile session: post a search, then page through it. `http` is injectable (tests)."""

    def __init__(self, http=None, pause=1.5):
        self.s = requests.Session()
        self.s.headers.update(UA)
        self.http = http
        self.pause = pause
        self.page_html = ""

    def _req(self, method, data=None, tries=4):
        last = ""
        for i in range(tries):
            try:
                if self.http:
                    return self.http(method, EFILE, data)
                r = self.s.request(method, EFILE, data=data, timeout=120)
                if r.status_code == 200:
                    return r.text
                last = f"HTTP {r.status_code}"
            except requests.RequestException as e:
                last = type(e).__name__
            time.sleep(15 * (i + 1))  # the server answers 503 for a while after a burst
        report_failure(EFILE, last, "eFile search")
        raise RuntimeError(f"eFile not read: {last}")

    def search(self, name="", fname="", county="", permit="", category="", library=0):
        form = hidden_fields(self._req("GET"))
        form.update({P + f"LibraryCheckBoxList${library}": "on", P + "FacilityTextBox": name, P + "RadioButtonListFacility": "Name",
                     P + "PermitNumberTextBox": permit, P + "CountyDropDownList": county, P + "FileNameTextBox": fname,
                     P + "DocCatDropDownList": category, P + "SearchButton": "Search"})
        self.page_html = self._req("POST", form)
        time.sleep(self.pause)
        return parse_results(self.page_html)

    def page(self, n, library=0):
        form = hidden_fields(self.page_html)
        form.update({"__EVENTTARGET": P + "DocsGridView", "__EVENTARGUMENT": f"Page${n}", P + f"LibraryCheckBoxList${library}": "on"})
        self.page_html = self._req("POST", form)
        time.sleep(self.pause)
        return parse_results(self.page_html)

    def collect(self, since="", max_pages=60, **kw):
        """Rows of a search, newest first, paging until a row is older than `since` or the pages end."""
        total, rows = self.search(**kw)
        out, n = list(rows), 1
        while rows and len(out) < total and n < max_pages:
            if since and rows[-1]["date"] and rows[-1]["date"] < since:
                break
            n += 1
            _, rows = self.page(n)
            out += rows
        return [r for r in out if not since or not r["date"] or r["date"] >= since]


# ------------------------------------------------------------------ matching ---

def load_plants():
    return [p for p in lib.load_all_plants() if not SKIP_PLANT.search(p["name"])]


def match_facility(plant, fac):
    """How an eFile facility ties to a GEM plant, or ''. fac has name, county, permits (list of permit numbers)."""
    low = (fac.get("name") or "").lower()
    pats = lib.PLANT_EXTRA.get(plant["id"], [])
    if any(re.search(p, low) for p in pats):
        return "name matches a hand-checked pattern, check it is this plant"
    owner = OWNER_RX.get(plant["id"], "")
    county = (plant.get("county") or "").upper().replace(" COUNTY", "").strip()
    if owner and re.search(owner, low) and county and fac.get("county", "").upper() == county:
        return "same owner and county, check the permit is for this plant"
    return ""


def is_power(name):
    return _ga.is_power(name) or bool(re.search(r"\b(meta|google|qts|stack|vantage|aligned|dc blox|colossus|crusoe)\b", name or "", re.I))


def group_facilities(rows):
    """{master: {id, name, county, permits: {permit: ...}, docs: [row...]}} newest first."""
    out = {}
    for r in rows:
        f = out.setdefault(r["master"], {"id": r["master"], "name": r["name"], "county": r["county"], "docs": [], "_seen": set()})
        if r["id"] in f["_seen"]:
            continue
        f["_seen"].add(r["id"])
        f["docs"].append(r)
    for f in out.values():
        f.pop("_seen")
        f["docs"].sort(key=lambda x: x["date"], reverse=True)
        f["permits"] = sorted({d["permit"] for d in f["docs"] if d["permit"]})
    return out


def pick_docs(fac, since, latest_any, limit):
    keep = [d for d in fac["docs"] if d["type"] in KEY_TYPES and d["date"] >= since]
    if latest_any:
        newest = next((d for d in fac["docs"] if d["type"] in ("T5PERM", "SMOP", "PSDP", "ATO")), None)
        if newest and newest not in keep:
            keep.append(newest)
    return keep[:limit]


# ------------------------------------------------------------------ documents ---

def fetch_pdf_text(url, pdf_path, session=None):
    """Download one PDF to pdf_path (plain GET, then the fetch ladder), return (text, state); the text copy stays beside it."""
    txt = pdf_path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = (session or requests).get(url, headers=UA, timeout=180)
    except requests.RequestException:
        r = None
    if r is not None and r.status_code == 200 and r.content[:4] == b"%PDF":
        pdf_path.write_bytes(r.content)
        log_download(pdf_path, url, "harvest_permits: ADEM, Jefferson County or Huntsville permit PDF")
        text = subprocess.run(["pdftotext", "-layout", str(pdf_path), "-"], capture_output=True, text=True, timeout=300).stdout
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: text of the saved PDF")
        return text, "read" if text.strip() else "saved, no text layer"
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        txt.write_text(page.text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: read through the fetch ladder")
        return page.text, "read through the fetch ladder"
    return "", f"not read (status {getattr(page, 'status', '?')})"


def read_docs(fac, since, latest_any, folder, limit, fetch=None):
    fetch = fetch or fetch_pdf_text
    docs = []
    for d in pick_docs(fac, since, latest_any, limit):
        text, state = fetch(d["url"], folder / f"{d['id']}.pdf")
        docs.append({"name": f"{d['type']}: {d['file']}"[:200], "url": d["url"], "date": d["date"], "state": state,
                     "facts": _ga.doc_facts(text) if text else {}})
    return docs


# ------------------------------------------------------------------ outputs ---

def contract_facility(f, docs, apps=()):
    """One facilities.json dict (the shape data_center_fleets.py and build_state_brief.py read)."""
    return {"key": f"adem-{f['id']}", "name": f["name"], "source": "ADEM eFile", "company": "", "county": (f.get("county") or "").title(),
            "city": "", "address": f.get("address", ""), "codes": [], "srn": f["id"],
            "permits": [{"number": p, "type": "air", "status": "listed", "issued": next((d["date"] for d in f["docs"] if d["permit"] == p), "")}
                        for p in f["permits"]],
            "docs": [{"name": d["name"], "url": d["url"], "date": d["date"]} for d in docs],
            "applications": [{"number": a.get("permit", ""), "type": a.get("description", ""), "received": a.get("date", "")} for a in apps],
            "activities": []}


def agency_facility(key, name, source, county, address, url, desc, permit_type=""):
    """A Jefferson County or Huntsville facility in the same shape."""
    return {"key": key, "name": name, "source": source, "company": "", "county": county, "city": "", "address": address, "codes": [], "srn": "",
            "permits": [{"number": permit_type or "air permit", "type": "air", "status": "listed", "issued": ""}] if permit_type else [],
            "docs": [{"name": desc, "url": url, "date": ""}], "applications": [], "activities": []}


def fac_line(f, how=""):
    bits = [f"Master ID {f['id']} {f['name']} ({(f.get('county') or '').title()} County)"]
    if how:
        bits.append(how)
    if f["docs"]:
        bits.append(f"{len(f['docs'])} documents found, newest {f['docs'][0]['date']}; permits {', '.join(f['permits'][:6]) or 'none listed'}")
    return "- " + "; ".join(bits)


def write_index(path, plant, facs, stamp):
    L = [f"# Alabama air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: ADEM eFile (https://app.adem.alabama.gov/eFile/), ADEM public notices, Jefferson County Department of Health and the City of "
         "Huntsville air permit layer. Every address below is citable as it stands. A permit PDF names staff and company contacts; the PDFs stay "
         "under work/ and are never committed.", "",
         f"Harvested: {stamp}. GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: "
         f"{plant['county'] or 'blank'}.", ""]
    if not facs:
        L += ["No eFile facility matched this plant by name or by owner and county. That does not mean it has no permit (a retired or cancelled plant "
              "often has none, and Jefferson County and Huntsville permit outside eFile). Search eFile by name and county, and read _unmatched.md.", ""]
    for f, how in facs:
        L.append(fac_line(f, how))
        for d in f["docs"][:30]:
            L.append(f"  - {d['type']} {d['date']} permit {d['permit']}: {d['file']} ; {d['url']}")
        for d in f.get("read", []):
            L.append(f"  - Read: {d['name']} ({d['date']}, {d['state']})")
            for k, label in (("project", "Project"), ("counts", "Engine counts"), ("equipment", "Equipment"), ("sizes", "Sizes"),
                             ("maker_model", "Maker or model"), ("location", "Location")):
                L += [f"    - {label}: {x}" for x in (d.get("facts") or {}).get(k, [])[:5]]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(plants, rows, apps, notices, jcdh, hsv, out_dir, hv_dir, since, stamp, fetch=None, doc_limit=6, lead_limit=3):
    """Write every output from eFile rows, the applications table, notices, JCDH data and the Huntsville list. `fetch` is injectable."""
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir = out_dir / "docs"
    groups = group_facilities(rows)
    by_plant = {p["id"]: [] for p in plants}
    matched_ids = set()
    for mid, f in groups.items():
        for p in plants:
            how = match_facility(p, f)
            if how:
                by_plant[p["id"]].append((f, how))
                matched_ids.add(mid)
    matched_out = []
    for p in plants:
        for f, _how in by_plant[p["id"]]:
            f["read"] = read_docs(f, since, True, docs_dir, doc_limit, fetch)
            matched_out.append(contract_facility(f, f["read"]))
        write_index(out_dir / f"{p['id']}.md", p, by_plant[p["id"]], stamp)
    leads = [f for mid, f in groups.items() if mid not in matched_ids and is_power(f["name"]) and any(d["date"] >= since for d in f["docs"])]
    U = ["# Alabama facilities that look like power or data center sites but match no GEM plant in this batch", "",
         f"Documents dated since {since} from ADEM eFile. Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data "
         "center or another site, or not a power plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only). The "
         "first three digits of a permit number are the county code.", ""]
    unmatched_out = []
    for f in leads:
        f["read"] = read_docs(f, since, False, docs_dir, lead_limit, fetch)
        U += [f"## {f['name']} (Master ID {f['id']})", fac_line(f)]
        for d in f["read"]:
            U.append(f"- {d['name']} ({d['date']}): {d['url']}")
            U += [f"  - {x}" for x in ((d.get("facts") or {}).get("project", [])[:2] + (d.get("facts") or {}).get("counts", [])[:2])]
        U.append("")
        unmatched_out.append(contract_facility(f, f["read"]))
    (out_dir / "_unmatched.md").write_text("\n".join(U) + "\n", encoding="utf-8")
    A = ["# Alabama permit applications received, public notices and the other two air agencies", ""]
    app_leads = [a for a in apps if re.search(r"air|PSD|title v|smop|engine|generat", a["description"], re.I) and is_power(a["facility"])]
    A += [f"## ADEM applications received in the last 30 days that look like power or data center projects ({len(app_leads)} of {len(apps)})", ""]
    A += [f"- {a['facility']} ({a['county']} County, {a['site']}): {a['description']}; eFile Master ID {a['master']}" for a in app_leads] or ["None."]
    for a in app_leads:
        unmatched_out.append(agency_facility(f"adem-app-{a['master']}", a["facility"], "ADEM permit applications received", a["county"].title(),
                                             a["site"], APPLICATIONS, f"ADEM application received: {a['description']}"))
    A += ["", "## Jefferson County Department of Health public notices", ""]
    A += [f"- {n['name']}, notice {n['begin']} to {n['end']}: {JCDH}?AQTab=Notices" for n in jcdh.get("notices", [])] or ["None read."]
    A += ["", "## Jefferson County regulated air facilities that look like power or data center sites", ""]
    jl = [f for f in jcdh.get("facilities", []) if is_power(f["name"])]
    A += [f"- {f['name']}, {f['address']} {f['city']}" for f in jl] or ["None."]
    for f in jl:
        unmatched_out.append(agency_facility(f"jcdh-{lib.slug(f['name'])}", f["name"], "Jefferson County Department of Health", "Jefferson",
                                             f"{f['address']} {f['city']}", JCDH + "?AQTab=Records", "Jefferson County regulated air facility"))
    A += ["", "## City of Huntsville air permits that look like power or data center sites", ""]
    hl = [h for h in hsv if is_power(h["name"]) or re.search(r"utilities|dc blox", h["name"], re.I)]
    A += [f"- {h['type']} {h['id']} {h['name']}, {h['address']}: {HSV_LAYER}/{h['objectid']}/attachments?f=json" for h in hl] or ["None."]
    for h in hl:
        unmatched_out.append(agency_facility(f"hsv-{h['id']}", h["name"], "City of Huntsville air permit layer", "Madison", h["address"],
                                             f"{HSV_LAYER}/{h['objectid']}/attachments?f=json", f"Huntsville {h['type']} air permit {h['id']}",
                                             h["type"]))
    (out_dir / "_applications.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    N = ["# ADEM public notices (static pages)", ""] + [f"- {n['label']}: {n['url']}" for n in notices] + [""]
    (out_dir / "_notices.md").write_text("\n".join(N), encoding="utf-8")
    index = {"harvested": stamp, "since": since, "matched": {pid: [f["id"] for f, _ in v] for pid, v in by_plant.items()},
             "unmatched": [f["id"] for f in leads], "applications_unmatched": [a["master"] for a in app_leads]}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    hv_dir.mkdir(parents=True, exist_ok=True)
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "ADEM eFile, ADEM notices, Jefferson County Department of Health and the City of "
                                                          "Huntsville air permit layer")
    return by_plant, leads


# ------------------------------------------------------------------ network readers ---

def http_text(url, timeout=120):
    r = get(url, timeout=timeout)
    return r.text if r.status == "200" else ""


def read_huntsville():
    out, offset = [], 0
    while True:
        q = {"where": "1=1", "outFields": "OBJECTID,PermitType,FacilityID,FacilityName,Address", "returnGeometry": "false", "resultOffset": offset,
             "resultRecordCount": 100, "f": "json"}
        try:
            data = requests.get(HSV_LAYER + "/query", params=q, headers=UA, timeout=90).json()
        except (requests.RequestException, ValueError):
            report_failure(HSV_LAYER, "error", "Huntsville air permit layer")
            break
        got = parse_huntsville(data)
        out += got
        if not data.get("exceededTransferLimit") or not got:
            break
        offset += len(got)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--plants", help="comma-separated GEM location ids")
    ap.add_argument("--max-pages", type=int, default=40)
    ap.add_argument("--match-only", action="store_true", help="rebuild the outputs from the saved search rows, no network")
    a = ap.parse_args()
    work = scope_work(a.scope) / "permits"
    work.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / a.scope / "harvest"
    plants = [p for p in load_plants() if not a.plants or p["id"] in a.plants.split(",")]
    stamp = time.strftime("%Y-%m-%d")
    saved = work / "efile_rows.json"
    if a.match_only:
        d = json.loads(saved.read_text(encoding="utf-8"))
        rows, apps, notices, jcdh, hsv = d["rows"], d["applications"], d["notices"], d["jcdh"], d["huntsville"]
    else:
        ef = Efile()
        rows, seen = [], set()

        def add(got):
            for r in got:
                if r["id"] not in seen:
                    seen.add(r["id"])
                    rows.append(r)
        for code in KEY_CODES:
            add(ef.collect(since=a.since, max_pages=a.max_pages, fname=code))
            log(f"sweep {code}: {len(rows)} rows so far")
        for p in plants:
            for pat in [p["name"]] + OWNER_RX.get(p["id"], "").split("|"):
                if pat:
                    add(ef.collect(since="", max_pages=3, name=pat.upper().replace("(AL)", "").strip(), county=next(
                        (k for k, v in COUNTIES.items() if v == (p.get("county") or "").upper().replace(" COUNTY", "").strip()), "")))
        for w in NAME_WORDS + OWNER_WORDS:
            add(ef.collect(since=a.since, max_pages=8, name=w))
        apps = parse_applications(http_text(APPLICATIONS))
        notices = parse_notice_links(http_text(NOTICES))
        jp = http_text(JCDH + "?AQTab=Notices")
        jcdh = {"notices": parse_jcdh_notices(jp), "facilities": parse_jcdh_facilities(http_text(JCDH + "?AQTab=Records"))}
        hsv = read_huntsville()
        saved.write_text(json.dumps({"harvested": stamp, "rows": rows, "applications": apps, "notices": notices, "jcdh": jcdh, "huntsville": hsv},
                                    indent=1), encoding="utf-8")
    by_plant, leads = run(plants, rows, apps, notices, jcdh, hsv, work, hv, a.since, stamp)
    log(f"{sum(1 for v in by_plant.values() if v)} plants with an eFile facility; {len(leads)} power or data center leads")


if __name__ == "__main__":
    main()
