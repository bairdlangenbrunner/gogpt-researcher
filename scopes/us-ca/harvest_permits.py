"""
Harvest California air district permit records before a research sweep.

California has no state air permit system. The permit record is each air district's own. This reads the four districts that hold
most of the GEM plants and the data center backup fleets, plus EPA ECHO as a cross-check. Probed 2026-12-08, no sign-in anywhere.

  1. Bay Area Air District (baaqmd.gov). "Public Notices - Permit Applications" and "Recent Permit Applications" are tables the page
     builds with script. The page's own data call is open: /en/api/admin/table/data/<page id>/<base64 table id>/<hash> returns every
     row as JSON (date, facility number, name, application number, notice page, description). Each notice page links the engineering
     evaluation PDF, which lists every engine (count, horsepower, maker). Santa Clara data center fleets are here.
  2. South Coast AQMD (xappprod.aqmd.gov/find, the FIND tool). Facility/FacilitySearch (POST, JSON body, an OrderBy of name,
     bus_info_id or oof_status_desc is required) returns facility ids by name; Facility/FacilityDetail (GET) gives the address, SIC code
     and status; Equipments/EquipmentList (POST, OrderBy appl_nbr) pages through every application and permit.
  3. San Joaquin Valley APCD (apps.valleyair.org/PublicPermits). SearchByFacilityDataTable (POST, DataTables form) lists facilities by
     SIC code, name, city or county; Facility/FacilityDocuments lists each facility's permits with the equipment text. The notices
     page (ww2.valleyair.org/notices/) holds the permit and credit notices as cards.
  4. Sacramento Metropolitan AQMD (airquality.org/about-us/news-notices). A SharePoint page the real browser must load
     (fetch.py --render); the notices carry a category, and "Permit Applications" is the one that matters. The district has no public
     facility search; facility files come by public records request (a human wall, see coverage.json).
  5. EPA ECHO air facility list for California, SIC 4911 and 7374 (a cross-check only).

Districts without a reader here (Mojave Desert, Antelope Valley, Imperial County, San Diego County, Ventura County, Santa Barbara
County, Monterey Bay, Feather River, Yolo-Solano, Placer, El Dorado and the rest) are searched by hand from coverage.json.

Output in scopes/us-ca/work/permits/: <GEM location id>.md and .json, _leads.md, _unmatched.md (power-like facilities that match no GEM
plant; data_center_fleets.py reads it), _notices.md, _applications.md, _echo.md, docs/<key>/<name>.txt (read documents), index.json.
batches/us-ca/harvest/facilities.json (build_state_brief.py --harvest and data_center_fleets.py read it) and harvest_summary.md.

    python scopes/us-ca/harvest_permits.py --batch batches/us-ca                       # everything
    python scopes/us-ca/harvest_permits.py --only-source bay --since 2026-01-01        # one district
    python scopes/us-ca/harvest_permits.py --no-docs --limit 3                         # lists and matches only
    python scopes/us-ca/harvest_permits.py --dry-run
"""
import argparse
import base64
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ca_common as cc  # noqa: E402
from ca_common import REPO, WORK, clean_ws, iso_date, log_download, save_text  # noqa: E402
from harvest_lib import DOCKET_MAKER, SIZE, clean, get, pick, report_failure, sentences  # noqa: E402
import fetch  # noqa: E402

PERMITS = WORK / "permits"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BAY = "https://www.baaqmd.gov"
BAY_PAGES = [BAY + "/Permits/Public-Notices", BAY + "/Permits/Public-Notices/Permit-Applications-Received"]
FIND = "https://xappprod.aqmd.gov/find/"
SJV = "https://apps.valleyair.org/PublicPermits"
SJV_NOTICES = "https://ww2.valleyair.org/notices/"
SAC_NOTICES = "https://www.airquality.org/about-us/news-notices"
ECHO = "https://echodata.epa.gov/echo/air_rest_services"
ECHO_COLS = "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21"
GEN_WORDS = re.compile(r"generator|engine|turbine|cogeneration|boiler|genset|emergency|standby|diesel|bhp|horsepower|data cent", re.I)
READ_FIRST = re.compile(r"evaluation|engineering|statement of basis|permit|application|notice|initial study|technical", re.I)
LOW_VALUE = re.compile(r"spanish|aviso|chinese|vietnamese|tagalog|newspaper|affidavit", re.I)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:60]


def new_fac(key, name, source, **kw):
    f = {"key": key, "name": clean_ws(name), "source": source, "company": "", "county": "", "city": "", "address": "", "codes": [], "hint": "",
         "lat": None, "lon": None, "found_by": [source], "links": [], "permits": [], "applications": [], "docs": [], "equipment": [], "sic": ""}
    f.update(kw)
    return f


def fold(facs, f):
    k = f["key"]
    if k not in facs:
        facs[k] = f
        return f
    o = facs[k]
    for field in ("company", "county", "city", "address", "hint", "lat", "lon", "sic"):
        if not o.get(field) and f.get(field):
            o[field] = f[field]
    for field in ("codes", "links", "permits", "applications", "docs", "equipment", "found_by"):
        for x in f.get(field) or []:
            if x not in o[field]:
                o[field].append(x)
    return o


class Net:
    """One session per host family; every call counted; give-ups reported to fetch.py's failure log."""
    def __init__(self):
        self.calls = 0
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.warmed = set()

    def warm(self, url):
        if url not in self.warmed:
            self.s.get(url, timeout=60)
            self.warmed.add(url)

    def request(self, method, url, **kw):
        self.calls += 1
        for i in range(3):
            try:
                r = self.s.request(method, url, timeout=kw.pop("timeout", 90), **kw)
                if r.status_code < 500:
                    return r
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "harvest_permits request failed")
        return None

    def page(self, url, render=False):
        self.calls += 1
        p = fetch.fetch_page(url, timeout=120, force_render=render) if render else get(url)
        if p.status != "200":
            report_failure(url, p.status)
            return None
        return p


# ------------------------------------------------------------- Bay Area ---

TB = re.compile(r'new TableBlock\(\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)",\s*(-?\d+)')


def bay_tables(html):
    """[(heading, page id, data source GUID, hash)] for each script table on a Bay Area page, with the nearest <h2> above it."""
    out = []
    for m in TB.finditer(html):
        h = re.findall(r"<h2>([^<]*)</h2>", html[:m.start()])
        out.append((clean_ws(h[-1]) if h else "", m.group(1), m.group(3), m.group(4)))
    return out


def parse_bay_rows(data, page_heading=""):
    """Rows of the table data call (a dict with Count and Data, or a bare list) as one shape:
    {date, plant_number, name, application, application_name, notice_url, description, status, address, city, county, table}.
    The notice tables have Date, PlantNumber, PlantName, ApplicationNumber, Documents and Description; the Recent Permit
    Applications table has FacilityInfo, ApplicationName, Status, InitialSubmissionDate, Address, City and County."""
    rows = data.get("Data") if isinstance(data, dict) else data
    out = []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        a = re.search(r'href=\\?"([^"\\]+)', r.get("Documents") or "")
        if "FacilityInfo" in r:
            fac = [x for x in clean_ws(r.get("FacilityInfo")).split("(")][0].strip()
            out.append({"date": iso_date(str(r.get("InitialSubmissionDate") or "")), "plant_number": clean_ws(r.get("FacilityNumber")), "name": fac,
                        "application": clean_ws(r.get("ApplicationNumber")), "application_name": clean_ws(r.get("ApplicationName")), "notice_url": "",
                        "description": clean_ws(r.get("ApplicationName")), "status": clean_ws(r.get("Status")), "city": clean_ws(r.get("City")),
                        "county": clean_ws(r.get("County")).replace(" County", ""), "address": clean_ws(clean(r.get("Address") or "")), "table": page_heading or "Recent Permit Applications"})
            continue
        out.append({"date": iso_date(str(r.get("Date") or "")), "plant_number": clean_ws(r.get("PlantNumber")),
                    "name": clean_ws(r.get("PlantName") or clean(r.get("Documents") or "")),
                    "application": clean_ws((r.get("ApplicationNumber") or "").replace("&amp;", "&")), "application_name": "",
                    "notice_url": urljoin(BAY, a.group(1)) if a else "", "status": "on public notice", "city": "", "county": "", "address": "",
                    "description": clean_ws(clean(r.get("Description") or "")).replace("N/A", "").strip(), "table": page_heading})
    return out


def parse_bay_notice(data):
    """Documents of one notice page from its table data call: [{name, url, meta}]. The page builds its document list with script, like the
    list pages, so the rows come from the same data call (the rows' DocumentFile cell holds the link)."""
    rows = data.get("Data") if isinstance(data, dict) else data
    docs, seen = [], set()
    for r in rows or []:
        cell = r.get("DocumentFile") or r.get("Documents") or ""
        for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>(.*?)(?=<a |$)', cell, re.S | re.I):
            u = urljoin(BAY, m.group(1).replace("&amp;", "&"))
            if u not in seen:
                seen.add(u)
                docs.append({"name": clean(m.group(2)) or Path(u.split("?")[0]).name, "url": u, "meta": clean(m.group(3))[:80]})
    return docs


def collect_bay(net, facs, since, notice_cap=40):
    n = 0
    for page in BAY_PAGES:
        p = net.page(page)
        if not p:
            continue
        for heading, pid, ds, h in bay_tables(p.text):
            if "Permit Applications - 20" in heading and heading[-4:].isdigit() and heading[-4:] < since[:4]:
                continue
            b = base64.b64encode(ds.encode()).decode()
            r = net.request("GET", f"{BAY}/en/api/admin/table/data/{pid}/{b}/{h}")
            if not r or r.status_code != 200:
                continue
            try:
                rows = parse_bay_rows(r.json(), heading or "Recent Permit Applications")
            except ValueError:
                report_failure(r.url, r.status_code, "not JSON")
                continue
            for row in rows:
                if row["date"] and row["date"] < since:
                    continue
                recent = row["table"].startswith("Recent")
                if recent and not (GEN_WORDS.search(row["application_name"] + " " + row["name"]) or cc.POWER_NAME.search(row["name"])):
                    continue
                f = new_fac("bay-" + slug(row["plant_number"] + "-" + row["name"]), row["name"], "Bay Area Air District", hint=row["description"], city=row["city"],
                            county=row["county"], address=row["address"], codes=[row["plant_number"]],
                            links=[{"kind": "Bay Area notice", "url": row["notice_url"]}] if row["notice_url"] else [])
                f["applications"].append({"number": row["application"], "type": row["application_name"] or "Authority to Construct or Permit to Operate",
                                          "status": row["status"], "step": row["date"], "url": row["notice_url"]})
                fold(facs, f)
                n += 1
    return n


def read_bay_notices(net, facs, keys, cap):
    """Open the notice page of each given facility and read its engineering evaluation."""
    for k in keys:
        f = facs[k]
        for l in [x for x in f["links"] if x["kind"] == "Bay Area notice"][:1]:
            p = net.page(l["url"])
            tabs = bay_tables(p.text) if p else []
            if not tabs:
                continue
            _, pid, ds, h = tabs[0]
            r = net.request("GET", f"{BAY}/en/api/admin/table/data/{pid}/{base64.b64encode(ds.encode()).decode()}/{h}")
            try:
                data = r.json() if r and r.status_code == 200 else {}
            except ValueError:
                data = {}
            for d in sorted(parse_bay_notice(data), key=lambda d: (bool(LOW_VALUE.search(d["name"])), not READ_FIRST.search(d["name"])))[:cap]:
                if d not in f["docs"]:
                    f["docs"].append(d)
    read_documents(net, facs, keys, cap)


# ------------------------------------------------------------ South Coast ---

def parse_find_search(html):
    """[{id, name, address, status}] from a FacilitySearch answer."""
    out = []
    for blk in re.split(r'(?=<div[^>]*class="[^"]*facilityDetail)', html)[1:] or [html]:
        t = clean(blk)
        m = re.search(r"\b(\d{4,7})\s+Facility Name\s+(.*?)\s+Facility Address:\s+(.*?)\s+Status:\s+(\w+)", t)
        if m:
            out.append({"id": m.group(1), "name": m.group(2), "address": m.group(3), "status": m.group(4)})
    if not out:
        for m in re.finditer(r"\b(\d{4,7})\s+Facility Name\s+(.*?)\s+Facility Address:\s+(.*?)\s+Status:\s+(\w+)", clean(html)):
            out.append({"id": m.group(1), "name": m.group(2), "address": m.group(3), "status": m.group(4)})
    return out


def parse_find_detail(html):
    t = clean(html)
    g = lambda rx: (re.search(rx, t) or [None, ""])[1]
    return {"address": g(r"Address:\s+(.*?)\s+Facility ID"), "status": g(r"Status:\s+(\w+)"), "sic": g(r"SIC Code\s+(\d{4})"), "sic_text": g(r"SIC Code\s+\d{4}\s+(.*?)$")[:80]}


def parse_find_equipment(html):
    """[{application, equipment, application_status, permit_status, permit, issued, applied, type}] from EquipmentList."""
    out = []
    for m in re.finditer(r"(\d{5,7})\s+(.*?)\s+Application Status\s*:\s*(.*?)\s+Permit Status\s*:\s*(.*?)\s+Permit Number\s*:\s*(\S*)\s+Issue Date\s*:\s*(\S*)"
                         r"\s+Application Date\s*:\s*(\S*)\s+Type\s*:\s*(\w+)", clean(html)):
        out.append({"application": m.group(1), "equipment": m.group(2), "application_status": m.group(3), "permit_status": m.group(4), "permit": m.group(5),
                    "issued": iso_date(m.group(6)), "applied": iso_date(m.group(7)), "type": m.group(8)})
    return out


def find_search(net, name):
    net.warm(FIND)
    r = net.request("POST", FIND + "Facility/FacilitySearch", headers={"X-Requested-With": "XMLHttpRequest"},
                    json={"request": {"FacilityName": name[:40], "StreetName": "", "City": "", "Zip": "", "Rec": False, "Tv": False, "Page": 1, "PageSize": 25,
                                      "OrderBy": "name", "Ascending": True}})
    return parse_find_search(r.text) if r and r.status_code == 200 else []


def collect_find(net, facs, plants, extra_names, max_equipment_pages=3):
    n = 0
    names = {}
    for p in plants:
        for t in p["terms"][-1:]:
            names[t] = p["id"]
    for e in extra_names:
        names[e.lower()] = ""
    for term in names:
        for hit in find_search(net, term):
            if not cc.term_in(term, hit["name"]) and not any(cc.term_in(t, hit["name"]) for t in [term]):
                continue
            d = net.request("GET", FIND + "Facility/FacilityDetail", params={"facilityId": hit["id"]})
            det = parse_find_detail(d.text) if d and d.status_code == 200 else {}
            f = new_fac("scaqmd-" + hit["id"], hit["name"], "South Coast AQMD", address=det.get("address") or hit["address"], sic=det.get("sic", ""),
                        codes=[f"SIC {det['sic']}"] if det.get("sic") else [], links=[{"kind": "South Coast FIND facility", "url": f"{FIND}?facilityId={hit['id']}"}],
                        city=(re.search(r",\s*([A-Za-z .]+),\s*CA", hit["address"]) or [None, ""])[1])
            f["found_by"] = ["South Coast AQMD name search: " + term]
            for page in range(1, max_equipment_pages + 1):
                r = net.request("POST", FIND + "Equipments/EquipmentList", headers={"X-Requested-With": "XMLHttpRequest"},
                                json={"request": {"FacilityId": hit["id"], "Page": page, "PageSize": 50, "OrderBy": "appl_nbr", "Ascending": False}})
                eq = parse_find_equipment(r.text) if r and r.status_code == 200 else []
                for e in eq:
                    f["equipment"].append(f"{e['equipment']} (application {e['application']}, {e['application_status']}, permit {e['permit'] or 'none'} {e['permit_status']}, applied {e['applied']})")
                    f["permits"].append({"number": e["permit"] or e["application"], "type": e["type"], "status": e["permit_status"], "step": e["issued"]})
                if len(eq) < 50:
                    break
            fold(facs, f)
            n += 1
    return n


# ----------------------------------------------------- San Joaquin Valley ---

SJV_FORM = {"FacilityResultCount": "0", "PermitResultCount": "0", "Facility.Name": "", "Facility.SICCode": "", "Facility.Note": "", "Facility.Street": "",
            "Facility.City": "", "Facility.ZipCode": "", "Facility.County": "", "Permit.PermitID": "", "Permit.EquipmentDescription": "",
            "Permit.ApplicationStatus": "Permit to Operate"}


def parse_sjv_facilities(j):
    out = []
    for x in (j or {}).get("data") or []:
        out.append({"id": x.get("id"), "name": clean_ws(x.get("name")), "street": clean_ws(x.get("street")), "city": clean_ws(x.get("city")), "county": clean_ws(x.get("county")),
                    "note": clean_ws(x.get("note")), "sic": x.get("sicCode") or "", "permits": x.get("numberOfPermits"), "title_v": bool(x.get("isTitleV"))})
    return out


def parse_sjv_permits(j):
    return [{"id": x.get("permitID"), "equipment": clean_ws(x.get("equipmentDescription")), "status": x.get("applicationStatus") or ""} for x in (j or {}).get("data") or []]


def parse_sjv_notices(html):
    """Notice cards on the Valley Air District notices page: [{date, text, facility_ids, links}]."""
    out = []
    for card in re.split(r'<div class="vad-card vad-card--notice', html)[1:]:
        d = re.search(r"(\d{2}/\d{2}/\d{4})", card)
        desc = re.search(r'<div class="description">(.*?)</div>', card, re.S)
        text = clean(desc.group(1)) if desc else ""
        out.append({"date": iso_date(d.group(1)) if d else "", "text": text, "facility_ids": re.findall(r"\(([A-Z]-\d+)", text),
                    "links": [urljoin(SJV_NOTICES, h) for h in re.findall(r'href="([^"]+\.(?:pdf|PDF))"', card)]})
    return out


def sjv_post(net, form, extra):
    net.warm(SJV)
    d = dict(SJV_FORM)
    d.update(form)
    d.update({"draw": "1", "length": "100"})
    d.update(extra)
    r = net.request("POST", SJV + "/Search/SearchByFacilityDataTable", data=d)
    try:
        return r.json() if r and r.status_code == 200 else {}
    except ValueError:
        return {}


def collect_sjv(net, facs, plants, extra_names, since, max_pages=6):
    n = 0
    found = []
    for pg in range(max_pages):
        rows = parse_sjv_facilities(sjv_post(net, {"Facility.SICCode": "4911"}, {"start": str(pg * 100)}))
        found += rows
        if len(rows) < 100:
            break
    for term in [p["terms"][-1] for p in plants if p["terms"]] + list(extra_names):
        found += parse_sjv_facilities(sjv_post(net, {"Facility.Keyword": term}, {"start": "0", "length": "25"}))
    for x in found:
        f = new_fac("sjv-" + x["id"], x["name"], "San Joaquin Valley APCD", address=x["street"], city=x["city"], county=x["county"].title(), hint=x["note"], sic=str(x["sic"]),
                    codes=[f"SIC {x['sic']}"], links=[{"kind": "Valley Air facility", "url": f"{SJV}/Facility/Index?FacilityID={x['id']}"}])
        f["permits"].append({"number": x["id"], "type": "facility", "status": "Title V" if x["title_v"] else "", "step": f"{x['permits']} permits"})
        fold(facs, f)
        n += 1
    p = net.page(SJV_NOTICES)
    if p:
        for c in parse_sjv_notices(p.text):
            if c["date"] and c["date"] < since:
                continue
            if not (GEN_WORDS.search(c["text"]) or any(k in c["text"] for k in ("Federally Mandated", "power", "Power", "Energy", "Cogen"))):
                continue
            name = re.sub(r"^.*?(?:to|for)\s+", "", c["text"].split(" at ")[0])[:90]
            f = new_fac("sjv-notice-" + slug(c["date"] + name), name, "San Joaquin Valley APCD notice", hint=c["text"][:500], links=[{"kind": "Valley Air notices page", "url": SJV_NOTICES}] + [{"kind": "notice", "url": u} for u in c["links"]])
            f["permits"].append({"number": ", ".join(c["facility_ids"]), "type": "notice", "status": "notice", "step": c["date"]})
            fold(facs, f)
            n += 1
    return n


def read_sjv_equipment(net, facs, keys):
    for k in keys:
        f = facs[k]
        fid = f["key"][4:] if f["key"].startswith("sjv-") and not f["key"].startswith("sjv-notice") else ""
        if not fid:
            continue
        net.s.get(f"{SJV}/Facility/Index", params={"FacilityID": fid}, timeout=60)
        r = net.request("POST", f"{SJV}/Facility/FacilityDocuments?facilityID={fid}", data={"draw": "1", "start": "0", "length": "100"})
        try:
            rows = parse_sjv_permits(r.json()) if r and r.status_code == 200 else []
        except ValueError:
            rows = []
        for x in rows:
            f["equipment"].append(f"{x['id']}: {x['equipment']} ({x['status']})")


# ------------------------------------------------------- Sacramento Metro ---

def parse_sac_notices(html):
    """[{title, url, category}] from the rendered notices page. Category headings are the plain words before each group of links."""
    out, cat = [], ""
    body = html[html.find("Filter By"):] if "Filter By" in html else html
    for m in re.finditer(r'(?:<(?:h\d|strong|b|span)[^>]*>\s*(BACT Determinations|CEQA|Other|Permit Applications)\s*</(?:h\d|strong|b|span)>)|'
                         r'<a [^>]*href="([^"]*News-Notices-Details\?UniqueID=[^"]+)"[^>]*>(.*?)</a>', body, re.S | re.I):
        if m.group(1):
            cat = m.group(1)
        else:
            out.append({"title": clean(m.group(3)), "url": urljoin("https://www.airquality.org", m.group(2).replace("&amp;", "&")), "category": cat})
    return out


def collect_sac(net, facs):
    p = net.page(SAC_NOTICES, render=True)
    n = 0
    if not p:
        return n
    for x in parse_sac_notices(p.text):
        if x["category"] and x["category"].lower() not in ("permit applications", "other") and not GEN_WORDS.search(x["title"]):
            continue
        f = new_fac("sac-" + slug(x["title"]), x["title"], "Sacramento Metropolitan AQMD notice", hint=x["category"], links=[{"kind": "Sac Metro notice", "url": x["url"]}])
        f["permits"].append({"number": "", "type": "notice", "status": "notice", "step": x["category"]})
        fold(facs, f)
        n += 1
    return n


# ------------------------------------------------------------------ ECHO ---

def parse_echo(data):
    out = []
    for f in ((data or {}).get("Results") or {}).get("Facilities") or []:
        def num(x):
            try:
                return float(x)
            except (TypeError, ValueError):
                return None
        out.append({"name": f.get("AIRName") or "", "source_id": f.get("SourceID") or "", "address": f.get("AIRStreet") or "", "city": f.get("AIRCity") or "",
                    "county": f.get("AIRCounty") or "", "lat": num(f.get("FacLat")), "lon": num(f.get("FacLong")), "naics": f.get("AIRNAICSDescs") or "",
                    "programs": f.get("AIRPrograms") or "", "registry_id": f.get("RegistryID") or ""})
    return out


def collect_echo(net, facs, sics=("4911", "7374")):
    n = 0
    for sic in sics:
        r = net.request("GET", ECHO + ".get_facilities", params={"output": "JSON", "p_st": "CA", "p_sic": sic, "p_act": "Y"})
        try:
            qid = (((r.json() if r else {}).get("Results") or {}).get("QueryID"))
        except ValueError:
            qid = None
        if not qid:
            continue
        for pageno in range(1, 6):
            q = net.request("GET", ECHO + ".get_qid", params={"output": "JSON", "qid": qid, "pageno": pageno, "pagesize": 500, "qcolumns": ECHO_COLS})
            try:
                rows = parse_echo(q.json()) if q and q.status_code == 200 else []
            except ValueError:
                rows = []
            for e in rows:
                fold(facs, new_fac("echo-" + e["source_id"], e["name"], "EPA ECHO", county=e["county"], city=e["city"], address=e["address"], sic=sic,
                                   codes=[f"SIC {sic}", e["naics"]], hint=e["programs"], lat=e["lat"], lon=e["lon"],
                                   links=[{"kind": "ECHO facility", "url": f"https://echo.epa.gov/detailed-facility-report?fid={e['registry_id']}"}]))
                n += 1
            if len(rows) < 500:
                break
    return n


# ------------------------------------------------------------- documents ---

def doc_facts(text):
    sents = sentences(text)
    return {"engines": [s[:260] for s in sents if re.search(r"generator|engine|turbine", s, re.I) and SIZE.search(s)][:12],
            "makers": pick(text, DOCKET_MAKER, 6, 8, 220), "sizes": pick(text, SIZE, 8, 8, 220),
            "fuel": [s[:240] for s in sents if re.search(r"diesel|natural gas|biogas|hydrogen", s, re.I)][:5]}


def read_documents(net, facs, keys, cap):
    for k in keys:
        f = facs[k]
        for d in f["docs"][:cap]:
            dest = PERMITS / "docs" / slug(k) / (slug(d["name"]) + ".txt")
            if dest.exists():
                text = dest.read_text(encoding="utf-8")
            else:
                p = net.page(d["url"])
                text = p.text if p else ""
                if len(text) < 200:
                    d["state"] = "not downloaded; open the address by hand"
                    continue
                save_text(dest, text, d["url"], "harvest_permits: text of the district document")
                time.sleep(1)
            d["saved"] = str(dest.relative_to(REPO))
            d["facts"] = {a: b for a, b in doc_facts(text).items() if b}


# ----------------------------------------------------------------- output ---

def slim(f):
    keep = ("key", "name", "source", "company", "county", "city", "address", "codes", "hint", "lat", "lon", "found_by", "links", "permits", "applications", "docs", "equipment", "sic")
    return {k: f.get(k) for k in keep}


def fac_md(f, how=""):
    L = [f"- {f['name']} ({', '.join(x for x in (f['city'], f['county']) if x) or 'place not shown'}; {f['source']})"]
    if how:
        L.append(f"    - match: {how}")
    if f["hint"]:
        L.append(f"    - text: {f['hint'][:300]}")
    for p in f["permits"][:15]:
        L.append(f"    - permit: {p['number']} {p['type']} {p['status']} {p['step']}".rstrip())
    for a in f["applications"][:10]:
        L.append(f"    - application: {a['number']} {a['type']}, {a['status']}, {a['step']}")
    if f["equipment"]:
        L.append("    - equipment on the district list: " + "; ".join(f["equipment"][:12]))
    for l in f["links"][:3]:
        L.append(f"    - {l['kind']}: {l['url']}")
    for d in f["docs"]:
        L.append(f"    - document {d['name']}: {d['url']}" + (f" (saved {d['saved']})" if d.get("saved") else "") + (f" ({d['state']})" if d.get("state") else ""))
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"        - {k}: {str(s)[:240]}")
    return L


def write_outputs(facs, plants, batch_dir, today, calls, ok):
    PERMITS.mkdir(parents=True, exist_ok=True)
    matches, leads, unmatched, matched = {}, {k: [] for k in cc.LEADS}, [], []
    for f in facs.values():
        mp, ml = cc.match(f, plants)
        for p in mp:
            matches.setdefault(p["id"], {"name": p["name"], "facilities": []})["facilities"].append({"key": f["key"], "name": f["name"], "how": "matched by name, check it is this plant"})
        for k in ml:
            leads[k].append(f["key"])
        if mp or ml:
            matched.append(slim(f))
        elif cc.power_like(f):
            unmatched.append(slim(f))
    for pid, m in matches.items():
        L = [f"# {m['name']} ({pid}): California air district records", ""]
        for x in m["facilities"]:
            L += fac_md(facs[x["key"]], x["how"]) + [""]
        (PERMITS / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
        (PERMITS / f"{pid}.json").write_text(json.dumps({"plant": m["name"], "facilities": [slim(facs[x["key"]]) for x in m["facilities"]]}, indent=1), encoding="utf-8")
    (PERMITS / "_unmatched.md").write_text(
        "# California facilities that look like power or data center sites but match no GEM plant or lead\n\nEach may be a plant outside this batch, a plant GEM lacks, "
        "a backup generator fleet at a data center or another site, or not a power plant at all. Check engines or turbines of 50 MW or more in total "
        "(electrical generating capacity only).\n\n" + "\n".join("\n".join(fac_md(facs[u["key"]])) for u in unmatched) + "\n", encoding="utf-8")
    (PERMITS / "_leads.md").write_text("# Leads found in the district records\n\n" + "\n".join(
        f"## {k}\n\n" + "\n".join("\n".join(fac_md(facs[x])) for x in v) for k, v in leads.items() if v) + "\n", encoding="utf-8")
    (PERMITS / "_applications.md").write_text("# Applications on public notice or received (Bay Area)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["applications"] and cc.power_like(f)) + "\n", encoding="utf-8")
    (PERMITS / "_notices.md").write_text("# District notices that look like power or engine permits\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if any(p["status"] == "notice" for p in f["permits"])) + "\n", encoding="utf-8")
    (PERMITS / "_echo.md").write_text("# EPA ECHO California SIC 4911 and 7374 facilities (cross-check)\n\n" + "\n".join(
        "\n".join(fac_md(f)) for f in facs.values() if f["source"] == "EPA ECHO") + "\n", encoding="utf-8")
    data = {"harvested": today, "complete": ok, "matches": matches, "leads": leads, "unmatched": unmatched, "matched": matched, "calls": calls}
    batch_dir.mkdir(parents=True, exist_ok=True)
    (batch_dir / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (PERMITS / "index.json").write_text(json.dumps({"harvested": today, "facilities": len(facs), "matched_plants": len(matches), "unmatched": len(unmatched), "calls": calls}, indent=1), encoding="utf-8")
    (batch_dir / "harvest_summary.md").write_text(
        f"# California air district harvest, {today}\n\n{len(facs)} facilities from the Bay Area, South Coast, San Joaquin Valley and Sacramento readers and ECHO. "
        f"{len(matches)} GEM plants matched by name; {len(unmatched)} power-like facilities match nothing. Calls: {calls}." + ("" if ok else " Some sources failed; run again before concluding anything.") + "\n", encoding="utf-8")
    return data


SOURCES = ("bay", "scaqmd", "sjv", "sac", "echo")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-ca")
    ap.add_argument("--only-source", choices=SOURCES, action="append")
    ap.add_argument("--limit", type=int, default=3, help="documents read per facility (default 3)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-plants", type=int, default=0, help="search only the first N plants by name (smoke runs)")
    ap.add_argument("--since", default="2024-01-01")
    args = ap.parse_args(argv)
    net, facs, ok = Net(), {}, True
    plants = cc.load_plants()
    if args.max_plants:
        plants = plants[:args.max_plants]
    extra = ["Equinix", "Vantage", "Digital Realty", "Amazon Data Services", "Microsoft", "Stack Infrastructure", "CoreSite", "QTS", "Aligned", "CyrusOne", "NTT", "Switch"]
    want = set(args.only_source or SOURCES)
    steps = {"bay": lambda: collect_bay(net, facs, args.since), "scaqmd": lambda: collect_find(net, facs, plants, extra[:6]),
             "sjv": lambda: collect_sjv(net, facs, plants, extra[:4], args.since), "sac": lambda: collect_sac(net, facs), "echo": lambda: collect_echo(net, facs)}
    report = []
    for s in SOURCES:
        if s in want:
            try:
                report.append(f"{s}: {steps[s]()} records")
            except Exception as e:  # noqa: BLE001 one district failing never stops the others
                ok = False
                report.append(f"{s}: failed ({type(e).__name__}: {e})")
    if not args.no_docs and not args.dry_run:
        keys = [k for k, f in facs.items() if (cc.match(f, plants)[0] or cc.match(f, plants)[1] or cc.power_like(f)) and f["source"] == "Bay Area Air District"
                and any(l["kind"] == "Bay Area notice" for l in f["links"])]
        read_bay_notices(net, facs, keys[:20], args.limit)
        read_sjv_equipment(net, facs, [k for k, f in facs.items() if cc.match(f, plants)[0] and f["source"] == "San Joaquin Valley APCD"][:20])
    print("; ".join(report))
    if args.dry_run:
        print(f"{len(facs)} facilities")
        return 0
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = write_outputs(facs, plants, out, dt.date.today().isoformat(), net.calls, ok)
    print(f"wrote {out}/facilities.json: {len(facs)} facilities, {len(data['matches'])} plants matched, {len(data['unmatched'])} unmatched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
