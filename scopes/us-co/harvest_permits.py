"""
Harvest Colorado air permit records before a research sweep (scope us-co).

One agency permits every stationary source in Colorado: the Air Pollution Control Division (APCD) of the Department of Public
Health and Environment (CDPHE). Its records are in a Hyland OnBase "Public Access" site with a JSON service that needs no login
(found 2026-12-10), and its public notices are a web page of Google Drive folders. What was found:

  1. Permit records. https://oitco.hylandcloud.com/CDPHERMPublicAccess is the Public Access Viewer ("CDPHERM", the records
     management system). GET /api/CustomQuery/GetCustomQueries lists the queries; query 298 is "CDPHERM Air Stationary Source
     Permitting". POST /api/CustomQuery/KeywordSearch with {"QueryID": "298", "FromDate": "2026-11-01", "ToDate": "2026-11-30",
     "QueryLimit": 5000} returns one row per filed permitting document (about 700 a month, oil and gas included, never
     truncated at 5000). Columns: confidentiality, document title (Permit, Cancel, Below Threshold, GPLTR and so on), facility
     AIRS ID (county code, a dash, four characters: 123-99BD), document date, date received, air permit number (95GA265, 05OPWE279,
     GP01), package number, facility name, company name, customer number, environmental ID, document handle. GET
     /api/Document/<row ID, url-encoded>/ returns the PDF. A keyword search with a guessed keyword id hung, so every read here is by
     date window and the match is done in this script. Query 295 is the same for APENs (applications), 296 enforcement, 299 reporting.
     The county code of an AIRS ID is the county's FIPS code (001 Adams, 005 Arapahoe, 013 Boulder, 031 Denver,
     041 El Paso, 059 Jefferson, 069 Larimer, 073 Lincoln, 087 Morgan, 101 Pueblo, 123 Weld).
  2. Public notices. https://cdphe.colorado.gov/apcd/air-permit-public-notices lists every permit now in its 30-day public comment
     as a Google Drive folder named "Company - Facility - County", with the address, a notice period and a note on disproportionately
     impacted communities. The folder opens through https://drive.google.com/embeddedfolderview?id=<id>, which lists the draft permit,
     the technical review document and the notice by file name.
  3. Title V permits and the "in progress permits" dashboard (cohealthviz.dphe.state.co.us) are listed in coverage.json. The dashboard
     is a Tableau view and is read by the sweep in a browser.
  4. EPA ECHO air facility service (cross-check only), same method as the other Stage A scopes.

Steps:
  1. List every permitting document filed since --since (default 2024-01-01; the service holds bulk-loaded days in early 2023 with over 5000 rows each, so earlier windows lose rows) in monthly windows.
  2. Group by facility AIRS ID and match every facility to the scope's GEM plants (PLANTS below: a name pattern and the AIRS IDs
     read from the permit list), and keep the power-like and data center facilities that match no plant.
  3. Download the newest permit and application documents of every matched facility and of the unmatched power-like ones
     (--unmatched-docs), extract text with pdftotext (OCR on the first pages when a scan) and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-co/work/permits/<plant_id>.md (one index per plant), _unmatched.md, _notices.md, index.json, and
     batches/us-co/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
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
from collections import Counter, defaultdict
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, clean, clean_ws, get, harvest_out, log_download, pick, report_failure,  # noqa: E402
                         wayback_url)

SCOPE = "us-co"
HYLAND = "https://oitco.hylandcloud.com/CDPHERMPublicAccess"
PERMIT_QUERY = "298"       # CDPHERM Air Stationary Source Permitting
APEN_QUERY = "295"         # CDPHERM Air Stationary Source APENs
NOTICES = "https://cdphe.colorado.gov/apcd/air-permit-public-notices"
DRIVE_VIEW = "https://drive.google.com/embeddedfolderview?id="
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# GEM plant -> name pattern and the facility AIRS IDs (county code and four characters) read from the permit list; the AIRS IDs are
# set from the first run, so a plant with no id here matches by name and company only.
PLANTS = {
    "L100000103804": {"name": "Arapahoe Station", "rx": r"arapahoe (station|generating|power|plant|plt|cc)|swg arapahoe", "airs": []},
    "L100000103806": {"name": "Cherokee Station", "rx": r"cherokee (station|generating|power|plant|plt)", "airs": []},
    "L100000103810": {"name": "Martin Drake Power Plant", "rx": r"martin drake|drake (power|plant|station)", "airs": []},
    "L100000103812": {"name": "Pawnee Station", "rx": r"pawnee (station|generating|power|plant|plt)", "airs": []},
    "L100000103813": {"name": "Rawhide Energy Station", "rx": r"rawhide", "airs": []},
    "L100000103815": {"name": "Valmont Station", "rx": r"valmont (station|generating|power|plant|plt)", "airs": []},
    "L100000401524": {"name": "Brush generation facility", "rx": r"brush (generation|power|station|plant)|biv generation|heorot|altagas brush", "airs": []},
    "L100000401529": {"name": "Pueblo Airport generating station", "rx": r"pueblo airport|airport industrial|black hills colorado (electric|ipp)", "airs": []},
    "L100000401783": {"name": "Front Range power plant", "rx": r"front range (power|energy|plant|generating)", "airs": []},
    "L100000402025": {"name": "Spindle Hill energy center", "rx": r"spindle hill", "airs": []},
    "L100000402076": {"name": "Manchief Electric generating station", "rx": r"manchief", "airs": []},
    "L100000402222": {"name": "Blue Spruce energy center", "rx": r"blue spruce", "airs": []},
    "L100000402224": {"name": "Fort Lupton power station", "rx": r"fort lupton (power|station|generating|plant)|ft\.? lupton (power|station)", "airs": []},
    "L100000402225": {"name": "Fort St Vrain power station", "rx": r"f(or)?t\.? (st\.?|saint) vrain", "airs": []},
    "L100000402226": {"name": "Rocky Mountain energy center", "rx": r"rocky mountain (energy|power|generating) (center|ctr|station|plant)", "airs": []},
    "L100000402328": {"name": "Frank Knutson power station", "rx": r"knutson", "airs": []},
    "L100000402329": {"name": "JM Shafer generating station", "rx": r"shafer|thermo cogeneration", "airs": []},
    "L100000402330": {"name": "Limon generating station", "rx": r"limon (generating|station|power|plant)|tri.state.{0,40}limon", "airs": []},
    "L100000402479": {"name": "Rifle generating station", "rx": r"rifle (generating|station|power|plant)|tri.state.{0,40}rifle", "airs": []},
    "L100000407696": {"name": "Coyote Clean power project", "rx": r"coyote clean|8 rivers|southern ute.{0,40}(power|plant)", "airs": []},
    "L100000409242": {"name": "Burlington (CO) power station", "rx": r"burlington (power|station|generating|plant)|tri.state.{0,40}burlington", "airs": []},
    "L100000409262": {"name": "Plains End II power station", "rx": r"plains end (ii|2)", "airs": []},
    "L100000409263": {"name": "Plains End power station", "rx": r"plains end (power|station|plant|generating|operating)", "airs": []},
    "L100001025813": {"name": "Mountain Peak Power Plant", "rx": r"mountain peak", "airs": []},
    "L100001047680": {"name": "Moffat power station", "rx": r"moffat (power|station|energy|generating|plant)", "airs": []},
    "L100001048228": {"name": "Canyon Peak Power Station", "rx": r"canyon peak", "airs": []},
    "L100001048229": {"name": "Williams Creek Generating Station", "rx": r"williams creek", "airs": []},
    "L100001080899": {"name": "Fort Lupton 2 power station", "rx": r"fort lupton (2|ii)", "airs": []},
    "L100001080902": {"name": "Alamosa power station", "rx": r"alamosa (power|station|generating|plant|peaker|combustion)", "airs": []},
    "L100001088558": {"name": "QTS Aurora Denver 1 Data Center power station", "rx": r"qts aurora|quality technology services", "airs": []},
}
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|server farm|hosting|\bAI\b|"
                     r"switch,? (ltd|inc)|vantage|aligned|stack infra|cyrus|qts|equinix|amazon|google|microsoft|"
                     r"meta platforms|oracle|digital realty|coresite|flexential|tract|prime data|crusoe|colovore|technology park", re.I)
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|utilit|peak|station|public service co", re.I)
NOISE = re.compile(r"solar|wind|geotherm|landfill|gasoline|casino|hotel|resort|concrete|asphalt|aggregate|mine\b|mining|cement|quarry|"
                   r"school|hospital|prison|correction|airport(?! gen)|compressor|pipeline|lng|water|pad\b|well\b|sec\.? \d|exploration|"
                   r"operating,? (llc|inc)|production (co|llc)|oil|petroleum|midstream|gathering|terminal|\bpdc\b|noble energy|bonanza|extraction|kilgore|connell|"
                   r"wiepking|foundation energy|civitas|kerr.mcgee|anadarko|crestone|great western|synergy resources|service cntr|material dist|south network|"
                   r"portable generator|port onan|caterpillar generato|crushing|devco - platteville", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|"
                       r"megawatt|\bMW\b|kilowatt|\bkW\b|MMBtu|horsepower|\bhp\b", re.I)
WANT_DOC = re.compile(r"^(permit|prmt|construction|op |title v|modif|app|apen|public notice|technical|tech review|trd|ptc)", re.I)
# Hyland column headings
HEAD_TITLE, HEAD_AIRS, HEAD_DATE, HEAD_PERMIT, HEAD_FAC, HEAD_CO, HEAD_HANDLE = (
    "Document Title", "Facility AIRS ID", "Document Date", "Air Permit #", "Facility Name", "Company Name", "Document Handle")


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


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


def hyland_post(body, tries=3):
    for i in range(tries):
        try:
            r = requests.post(HYLAND + "/api/CustomQuery/KeywordSearch", json=body, headers=UA, timeout=300)
            if r.status_code == 200:
                return r.json()
        except (requests.RequestException, ValueError):
            pass
        time.sleep(4 * (i + 1))
    report_failure(HYLAND + "/api/CustomQuery/KeywordSearch", "000", "POST failed three times")
    return None


def doc_url(token):
    return f"{HYLAND}/api/Document/{urllib.parse.quote(token, safe='')}/"


# --------------------------------------------------------------- parsers ---

def parse_rows(payload):
    """Rows of a permitting search: token, document title, AIRS ID, date, permit number, facility, company, handle.
    Columns are matched by their heading, so a reordered reply still parses."""
    heads = [(c.get("Heading") or "") for c in (payload or {}).get("DisplayColumns") or []]
    out = []
    for x in (payload or {}).get("Data") or []:
        vals = [c.get("Value", "") for c in x.get("DisplayColumnValues") or []]
        row = {k: html.unescape(v or "") for k, v in zip(heads, vals)} if heads else {}
        out.append({"token": x.get("ID", ""), "title": clean_ws(row.get(HEAD_TITLE)), "airs": clean_ws(row.get(HEAD_AIRS)),
                    "date": us_date(row.get(HEAD_DATE, "")), "permit": clean_ws(row.get(HEAD_PERMIT)), "facility": clean_ws(row.get(HEAD_FAC)),
                    "company": clean_ws(row.get(HEAD_CO)), "handle": clean_ws(row.get(HEAD_HANDLE)), "name": html.unescape(x.get("Name", ""))})
    return out


def group_facilities(rows):
    """{AIRS ID: facility} with the most common facility and company name, the permit numbers and the documents (newest first)."""
    out = {}
    for r in rows:
        if not r["airs"]:
            continue
        f = out.setdefault(r["airs"], {"airs": r["airs"], "names": Counter(), "companies": Counter(), "permits": set(), "docs": []})
        f["names"][r["facility"]] += 1
        f["companies"][r["company"]] += 1
        if r["permit"]:
            f["permits"].add(r["permit"])
        if r["token"] not in {d["token"] for d in f["docs"]}:
            f["docs"].append({"token": r["token"], "title": r["title"], "date": r["date"], "permit": r["permit"], "handle": r["handle"]})
    for f in out.values():
        f["name"] = f["names"].most_common(1)[0][0]
        f["company"] = f["companies"].most_common(1)[0][0]
        f["permits"] = sorted(f["permits"])
        f["docs"].sort(key=lambda d: d["date"], reverse=True)
    return out


def parse_notices(page):
    """Rows of the APCD public notice page: period, company-facility-county text, Drive folder id, address and notes.
    Each notice is a list item whose link goes to a Google Drive folder, with the address as a nested list item; the period is the
    bold line before its list. The page is cut at each notice period line and each folder link, and each cut is read on its own."""
    marks = [(m.start(), m) for m in re.finditer(r"<strong>\s*Public Notice Period:\s*(.*?)</strong>|"
                                                  r"<a href=\"https://drive\.google\.com/drive/folders/([A-Za-z0-9_-]+)[^\"]*\"[^>]*>(.*?)</a>", page or "", re.S)]
    out, period = [], ""
    for i, (pos, m) in enumerate(marks):
        if m.group(1) is not None:
            period = clean_ws(re.sub(r"<[^>]+>", " ", m.group(1))).rstrip(".")
            continue
        end = marks[i + 1][0] if i + 1 < len(marks) else len(page)
        tail = page[m.end():end]
        title = clean_ws(re.sub(r"<[^>]+>", " ", m.group(3)))
        extra = [clean_ws(re.sub(r"<[^>]+>", " ", x)) for x in re.findall(r"<li[^>]*>(.*?)</li>", tail, re.S)]
        extra = [x for x in extra if x]
        parts = [p.strip() for p in title.split(" - ")]
        county = re.search(r"([A-Z][A-Za-z ]+) County$", parts[-1]) if parts else None
        out.append({"title": title, "company": parts[0] if parts else "", "facility": parts[1] if len(parts) > 2 else (parts[0] if parts else ""),
                    "county": county.group(1).strip() if county else "", "folder": m.group(2), "url": f"https://drive.google.com/drive/folders/{m.group(2)}",
                    "period": period, "address": extra[0] if extra else "", "notes": extra[1:]})
    return out


def parse_drive_folder(page):
    """File names in a Drive embedded folder view: [(name, modified)]; links are read from the folder itself."""
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page or "", flags=re.S)
    names = re.findall(r"flip-entry-title\">([^<]+)<", t)
    if names:
        return [clean_ws(n) for n in names]
    rows = re.findall(r"([^\s][^\n]*?\.(?:pdf|docx?|xlsx?|zip))\s+(?:[A-Z][a-z]{2} \d{1,2})", clean(t))
    return [clean_ws(r) for r in rows]


def drive_files(page):
    """[(file name, file id)] from the embedded folder view's entry links."""
    out = []
    for m in re.finditer(r'<a href="https://drive\.google\.com/file/d/([A-Za-z0-9_-]+)/[^"]*"[^>]*>.*?flip-entry-title">([^<]+)<', page or "", re.S):
        out.append((clean_ws(m.group(2)), m.group(1)))
    return out


def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "source_id": f.get("SourceID", ""), "registry": f.get("RegistryID", ""), "programs": f.get("AIRPrograms", ""),
                    "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "CO", "p_sic": "4911", "p_act": "Y"})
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


# ------------------------------------------------------------------- reads ---

def month_windows(since, until):
    d = dt.date.fromisoformat(since).replace(day=1)
    while d <= until:
        nxt = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        yield d, min(nxt - dt.timedelta(days=1), until)
        d = nxt


def list_window(d0, d1, query, failed):
    """One date window. The service stops at QueryLimit rows and says Truncated, so a window that fills is cut in half and each half
    read again, down to one day; a single day that still fills is kept and recorded as truncated."""
    p = hyland_post({"QueryID": query, "FromDate": d0.isoformat(), "ToDate": d1.isoformat(), "QueryLimit": 5000})
    if p is None:
        failed.append(f"{d0}..{d1}")
        return []
    got = parse_rows(p)
    if p.get("Truncated") or len(got) >= 5000:
        if d1 > d0:
            mid = d0 + (d1 - d0) // 2
            log(f"{d0}..{d1}: full at {len(got)} rows, splitting")
            return list_window(d0, mid, query, failed) + list_window(mid + dt.timedelta(days=1), d1, query, failed)
        failed.append(f"{d0} truncated at 5000 rows")
    return got


def list_since(since, until, query=PERMIT_QUERY):
    rows, failed = [], []
    for d0, d1 in month_windows(since, until):
        got = list_window(d0, d1, query, failed)
        rows += got
        log(f"{d0}: {len(got)} documents")
    return rows, failed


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


def facility_docs(fac, folder, limit):
    """Read the newest permit and application documents of one facility; never compliance or reporting files."""
    docs = [d for d in fac["docs"] if WANT_DOC.search(d["title"] or "")] or fac["docs"]
    out = []
    for d in docs[:limit]:
        url = doc_url(d["token"])
        state, text = get_pdf(url, folder / (slug(fac["airs"] + "_" + d["permit"] + "_" + d["handle"]) + ".pdf"), "harvest_permits: CDPHE records document")
        out.append({"name": f"{d['title']} {d['permit']} ({d['date']})", "url": url, "state": state, "date": d["date"], "facts": doc_facts(text) if text else {}})
    return out


def read_notices():
    """The notices on the APCD page, each with the file names in its Drive folder."""
    page = get(NOTICES, timeout=180)
    if page.status != "200":
        return [], f"{NOTICES} not read (status {page.status})"
    rows = parse_notices(page.text)
    for n in rows:
        r = fetch(DRIVE_VIEW + n["folder"], tries=2, timeout=60)
        n["files"] = drive_files(r.text) if r else []
        n["file_names"] = [x[0] for x in n["files"]] or (parse_drive_folder(r.text) if r else [])
        n["files"] = [{"name": nm, "url": f"https://drive.google.com/file/d/{fid}/view"} for nm, fid in n["files"]]
    return rows, f"read live, {len(rows)} notices"


# ---------------------------------------------------------------- matching ---

def is_power(name, company=""):
    blob = f"{name} {company}"
    if DC_NAME.search(blob):
        return True
    return bool(POWER_NAME.search(blob)) and not NOISE.search(blob)


def plant_of(name, company="", airs=""):
    for pid, p in PLANTS.items():
        if airs and airs in [a for a in p["airs"] if len(a) > 4]:
            return pid
    for pid, p in PLANTS.items():
        if re.search(p["rx"], f"{name} {company}", re.I):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Colorado":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def fac_line(f):
    return (f"- APCD permit record: {f['name']}, facility AIRS ID {f['airs']}, company {f['company']}, permits {', '.join(f['permits']) or 'none listed'}, "
            f"{len(f['docs'])} documents filed since the start date")


def notice_line(n):
    return (f"- Public notice ({n['period']}): {n['title']}, {n['address']}, {n['url']}"
            + (f", files {', '.join(n['file_names'][:6])}" if n.get("file_names") else ""))


def write_index(path, plant, facs, docs, notices, echo):
    L = [f"# Colorado air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the CDPHE Air Pollution Control Division records (Hyland Public Access, query 298), its public notice page and EPA ECHO "
         "(cross-check). Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not notices:
        L += ["No APCD record or open notice matched this plant by name or AIRS ID since the start date. That does not mean it has no permit. "
              "Search the records viewer by company and by the owner's parent name, and read _unmatched.md for power-like facilities in the same county. "
              "A plant not built yet may hold only an application, filed under the developer's company name.", ""]
    L += [fac_line(f) for f in facs]
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    L += [notice_line(n) for n in notices]
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, source ID {e['source_id']}, programs {e['programs']}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_fac(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky, Arkansas and Nevada write)."""
    return {"key": f"apcd-{f['airs']}", "name": f["name"], "source": "CDPHE APCD records", "company": f["company"], "county": "", "city": "",
            "address": "", "codes": [], "ai": f["airs"], "permits": [{"number": p, "type": "air", "status": ""} for p in f["permits"][:12]],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs if d["state"].startswith("read")], "activities": []}


def contract_notice(n):
    return {"key": f"notice-{n['folder']}", "name": n["facility"] or n["title"], "source": "CDPHE APCD public notice", "company": n["company"],
            "county": n["county"], "city": "", "address": n["address"], "codes": [], "permits": [],
            "docs": [{"name": f["name"], "url": f["url"], "date": ""} for f in n.get("files", [])] + [{"name": n["title"], "url": n["url"], "date": ""}],
            "activities": [f"public notice {n['period']}"]}


def run(rows, notices, echo, plants, out_dir, hv_dir, docs_per=True, doc_limit=4, unmatched_docs=14, stamp=None, fetch_docs=facility_docs, failed=()):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    facs = group_facilities(rows)
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for airs, f in facs.items():
        pid = plant_of(f["name"], f["company"], airs=airs)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif is_power(f["name"], f["company"]):
            unmatched.append(f)
    notes_by = {p["id"]: [] for p in plants}
    notes_other = []
    for n in notices:
        hit = [p["id"] for p in plants if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], f"{n['title']} {n['company']}", re.I)]
        for pid in hit:
            notes_by[pid].append(n)
        if not hit and is_power(n["facility"], n["company"]):
            notes_other.append(n)
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)] for p in plants}
    used = {id(e) for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if id(e) not in used]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "documents_listed": len(rows), "facilities": len(facs), "notices": len(notices),
             "echo_rows": len(echo), "failed_windows": list(failed), "plants": {}}
    matched_out, docs_by = [], {}
    for p in plants:
        docs = []
        if docs_per:
            for f in by_plant[p["id"]]:
                d = fetch_docs(f, out_dir / "docs", doc_limit)
                docs_by[f["airs"]] = d
                docs += d
        write_index(out_dir / f"{p['id']}.md", p, by_plant[p["id"]], docs, notes_by[p["id"]], echo_by[p["id"]])
        matched_out += [contract_fac(f, docs_by.get(f["airs"], [])) for f in by_plant[p["id"]]] + [contract_notice(n) for n in notes_by[p["id"]]]
        index["plants"][p["id"]] = {"name": p["name"], "airs": [f["airs"] for f in by_plant[p["id"]]], "notices": len(notes_by[p["id"]]),
                                    "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    unmatched.sort(key=lambda f: (0 if DC_NAME.search(f["name"] + f["company"]) else 1, f["name"]))
    if docs_per:
        for f in unmatched[:unmatched_docs]:
            docs_by[f["airs"]] = fetch_docs(f, out_dir / "docs", 2)
    L = ["# Colorado facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", "", "## APCD permit records", ""]
    for f in unmatched:
        L += [f"### {f['name']} ({f['airs']})", fac_line(f)]
        for d in docs_by.get(f["airs"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    L += ["## Public notices for power-like or data center sites that match no GEM plant", ""]
    L += [notice_line(n) for n in notes_other] or ["None."]
    L += ["", "## ECHO electric power facilities (cross-check) with no GEM plant matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, source ID {e['source_id']}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Colorado air permit public notices (APCD page)", "", f"Notices on the page: {len(notices)}", ""]
    N += [notice_line(n) for n in notices] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["airs"] for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_fac(f, docs_by.get(f["airs"], [])) for f in unmatched] + [contract_notice(n) for n in notes_other]
    unmatched_out += [{"key": f"echo-{e['source_id'] or slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"], "city": e["city"],
                       "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [{"number": e["source_id"]}] if e["source_id"] else [],
                       "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out, "matched": matched_out,
                                                       "notices": {"apcd": notices}}, indent=1), encoding="utf-8")
    S = [f"# Colorado air permit harvest, {stamp}", "",
         f"Permitting documents listed: {len(rows)}. Facilities: {len(facs)}. Notices: {len(notices)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. "
         f"Unmatched power-like facilities: {len(unmatched)}. Failed windows: {len(failed)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} APCD records, {len(notes_by[p['id']])} notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="list permitting documents filed on or after this date")
    ap.add_argument("--until", default=dt.date.today().isoformat())
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=4, help="documents read per matched facility")
    ap.add_argument("--unmatched-docs", type=int, default=14, help="power-like or data center facilities with no plant whose permits are read (two documents each)")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    rows, failed = list_since(args.since, dt.date.fromisoformat(args.until))
    notices, state = read_notices()
    log(f"notices: {state}")
    echo = read_echo() or []
    index = run(rows, notices, echo, plants, out_dir, hv_dir, docs_per=not args.no_docs, doc_limit=args.docs, unmatched_docs=args.unmatched_docs, failed=failed)
    log(f"done: {index['facilities']} facilities, {len(index['unmatched'])} unmatched power-like")


if __name__ == "__main__":
    main()
