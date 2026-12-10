"""
Harvest Ohio air permits before a research sweep.

Ohio's air permit authority is the Ohio EPA Division of Air Pollution Control and its district offices and local air agencies
(Cleveland, Toledo, Dayton, Hamilton County, Akron, Canton, Portage County). Every agency's permit file is in one public
document system, the Ohio EPA eDocument Search (probed 2026-12-10, notes in scopes/us-oh/plan.md):

  1. edochome.aspx on h14221.hylandcloudgov.com/PublicPortal (Hyland OnBase), linked from epa.ohio.gov/help-center/edocument-search.
     No sign-in, no bot wall. It is an ASP.NET form: select the document type "Permit" (a postback), set Program = AIR PERMIT and
     a date range, press Search. A result row is "entity - Permit - Long Term - date - AIR PERMIT - county - facility ID -
     category - permit action - permit number - document id" and its address is ViewDocument.aspx?docid=<id>, which serves the
     PDF to a plain request. Page size 600 is a postback away, and the Next postback pages through longer lists. A search
     that matches more than 2000 documents is cut off by the system, so the date range is split in halves until each part fits.
     The categories are APPROVAL OR ACKNOWLEDGEMENT (the issued permit), DRAFT FOR PUBLIC COMMENT, PRELIMINARY PROPOSED PERMIT,
     PROPOSED PERMIT, EXEMPTION and CORRESPONDENCE (cover letters and notices).
  2. The Ohio EPA public notice search (ebiz.epa.ohio.gov/Notices) now sits behind an OHID sign-in (a person's account); the
     eDocument "draft for public comment" rows carry the same notices, so nothing is lost. Recorded as a wall in coverage.json.
  3. EPA ECHO (air_rest_services, SIC 4911, 4931 and 7374 in Ohio) as a cross-check and a source of coordinates.

Steps: list every air permit document since --since by month (statewide); fold the rows into one facility per Ohio EPA facility
ID; match each facility to the GEM plants by name, to the leads (data center operators and developers named in the plan) and
flag the power-like and data-center-like ones; download and read the draft, proposed and issued permits of the matched and
flagged facilities (a few each, issued and newest first); pull out units, makers, models, kW and MW sizes, fuels, hour limits,
dates and place. Documents are saved under scopes/us-oh/work/permits/docs/<facility>/ and logged with log_download.

Output in scopes/us-oh/work/permits/: <GEM location id>.md and .json, _leads.md, _owners.md, _unmatched.md (power-like facilities
with no GEM match; data_center_fleets.py reads it), _notices.md (drafts out for comment), _applications.md, _epa.md, index.json.
batches/us-oh/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and harvest_summary.md.

    python scopes/us-oh/harvest_permits.py --batch batches/us-oh               # everything since 2024
    python scopes/us-oh/harvest_permits.py --since 2026-11-01 --no-docs         # one month, lists only
    python scopes/us-oh/harvest_permits.py --only L100001083753 --limit 3       # one plant
    python scopes/us-oh/harvest_permits.py --dry-run
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, merge_facts, norm_county,  # noqa: E402
                         pick, report_failure, sentences, wayback_url)

SCOPE = "us-oh"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
EDOC = "https://h14221.hylandcloudgov.com/PublicPortal/edochome.aspx"
EDOC_DOC = "https://h14221.hylandcloudgov.com/PublicPortal/ViewDocument.aspx?docid="
DOCTYPE_PERMIT = "111,144,145"
P = "ctl00$search$KeywordPanel1$"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
FROM_YEAR = 2024
MAX_RESULTS = 2000

LEADS = {"new-albany-gas-for-data-centers": ["Will-Power", "WILL POWER", "NEO ", "PowerConneX", "PCX", "EdgeConneX", "Socrates", "Williams"],
         "portsmouth-powered-land": ["Portsmouth Gas", "Powered Land", "Piketon", "Pike County"],
         "hamden-energy": ["Hamden Energy"], "juliet-energy": ["Juliet Energy"], "flint-grid": ["Flint Grid"],
         "clear-mountain": ["Clear Mountain"], "bloom-fuel-cells": ["Bloom Energy", "Bloom"],
         "amazon-campuses": ["CMH0", "CMH1", "CMH2", "Amazon Data", "Amazon Web"], "google-ohio": ["Google"],
         "meta-ohio": ["Meta Platforms", "Facebook"], "microsoft-ohio": ["Microsoft"], "stack-infrastructure": ["Stack Infrastructure"],
         "qts": ["QTS"], "cyrusone": ["CyrusOne"], "vantage": ["Vantage Data"], "compass": ["Compass Datacenters", "Compass Data"],
         "applied-digital": ["Applied Digital"], "oracle-openai": ["Oracle", "OpenAI", "Stargate"], "cologix": ["Cologix"]}
OWNERS = ["Ohio Power", "AEP Ohio", "Appalachian Power", "Dayton Power", "AES Ohio", "Duke Energy Ohio", "FirstEnergy", "Ohio Edison",
          "Toledo Edison", "Cleveland Electric", "American Municipal Power", "Buckeye Power", "Walleye Power", "Vistra", "Luminant",
          "Talen", "Constellation", "Calpine", "NRG", "Long Ridge", "Hanging Rock", "CPV", "Lightstone", "Carroll County Energy",
          "Middletown Energy", "Dynegy", "Energy Harbor", "Lordstown", "Ohio Valley Electric"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|data ?cent|hyperscal|compute|"
                        r"server|cloud|colocation|crypto|bitcoin|microgrid|peaker|campus|fuel cell|\bAEP\b|\bCMH\d", re.I)
DC_NAME = re.compile(r"data ?cent|campus|cloud|hyperscal|compute|colocation|crypto|bitcoin|server|\bCMH\d{2,3}\b|\bCLE\d|\bCVG\d|"
                     r"\bDAY\d|\bCOL\d|amazon|aws|google|meta platforms|microsoft|\bqts\b|vantage|cyrusone|stack infra|compass data|"
                     r"edgeconnex|cologix|ntt|digital realty|sabey|applied digital|corescientific|oracle|openai|\bnew albany\b", re.I)
POWER_DROP = re.compile(r"midstream|compressor|receipt|regulator|field station|production facility|pipeline|transmission lp|landfill|hospital|school|university|asphalt|concrete|ready mix|rock|gravel|sand\b|quarry|mine\b|mining|"
                        r"brick|cement|mortuary|crematory|funeral|dry clean|printing|bakery|well pad|wellpad|tank battery|"
                        r"preparation plant|coal prep|water (company|treatment)|sewer|asbestos|demolition|renovation|"
                        r"meter station|valve|church|golf|farm|dairy|elevator|nursing", re.I)
GEN_EQUIP = re.compile(r"turbine|engine|generator|\bGEN\b|boiler|fuel cell", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|natural gas[- ]fired|gas[- ]fired|diesel|emergency (generator|engine)|fuel cell|solid oxide", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)\s*(ekW|kWe|kW|MWe|MW)\b", re.I | re.S)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|twenty)\s+"
                   r"(\([\d]+\)\s+)?(emergency |standby |diesel |natural gas[- ]fired |combustion )*"
                   r"(turbines?|engines?|generators?|gensets?|boilers?|fuel cells?)\b", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating "
                   r"hours|limited to|rolling 12)", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|approved|amended)\b"
                   r".{0,60}\b(20[12]\d)\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|township|parcel", re.I)
LATLON = re.compile(r"\b(39\.\d{3,}|4[0-2]\.\d{3,}|38\.[4-9]\d{2,})[\s,;/°N-]{1,12}-?(8[0-4]\.\d{3,})\b")
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")
CATEGORY_RANK = {"DRAFT FOR PUBLIC COMMENT": 0, "PROPOSED PERMIT": 1, "PRELIMINARY PROPOSED PERMIT": 1,
                 "APPROVAL OR ACKNOWLEDGEMENT": 2, "DENIAL OR REVOCATION OR NON-APPROVAL": 3, "EXEMPTION": 4, "CORRESPONDENCE": 5}
CATEGORY_STATUS = {"DRAFT FOR PUBLIC COMMENT": "draft out for comment", "PROPOSED PERMIT": "proposed", "PRELIMINARY PROPOSED PERMIT": "preliminary proposed",
                   "APPROVAL OR ACKNOWLEDGEMENT": "issued", "DENIAL OR REVOCATION OR NON-APPROVAL": "denied or revoked", "EXEMPTION": "exempt", "CORRESPONDENCE": "correspondence"}


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]


def iso_date(s):
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", s or "")
    if m:
        y = int(m.group(3))
        return f"{2000 + y if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s or "")
    return m.group(0) if m else ""


def us_date(iso):
    return f"{iso[5:7]}/{iso[8:10]}/{iso[:4]}"


# ---------------------------------------------------------------- parsers ---

ROW = re.compile(r"^(?P<name>.*?) - Permit - (?P<term>Long|Short) Term - (?P<date>\d{1,2}/\d{1,2}/\d{4}) - (?P<program>[^-]+?) - "
                 r"(?P<county>[^-]+?) - (?P<fid>[0-9A-Za-z]{6,12}) - (?P<category>[A-Z /-]+?) - (?P<action>[^-]*?) - "
                 r"(?P<number>\S*) - (?P<docid>\d+)$")


def parse_hit(label):
    """One result label to {name, date, program, county, facility_id, category, action, permit_no, docid}, or None.
    The label keeps its double spaces: an empty field shows as ' -  - ' and the pattern needs them."""
    m = ROW.match(html.unescape(label or "").replace("\xa0", " ").strip())
    if not m:
        return None
    return {"name": clean_ws(m.group("name")), "date": iso_date(m.group("date")), "program": m.group("program").strip(),
            "county": m.group("county").strip().title(), "facility_id": m.group("fid"), "category": m.group("category").strip(),
            "action": m.group("action").strip(), "permit_no": m.group("number").strip(), "docid": m.group("docid")}


def parse_results(page):
    """A results page: (hits, matching count stated, 'more than the maximum' flag, current page, total pages)."""
    hits = []
    for docid, label in re.findall(r"popup\(&#39;ViewDocument\.aspx\?docid=(\d+)&#39;[^>]*>([^<]*)</a>", page or ""):
        h = parse_hit(label)
        if h:
            hits.append(h)
        else:
            hits.append({"unparsed": clean_ws(html.unescape(label)), "docid": docid})
    count = re.search(r"Search returned (\d+) matching documents", page or "")
    over = "more than the maximum allowed results" in (page or "")
    cur = re.search(r'DocHitList_CurrentPageNum"[^>]*value="(\d+)"', page or "") or re.search(r'name="[^"]*CurrentPageNum" type="text" value="(\d+)"', page or "")
    tot = re.search(r"of (\d+)&nbsp;", page or "")
    return hits, int(count.group(1)) if count else len(hits), over, int(cur.group(1)) if cur else 1, int(tot.group(1)) if tot else 1


def hidden_fields(page):
    d = {}
    for m in re.finditer(r"<input[^>]*type=\"hidden\"[^>]*>", page or ""):
        n = re.search(r'name="([^"]*)"', m.group(0))
        v = re.search(r'value="([^"]*)"', m.group(0))
        if n:
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def parse_echo(data):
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

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "generating", "county", "solar", "ohio",
           "valley", "campus"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|energy facility|energy center|energy project|energy park|plant|power facility|power generation facility)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
    n = re.sub(r"\s*\((oh|ohio)\)", "", n, flags=re.I)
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


# Facility names Ohio EPA files a plant under, which differ from the GEM plant name (hand-checked 2026-12-10 from the first month of
# eDocument rows). A GEM plant id maps to name patterns tested against the facility name.
FACILITY_NAMES = {
    "L100000104100": [r"bay ?shore"],
    "L100000104108": [r"hamilton.{0,30}(municipal|electric)"],
    "L100000104113": [r"miami fort"],
    "L100000401548": [r"darby (power|station|generat|energy)"],
    "L100000401630": [r"troy energy"],
    "L100000401633": [r"waterford (energy|power|station|generat)"],
    "L100000401702": [r"fremont (energy|power)"],
    "L100000401708": [r"dresden (energy|power|generat|station)"],
    "L100000401755": [r"greenville (electric|generat|power)"],
    "L100000401756": [r"mone (plant|station|generat|power)", r"robert p\.? mone"],
    "L100000401773": [r"carroll county energy"],
    "L100000401820": [r"lordstown|clean energy future"],
    "L100000401877": [r"madison (generating|power|energy)"],
    "L100000401880": [r"woodsdale"],
    "L100000401889": [r"hanging rock"],
    "L100000401891": [r"washington (power|energy)"],
    "L100000402035": [r"tait (electric|station|generat|power)"],
    "L100000402151": [r"middletown energy"],
    "L100000402177": [r"oregon clean"],
    "L100000402249": [r"richland (power|energy|stryker)"],
    "L100000402255": [r"rolling hills"],
    "L100000402305": [r"west lorain"],
    "L100000402362": [r"dicks creek"],
    "L100000402395": [r"cadiz (power|energy|plant)"],
    "L100000402406": [r"guernsey (power|station|energy|generat)"],
    "L100000402409": [r"long ridge"],
    "L100000402431": [r"south field"],
    "L100000407413": [r"middletown coke"],
    "L100000408878": [r"trumbull energy"],
    "L100000409217": [r"haverhill"],
    "L100000409224": [r"arcelor"],
    "L100001023662": [r"ohio state university.{0,20}(chp|cogen|energy)"],
    "L100001046579": [r"powerconnex.{0,20}(new albany )?(i|1|ii|2)\b"],
    "L100001046650": [r"socrates north"],
    "L100001046651": [r"socrates south"],
    "L100001046658": [r"bluegrass (power|energy|generat|station)"],
    "L100001048117": [r"millersport"],
    "L100001048132": [r"cpv oregon|oregon energy center"],
    "L100001062752": [r"chestnut run"],
    "L100001080986": [r"ashville"],
    "L100001080987": [r"apollo (power|energy|generat)"],
    "L100001083721": [r"cpv walker|walker energy"],
    "L100001083723": [r"oregon energy park"],
    "L100001083725": [r"new albany 3|powerconnex.{0,20}3"],
    "L100001083751": [r"edgeconnex.{0,30}new albany north|new albany north"],
    "L100001083753": [r"\bneo (power|generat|energy|data)", r"will-power"],
    "L100001083782": [r"fairfield energy"],
    "L100001083783": [r"portsmouth|powered land|piketon"],
    "L100001083797": [r"amazon.{0,40}hilliard|hilliard.{0,40}amazon"],
}


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Ohio"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]), "owner": clean_ws(str(r.get("Owner(s)", "") or "")),
                    "county": norm_county(str(r.get("Local area (taluk, county)", "") or "")), "city": clean_ws(str(r.get("City", "") or ""))})
    return out


def power_like(fac):
    n = fac.get("name") or ""
    if POWER_DROP.search(n) and not re.search(r"power|energy|electric|generat|turbine|data ?cent|campus", n, re.I):
        return False
    return bool(POWER_NAME.search(n) or DC_NAME.search(n) or "4911" in " ".join(fac.get("codes") or [])
                or any(GEN_EQUIP.search(e) for e in fac.get("equipment") or []))


def match(fac, plants):
    """(plants matched, leads matched, owners matched). A name match is a lead for the researcher to confirm."""
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"]) or any(re.search(x, text, re.I) for x in FACILITY_NAMES.get(p["id"], []))]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower().strip(), text) for n in names)]
    mo = [o for o in OWNERS if term_in(o.lower(), text)]
    return mp, ml, mo


# ------------------------------------------------------------------- net ---

class Net:
    """The eDocument form through one requests session; ECHO JSON; PDFs by download."""

    def __init__(self, offline=False):
        self.offline = offline
        self.calls = 0
        self.failed = []
        self.s = requests.Session()
        self.s.headers["User-Agent"] = CHROME_UA

    def _post(self, data, timeout=300):
        for i in range(3):
            try:
                r = self.s.post(EDOC, data=data, timeout=timeout)
                if r.status_code == 200:
                    return r.text
            except requests.RequestException as e:
                log(f"eDocument post: {str(e)[:80]}")
            time.sleep(4 * (i + 1))
        self.failed.append("eDocument post")
        report_failure(EDOC, "000", "eDocument search post failed three times")
        return None

    def search(self, extra, doc_type=DOCTYPE_PERMIT, page_size="600"):
        """Run one search; return (hits, total count, over-the-limit flag). All pages are read; None when the form failed."""
        if self.offline:
            return None
        self.calls += 1
        try:
            page = self.s.get(EDOC, timeout=90).text
        except requests.RequestException as e:
            log(f"eDocument form: {str(e)[:80]}")
            report_failure(EDOC, "000", "eDocument search form did not load")
            return None
        d = hidden_fields(page)
        d.update({"__EVENTTARGET": "ctl00$search$ddlDocType", "ctl00$search$ddlDocType": doc_type})
        page = self._post(d)
        if page is None:
            return None
        d = hidden_fields(page)
        d.update({"ctl00$search$ddlDocType": doc_type, "ctl00$search$btnSearch": "Search"})
        d.update(extra)
        page = self._post(d)
        if page is None:
            return None
        hits, total, over, cur, pages = parse_results(page)
        if total > 10:
            d = hidden_fields(page)
            d.update({"ctl00$search$ddlDocType": doc_type, "__EVENTTARGET": "ctl00$results$DocHitList$DocHitList_CurrentPageSize",
                      "ctl00$results$DocHitList$DocHitList_CurrentPageSize": page_size, "ctl00$results$DocHitList$DocHitList_CurrentPageNum": "1"})
            d.update(extra)
            page = self._post(d)
            if page is None:
                return hits, total, over
            hits, total2, over, cur, pages = parse_results(page)
        while cur < pages:
            d = hidden_fields(page)
            d.update({"ctl00$search$ddlDocType": doc_type, "__EVENTTARGET": "ctl00$results$DocHitList$lnkNextPage",
                      "ctl00$results$DocHitList$DocHitList_CurrentPageSize": page_size,
                      "ctl00$results$DocHitList$DocHitList_CurrentPageNum": str(cur)})
            d.update(extra)
            page = self._post(d)
            if page is None:
                break
            more, _t, _o, cur2, pages = parse_results(page)
            if cur2 <= cur:
                break
            hits += more
            cur = cur2
        return hits, total, over

    def air_window(self, start, end):
        """Every air permit document dated start..end (ISO dates); a window the system cuts off is split in halves."""
        extra = {P + "txtFrom": us_date(start), P + "txtTo": us_date(end), P + "ddlOp_0_1_109_1": "Equal",
                 P + "ddlValue_0_1_109_1": "AIR PERMIT"}
        got = self.search(extra)
        if got is None:
            return None
        hits, total, over = got
        if over and start < end:
            a = dt.date.fromisoformat(start)
            b = dt.date.fromisoformat(end)
            mid = (a + (b - a) / 2).isoformat()
            nxt = (dt.date.fromisoformat(mid) + dt.timedelta(days=1)).isoformat()
            left, right = self.air_window(start, mid), self.air_window(nxt, end)
            if left is None or right is None:
                return None
            return left + right
        if over:
            log(f"{start}: more than {MAX_RESULTS} documents on one day; the system shows only the first {MAX_RESULTS}")
        if total > len([h for h in hits if "docid" in h]) + 2:
            log(f"{start}..{end}: {total} documents stated, {len(hits)} read")
        return hits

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
    """Merge a new facility record into the dict by key."""
    k = f["key"]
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


def fold_hits(facs, hits):
    """Result rows into one facility per Ohio EPA facility ID. Newest row's name wins."""
    n = 0
    for h in hits:
        if "facility_id" not in h:
            continue
        key = h["facility_id"]
        f = facs.get(key)
        if f is None:
            f = facs[key] = new_fac(key, h["name"], "Ohio EPA eDocument", county=h["county"], codes=[f"Ohio EPA facility {key}"], srn=key)
            f["_newest"] = h["date"]
        elif h["date"] > f.get("_newest", ""):
            f["name"], f["_newest"] = h["name"], h["date"]
        doc = {"name": f"{CATEGORY_STATUS.get(h['category'], h['category'].lower())} {h['permit_no']}".strip(), "url": EDOC_DOC + h["docid"],
               "date": h["date"], "number": h["permit_no"], "category": h["category"], "docid": h["docid"]}
        if doc not in f["docs"]:
            f["docs"].append(doc)
        if h["permit_no"]:
            status = CATEGORY_STATUS.get(h["category"], "")
            p = next((x for x in f["permits"] if x["number"] == h["permit_no"]), None)
            if p is None:
                f["permits"].append({"number": h["permit_no"], "type": "air permit" if h["permit_no"].startswith("P") else h["permit_no"][:1],
                                     "status": status, "step": h["date"], "_rank": CATEGORY_RANK.get(h["category"], 9)})
            elif status and h["category"] != "CORRESPONDENCE" and (h["date"] > p["step"] or (h["date"] == p["step"] and (p["_rank"] == 5 or CATEGORY_RANK.get(h["category"], 9) > p["_rank"]))):
                p.update(status=status, step=h["date"], _rank=CATEGORY_RANK.get(h["category"], 9))
        n += 1
    return n


def finish_facs(facs):
    """Drop working fields; draft and proposed permit rows become applications (what data_center_fleets.py lists as filed)."""
    for f in facs.values():
        f.pop("_newest", None)
        for p in f["permits"]:
            p.pop("_rank", None)
            if p["status"] in ("draft out for comment", "proposed", "preliminary proposed"):
                a = {"number": p["number"], "type": "permit to install", "received": p["step"], "status": p["status"], "step": p["step"]}
                if a not in f["applications"]:
                    f["applications"].append(a)
        f["docs"].sort(key=lambda d: (d["date"], d["docid"]), reverse=True)


ROWS = WORK / "_rows.json"


def collect_air(net, facs, since, until=None, cached=False):
    """Every air permit document since `since`, month by month, folded into facilities. Returns rows read.
    The rows are saved to work/permits/_rows.json; with cached=True they are read back instead of searched again."""
    until = until or dt.date.today().isoformat()
    if cached and ROWS.exists():
        rows = json.loads(ROWS.read_text())
        return fold_hits(facs, [r for r in rows if r.get("date", "") >= since])
    allrows = []
    cur = dt.date.fromisoformat(since)
    end = dt.date.fromisoformat(until)
    n = 0
    while cur <= end:
        nxt = (cur.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
        stop = min(nxt - dt.timedelta(days=1), end)
        hits = net.air_window(cur.isoformat(), stop.isoformat())
        if hits is None:
            log(f"{cur:%Y-%m}: the eDocument search failed")
        else:
            n += fold_hits(facs, hits)
            allrows += [x for x in hits if "facility_id" in x]
            log(f"{cur:%Y-%m}: {len(hits)} documents")
        cur = nxt
    WORK.mkdir(parents=True, exist_ok=True)
    ROWS.write_text(json.dumps(allrows), encoding="utf-8")
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "OH", "p_sic": sic, "p_act": "Y"})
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


def read_order(d):
    """Documents to read first: draft, proposed, then issued; cover letters last; newest first within a rank."""
    return (CATEGORY_RANK.get(d.get("category", ""), 9), "".join(chr(255 - ord(c)) for c in d.get("date", "")))


def read_documents(net, facs, keys, cap):
    """Download and read the permit documents of the given facilities (best first, at most `cap` each)."""
    for k in keys:
        f = facs[k]
        docs = [d for d in sorted(f["docs"], key=read_order) if d.get("category") != "CORRESPONDENCE"][:cap]
        for d in docs:
            dest = DOCS / slug(k) / (slug(d.get("number") or "doc") + "_" + d["docid"] + ".pdf")
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.with_suffix(".txt").exists() and dest.with_suffix(".txt").stat().st_size > 300:
                txt = dest.with_suffix(".txt").read_text(encoding="utf-8")
                d["saved"] = str(dest.with_suffix(".txt").relative_to(REPO))
                d["facts"] = {a: b for a, b in doc_facts(txt).items() if b}
                for a, b, c, e in UNITS.findall(txt)[:12]:
                    f["equipment"].append(f"{a} {clean_ws(b)[:60]} {c} {e}")
                continue
            got = net.download(d["url"], dest)
            d["saved"] = str(dest.with_suffix(".txt").relative_to(REPO)) if got else ""
            if got:
                txt = pdf_text(dest)
                if txt.strip():
                    tp = dest.with_suffix(".txt")
                    tp.write_text(txt, encoding="utf-8")
                    log_download(tp, got, "harvest_permits: text of the permit document")
                    dest.unlink(missing_ok=True)      # the text is kept; clean_work.py --restore downloads the PDF again from the ledger
                    d["facts"] = {a: b for a, b in doc_facts(txt).items() if b}
                    for a, b, c, e in UNITS.findall(txt)[:12]:
                        f["equipment"].append(f"{a} {clean_ws(b)[:60]} {c} {e}")
            else:
                d["state"] = "not downloaded; open the address by hand"


# ---------------------------------------------------------------- output ---

def slim(f):
    keep = ("key", "srn", "name", "source", "company", "county", "city", "address", "codes", "hint", "lat", "lon", "found_by", "links",
            "permits", "applications", "docs", "equipment")
    return {k: f.get(k) for k in keep}


def fac_md(f, how=""):
    L = [f"- {f['name']} ({', '.join(x for x in (f['city'], f['county']) if x) or 'place not shown'}; {f['source']}; {', '.join(f['codes'][:2])})"]
    if how:
        L.append(f"    - match: {how}")
    for p in f["permits"]:
        L.append(f"    - permit: {p['number']} {p['type']} {p['status']} {p['step']}".rstrip())
    for a in f["applications"]:
        L.append(f"    - application: {a['number']} {a['type']}, {a['status']}, {a['step']}")
    if f["equipment"]:
        L.append("    - equipment on the permit list: " + "; ".join(f["equipment"][:12]))
    for l in f["links"][:3]:
        L.append(f"    - {l['kind']}: {l['url']}")
    for d in f["docs"][:25]:
        L.append(f"    - document {d['name']} ({d['date']}): {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else "")
                 + (f" ({d['state']})" if d.get("state") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    if len(f["docs"]) > 25:
        L.append(f"    - {len(f['docs']) - 25} more documents in scopes/us-oh/work/permits/{slug(f['key'])}.json")
    return L


def write_outputs(facs, plants, batch_dir, today, calls, ok, since):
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
        L = [f"# {m['name']} ({pid}): Ohio air permit records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (WORK / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (WORK / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (WORK / "_unmatched.md").write_text(
        "# Ohio facilities that look like power or data center sites but match no GEM plant or lead\n\n"
        "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a "
        "power plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only; 20 MW in the EU and UK).\n\n"
        + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (WORK / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (WORK / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    apps = [f for f in facs.values() if f["applications"]]
    (WORK / "_applications.md").write_text("# Drafts and proposed permits (Ohio EPA eDocument)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in apps if power_like(f)) + "\n", encoding="utf-8")
    (WORK / "_notices.md").write_text("# Drafts out for public comment\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "draft out for comment" for p in f["permits"]) and power_like(f)) + "\n", encoding="utf-8")
    (WORK / "_epa.md").write_text("# EPA ECHO Ohio SIC 4911, 4931 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched,
            "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (WORK / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches),
                                                 "unmatched": len(unmatched), "calls": calls, "since": since}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# Ohio permit harvest, {today}\n\n{len(facs)} facilities from the Ohio EPA eDocument search (air permit documents since {since}) and ECHO. "
        f"{len(matches)} GEM plants matched by name; {len(unmatched)} power-like or data-center-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-oh")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    ap.add_argument("--until", default=None)
    ap.add_argument("--no-echo", action="store_true")
    ap.add_argument("--cached-rows", action="store_true", help="reuse the saved list of documents instead of searching again")
    ap.add_argument("--max-others", type=int, default=250, help="other power-like or data-center-like facilities whose newest permit is read")
    args = ap.parse_args(argv)
    net = Net()
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    facs, ok = {}, True
    for label, fn in (("eDocument air permit documents", lambda: collect_air(net, facs, args.since, args.until, args.cached_rows)),
                      ("ECHO", (lambda: 0) if args.no_echo else (lambda: collect_echo(net, facs)))):
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    ok = ok and not net.failed
    finish_facs(facs)
    if not args.no_docs and not args.dry_run:
        cands = [k for k, f in facs.items() if f["docs"] and f["source"] != "EPA ECHO"]
        named = [k for k in cands if any(match(facs[k], plants)[:2])]
        other = [k for k in cands if k not in named and power_like(facs[k]) and (DC_NAME.search(facs[k]["name"]) or GEN_EQUIP.search(facs[k]["name"])
                                                                              or re.search(r"power|energy|generat|electric", facs[k]["name"], re.I))]
        read_documents(net, facs, named, args.limit or 3)       # plants and leads: a few documents each
        other.sort(key=lambda k: (not DC_NAME.search(facs[k]["name"]), facs[k]["docs"][0]["date"] if False else "", k))
        other.sort(key=lambda k: (not DC_NAME.search(facs[k]["name"]), k))     # data center names first
        read_documents(net, facs, other[:args.max_others], 1)                     # other power-like or data-center-like sites: the newest permit
    if args.dry_run:
        for f in facs.values():
            mp, ml, mo = match(f, plants)
            print(f"{f['source'][:22]:22} {f['name'][:50]:50} {[p['name'] for p in mp][:2]} {ml}")
        return 0
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = write_outputs(facs, plants, out, dt.date.today().isoformat(), net.calls, ok, args.since)
    print(f"wrote {out}/facilities.json: {len(facs)} facilities, {len(data['matches'])} plants matched, {len(data['unmatched'])} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
