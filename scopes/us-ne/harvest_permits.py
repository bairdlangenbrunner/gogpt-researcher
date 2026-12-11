"""
Harvest Nebraska air permit records before a research sweep (scope us-ne).

Nebraska's Department of Water, Energy and Environment (DWEE, formerly the Department of Environment and Energy, NDEE) issues
air construction and operating permits for the whole state except two local programs (Lincoln and Lancaster County, and Omaha
and Douglas County; see scopes/us-ne/plan.md, those files are not online). Its complete record is a Hyland OnBase Public Access
store, https://ecmp.nebraska.gov/PublicAccess/, with an open JSON service (found 2026-12-10, no login):

  GET  /api/CustomQuery                    the 25 queries. Query 340 "DEQ IIS Facility Program Viewing" is the one used.
  POST /api/Keywords {"QueryID": 340}      its keywords: 114 DEQ Facility Number (the DWEE record number), 115 DEQ Program (AIR), 116 DEQ Program ID (the facility).
  POST /api/CustomQuery/KeywordSearch      {"QueryID": 340, "Keywords": [{"ID": "115", "Value": "AIR"}], "FromDate": "2026-11-01",
                                           "ToDate": "2026-12-10", "QueryLimit": 0}. Each row: ID (an opaque token), document
                                           date, document type (DEQ Application, Draft Permit, Issued Permit, Public Notice,
                                           Fact Sheet, Review, Letter, Memo - External, Notification, Report and others),
                                           description (CONSTRUCTION, OPERATING, a general permit name), facility number ("067 00036":
                                           the county's federal code, then five digits) and program ID (the application number).
                                           Truncated is true when the list was cut off, so the sweep halves a cut window.
  GET  /api/Document/<url-quoted ID>/?ViewerMode=PDF   the document. The token is stable enough to cite for a day; the harvester
                                           also records the facility number and program ID so a person can search it again.

A row never names the plant. A permit names the holder and the source location in its first page. Names also come from EPA ECHO
(air_rest_services.get_facilities, state air ID "NE" + "00000031" + county code + five digits = "NE0000003106700036" for
facility 067 00036), which lists 4,609 active Nebraska air facilities. The DWEE public notice list
(https://dwee.nebraska.gov/news-events/public-notices, air section) is the notice feed, not the complete record.

Steps:
  1. Sweep every AIR document since --since (default 2024-01-01) in month windows; read the ECHO list; read the notice list.
  2. Match facilities to GEM plants (PLANTS below: a name pattern and the county code) and pick the power-like and data center
     facilities that match no plant.
  3. Download the permit documents of each matched facility and of the unmatched power-like and data center ones (newest
     construction permit, draft permit, application and fact sheet first), extract text with pdftotext (OCR on the first pages when
     a scan) and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-ne/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and
     batches/us-ne/harvest/facilities.json (data_center_fleets.py and build_state_brief.py read it).

Nothing here is cited; the addresses it prints are the addresses a note may cite.

Usage (from the repo root):
    python scopes/us-ne/harvest_permits.py                      # everything
    python scopes/us-ne/harvest_permits.py --no-docs            # indexes only, no PDF downloads
    python scopes/us-ne/harvest_permits.py --since 2025-06-01 --plants L100001048166
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from collections import defaultdict
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, clean, clean_ws, get, harvest_out, log_download, pick, report_failure)  # noqa: E402

SCOPE = "us-ne"
API = "https://ecmp.nebraska.gov/PublicAccess/api"
SEARCH = API + "/CustomQuery/KeywordSearch"
QUERY_ID = 340
NOTICES = "https://dwee.nebraska.gov/news-events/public-notices"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# GEM plant -> name pattern and the county code (federal FIPS, the first three digits of a facility number), set 2026-12-10.
PLANTS = {
    "L100000402113": {"name": "Beatrice power station", "rx": r"beatrice power|nppd beatrice|beatrice station", "fips": "067"},
    "L100000401787": {"name": "C W Burdick power station", "rx": r"burdick", "fips": "079"},
    "L100000402114": {"name": "Canaday power station", "rx": r"canaday", "fips": "073"},
    "L100000402172": {"name": "Cass County power station", "rx": r"cass county (power|station|balancing)|oppd.*cass", "fips": "025"},
    "L100000402115": {"name": "Hallam power station", "rx": r"hallam (power|station|peak)", "fips": "109"},
    "L100000409239": {"name": "Hebron power station", "rx": r"hebron", "fips": "169"},
    "L100000408873": {"name": "Jones Street Station", "rx": r"jones street", "fips": "055"},
    "L100000409238": {"name": "McCook power station", "rx": r"mccook", "fips": "145"},
    "L100000104041": {"name": "North Omaha Station", "rx": r"north omaha", "fips": "055"},
    "L100001048166": {"name": "Princeton Road Station", "rx": r"princeton road|sheldon (station|power)|nppd.*hallam", "fips": "109"},
    "L100000402047": {"name": "Rokeby power station", "rx": r"rokeby", "fips": "109"},
    "L100000402174": {"name": "Sarpy County power station", "rx": r"sarpy county (power|station)", "fips": "153"},
    "L100000408880": {"name": "Standing Bear Lake Station", "rx": r"standing bear", "fips": "055"},
    "L100000402048": {"name": "Terry Bundy generating station", "rx": r"terry bundy", "fips": "109"},
    "L100000407374": {"name": "Turtle Creek power station", "rx": r"turtle creek", "fips": "153"},
}
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|server farm|hosting|colocation|\bAI\b|"
                     r"amazon|google|microsoft|meta platforms|facebook|aligned|stack infra|cyrus|qts|equinix|switch,? (ltd|inc)|"
                     r"vantage|tierpoint|flexential|cloud|digital realty|apple (inc|data)|oracle|tenaska", re.I)
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|utilit|diesel|peak|light plant|public power|nppd|oppd", re.I)
NOISE = re.compile(r"solar|wind|landfill|gasoline|casino|hotel|school|hospital|prison|airport|compressor|pipeline|lng|ethanol|feed|"
                   r"concrete|asphalt|quarry|grain|elevator|dairy|meat|packing|farm", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|megawatt|\bMW\b|kilowatt|\bkW\b|"
                       r"MMBtu|horsepower|\bhp\b", re.I)
WANT_TYPE = ("DEQ Issued Permit", "DEQ Draft Permit", "DEQ Application", "DEQ Fact Sheet", "DEQ Public Notice", "DEQ Review")


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


# ---------------------------------------------------------------- network ---

def api_post(path, body, tries=3):
    last = ""
    for i in range(tries):
        try:
            r = requests.post(API + path, json=body, headers=UA, timeout=240)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(4 * (i + 1))
    report_failure(API + path, "000", f"POST failed three times: {last}")
    return None


def doc_url(token):
    return f"{API}/Document/{urllib.parse.quote(token, safe='')}/?ViewerMode=PDF"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


# ------------------------------------------------------------ OnBase rows ---

def parse_rows(payload):
    """Rows of a KeywordSearch reply. Columns are matched by their heading, so a reordered reply still parses."""
    heads = [(c.get("Heading") or "") for c in (payload or {}).get("DisplayColumns") or []]
    out = []
    for x in (payload or {}).get("Data") or []:
        vals = [c.get("Value", "") for c in x.get("DisplayColumnValues") or []]
        row = dict(zip(heads, vals))

        def col(sub):
            return clean_ws(next((v for h, v in row.items() if sub.lower() in h.lower()), ""))
        # The heading "DEQ Program ID" holds the facility ("AIR 153 00196"); "DEQ Facility Number" holds the DWEE
        # record number the permit prints as "NDWEE ID" (116017). The names are the other way round from what they suggest.
        out.append({"token": x.get("ID", ""), "date": us_date(col("Document Date")), "type": col("Document Type"), "desc": col("Description"),
                    "fnum": norm_fnum(col("Program ID")), "program": "AIR", "pid": col("Facility Number"), "name": clean_ws(x.get("Name", ""))})
    return out


def norm_fnum(s):
    """'AIR 055-03501', '067 00036' and '06700036' to '067 00036'; general permit placeholders (777 ...) stay as they are."""
    d = re.sub(r"\D", "", s or "")
    return f"{d[:3]} {d[3:8]}" if len(d) >= 8 else clean_ws(s)


def month_windows(since, until):
    cur = since
    while cur <= until:
        nxt = (cur.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
        yield cur, min(nxt - dt.timedelta(days=1), until)
        cur = nxt


def sweep(since, until, search=None, depth=0):
    """Every AIR document dated since..until. A cut-off window is halved until it fits."""
    search = search or (lambda a, b: api_post("/CustomQuery/KeywordSearch", {
        "QueryID": QUERY_ID, "Keywords": [{"ID": "115", "Value": "AIR"}], "FromDate": a.isoformat(), "ToDate": b.isoformat(), "QueryLimit": 0}))
    payload = search(since, until)
    if payload is None:
        return None
    rows = parse_rows(payload)
    if payload.get("Truncated") and (until - since).days >= 1 and depth < 6:
        mid = since + (until - since) // 2
        a, b = sweep(since, mid, search, depth + 1), sweep(mid + dt.timedelta(days=1), until, search, depth + 1)
        return (a or []) + (b or [])
    return rows


def by_facility(rows):
    out = defaultdict(lambda: {"fnum": "", "docs": [], "pids": set(), "descs": set()})
    seen = set()
    for r in rows:
        if r["token"] in seen or not r["fnum"]:
            continue
        seen.add(r["token"])
        f = out[r["fnum"]]
        f["fnum"] = r["fnum"]
        f["docs"].append(r)
        f["pids"].add(r["pid"])
        if r["desc"]:
            f["descs"].add(r["desc"])
    for f in out.values():
        f["docs"].sort(key=lambda d: d["date"], reverse=True)
    return dict(out)


# ----------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        sid = f.get("SourceID") or ""
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "sic": f.get("FacSICDescs", "") or "", "source_id": sid, "registry": f.get("RegistryID", ""), "fnum": fnum_of_source_id(sid),
                    "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def fnum_of_source_id(sid):
    """'NE0000003101300022' to '013 00022' (the last eight digits: county code, then the facility number)."""
    d = re.sub(r"\D", "", sid or "")
    return f"{d[-8:-5]} {d[-5:]}" if len(d) >= 8 else ""


def read_echo():
    r = None
    for _ in range(3):
        try:
            r = requests.get(ECHO + ".get_facilities", params={"output": "JSON", "p_st": "NE", "p_act": "Y"}, headers=UA, timeout=180)
            if r.status_code == 200:
                break
        except requests.RequestException:
            r = None
        time.sleep(5)
    if r is None or r.status_code != 200:
        report_failure(ECHO + ".get_facilities", getattr(r, "status_code", "000"), "ECHO state list failed")
        return None
    res = r.json().get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while len(out) < total and page <= 12:
        rows = []
        for _ in range(5):
            try:
                g = requests.get(ECHO + ".get_qid", params={"qid": qid, "pageno": page, "pagesize": 500, "output": "JSON", "qcolumns": ECHO_COLS},
                                 headers=UA, timeout=180)
                rows = parse_echo(g.json()) if g.status_code == 200 else []
            except (requests.RequestException, ValueError):
                rows = []
            if rows:
                break
            time.sleep(4)
        if not rows:
            break
        out += rows
        page += 1
    return out or None


# -------------------------------------------------------------- notices ---

def parse_notices(page_html):
    """Air Quality rows of the DWEE public notice list (an accordion, one section per program): applicant, nearest city, end of
    comment period and the notice page address."""
    t = page_html or ""
    sections = re.split(r'(?=<h2 class="accordion-header)', t)
    out = []
    for sec in sections:
        head = clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", sec[:900])))
        if not head.startswith("Air Quality"):
            continue
        for m in re.finditer(r'<a href="(/news-events/public-notices/[^"#]+)"[^>]*>(.*?)</a></div>\s*<div class="col p-0">(.*?)</div>\s*<div class="col p-0">(.*?)</div>', sec, re.S):
            out.append({"name": clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))), "city": clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", m.group(3)))),
                        "ends": clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", m.group(4)))), "url": "https://dwee.nebraska.gov" + html.unescape(m.group(1))})
    return out


# ------------------------------------------------------------- documents ---

def pdf_text(path, first=60):
    try:
        return subprocess.run(["pdftotext", "-layout", "-l", str(first), str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def ocr_first(path, pages=3):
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


def parse_permit_header(text):
    """Holder, source name, source location and description from the first page of a Nebraska air permit or application."""
    def field(*labels):
        for lb in labels:
            m = re.search(lb + r"\s*:?\s*(.+?)(?:\n\s*\n|\n[A-Z][A-Za-z ()/]{4,40}:)", text or "", re.S)
            if m:
                return clean_ws(m.group(1))[:300]
        return ""
    return {"holder": field(r"Permit Issued To", r"Permittee", r"Owner/Operator"),
            "source": field(r"Name of Source in Application", r"Facility Name"),
            "location": field(r"Source Location", r"Facility Location"),
            "description": field(r"Permit Description"),
            "permit_number": (re.search(r"PERMIT NUMBER:\s*([A-Z0-9-]+)", text or "") or [None, ""])[1],
            "class": (re.search(r"CLASSIFICATION:\s*([A-Z ]+)", text or "") or [None, ""])[1].strip()}


def get_pdf(url, path, route, max_mb=80):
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
        state = "read by OCR (first three pages only)" if text.strip() else "saved, no text"
    txt.write_text(text, encoding="utf-8")
    log_download(txt, url, route + " (text of the saved PDF)")
    return state, text


def pick_docs(docs, limit):
    """Newest-first permit documents: issued and draft permits and applications of the construction kind come before the rest."""
    def rank(d):
        t = 0 if d["type"] in ("DEQ Issued Permit", "DEQ Draft Permit") else 1 if d["type"] == "DEQ Application" else 2
        c = 0 if "CONSTRUCTION" in d["desc"].upper() else 1
        return (t, c, "".join(chr(255 - ord(ch)) for ch in d["date"]))
    return sorted((d for d in docs if d["type"] in WANT_TYPE), key=rank)[:limit]


def read_facility_docs(f, folder, limit):
    out = []
    for d in pick_docs(f["docs"], limit):
        url = doc_url(d["token"])
        state, text = get_pdf(url, folder / (slug(f"{f['fnum']}_{d['pid']}_{d['date']}_{d['type']}_{d['token'][:12]}") + ".pdf"), "harvest_permits: DWEE OnBase document")
        out.append({"name": f"{d['type']} {d['desc']} ({d['date']}), DWEE record {d['pid']}", "url": url, "state": state, "date": d["date"],
                    "header": parse_permit_header(text) if text else {}, "facts": {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)} if text else {}})
    return out


# -------------------------------------------------------------- matching ---

def is_power(name):
    if DC_NAME.search(name or ""):
        return True
    return bool(POWER_NAME.search(name or "")) and not NOISE.search(name or "")


def plant_of(name, fnum="", header=None):
    blob = " ".join([name or ""] + [v for v in (header or {}).values() if isinstance(v, str)])
    for pid, p in PLANTS.items():
        if fnum and fnum.startswith(p["fips"]) and re.search(p["rx"], blob, re.I):
            return pid
    for pid, p in PLANTS.items():
        if not fnum and re.search(p["rx"], blob, re.I):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Nebraska":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def contract_fac(fnum, name, f, echo=None, docs=()):
    """One facilities.json dict (the shape the other scopes write)."""
    echo = echo or {}
    return {"key": f"ne-{fnum}", "name": name, "source": "DWEE OnBase", "company": "", "county": echo.get("county", ""), "city": echo.get("city", ""),
            "address": echo.get("street", ""), "codes": [c for c in (echo.get("naics", ""),) if c], "ne_facility": fnum,
            "permits": [{"number": p, "type": "air application", "status": ""} for p in sorted(f["pids"]) if p],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs if d["state"].startswith("read")], "activities": []}


def write_index(path, plant, facs, docs_by, notices, echo_by):
    L = [f"# Nebraska air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the DWEE OnBase air permit store (the complete record), the DWEE public notice list and EPA ECHO (cross-check). Every "
         "OnBase address below is citable as it stands (the token works for about a day; the facility number and application number let a "
         "person search it again at https://ecmp.nebraska.gov/PublicAccess/, query DEQ IIS Facility Program Viewing).", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not notices:
        L += ["No facility or open notice matched this plant by name and county code. That does not mean it has no permit. Search the OnBase store by "
              "facility number once you know it (the county code is the first three digits), read _unmatched.md for power-like facilities, "
              "and check the Lincoln-Lancaster County and Douglas County air programs, which issue their own permits.", ""]
    for f in facs:
        names = ", ".join(sorted(echo_by.get(f["fnum"], {}).get("names", []))) or "name not in ECHO"
        L.append(f"- Facility {f['fnum']} ({names}): {len(f['docs'])} air documents since the sweep start, DWEE record numbers {', '.join(sorted(p for p in f['pids'] if p)[:8])}")
        for d in docs_by.get(f["fnum"], []):
            h = d.get("header") or {}
            L.append(f"  - Document ({d['state']}): {d['name']}, {d['url']}")
            if h.get("holder") or h.get("source") or h.get("location"):
                L.append(f"    - holder {h.get('holder', '')}; source {h.get('source', '')}; location {h.get('location', '')}; permit {h.get('permit_number', '')} {h.get('class', '')}")
            if h.get("description"):
                L.append(f"    - description: {h['description']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v]
    for n in notices:
        L.append(f"- Notice: {n['name']}, {n['city']}, comments end {n['ends']}, {n['url']}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(rows, echo, notices, plants, out_dir, hv_dir, docs_per=True, doc_limit=4, unmatched_docs=25, unnamed_docs=40, fetch_docs=read_facility_docs, stamp=None):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    facs = by_facility(rows)
    echo_by = defaultdict(lambda: {"names": set()})
    for e in echo:
        if e["fnum"]:
            echo_by[e["fnum"]]["names"].add(e["name"])
            echo_by[e["fnum"]].update({k: e[k] for k in ("county", "city", "street", "naics", "sic")})
    pids = {p["id"] for p in plants}
    by_plant = {p["id"]: [] for p in plants}
    matched, rest = set(), []
    for fn, f in facs.items():
        names = " ".join(echo_by.get(fn, {}).get("names", []))
        pid = plant_of(names, fn) if names else ""
        if pid in by_plant:
            by_plant[pid].append(f)
            matched.add(fn)
        else:
            rest.append(f)
    docs_by = {}
    unnamed = [f for f in rest if f["fnum"] not in echo_by and any("CONSTRUCTION" in d["desc"].upper() and d["type"] in ("DEQ Application", "DEQ Issued Permit", "DEQ Draft Permit") for d in f["docs"])
               and not f["fnum"].startswith("777")]
    if docs_per:
        # a facility ECHO does not know yet (a new project) is named by reading one of its documents
        for f in unnamed[:unnamed_docs]:
            d = fetch_docs(f, out_dir / "docs", 1)
            docs_by[f["fnum"]] = d
            h = (d[0].get("header") if d else {}) or {}
            nm = " ".join([h.get("holder", ""), h.get("source", ""), h.get("location", ""), h.get("description", "")])
            echo_by[f["fnum"]]["names"].add(clean_ws(nm)[:120] or "name not read")
            pid = plant_of(nm, f["fnum"], h)
            if pid in by_plant:
                by_plant[pid].append(f)
                matched.add(f["fnum"])
    unmatched = []
    for f in rest:
        if f["fnum"] in matched:
            continue
        nm = " ".join(echo_by.get(f["fnum"], {}).get("names", []))
        if nm and is_power(nm):
            unmatched.append(f)
    unmatched.sort(key=lambda f: (0 if DC_NAME.search(" ".join(echo_by[f["fnum"]]["names"])) else 1, f["fnum"]))
    if docs_per:
        for pid, fl in by_plant.items():
            for f in fl:
                if f["fnum"] not in docs_by or len(docs_by[f["fnum"]]) < 2:
                    docs_by[f["fnum"]] = fetch_docs(f, out_dir / "docs", doc_limit)
        for f in unmatched[:unmatched_docs]:
            if f["fnum"] not in docs_by:
                docs_by[f["fnum"]] = fetch_docs(f, out_dir / "docs", 2)
    notes_by = {p["id"]: [n for n in notices if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], n["name"], re.I)] for p in plants}
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "documents": len(rows), "facilities": len(facs), "echo_rows": len(echo), "notices": len(notices), "plants": {}}
    matched_out = []
    for p in plants:
        write_index(out_dir / f"{p['id']}.md", p, by_plant[p["id"]], docs_by, notes_by[p["id"]], echo_by)
        for f in by_plant[p["id"]]:
            matched_out.append(contract_fac(f["fnum"], p["name"], f, echo_by.get(f["fnum"]), docs_by.get(f["fnum"], [])))
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["fnum"] for f in by_plant[p["id"]]], "notices": len(notes_by[p["id"]])}
    L = ["# Nebraska facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", "", "## DWEE air permits", ""]
    for f in unmatched:
        nm = ", ".join(sorted(echo_by[f["fnum"]]["names"]))
        L.append(f"### {nm} (facility {f['fnum']})")
        L.append(f"- {len(f['docs'])} air documents, DWEE record numbers {', '.join(sorted(p for p in f['pids'] if p)[:6])}")
        for d in docs_by.get(f["fnum"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    unmatched_out = [contract_fac(f["fnum"], ", ".join(sorted(echo_by[f["fnum"]]["names"]))[:120], f, echo_by.get(f["fnum"]), docs_by.get(f["fnum"], [])) for f in unmatched]
    unnamed_out = [contract_fac(f["fnum"], clean_ws(" ".join(echo_by[f["fnum"]]["names"]))[:120] or f"facility {f['fnum']}", f, None, docs_by.get(f["fnum"], []))
                   for f in unnamed if f["fnum"] not in matched and f["fnum"] in docs_by and not any(u["key"] == f"ne-{f['fnum']}" for u in unmatched_out)]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Nebraska air permit public notices (DWEE list, Air Quality section)", ""]
    N += [f"- {n['name']}, {n['city']}, comments end {n['ends']}: {n['url']}" for n in notices] or ["None listed."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["fnum"] for f in unmatched]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out + unnamed_out, "matched": matched_out,
                                                       "notices": notices}, indent=1), encoding="utf-8")
    S = [f"# Nebraska air permit harvest, {stamp}", "",
         f"Documents swept: {len(rows)} in {len(facs)} facilities. ECHO rows: {len(echo)}. Notices: {len(notices)}. Plants: {len(plants)}. Unmatched power-like facilities: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} facilities, {len(notes_by[p['id']])} notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--docs", type=int, default=4, help="documents read per matched facility")
    ap.add_argument("--unmatched-docs", type=int, default=25, help="power-like or data center facilities with no plant whose permits are read (two documents each)")
    ap.add_argument("--unnamed-docs", type=int, default=40, help="facilities ECHO does not list whose first document is read to name them")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    since = dt.date.fromisoformat(args.since)
    rows = []
    for a, b in month_windows(since, dt.date.today()):
        got = sweep(a, b)
        log(f"{a}..{b}: {len(got) if got is not None else 'FAILED'} documents")
        rows += got or []
    echo = read_echo() or []
    pg = get(NOTICES, timeout=120)
    notices = parse_notices(pg.text) if pg.status == "200" else []
    log(f"{len(rows)} documents, {len(echo)} ECHO rows, {len(notices)} air notices")
    index = run(rows, echo, notices, plants, out_dir, hv_dir, docs_per=not args.no_docs, doc_limit=args.docs,
                unmatched_docs=args.unmatched_docs, unnamed_docs=args.unnamed_docs)
    log(f"done: {len(index['unmatched'])} unmatched power-like facilities")


if __name__ == "__main__":
    main()
