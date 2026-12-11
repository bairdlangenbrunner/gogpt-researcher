"""
Readers for the New Hampshire sources (scope us-nh). The three harvesters (harvest_permits.py, harvest_psc.py, harvest_local.py) load this
module with paths.load_scope_module("us-nh", "nh_lib"). It also loads the shared New England code in scopes/us-ct/ne_lib.py (plant list,
matching, PDF and Agenda Center readers, the writers of the three shared files) as `NE`.

What was found on 2026-12-10, no login and no script engine beyond the site's own data calls:

  1. NHDES news feed. www.des.nh.gov lists air permit notices ("Public Notice: <facility> Draft Permit", Title V notices) through the
     Drupal data call /content/api/news?text=<words>&sort=date|desc&view=list&page=<n>&size=<n> (JSON; each row holds an HTML card with the
     title, link, date and category). The notice page itself names the facility, town, equipment, the permit rule (Env-A 621 temporary
     and state permits, Env-A 622 Title V) and the OneStop interest ID that holds the application and draft permit.
  2. NHEnviro nSITE explorer (Windsor Solutions). The page https://nhenviro.des.nh.gov/ext/nsite/ is a single page app that calls a JSON
     service: POST /ext/nsite/ss/explorersites (site search by name, needs the New Hampshire bounding box and the Origin and Referer
     headers), GET /ext/nsite/ss/explorersiteprofilecounts and GET /ext/nsite/ss/api/nsite-explorer/default-mode/profiles/2-environmental-
     interests/1-permits (permit number, category, status, dates). On 2026-12-10 it held no air permits for the power plants (only wetlands
     and Alteration of Terrain files), so it is a cross-check; the air permit documents are in the older OneStop search (human wall).
  3. Public Utilities Commission (PUC) Virtual File Room. The docket book https://www.puc.nh.gov/VirtualFileRoom/DocketBook.aspx?DocketYear=<yyyy>
     lists every docket (the Site Evaluation Committee dockets have used the prefix SEC since December 2025) and Docket.aspx?DocketNumber=
     <DE 26-001> lists every filing with a ShowDocument.aspx link. Plain pages, no session.
"""
from __future__ import annotations

import html as htmllib
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlencode

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import clean, clean_ws, get  # noqa: E402

NE = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-nh"
STATE = "New Hampshire"
DES = "https://www.des.nh.gov"
NEWS_API = f"{DES}/content/api/news"
NHENVIRO = "https://nhenviro.des.nh.gov/ext/nsite"
PUC = "https://www.puc.nh.gov/VirtualFileRoom"
NH_BOX = {"latitudeMax": "45.31", "latitudeMin": "42.69", "longitudeMax": "-70.6", "longitudeMin": "-72.56"}
NH_HEADERS = {"User-Agent": NE.UA["User-Agent"], "Accept": "application/json", "Origin": "https://nhenviro.des.nh.gov",
              "Referer": f"{NHENVIRO}/DEFAULT/nsite/map"}

# GEM plant name -> pattern for a facility, notice, site or docket name (checked against the 2026-12-10 export and the ECHO list)
RULES = {
    "Essential Power Newington station": (r"essential power newington|newington energy", "Newington"),
    "Granite Ridge power station": (r"granite ridge", "Londonderry"),
    "Newington power station": (r"gsp newington|newington station|granite shore.*newington|psnh newington", "Newington"),
}
# Sources and names the research must settle that are not GEM plants (leads, searched by name in every source here)
LEAD_TERMS = re.compile(r"Seabrook|Merrimack Station|Schiller|Burgess|Berlin Station|Granite Shore|Nottingham|Bow (?:data|NH)|data cent|hyperscale|"
                        r"Lost Nation|Bridgewater Power|White Lake|Vistra|Nautilus|Essential Power|fuel cell|Bloom Energy|turbine|combined cycle|"
                        r"emergency generator|backup generator", re.I)
POWER_NOTICE = re.compile(r"turbine|generat|boiler|power|energy|station|biopower|biomass|electric|data cent|engine|cogeneration|landfill", re.I)
AIR_NOTICE = re.compile(r"draft permit|title v|temporary permit|air permit|Env-A", re.I)
GEN_DOCKET = re.compile(r"generat|power|energy facility|site and facility|certificate|data cent|large (?:load|customer)|integrated resource|"
                        r"resource plan|fuel cell|turbine|combined cycle|biomass|seabrook|newington|merrimack|schiller|granite ridge|"
                        r"transfer of ownership|capacity", re.I)
NOT_GEN_DOCKET = re.compile(r"water|wastewater|sewer|line extension|securities|rate case|net metering|community power|aggregation|"
                            r"reconciliation|rulemaking|code of administrative|pole|telecom|transmission line|gas pipeline|pipeline|WICA|QCPAC|propane", re.I)

# Sources no script opened on 2026-12-10, with what was tried (printed into the outputs so the sweep and the ledger carry it).
NOT_SCRIPTED = {
    "NHDES OneStop air permit search (application and draft permit documents)": "the old address www4.des.state.nh.us/DESOnestop/BasicSearch.aspx now redirects to an Oracle APEX page "
        "(onestop.des.nh.gov/ords/r/apex_whs/nhdesbasicsearch/querypage) whose Search button submits a signed form that a plain request cannot post; "
        "the Chrome step or a person searches 'Air-related interests' by facility name and by the DES Interest ID printed in each public notice",
    "NHEnviro air permits": "the explorer is scripted here but held no air files for the power plants on 2026-12-10",
    "Portsmouth, Seabrook, Berlin, Manchester and Rochester meeting records": "the town sites load but /AgendaCenter answers 404; another agenda host was not identified",
}


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- DES news ---

def parse_news(payload):
    """The /content/api/news JSON text -> [{title, url, posted, category, summary}]."""
    try:
        d = json.loads(payload)
    except (ValueError, TypeError):
        return []
    out = []
    for r in d.get("data", []):
        card = htmllib.unescape(r.get("list_content", ""))
        link = re.search(r'<a href="([^"]+)"[^>]*>\s*(.*?)\s*</a>', card, re.S)
        if not link:
            continue
        cat = re.search(r'<div class="category">(.*?)</div>', card, re.S)
        desc = re.search(r'<div class="description">(.*?)</div>', card, re.S)
        date = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", clean(re.sub(r'<div class="title">.*?</div>', "", card, flags=re.S)))
        href = link.group(1)
        out.append({"title": clean_ws(clean(link.group(2))), "url": href if href.startswith("http") else DES + href,
                    "posted": iso_long_date(date.group(1)) if date else "", "category": clean_ws(clean(cat.group(1))) if cat else "",
                    "summary": clean_ws(clean(desc.group(1))) if desc else ""})
    return out


def iso_long_date(s):
    try:
        return time.strftime("%Y-%m-%d", time.strptime(s.replace("  ", " ").strip(), "%B %d, %Y"))
    except ValueError:
        return ""


def read_des_notices(texts=("Air Resources Division", "Env-A 621", "Env-A 622", "Title V", "draft permit"), size=100):
    """Every air permit notice the news feed returns for the search words, newest first, de-duplicated by address."""
    seen, out = set(), []
    for text in texts:
        page = 1
        while page < 20:
            url = f"{NEWS_API}?{urlencode({'text': text, 'sort': 'date|desc', 'view': 'list', 'page': page, 'size': size})}"
            r = get(url, timeout=120)
            rows = parse_news(r.text) if r.status == "200" else []
            for n in rows:
                if n["url"] not in seen:
                    seen.add(n["url"])
                    out.append(n)
            try:
                last = json.loads(r.text).get("last_page", 1)
            except (ValueError, TypeError):
                last = 1
            if page >= last:
                break
            page += 1
    return sorted(out, key=lambda n: n["posted"], reverse=True)


def parse_notice_page(page):
    """A DES notice page -> {title, posted, facility, town, text, interest_id, rule, equipment}."""
    m = re.search(r"<main.*?</main>", page, re.S)
    body = clean_ws(clean(m.group(0) if m else page))
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    rule = re.search(r"Env-A\s*6\d\d(?:\.\d+)?", body)
    interest = re.search(r"Interest ID:\s*(\d+)", body)
    to = re.search(r"intends to issue such [A-Za-z ]*?(?:permit)? to:\s*(.*?)\s+The facility", body)
    equip = NE.pick_lines(body, NE.FUEL_LINE, 4, lo=20, hi=500)
    sizes = NE.pick_lines(body, re.compile(r"\d[\d,.]*\s*(?:MW|megawatt|MMBtu|kW)", re.I), 4, lo=20, hi=500)
    date = re.search(r"Date:\s*([A-Z][a-z]+ \d{1,2}, \d{4})", body)
    return {"title": clean_ws(clean(title.group(1))).split("|")[0].strip() if title else "", "posted": iso_long_date(date.group(1)) if date else "",
            "applicant": to.group(1) if to else "", "rule": rule.group(0) if rule else "", "interest_id": interest.group(1) if interest else "",
            "equipment": equip, "sizes": sizes, "text": body}


# ---------------------------------------------------------------- NHEnviro ---

def wsl_params(filt, meta=False, children=True):
    d = {"responseContentType": "application/json", "includeMetadataInResponse": str(meta).lower(), "loadChildren": str(children).lower(),
         "queryParams": quote(json.dumps({"filter": filt}), safe=""), "filterString": ""}
    return "&".join(f"{k}={v}" for k, v in d.items())


def search_body(term):
    return {"insertUpdateList": [{"displayHeight": 800, "displayWidth": 1200, "filterValuesJson": None, "isIncludeUnmappable": True, "reportId": None,
                                  **NH_BOX, "modeId": "DEFAULT", "searchTerm": term, "responseContentType": "application/json", "top": None,
                                  "filterString": ""}]}


def parse_sites(payload):
    """The explorersites JSON text -> [{site_id, name, city, point}] (cluster bubbles dropped)."""
    try:
        d = json.loads(payload)
    except (ValueError, TypeError):
        return []
    return [{"site_id": x["siteId"], "name": x["siteName"], "city": x.get("city") or "", "point": x.get("geographyWKT") or ""}
            for x in d.get("insertUpdateList", []) if x.get("siteId") and not x.get("clusterCount")]


def parse_permits(payload):
    """The permits profile JSON text -> [{number, category, status, effective, expires, holder}]."""
    try:
        d = json.loads(payload)
    except (ValueError, TypeError):
        return []
    day = lambda s: (s or "")[:10]  # noqa: E731
    return [{"number": r.get("prmtPrmtNum") or "", "category": r.get("prmtRefPrmtCatgDescr") or "", "status": r.get("prmtRefPrmtStatDescr") or "",
             "effective": day(r.get("prmtEfctvDate")), "expires": day(r.get("prmtExprDate")), "holder": r.get("prmtPrmt") or ""}
            for r in d.get("queryResults", [])]


def nhenviro_search(term, session=None):
    s = session or requests
    r = s.post(f"{NHENVIRO}/ss/explorersites", json=search_body(term), headers=NH_HEADERS, timeout=90)
    return parse_sites(r.text) if r.ok else []


def nhenviro_permits(site_id, session=None):
    s = session or requests
    url = f"{NHENVIRO}/ss/api/nsite-explorer/default-mode/profiles/2-environmental-interests/1-permits?{wsl_params([{'id': site_id}])}"
    r = s.get(url, headers=NH_HEADERS, timeout=90)
    return parse_permits(r.text) if r.ok and r.text.lstrip().startswith("{") else []


# ---------------------------------------------------------------- PUC dockets ---

def parse_docket_book(page, year):
    """The docket book page -> [{docket, petitioner, description, closed, url}]."""
    out = []
    for m in re.finditer(r'<a href="Docket\.aspx\?DocketNumber=([^"]+)">[^<]*</a></td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>', page, re.S):
        num, pet, desc = m.groups()
        desc = clean_ws(clean(desc))
        out.append({"docket": htmllib.unescape(num).strip(), "petitioner": clean_ws(clean(pet)), "description": re.sub(r"\s*-\s*CLOSED$", "", desc),
                    "closed": desc.endswith("CLOSED"), "year": year, "url": f"{PUC}/Docket.aspx?DocketNumber={quote(htmllib.unescape(num).strip())}"})
    return out


def parse_docket_page(page):
    """A docket page -> {title, filings:[{tab, date, label, url, filed_by}]}; filings with no link are listed without an address."""
    title = re.search(r"Docket\s+([A-Z]{2,3} \d\d-\d{3})\s+(.*?)(?:TAB|<)", clean_ws(clean(page)))
    filings = []
    for m in re.finditer(r"<tr[^>]*>\s*<td[^>]*><span[^>]*lblTabNumber[^>]*>(.*?)</span></td>(.*?)</tr>", page, re.S):
        tab, rest = m.groups()
        date = re.search(r"lblFiledDate[^>]*>(.*?)</span>", rest, re.S)
        link = re.search(r'<a [^>]*href="(ShowDocument\.aspx\?DocumentId=[^"]+)"[^>]*>(.*?)</a>', rest, re.S)
        label = re.search(r"lblFilingDescription[^>]*>(.*?)</span>", rest, re.S)
        by = re.search(r"lblFiledBy[^>]*>(.*?)</span>", rest, re.S)
        filings.append({"tab": clean_ws(clean(tab)), "date": NE.date_us(clean(date.group(1))) if date else "",
                        "label": clean_ws(clean(link.group(2) if link else (label.group(1) if label else ""))),
                        "url": f"{PUC}/{htmllib.unescape(link.group(1))}" if link else "", "filed_by": clean_ws(clean(by.group(1))) if by else ""})
    return {"title": clean_ws(title.group(2)) if title else "", "filings": filings}


def read_docket_books(years, session_get=get):
    out = []
    for y in years:
        r = session_get(f"{PUC}/DocketBook.aspx?DocketYear={y}", timeout=120)
        if r.status == "200":
            out += parse_docket_book(r.text, y)
    return out
