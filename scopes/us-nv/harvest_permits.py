"""
Harvest Nevada air permit records before a research sweep (scope us-nv).

Nevada air permits are split three ways, each with its own record system:

  Nevada Division of Environmental Protection, Bureau of Air Pollution Control (NDEP BAPC): every county except
    Clark and Washoe. Its public document search, https://ndep-onbase.nv.gov/, is a Hyland OnBase Public Access app
    with a JSON service under /api that needs no login (found 2026-12-09). POST /api/CustomQuery/KeywordSearch with
    {"QueryID": "113", "Keywords": [{"ID": 198, "Value": "FORT CHURCHILL*"}], "QueryLimit": 1500} lists the air
    permit documents ("NDEP - APC AIR PERMITS"). Keyword IDs: 195 facility number (A0028), 196 permit number
    (AP49110091, the four digits after AP are the SIC code, 7374 data centers, 4911 electric services), 197 company,
    198 facility name, 201 class, 202 document type (PERMIT, PERMIT APPLICATION AND CORRESPONDENCE, COMPLIANCE,
    ENFORCEMENT, OTHER). A search is capped at 1,500 rows, so the sweeps add the document type PERMIT. GET
    /api/Document/<row ID, url-encoded>/ returns the PDF; the row ID is stable, so that address is citable.
    The NDEP public notice list (https://ndep.nv.gov/posts, rows "NOPA - BAPC - <facility> - ...") did not answer
    from this network on 2026-12-09 (connection timeout on curl, the impersonation step and the real Chrome
    step), so it is read from the newest Wayback copy when the live page fails.
  Clark County Department of Environment and Sustainability, Division of Air Quality (Las Vegas area, every Clark
    County source): the Active Title V Permits page lists each permit and its technical support document as PDFs
    (clarkcountynv.gov/.../permitting/title-v-permits), the Active ATOs page lists authorities to construct by
    source ID, and the public participation notices are on a PublicInput page (esengage.clarkcountynv.gov/V7662 for
    permitting, publicinput.com/ccdaqnotices for the whole division). Minor source permit files are not online.
  Northern Nevada Public Health, Air Quality Management Division (Washoe County, the former Washoe County Health
    District): public notices of proposed action with the draft permit and technical support document are linked from
    https://www.nnph.org/programs-and-services/air-quality/public-outreach.php. Permit files sit in Accela
    (aca-prod.accela.com/ONE) behind a session and are not scripted.
  EPA ECHO air facility service (cross-check only), same method as the other Stage A scopes.

Steps:
  1. Read the sources above.
  2. Match every NDEP facility, Clark Title V row and notice to the scope's GEM plants (PLANTS below: a name pattern and
     the hand-checked ids).
  3. Download the permit documents of every matched facility and of the power-like and data center facilities that
     match no plant (newest first, --unmatched-docs), extract text with pdftotext (OCR on the first pages when a scan)
     and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-nv/work/permits/<plant_id>.md (one index per plant), _unmatched.md, _notices.md, index.json,
     and batches/us-nv/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, clean, clean_ws, get, harvest_out, log_download, pick, report_failure,  # noqa: E402
                         wayback_url)

SCOPE = "us-nv"
NDEP = "https://ndep-onbase.nv.gov/api"
NDEP_NOTICES = "https://ndep.nv.gov/posts"
CLARK_TV = "https://www.clarkcountynv.gov/government/departments/environment_and_sustainability/division_of_air_quality/permitting/title-v-permits"
CLARK_ATO = "https://www.clarkcountynv.gov/government/departments/environment_and_sustainability/division_of_air_quality/permitting/active-atos"
CLARK_NOTICES = ["https://esengage.clarkcountynv.gov/V7662", "https://publicinput.com/ccdaqnotices"]
NNPH_NOTICES = "https://www.nnph.org/programs-and-services/air-quality/public-outreach.php"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# GEM plant -> name pattern, the NDEP facility numbers (A####) and Clark County Title V permit numbers read from the NDEP search and the Clark list on 2026-12-09
# against the OnBase search and the Clark County Title V list, and extra NDEP keyword searches (keyword id 198 facility name or 197 company).
PLANTS = {
    "L100000402050": {"name": "Apex generating station", "rx": r"apex generating", "clark": ["01520"], "ndep": [], "terms": ["Apex Generating", "Southern California Public Power"]},
    "L100000402116": {"name": "Chuck Lenzie generating station", "rx": r"lenzie", "clark": ["01513"], "ndep": [], "terms": ["Chuck Lenzie"]},
    "L100000402117": {"name": "Clark (NVE) power station", "rx": r"clark generating|clark (power|station)", "clark": ["00007"], "ndep": [], "terms": ["Clark Generating"]},
    "L100000402266": {"name": "Desert Star energy center", "rx": r"desert star", "clark": ["00652"], "ndep": [], "terms": ["Desert Star"]},
    "L100000402274": {"name": "Fort Churchill power station", "rx": r"fort churchill (generating|power|station|plant)", "clark": [], "ndep": ["A0028"],
                      "search": [(198, "FORT CHURCHILL GENERATING*")], "terms": ["Fort Churchill Generating"]},
    "L100000402118": {"name": "Harry Allen power station", "rx": r"harry allen", "clark": ["00533"], "ndep": [], "terms": ["Harry Allen"]},
    "L100000402119": {"name": "Higgins generating station", "rx": r"higgins", "clark": ["01550"], "ndep": [], "terms": ["Higgins"]},
    "L100000402120": {"name": "Las Vegas generating station", "rx": r"las vegas generating", "clark": ["00329"], "ndep": [], "terms": ["Las Vegas Generating"]},
    "L100001080993": {"name": "Monarch Data Center power station", "rx": r"monarch (data|dc)|copia", "clark": [], "ndep": [],
                      "search": [(197, "COPIA*"), (198, "MONARCH*"), (197, "MONARCH*")], "terms": ["Monarch", "Copia"]},
    "L100000401666": {"name": "Nevada cogeneration Associates 1 power station", "rx": r"nevada cogeneration associates (#|no\.? ?)?1", "clark": ["00360"], "ndep": [], "terms": ["Nevada Cogeneration"]},
    "L100000401665": {"name": "Nevada cogeneration Associates 2 power station", "rx": r"nevada cogeneration associates (#|no\.? ?)?2", "clark": [], "ndep": [], "terms": ["Nevada Cogeneration"]},
    "L100001084862": {"name": "Nexus Fulcrum Power Plant", "rx": r"nexus fulcrum|sierra biofuel", "clark": [], "ndep": ["A0921"],
                      "search": [(197, "NEXUS FULCRUM*"), (198, "SIERRA BIOFUEL*")], "terms": ["Nexus Fulcrum", "Sierra Biofuels"]},
    "L100000104045": {"name": "North Valmy Station", "rx": r"north valmy|valmy", "clark": [], "ndep": ["A0375"], "search": [(198, "NORTH VALMY*")], "terms": ["North Valmy"]},
    "L100001090338": {"name": "Peru Ridge self-generation power station", "rx": r"peru ridge|fleet data", "clark": [], "ndep": ["A2622"],
                      "search": [(198, "PERU RIDGE*"), (197, "FLEET DATA*")], "terms": ["Peru Ridge", "Fleet Data Centers"]},
    "L100000401664": {"name": "Saguaro power (NV) station", "rx": r"saguaro power", "clark": ["00393"], "ndep": [], "terms": ["Saguaro Power"]},
    "L100000401584": {"name": "Silverhawk power station", "rx": r"silverhawk", "clark": ["01584"], "ndep": [], "terms": ["Silverhawk"]},
    "L100001090335": {"name": "South Valley power station", "rx": r"south valley (technology|power|plant)|fleet data", "clark": [], "ndep": ["A2745"],
                      "search": [(198, "SOUTH VALLEY*")], "terms": ["South Valley", "Fleet Data Centers"]},
    "L100001083817": {"name": "Stella power station", "rx": r"stella power", "clark": [], "ndep": ["A2775"], "search": [(198, "STELLA POWER*"), (197, "STELLA POWER*")], "terms": ["Stella"]},
    "L100000402121": {"name": "Sun Peak generating station", "rx": r"sun peak", "clark": ["00423"], "ndep": [], "terms": ["Sun Peak"]},
    "L100000104048": {"name": "TS Power Plant", "rx": r"\bTS power|nevada gold energy", "clark": [], "ndep": ["A0359"], "search": [(198, "TS POWER*")], "terms": ["TS Power"]},
    "L100000402275": {"name": "Tracy power station", "rx": r"tracy (generating|power|station)", "clark": [], "ndep": ["A0029"], "search": [(198, "TRACY GENERATING*")], "terms": ["Tracy Generating"]},
    "L100000408877": {"name": "Western 102 power station", "rx": r"western 102", "clark": [], "ndep": ["A0016"], "search": [(198, "WESTERN 102*")], "terms": ["Western 102"]},
}
# Sweeps that list every power or data center facility NDEP holds: the permit number prefix (SIC code) with the document type PERMIT.
SWEEPS = [(f"AP4911{d}*", f"electric services (SIC 4911), permit numbers starting AP4911{d}") for d in "0123456789"] + [("AP7374*", "data processing (SIC 7374)"), ("AP7375*", "data processing and information retrieval (SIC 7375)"),
          ("AP4931*", "electric and other services combined"), ("AP7379*", "computer services")]
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|server farm|hosting|\bAI\b|supernap|"
                     r"switch,? (ltd|inc)|vantage|novva|tract (data|reno|llc|inc)|fleet data|amazon|google|microsoft|aligned|stack infra|cyrus|qts|equinix|"
                     r"apple (inc|data)|meta platforms|oracle|colovore|rno ?- ?\d|nxt|silver slate|mecp|technology park", re.I)
ATO_NAME = re.compile(DC_NAME.pattern + r"|power plant|generating|generation|cogen|turbine|peaker|power (company|partners)", re.I)
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|utilit|diesel|peak", re.I)
NOISE = re.compile(r"solar|wind|geotherm|landfill|gasoline|casino|hotel|resort|concrete|asphalt|aggregate|mine|mining|cement|quarry|"
                   r"school|hospital|prison|correction|airport|compressor|pipeline|lng|water", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|"
                       r"megawatt|\bMW\b|kilowatt|\bkW\b|MMBtu|horsepower|\bhp\b", re.I)
WANT_DOC = re.compile(r"PERMIT$|PERMIT APPLICATION|PUBLIC NOTICE|ENGINEERING|EVALUATION|TECHNICAL|APPLICATION|SOURCE SUMMARY|TITLE V|CLASS", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


# ---------------------------------------------------------------- network ---

def fetch(url, tries=3, **kw):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=kw.pop("timeout", 120), **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed three times: {last}")
    return None


def ndep_post(path, body, tries=3):
    for i in range(tries):
        try:
            r = requests.post(NDEP + path, json=body, headers=UA, timeout=240)
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(4 * (i + 1))
    report_failure(NDEP + path, "000", "POST failed three times")
    return None


def ndep_doc_url(token):
    return f"{NDEP}/Document/{urllib.parse.quote(token, safe='')}/"


# ------------------------------------------------------------ NDEP OnBase ---

def parse_ndep(payload):
    """Rows of an NDEP air permit search: token, facility number, document category, permit number, air case, company,
    facility name, class and the document label. Columns are matched by their heading, so a reordered reply still parses."""
    heads = [(c.get("Heading") or "") for c in (payload or {}).get("DisplayColumns") or []]
    out = []
    for x in (payload or {}).get("Data") or []:
        vals = [c.get("Value", "") for c in x.get("DisplayColumnValues") or []]
        row = dict(zip(heads, vals)) if heads else {}

        def col(sub):
            return clean_ws(next((v for h, v in row.items() if sub.lower() in h.lower()), ""))
        out.append({"token": x.get("ID", ""), "fid": col("Facility Identification"), "category": col("Document Type - NDEP"),
                    "permit": col("Permit Number"), "case": col("Air Case"), "company": col("Company Name"),
                    "facility": col("Facility Name"), "class": col("Class"), "label": clean_ws(vals[-1]) if vals else ""})
    return out


def ndep_search(kws, doc_type=None, limit=1500):
    body = {"QueryID": "113", "Keywords": [{"ID": k, "Value": v} for k, v in kws] + ([{"ID": 202, "Value": doc_type}] if doc_type else []),
            "QueryLimit": limit}
    payload = ndep_post("/CustomQuery/KeywordSearch", body)
    if payload is None:
        return None, False
    return parse_ndep(payload), bool(payload.get("Truncated"))


def group_ndep(rows):
    """{(facility number, permit number): facility record} with the most common facility and company name and the documents."""
    out = {}
    for r in rows:
        k = (r["fid"], r["permit"])
        f = out.setdefault(k, {"fid": r["fid"], "permit": r["permit"], "names": Counter(), "companies": Counter(), "classes": Counter(), "docs": []})
        f["names"][r["facility"]] += 1
        f["companies"][r["company"]] += 1
        f["classes"][r["class"]] += 1
        if r["token"] not in {d["token"] for d in f["docs"]}:
            f["docs"].append({"token": r["token"], "category": r["category"], "label": r["label"], "case": r["case"]})
    for f in out.values():
        f["name"] = f["names"].most_common(1)[0][0]
        f["company"] = f["companies"].most_common(1)[0][0]
        f["class"] = (f["classes"].most_common(1)[0][0] if f["classes"] else "")
    return out


def pdf_text(path, first=80):
    try:
        return subprocess.run(["pdftotext", "-layout", "-l", str(first), str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def ocr_first(path, pages=4):
    tmp = Path(path).with_suffix(".ocr")
    tmp.mkdir(exist_ok=True)
    out = []
    try:
        subprocess.run(["pdftoppm", "-r", "130", "-f", "1", "-l", str(pages), "-png", str(path), str(tmp / "p")], capture_output=True, timeout=300)
        for png in sorted(tmp.glob("p*.png")):
            out.append(subprocess.run(["tesseract", str(png), "-", "-l", "eng"], capture_output=True, text=True, timeout=300).stdout)
            png.unlink()
    except (subprocess.SubprocessError, OSError):
        pass
    try:
        tmp.rmdir()
    except OSError:
        pass
    return "\n".join(out)


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def get_pdf(url, path, route, max_mb=60):
    """Download one PDF into the cache (reused on a later run) and write its text. Returns (state, text)."""
    txt = path.with_suffix(".txt")
    if txt.exists():
        return "read", txt.read_text(encoding="utf-8", errors="replace")
    if not path.exists():
        r = None
        for i in range(3):
            try:
                r = requests.get(url, headers=UA, timeout=300)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                r = None
            time.sleep(3 * (i + 1))
        if r is None or r.status_code != 200:
            report_failure(url, getattr(r, "status_code", "000"), "document GET failed three times")
            return "not read", ""
        if r.content[:4] != b"%PDF" or len(r.content) > max_mb * 1_000_000:
            return "not read (not a PDF or over the size cap)", ""
        path.write_bytes(r.content)
        log_download(path, url, route)
    text = pdf_text(path)
    state = "read"
    if len(text.strip()) < 200:
        text = ocr_first(path)
        state = "read by OCR (first four pages only)" if text.strip() else "saved, no text"
    txt.write_text(text, encoding="utf-8")
    log_download(txt, url, route + " (text of the saved PDF)")
    return state, text


def ndep_facility_docs(fac, folder, limit):
    """Read the permit documents of one NDEP facility: PERMIT category first, then applications and notices; never compliance reports."""
    docs = [d for d in fac["docs"] if d["category"] in ("PERMIT", "PERMIT APPLICATION AND CORRESPONDENCE") or WANT_DOC.search(d["label"])]
    docs.sort(key=lambda d: (0 if d["category"] == "PERMIT" else 1, 0 if re.search(r"PUBLIC NOTICE|PERMIT|APPLICATION", d["label"]) else 1))
    out = []
    for d in docs[:limit]:
        url = ndep_doc_url(d["token"])
        state, text = get_pdf(url, folder / (slug(fac["fid"] + "_" + fac["permit"] + "_" + d["token"][:24]) + ".pdf"), "harvest_permits: NDEP OnBase document")
        out.append({"name": f"{d['category']}: {d['label']}", "url": url, "state": state, "date": "", "facts": doc_facts(text) if text else {}})
    return out


# ------------------------------------------------------- notices (NDEP) ---

def parse_ndep_notices(html):
    """Rows of the NDEP news and public notices list: date, title, summary and link."""
    t = clean(html)
    out = []
    for m in re.finditer(r"Date ([A-Z][a-z]+ \d{1,2}, \d{4}) (.*?) Read More", t):
        body = m.group(2)
        out.append({"date": m.group(1), "text": body[:400]})
    links = re.findall(r'href="(/posts/[a-z0-9-]+)"[^>]*>\s*Read More', html)
    for r, ln in zip(out, links):
        r["url"] = "https://ndep.nv.gov" + ln
    for r in out:
        r.setdefault("url", "")
        r["bapc"] = bool(re.search(r"BAPC|air quality|air pollution|AQOP|Class I", r["text"], re.I))
    return out


def live_reachable(url):
    """One quick direct try. ndep.nv.gov timed out on every route on 2026-12-09, and the fetch ladder spends minutes proving it per page."""
    try:
        return requests.get(url, headers=UA, timeout=15).status_code == 200
    except requests.RequestException:
        return False


def read_ndep_notices(pages=3):
    """The air rows of the newest NDEP notice pages: the live page when it answers, else the Wayback copy."""
    rows, states = [], []
    live = live_reachable(NDEP_NOTICES)
    if not live:
        report_failure(NDEP_NOTICES, "000", "no answer in 15 seconds from this network; read from Wayback instead")
    for p in range(1, pages + 1):
        url = NDEP_NOTICES if p == 1 else f"{NDEP_NOTICES}/P{5 * (p - 1)}"
        text = ""
        if live:
            page = get(url, timeout=60)
            text = page.text if page.status == "200" else ""
        if not text:
            wb = wayback_url(url)
            if wb:
                r = fetch(wb, tries=2)
                text = r.text if r else ""
                states.append(f"{url} read from the Wayback copy {wb}")
        if not text:
            states.append(f"{url} not read live or from Wayback")
            continue
        rows += parse_ndep_notices(text)
    return [r for r in rows if r["bapc"]], "; ".join(states) or "read live"


# ----------------------------------------------------------- Clark County ---

def parse_title_v(html):
    """Rows of the Clark County Active Title V Permits table: permit number, company, facility, permit and TSD addresses, issued, expires."""
    out = []
    for m in re.finditer(r"<div>\s*<div>(\d{5})</div>\s*<div>(.*?)</div>\s*<div>(.*?)</div>\s*<div>(.*?)</div>\s*<div>(.*?)</div>", html, re.S):
        sid, co, fac, iss, exp = m.groups()
        name = clean_ws(clean(re.sub(r"<br>.*", "", fac, flags=re.S)))
        links = [{"label": clean_ws(clean(lb)), "url": u.replace("&#x26;", "&").replace("&amp;", "&")}
                 for u, lb in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', fac, re.S)]
        for lk in links:
            if lk["url"].startswith("/"):
                lk["url"] = "https://www.clarkcountynv.gov" + lk["url"]
        out.append({"id": sid, "company": clean_ws(clean(co)), "facility": name, "issued": clean_ws(clean(iss)), "expires": clean_ws(clean(exp)), "links": links})
    return out


def parse_atos(html):
    """Rows of the Active ATOs page (a div table): source ID, source name, issuance date, category."""
    return [{"id": m.group(1), "name": clean_ws(clean(m.group(2))), "issued": m.group(3), "category": clean_ws(clean(m.group(4)))[:60]}
            for m in re.finditer(r"<div>\s*<div>(\d{5})</div>\s*<div>(.*?)</div>\s*<div>(\d{2}/\d{2}/\d{4})</div>\s*<div>(.*?)</div>", html, re.S)]


def parse_publicinput(html, base):
    """Notices on a Clark County PublicInput page: posted date, title, source ID and name, address."""
    out = []
    for m in re.finditer(r"Posted ([A-Z][a-z]+ \d{1,2}, \d{4}) — (.*?) Posted [A-Za-z]+, .*? Click to View/Comment", clean(html)):
        title = m.group(2).strip()
        sid = re.search(r"Source ID:? ?(\d{5})\s*[-—,]?\s*(.*)", title)
        out.append({"posted": m.group(1), "title": title[:200], "source_id": sid.group(1) if sid else "", "source": (sid.group(2).strip()[:120] if sid else "")})
    links = re.findall(r'href="(/[a-z]\d{4,6}(?:\?lang=en)?)"', html)
    for r, ln in zip(out, links):
        r["url"] = base.split("/", 3)[0] + "//" + base.split("/")[2] + ln
    for r in out:
        r.setdefault("url", base)
    return out


# ------------------------------------------------------------- Washoe ---

def parse_nnph(html):
    """Notices of proposed action on the NNPH outreach page: the notice, draft permit and technical support document addresses by permit number."""
    out = defaultdict(dict)
    for href in re.findall(r'href="([^"]*notice-of-proposed-action/(\d{4})/([A-Za-z0-9_-]+?)_(NPA|PTC|PTO|TSD|ATC)\.pdf)"', html):
        path, year, base, kind = href
        out[(year, base)][kind] = "https://www.nnph.org/files/air-quality/public-notices/notice-of-proposed-action/" + f"{year}/{base}_{kind}.pdf"
    return [{"year": y, "permit": b, "links": v} for (y, b), v in sorted(out.items(), reverse=True)]


# ------------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "source_id": f.get("SourceID", ""), "registry": f.get("RegistryID", ""), "programs": f.get("AIRPrograms", ""),
                    "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "NV", "p_sic": "4911", "p_act": "Y"})
    if not r:
        return None
    res = r.json().get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while len(out) < total and page <= 10:
        rows = []
        for _ in range(6):
            g = fetch(ECHO + "air_rest_services.get_qid", params={"qid": qid, "pageno": page, "output": "JSON"})
            rows = parse_echo(g.json()) if g else []
            if rows:
                break
            time.sleep(3)
        if not rows:
            break
        out += rows
        page += 1
    return out or None


# ---------------------------------------------------------------- matching ---

def is_power(name, company=""):
    blob = f"{name} {company}"
    if DC_NAME.search(blob):
        return True
    return bool(POWER_NAME.search(blob)) and not NOISE.search(blob)


def plant_of(name, company="", fid="", sid=""):
    for pid, p in PLANTS.items():
        if (fid and fid in p["ndep"]) or (sid and sid in p["clark"]):
            return pid
    for pid, p in PLANTS.items():
        if (p["ndep"] or p["clark"]) and (fid or sid):
            continue
        if re.search(p["rx"], f"{name} {company}", re.I):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Nevada":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def ndep_line(f):
    return (f"- NDEP air permit record: {f['name']}, facility {f['fid']}, permit {f['permit']}, company {f['company']}, class {f['class'] or 'not shown'}, "
            f"{len(f['docs'])} documents on file")


def clark_line(t):
    return f"- Clark County Title V permit {t['id']}: {t['company']}, {t['facility']}, issued {t['issued']}, expires {t['expires']}"


def write_index(path, plant, ndep, clark, docs, notices, echo):
    L = [f"# Nevada air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the NDEP public document search (every county except Clark and Washoe), the Clark County Division of Air Quality Title V list, "
         "authority to construct list and public participation notices, the Northern Nevada Public Health notices (Washoe County) and EPA ECHO "
         "(cross-check). Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not ndep and not clark and not notices:
        L += ["No NDEP record, Clark County Title V permit or open notice matched this plant by name or id. That does not mean it has no permit. "
              "Search the NDEP document search by company and by the owner's parent name, check the Clark County Active ATOs list by source name, "
              "and read _unmatched.md for power-like facilities in the same county. A plant not built yet may hold only an application.", ""]
    L += [ndep_line(f) for f in ndep] + [clark_line(t) for t in clark]
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L.append(f"- Notice: {n.get('title') or n.get('text', '')[:200]}, {n.get('date') or n.get('posted', '')}, {n.get('url', '')}")
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, source ID {e['source_id']}, programs {e['programs']}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_ndep(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky and Arkansas write)."""
    sic = re.match(r"AP(\d{4})", f["permit"] or "")
    return {"key": f"ndep-{f['fid']}-{f['permit']}", "name": f["name"], "source": "NDEP OnBase", "company": f["company"], "county": "", "city": "",
            "address": "", "codes": [c for c in (sic.group(1) if sic else "", f["class"]) if c], "ndep_id": f["fid"],
            "permits": [{"number": f["permit"], "type": f["class"], "status": ""}] if f["permit"] else [],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs if d["state"].startswith("read")], "activities": []}


def contract_clark(t, docs=()):
    return {"key": f"clark-{t['id']}", "name": t["facility"], "source": "Clark County Title V list", "company": t["company"], "county": "Clark", "city": "",
            "address": "", "codes": ["Title V"], "permits": [{"number": t["id"], "type": "Title V", "status": f"issued {t['issued']}"}],
            "docs": [{"name": lk["label"], "url": lk["url"], "date": t["issued"]} for lk in t["links"] if lk["url"].startswith("http")], "activities": []}


def run(ndep_by_plant, ndep_sweeps, tv, atos, clark_notices, ndep_notices, nnph, echo, plants, out_dir, hv_dir, docs_per=True, doc_limit=4,
        unmatched_docs=12, stamp=None, fetch_docs=ndep_facility_docs, notice_state=""):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    pids = {p["id"] for p in plants}
    by_ndep = {p["id"]: [] for p in plants}
    seen_keys = set()
    for pid, facs in ndep_by_plant.items():
        for k, f in facs.items():
            if pid in by_ndep and k not in seen_keys:
                by_ndep[pid].append(f)
                seen_keys.add(k)
    unmatched = []
    for k, f in ndep_sweeps.items():
        if k in seen_keys:
            continue
        pid = plant_of(f["name"], f["company"], fid=f["fid"])
        if pid in by_ndep:
            by_ndep[pid].append(f)
            seen_keys.add(k)
        elif is_power(f["name"], f["company"]):
            unmatched.append(f)
    by_clark = {p["id"]: [t for t in tv if plant_of(t["facility"], t["company"], sid=t["id"]) == p["id"]] for p in plants}
    tv_other = [t for t in tv if plant_of(t["facility"], t["company"], sid=t["id"]) not in pids and is_power(t["facility"], t["company"])]
    notes_by = {p["id"]: [] for p in plants}
    for n in ndep_notices + clark_notices:
        blob = (n.get("text") or "") + " " + (n.get("title") or "")
        for p in plants:
            if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], blob, re.I):
                notes_by[p["id"]].append(n)
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)
                         or e["source_id"] in PLANTS.get(p["id"], {"clark": []})["clark"]] for p in plants}
    echo_used = {id(e) for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if id(e) not in echo_used]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "ndep_notice_state": notice_state, "title_v_rows": len(tv), "ato_rows": len(atos),
             "clark_notices": len(clark_notices), "ndep_notices": len(ndep_notices), "nnph_notices": len(nnph), "echo_rows": len(echo), "plants": {}}
    matched_out, docs_by_key = [], {}
    for p in plants:
        docs = []
        if docs_per:
            for f in by_ndep[p["id"]]:
                d = fetch_docs(f, out_dir / "docs", doc_limit)
                docs_by_key[(f["fid"], f["permit"])] = d
                docs += d
        for t in by_clark[p["id"]]:
            docs += [{"name": f"{t['facility']}, {lk['label']}", "url": lk["url"], "state": "listed", "facts": {}} for lk in t["links"] if lk["url"].startswith("http")]
        write_index(out_dir / f"{p['id']}.md", p, by_ndep[p["id"]], by_clark[p["id"]], docs, notes_by[p["id"]], echo_by[p["id"]])
        matched_out += [contract_ndep(f, docs_by_key.get((f["fid"], f["permit"]), [])) for f in by_ndep[p["id"]]] + [contract_clark(t) for t in by_clark[p["id"]]]
        index["plants"][p["id"]] = {"name": p["name"], "ndep": [f"{f['fid']}/{f['permit']}" for f in by_ndep[p["id"]]], "clark_title_v": [t["id"] for t in by_clark[p["id"]]],
                                    "notices": len(notes_by[p["id"]]), "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    unmatched.sort(key=lambda f: (0 if DC_NAME.search(f["name"] + f["company"]) else 1, f["name"]))
    if docs_per:
        for f in unmatched[:unmatched_docs]:
            docs_by_key[(f["fid"], f["permit"])] = fetch_docs(f, out_dir / "docs", 2)
    L = ["# Nevada facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", "", "## NDEP (every county except Clark and Washoe)", ""]
    for f in unmatched:
        L += [f"### {f['name']} ({f['fid']}, {f['permit']})", ndep_line(f)]
        for d in docs_by_key.get((f["fid"], f["permit"]), []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    L += ["## Clark County Title V permits that match no GEM plant but look like power or data center sites", ""]
    L += [clark_line(t) + " " + " ".join(lk["url"] for lk in t["links"]) for t in tv_other] or ["None."]
    L += ["", "## Clark County authorities to construct (source name looks like a data center or power site)", ""]
    L += [f"- {a['id']} {a['name']}, issued {a['issued']}, {a['category']}" for a in atos if ATO_NAME.search(a["name"])] or ["None."]
    L += ["", "## ECHO electric power facilities (cross-check) with no GEM plant matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, source ID {e['source_id']}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Nevada air permit public notices", "", f"NDEP notice list: {notice_state or 'not read'}", "", "## NDEP (Bureau of Air Pollution Control rows)", ""]
    N += [f"- {n['date']}: {n['text'][:240]} {n['url']}" for n in ndep_notices] or ["None."]
    N += ["", "## Clark County Division of Air Quality", ""]
    N += [f"- {n['posted']}: {n['title']} {n['url']}" for n in clark_notices] or ["None."]
    N += ["", "## Northern Nevada Public Health (Washoe County) notices of proposed action", ""]
    N += [f"- {n['year']} {n['permit']}: " + " ".join(f"{k} {v}" for k, v in n["links"].items()) for n in nnph] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f"{f['fid']}/{f['permit']}" for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_ndep(f, docs_by_key.get((f["fid"], f["permit"]), [])) for f in unmatched] + [contract_clark(t) for t in tv_other]
    unmatched_out += [{"key": f"clark-ato-{a['id']}", "name": a["name"], "source": "Clark County Active ATOs", "company": "", "county": "Clark", "city": "", "address": "",
                       "codes": [a["category"]], "permits": [{"number": a["id"], "type": "ATO", "status": f"issued {a['issued']}"}], "docs": [], "activities": []}
                      for a in atos if ATO_NAME.search(a["name"])]
    unmatched_out += [{"key": f"echo-{e['source_id'] or slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"], "city": e["city"],
                       "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [{"number": e["source_id"]}] if e["source_id"] else [],
                       "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out, "matched": matched_out,
                                                       "notices": {"ndep": ndep_notices, "clark": clark_notices, "nnph": nnph}}, indent=1), encoding="utf-8")
    S = [f"# Nevada air permit harvest, {stamp}", "",
         f"NDEP facilities matched or listed: {len(seen_keys)}. Clark Title V rows: {len(tv)}. Clark authorities to construct: {len(atos)}. Notices: {len(ndep_notices)} NDEP, "
         f"{len(clark_notices)} Clark, {len(nnph)} Washoe. ECHO rows: {len(echo)}. Plants: {len(plants)}. Unmatched power-like NDEP facilities: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_ndep[p['id']])} NDEP records, {len(by_clark[p['id']])} Clark Title V permits, {len(notes_by[p['id']])} notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def read_all(plants_wanted, sweeps=True):
    """All network reads: returns the arguments of run()."""
    ndep_by_plant = {}
    for pid in plants_wanted:
        p = PLANTS.get(pid)
        if not p:
            continue
        rows = []
        for kid, val in p.get("search", []):
            got, trunc = ndep_search([(kid, val)], doc_type="PERMIT")
            rows += got or []
            got2, _ = ndep_search([(kid, val)], doc_type="PERMIT APPLICATION AND CORRESPONDENCE")
            rows += got2 or []
        for fid in p["ndep"]:
            got, _ = ndep_search([(195, fid)], doc_type="PERMIT")
            rows += got or []
            got2, _ = ndep_search([(195, fid)], doc_type="PERMIT APPLICATION AND CORRESPONDENCE")
            rows += got2 or []
        facs = group_ndep(rows)
        if p["ndep"]:
            # a facility number checked by hand wins: the search also returns other plants' records filed under a shared company name
            facs = {k: v for k, v in facs.items() if v["fid"] in p["ndep"]}
        ndep_by_plant[pid] = facs
        log(f"{p['name']}: {sum(len(f['docs']) for f in ndep_by_plant[pid].values())} NDEP documents in {len(ndep_by_plant[pid])} records")
    sweeps_out = {}
    if sweeps:
        for pn, label in SWEEPS:
            rows, trunc = ndep_search([(196, pn)], doc_type="PERMIT")
            sweeps_out.update(group_ndep(rows or []))
            log(f"sweep {pn} ({label}): {len(rows or [])} rows{' (truncated)' if trunc else ''}")
    tv_page, ato_page = get(CLARK_TV, timeout=120), get(CLARK_ATO, timeout=120)
    tv = parse_title_v(tv_page.text) if tv_page.status == "200" else []
    atos = parse_atos(ato_page.text) if ato_page.status == "200" else []
    clark_notices = []
    for u in CLARK_NOTICES:
        pg = get(u, timeout=120)
        if pg.status == "200":
            for n in parse_publicinput(pg.text, u):
                if n["url"] not in {x["url"] for x in clark_notices}:
                    clark_notices.append(n)
    ndep_notices, notice_state = read_ndep_notices()
    nn = get(NNPH_NOTICES, timeout=120)
    nnph = parse_nnph(nn.text) if nn.status == "200" else []
    echo = read_echo() or []
    log(f"Clark Title V {len(tv)}, ATOs {len(atos)}, Clark notices {len(clark_notices)}, NDEP notices {len(ndep_notices)} ({notice_state}), NNPH {len(nnph)}, ECHO {len(echo)}")
    return ndep_by_plant, sweeps_out, tv, atos, clark_notices, ndep_notices, nnph, echo, notice_state


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=4, help="NDEP documents read per matched facility")
    ap.add_argument("--unmatched-docs", type=int, default=12, help="power-like or data center facilities with no plant whose permits are read (two documents each)")
    ap.add_argument("--no-sweeps", action="store_true", help="skip the permit number sweeps (faster smoke run)")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    ndep_by_plant, sweeps, tv, atos, cn, nn, nnph, echo, notice_state = read_all([p["id"] for p in plants], sweeps=not args.no_sweeps)
    index = run(ndep_by_plant, sweeps, tv, atos, cn, nn, nnph, echo, plants, out_dir, hv_dir, docs_per=not args.no_docs, doc_limit=args.docs,
                unmatched_docs=args.unmatched_docs, notice_state=notice_state)
    log(f"done: {len(index['unmatched'])} unmatched power-like NDEP facilities")


if __name__ == "__main__":
    main()
