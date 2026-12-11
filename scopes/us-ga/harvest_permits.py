"""
Harvest Georgia air permits before a research sweep (scope us-ga).

The Georgia Environmental Protection Division (EPD) Air Protection Branch permits the whole state. Its complete record of issued permits
is the Air Permit Search at https://air.gaepd.org/Permits (the older permitsearch.gaepd.org sends you there). What was found on 2026-12-10,
no sign-in, no CAPTCHA, plain GET works:

  1. The search page (/Permits/Search) is a GET form: Name (part of a facility name), Permit (part of a permit number, and the permit
     number starts with the SIC code, for example 7374-113-0073-S-01-2 is a data center in Fayette County), DateFrom and DateTo. Results
     come 25 to a page ("Total: N" above the table, p=2 for the next page), each row a facility ID, name, permit number, issue date, a
     Narrative link and the permit type. /Permits/View/OP-<id> is the permit PDF and /Permits/View/ON-<id> its narrative (application
     summary, emission calculations, the number and size of engines). The page also embeds `const facilities = [...]`, all 6,973
     facilities with their IDs (county code, a dash, a number), which this script saves and walks.
  2. The public advisories (https://epd.georgia.gov/permitting-public-advisories-and-public-notices) list each weekly notice as a PDF
     named paMMYY-N (pa1226-2 is the second notice of December 2026). The page keeps only the newest few, the older ones still load at
     https://epd.georgia.gov/document/document/pa<MMYY>-<n>/download, so this script reads every address built from the pattern back to
     --since. A notice lists applications received (new projects before any permit exists: county, facility, application number,
     address, what the application is for) and the proposed Title V permits. This is where a data center or gas plant shows first.
  3. EPA ECHO (echodata.epa.gov) is a cross-check only and is read by the sweep.

Steps:
  1. Read the facility list from the search page and save it.
  2. Search every GEM Georgia plant's facility IDs by their listed names (every permit, any date), then sweep by SIC code (power and data
     center codes) and by power and data center words since --since.
  3. Read every public advisory since --since.
  4. Match facilities to GEM plants (PLANTS below holds hand-checked facility IDs and name patterns), keep the unmatched power and data
     center facilities and applications as leads.
  5. Download each permit and narrative issued since --since for matched plants and for every lead (the latest permit of a matched plant
     whatever its date), through the fetch ladder where plain GET fails, keep the equipment lines.

Output, in scopes/us-ga/work/permits/ (what the sweep agents read): one plain-text index per plant (<GEM location id>.md), _unmatched.md,
_applications.md (applications from the public advisories), _notices.md, index.json; the PDFs and text in work/permits/docs/ (never committed).
batches/us-ga/harvest/facilities.json is the shared shape data_center_fleets.py and build_state_brief.py read. Nothing here stages a record
and nothing is cited; the addresses it prints are the addresses a note may cite.

Usage (from the repo root):
    python scopes/us-ga/harvest_permits.py                       # everything, about an hour
    python scopes/us-ga/harvest_permits.py --plants L100000402160   # one plant
    python scopes/us-ga/harvest_permits.py --match-only          # rebuild the outputs from the saved search results, no network
"""
from __future__ import annotations

import argparse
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
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ga_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, get, harvest_out, log_download, pick, report_failure  # noqa: E402
from paths import scope_work  # noqa: E402

SCOPE = "us-ga"
STATE = "Georgia"
AIR = "https://air.gaepd.org"
SEARCH = AIR + "/Permits/Search"
NOTICES = "https://epd.georgia.gov/permitting-public-advisories-and-public-notices"
NOTICE_PDF = "https://epd.georgia.gov/document/document/pa{mm}{yy}-{n}{suffix}/download"
UA = {"User-Agent": lib.UA}

# SIC codes whose permits can hold generating capacity: electric services, combination utilities, steam and gas supply, cogeneration, and
# data processing and hosting (the data center code). The permit number starts with the SIC code.
POWER_SICS = ["4911", "4931", "4932", "4939", "4961", "4991", "7374"]
# Words that find power or data center facilities by name.
NAME_WORDS = ["Power", "Energy", "Generat", "Electric", "Cogen", "Data", "Cloud", "Compute", "Digital", "QTS", "Microsoft", "Amazon", "Google",
              "Meta", "Vantage", "Switch", "Stack", "Aligned", "Equinix", "CyrusOne", "Edged", "VoltaGrid", "Project", "Oglethorpe", "MEAG",
              "Tenaska", "Georgia Power", "Southern Power", "Turbine", "Peaking", "Combined"]
OWNER_WORDS = ["Georgia Power", "Oglethorpe", "Municipal Electric", "Tenaska", "Southern Power"]

# Georgia counties in alphabetical order; the facility ID's first three digits are the county code, odd numbers from 001.
COUNTIES = ("Appling Atkinson Bacon Baker Baldwin Banks Barrow Bartow|Ben Hill|Berrien Bibb Bleckley Brantley Brooks Bryan Bulloch Burke Butts Calhoun "
            "Camden Candler Carroll Catoosa Charlton Chatham Chattahoochee Chattooga Cherokee Clarke Clay Clayton Clinch Cobb Coffee Colquitt "
            "Columbia Cook Coweta Crawford Crisp Dade Dawson Decatur DeKalb Dodge Dooly Dougherty Douglas Early Echols Effingham Elbert Emanuel "
            "Evans Fannin Fayette Floyd Forsyth Franklin Fulton Gilmer Glascock Glynn Gordon Grady Greene Gwinnett Habersham Hall Hancock "
            "Haralson Harris Hart Heard Henry Houston Irwin Jackson Jasper|Jeff Davis|Jefferson Jenkins Johnson Jones Lamar Lanier Laurens Lee "
            "Liberty Lincoln Long Lowndes Lumpkin McDuffie McIntosh Macon Madison Marion Meriwether Miller Mitchell Monroe Montgomery Morgan "
            "Murray Muscogee Newton Oconee Oglethorpe Paulding Peach Pickens Pierce Pike Polk Pulaski Putnam Quitman Rabun Randolph Richmond "
            "Rockdale Schley Screven Seminole Spalding Stephens Stewart Sumter Talbot Taliaferro Tattnall Taylor Telfair Terrell Thomas Tift "
            "Toombs Towns Treutlen Troup Turner Twiggs Union Upson Walker Walton Ware Warren Washington Wayne Webster Wheeler White Whitfield "
            "Wilcox Wilkes Wilkinson Worth")


def _counties():
    out = []
    parts = re.split(r"\|", COUNTIES)  # the pipes wrap the multi-word names ("Ben Hill"); the words between them are single names
    for i, p in enumerate(parts):
        out += p.split() if i % 2 == 0 else [p]
    return out


COUNTY_NAMES = _counties()
# County codes are the federal county numbers: odd from 001, with 041 (Campbell) and 203 (Milton) unused since both merged into Fulton.
COUNTY_CODES = [c for c in range(1, 322, 2) if c not in (41, 203)]
COUNTY_BY_CODE = dict(zip(COUNTY_CODES, COUNTY_NAMES))


def county_of(fid):
    """'097-00102' -> 'Douglas' (the facility ID starts with the county code)."""
    try:
        return COUNTY_BY_CODE.get(int(fid.split("-")[0]), "")
    except ValueError:
        return ""


# GEM plant -> facility IDs and name patterns checked by hand against the EPD facility list on 2026-12-10. A name match on a pattern alone is
# marked for checking. A plant with no entry is matched by its name words only (and marked for checking).
PLANTS = {
    "L100000401609": {"ids": ["303-00052"], "rx": [r"al sandersville", r"paul creek"]},
    "L100000401527": {"ids": ["205-00044", "205-00061"], "rx": [r"baconton"]},
    "L100000402156": {"ids": ["149-00006"], "rx": [r"chattahoochee energy"]},
    "L100001083306": {"ids": ["247-00076"], "rx": [r"dcb atlanta east"]},
    "L100001083305": {"ids": ["097-00102"], "rx": [r"dcb atlanta west"]},
    "L100000402283": {"ids": ["157-00034"], "rx": [r"dahlberg"]},
    "L100000402157": {"ids": ["297-00041"], "rx": [r"doyle energy"]},
    "L100000402285": {"ids": ["293-00027"], "rx": [r"addison"]},
    "L100000401610": {"ids": ["103-00012"], "rx": [r"effingham county", r"bobby c\.? smith"]},
    "L100001064457": {"ids": ["149-00013"], "rx": [r"enon grove"]},
    "L100000402158": {"ids": ["147-00021"], "rx": [r"hartwell energy"]},
    "L100000402159": {"ids": ["149-00005"], "rx": [r"hawk road"]},
    "L100000103839": {"ids": [], "rx": [r"international paper.*savannah", r"savannah mill"]},
    "L100000401611": {"ids": ["297-00040"], "rx": [r"mpc generating"]},
    "L100000103842": {"ids": ["067-00003", "067-00004"], "rx": [r"mcdonough", r"atkinson"]},
    "L100000401979": {"ids": ["103-00014", "103-00011"], "rx": [r"mcintosh", r"genpower"]},
    "L100000103843": {"ids": ["103-00003", "103-00014"], "rx": [r"mcintosh"]},
    "L100000409266": {"ids": ["127-00004"], "rx": [r"mcmanus"]},
    "L100001083310": {"ids": ["121-00969"], "rx": [r"atl06"]},
    "L100001083313": {"ids": ["121-00968"], "rx": [r"cco06"]},
    "L100001083312": {"ids": ["097-00097"], "rx": [r"fty01"]},
    "L100000401677": {"ids": ["153-00042"], "rx": [r"mid-?georgia cogen"]},
    "L100000103845": {"ids": ["015-00011"], "rx": [r"plant bowen"]},
    "L100001083307": {"ids": ["113-00073"], "rx": [r"qts fayetteville"]},
    "L100000401980": {"ids": ["153-00040"], "rx": [r"ga power co\.? - robins", r"robins"]},
    "L100000401592": {"ids": ["233-00042"], "rx": [r"sewell creek"]},
    "L100001026077": {"ids": ["207-00042", "207-00033"], "rx": [r"smarr combined", r"rumble road"]},
    "L100000401593": {"ids": ["207-00030"], "rx": [r"smarr energy"]},
    "L100000407388": {"ids": ["205-00043", "205-00060"], "rx": [r"sowega power"]},
    "L100001083315": {"ids": ["217-00079"], "rx": [r"stanton springs", r"morning hornet", r"atl2 data"]},
    "L100000402160": {"ids": ["263-00013"], "rx": [r"talbot energy", r"talbot county energy"]},
    "L100000401624": {"ids": ["149-00004"], "rx": [r"tenaska georgia"]},
    "L100000402161": {"ids": ["213-00034"], "rx": [r"thomas a\.? smith"]},
    "L100001080994": {"ids": ["217-00080"], "rx": [r"voltagrid"]},
    "L100000409277": {"ids": [], "rx": [r"clayton plant", r"w\.? ?r\.? clayton"]},
    "L100000401612": {"ids": ["297-00042"], "rx": [r"walton county power"]},
    "L100000409254": {"ids": ["149-00011", "149-00014"], "rx": [r"wansley combined"]},
    "L100000103848": {"ids": ["149-00001"], "rx": [r"plant wansley"]},
    "L100000402107": {"ids": ["149-00007"], "rx": [r"municipal electric authority of ga.?-?wansley"]},
    "L100000401613": {"ids": ["303-00039", "303-00059"], "rx": [r"washington county (power|energy)"]},
    "L100000409274": {"ids": ["033-00008"], "rx": [r"allen b\.? wilson"]},
    "L100000103850": {"ids": ["077-00001"], "rx": [r"yates steam"]},
}
SKIP_PLANT = re.compile(r"IRP (CC|CT) power station", re.I)

POWER_NAME = re.compile(r"power|electric|generat|energy|cogen|turbine|peaking|combined|data ?cent|datacent|cloud|compute|digital|hyperscal|"
                        r"\bqts\b|microsoft|amazon|google|\bmeta\b|vantage data|aligned|equinix|cyrusone|edged|voltagrid|project [a-z]+|"
                        r"oglethorpe|\bmeag\b|tenaska|georgia power|southern power|ga power", re.I)
POWER_DROP = re.compile(r"concrete|paving|asphalt|collision|body shop|printing|plating|fiberglass|flyash|fly ash|contractor|constructors|"
                        r"gin\b|sawmill|lumber|veneer|landfill|compressor|water|sewer|reclamation|school|hospital|brick|glass|foods?\b|farm|"
                        r"pellet|peanut|cotton|terminal|pipeline|pipe line|fixture|electrical|electric (co|app|motor)|energy (&|and) automation|"
                        r"rentals?|power plus|power dream|powerscreen|tecumseh|briggs|power products|powertrain|power plating|airpower|"
                        r"power systems|\bgin\b|mills?\b", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|genset|boiler|duct burner|hrsg|combined[- ]cycle|peaking|diesel|reciprocating|"
                       r"emergency|EG\d{2,3}|source codes?", re.I)
MAKER = re.compile(r"model\b|caterpillar|cat g|wartsila|w[äa]rtsil[äa]|jenbacher|general electric|\bGE\b|siemens|solar turbines|mitsubishi|"
                   r"cummins|rolls[- ]royce|mtu\b|kohler|generac|waukesha|pratt|hitachi|7ea|7fa|7ha|6b\b|f-?class|h-?class|lm ?\d{4}", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\bUTM\b|located (at|in|on|near)|facility address|street address|county\)|"
                      r"\b\d{2,5} [A-Z0-9][\w. ]+ (road|rd|street|st|avenue|ave|highway|hwy|drive|dr|lane|ln|blvd|boulevard|parkway|pkwy)\b", re.I)
PROJECT = re.compile(r"purpose of application|submitted (expedited )?app|construction and operation|proposes|will consist|for a total of|"
                     r"additional .*generators|new (greenfield|facility)|data center", re.I)
SIZE_RX = re.compile(r"\d[\d,.]*\s*(MW|MWe|kW|kWe|megawatt|kilowatt|MMBtu|hp|horsepower|bhp)\b", re.I)
RANGE_RX = re.compile(r"\bE?G\d{2,3}\b.{0,30}\bthrough\b.{0,15}\bE?G\d{2,3}\b|\b\d{1,3}\)? (diesel|natural gas)[- ]fired (emergency )?(generators?|engines?)", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------ parsers ---

def parse_facility_list(page_html):
    """[{id, name}] from the `const facilities = [...]` array embedded in any Air Permit Search page."""
    i = page_html.find("const facilities = ")
    if i < 0:
        return []
    i += len("const facilities = ")
    j = page_html.find("];", i)
    try:
        arr = json.loads(page_html[i:j + 1])
    except ValueError:
        return []
    return [{"id": f["Id"], "name": htmllib.unescape(f["Name"]).strip()} for f in arr]


def parse_date(s):
    """'17‑Oct‑2024' (with non-breaking hyphens) -> '2024-10-17', or ''."""
    s = htmllib.unescape(s or "").replace("‑", "-").replace("‐", "-").strip()
    try:
        return dt.datetime.strptime(s, "%d-%b-%Y").date().isoformat()
    except ValueError:
        return ""


def parse_results(page_html):
    """(total, rows) from one results page of /Permits/Search. Each row: fid, name, permit, op (the number after OP-), narrative (the number
    after ON-, or ''), issued (yyyy-mm-dd), type, sic (the permit number's first four digits when it is a code)."""
    m = re.search(r"Total:\s*([\d,]+)", page_html)
    total = int(m.group(1).replace(",", "")) if m else 0
    rows = []
    for fid, rest in re.findall(r'data-label="Facility ID">([^<]+)</th>(.*?)</tr>', page_html, re.S):
        name = re.search(r'data-label="Facility Name">(.*?)</td>', rest, re.S)
        perm = re.search(r'href="/Permits/View/OP-(\d+)"[^>]*>([^<]+)</a>', rest)
        narr = re.search(r'href="/Permits/View/ON-(\d+)"', rest)
        date = re.search(r'data-label="Issuance Date">(.*?)</td>', rest, re.S)
        typ = re.search(r'data-label="Permit Type">(.*?)</td>', rest, re.S)
        number = htmllib.unescape(perm.group(2)).strip() if perm else ""
        rows.append({"fid": fid.strip(), "name": clean_ws(htmllib.unescape(name.group(1))) if name else "", "permit": number,
                     "op": perm.group(1) if perm else "", "narrative": narr.group(1) if narr else "",
                     "issued": parse_date(date.group(1)) if date else "", "type": clean_ws(typ.group(1)) if typ else "",
                     "sic": number[:4] if re.match(r"\d{4}-", number) else ""})
    return total, rows


def permit_url(op):
    return f"{AIR}/Permits/View/OP-{op}"


def narrative_url(on):
    return f"{AIR}/Permits/View/ON-{on}"


def parse_advisory(text):
    """Applications and proposed permits from one weekly public advisory's text: [{county, facility, application, address, notice_type,
    description, reason, section, expires}]."""
    out, section = [], ""
    for blk in re.split(r"\n\s*\n", text):
        s = blk.strip()
        head = re.search(r"(SIP PUBLIC ADVISORIES|INITIAL TITLE V OPERATING PERMITS|RENEWAL TITLE V OPERATING PERMITS|"
                         r"TITLE V (SIGNIFICANT )?MODIFICATIONS?[A-Z ]*|MINOR MODIFICATIONS?[A-Z ]*|OTHER[A-Z ]*)", s)
        if head and "Facility Name" not in s:
            section = head.group(1).title()
            continue
        if "Facility Name:" not in s:
            continue
        county = re.match(r"([A-Z][A-Z .'-]+?) COUNTY\b", s)
        d = {"county": county.group(1).title() if county else "", "section": section}
        for key, label in (("facility", "Facility Name"), ("application", "Application No"), ("address", "Facility Address"),
                           ("notice_type", "EPD Notice Type"), ("description", "Description of Operation"),
                           ("reason", "Reason for Application"), ("expires", r"Comment period/deadline for public hearing request expires on")):
            m = re.search(label + r":\s*(.*?)(?=\n\s*(?:Facility Name|Application No|Facility Address|EPD Notice Type|Description of Operation|"
                                  r"Reason for Application|Comment period)[^\n]*:|\Z)", s, re.S)
            d[key] = clean_ws(m.group(1)) if m else ""
        out.append(d)
    return out


def advisory_urls(since, until=None):
    """Every address the paMMYY-N pattern can make from `since` (yyyy-mm-dd) to `until` (today): notices 1 to 6 of a month, and a suffix a or b."""
    until = until or dt.date.today()
    d = dt.date.fromisoformat(since).replace(day=1)
    out = []
    while d <= until:
        for n in range(1, 7):
            for suffix in ("", "a", "b"):
                out.append((f"pa{d.month:02d}{d.year % 100:02d}-{n}{suffix}",
                            NOTICE_PDF.format(mm=f"{d.month:02d}", yy=f"{d.year % 100:02d}", n=n, suffix=suffix)))
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return out


def is_power(name, sic=""):
    if sic in POWER_SICS:
        return True
    return bool(POWER_NAME.search(name or "")) and not POWER_DROP.search(name or "")


def doc_facts(text):
    """Equipment lines of one permit or narrative: engine and turbine lines, sizes, maker or model, the project sentence, the location."""
    return {
        "equipment": pick(text, EQUIPMENT, 14, hi=240),
        "counts": pick(text, RANGE_RX, 8, hi=240),
        "sizes": pick(text, SIZE_RX, 10, hi=240),
        "maker_model": pick(text, MAKER, 8, hi=240),
        "project": pick(text, PROJECT, 8, hi=320),
        "location": pick(text, LOCATION, 5, hi=300),
    }


# ------------------------------------------------------------------ network ---

SESSION = requests.Session()
SESSION.headers.update(UA)


def http_get(url, params=None, timeout=90, tries=3):
    """(status, response) with retries; a failure after the tries goes to fetch.py's give-up log."""
    last = None
    for i in range(tries):
        try:
            r = SESSION.get(url, params=params, timeout=timeout)
            if r.status_code == 200:
                return 200, r
            last = r.status_code
            if last == 404:
                break  # not there (a notice address the pattern made that does not exist): no retry
        except requests.RequestException as e:
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    if last != 404:
        report_failure(url, last or "error", "harvest_permits")
    return last, None


def search(name="", permit="", date_from="", max_pages=40):
    """Every permit row of one search (all pages)."""
    rows, page, total = [], 1, 0
    while page <= max_pages:
        params = {"Name": name, "Permit": permit, "DateFrom": date_from, "Sort": "Id"}
        if page > 1:
            params["p"] = page
        st, r = http_get(SEARCH, params)
        if r is None:
            log(f"search failed (name={name!r} permit={permit!r} page {page}): {st}")
            break
        total, got = parse_results(r.text)
        rows += got
        if not got or len(rows) >= total:
            break
        page += 1
        time.sleep(0.2)
    return rows


def fetch_pdf_text(url, pdf_path):
    """Download one PDF to pdf_path (plain GET, then the fetch ladder) and return its text; the text copy is kept beside it."""
    txt = pdf_path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    st, r = http_get(url, timeout=120, tries=2)
    if r is not None and r.content[:4] == b"%PDF":
        pdf_path.write_bytes(r.content)
        log_download(pdf_path, url, "harvest_permits: EPD permit PDF")
        text = subprocess.run(["pdftotext", "-layout", str(pdf_path), "-"], capture_output=True, text=True, timeout=300).stdout
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: text of the saved PDF")
        return text, "read" if text.strip() else "saved, no text layer"
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        txt.write_text(page.text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: read through the fetch ladder")
        return page.text, "read through the fetch ladder"
    return "", f"not read (status {st})"


# ------------------------------------------------------------------ matching ---

def load_plants():
    plants = [p for p in lib.load_plants(STATE) if not SKIP_PLANT.search(p["name"])]
    return plants


def match_facility(plant, fac_id, name):
    """How a facility ties to a GEM plant, or ''."""
    k = PLANTS.get(plant["id"], {})
    if fac_id in k.get("ids", []):
        return "facility ID checked by hand"
    low = (name or "").lower()
    if any(re.search(rx, low) for rx in k.get("rx", [])):
        return "name matches a hand-checked pattern, check it is this plant"
    if plant["id"] not in PLANTS:
        pats = lib.auto_patterns(plant["name"])
        if pats and re.search(pats[0], low):
            return "name words match, check it is this plant"
    return ""


def facility_matches(plants, fac_id, name):
    return [(p, how) for p in plants if (how := match_facility(p, fac_id, name))]


# ---------------------------------------------------------------------- run ---

def group_permits(rows):
    """{facility id: {id, name, permits: [row, ...] newest first}} from search rows (each permit once)."""
    out = {}
    for r in rows:
        f = out.setdefault(r["fid"], {"id": r["fid"], "name": r["name"], "permits": [], "_seen": set()})
        if r["op"] in f["_seen"]:
            continue
        f["_seen"].add(r["op"])
        f["permits"].append(r)
    for f in out.values():
        f.pop("_seen")
        f["permits"].sort(key=lambda x: x["issued"], reverse=True)
    return out


def pick_docs(fac, since, latest_any):
    """Permits to download: every one issued since `since`; for a matched plant also the newest permit whatever its date."""
    keep = [p for p in fac["permits"] if p["issued"] >= since]
    if latest_any and fac["permits"] and fac["permits"][0] not in keep:
        keep.append(fac["permits"][0])
    return keep


def read_docs(fac, since, latest_any, folder, limit, fetch=None):
    """[{name, url, date, state, facts}] for the permits (and their narratives) chosen for a facility."""
    fetch = fetch or fetch_pdf_text
    docs = []
    for p in pick_docs(fac, since, latest_any)[:limit]:
        for kind, url, key in (("PERMIT", permit_url(p["op"]), p["op"]),
                               ("NARRATIVE", narrative_url(p["narrative"]), p["narrative"])):
            if kind == "NARRATIVE" and not p["narrative"]:
                continue
            text, state = fetch(url, folder / f"OP_{key}.pdf" if kind == "PERMIT" else folder / f"ON_{key}.pdf")
            docs.append({"name": f"{kind}: {p['permit']} ({p['type']})", "url": url, "date": p["issued"], "state": state,
                         "facts": doc_facts(text) if text else {}})
    return docs


def fac_line(f, how=""):
    ps = f["permits"]
    newest = ps[0] if ps else None
    bits = [f"{f['id']} {f['name']} ({county_of(f['id'])} County)"]
    if how:
        bits.append(how)
    if newest:
        bits.append(f"{len(ps)} permits listed, newest {newest['permit']} issued {newest['issued']}")
    return "- " + "; ".join(bits)


def write_index(path, plant, facs, apps, stamp):
    L = [f"# Georgia EPD air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the EPD Air Permit Search (https://air.gaepd.org/Permits) and the weekly public advisories. Every address below is "
         "citable as it stands. A permit PDF names staff and company contacts; the PDFs stay under work/ and are never committed.", "",
         f"Harvested: {stamp}. GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: "
         f"{plant['county'] or 'blank'}.", ""]
    if not facs and not apps:
        L += ["No EPD facility matched this plant by facility ID or name. That does not mean it has no permit (a retired or cancelled plant "
              "often has none). Search the facility list in _unmatched.md by city, county and owner.", ""]
    for f, how in facs:
        L += [fac_line(f, how), f"  - Permit search: {SEARCH}?Name={requests.utils.quote(f['name'])}"]
        for p in f["permits"][:30]:
            L.append(f"  - Permit {p['permit']}, issued {p['issued']}, {p['type']}: {permit_url(p['op'])}"
                     + (f" ; narrative {narrative_url(p['narrative'])}" if p["narrative"] else ""))
        for d in f.get("docs", []):
            L.append(f"  - {d['name']} ({d['date']}, {d['state']})")
            for k, label in (("project", "Project"), ("counts", "Engine counts"), ("equipment", "Equipment"), ("sizes", "Sizes"),
                             ("maker_model", "Maker or model"), ("location", "Location")):
                L += [f"    - {label}: {x}" for x in (d.get("facts") or {}).get(k, [])[:5]]
    if apps:
        L += ["", "## Applications and proposed permits on the weekly public advisories", ""]
        L += [f"- {a['advisory']} ({a['url']}): {a['facility']}, {a['county']} County, application {a['application']}, {a['notice_type']}: "
              f"{a['reason'] or a['description']}" for a in apps]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_facility(f, docs, apps=()):
    """One facilities.json dict (the shape data_center_fleets.py and build_state_brief.py read)."""
    sics = sorted({p["sic"] for p in f["permits"] if p["sic"]})
    return {"key": f"epd-{f['id']}", "name": f["name"], "source": "Georgia EPD Air Permit Search", "company": "",
            "county": county_of(f["id"]), "city": "", "address": "", "codes": sics, "srn": f["id"],
            "permits": [{"number": p["permit"], "type": p["type"], "status": "issued " + p["issued"], "issued": p["issued"]} for p in f["permits"]],
            "docs": [{"name": d["name"], "url": d["url"], "date": d["date"]} for d in docs],
            "applications": [{"number": a["application"], "type": a["notice_type"], "received": a["advisory"]} for a in apps],
            "activities": []}


def notice_facility(a):
    return {"key": f"app-{a['application']}", "name": a["facility"], "source": "Georgia EPD public advisory", "company": "",
            "county": a["county"], "city": "", "address": a["address"], "codes": [], "srn": "",
            "permits": [], "docs": [{"name": f"public advisory {a['advisory']}", "url": a["url"], "date": ""}],
            "applications": [{"number": a["application"], "type": a["notice_type"], "received": a["advisory"]}], "activities": [],
            "description": a["description"], "reason": a["reason"]}


def run(plants, groups, apps, facility_names, out_dir, hv_dir, since, stamp, fetch=None, doc_limit=6, lead_limit=3):
    """Write every output from search results (`groups`), advisory entries (`apps`) and the facility list. `fetch(url, path)` is injectable."""
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir = out_dir / "docs"
    by_plant = {p["id"]: [] for p in plants}
    matched_ids = set()
    for fid, f in groups.items():
        for p, how in facility_matches(plants, fid, f["name"]):
            by_plant[p["id"]].append((f, how))
            matched_ids.add(fid)
    # facilities in the list that a hand-checked ID names but no search found yet still get a (permit-less) line
    for p in plants:
        for fid in PLANTS.get(p["id"], {}).get("ids", []):
            if fid not in groups and fid in facility_names:
                f = {"id": fid, "name": facility_names[fid], "permits": []}
                by_plant[p["id"]].append((f, "facility ID checked by hand, no permit listed in the search"))
    # applications tied to a plant by facility name
    name_to_id = {n.lower(): i for i, n in facility_names.items()}
    app_by_plant = {p["id"]: [] for p in plants}
    app_unmatched = []
    for a in apps:
        hit = False
        fid = name_to_id.get(a["facility"].lower(), "")
        for p in plants:
            if (fid and match_facility(p, fid, a["facility"])) or match_facility(p, "", a["facility"]):
                app_by_plant[p["id"]].append(a)
                hit = True
        if not hit and is_power(a["facility"]) and not POWER_DROP.search(a["facility"] + " " + a["description"]):
            app_unmatched.append(a)
        elif not hit and re.search(r"generator|turbine|engine|data cent|cogeneration|power plant|combined cycle", a["reason"] + " " + a["description"], re.I):
            app_unmatched.append(a)
    index = {"harvested": stamp, "facilities_listed": len(facility_names), "facilities_searched": len(groups), "plants": {}}
    matched_out = []
    for p in plants:
        facs = by_plant[p["id"]]
        seen = set()
        uniq = [(f, h) for f, h in facs if not (f["id"] in seen or seen.add(f["id"]))]
        for f, _ in uniq:
            f["docs"] = read_docs(f, since, True, docs_dir, doc_limit, fetch) if f["permits"] else []
        write_index(out_dir / f"{p['id']}.md", p, uniq, app_by_plant[p["id"]], stamp)
        for f, _ in uniq:
            matched_out.append(contract_facility(f, f["docs"], [a for a in app_by_plant[p["id"]] if a["facility"].lower() == f["name"].lower()]))
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["id"] for f, _ in uniq], "applications": [a["application"] for a in app_by_plant[p["id"]]]}
    leads = [f for fid, f in groups.items() if fid not in matched_ids
             and is_power(f["name"], next((x["sic"] for x in f["permits"] if x["sic"] in POWER_SICS), ""))
             and any(x["issued"] >= since for x in f["permits"])]
    leads.sort(key=lambda f: (not any(x["sic"] == "7374" for x in f["permits"]), f["name"]))
    unmatched_out = []
    L = ["# Georgia facilities that look like power or data center sites but match no GEM plant in this batch", "",
         f"Permits issued since {since}, from the EPD Air Permit Search, then the applications on the weekly advisories. Each may be a plant "
         "outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. Check "
         "engines or turbines of 50 MW or more in total (generating capacity only). Facility IDs start with the county code.", ""]
    for f in leads:
        f["docs"] = read_docs(f, since, False, docs_dir, lead_limit, fetch)
        L += [f"## {f['name']} ({f['id']})", fac_line(f)]
        for d in f["docs"]:
            L.append(f"- {d['name']} ({d['date']}): {d['url']}")
            L += [f"  - {x}" for x in ((d.get("facts") or {}).get("project", [])[:2] + (d.get("facts") or {}).get("counts", [])[:2])]
        L.append("")
        unmatched_out.append(contract_facility(f, f["docs"]))
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    A = ["# Applications on the Georgia EPD weekly public advisories (power, engine or data center projects with no permit yet)", "",
         f"{len(apps)} applications read since {since}; {len(app_unmatched)} look like power or data center projects and match no GEM plant. "
         "An application is a lead, not a plant: find the permit in the Air Permit Search when it issues.", ""]
    for a in app_unmatched:
        A.append(f"- {a['advisory']} ({a['url']}): {a['facility']}, {a['county']} County, {a['address']}, application {a['application']}, "
                 f"{a['notice_type']}, {a['description']}. {a['reason']}")
        unmatched_out.append(notice_facility(a))
    (out_dir / "_applications.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    index["unmatched"] = [f["id"] for f in leads]
    index["applications_unmatched"] = [a["application"] for a in app_unmatched]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    hv_dir.mkdir(parents=True, exist_ok=True)
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "Georgia EPD Air Permit Search (air.gaepd.org) and the weekly public advisories")
    return index


# --------------------------------------------------------------------- main ---

BLOCKED = []  # notice addresses that answered something other than a page or a 404 (the run says so in _notices.md)


def months_since(since, until=None):
    until = until or dt.date.today()
    d = dt.date.fromisoformat(since).replace(day=1)
    while d <= until:
        yield d
        d = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)


REFUSED_RUN = 3  # refused (not 404, not 200) addresses in a row before the network is given up for a fallback route
_refused_in_row = 0


def wayback_copy(url):
    """(bytes or None, snapshot address or None) from the Wayback Machine for one notice address."""
    try:
        r = requests.get("http://archive.org/wayback/available", params={"url": url}, timeout=60)
        snap = (r.json().get("archived_snapshots") or {}).get("closest") or {}
        if not snap.get("available"):
            return None, None
        addr = snap["url"].replace("http://", "https://", 1)
        raw = addr.replace("/web/", "/web/", 1)
        m = re.search(r"/web/(\d+)/", addr)
        if m:  # id_ asks for the original bytes without the Wayback toolbar
            raw = addr.replace(f"/web/{m.group(1)}/", f"/web/{m.group(1)}id_/", 1)
        r = requests.get(raw, timeout=120)
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            return r.content, addr
    except (requests.RequestException, ValueError):
        pass
    return None, None


_CHROME = {}  # the cookie and User-Agent a real Chrome earned from the bot check; reused with curl until the site refuses again


def _curl_pdf(url, cookie, ua):
    out = subprocess.run(["curl", "-sL", "-o", "-", "-w", "\n%{http_code}", "-A", ua, "-H", "Cookie: " + cookie, url], capture_output=True, timeout=180)
    body, _, code = out.stdout.rpartition(b"\n")
    return int(code or 0), body


def chrome_copy(url):
    """(status, PDF bytes or None) through a real Chrome: the page load earns the bot-check cookie (scripts/cf_clearance.render), curl reuses it
    for the following notices, and a refused request earns a new one. Status 404 is the site's real 'no such notice' page."""
    if _CHROME:
        code, body = _curl_pdf(url, _CHROME["cookie"], _CHROME["ua"])
        if code == 200 and body[:4] == b"%PDF":
            return 200, body
        if code == 404:
            return 404, None
    try:
        from cf_clearance import render
        r = render(url, wait=60)
    except Exception as e:  # no browser, a timeout or a wall that did not clear
        log(f"chrome load failed for {url}: {type(e).__name__}: {e}")
        return 0, None
    if r.get("challenge"):
        return 0, None
    if r.get("cookie"):
        _CHROME.update(cookie=r["cookie"], ua=r.get("ua") or "")
    if str(r.get("status")) == "404":
        return 404, None
    body = r.get("body")
    if not body and _CHROME and str(r.get("status")) == "200":
        code, body = _curl_pdf(r.get("final_url") or url, _CHROME["cookie"], _CHROME["ua"])
    return 200, (body if body and body[:4] == b"%PDF" else None)


def get_notice_fallback(url):
    """(status, bytes or None, route, snapshot address) when the live site refuses: Chrome load first, then the Wayback copy.
    Status 404 means the Chrome load saw the site's own 'no such notice' page and Wayback has no copy either."""
    st, data = chrome_copy(url)
    if data:
        return 200, data, "chrome", None
    data, snap = wayback_copy(url)
    if data:
        return 200, data, "wayback", snap
    return (404 if st == 404 else 403), None, "none", None


def get_notice(url):
    """(status, bytes or None) for one notice address. epd.georgia.gov answers 429 when asked fast, so wait and try again.
    After REFUSED_RUN refused addresses in a row it answers 403 at once (no back-off) so the caller can use the fallback routes."""
    global _refused_in_row
    if _refused_in_row >= REFUSED_RUN:
        return 403, None
    for i in range(6):
        try:
            r = SESSION.get(url, timeout=60)
        except requests.RequestException:
            time.sleep(5)
            continue
        if r.status_code == 429:
            time.sleep(20 * (i + 1))
            continue
        if r.status_code in (200, 404):
            _refused_in_row = 0
        else:
            _refused_in_row += 1
            if _refused_in_row >= REFUSED_RUN:
                log(f"{_refused_in_row} refused addresses in a row (last status {r.status_code}); using the Chrome and Wayback routes from now on")
        return r.status_code, (r.content if r.status_code == 200 and r.content[:4] == b"%PDF" else None)
    _refused_in_row += 1
    if _refused_in_row >= REFUSED_RUN:
        log(f"{_refused_in_row} refused addresses in a row (rate limit); using the Chrome and Wayback routes from now on")
    return 429, None


def read_advisories(since, folder, use_network=True, pause=0.8):
    """[{advisory, url, county, facility, application, ...}], the number of notices read and the number of addresses that returned nothing.
    A month's notices are numbered 1, 2, 3 ...; the walk stops after two numbers in a row that do not exist, and for each notice that exists
    it also tries the a and b versions (a corrected notice)."""
    cache = folder / "advisories"
    cache.mkdir(parents=True, exist_ok=True)

    def one(name, url):
        txt = cache / f"{name}.txt"
        if txt.exists():
            return "ok", txt.read_text(encoding="utf-8", errors="replace")
        if not use_network:
            return "missing", None
        st, data = get_notice(url)
        time.sleep(pause)
        note = "harvest_permits: EPD weekly public advisory"
        if data is None and st not in (404, 200):
            fst, data, route, snap = get_notice_fallback(url)
            st = 200 if data is not None else fst
            if data is not None:
                note += f" (read through {'a real Chrome page load' if route == 'chrome' else 'the Wayback copy ' + snap})"
        if data is None:
            if st != 404:
                BLOCKED.append(url)  # rate limited or down, not "no such notice": the walk must not count it as a miss
            return ("missing" if st == 404 else f"status {st}"), None
        pdf = cache / f"{name}.pdf"
        pdf.write_bytes(data)
        log_download(pdf, url, note)
        text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, timeout=120).stdout
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: text of the saved advisory")
        return "ok", text

    apps, listed, missing = [], 0, 0
    for d in months_since(since):
        misses = 0
        for n in range(1, 9):
            found = False
            for suffix in ("", "a", "b"):
                name = f"pa{d.month:02d}{d.year % 100:02d}-{n}{suffix}"
                url = NOTICE_PDF.format(mm=f"{d.month:02d}", yy=f"{d.year % 100:02d}", n=n, suffix=suffix)
                state, text = one(name, url)
                if text is None:
                    if state == "missing":
                        missing += 1
                    if suffix == "":
                        if state != "missing":
                            found = True  # unreachable: keep walking the month instead of stopping
                        break
                    continue
                found = True
                listed += 1
                for a in parse_advisory(text):
                    a.update({"advisory": name, "url": url})
                    apps.append(a)
            misses = 0 if found else misses + 1
            if misses >= 2:
                break
    return apps, listed, missing


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--match-only", action="store_true", help="rebuild outputs from the saved search results and advisories, no network")
    ap.add_argument("--doc-limit", type=int, default=6, help="permits read per matched facility")
    args = ap.parse_args()
    out = harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    saved = out / "search_results.json"
    plants = load_plants()
    if args.plants:
        keep = set(args.plants.split(","))
        plants = [p for p in plants if p["id"] in keep]
    stamp = time.strftime("%Y-%m-%d %H:%M")
    if args.match_only:
        data = json.loads(saved.read_text(encoding="utf-8"))
        rows, names = data["rows"], data["facilities"]
        apps, listed, missing = read_advisories(args.since, out, use_network=False)
    else:
        st, r = http_get(SEARCH)
        if r is None:
            sys.exit(f"ERROR: the EPD search page did not load ({st})")
        fac_list = parse_facility_list(r.text)
        names = {f["id"]: f["name"] for f in fac_list}
        log(f"{len(names)} facilities listed")
        rows = []
        targets = {fid for p in plants for fid in PLANTS.get(p["id"], {}).get("ids", [])}
        for fid in sorted(targets):
            got = [x for x in search(name=names.get(fid, ""), date_from="") if x["fid"] == fid]
            rows += got
            log(f"{fid} {names.get(fid, '')}: {len(got)} permits")
        for p in plants:  # plants with no hand-checked ID: search the name words
            if not PLANTS.get(p["id"], {}).get("ids"):
                rx = (PLANTS.get(p["id"], {}).get("rx") or lib.auto_patterns(p["name"]) or [""])[0]
                word = re.sub(r"[^A-Za-z ]", " ", re.sub(r"\\b|\\", "", rx)).split()
                term = max(word, key=len) if word else ""
                if len(term) >= 4:
                    rows += search(name=term, date_from="")
        for sic in POWER_SICS:
            got = search(permit=sic, date_from=args.since)
            rows += got
            log(f"SIC {sic}: {len(got)} permits since {args.since}")
        for w in NAME_WORDS + OWNER_WORDS:
            got = search(name=w, date_from=args.since)
            rows += got
            log(f"name {w}: {len(got)} permits since {args.since}")
        saved.write_text(json.dumps({"harvested": stamp, "since": args.since, "rows": rows, "facilities": names}), encoding="utf-8")
        (out / "facility_list.json").write_text(json.dumps(fac_list), encoding="utf-8")
        apps, listed, missing = read_advisories(args.since, out)
    groups = group_permits(rows)
    log(f"{len(groups)} facilities with permits, {len(apps)} advisory applications from {listed} advisories ({missing} addresses not found)")
    index = run(plants, groups, apps, names, out, hv, args.since, stamp, doc_limit=args.doc_limit)
    (out / "_notices.md").write_text(
        f"# Georgia EPD public advisories read\n\n{listed} weekly advisories read since {args.since} from "
        f"{NOTICES} and the address pattern {NOTICE_PDF}; {missing} addresses built from the pattern returned nothing (a month with fewer notices). "
        f"{len(BLOCKED)} addresses were rate limited or down and are not read: {', '.join(BLOCKED[:10])}. "
        f"{len(apps)} applications and proposed permits were read; the power and data center ones are in _applications.md.\n", encoding="utf-8")
    log(f"done: {len(index['plants'])} plants, {len(index['unmatched'])} unmatched facilities, {len(index['applications_unmatched'])} unmatched applications")


if __name__ == "__main__":
    main()
