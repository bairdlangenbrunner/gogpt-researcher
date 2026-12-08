"""
Harvest Virginia air permits before a research sweep.

Virginia's Department of Environmental Quality (DEQ) has no single public permit archive. The complete
public record is five sources read together (probed 2026-11-24, notes in scopes/us-va/plan.md):

  1. DEQ "Issued Air Permits for Data Centers", a table of about 195 rows: site, registration and
     application number ("74172-3"), issuance date, program type, city or county, regional office and a
     link to the permit PDF (/home/showpublisheddocument/<id>/<ticks>). Every row is read and every
     permit downloaded, because a later us-va-dc census batch reuses this harvest.
  2. DEQ "Issued Title V permits", the same table without the program column (231 rows). Power-like
     rows and GEM matches are downloaded.
  3. DEQ "Active Air Permit Applications", a weekly xlsx whose link changes each refresh, so the link is
     read from the air permits page. It lists applications (facility, registration, application number,
     region, county, permit type, received date, NAICS, SIC, principal product).
  4. DEQ project pages for contested permits (the Chesterfield Energy Reliability Center page, the
     Expedition Generating Station page and the controversial permits list). Their documents are
     downloaded.
  5. DEQ public notices (a table of notice events). The notice event pages sit behind an Akamai
     interstitial; one is tried through curl_cffi and then fetch.py --render, and a failure is recorded
     with report_failure so access_audit.py retries it.

Access: www.deq.virginia.gov needs curl_cffi chrome impersonation (plain curl answers 403; fetch.py
routes it as cf_impersonate); guessed addresses return 404, so every address here is a page's own link.
permits.virginia.gov (Virginia Permit Transparency) needs PLAIN curl with a cookie jar (GET /Permit/Search,
then POST /Permit/SearchDatatable); curl_cffi and requests fail on its incomplete certificate chain, so a
curl subprocess is used. EPA ECHO (SIC 4911, 4931 and 7374, filtered locally) and the EPA RBLC
(cdxoarapps.epa.gov/oar-rblc/) answer plain requests.

Permit Transparency is a cross-check, not the record: its air list held 204 open applications and permits
closed in the last 30 days when probed. The harvester records how far back each search reaches
(earliest application received date) in index.json and _permit_transparency.md.

A server that answers a document request with an HTML page is detected by the %PDF bytes, then the
newest Wayback copy is tried. Documents are saved under scopes/us-va/work/permits/docs/<registration>/
and read with pdftotext -layout (OCR when a scan has no text layer). Units, engine counts, makes, models,
ekW and MW sizes, fuel, hour limits and dates are pulled out.

Output in scopes/us-va/work/permits/ (what the sweep agents read): <GEM location id>.md and .json,
_leads.md, _owners.md, _unmatched.md (power-like names with no GEM match; data_center_fleets.py reads
it), _dc_rows.md, _active_applications.md, _project_pages.md, _permit_transparency.md, _notices.md,
_epa.md, _rblc.md, index.json and harvest_log.jsonl. batches/us-va/harvest/facilities.json (what
build_state_brief.py --harvest and data_center_fleets.py read) and harvest_summary.md.

    python scopes/us-va/harvest_permits.py --batch batches/us-va                    # everything
    python scopes/us-va/harvest_permits.py --only L100001080258 --limit 3           # one plant, 3 documents
    python scopes/us-va/harvest_permits.py --dry-run                                # list reads and matches, no writes
    python scopes/us-va/harvest_permits.py --offline                                # saved sample pages
"""
import argparse
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, REPO, SIZE, clean_ws, harvest_out, log_download, norm_county, pick, report_failure,  # noqa: E402
                         wayback_url)

DEQ = "https://www.deq.virginia.gov"
AIR_PAGE = DEQ + "/permits/air"
DC_PAGE = DEQ + "/news-info/shortcuts/permits/air/issued-air-permits-for-data-centers"
TV_PAGE = DEQ + "/news-info/shortcuts/permits/air/issued-title-v-permits"
NOTICE_PAGE = DEQ + "/news-info/shortcuts/public-notices/air"
CONTROVERSIAL_PAGE = DEQ + "/news-info/shortcuts/controversial-permits"
PROJECT_PAGES = [
    ("cerc", DEQ + "/news-info/shortcuts/topics-of-interest/dominion-chesterfield-energy-reliability-center-project"),
    ("expedition", DEQ + "/news-info/shortcuts/topics-of-interest/expedition-generating-station"),
]
PV = "https://permits.virginia.gov"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
RBLC = "https://cdxoarapps.epa.gov/oar-rblc/"
RBLC_API = RBLC + "api/rblc/keyword-search"
RBLC_KEYWORDS = ["turbine", "engine", "generator", "combustion", "boiler"]
FIXTURES = REPO / "tests" / "fixtures" / "harvest_va"
DC_TERMS = ["data center", "datacenter", "Amazon", "Microsoft", "Vantage", "CloudHQ", "Equinix", "QTS", "Digital", "Stack",
            "Compass", "Aligned", "CyrusOne", "Meta", "Google", "NTT", "Sabey", "TECfusions", "DataBank", "Compute"]

# Hand-checked matches. "plant" is a regex on the lower-case GEM plant name; "reg" are DEQ registration numbers
# (from the plan and the weekly list); "names" are regexes on the facility name; "q" are Permit Transparency terms.
KNOWN = [
    {"plant": r"remington data", "reg": ["74172"], "names": [r"remington (technology|data)"], "q": ["Remington"]},
    {"plant": r"remington power", "reg": ["40961"], "names": [r"remington (power|generat|station|ct)"], "q": ["Remington"]},
    {"plant": r"spruance", "reg": ["52758"], "names": [r"spruance"], "q": ["Spruance"]},
    {"plant": r"chesapeake energy center", "reg": ["60163"], "names": [r"chesapeake energy center"], "q": ["Chesapeake Energy Center"]},
    {"plant": r"covanta fairfax", "reg": ["71920"], "names": [r"(covanta|reworld) fairfax"], "q": ["Reworld Fairfax", "Covanta Fairfax"]},
    {"plant": r"gravel neck", "reg": [], "names": [r"gravel neck"], "q": ["Gravel Neck"]},
    {"plant": r"vantage", "reg": ["74284"], "names": [r"vantage"], "q": ["Vantage"]},
    {"plant": r"cloud ?hq", "reg": ["74107"], "names": [r"cloud ?hq"], "q": ["CloudHQ", "Cloud HQ"]},
    {"plant": r"expedition", "reg": ["81947"], "names": [r"expedition (generat|power)"], "q": ["Expedition"]},
    {"plant": r"ladysmith", "reg": ["40960"], "names": [r"ladysmith"], "q": ["Ladysmith"]},
    {"plant": r"bear garden", "reg": ["32004"], "names": [r"bear garden"], "q": ["Bear Garden"]},
    {"plant": r"greensville", "reg": ["52525"], "names": [r"greensville"], "q": ["Greensville"]},
    {"plant": r"hopewell cogen", "reg": ["50967"], "names": [r"hopewell (power|cogen)"], "q": ["Hopewell Power"]},
    {"plant": r"energy reliability", "reg": [], "names": [r"chesterfield energy reliability", r"\bcerc\b"], "q": ["Chesterfield Energy"]},
    {"plant": r"^chesterfield power", "reg": [], "names": [r"chesterfield power"], "q": ["Chesterfield Power"]},
    {"plant": r"cumberland", "reg": [], "names": [r"cumberland energy"], "q": ["Cumberland Energy"]},
    {"plant": r"nrg data", "reg": [], "names": [r"\bnrg\b"], "q": ["NRG"]},
    {"plant": r"wise innovation", "reg": [], "names": [r"wise innovation"], "q": ["Wise Innovation"]},
]

# Leads from the plan (Known leads): projects GEM lacks or knows under another name.
LEADS = [
    {"key": "excursion", "name": "Excursion Generating I and II (Fluvanna)", "reg": [], "names": [r"excursion"], "q": ["Excursion"]},
    {"key": "tallmadge", "name": "Tallmadge Power and Takanock (Strasburg)", "reg": [], "names": [r"tallmadge", r"takanock"], "q": ["Tallmadge", "Takanock"]},
    {"key": "stack-danville", "name": "Stack Danville Gen Power 4", "reg": [], "names": [r"stack.*danville", r"danville.*gen"], "q": ["Stack", "Danville"]},
    {"key": "doswell", "name": "Doswell expansion (Hanover)", "reg": [], "names": [r"doswell"], "q": ["Doswell"]},
    {"key": "rappahannock", "name": "Rappahannock Electric Cooperative and Hyperscale Generation", "reg": [],
     "names": [r"rappahannock", r"hyperscale"], "q": ["Rappahannock", "Hyperscale"]},
    {"key": "possum-point", "name": "Possum Point unit 6 combined cycle uprate", "reg": [], "names": [r"possum point"], "q": ["Possum Point"]},
    {"key": "louisa-marsh-run", "name": "Louisa and Marsh Run (ODEC)", "reg": [], "names": [r"old dominion electric", r"marsh run", r"louisa gen"],
     "q": ["Marsh Run", "Old Dominion Electric"]},
    {"key": "tenaska-virginia", "name": "Tenaska Virginia", "reg": [], "names": [r"tenaska"], "q": ["Tenaska"]},
    {"key": "wolf-hills", "name": "Wolf Hills Energy", "reg": [], "names": [r"wolf hills"], "q": ["Wolf Hills"]},
    {"key": "digital-dulles", "name": "Digital Dulles (23 gas turbines proposed)", "reg": [], "names": [r"digital dulles"], "q": ["Digital Dulles"]},
    {"key": "valco2", "name": "VALCO2 Goochland", "reg": [], "names": [r"valco", r"goochland"], "q": ["VALCO"]},
    {"key": "charles-city-dc", "name": "Charles City County data center turbines", "reg": [], "names": [r"charles city"], "q": ["Charles City"]},
    {"key": "loudoun-energy-center", "name": "Loudoun Energy Center peaker", "reg": [], "names": [r"loudoun energy"], "q": ["Loudoun Energy"]},
    {"key": "peanut", "name": "Peanut LLC and Scout Development (weekly list)", "reg": [], "names": [r"peanut", r"scout development"],
     "q": ["Peanut", "Scout Development"]},
    {"key": "low-moor", "name": "Low Moor (EIA 3799) and Northern Neck (EIA 3800)", "reg": [], "names": [r"low moor", r"northern neck"],
     "q": ["Low Moor", "Northern Neck"]},
    {"key": "buchanan", "name": "Buchanan Generation (EIA 55738)", "reg": [], "names": [r"buchanan"], "q": ["Buchanan"]},
    {"key": "bremo", "name": "Bremo (gas after 2014)", "reg": [], "names": [r"bremo"], "q": ["Bremo"]},
]

# Owner name regex (GEM owner) to the facility-name regex it files permits under. Broad owners are held to
# the county of the plant they own.
OWNER_ALIASES = [
    (r"dominion|virginia electric", r"dominion|virginia electric", True),
    (r"appalachian power|american electric power|\baep\b", r"appalachian power|\baep\b", True),
    (r"old dominion electric|\bodec\b", r"old dominion electric", False),
    (r"tenaska", r"tenaska", False),
    (r"\bnrg\b", r"\bnrg\b", False),
    (r"ls power", r"ls power", False),
]

GENERIC = {"dominion", "appalachian", "virginia", "electric", "hybrid"}
POWER_NAME = re.compile(
    r"power|generat|energy|data ?cent|datacent|micro ?grid|turbine|engine|electric|cogen|peaking|\brice\b|combined cycle|"
    r"hyperscal|bitcoin|crypto|computing|compute|fuel cell|microsoft|vantage|\bmeta\b|google|amazon|oracle|equinix|\bqts\b|"
    r"cloud ?hq|cyrusone|digital|stack\b|compass|aligned|\bntt\b|sabey|tecfusion|databank|dominion|tenaska|\bnrg\b|"
    r"appalachian|utilit|expedition|excursion|tallmadge|takanock|peanut|scout dev", re.I)
POWER_DROP = re.compile(
    r"paper|ethanol|dairy|poultry|quarry|sand\b|gravel|asphalt|landfill|school|hospital|compressor station|plating|brewery|"
    r"hotel|church|clinic|nursing|bakery|packaging|plastics|meat|lumber|sawmill|truck|crushing|concrete|printing|"
    r"mill\b|veneer|furniture|university|college|prison|correctional|cement|lime\b|steel|chemical|tobacco|"
    r"cabinet|casket|wallboard|hardwood|mulch", re.I)
NAME_NOISE = re.compile(
    r"\b(power station|power plant|generating station|generating|generation|facility|station|energy center|energy|plant|power|"
    r"va|virginia|the|of|and|llc|inc|company|co|corp|corporation|combined|cycle|county|center|data|east|west|gen|"
    r"phase|campus|technology|park|power station)\b", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|\bgen\b|boiler|duct burner|hrsg|combined cycle|simple cycle|"
                       r"peaking|diesel|reciprocating|genset|microgrid|fuel cell|emergency", re.I)
MAKER = re.compile(r"model\b|caterpillar|cat g|wartsila|w[äa]rtsil[äa]|jenbacher|general electric|\bGE\b|siemens|solar turbines|"
                   r"mitsubishi|cummins|rolls[- ]royce|mtu\b|kohler|generac|waukesha|pratt|ansaldo|baker hughes|hitachi|bloom|"
                   r"titan \d|taurus|mars \d|lm ?\d{4}|g3520|g3516|smt-?\d+|7ea|7fa|7ha|6b\b|f-?class|h-?class", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|"
                      r"site address|facility address|street address|county,? virginia|\bVA 2[0-4][0-9]{3}\b", re.I)
PROJECT = re.compile(r"proposes|propose to|will consist|project (is|will|consists)|construction of|to construct|new (electric|power|generat)|"
                     r"install(ation)? of|modification|approved on|last amended", re.I)
FACILITY_LINE = re.compile(r"facility( name)?:|company( name)?:|applicant:|source name|permittee|\bre:|registration no|"
                           r"permit (no|number)|county,? virginia|operator|location:", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|due|approved|amended)\b.{0,60}"
                   r"(\d{1,2}/\d{1,2}/\d{2,4}|(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2},? \d{4})", re.I)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|sixteen|eighteen|twenty)\s+"
                   r"(?:[A-Za-z\-]+\s+){0,3}(engines?|turbines?|generators?|gensets?|units?)\b", re.I)
LATLON = re.compile(r"\b(3[6-9]\.\d{3,})[\s,;/°N-]{1,12}(7[5-9]\.\d{3,}|8[0-4]\.\d{3,})\b")
REG_NO = re.compile(r"\b(?:registration no\.?:?\s*|reg(?:istration)?\.? ?(?:no\.?|number):?\s*)(\d{5})\b", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating hours|"
                   r"limited to).{0,160}", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW)\b", re.I | re.S)
READ_FIRST = re.compile(r"permit|analysis|statement of basis|determination|application|technical|review|draft|final|summary|evaluation", re.I)
LOW_VALUE = re.compile(r"transmittal|letter|cover|presentation|hearing|comment", re.I)
SWEEP_DC = re.compile(r"data ?cent|datacent|hyperscal|cryptocurrenc|bitcoin|colocation|microgrid", re.I)
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")


def log(msg):
    print(f"[harvest-va] {msg}", file=sys.stderr, flush=True)


def words(text):
    t = NAME_NOISE.sub(" ", re.sub(r"\(.*?\)", " ", str(text or "")))
    return {w.lower() for w in re.split(r"[^A-Za-z]+", t) if len(w) >= 4}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")[:60] or "x"


def iso_date(s):
    """'10/07/2026', '2026-10-07T..' or a datetime to 2026-10-07, or ''."""
    if hasattr(s, "strftime"):
        return s.strftime("%Y-%m-%d")
    s = str(s or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(s):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " "))


def reg_of(number):
    """'74172-3' to '74172'; '' when the text is not a registration or application number."""
    m = re.match(r"\s*(\d{4,6})(?:-\d+)?\s*$", str(number or ""))
    return m.group(1) if m else ""


# ------------------------------------------------------------------- access ---

class Resp:
    def __init__(self, content, status=200, url="", headers=None):
        self.content, self.status_code, self.url, self.headers = content, status, url, headers or {}

    @property
    def text(self):
        return self.content.decode("utf-8", errors="replace")

    def json(self):
        return json.loads(self.content)


def is_doc(r):
    return r is not None and r.content[:8].startswith(PDF_OK)


class Net:
    """DEQ through curl_cffi chrome impersonation, Permit Transparency through a plain curl subprocess with a
    cookie jar, EPA and Wayback through requests, or saved sample pages when offline. Every give-up goes to
    fetch.py's give-up log through report_failure so access_audit.py retries it."""

    def __init__(self, offline=False, fixtures=None):
        self.offline = offline
        self.fix = Path(fixtures) if fixtures else FIXTURES
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA, "Accept": "*/*", "Accept-Language": "en-US,en;q=0.9"})
        self.cf = None
        self.jar = None
        self.calls, self.errors = 0, []

    def fixture(self, name, binary=False):
        p = self.fix / name if name else None
        if p is None or not p.exists():
            return None
        return p.read_bytes() if binary else p.read_text(encoding="utf-8")

    def _fail(self, url, err, quiet=False):
        self.errors.append(f"{url}: {err}")
        if not quiet:
            report_failure(url, str(err).split()[0] if err else "000", "harvester call failed")

    def deq(self, url, fixture=None, tries=3, quiet=False, timeout=120):
        """GET a www.deq.virginia.gov address (or any address) with chrome impersonation. Response or None."""
        if self.offline:
            b = self.fixture(fixture, binary=True)
            return Resp(b, url=url) if b is not None else None
        try:
            from curl_cffi import requests as cr
        except ImportError:
            cr = None
        err = ""
        for attempt in range(tries):
            self.calls += 1
            try:
                if cr is not None:
                    if self.cf is None:
                        self.cf = cr.Session(impersonate="chrome")
                    r = self.cf.get(url, timeout=timeout, allow_redirects=True)
                else:
                    r = self.s.get(url, timeout=timeout)
                if r.status_code == 200:
                    return Resp(r.content, 200, str(r.url), dict(r.headers))
                err = str(r.status_code)
                if r.status_code in (401, 403, 404) and attempt >= 1:
                    break
            except Exception as e:  # noqa: BLE001 curl_cffi and requests raise different classes
                err = "000 " + str(e)[:100]
            time.sleep(2 * (attempt + 1))
        self._fail(url, err, quiet)
        return None

    def plain(self, url, fixture=None, method="GET", params=None, json_body=None, tries=3, quiet=False, timeout=120):
        """requests with retries (EPA, Wayback). Response or None."""
        if self.offline:
            b = self.fixture(fixture, binary=True)
            return Resp(b, url=url) if b is not None else None
        err = ""
        for attempt in range(tries):
            self.calls += 1
            try:
                r = self.s.request(method, url, params=params, json=json_body, timeout=timeout)
                if r.status_code == 200:
                    return Resp(r.content, 200, r.url, dict(r.headers))
                err = str(r.status_code)
                if r.status_code in (401, 403, 404, 429) and attempt >= 1:
                    break
            except requests.RequestException as e:
                err = "000 " + str(e)[:100]
            time.sleep(2 * (attempt + 1))
        self._fail(url, err, quiet)
        return None

    def json(self, url, fixture=None, **kw):
        r = self.plain(url, fixture, **kw)
        try:
            return r.json() if r is not None else None
        except ValueError:
            self.errors.append(f"{url}: not JSON")
            return None

    def doc(self, url, quiet=False):
        """A document download: chrome impersonation for DEQ, requests elsewhere (Wayback). Response or None."""
        if self.offline:
            return None
        if "deq.virginia.gov" in url:
            return self.deq(url, tries=2, quiet=quiet, timeout=300)
        return self.plain(url, tries=2, quiet=quiet, timeout=300)

    def pv(self, params, fixture=None):
        """POST /Permit/SearchDatatable with a cookie jar from /Permit/Search through plain curl. Parsed JSON or None.
        `params` is a list of (key, value) pairs."""
        if self.offline:
            t = self.fixture(fixture)
            return json.loads(t) if t else None
        if self.jar is None:
            self.jar = tempfile.mkstemp(suffix=".jar")[1]
            self.calls += 1
            subprocess.run(["curl", "-sL", "--compressed", "-A", CHROME_UA, "-c", self.jar, "-b", self.jar,
                            PV + "/Permit/Search", "-o", "/dev/null"], capture_output=True, timeout=120)
        cmd = ["curl", "-s", "--compressed", "-A", CHROME_UA, "-b", self.jar, "-X", "POST", PV + "/Permit/SearchDatatable"]
        for k, v in params:
            cmd += ["--data-urlencode", f"{k}={v}"]
        for attempt in range(3):
            self.calls += 1
            try:
                out = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
                return json.loads(out)
            except (ValueError, subprocess.SubprocessError, OSError):
                time.sleep(2 * (attempt + 1))
        self._fail(PV + "/Permit/SearchDatatable", "000 no JSON from curl")
        return None


# ------------------------------------------------------------------- parsers ---

def table_rows(page):
    """[(cells_html, [text, ...])] for each <tr> with <td> cells."""
    out = []
    for tr in re.findall(r"<tr\b.*?</tr>", page, flags=re.S | re.I):
        tds = re.findall(r"<td\b[^>]*>(.*?)</td>", tr, flags=re.S | re.I)
        if tds:
            out.append((tds, [text_of(x) for x in tds]))
    return out


def county_of(cell):
    """'Russell Co.' / 'Richmond City' / 'Montgomery County' to ('Russell', 'Russell County' form kept as county)."""
    c = clean_ws(cell)
    c = re.sub(r"\s+Co\.?$", "", c)
    c = re.sub(r"\s+County$", "", c)
    return c


def parse_issued_table(page, base=DEQ):
    """The DEQ issued-permit tables (data centers and Title V) to rows: name, number, reg, date, program, county,
    office, url. The program column is absent in the Title V table."""
    heads = [text_of(x).lower() for x in re.findall(r"<th\b[^>]*>(.*?)</th>", page, flags=re.S | re.I)]
    has_program = any("program" in h for h in heads)
    rows = []
    for tds, cells in table_rows(page):
        if len(cells) < 5:
            continue
        a = re.search(r'<a\b[^>]*href="([^"]+)"', tds[1], flags=re.I)
        number = cells[1]
        i = 2
        row = {"name": cells[0], "number": number, "reg": reg_of(number), "date": iso_date(cells[i]),
               "program": cells[3] if has_program else "", "county": county_of(cells[4 if has_program else 3]),
               "office": cells[5 if has_program else 4] if len(cells) > (5 if has_program else 4) else "",
               "url": urljoin(base, html.unescape(a.group(1))) if a else ""}
        if row["name"] and row["number"]:
            rows.append(row)
    return rows


def find_xlsx_link(air_html, base=DEQ):
    """The weekly active applications xlsx link, read from the air permits page's own anchor."""
    for m in re.finditer(r"<a\b[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", air_html or "", flags=re.S | re.I):
        if re.search(r"active air permit applications", text_of(m.group(2)), re.I):
            return urljoin(base, html.unescape(m.group(1)))
    return ""


def find_link(page, pattern, base=DEQ):
    for m in re.finditer(r"<a\b[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", page or "", flags=re.S | re.I):
        if re.search(pattern, text_of(m.group(2)), re.I):
            return urljoin(base, html.unescape(m.group(1)))
    return ""


def parse_xlsx(content):
    """(as_of, rows) from the weekly active applications workbook. Row 1 is a title with the date; the header is the
    row that holds 'Facility Name'."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    ws = wb.active
    data = list(ws.iter_rows(values_only=True))
    as_of, head, start = "", None, 0
    for i, r in enumerate(data):
        cells = [clean_ws(c) for c in r]
        if i < 3:
            m = re.search(r"as of\s+(\d{1,2}/\d{1,2}/\d{4})", " ".join(cells), re.I)
            if m:
                as_of = iso_date(m.group(1))
        if any(c.lower() == "facility name" for c in cells):
            head, start = [c.lower() for c in cells], i + 1
            break
    if head is None:
        return as_of, []

    def col(*names):
        for n in names:
            for j, h in enumerate(head):
                if n in h:
                    return j
        return None

    ix = {"name": col("facility name"), "reg": col("registration"), "app": col("application number"), "region": col("region"),
          "county": col("county"), "type": col("permit type"), "received": col("received"), "naics": col("naics primary code"),
          "naics_d": col("naics primary desc"), "sic": col("sic primary code"), "sic_d": col("sic primary desc"),
          "product": col("principal product")}
    rows = []
    for r in data[start:]:
        def g(k):
            j = ix[k]
            return clean_ws(r[j]) if j is not None and j < len(r) and r[j] is not None else ""
        if not g("name"):
            continue
        rec = {k: g(k) for k in ix}
        rec["received"] = iso_date(r[ix["received"]]) if ix["received"] is not None and ix["received"] < len(r) else ""
        rec["reg"] = re.sub(r"\.0$", "", rec["reg"])
        rec["app"] = re.sub(r"\.0$", "", rec["app"])
        if rec["reg"] and rec["app"] and "-" not in rec["app"]:
            rec["app"] = f"{rec['reg']}-{rec['app']}"
        rows.append(rec)
    return as_of, rows


def parse_project_page(page, base=DEQ):
    """(title, [doc]) from a DEQ project page: every showpublisheddocument anchor, with the date cell that follows."""
    # The first h1 on a DEQ page is the site banner ("Virginia DEQ"); a banner title would fold every project page
    # into one facility, so the page's own heading or the <title> before the "|" is used.
    heads = [text_of(x) for x in re.findall(r"<h1\b[^>]*>(.*?)</h1>", page, flags=re.S | re.I)]
    m = re.search(r"<title>(.*?)</title>", page, flags=re.S | re.I)
    heads.append(re.sub(r"\s*\|.*$", "", text_of(m.group(1))) if m else "")
    title = next((x for x in heads if x and not re.fullmatch(r"(virginia )?deq|virginia department of environmental quality", x, re.I)), "")
    docs, seen = [], set()
    for tr in re.findall(r"<tr\b.*?</tr>", page, flags=re.S | re.I):
        a = re.search(r'<a\b[^>]*href="([^"]*showpublisheddocument[^"]*)"[^>]*>(.*?)</a>', tr, flags=re.S | re.I)
        if not a:
            continue
        url = urljoin(base, html.unescape(a.group(1)))
        tds = [text_of(x) for x in re.findall(r"<td\b[^>]*>(.*?)</td>", tr, flags=re.S | re.I)]
        date = tds[1] if len(tds) > 1 else ""
        if url not in seen:
            seen.add(url)
            docs.append({"name": text_of(a.group(2)) or "document", "url": url, "date": date})
    for a in re.finditer(r'<a\b[^>]*href="([^"]*showpublisheddocument[^"]*)"[^>]*>(.*?)</a>', page, flags=re.S | re.I):
        url = urljoin(base, html.unescape(a.group(1)))
        if url not in seen:
            seen.add(url)
            docs.append({"name": text_of(a.group(2)) or "document", "url": url, "date": ""})
    return title, docs


def parse_project_links(page, base=DEQ):
    """Project page links on the controversial permits list: [(title, url)]."""
    out, seen = [], set()
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page or "", flags=re.S | re.I):
        href = html.unescape(m.group(1))
        if re.search(r"/(controversial-permits|topics-of-interest)/[a-z0-9\-]+$", href):
            url = urljoin(base, href)
            if url not in seen:
                seen.add(url)
                out.append((text_of(m.group(2)), url))
    return out


def parse_notices(page, base=DEQ):
    """The notice event table to [{title, url, start, end}]."""
    out = []
    for tr in re.findall(r"<tr\b.*?</tr>", page or "", flags=re.S | re.I):
        a = re.search(r'<a\b[^>]*href="([^"]*Calendar/Event/[^"]+)"', tr, flags=re.I)
        if not a:
            continue
        title = text_of(re.search(r"<a\b[^>]*Calendar/Event/[^>]*>(.*?)</a>", tr, flags=re.S | re.I).group(1))
        times = re.findall(r"<time\b[^>]*>(.*?)</time>", tr, flags=re.S | re.I)
        out.append({"title": title, "url": urljoin(base, html.unescape(a.group(1))),
                    "start": iso_date(times[0]) if times else "", "end": iso_date(times[1]) if len(times) > 1 else ""})
    return out


def is_interstitial(page):
    return bool(re.search(r"http-equiv=\"refresh\"[^>]*bm-verify", page or "", re.I)) or "bm-verify" in (page or "")[:3000]


def parse_event_page(page):
    """Facts from a notice event page: the schema.org Event JSON, or the visible text."""
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', page or "", flags=re.S)
    if m:
        try:
            j = json.loads(m.group(1))
            return {"title": j.get("name", ""), "start": iso_date(j.get("startDate")), "end": iso_date(j.get("endDate")),
                    "place": ((j.get("location") or {}).get("address") or ""), "text": text_of(j.get("description") or "")}
        except ValueError:
            pass
    return {"title": "", "start": "", "end": "", "place": "", "text": text_of(page)[:1500]}


def pv_rows(j):
    """Permit Transparency datatable JSON to slim rows."""
    out = []
    for r in (j or {}).get("data") or []:
        out.append({"id": r.get("id"), "application": r.get("applicationNumber") or "", "permit": r.get("permitNumber") or "",
                    "applicant": clean_ws(r.get("applicantName")), "facility": clean_ws(r.get("facility")),
                    "status": r.get("status") or "", "permit_status": r.get("permitStatus") or "", "type": r.get("permitType") or "",
                    "locality": clean_ws(r.get("locality")), "received": iso_date(r.get("applicationReceivedDate")),
                    "program": r.get("programType") or "", "agency": r.get("agency") or ""})
    return out


def echo_facilities(rows):
    facs = {}
    for r in rows or []:
        if "PORTABLE" in str(r.get("AIRStreet") or "").upper():
            continue
        sid = r.get("SourceID") or slug(r.get("AIRName"))
        f = facs.setdefault(f"echo-{sid}", new_fac(f"echo-{sid}", clean_ws(r.get("AIRName")), "EPA ECHO"))
        f["county"] = county_of(clean_ws(r.get("AIRCounty")).title())
        f["city"] = clean_ws(r.get("AIRCity")).title()
        f["address"] = clean_ws(r.get("AIRStreet"))
        f["codes"] = [c for c in (r.get("FacSICCodes"), r.get("AIRNAICS")) if c]
        f["hint"] = f"ECHO source {sid}; SIC {r.get('FacSICDescs') or ''}"
        f["lat"], f["lon"] = r.get("FacLat"), r.get("FacLong")
        f["links"].append({"kind": "ECHO facility", "number": "",
                           "url": f"https://echo.epa.gov/detailed-facility-report?fid={r.get('RegistryID')}"})
        f["found_by"] = ["EPA ECHO list"]
    return facs


def rblc_facilities(results):
    out = {}
    for r in results or []:
        k = r.get("rblcPermitGuid") or slug(r.get("rblcFacilityName"))
        out[k] = {"facility": clean_ws(r.get("rblcFacilityName")), "authority": clean_ws(r.get("rblcPermittingAuthority")),
                  "issued": r.get("rblcPermitIssuanceDateFormatted") or "", "processes": [clean_ws(x) for x in r.get("rblcProcesses") or []][:8],
                  "permit_guid": r.get("rblcPermitGuid") or ""}
    return list(out.values())


# ---------------------------------------------------------------- facilities ---

def new_fac(key, name, source):
    return {"key": key, "name": name, "source": source, "company": "", "county": "", "city": "", "address": "", "reg": "",
            "codes": [], "found_by": [], "permits": [], "docs": [], "hint": "", "links": [], "collection": "",
            "applications": [], "lat": None, "lon": None, "activities": [], "dc_row": False}


def fac_text(f):
    return " | ".join(x for x in (f["name"], f["county"], f.get("hint", "")) if x).lower()


def is_power(f):
    """A power or data center look: a data center table row, a power-like name not on the drop list, or SIC 7374 /
    NAICS 518210 / 221112."""
    if f.get("dc_row"):
        return True
    if any(re.search(r"7374|518210|221112|4911", str(c)) for c in f.get("codes", [])):
        return not (POWER_DROP.search(f["name"]) and not SWEEP_DC.search(f["name"]))
    if POWER_DROP.search(f["name"]) and not SWEEP_DC.search(f["name"]):
        return False
    return bool(POWER_NAME.search(f"{f['name']} {f.get('hint', '')[:200]}"))


def merge_into(facs, f):
    """Add a facility, or fold it into one with the same registration or upper-case name."""
    for g in facs.values():
        same = (f["reg"] and f["reg"] == g["reg"]) or (f["name"] and f["name"].strip().upper() == g["name"].strip().upper())
        if same:
            for k in ("reg", "county", "city", "address", "hint"):
                g[k] = g[k] or f[k]
            g["dc_row"] = g["dc_row"] or f["dc_row"]
            g["codes"] = sorted(set(g["codes"]) | set(f["codes"]))
            g["found_by"] += [x for x in f["found_by"] if x not in g["found_by"]]
            g["permits"] += [p for p in f["permits"] if p not in g["permits"]]
            g["docs"] += [d for d in f["docs"] if d["url"] not in {x["url"] for x in g["docs"]}]
            g["links"] += [x for x in f["links"] if x not in g["links"]]
            g["applications"] += [a for a in f["applications"] if a not in g["applications"]]
            g["lat"] = g["lat"] or f["lat"]
            g["lon"] = g["lon"] or f["lon"]
            return g
    facs[f["key"]] = f
    return f


def issued_facilities(rows, label, codes):
    """One facility per registration number, one permit and one document per row."""
    facs = {}
    for r in rows:
        key = f"reg-{r['reg']}" if r["reg"] else f"name-{slug(r['name'])}"
        f = facs.setdefault(key, new_fac(key, r["name"], "DEQ issued permits"))
        f["reg"] = r["reg"]
        f["county"] = f["county"] or r["county"]
        f["codes"] = sorted(set(f["codes"]) | set(codes))
        f["dc_row"] = f["dc_row"] or label == "data center table"
        f["found_by"] = [f"DEQ {label}"] if f"DEQ {label}" not in f["found_by"] else f["found_by"]
        f["permits"].append({"number": r["number"], "type": r["program"], "status": "issued", "step": f"issued {r['date']}".strip(),
                             "comment_ends": ""})
        if r["url"]:
            f["docs"].append({"number": r["number"], "name": f"permit {r['number']}" + (f" ({r['program']})" if r["program"] else ""),
                              "type": r["program"] or "Title V permit", "date": r["date"], "url": r["url"], "how": f"DEQ {label}",
                              "office": r["office"]})
    return facs


def application_facilities(rows, as_of):
    facs = {}
    for r in rows:
        key = f"reg-{r['reg']}" if reg_of(r["reg"]) else f"name-{slug(r['name'])}"
        f = facs.setdefault(key, new_fac(key, r["name"], "DEQ active applications"))
        f["reg"] = reg_of(r["reg"])
        f["county"] = f["county"] or county_of(r["county"])
        if r["sic"] and r["sic"] not in " ".join(f["codes"]):
            f["codes"].append(f"SIC {r['sic']}")
        if r["naics"] and r["naics"] not in " ".join(f["codes"]):
            f["codes"].append(f"NAICS {r['naics']}")
        f["hint"] = f["hint"] or f"{r['product']}; {r['sic_d']}"[:200]
        f["found_by"] = ["DEQ active applications"]
        f["applications"].append({"number": r["app"], "type": r["type"], "received": r["received"], "region": r["region"],
                                  "source": f"DEQ active applications as of {as_of}" if as_of else "DEQ active applications"})
        f["permits"].append({"number": r["app"], "type": r["type"], "status": "application", "step": f"received {r['received']}".strip(),
                             "comment_ends": ""})
    return facs


def pv_into(facs, rows, found_by):
    """Attach Permit Transparency rows to the facility with the same registration, or add a facility."""
    for r in rows:
        reg = reg_of(r["application"].split("-")[0]) or reg_of(r["permit"].split("-")[0])
        name = r["facility"] or r["applicant"]
        key = f"reg-{reg}" if reg else f"pv-{r['id']}"
        f = new_fac(key, name, "Virginia Permit Transparency")
        f["reg"] = reg
        f["county"] = county_of(r["locality"])
        f["found_by"] = [found_by]
        f["hint"] = f"applicant {r['applicant']}" if r["applicant"] else ""
        f["applications"].append({"number": r["application"], "type": r["type"], "received": r["received"], "region": "",
                                  "source": "Virginia Permit Transparency", "status": r["status"]})
        f["links"].append({"kind": "Permit Transparency record", "number": r["application"],
                           "url": f"{PV}/Permit/Details/{r['id']}"})
        merge_into(facs, f)


def project_facility(slug_key, title, url, docs):
    f = new_fac(f"proj-{slug_key}", title or slug_key, "DEQ project page")
    f["found_by"] = ["DEQ project page"]
    f["links"].append({"kind": "DEQ project page", "number": "", "url": url})
    for d in docs:
        f["docs"].append({"number": "", "name": d["name"], "type": "Project document", "date": iso_date(d["date"]) or d["date"],
                          "url": d["url"], "how": "DEQ project page"})
    return f


def notice_facilities(items):
    facs = {}
    for it in items:
        name = re.sub(r"\s*\((public notice|public hearing|public meeting)\)\s*$", "", it["title"], flags=re.I)
        k = f"notice-{slug(name)}"
        f = facs.setdefault(k, new_fac(k, name, "DEQ public notices"))
        f["found_by"] = ["DEQ air public notices"]
        f["permits"].append({"number": "", "type": "", "status": "public notice", "step": f"notice {it['start']}".strip(),
                             "comment_ends": it["end"]})
        f["links"].append({"kind": "DEQ notice event", "number": "", "url": it["url"]})
    return facs


# ------------------------------------------------------------------ matching ---

def known_for(plant):
    n = plant["name"].lower()
    for k in KNOWN:
        if re.search(k["plant"], n):
            return k
    return None


def match(plant, facs):
    """[(facility, how)]: hand-checked registrations and names first, then name words plus county for a plant with no
    hand-checked entry."""
    k = known_for(plant)
    out = []
    for f in facs:
        t = fac_text(f)
        if k and f["reg"] and f["reg"] in k["reg"]:
            out.append((f, "checked by hand (registration number)"))
        elif k and any(re.search(p, t) for p in k["names"]):
            out.append((f, "matched by a hand-checked name, check it is this plant"))
        elif not k and plant["name_words"] - GENERIC and not re.search(r"\birp\b", plant["name"], re.I) \
                and plant["name_words"] <= words(f["name"]) and is_power(f) \
                and (not plant["county"] or not f["county"] or norm_county(plant["county"]) == norm_county(f["county"])):
            out.append((f, "matched by name and county, check it is this plant"))
    return out


def match_lead(lead, facs):
    return [f for f in facs if (f["reg"] and f["reg"] in lead.get("reg", []))
            or any(re.search(p, fac_text(f)) for p in lead["names"])]


def owner_match(owner, f, counties):
    """Is facility f filed under a GEM plant's owner? Broad owners (Dominion, Appalachian) must also share a county
    with one of the owner's plants."""
    o = owner.lower()
    fn = f["name"].lower()
    for own_re, fac_re, broad in OWNER_ALIASES:
        if re.search(own_re, o) and re.search(fac_re, fn):
            return not broad or not f["county"] or norm_county(f["county"]) in {norm_county(c) for c in counties}
    ow = words(owner)
    return bool(ow) and len(ow) <= 3 and ow <= words(f["name"]) and any(len(w) >= 6 for w in ow)


# ---------------------------------------------------------------- documents ---

def pdf_text(path, pages=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(pages)] if pages else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def docx_text(path):
    try:
        import docx
        d = docx.Document(str(path))
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    except Exception:  # noqa: BLE001 a damaged or odd file
        return ""


def ocr_text(path, pages=6):
    """OCR a scanned PDF (first pages): pdftoppm, then tesseract. '' when the tools are missing."""
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        return ""
    base = path.with_suffix("")
    try:
        subprocess.run(["pdftoppm", "-r", "200", "-l", str(pages), "-png", str(path), str(base) + "_p"], capture_output=True, timeout=300)
        out = []
        for img in sorted(path.parent.glob(base.name + "_p*.png")):
            out.append(subprocess.run(["tesseract", str(img), "-", "--psm", "6"], capture_output=True, text=True, timeout=300).stdout)
            img.unlink()
        return "\n".join(out)
    except (subprocess.SubprocessError, OSError):
        return ""


def download(net, url, path):
    """Download a document. A server that answers with an HTML page falls back to the newest saved copy at the
    Wayback Machine. Returns a state sentence."""
    if net.offline:
        return "offline, not downloaded"
    r = net.doc(url)
    state = "downloaded"
    if not is_doc(r):
        if r is not None:
            report_failure(url, "200", "not a PDF or Word file (HTML or other body)")
        wb = wayback_url(url)
        r2 = net.doc(wb, quiet=True) if wb else None
        if not is_doc(r2):
            return "not downloaded" if r is None else "not a document (the server sent a web page); no saved copy found"
        r, state = r2, "downloaded from a saved copy at the Wayback Machine (" + wb + ")"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.content)
    log_download(path, url, f"harvest_permits: {state}")
    return state


def unit_facts(text):
    """Engine and turbine groups with a per-unit electrical size: '24 x 2,485 ekW = 59.64 MW (per-unit size and count
    read from the equipment list; check against the permit)'."""
    flat = re.sub(r"\s+", " ", text)
    out = []
    for m in UNITS.finditer(flat):
        n, desc, size, unit = int(m.group(1)), clean_ws(m.group(2)), m.group(3).replace(",", ""), m.group(4).lower()
        try:
            v = float(size)
        except ValueError:
            continue
        mw = n * v / 1000 if unit in ("ekw", "kwe", "kw") else n * v
        line = f"{n} units, {desc[:110]}, {m.group(3)} {m.group(4)} each: about {mw:,.1f} MW in total"
        if line not in out:
            out.append(line)
    return out[:6]


def doc_facts(text):
    return {
        "ids": sorted({m for m in re.findall(r"\b\d{5}-\d{1,3}\b", text)})[:8],
        "registration": sorted(set(REG_NO.findall(text)))[:3],
        "facility": pick(text, FACILITY_LINE, 6),
        "project": pick(text, PROJECT, 6),
        "equipment": pick(text, EQUIPMENT, 10),
        "counts": [m.group(0) for m in COUNT.finditer(text)][:8],
        "units_total": unit_facts(text),
        "makers": pick(text, MAKER, 8),
        "sizes": pick(text, SIZE, 10),
        "fuel": pick(text, FUEL, 5),
        "limits": [clean_ws(m.group(0)) for m in LIMIT.finditer(re.sub(r"\s+", " ", text))][:6],
        "dates": pick(text, DATES, 8),
        "location": pick(text, LOCATION, 8),
        "coords": [f"{a}, -{b.lstrip('-')}" for a, b in LATLON.findall(text)][:3],
    }


def doc_path(out_dir, f, d):
    folder = f["reg"] or slug(f["key"])
    stem = slug(d.get("number") or Path(d["name"]).stem)
    m = re.search(r"showpublisheddocument/(\d+)", d["url"])
    ext = ".pdf"
    return out_dir / "docs" / folder / f"{stem}_{m.group(1) if m else slug(d['name'])[:30]}{ext}"


def read_doc(net, out_dir, f, d, pages=None, ocr_pages=6):
    """Download one document (kept on disk, reused next run), extract its text and keep the facts."""
    path = doc_path(out_dir, f, d)
    txt = path.with_suffix(".txt")
    state = "saved (from an earlier run)" if path.exists() else download(net, d["url"], path)
    d["file"] = str(path.relative_to(REPO)) if path.exists() else ""
    text = ""
    if path.exists():
        head = path.read_bytes()[:4]
        text = docx_text(path) if head[:2] == b"PK" else pdf_text(path, pages)
        if head[:2] != b"PK" and len(text.strip()) < 200:
            ocr = ocr_text(path, ocr_pages)
            if len(ocr.strip()) > len(text.strip()):
                text, state = ocr, state + ", read by OCR (a scan; check figures against the page)"
        txt.write_text(text, encoding="utf-8")
    d["state"] = state if text.strip() or not d["file"] else state + ", no text found (a scan or an unreadable file; open the link)"
    d["facts"] = doc_facts(text) if text.strip() else {}
    return text


def rank_docs(docs):
    """Permits, analyses and applications first, comments and letters last, newest first within each."""
    def key(d):
        n = d.get("type", "") + " " + d.get("name", "")
        return (bool(LOW_VALUE.search(n)), not READ_FIRST.search(n), "".join(chr(255 - ord(c)) for c in (d.get("date") or "0")))
    return sorted(docs, key=key)


# ------------------------------------------------------------------ outputs ---

def fac_block(f, how=None):
    where = ", ".join(x for x in (f["city"], f"{f['county']}" if f["county"] else "") if x)
    L = [f"- {f['name']} ({where or 'place not shown'}; {f['source']}" + (f", registration {f['reg']}" if f["reg"] else "") + ")"]
    if f["address"]:
        L.append(f"    - address: {f['address']}")
    if f["codes"]:
        L.append(f"    - industry codes: {', '.join(f['codes'])}")
    if f.get("hint"):
        L.append(f"    - the record says: {f['hint'][:300]}")
    for p in f["permits"]:
        L.append(f"    - permit or application: {p['number'] or 'number not shown'}, {p['type'] or 'type not shown'}, {p['status']}"
                 + (f", {p['step']}" if p["step"] else "") + (f", comments end {p['comment_ends']}" if p["comment_ends"] else ""))
    for a in f["applications"]:
        L.append(f"    - application {a['number']}: {a['type'] or 'type not shown'}, received {a['received'] or 'date not shown'} ({a['source']})")
    for x in f["links"]:
        L.append(f"    - page: {x['kind']}: {x['url']}")
    if f["found_by"]:
        L.append(f"    - found by: {'; '.join(f['found_by'])}")
    for d in f["docs"]:
        L.append(f"    - document ({d.get('state', 'not read')}, {d['date'] or 'date not shown'}): {d['name']}: {d['url'] or 'link not shown'}")
        fa = d.get("facts") or {}
        for key, label in (("ids", "permit numbers"), ("registration", "registration"), ("facility", "facility"), ("project", "project"),
                           ("equipment", "equipment"), ("counts", "count"), ("units_total", "units and total"),
                           ("makers", "maker or model"), ("sizes", "size"), ("fuel", "fuel"), ("limits", "limit"),
                           ("dates", "date"), ("location", "site address or location"), ("coords", "coordinates")):
            for line in fa.get(key, []):
                L.append(f"        - {label}: {line}")
    if how:
        L.insert(0, f"Matched: {how}.")
    return L


def write_index(path, plant, matched, extra):
    L = [f"# Virginia air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the DEQ issued permit tables (data centers and Title V), the weekly active applications workbook, DEQ project pages and "
         "public notices, Virginia Permit Transparency, EPA ECHO and the EPA RBLC. A DEQ permit address (/home/showpublisheddocument/...) "
         "needs no sign-in and is citable as it stands; fetch.py and url_verifier.py read it. The documents and their text are saved under "
         "work/permits/docs/.", "", f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(plant['statuses'])}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not matched:
        L += ["No DEQ facility matched this plant. That does not mean it has no permits: it may be filed under the owner, a contractor or "
              "another site name, or it may be only a planning entry with no site. Check _unmatched.md, _owners.md and _leads.md in this "
              "folder, and search Permit Transparency by the owner's name. Permits older than the data center and Title V tables go to a "
              "public records request to DEQ.", ""]
    elif not any(f["docs"] for f, _ in matched):
        L += ["The matched facilities have no documents online. Older permits need a public records request to DEQ.", ""]
    for f, how in matched:
        L += fac_block(f, how) + [""]
    for e in extra:
        L += [e, ""]
    path.write_text("\n".join(L), encoding="utf-8")


def slim(f):
    """A facility as facilities.json and index.json keep it: no full document text."""
    return {"key": f["key"], "name": f["name"], "source": f["source"], "company": f["company"], "county": f["county"],
            "city": f["city"], "address": f["address"], "codes": f["codes"], "hint": f.get("hint", ""), "reg": f["reg"],
            "srn": f["reg"], "ai": f["reg"], "lat": f["lat"], "lon": f["lon"], "found_by": f["found_by"],
            "collection": f["collection"], "activities": f["activities"][:40], "links": f["links"], "permits": f["permits"],
            "applications": f["applications"], "dc_row": f["dc_row"],
            "docs": [{k: d[k] for k in ("number", "name", "type", "date", "url", "state", "file", "facts", "how", "office") if k in d}
                     for d in f["docs"]]}


# ------------------------------------------------------------------- plants ---

def load_plants(args=None, csv_path=None):
    """Virginia plants in the scoped export, plus the unfiltered export's extra Virginia plants (coal and biomass
    sides are kept so a conversion or a shared site is still matched)."""
    frames = []
    for p in (csv_path or CSV, Path(CSV).parent / "gem_export_gogpt.csv"):
        if p and Path(p).exists():
            frames.append(pd.read_csv(p, low_memory=False, encoding="utf-8-sig"))
        if csv_path:
            break
    plants, seen = [], set()
    wanted = set(args.only.split(",")) if args is not None and getattr(args, "only", None) else None
    for csv in frames:
        csv = csv[csv["State/Province"] == "Virginia"]
        for pid, rows in csv.groupby("GEM location ID", sort=False):
            if pid in seen or (wanted is not None and pid not in wanted):
                continue
            seen.add(pid)
            r = rows.iloc[0]
            city = r.get("City") if isinstance(r.get("City"), str) else ""
            county = r.get("Local area (taluk, county)")
            lat, lon = r.get("Latitude"), r.get("Longitude")
            owners = []
            for o in rows.get("Owner(s)", pd.Series(dtype=str)).dropna().astype(str):
                for part in o.split(";"):
                    nm = clean_ws(re.sub(r"\[.*?\]", "", part))
                    if nm and nm not in owners:
                        owners.append(nm)
            plants.append({"id": pid, "name": r["Plant name"], "city": city,
                           "county": norm_county(county).title() if isinstance(county, str) else "",
                           "lat": float(lat) if pd.notna(lat) else None, "lon": float(lon) if pd.notna(lon) else None,
                           "statuses": sorted(set(rows["Status"].astype(str))), "name_words": words(r["Plant name"]),
                           "other_names": [x for x in re.split(r"[;|]", str(r.get("Other Name(s)") or "")) if x.strip() and x != "nan"],
                           "owners": owners})
    return plants


def read_echo(net):
    """ECHO facilities for SIC 4911, 4931 and 7374 in Virginia, filtered locally. The answer is either the facility
    list itself or a QueryID to read through get_qid pages."""
    rows, seen = [], set()
    for sic in ECHO_SICS:
        j = net.json(f"{ECHO}.get_facilities", f"echo_{sic}.json", params={"output": "JSON", "p_st": "VA", "p_sic": sic, "p_act": "Y"})
        res = (j or {}).get("Results") or {}
        fac = res.get("Facilities")
        if res.get("QueryID") and not net.offline and len(fac or []) < int(res.get("QueryRows") or 0):
            fac = list(fac or [])
            for page in range(2 if fac else 1, 30):
                jj = net.json(f"{ECHO}.get_qid", params={"output": "JSON", "qid": res["QueryID"], "pageno": page, "qcolumns": ECHO_COLS})
                got = ((jj or {}).get("Results") or {}).get("Facilities") or []
                fac += got
                if len(got) < 100:
                    break
        for r in fac or []:
            if sic in str(r.get("FacSICCodes") or "") and r.get("SourceID") not in seen:
                seen.add(r.get("SourceID"))
                rows.append(r)
    return rows


def read_rblc(net):
    out = []
    for kw in RBLC_KEYWORDS:
        j = net.json(RBLC_API, "rblc_turbine.json" if kw == "turbine" else "", method="POST",
                     json_body={"keywords": kw, "state": "VA"}, quiet=True)
        out += rblc_facilities((j or {}).get("results"))
    seen, uniq = set(), []
    for x in out:
        if x["permit_guid"] not in seen:
            seen.add(x["permit_guid"])
            uniq.append(x)
    return uniq


def pv_search(net, term=None, fixture=None):
    """Permit Transparency air permits at DEQ, one search. Pages of 500 until every filtered row is read. Returns
    (rows, total_matching)."""
    rows, start, total = [], 0, 0
    for _ in range(6):
        params = [("draw", "1"), ("start", str(start)), ("length", "500"), ("agencyIds[]", "3"), ("programTypeIds[]", "1")]
        if term:
            params.append(("primarySearch", term))
        j = net.pv(params, fixture)
        if not j:
            break
        got = pv_rows(j)
        rows += got
        total = j.get("recordsFiltered", len(rows))
        start += 500
        if not got or len(rows) >= total:
            break
    return rows, total


# --------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default="us-va", help="scope folder name (default us-va)")
    ap.add_argument("--batch", help="batch folder, e.g. batches/us-va (its basename is the scope)")
    ap.add_argument("--only", "--plants", dest="only", help="comma-separated GEM location IDs; reads only their matched facilities' documents")
    ap.add_argument("--limit", type=int, default=None, help="read at most this many documents in all (a smoke test)")
    ap.add_argument("--dry-run", action="store_true", help="read the lists, match, print counts and planned downloads; write nothing")
    ap.add_argument("--leads", default="all", help="comma-separated lead keys, 'all' or 'none'")
    ap.add_argument("--no-notices", action="store_true")
    ap.add_argument("--no-epa", action="store_true", help="skip ECHO and the RBLC")
    ap.add_argument("--epa", action="store_true", help="read ECHO and the RBLC even with --only")
    ap.add_argument("--no-pv", action="store_true", help="skip Virginia Permit Transparency")
    ap.add_argument("--offline", action="store_true", help="read the saved sample pages in tests/fixtures/harvest_va/, no network")
    ap.add_argument("--fixtures", help="another folder of saved sample pages")
    ap.add_argument("--docs-per-facility", type=int, default=30)
    ap.add_argument("--pages", type=int, default=None, help="read only the first pages of each document")
    ap.add_argument("--ocr-pages", type=int, default=6)
    args = ap.parse_args()
    scope = Path(args.batch).name if args.batch else args.scope

    out_dir = harvest_out(scope) if not args.dry_run else REPO / "scopes" / scope / "work" / "permits"
    hv_dir = REPO / "batches" / scope / "harvest"
    plants = load_plants(args)
    stamp = time.strftime("%Y-%m-%d")
    net = Net(args.offline, args.fixtures)
    leads = [] if args.leads == "none" else [x for x in LEADS if args.leads == "all" or x["key"] in args.leads.split(",")]
    facs = {}

    # 1. DEQ lists
    air = net.deq(AIR_PAGE, "air.html")
    air_html = air.text if air else ""
    dc = net.deq(DC_PAGE, "dc.html")
    dc_rows = parse_issued_table(dc.text) if dc else []
    tv_url = find_link(air_html, r"title v", DEQ) or TV_PAGE
    tv = net.deq(tv_url if not net.offline else TV_PAGE, "tv.html", quiet=True)
    tv_rows = parse_issued_table(tv.text) if tv else []
    if not tv_rows and tv_url != TV_PAGE:  # the air page's own link may be a redirect shell; the shortcuts address holds the table
        tv = net.deq(TV_PAGE, "tv.html")
        tv_rows = parse_issued_table(tv.text) if tv else []
    xl_url = find_xlsx_link(air_html)
    xl = net.deq(xl_url, "active.xlsx") if (xl_url or net.offline) else None
    as_of, app_rows = parse_xlsx(xl.content) if xl else ("", [])
    log(f"DEQ: {len(dc_rows)} data center rows, {len(tv_rows)} Title V rows, {len(app_rows)} active applications (as of {as_of or '?'})")
    for f in issued_facilities(dc_rows, "data center table", ["DEQ data center table"]).values():
        merge_into(facs, f)
    for f in issued_facilities(tv_rows, "Title V table", ["DEQ Title V"]).values():
        merge_into(facs, f)
    for f in application_facilities(app_rows, as_of).values():
        merge_into(facs, f)

    # 2. project pages
    proj_log = []
    pages = list(PROJECT_PAGES)
    cont = net.deq(CONTROVERSIAL_PAGE, "controversial.html")
    if cont:
        have = {u for _, u in pages}
        for title, url in parse_project_links(cont.text):
            if url not in have and (POWER_NAME.search(title) and not POWER_DROP.search(title)):
                pages.append((slug(title), url))
                have.add(url)
    for key, url in pages:
        r = net.deq(url, f"{key}.html")
        if not r:
            proj_log.append((key, url, "", 0))
            continue
        title, docs = parse_project_page(r.text, url)
        proj_log.append((key, url, title, len(docs)))
        merge_into(facs, project_facility(key, title, url, docs))
    log(f"DEQ project pages: {len(proj_log)} read")

    # 3. notices
    notices, event_log = [], []
    if not args.no_notices:
        nr = net.deq(NOTICE_PAGE, "notices.html")
        notices = parse_notices(nr.text) if nr else []
        power_notices = [n for n in notices if POWER_NAME.search(n["title"]) and not POWER_DROP.search(n["title"])]
        for f in notice_facilities(power_notices).values():
            merge_into(facs, f)
        log(f"DEQ notices: {len(notices)} events, {len(power_notices)} power-like")
        if notices:
            event_log = try_event_page(net, (power_notices or notices)[0], args.dry_run)

    # 4. Permit Transparency
    pv_log = {}
    if not args.no_pv and not args.dry_run:
        rows, total = pv_search(net, None, "pv_all.json")
        pv_log["all air"] = {"rows": len(rows), "matching": total, "earliest": min((r["received"] for r in rows if r["received"]), default="")}
        pv_into(facs, rows, "Permit Transparency air list")
        terms = []
        for p in plants:
            k = known_for(p)
            for q in (k["q"] if k else [sorted(p["name_words"], key=len, reverse=True)[0].title()] if p["name_words"] else []):
                if q not in terms:
                    terms.append(q)
        if not args.only:  # a one-plant run searches that plant only
            for ld in leads:
                terms += [q for q in ld["q"] if q not in terms]
            for p in plants:
                terms += [o for o in p["owners"][:2] if o not in terms and len(o) > 4]
            terms += [t for t in DC_TERMS if t not in terms]
        for t in terms:
            rows, total = pv_search(net, t, f"pv_{slug(t)}.json")
            pv_log[t] = {"rows": len(rows), "matching": total, "earliest": min((r["received"] for r in rows if r["received"]), default="")}
            pv_into(facs, rows, f"Permit Transparency search '{t}'")
        log(f"Permit Transparency: {len(pv_log)} searches")

    # 5. EPA
    echo, rblc = [], []
    if (not args.no_epa and not args.only and not args.dry_run) or args.epa:
        echo = read_echo(net)
        for f in echo_facilities(echo).values():
            merge_into(facs, f)
        rblc = read_rblc(net)
        log(f"EPA: {len(echo)} ECHO facilities (SIC {', '.join(ECHO_SICS)}), {len(rblc)} RBLC permits")

    allf = list(facs.values())
    matches = {p["id"]: match(p, allf) for p in plants}
    lead_hits = {ld["key"]: match_lead(ld, allf) for ld in leads}
    owner_hits = {}
    for p in plants:
        for o in p["owners"]:
            counties = [q["county"] for q in plants if o in q["owners"] and q["county"]]
            hits = [f for f in allf if is_power(f) and owner_match(o, f, counties) and f["key"] not in {m["key"] for m, _ in matches[p["id"]]}]
            if hits:
                owner_hits.setdefault(o, {f["key"]: f for f in hits}).update({f["key"]: f for f in hits})
    matched_keys = {f["key"] for ms in matches.values() for f, _ in ms} | {f["key"] for v in lead_hits.values() for f in v}
    owner_keys = {k for v in owner_hits.values() for k in v}
    if args.only:  # one plant: read its matched facilities (and nothing else)
        read_keys = {f["key"] for ms in matches.values() for f, _ in ms}
    else:
        read_keys = matched_keys | owner_keys | {f["key"] for f in allf if f["dc_row"] or (is_power(f) and f["docs"])}
    power = [f for f in allf if f["key"] in matched_keys or f["key"] in owner_keys or is_power(f)]
    unmatched = [f for f in power if f["key"] not in matched_keys and f["key"] not in owner_keys]
    planned = [(f, d) for f in allf if f["key"] in read_keys for d in rank_docs(f["docs"])[:args.docs_per_facility]]
    log(f"{len(plants)} plants, {len(allf)} facilities, {len(power)} power-like, {len(matched_keys)} matched, {len(unmatched)} unmatched, "
        f"{len(planned)} documents planned")

    if args.dry_run:
        for p in plants:
            for f, how in matches[p["id"]] or [(new_fac("", "no match", ""), "")]:
                print(f"{p['id']}\t{p['name']}\t{f['name']}\t{f['key']}\t{how}")
        for ld in leads:
            for f in lead_hits[ld["key"]] or [new_fac("", "no match", "")]:
                print(f"LEAD {ld['key']}\t{ld['name']}\t{f['name']}\t{f['key']}")
        print(f"PLANNED DOWNLOADS {len(planned)}; UNMATCHED power-like {len(unmatched)}")
        return

    # 6. read documents
    read_n = 0
    for f in [x for x in allf if x["key"] in read_keys]:
        f["docs"] = rank_docs(f["docs"])
        for n, d in enumerate(f["docs"]):
            if n >= args.docs_per_facility:
                d["state"] = "not read (cap)"
            elif args.limit is not None and read_n >= args.limit:
                d["state"] = "not read (--limit)"
            elif "facts" not in d and d["url"]:
                read_doc(net, out_dir, f, d, pages=args.pages, ocr_pages=args.ocr_pages)
                read_n += 1
        log(f"{f['name']}: {min(len(f['docs']), args.docs_per_facility)} of {len(f['docs'])} documents")
        if args.limit is not None and read_n >= args.limit:
            break

    harvested = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with (out_dir / "harvest_log.jsonl").open("a", encoding="utf-8") as logf:
        for p in plants:
            ms = matches[p["id"]]
            extra = []
            for o in p["owners"]:
                for f in owner_hits.get(o, {}).values():
                    extra.append(f"Same owner ({o}): {f['name']} ({f['county'] or 'county not shown'}), registration {f['reg'] or 'not shown'}. See _owners.md.")
            write_index(out_dir / f"{p['id']}.md", p, ms, extra[:12])
            (out_dir / f"{p['id']}.json").write_text(json.dumps(
                {"plant": {k2: p[k2] for k2 in ("id", "name", "city", "county", "statuses", "lat", "lon", "owners")},
                 "facilities": [{**slim(f), "how": how} for f, how in ms]}, indent=1), encoding="utf-8")
            logf.write(json.dumps({"ts": harvested, "plant": p["id"], "name": p["name"],
                                   "facilities": [{"name": f["name"], "key": f["key"], "how": how,
                                                   "docs": {d["name"]: d.get("state", "not read") for d in f["docs"]}} for f, how in ms]}) + "\n")
    if args.only:
        log(f"done ({read_n} documents read); the aggregate files are written by a full run")
        return

    write_aggregates(out_dir, hv_dir, plants, leads, matches, lead_hits, owner_hits, unmatched, power, matched_keys, dc_rows, tv_rows,
                     app_rows, as_of, proj_log, notices, event_log, pv_log, echo, rblc, net, stamp, harvested, xl_url)
    log("done")


def try_event_page(net, notice, dry_run=False):
    """One notice event page: curl_cffi first (chrome impersonation), then fetch.py --render. A page that is still the
    Akamai interstitial is a recorded give-up. Returns log lines."""
    notes = []
    if net.offline:
        r = net.deq(notice["url"], "event.html")
        page = r.text if r else ""
        return [f"event page read offline: {parse_event_page(page)['title']}" if page and not is_interstitial(page)
                else "event page is the interstitial (offline sample)"]
    r = net.deq(notice["url"], quiet=True)
    page = r.text if r else ""
    if page and not is_interstitial(page):
        return [f"event page read through chrome impersonation: {parse_event_page(page)['title']}"]
    notes.append("chrome impersonation got the Akamai interstitial (meta refresh with bm-verify)" if page else "chrome impersonation got no page")
    if dry_run:
        return notes
    try:
        out = subprocess.run([sys.executable, str(REPO / "scripts" / "fetch.py"), notice["url"], "--render", "--head", "3000"],
                             capture_output=True, text=True, timeout=240).stdout
    except (subprocess.SubprocessError, OSError):
        out = ""
    if out and not is_interstitial(out) and len(out.strip()) > 400:
        notes.append("fetch.py --render read the event page")
        return notes
    notes.append("fetch.py --render still blocked")
    report_failure(notice["url"], "200", "DEQ notice event page behind an Akamai interstitial; chrome impersonation and --render both blocked")
    return notes


def write_aggregates(out_dir, hv_dir, plants, leads, matches, lead_hits, owner_hits, unmatched, power, matched_keys, dc_rows, tv_rows,
                     app_rows, as_of, proj_log, notices, event_log, pv_log, echo, rblc, net, stamp, harvested, xl_url):
    hv_dir.mkdir(parents=True, exist_ok=True)
    L = ["# Virginia leads: projects GEM lacks or knows under another name", "",
         "Each lead is searched by name in the DEQ tables, the weekly applications list and Permit Transparency. No hit does not mean no "
         "permit: it may be filed under a developer, a contractor or an LLC; search the owner's name and check the SCC and county records.", ""]
    for ld in leads:
        hits = lead_hits[ld["key"]]
        L += [f"## {ld['name']}", ""]
        L += [x for f in hits for x in fac_block(f)] if hits else ["No facility matched."]
        L.append("")
    (out_dir / "_leads.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = ["# Facilities filed under an owner of a GEM Virginia plant", "",
         "Matched by the owner's name (Dominion and Appalachian Power only where the county agrees). A permit here may be a plant GEM already "
         "has under another name, a unit GEM lacks, or an unrelated site.", ""]
    for o, hits in sorted(owner_hits.items()):
        L += [f"## {o}", ""]
        L += [x for f in hits.values() for x in fac_block(f)] + [""]
    if not owner_hits:
        L.append("None this run.")
    (out_dir / "_owners.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = ["# Virginia facilities that look like power or data center sites but match no GEM plant or lead", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only; 20 MW in the EU and UK).", ""]
    for f in sorted(unmatched, key=lambda f: f["name"].lower()):
        L += fac_block(f) + [""]
    if not unmatched:
        L.append("None this run.")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# DEQ Issued Air Permits for Data Centers, read {stamp}", "", f"{len(dc_rows)} rows. Source: {DC_PAGE}", ""]
    L += [f"- {r['name']}, {r['number']}, {r['date'] or 'date not shown'}, {r['program']}, {r['county']}, {r['office']}: {r['url']}" for r in dc_rows]
    (out_dir / "_dc_rows.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# DEQ Active Air Permit Applications as of {as_of or 'a date not shown'}, read {stamp}", "", f"{len(app_rows)} rows. Source: {xl_url}", ""]
    for r in app_rows:
        flag = " (power-like or data center)" if is_power({"name": r["name"], "hint": r["product"], "codes": [f"SIC {r['sic']}", f"NAICS {r['naics']}"],
                                                         "dc_row": False}) else ""
        L.append(f"- {r['name']}, registration {r['reg']}, application {r['app']}, {r['type']}, received {r['received']}, {r['county']}, "
                 f"{r['region']}, SIC {r['sic']} {r['sic_d']}{flag}")
    (out_dir / "_active_applications.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# DEQ project pages read {stamp}", ""]
    L += [f"- {title or key}: {url} ({n} documents)" for key, url, title, n in proj_log]
    (out_dir / "_project_pages.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# Virginia Permit Transparency searches {stamp}", "",
         f"Source: {PV}/Permit/SearchDatatable, DEQ (agency 3), air (program 1). It lists open applications and permits closed in the last 30 days "
         "when probed, so it is a cross-check on the weekly list, not the record. The earliest application received date shows how far back each search reaches.", ""]
    for t, v in pv_log.items():
        L.append(f"- {t}: {v['rows']} rows read of {v['matching']} matching, earliest received {v['earliest'] or 'none'}")
    (out_dir / "_permit_transparency.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# DEQ air public notices read {stamp}", "", f"{len(notices)} events. Source: {NOTICE_PAGE}", ""]
    L += [f"- {n['title']}: {n['start']} to {n['end']}: {n['url']}" for n in notices if POWER_NAME.search(n["title"])]
    L += ["", "Event page reads:"] + [f"- {x}" for x in event_log]
    (out_dir / "_notices.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    L = [f"# EPA records {stamp}", "", f"## EPA ECHO Virginia facilities with SIC {', '.join(ECHO_SICS)}, a cross-check list", ""]
    L += [f"- {r.get('AIRName')} ({r.get('AIRCity')}, {r.get('AIRCounty')}; source {r.get('SourceID')}; SIC {r.get('FacSICCodes')})" for r in echo
          if "PORTABLE" not in str(r.get("AIRStreet") or "").upper()]
    (out_dir / "_epa.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    L = [f"# EPA RBLC permits in Virginia {stamp}", "", f"From the RBLC keyword search ({RBLC}), keywords {', '.join(RBLC_KEYWORDS)}, state VA. "
         "The RBLC lists permits that set a best available control limit; it is a lead list, not the permit record.", ""]
    for x in rblc:
        L.append(f"- {x['facility']} ({x['authority']}), issued {x['issued'] or 'date not shown'}: {'; '.join(x['processes'][:4])}")
    (out_dir / "_rblc.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    index = {"harvested": harvested, "dc_rows": len(dc_rows), "title_v_rows": len(tv_rows), "active_applications": len(app_rows),
             "active_applications_as_of": as_of, "pv_reach": pv_log, "notice_rows": len(notices), "echo_facilities": len(echo),
             "rblc_permits": len(rblc),
             "plants": {p["id"]: {"name": p["name"], "facilities": [{"key": f["key"], "name": f["name"], "how": how}
                                                                    for f, how in matches[p["id"]]]} for p in plants},
             "leads": {ld["key"]: [f["key"] for f in lead_hits[ld["key"]]] for ld in leads},
             "owners": {o: list(v) for o, v in owner_hits.items()},
             "unmatched": [f["key"] for f in unmatched], "facilities": {f["key"]: slim(f) for f in power}, "errors": net.errors}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({
        "harvested": harvested, "matches": index["plants"], "leads": index["leads"], "owners": index["owners"],
        "unmatched": [slim(f) for f in unmatched], "matched": [slim(f) for f in power if f["key"] in matched_keys]}, indent=1), encoding="utf-8")

    S = [f"# Virginia air permit harvest, {stamp}", "",
         f"DEQ: {len(dc_rows)} data center rows, {len(tv_rows)} Title V rows, {len(app_rows)} active applications as of {as_of or '?'}. "
         f"Notices: {len(notices)}. EPA: {len(echo)} ECHO facilities, {len(rblc)} RBLC permits. Power-like: {len(power)}. "
         f"Matched: {len(matched_keys)}. Unmatched: {len(unmatched)}.", "", f"Calls: {net.calls}.", ""]
    if net.errors:
        S += ["Calls that failed (retry before concluding anything):", ""] + [f"- {e}" for e in net.errors[:40]] + [""]
    S += ["## Matches per GEM plant", ""]
    for p in plants:
        ms = matches[p["id"]]
        S.append(f"- {p['name']} ({p['id']}): " + ("; ".join(f"{f['name']} ({f['key']}, {how})" for f, how in ms) if ms else "no facility matched"))
    S += ["", "## Leads", ""]
    for ld in leads:
        S.append(f"- {ld['name']}: " + ("; ".join(f"{f['name']} ({f['key']})" for f in lead_hits[ld['key']]) or "nothing matched"))
    S += ["", "## Unmatched power-like facilities", ""]
    S += [f"- {f['name']} ({f['county'] or '?'}; {f['source']})" for f in sorted(unmatched, key=lambda f: f["name"].lower())]
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
