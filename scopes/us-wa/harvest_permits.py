"""
Harvest Washington air permit records before a research sweep (scope us-wa).

Washington has no single air permit system. The Department of Ecology permits sources in eastern Washington and a few
statewide (Quincy and Wenatchee data centers, TransAlta Centralia, Title V sources), the Energy Facility Site Evaluation
Council (EFSEC) sites large plants (read in harvest_psc.py), and seven local clean air agencies permit everything else in their
counties: Puget Sound Clean Air Agency (King, Kitsap, Pierce, Snohomish), Northwest Clean Air Agency (Whatcom, Skagit,
Island), Southwest Clean Air Agency (Clark, Cowlitz, Lewis, Skamania, Wahkiakum), Spokane Regional, Benton, Olympic Region
(ORCAA: Clallam, Grays Harbor, Jefferson, Mason, Pacific, Thurston) and Yakima Regional. What was found on 2026-12-10, no login:

  1. Ecology Facility/Site search, https://apps.ecology.wa.gov/facilitysite/ (GET with query words, 100 rows a page; paging is a
     GET with NewSearchFlag=false, Paging.CurrentPage=<page-1> and Paging.PagingSubAction=2). It is a registry: every site Ecology
     tracks, its Ecology program interactions (Air Qual Permit Source, Air Qual Oper Permit Source, PSD, Synthetic Minor) with program IDs,
     address, county, region and the point. It holds no permit documents. This harvester searches it for every GEM plant and for data
     center words.
  2. Ecology's data center page, https://ecology.wa.gov/Air-Climate/Air-quality/Data-Centers: every data center Ecology permits (Quincy,
     East Wenatchee, Wenatchee, Moses Lake, Cle Elum, Olympia) with each approval order, technical support document and application.
  3. Ecology public comment notices (air quality), https://ecology.wa.gov/events/search/search-all (GET with fa=2).
  4. Southwest Clean Air Agency air discharge permit search, https://www.swcleanair.gov/permits/permitADPsearch.asp: a form with one
     select of about 1,200 plants. A POST of PlantID to permitADPlist.asp returns every permit of the plant with the permit, technical
     support document and SEPA links. This harvester reads it for every GEM plant in SWCAA's counties and for power-like names.
  5. Notice and permit pages of the other local agencies (PSCAA's new construction project list, open for comment and Title V pages,
     Spokane's permits under review, Benton, NWCAA, ORCAA and Yakima notice pages, SWCAA's applications, comment and hearing pages).
     These list current notices, not an archive; they are read for the GEM plants, power words and data center words.
  6. EPA ECHO air facility service for SIC 4911 (cross-check only).

Steps:
  1. Read the sources above.
  2. Match every Ecology and SWCAA facility and ECHO row to the scope's GEM plants (PLANTS below: a name pattern and the agency).
  3. Write scopes/us-wa/work/permits/<plant_id>.md, _unmatched.md (power-like or data center sites that match no plant),
     _notices.md (current notices of every agency), index.json and batches/us-wa/harvest/facilities.json (the shared file
     data_center_fleets.py and build_state_brief.py read: unmatched and matched lists of dicts with name, codes, city, county, permits
     and docs).

Offline: `python scopes/us-wa/harvest_permits.py --match-only` rebuilds the md and json from the saved read in
scopes/us-wa/work/permits_read.json, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, harvest_out, log_download, report_failure  # noqa: E402

SCOPE = "us-wa"
STATE = "Washington"
FACILITY = "https://apps.ecology.wa.gov/facilitysite/"
DC_PAGE = "https://ecology.wa.gov/Air-Climate/Air-quality/Data-Centers"
EVENTS = "https://ecology.wa.gov/events/search/search-all"
SWCAA = "https://www.swcleanair.gov/permits/"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": lib.UA}
AIR_INTERACTIONS = ["AQPS", "AQOPS", "AQPSD", "AQSYNMNR", "AQRS"]

# GEM plant -> name pattern (on a registry or permit facility name), the agency that permits it and the SWCAA plant IDs checked by
# hand on 2026-12-10 against the SWCAA select list.
PLANTS = {
    "L100000104247": {"rx": r"centralia (steam|power|gener)|transalta centralia gener|lna transalta|transalta centralia llc", "agency": "Ecology", "swcaa": ["654", "2371"]},
    "L100000402185": {"rx": r"chehalis (power )?gener", "agency": "SWCAA and EFSEC", "swcaa": ["1800"]},
    "L100000402239": {"rx": r"encogen", "agency": "NWCAA", "swcaa": []},
    "L100000402240": {"rx": r"ferndale", "agency": "NWCAA", "swcaa": []},
    "L100000401559": {"rx": r"frederickson (power|1\b|energy)|atlantic power.*frederickson|tacoma.*frederickson", "agency": "PSCAA", "swcaa": []},
    "L100000402241": {"rx": r"puget sound energy.{0,5}frederickson|frederickson (gener|peak|plant)", "agency": "PSCAA", "swcaa": []},
    "L100000402242": {"rx": r"fredonia", "agency": "NWCAA", "swcaa": []},
    "L100000402243": {"rx": r"goldendale (gener|energy)|goldendale power", "agency": "Ecology", "swcaa": []},
    "L100000402022": {"rx": r"grays harbor (energy|gener|power)", "agency": "ORCAA and EFSEC", "swcaa": []},
    "L100001047723": {"rx": r"puget sound refin|hf sinclair.*anacortes|anacortes refin|tesoro anacortes", "agency": "NWCAA", "swcaa": []},
    "L100000402244": {"rx": r"mint farm", "agency": "SWCAA", "swcaa": ["2429"]},
    "L100000401735": {"rx": r"avista.{0,5}nect|northeast (turbine|combust|gener|power)|northeast.*spokane", "agency": "Spokane Regional", "swcaa": []},
    "L100000402237": {"rx": r"river road gener|clark public utilities.*river road", "agency": "SWCAA", "swcaa": ["1809"]},
    "L100000402245": {"rx": r"sumas (power|energy|cogen|gener)|puget sound energy.{0,5}sumas", "agency": "NWCAA", "swcaa": []},
    "L100000402246": {"rx": r"whitehorn", "agency": "NWCAA", "swcaa": []},
}
# words searched in the Ecology registry for data centers and large engine or turbine sites
DC_QUERIES = ["data center", "datacenter", "microsoft", "sabey", "cyrusone", "vantage", "h5 data", "nttdata", "yahoo", "oath", "intergate",
              "dell", "amazon", "aws", "google", "meta platforms", "equinix", "digital realty", "ntt", "stack infrastructure", "compass",
              "crypto", "bitcoin", "hyperscale", "titan", "rs manager", "actapio", "ecolab", "applied digital", "cloud"]
DC_CITIES = ["Quincy", "East Wenatchee", "Wenatchee", "Moses Lake", "Pasco", "Richland", "Tukwila", "Seattle", "Ephrata", "Malaga", "Cle Elum",
             "Olympia", "Hillsboro", "Spokane", "Tacoma", "Kent", "Auburn", "Bellevue", "Redmond", "Dalles", "Goldendale", "Rock Island", "Mattawa", "George"]
POWER_SIC = ("4911", "4931", "4939")
POWER_NAME = re.compile(r"power|electric|energy (cent|stat)|generat|cogen|turbine|fuel cell|bloom|peak|steam plant|refin", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital realty|equinix|cyrusone|vantage|nttdata|"
                     r"sabey|h5 data|microsoft|intergate|rs manager|actapio|titan|cloud|server farm|oath|yahoo", re.I)
NOISE = re.compile(r"school|hospital|univers|church|college|prison|store|gas station|service station|chevron|shell\b|arco|7-eleven|"
                   r"sewage|\bwater\b|sludge|landfill|dairy|nursing|library|police|fire (co|dept)|compressor station|wind|solar|"
                   r"cannabis|espresso|market\b|apartments", re.I)
WATCH = re.compile(r"data ?cent|crypto|bitcoin|generator|engine|turbine|combined cycle|cogenerat|megawatt|\bMW\b|power plant|peaker|"
                   r"natural gas|fuel cell|hyperscale|energy (storage|facility|center)|diesel|emergency", re.I)

# Notice and permit pages of the local agencies (read 2026-12-10).
AGENCY_PAGES = {
    "pscaa": ("Puget Sound Clean Air Agency", ["https://pscleanair.gov/176/List-of-New-Construction-Projects",
                                                 "https://pscleanair.gov/175/Permits-Open-for-Comment",
                                                 "https://pscleanair.gov/460/Recent-Permitting-Projects",
                                                 "https://pscleanair.gov/181/Title-V-Operating-Permits"]),
    "spokane": ("Spokane Regional Clean Air Agency", ["https://spokanecleanair.org/about/permits-under-review/",
                                                       "https://spokanecleanair.org/for-business/notice-of-construction/",
                                                       "https://spokanecleanair.org/news-notices/"]),
    "benton": ("Benton Clean Air Agency", ["https://bentoncleanair.org/for-business/notice-of-construction/",
                                           "https://bentoncleanair.org/news-notices/", "https://bentoncleanair.org/for-business/air-operating-permits/"]),
    "nwcaa": ("Northwest Clean Air Agency", ["https://nwcleanairwa.gov/public-notices/",
                                              "https://nwcleanairwa.gov/resources/construction-new-source-review-permits/",
                                              "https://nwcleanairwa.gov/resources/aop-page/"]),
    "orcaa": ("Olympic Region Clean Air Agency", ["https://www.orcaa.org/for-business/notices-registered-businesses/",
                                                  "https://www.orcaa.org/news-notices/", "https://www.orcaa.org/for-business/air-operating-permits-aop/"]),
    "yakima": ("Yakima Regional Clean Air Agency", ["https://www.yakimacleanair.org/notices/"]),
    "swcaa": ("Southwest Clean Air Agency", ["https://www.swcleanair.gov/permits/applications.asp", "https://www.swcleanair.gov/permits/publiccomments.asp",
                                             "https://www.swcleanair.gov/permits/publichearings.asp", "https://www.swcleanair.gov/permits/othernotices.asp",
                                             "https://www.swcleanair.gov/permits/adpfinal.asp", "https://www.swcleanair.gov/permits/sepa.asp"]),
    "ecology-noc": ("Ecology notice of construction and air operating permit pages",
                    ["https://ecology.wa.gov/regulations-permits/permits-certifications/air-quality-permits/notice-of-construction-permit",
                     "https://ecology.wa.gov/regulations-permits/permits-certifications/air-quality-permits/air-operating-permit"]),
}


def log(msg):
    print(msg, flush=True)


def fetch(url, tries=3, **kw):
    last = ""
    headers = {**UA, **kw.pop("headers", {})}
    timeout = kw.pop("timeout", 120)
    for i in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=timeout, **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed {tries} times: {last}")
    return None


def text_of(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", html or "", flags=re.S)
    return clean_ws(clean(t))


# ---------------------------------------------------- Ecology Facility/Site ---

def parse_facility_rows(html):
    """Search results: FS ID, name, program facility name, address, city, zip."""
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html or "", re.S):
        cells = [clean_ws(clean(c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        m = re.search(r"FacilitySiteReport/(\d+)", tr)
        if m and len(cells) >= 7:
            out.append({"fs_id": m.group(1), "name": cells[2], "program_name": cells[3], "address": cells[4], "city": cells[5].title(), "zip": cells[6]})
    return out


def result_total(html):
    m = re.search(r"Showing (\d+) results|Showing (\d+) - (\d+) of (\d+) results", html or "")
    if not m:
        return 0
    return int(m.group(1) or m.group(4))


def search_facilities(params, max_pages=6):
    """Every row of one registry search (GET, paging as the page's own buttons do it)."""
    q = [(k, v) for k, v in params.items() if not isinstance(v, list)] + [(k, x) for k, v in params.items() if isinstance(v, list) for x in v]
    r = fetch(FACILITY, params=q + [("NewSearchFlag", "true"), ("SearchSubAction", "Search")])
    if not r:
        return []
    rows = parse_facility_rows(r.text)
    total = result_total(r.text)
    page = 1
    while len(rows) < total and page < max_pages:
        r = fetch(FACILITY, params=q + [("NewSearchFlag", "false"), ("Paging.CurrentPage", str(page)), ("Paging.PagingSubAction", "2")])
        more = parse_facility_rows(r.text) if r else []
        if not more:
            break
        rows += more
        page += 1
    return rows


def parse_facility_report(html):
    """Printable report: point, county, region, and the air program interactions with their program IDs."""
    t = re.sub(r"<[^>]+>", "|", re.sub(r"<script.*?</script>|<style.*?</style>", "", html or "", flags=re.S))
    t = re.sub(r"\s*\|[\s|]*", "|", t.replace("&nbsp;", " "))
    g = lambda label: (re.search(re.escape(label) + r"\|([^|]*)", t) or [None, ""])[1].strip()  # noqa: E731
    air = []
    for m in re.finditer(r"\|(Air Qual[^|]*|Air Quality[^|]*)\|([^|]*)\|AIRQUAL\|[^|]*\|(?:[^|@]*@[^|]*\|)?([A-Z]\d{5,}[A-Za-z0-9]*|\d{5,}[A-Za-z0-9-]*)?\|?", t):
        air.append({"interaction": m.group(1).strip(), "program_id": (m.group(3) or "").strip()})
    return {"lat": g("GIS latitude:"), "lon": g("GIS longitude:"), "county": g("County:"), "region": g("Ecology region:"), "air": air}


def report_url(fs_id):
    return f"{FACILITY}FacilitySite/FacilitySiteReport/{fs_id}"


# ------------------------------------------------------------ data centers ---

PERMIT_NO = re.compile(r"\b\d{2}AQ-?[CE]\d{3}\b")


def parse_dc_page(html):
    """Ecology's data center list: [{city, name, permits, docs: [{name, url, date}]}]. Each accordion button names a facility; the
    panel after it lists approval order numbers and links to the orders, technical support documents and applications."""
    seg = html or ""
    i = seg.find("Data centers regulated")
    seg = seg[i:] if i >= 0 else seg
    j = seg.find("Related links")
    seg = seg[:j] if j >= 0 else seg
    out, city = [], ""
    parts = re.split(r"(<h3[^>]*>.*?</h3>|<button[^>]*>.*?</button>)", seg, flags=re.S)
    cur = None
    for part in parts:
        if part.startswith("<h3"):
            city = clean_ws(clean(part))
            cur = None
        elif part.startswith("<button"):
            name = clean_ws(clean(part)).replace("\u2013", "-")
            cur = {"city": city, "name": name, "permits": [], "docs": []}
            out.append(cur)
        elif cur is not None:
            for n in PERMIT_NO.findall(clean(part)):
                if n not in cur["permits"]:
                    cur["permits"].append(n)
            for href, label in re.findall(r"<a [^>]*href=\"([^\"#]+)\"[^>]*>(.*?)</a>", part, re.S | re.I):
                label = clean_ws(clean(label))
                url = urljoin("https://ecology.wa.gov/", href.replace("&amp;", "&"))
                if label and "ecology.wa.gov" in url and not url.endswith("/air-quality-permits"):
                    dm = re.search(r"/(20\d{6})", url)
                    cur["docs"].append({"name": label[:160], "url": url,
                                        "date": f"{dm.group(1)[:4]}-{dm.group(1)[4:6]}-{dm.group(1)[6:]}" if dm else ""})
    return [f for f in out if f["docs"] or f["permits"]]


# ------------------------------------------------------------ Ecology notices ---

def parse_events(html):
    out = []
    for blk in re.findall(r'<div class="search-result-item">(.*?)</div>\s*</div>', html or "", re.S):
        m = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not m:
            continue
        desc = clean_ws(clean(re.sub(r"<br\s*/?>", " ", blk[m.end():])))
        out.append({"title": clean_ws(clean(m.group(2))), "url": urljoin("https://ecology.wa.gov/", m.group(1)), "text": desc})
    return out


# ------------------------------------------------------------------- SWCAA ---

def parse_swcaa_options(html):
    return [{"id": i, "name": clean_ws(clean(n))} for i, n in re.findall(r'<option value="(\d+)~[^"]*">([^<]*)</option>', html or "")]


def parse_swcaa_permits(html):
    """Permits of one plant: number, final date, and the permit, technical support document and SEPA document links."""
    out = []
    for blk in re.split(r"<h4[^>]*>\s*\d+\.\s*PERMIT NO:", html or "")[1:]:
        m = re.search(r"<span[^>]*>\s*([^<\s][^<]*?)\s*</span>", blk)
        final = re.search(r"Date Final:\s*<span[^>]*>\s*([^<]+?)\s*</span>", blk)
        docs = []
        for am in re.finditer(r"<a\s[^>]*href=\"?([^\"\s>]+\.pdf)\"?[^>]*>\s*VIEW", blk, re.I):
            href = am.group(1).replace("\\", "/")
            label = {"ADP": "air discharge permit", "TSD": "technical support document"}.get(
                (re.search(r"\d(ADP|TSD)\.pdf", href) or [None, ""])[1], "SEPA or related document")
            docs.append({"name": label, "url": urljoin(SWCAA, href.replace(" ", "%20"))})
        if m:
            out.append({"number": clean_ws(m.group(1)), "final": clean_ws(final.group(1)) if final else "", "docs": docs})
    return out


# -------------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "ids": (f.get("AIRIDs") or "").split(), "registry_id": f.get("RegistryID", "") or f.get("AIRRegistryID", ""),
                    "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "WA", "p_sic": "4911", "p_act": "Y"})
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


# ---------------------------------------------------------- agency pages ---

def page_lines(html, rx=WATCH, extra=None):
    """Lines of a notice page that name a power or data center word or a GEM plant (the page as plain text, one block per row)."""
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", html or "", flags=re.S)
    t = re.sub(r"</(tr|p|li|h\d|div|section|dt|dd)>|<br\s*/?>", "\n", t, flags=re.I)
    keep = []
    for ln in clean(t).split("\n") if "\n" in clean(t) else re.split(r"\n", re.sub(r"<[^>]+>", " ", t)):
        ln = clean_ws(ln)
        if 25 <= len(ln) <= 600 and (rx.search(ln) or (extra and extra.search(ln))) and ln not in keep:
            keep.append(ln)
    return keep[:60]


# ---------------------------------------------------------------- matching ---

def is_power(f):
    blob = f["name"] + " " + f.get("program_name", "")
    if DC_NAME.search(blob):
        return True
    if NOISE.search(blob):
        return False
    return bool(POWER_NAME.search(blob))


def plant_of(name):
    if re.search(r"pipeline|compressor", name, re.I):  # a gas pipeline station is not the plant that shares its town name
        return ""
    for pid, p in PLANTS.items():
        if re.search(p["rx"], name, re.I):
            return pid
    return ""


def fac_line(f):
    return (f"- Ecology registry: {f['name']}" + (f" (also {f['program_name']})" if f.get("program_name") else "")
            + f", facility site ID {f['fs_id']}, {f['address'] or 'address not shown'}, {f['city']}"
            + (f", {f['county']} County" if f.get("county") else "") + (f", point {f['lat']}, {f['lon']}" if f.get("lat") else "")
            + ("; air programs: " + ", ".join(f"{a['interaction']} {a['program_id']}".strip() for a in f["air"]) if f.get("air") else "")
            + f". Report: {report_url(f['fs_id'])}")


def contract_facility(f):
    return {"key": f"fs-{f['fs_id']}", "name": f["name"], "source": "Ecology Facility/Site registry", "company": "", "county": f.get("county", ""),
            "city": f["city"], "address": f["address"], "srn": f["fs_id"], "codes": [a["interaction"] for a in f.get("air", [])],
            "permits": [{"number": a["program_id"], "type": a["interaction"], "status": ""} for a in f.get("air", []) if a["program_id"]],
            "docs": [{"name": "Ecology facility report", "url": report_url(f["fs_id"]), "date": ""}], "activities": []}


def swcaa_facility(name, perms, opt_id):
    return {"key": f"swcaa-{opt_id}", "name": name, "source": "SWCAA air discharge permit search", "company": "", "county": "", "city": "",
            "address": "", "codes": ["air discharge permit"], "permits": [{"number": p["number"], "type": "SWCAA air discharge permit", "status": p["final"]} for p in perms],
            "docs": [{"name": d["name"], "url": d["url"], "date": ""} for p in perms for d in p["docs"]], "activities": []}


def dc_facility(d):
    return {"key": "ecy-dc-" + lib.slug(d["name"]), "name": ("Data center: " + d["name"]) if not DC_NAME.search(d["name"]) else d["name"],
            "source": "Ecology data center page", "company": "", "county": "", "city": d["city"], "address": "", "codes": ["518210", "data center"],
            "permits": [{"number": n, "type": "Ecology notice of construction approval order", "status": ""} for n in d["permits"]],
            "docs": d["docs"], "activities": []}


def echo_docs(e):
    rid = e.get("registry_id")
    return [{"name": "ECHO detailed facility report", "url": f"https://echo.epa.gov/detailed-facility-report?fid={rid}", "date": ""}] if rid else []


def write_index(path, plant, facs, swcaa, echo, notice_hits):
    L = [f"# Washington air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the Ecology Facility/Site registry, the SWCAA air discharge permit search, the notice pages of the local clean air agencies "
         "and EPA ECHO (cross-check). The permit documents of most agencies are on the agency's own site (see scopes/us-wa/coverage.json); "
         "every address below is citable as it stands.", "", f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"Agency expected: {PLANTS[plant['id']]['agency']}. GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}.", ""]
    if not facs and not swcaa and not echo:
        L += ["No registry facility, SWCAA permit or ECHO row matched this plant by name. That does not mean it has no permit "
              "(a retired or cancelled plant often has none left). Check _unmatched.md by city and owner.", ""]
    for f in facs:
        L.append(fac_line(f))
    for name, perms in swcaa:
        for p in perms:
            L.append(f"- SWCAA permit {p['number']} for {name}, final {p['final'] or 'date not shown'}: "
                     + ", ".join(f"{d['name']} {d['url']}" for d in p["docs"]))
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, IDs {', '.join(e['ids'])}"
                 + "".join(f", {d['name']}: {d['url']}" for d in echo_docs(e)))
    if notice_hits:
        L += ["", "Current notices that name this plant:"] + [f"- {h['agency']}, {h['url']}: {h['line'][:300]}" for h in notice_hits]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(read, plants, out_dir, hv_dir, stamp=None):
    """Match and write everything from one saved read. No network here.

    `read` keys: fs_rows (search rows, each with report fields when read), dc (parse_dc_page output), events, swcaa ([{id, name, permits}]),
    echo, agency ({agency id: [{url, lines}]})."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: {"fs": [], "swcaa": [], "echo": [], "notices": []} for p in plants}
    unmatched_fs, seen = [], set()
    for f in read.get("fs_rows") or []:
        if f["fs_id"] in seen:
            continue
        seen.add(f["fs_id"])
        pid = plant_of(f["name"] + " " + f.get("program_name", ""))
        if pid in by_plant:
            by_plant[pid]["fs"].append(f)
        elif is_power(f):
            unmatched_fs.append(f)
    swcaa_un = []
    for s in read.get("swcaa") or []:
        pid = next((k for k, p in PLANTS.items() if s["id"] in p["swcaa"]), "") or plant_of(s["name"])
        if pid in by_plant:
            by_plant[pid]["swcaa"].append(s)
        else:
            swcaa_un.append(s)
    echo = read.get("echo") or []
    echo_un = []
    for e in echo:
        pid = plant_of(e["name"])
        (by_plant[pid]["echo"].append(e) if pid in by_plant else echo_un.append(e))
    notices = []
    for aid, pages in (read.get("agency") or {}).items():
        for pg in pages:
            for ln in pg.get("lines") or []:
                hit = plant_of(ln)
                rec = {"agency": AGENCY_PAGES.get(aid, (aid,))[0], "url": pg["url"], "line": ln}
                notices.append(rec)
                if hit in by_plant:
                    by_plant[hit]["notices"].append(rec)
    for ev in read.get("events") or []:
        rec = {"agency": "Ecology public comment notices", "url": ev["url"], "line": f"{ev['title']}. {ev['text']}"}
        notices.append(rec)
        hit = plant_of(rec["line"])
        if hit in by_plant:
            by_plant[hit]["notices"].append(rec)

    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "registry_rows": len(seen), "swcaa_plants": len(read.get("swcaa") or []),
             "echo_rows": len(echo), "data_centers": len(read.get("dc") or []), "plants": {}}
    matched_out = []
    for p in plants:
        b = by_plant[p["id"]]
        write_index(out_dir / f"{p['id']}.md", p, b["fs"], [(s["name"], s["permits"]) for s in b["swcaa"]], b["echo"], b["notices"])
        matched_out += [contract_facility(f) for f in b["fs"]] + [swcaa_facility(s["name"], s["permits"], s["id"]) for s in b["swcaa"]]
        index["plants"][p["id"]] = {"name": p["name"], "registry": [f["fs_id"] for f in b["fs"]], "swcaa": [s["id"] for s in b["swcaa"]],
                                    "echo": [e["name"] for e in b["echo"]], "notices": len(b["notices"])}
    L = ["# Washington facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only). Permit documents are on the agency's site.", "",
         "## Data centers Ecology permits (its own data center page)", ""]
    for d in read.get("dc") or []:
        L.append(f"- {d['name']} ({d['city']}): permits {', '.join(d['permits']) or 'none named'}; documents: " + "; ".join(f"{x['name'][:70]} {x['url']}" for x in d["docs"][:8]))
    L += ["", "## Ecology registry sites with a power or data center name", ""]
    for f in sorted(unmatched_fs, key=lambda x: x["name"]):
        L.append(fac_line(f) + (" [data center code 518210]" if DC_NAME.search(f["name"]) else ""))
    L += ["", "## SWCAA permitted plants with a power or data center name (no GEM plant)", ""]
    L += [f"- {s['name']}: permits {', '.join(p['number'] for p in s['permits'])}" for s in swcaa_un] or ["None."]
    L += ["", "## ECHO electric power facilities (cross-check) with no GEM plant", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, IDs {', '.join(e['ids'])}" for e in echo_un] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Washington air permit notices read " + stamp, "",
         "Current notices of Ecology and each local clean air agency, one line per row that names a power or data center word or a GEM plant. "
         "These pages list what is open now; older notices are in each agency's archive or on the Wayback Machine.", ""]
    cur = ""
    for n in notices:
        if n["agency"] != cur:
            cur = n["agency"]
            N += ["", f"## {cur}", ""]
        N.append(f"- {n['line'][:400]} ({n['url']})")
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["fs_id"] for f in unmatched_fs]
    index["notices"] = len(notices)
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [dc_facility(d) for d in read.get("dc") or []] + [contract_facility(f) for f in unmatched_fs]
    unmatched_out += [swcaa_facility(s["name"], s["permits"], s["id"]) for s in swcaa_un]
    unmatched_out += [{"key": f"echo-{e['ids'][0] if e['ids'] else lib.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "",
                       "county": e["county"], "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [],
                       "permits": [], "docs": echo_docs(e), "activities": []} for e in echo_un]
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "Ecology Facility/Site registry, Ecology data center page, SWCAA permit search, local agency notices and EPA ECHO",
                         {"plants": index["plants"], "notices": notices})
    S = [f"# Washington air permit harvest, {stamp}", "",
         f"Registry rows: {len(seen)}. SWCAA plants read: {len(read.get('swcaa') or [])}. ECHO rows: {len(echo)}. Ecology data centers: {len(read.get('dc') or [])}. "
         f"Notice lines: {len(notices)}. Unmatched power-like facilities: {len(unmatched_fs)}.", ""]
    for p in plants:
        b = by_plant[p["id"]]
        S.append(f"- {p['name']} ({p['id']}): {len(b['fs'])} registry facilities, {len(b['swcaa'])} SWCAA plants, {len(b['echo'])} ECHO rows, {len(b['notices'])} notice lines")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


# ------------------------------------------------------------------ reading ---

def read_all(plants, cache, max_dc_reports=60):
    read = {"fs_rows": [], "swcaa": [], "agency": {}}
    seen = set()

    def add(rows):
        for r in rows:
            if r["fs_id"] not in seen:
                seen.add(r["fs_id"])
                read["fs_rows"].append(r)

    # 1. Ecology registry: every plant name, then the data center words and cities (air interactions only for the broad ones)
    words = set()
    for p in plants:
        core = clean_ws(lib.GENERIC.sub(" ", p["name"]))
        words.add(core if len(core) >= 4 else p["name"])
    words |= {"transalta", "centralia steam", "mint farm", "grays harbor energy", "river road", "sumas", "whitehorn", "fredonia", "frederickson", "goldendale"}
    for w in sorted(words):
        add(search_facilities({"FacilitySiteName": w}))
    log(f"registry rows after plant words: {len(read['fs_rows'])}")
    for w in DC_QUERIES:
        add(search_facilities({"FacilitySiteName": w, "Interactions": AIR_INTERACTIONS}))
    for c in DC_CITIES:
        rows = search_facilities({"City": c, "Interactions": AIR_INTERACTIONS})
        add([r for r in rows if DC_NAME.search(r["name"] + " " + r["program_name"]) or POWER_NAME.search(r["name"])])
    log(f"registry rows after data center words and cities: {len(read['fs_rows'])}")
    wanted = [r for r in read["fs_rows"] if plant_of(r["name"] + " " + r["program_name"]) or is_power(r)][:max_dc_reports * 3]
    for r in wanted:
        rp = fetch(report_url(r["fs_id"]))
        if rp:
            r.update(parse_facility_report(rp.text))
    # 2. Ecology data center page and comment notices
    pg = get(DC_PAGE)
    read["dc"] = parse_dc_page(pg.text) if pg.status == "200" else []
    cache.mkdir(parents=True, exist_ok=True)
    if pg.status == "200":
        (cache / "ecology_datacenters.html").write_text(pg.text, encoding="utf-8")
        log_download(cache / "ecology_datacenters.html", DC_PAGE, "harvest_permits: Ecology data center page")
    read["events"] = []
    for q in ("", "data center", "power plant", "generator", "natural gas"):
        r = fetch(EVENTS, params={"fa": 2, "searchtext": q, "top": 1, "et": "", "cat": "", "co": "", "searchmode": "allwords"})
        if r:
            for ev in parse_events(r.text):
                if ev["url"] not in {e["url"] for e in read["events"]}:
                    read["events"].append(ev)
    # 3. SWCAA
    sp = fetch(SWCAA + "permitADPsearch.asp")
    if sp:
        opts = parse_swcaa_options(sp.text)
        want = [o for o in opts if o["id"] in {i for p in PLANTS.values() for i in p["swcaa"]} or plant_of(o["name"])
                or (POWER_NAME.search(o["name"]) and not NOISE.search(o["name"])) or DC_NAME.search(o["name"])]
        log(f"SWCAA: {len(opts)} plants listed, {len(want)} read")
        for o in want:
            try:
                r = requests.post(SWCAA + "permitADPlist.asp", data={"SelType": "PLT", "PlantID": f"{o['id']}~{o['name']}"}, headers=UA, timeout=120)
            except requests.RequestException as e:  # noqa: BLE001
                report_failure(SWCAA + "permitADPlist.asp", "000", type(e).__name__)
                continue
            if r.status_code == 200:
                read["swcaa"].append({"id": o["id"], "name": o["name"], "permits": parse_swcaa_permits(r.text)})
            time.sleep(0.5)
    # 4. agency notice pages
    for aid, (label, urls) in AGENCY_PAGES.items():
        read["agency"][aid] = []
        for u in urls:
            page = get(u)
            if page.status == "200" and page.text:
                read["agency"][aid].append({"url": u, "lines": page_lines(page.text)})
                fn = cache / f"agency_{aid}_{lib.slug(u.split('//')[-1])[-60:]}.html"
                fn.write_text(page.text, encoding="utf-8")
                log_download(fn, u, "harvest_permits: agency notice page")
            else:
                read["agency"][aid].append({"url": u, "lines": [], "error": f"status {page.status}"})
    read["echo"] = read_echo() or []
    return read


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--match-only", action="store_true", help="rebuild the md and json from scopes/us-wa/work/permits_read.json, no network")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = lib.load_plants(STATE)
    if args.plants:
        want = set(args.plants.split(","))
        plants = [p for p in plants if p["id"] in want]
    work = REPO / "scopes" / args.scope / "work"
    work.mkdir(parents=True, exist_ok=True)
    saved = work / "permits_read.json"
    if args.match_only:
        read = json.loads(saved.read_text(encoding="utf-8"))
    else:
        read = read_all(plants, work / "permits")
        saved.write_text(json.dumps(read), encoding="utf-8")
        log_download(saved, FACILITY, "harvest_permits: saved read of every source")
    index = run(read, plants, out_dir, hv_dir)
    log(f"done: {len(index['unmatched'])} unmatched power-like registry facilities, {index['notices']} notice lines")


if __name__ == "__main__":
    main()
