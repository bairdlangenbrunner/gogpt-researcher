"""
Harvest Montana air permits before a research sweep.

Montana has one air permit authority, the Department of Environmental Quality's Air Quality Bureau (DEQ). It posts its
records in four places that need no sign-in (probed 2026-12-10, notes in scopes/us-mt/plan.md):

  1. The Permitting and Operator Assistance page (deq.mt.gov/air/assistance). It lists every air quality permit file DEQ
     has under review or has just decided, as links to deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/<file>:
     <number>.pdf|docx is the permit (MAQP number, four digits, a dash and a two digit version), OP<number> a Title V
     operating permit, TRD<number> the technical review document, <number>_EA an environmental assessment, _PD the
     preliminary determination, _DFT a draft and _DEC a decision.
  2. DEQ's news feed (deq.mt.gov/News/article_source.json). Every press release and public notice, with tags. The Air
     tagged public notices and the Montana Environmental Policy Act (MEPA) releases are read for permit numbers, the
     facility, the county and the document links. A notice is the first public word of a permit.
  3. EPA ECHO (air_rest_services, SIC 4911, 4931, 7374 in Montana) for coordinates and a second list of facilities.
  4. The direct document address built from a permit number, tried for every number a notice names.

A facility key is the MAQP number's four digits (maqp-5261), so notices, drafts and the permit fold into one record.
Documents are saved under scopes/us-mt/work/permits/docs/<key>/ and read with pdftotext -layout, a Word file by its XML.
Units, makers, models, MW, kW and horsepower sizes, fuels, hour limits and dates are pulled out. A permit file that
answers a page instead of a document is detected by its first bytes, then the newest Wayback copy is tried; a give-up goes
to report_failure so access_audit.py retries it. Every save is logged with log_download.

Output in scopes/us-mt/work/permits/: <GEM location id>.md and .json, _leads.md, _owners.md, _unmatched.md (power-like
facilities with no GEM match; data_center_fleets.py reads it), _notices.md, _epa.md, index.json; and
batches/us-mt/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and harvest_summary.md.

    python scopes/us-mt/harvest_permits.py --batch batches/us-mt              # everything
    python scopes/us-mt/harvest_permits.py --only L100000408876 --limit 3     # one plant, 3 documents
    python scopes/us-mt/harvest_permits.py --dry-run                          # list reads and matches, no writes
    python scopes/us-mt/harvest_permits.py --no-docs                          # lists and matches only
"""
import argparse
import datetime as dt
import html as htmllib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, log_download, norm_county, pick,  # noqa: E402
                         report_failure, wayback_url)
from paths import scope_work  # noqa: E402

SCOPE = "us-mt"
WORK = REPO / "scopes" / SCOPE / "work" / "permits"
DOCS = WORK / "docs"
DEQ = "https://deq.mt.gov"
ASSIST = DEQ + "/air/assistance"
NEWS = DEQ + "/News/article_source.json"
PERMIT_DIR = DEQ + "/files/Air/AirQuality/Documents/ARMpermits/"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
ECHO_SICS = ["4911", "4931", "7374"]
FROM_YEAR = 2024

# Facilities and projects the research is told about (plan.md "Leads"). Each key lists name patterns.
LEADS = {"quantica-big-sky": ["Quantica", "Big Sky Campus", "Broadview"],
         "laurel-ycgs": ["Laurel Generating", "Yellowstone County Generating"],
         "basin-creek": ["Basin Creek"],
         "crusoe": ["Crusoe"],
         "nydig": ["NYDIG"],
         "colstrip": ["Colstrip", "Talen Montana"],
         "dave-gates": ["Dave Gates", "Mill Creek"],
         "billings-refinery-power": ["Par Montana", "Yellowstone Energy"],
         "data-center": ["data center", "datacenter", "hyperscale"],
         "butte-compute": ["Atlas Power", "Butte compute", "Butte Data"]}
OWNERS = ["NorthWestern", "Montana-Dakota", "Basin Electric", "Talen", "Avista", "Puget", "PacifiCorp", "Portland General",
          "Milepost", "Basin Creek Equity", "Par Montana", "Yellowstone Energy", "Flathead Electric", "Southern Montana Electric",
          "Great Falls", "Colstrip Energy", "Rocky Mountain Power", "Crusoe", "Quantica", "NYDIG"]
POWER_NAME = re.compile(r"power|energy|electric|generat|turbine|cogen|\bplant\b|\bstation\b|data ?cent|hyperscal|compute|"
                        r"server|crypto|bitcoin|microgrid|peaker|campus|field gas|colstrip|crusoe|quantica|nydig", re.I)
POWER_DROP = re.compile(r"landfill|hospital|school|university|asphalt|concrete|rock|gravel|sand|quarry|mine\b|mining|"
                        r"brick|cement|mortuary|crematory|dry clean|printing|bakery|well pad|wellpad|tank battery|"
                        r"sawmill|lumber|plywood|crush|screen|refiner|water (company|treatment)|sewer|asbestos|demolition", re.I)
GEN_EQUIP = re.compile(r"turbine|engine|generator|\bgen\b|boiler|genset", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|"
                  r"aeroderivative|natural gas[- ]fired|gas[- ]fired|field gas|diesel|emergency (generator|engine)|RICE", re.I)
FUEL = re.compile(r"natural gas|pipeline quality|field gas|diesel|distillate|fuel oil|propane|landfill gas|biogas|hydrogen", re.I)
UNITS = re.compile(r"\((\d{1,3})\)\s+(.{0,160}?)([\d,]+(?:\.\d+)?)[- ]*(ekW|kWe|kW|MWe|MW|hp|horsepower|bhp)\b", re.I | re.S)
COUNT = re.compile(r"\b(\d{1,3}|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|eighteen|twenty)\s+"
                   r"(\([\d]+\)\s+)?([\d,]+[- ](hp|horsepower|kW|MW)\s+)?(emergency |standby |diesel |natural gas[- ]fired |"
                   r"field gas[- ]fired |combustion |reciprocating )*(turbines?|engines?|generators?|gensets?|boilers?)\b", re.I)
LIMIT = re.compile(r"(shall not (operate|exceed|emit)|not to exceed|hours per (year|consecutive)|tons per year|operating "
                   r"hours|limited to)", re.I)
DATES = re.compile(r"(issued|effective|expir|received|startup|start-up|commence|completion|deadline|approved|amended|final)\b"
                   r".{0,60}\b(20[12]\d)\b", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|located (at|in|on|near|approximately)|physical address|"
                      r"\bsection \d+|township|parcel", re.I)
LATLON = re.compile(r"\b(4[4-9]\.\d{3,})[\s,;/°N-]{1,12}-?(10[4-9]\.\d{3,}|11[0-6]\.\d{3,})\b")
PDF_OK = (b"%PDF-", b"PK", b"\xd0\xcf\x11\xe0")
NUM = re.compile(r"(?<![\d-])(\d{4})-(\d{2})(?![\d-])")
KIND_ORDER = ["permit", "OP", "TRD", "PD", "DEC", "DFT", "EA", "other"]


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]


def iso_date(s):
    s = (s or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return m.group(0)
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s)
    if m:
        y = int(m.group(3))
        return f"{2000 + y if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})", s)
    if m:
        mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(m.group(1)) + 1
        return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"
    return ""


def text_of(markup):
    return clean_ws(htmllib.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", markup or "", flags=re.S)))


# ---------------------------------------------------------------- parsers ---

def file_kind(name):
    """What a file in the ARMpermits folder is, from its name."""
    n = name.upper()
    if n.startswith("TRD"):
        return "TRD"
    if n.startswith("OP"):
        return "OP"
    if "_EA" in n or "EA_" in n or n.startswith("EA"):
        return "EA"
    if "_PD" in n:
        return "PD"
    if "_DEC" in n:
        return "DEC"
    if "_DFT" in n or "_PROP" in n:
        return "DFT"
    if NUM.search(n):
        return "permit"
    return "other"


def parse_assistance(page):
    """Permit files linked from the DEQ permitting page: [{number, version, kind, name, url}], one per distinct file.
    `number` is the four digit MAQP number; `version` the two digit suffix."""
    out, seen = [], set()
    for href in re.findall(r"href=[\"']([^\"']*ARMpermits/[^\"']+)[\"']", page or "", re.I):
        url = htmllib.unescape(href).strip()
        if url.startswith("//"):
            url = "https:" + url
        url = urljoin(DEQ + "/", url).replace("http://", "https://")
        name = url.split("ARMpermits/", 1)[1].split("?")[0]
        m = NUM.search(name)
        if not m or url.split("?")[0] in seen:
            continue
        seen.add(url.split("?")[0])
        out.append({"number": m.group(1), "version": m.group(2), "kind": file_kind(name), "name": name, "url": url.split("?")[0]})
    return out


def parse_news(data, since):
    """Air quality and energy notices from DEQ's news feed since a date:
    [{title, url, date, tags, facility, company, kind}]. A title reads 'Air Quality | <Company> - <Facility> | <what>'."""
    out = []
    for a in data or []:
        tags = [t.get("name", "") for t in a.get("tags") or []]
        title = clean_ws(a.get("title"))
        date = (a.get("date") or "")[:10]
        if date and date < since:
            continue
        text = f"{title} {a.get('summary') or ''}"
        POWERISH = r"generat|power plant|natural gas|data center|turbine|siting|engine|electric generation"
        if not (title.startswith("Air Quality") or re.search(POWERISH, text, re.I)):
            continue
        if "Press Release" in tags and not re.search(POWERISH + r"|air quality permit", text, re.I):
            continue
        if re.search(r"winter burn|smoke forecast|open burn|radon|monitor", title, re.I):
            continue
        parts = [x.strip() for x in title.split("|")]
        who = parts[1] if title.startswith("Air Quality") and len(parts) > 1 else title
        company, _, facility = who.partition(" - ")
        kind = ("public comment" if "Public Comment" in tags else "public notice" if "Public Notice" in tags else
                "press release" if "Press Release" in tags else "notice")
        out.append({"title": title, "url": urljoin(DEQ + "/", a.get("link") or ""), "date": date, "tags": tags,
                    "company": clean_ws(company), "facility": clean_ws(f"{company} {facility}" if facility else company), "kind": kind,
                    "summary": clean_ws(a.get("summary"))[:300]})
    return out


def parse_notice_page(page):
    """One DEQ notice page: {numbers, county, docs[{name,url}], text}. Numbers are MAQP or OP numbers like 3211-05."""
    text = text_of(page.split('id="main"', 1)[-1]) if page else ""
    text = re.split(r"Accommodation statement|Contact Us", text)[0]
    docs = []
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = htmllib.unescape(href)
        if re.search(r"\.(pdf|docx?)(\?|$)", href, re.I) and "/files/" in href:
            docs.append({"name": text_of(label) or href.rsplit("/", 1)[-1], "url": urljoin(DEQ + "/", href).split("?")[0]})
    nums = sorted({m.group(0) for m in NUM.finditer(text)} | {m.group(0) for d in docs for m in NUM.finditer(d["url"])})
    county = re.search(r"\b([A-Z][a-z]+(?: [A-Z][a-z]+)?) County\b", text)
    loc = re.search(r"Location:\s*(.{0,160}?)(?:Associated|$)", text)
    return {"numbers": nums, "county": county.group(1) if county else "", "location": clean_ws(loc.group(1)) if loc else "",
            "docs": docs, "text": text[:1500]}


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


ENTITY = re.compile(r"([A-Z][\w&.,'/ -]{2,60}?\b(?:LLC|L\.L\.C\.|Inc\.?|LP|L\.P\.|Company|Corporation|Corp\.?|Partners|Cooperative|Energy|Power))\b")


def facility_from_text(text):
    """(company, site) from the cover letter or first lines of a DEQ permit document, or ('', ''). A DEQ cover letter reads
    '<date> <contact> <Company> <facility or site> <address> RE: Final and Effective Montana Air Quality Permit #...'; the site
    text is kept whole (up to 110 characters) because the permit page lists numbers, not names."""
    t = clean_ws(text[:4000])
    head = re.split(r"\bDear\b|\bRE:|\bRe:", t)[0]
    head = re.sub(r"Air,? Energy,? (?:&|and) Mining Division|Air Quality Bureau|Date of Posting:?|Sent via email:?\S*|"
                  r"[A-Z][a-z]+ \d{1,2}, 20\d\d|\S+@\S+|Greg Gianforte.*", " ", head)
    head = clean_ws(head)
    comp = ENTITY.search(head)
    company = clean_ws(comp.group(1)) if comp else ""
    company = re.sub(r"^(?:(?:Mr|Ms|Mrs|Dr)\.? )?[A-Z][a-z]+ (?:[A-Z]\. )?[A-Z][a-z]+ (?=[A-Z]{2,}|[A-Z][a-z]+ [A-Z])", "", company) if len(company.split()) > 4 else company
    return company, head[:110]


# ----------------------------------------------------------------- plants ---

GENERIC = {"energy", "power", "center", "plant", "generation", "facility", "station", "project", "generating", "county",
           "solar", "west", "montana", "valley", "creek", "mountain"}
SUFFIX = re.compile(r"\s+(power station|power plant|generating station|generation station|generating project|generating "
                    r"facility|energy facility|energy center|gt power station|plant|power facility)\s*$", re.I)


def name_terms(name):
    n = clean_ws(name)
    if not n or re.search(r"\bIRP\b", n):
        return []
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


def _s(v):
    return clean_ws(v) if isinstance(v, str) else ""


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Montana"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "terms": name_terms(r["Plant name"]),
                    "owner": _s(r.get("Owner(s)")),
                    "county": norm_county(_s(r.get("Local area (taluk, county)"))), "city": _s(r.get("City"))})
    return out


def power_like(fac):
    n = fac.get("name") or ""
    if POWER_DROP.search(n) and not re.search(r"power|electric|generat|turbine|data ?cent|energy", n, re.I):
        return False
    return bool(POWER_NAME.search(n + " " + (fac.get("company") or "")) or fac.get("sic") == "4911"
                or "4911" in " ".join(fac.get("codes") or [])
                or any(GEN_EQUIP.search(e) and not re.search(r"crusher|screen|concrete|asphalt", e, re.I) for e in fac.get("equipment") or []))


def match(fac, plants):
    text = " ".join([fac.get("name", ""), fac.get("company", ""), fac.get("hint", "")])
    mp = [p for p in plants if any(term_in(t, text) for t in p["terms"])]
    ml = [k for k, names in LEADS.items() if any(term_in(n.lower(), text) for n in names)]
    mo = [o for o in OWNERS if term_in(o.lower(), text)]
    return mp, ml, mo


# ------------------------------------------------------------------- net ---

class Net:
    """Pages through fetch.py's ladder, JSON through requests, permit documents by download."""

    def __init__(self, offline=False):
        self.offline = offline
        self.calls = 0

    def page(self, url, timeout=90):
        if self.offline:
            return None
        self.calls += 1
        for _ in range(2):
            try:
                p = fetch.fetch_page(url, timeout=timeout)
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
        for _ in range(2):
            try:
                r = requests.get(url, params=params, timeout=120, headers={"User-Agent": CHROME_UA})
                if r.status_code == 200:
                    return r.json()
            except (requests.RequestException, ValueError) as e:
                log(f"{url}: {str(e)[:80]}")
            time.sleep(2)
        try:   # deq.mt.gov refuses Python's TLS client (checked 2026-12-10); the curl based ladder reads it
            p = fetch.fetch_page(url + ("?" + "&".join(f"{k}={v}" for k, v in params.items()) if params else ""), timeout=120)
            if p.status == "200":
                return json.loads(p.text)
        except Exception as e:  # noqa: BLE001
            log(f"{url}: ladder {str(e)[:80]}")
        report_failure(url, "000", "JSON request failed")
        return None

    def download(self, url, dest):
        """Document at dest, or '' when it fails; falls back to the newest Wayback copy and logs a give-up."""
        if dest.exists() and dest.stat().st_size > 500:
            return str(url)
        for u in (url, wayback_url(url) or ""):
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
        report_failure(url, "000", "permit document did not download (not a document, and no Wayback copy)")
        return ""


# ------------------------------------------------------------ documents ---

def docx_text(path):
    """Text of a Word file, paragraphs one per line, from its XML."""
    try:
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError, OSError):
        return ""
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"</w:tc>", " | ", xml)
    return htmllib.unescape(re.sub(r"<[^>]+>", "", xml))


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


def doc_text(path):
    head = Path(path).read_bytes()[:4]
    return docx_text(path) if head[:2] == b"PK" else pdf_text(path)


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
    k = f["key"]
    if k not in facs:
        facs[k] = f
        return f
    o = facs[k]
    if o["name"].startswith("MAQP ") and f["name"] and not f["name"].startswith("MAQP "):
        o["name"] = f["name"]          # the permit page knows a number; a notice or document knows the name
    for field in ("name", "company", "county", "city", "address", "hint", "lat", "lon"):
        if not o.get(field) and f.get(field):
            o[field] = f[field]
    for field in ("codes", "found_by", "links", "permits", "applications", "docs", "equipment"):
        for x in f.get(field) or []:
            if x not in o[field]:
                o[field].append(x)
    return o


def best_docs(docs):
    """Documents of one permit, the ones to read first: the permit itself, the operating permit, the review, then the rest;
    newest version first inside a kind; a PDF before a Word file for the same name."""
    return sorted(docs, key=lambda d: (KIND_ORDER.index(d.get("kind", "other")) if d.get("kind") in KIND_ORDER else 9,
                                       -int(d.get("version") or 0), d["url"].lower().endswith(".docx")))


def collect_assistance(net, facs):
    page = net.page(ASSIST)
    n = 0
    for d in parse_assistance(page):
        key = "maqp-" + d["number"]
        f = new_fac(key, f"MAQP {d['number']}", "DEQ permitting page", codes=[f"MAQP {d['number']}"],
                    links=[{"kind": "DEQ Permitting and Operator Assistance page", "url": ASSIST}])
        f = fold(facs, f)
        f["docs"].append({"name": d["name"], "url": d["url"], "number": f"{d['number']}-{d['version']}", "kind": d["kind"],
                          "version": d["version"]})
        pm = {"number": f"{d['number']}-{d['version']}", "type": d["kind"], "status": "listed on DEQ page", "step": ""}
        if d["kind"] in ("permit", "OP") and pm not in f["permits"]:
            f["permits"].append(pm)
        n += 1
    return n


def collect_notices(net, facs, since):
    data = net.json_get(NEWS)
    n = 0
    for a in parse_news(data, since):
        pg = parse_notice_page(net.page(a["url"]) or "") if a["kind"] != "press release" or re.search(
            r"generat|power|data center|gas", a["title"], re.I) else {"numbers": [], "county": "", "docs": [], "location": ""}
        keys = ["maqp-" + x.split("-")[0] for x in pg["numbers"]] or ["notice-" + slug(a["facility"] or a["title"])]
        for key in dict.fromkeys(keys):
            f = fold(facs, new_fac(key, a["facility"] or a["title"], "DEQ notice", company=a["company"], county=pg["county"],
                                   hint=pg["location"] or a["summary"], links=[{"kind": f"DEQ {a['kind']} {a['date']}", "url": a["url"]}]))
            if a["facility"] and (f["name"].startswith("MAQP") or f["name"] == key):
                f["name"] = a["facility"]
            if a["company"] and not f["company"]:
                f["company"] = a["company"]
            f["permits"].append({"number": ", ".join(pg["numbers"]), "type": a["kind"], "status": "notice", "step": a["date"]})
            for d in pg["docs"]:
                if d["url"] not in [x["url"] for x in f["docs"]]:
                    m = NUM.search(d["url"].rsplit("/", 1)[-1])
                    f["docs"].append({"name": d["name"], "url": d["url"], "number": m.group(0) if m else "",
                                      "kind": file_kind(d["url"].rsplit("/", 1)[-1]), "version": m.group(2) if m else "0", "date": a["date"]})
            n += 1
    return n


def collect_echo(net, facs):
    n = 0
    for sic in ECHO_SICS:
        j = net.json_get(ECHO + ".get_facilities", {"output": "JSON", "p_st": "MT", "p_sic": sic, "p_act": "Y"})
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


def read_documents(net, facs, keys, cap, name_only=False):
    """Download and read the permit documents of the given facilities (best first, at most `cap` each). With name_only, read
    one document per facility to learn its company and name (the permit page lists numbers, not names)."""
    for k in keys:
        f = facs[k]
        for d in best_docs(f["docs"])[:1 if name_only else cap]:
            if d.get("saved") and not name_only:
                continue
            ext = ".docx" if d["url"].lower().endswith(".docx") else ".pdf"
            dest = DOCS / slug(k) / (slug(d.get("number") or "doc") + "_" + slug(d["name"]) + ext)
            dest.parent.mkdir(parents=True, exist_ok=True)
            got = net.download(d["url"], dest)
            d["saved"] = str(dest.relative_to(REPO)) if got else ""
            if not got:
                d["state"] = "not downloaded; open the address by hand"
                continue
            txt = doc_text(dest)
            if not txt.strip():
                continue
            tp = dest.with_suffix(".txt")
            tp.write_text(txt, encoding="utf-8")
            log_download(tp, got, "harvest_permits: text of the permit document")
            comp, fac = facility_from_text(txt)
            if comp and not f["company"]:
                f["company"] = comp
            if f["name"].startswith("MAQP") or f["name"] == k:
                f["name"] = fac or comp or f["name"]
            if fac and not f["hint"]:
                f["hint"] = fac
            facts = {a: b for a, b in doc_facts(txt).items() if b}
            d["facts"] = facts
            for e in facts.get("counts", []):
                if e not in f["equipment"]:
                    f["equipment"].append(e)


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
    if f["equipment"]:
        L.append("    - equipment named in the permit documents: " + "; ".join(f["equipment"][:12]))
    for ln in f["links"][:3]:
        L.append(f"    - {ln['kind']}: {ln['url']}")
    for d in f["docs"]:
        L.append(f"    - document {d['name']}: {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else "")
                 + (f" ({d['state']})" if d.get("state") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    return L


def write_outputs(facs, plants, batch_dir, today, calls, ok, work=None):
    work = work or WORK
    work.mkdir(parents=True, exist_ok=True)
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
        L = [f"# {m['name']} ({pid}): Montana permit records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (work / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (work / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (work / "_unmatched.md").write_text(
        "# Montana facilities that look like power or data center sites but match no GEM plant or lead\n\n"
        "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another site, or not a "
        "power plant at all. Check engines or turbines of 50 MW or more in total (electrical generating capacity only).\n\n"
        + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (work / "_leads.md").write_text("# Leads found in the permit sources\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (work / "_owners.md").write_text("# Facilities by owner name\n\n" + "\n".join(
        f"## {o}\n\n" + "\n".join(f"- {facs[x]['name']} ({facs[x]['source']})" for x in v) for o, v in owners.items()) + "\n", encoding="utf-8")
    (work / "_notices.md").write_text("# DEQ public notices and releases\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "notice" for p in f["permits"])) + "\n", encoding="utf-8")
    (work / "_epa.md").write_text("# EPA ECHO Montana SIC 4911, 4931 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "owners": owners, "unmatched": unmatched,
            "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (work / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches),
                                                 "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# Montana permit harvest, {today}\n\n{len(facs)} facilities from the DEQ permitting page, the DEQ news feed, the permit files and ECHO. "
        f"{len(matches)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}."
        + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-mt")
    ap.add_argument("--only", help="one GEM location id")
    ap.add_argument("--limit", type=int, default=0, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--no-names", action="store_true", help="skip the one-document-per-permit read that learns each facility name")
    ap.add_argument("--names-limit", type=int, default=0, help="read at most this many permits for names (0: all)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--since", default=f"{FROM_YEAR}-01-01")
    args = ap.parse_args(argv)
    net = Net()
    plants = load_plants()
    if args.only:
        plants = [p for p in plants if p["id"] == args.only]
    facs, ok = {}, True
    for label, fn in (("DEQ permitting page", lambda: collect_assistance(net, facs)),
                      ("DEQ news feed and notices", lambda: collect_notices(net, facs, args.since)),
                      ("ECHO", lambda: collect_echo(net, facs))):
        try:
            log(f"{label}: {fn()} records")
        except Exception as e:  # noqa: BLE001
            ok = False
            log(f"{label} failed: {str(e)[:120]}")
    if not args.no_docs and not args.dry_run:
        named = [k for k, f in facs.items() if f["docs"] and f["name"].startswith("MAQP")]
        if not args.no_names:
            read_documents(net, facs, named[:args.names_limit or None], 1, name_only=True)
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
