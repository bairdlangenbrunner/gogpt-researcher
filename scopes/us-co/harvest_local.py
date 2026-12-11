"""
Harvest Colorado city and county meeting records before a research sweep (scope us-co).

The Public Utilities Commission approves the utility plans and the Air Pollution Control Division permits the engines, but a
generating plant, a data center campus with on-site generation or a gas peaker first shows in a county commission, planning
commission or city council agenda (the Fort Lupton and Fort St. Vrain sites in Weld County, Rawhide in Larimer County, the QTS
Aurora campus in Arapahoe County, Williams Creek in El Paso County, Front Range data center campuses in Adams and Weld counties).
What was found on 2026-12-10, with no login:

  Legistar web API (Adams County, Arapahoe County, Denver, Pueblo County, Colorado Springs, Douglas County, Mesa County):
    https://webapi.legistar.com/v1/<client>/events lists every meeting with EventAgendaFile and EventMinutesFile (PDF addresses).
    The clients are adcogov, arapahoe, denver, pueblocounty, coloradosprings, douglascounty and mesa. weld, larimer, elpasoco, jeffco,
    bouldercounty, aurora and fortcollins are not Legistar tenants (the API answered Not Found for each guess).
  PrimeGov (Longmont): https://longmont.primegov.com/api/v2/PublicPortal/ListArchivedMeetings?year=<y> lists meetings with a
    documentList; the PDF is /Public/CompiledDocument?meetingTemplateId=<templateId>&compileOutputType=1.
  Index pages (Weld, Larimer, El Paso, Boulder, Jefferson and Morgan counties, Aurora, Fort Collins, Loveland, Fountain, Brighton,
    Commerce City): the page is fetched through the fetch ladder and every link that looks like an agenda, packet or minutes file
    dated 2024 or later is kept. Weld County, Larimer County, Commerce City and Loveland answered Access Denied or a bot challenge
    to plain requests and are read through the ladder (browser fingerprint, then Chrome).

Steps:
  1. Read every body's listing since --since and keep the agenda, packet and minutes files.
  2. Download each file (PDF), extract text with pdftotext, search it for every GEM plant, lead and power or data center term, keep
     the matching sentences with the file address.
  3. Write batches/us-co/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with
     body, date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read (so a person or
     the sweep searches it by hand for the leads in its county).

Offline: `python scopes/us-co/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-co/work/local/, with no network.

Per body the harvester reads at most --max-files meetings (newest first, default 40); a full run is well under an hour.

Nothing here is cited; the file addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean, clean_ws, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-co"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# reader, label, base, options. Category names of the Agenda Centers were read from each page on 2026-12-09; None reads every category
# whose name matches AC_BODY_RX.
AGENDA_CENTERS = {
    "brighton": ("City of Brighton council, planning commission and board of adjustment (Adams and Weld county data center sites)", "https://www.brightonco.gov", None),
    "routt": ("Routt County commissioners (Hayden)", "https://www.co.routt.co.us", None),
}
AC_BODY_RX = re.compile(r"commissioners|county commission|planning commission|city council|zoning|board of adjustment", re.I)
LEGISTAR = {
    "arapahoe": ("Arapahoe County Board of County Commissioners and Planning Commission (Canyon Peak, QTS Aurora, Bennett)", "arapahoe"),
    "denver": ("Denver City Council and committees (Arapahoe Station, Cherokee, data centers)", "denver"),
    "coloradosprings": ("Colorado Springs City Council and Planning Commission (Martin Drake, Ray Nixon, Front Range, Williams Creek)", "coloradosprings"),
    "douglascounty": ("Douglas County Board of County Commissioners and Planning Commission (Xcel and data center projects)", "douglascounty"),
    "mesa": ("Mesa County Board of County Commissioners and Planning Commission", "mesa"),
}
LEGISTAR_BODY_RX = re.compile(r"commissioners|planning commission|zoning|board of adjustment|city council|council", re.I)
# CivicClerk tenants: the portal is a script app, but its own data call is open JSON (https://<tenant>.api.civicclerk.com/v1/Events).
CIVICCLERK = {
    "pueblo-city": ("City of Pueblo council and commissions (Comanche, Pueblo Airport, Black Hills Colorado Electric)", "puebloco"),
    "fort-collins-council": ("City of Fort Collins council and boards (Fort Collins Utilities, Platte River)", "fortcollinsco"),
}
PRIMEGOV = {
    "longmont": ("Longmont city council and planning commission (Longmont Power and Communications)", "https://longmont.primegov.com"),
}
INDEX_PAGES = {
    "weld-bocc": ("Weld County commissioners meetings (Fort Lupton, Fort St. Vrain, Rocky Mountain Energy Center, JM Shafer, Spindle Hill, Front Range data centers)",
                  "https://www.weld.gov/Government/Departments/Commissioners/Commissioner-Public-Meetings"),
    "weld-planning": ("Weld County planning and development services (use by special review and 1041 permits)",
                      "https://www.weld.gov/Government/Departments/Planning-and-Development-Services"),
    "adams-bocc": ("Adams County commissioners (Blue Spruce, Cherokee, Frank Knutson, Front Range data center sites; its Legistar site stops in 2022)",
                   "https://www.adcogov.org/board-of-county-commissioners"),
    "larimer-bocc": ("Larimer County commissioners (Rawhide, Wellington)", "https://www.larimer.gov/bocc"),
    "elpaso-bocc": ("El Paso County commissioners agendas (Williams Creek, Front Range, Fountain)", "https://www.agendasuite.org/iip/elpaso"),
    "morgan": ("Morgan County commissioners agendas and minutes 2026 (Pawnee, Brush, Manchief, Mountain Peak)",
               "https://morgancounty.colorado.gov/elected-officials/commissioners/2026-agendas-and-minutes"),
    "morgan-2025": ("Morgan County commissioners agendas and minutes 2025", "https://morgancounty.colorado.gov/2025-agendas-and-minutes"),
    "morgan-planning": ("Morgan County planning commission agendas and minutes", "https://morgancounty.colorado.gov/planning-commission-agendas-and-minutes"),
    "jeffco": ("Jefferson County meetings and agendas (Plains End)", "https://www.jeffco.us/129/Meetings-Agendas"),
    "boulder-county": ("Boulder County public meetings (Valmont)", "https://pub-bouldercounty.escribemeetings.com"),
    "aurora": ("City of Aurora council meetings (QTS Aurora, Aurora data centers)", "https://www.auroragov.org/city_hall/mayor___city_council/council_meetings"),
    "fort-collins": ("City of Fort Collins agendas (Fort Collins Utilities, Platte River)", "https://www.fortcollins.gov/Government/Records-and-Documents/Agendas"),
    "commerce-city": ("Commerce City council meetings (Adams County data center and Xcel sites)", "https://www.c3gov.com/Government/City-Council/Meetings"),
}
# Bodies no script could list on 2026-12-10, with what was tried. The sweep name-searches them by hand for the leads in their county only.
NOT_SCRIPTED = {
    "Fort Lupton, Keenesburg, Platteville, Brush, Limon, Wellington, Estes Park, Loveland and the small town boards":
        "no listable agenda archive was found for these; cityofbrush.com, fortlupton.org, cityofkeenesburg.com and loveland.gov did not connect on any route on 2026-12-10; "
        "the sweep name-searches them for the leads in their county only",
    "Pueblo County commissioners (their Legistar site stops in 2022)":
        "no current agenda site found by script on 2026-12-10; the sweep name-searches the county for Comanche, Pueblo Airport and Black Hills projects",
    "Moffat, Lincoln, Kit Carson, La Plata, Alamosa, Garfield and Montrose county boards":
        "moffatcounty.net did not connect on 2026-12-10; the other county sites were not probed; the sweep name-searches them for Craig, Burlington, Limon, Coyote Clean, Alamosa and Rifle",
}
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Xcel Energy|Public Service Company|Tri-State|Platte River|Black Hills|hyperscale|crypto|bitcoin|blockchain|"
                         r"backup generator|on-?site generation|energy center|large load|self-generation|behind[- ]the[- ]meter|peaker|special use|use by special review|\bUSR\b|1041", re.I)
LEAD_TERMS = re.compile(r"Fort Lupton|Fort St\.? Vrain|Rocky Mountain Energy Center|Shafer|Spindle Hill|Rawhide|Williams Creek|Front Range|Pawnee|Comanche|Craig Station|"
                        r"Hayden|Nucla|Canyon Peak|Mountain Peak|Cherokee|Valmont|Arapahoe Station|Blue Spruce|Knutson|Plains End|Burlington|Coyote Clean|8 Rivers|Moffat|"
                        r"QTS|Aurora Denver|Alamosa|Pueblo Airport|Black Hills Colorado|Tri-State|Platte River|Xcel|Public Service Company|Colorado Springs Utilities|"
                        r"Just Transition|Switch|Vantage|Aligned|CyrusOne|Cyrus One|Stack Infrastructure|Prime Data|Crusoe|Digital Realty|Amazon Web Services|Google|Microsoft|"
                        r"Tract|Meta Platforms|Project [A-Z][a-z]+ data|Tallgrass|Lucid Energy|Denver data|Bennett|Keenesburg|Hudson|Strasburg", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf|View\.ashx|/document/|AgendaViewer", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# --------------------------------------------------------------- parsers ---

def parse_agenda_center(html, base, since, body=""):
    """Rows of a CivicPlus Agenda Center page: date, label and the PDF, packet and minutes addresses of each meeting."""
    out = []
    for m in re.finditer(r'<tr[^>]*class="catAgendaRow"[^>]*>(.*?)</tr>', html, re.S):
        row = m.group(1)
        link = re.search(r'href="(/AgendaCenter/ViewFile/Agenda/_(\d{2})(\d{2})(\d{4})-(\d+))"[^>]*>(.*?)</a>', row, re.S)
        if not link:
            continue
        href, mm, dd, yy, _id, label = link.groups()
        date = f"{yy}-{mm}-{dd}"
        if date < since:
            continue
        files = [urljoin(base, href)]
        mins = re.search(r'href="(/AgendaCenter/ViewFile/Minutes/[^"]+)"', row)
        if mins:
            files.append(urljoin(base, mins.group(1)))
        out.append({"date": date, "title": clean_ws(clean(label))[:200], "body": body, "files": files, "page": urljoin(base, "/AgendaCenter")})
    return out


def parse_agenda_center_cats(html):
    """{category id: name} of an Agenda Center page (each category is an h2 followed by its category-panel-<id>)."""
    cats = {}
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.S):
        near = re.search(r'category-panel-(\d+)', html[m.end(): m.end() + 8000])
        name = clean_ws(clean(m.group(1)))
        if near and name and name not in ("Tools", "Loading") and not name.startswith("Search Agendas"):
            cats.setdefault(int(near.group(1)), name)
    return cats


def parse_links(html, base, min_year=2024):
    """File links on an index page that look like a meeting record dated min_year or later."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', html, re.S | re.I):
        text = clean_ws(clean(label))
        url = urljoin(base, href.replace("&amp;", "&"))
        blob = text + " " + url
        if not url.startswith("http") or not FILE_LINK.search(blob) or url in seen:
            continue
        years = [int(y) for y in re.findall(r"(20[12]\d)", blob)]
        if years and max(years) < min_year:
            continue
        if not re.search(r"\.pdf|ViewFile|DocumentCenter|Download|View\.ashx\?M=[AM]|agenda|minutes", url, re.I):
            continue
        seen.add(url)
        out.append({"label": text[:140], "url": url})
    return out


def search_text(text, plant_terms):
    hits = []
    for s in sentences(text):
        if len(s) < 25 or len(s) > 500:
            continue
        lead, power = LEAD_TERMS.search(s), POWER_TERMS.search(s)
        plant = next((t for t in plant_terms if t.lower() in s.lower()), "")
        if lead or plant or (power and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant|blockchain|crypto", s, re.I)):
            hits.append({"term": (lead.group(0) if lead else plant or power.group(0)), "sentence": s})
    return hits[:12]


# ----------------------------------------------------------------- reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def docx_text(data):
    """Plain text of a .docx file's bytes (word/document.xml, paragraphs on their own lines)."""
    import io
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
    except (zipfile.BadZipFile, KeyError):
        return ""
    return clean(re.sub(r"</w:p>", ". ", xml))


def read_file(url, folder):
    """Download one file into the cache, return (text, state). A .docx (Pennington County posts its agendas that way) is read as text."""
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    if re.search(r"\.docx", url, re.I) and not path.with_suffix(".txt").exists():
        for i in range(3):
            try:
                r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=180)
                if r.status_code == 200 and r.content[:2] == b"PK":
                    text = docx_text(r.content)
                    t = path.with_suffix(".txt")
                    t.write_text(text, encoding="utf-8")
                    log_download(t, url, "harvest_local: text of a Word agenda")
                    return text, "read" if text.strip() else "saved, no text"
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
    if not path.exists() and path.with_suffix(".txt").exists():
        return path.with_suffix(".txt").read_text(encoding="utf-8"), "read"
    if not path.exists():
        ok = False
        for i in range(3):
            try:
                r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=180)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, url, "harvest_local: meeting record PDF")
                    ok = True
                    break
                if r.status_code == 200:
                    break   # an HTML page, not a PDF: the fetch ladder below reads it
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            page = get(url, timeout=300)
            if page.status == "200" and page.text.strip():
                t = path.with_suffix(".txt")
                t.write_text(clean(page.text) if "<html" in page.text[:500].lower() else page.text, encoding="utf-8")
                log_download(t, url, "harvest_local: record read through the fetch ladder")
                return t.read_text(encoding="utf-8"), "read through the fetch ladder"
            return "", "not read after three tries and the fetch ladder"
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_local: text of the saved PDF")
    return text, "read" if text.strip() else "saved, no text layer"


def read_agenda_center(key, since, max_files):
    label, base, cats = AGENDA_CENTERS[key]
    page = get(base + "/AgendaCenter", timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: Agenda Center not read (status {page.status})"
    cats = cats or {k: v for k, v in parse_agenda_center_cats(page.text).items() if AC_BODY_RX.search(v)}
    rows = []
    for cid, name in cats.items():
        for year in range(int(since[:4]), time.localtime().tm_year + 1):
            url = f"{base}/AgendaCenter/UpdateCategoryList?year={year}&catID={cid}&startDate=&endDate=&term=&prevVersionScreen=false"
            r = get(url, timeout=180)
            if r.status == "200" and r.text:
                rows += parse_agenda_center(r.text, base, since, name)
    seen, out = set(), []
    for r in sorted(rows, key=lambda x: x["date"], reverse=True):
        if r["files"][0] not in seen:
            seen.add(r["files"][0])
            out.append(r)
    return out[:max_files * max(1, len(cats))], ""


def parse_legistar_events(events, since, body_rx=LEGISTAR_BODY_RX):
    """Meetings of a Legistar events reply: date, body, agenda and minutes PDF addresses (cancelled meetings and bodies that are not a
    commission, council or planning body are dropped)."""
    out = []
    for e in events or []:
        date = (e.get("EventDate") or "")[:10]
        body = e.get("EventBodyName") or ""
        if date < since or not body_rx.search(body) or str(e.get("EventAgendaStatusName", "")).lower() == "cancelled":
            continue
        files = [f for f in (e.get("EventAgendaFile"), e.get("EventMinutesFile")) if f]
        if files:
            out.append({"date": date, "title": f"{body.strip()} {date}", "body": body.strip(), "files": files, "page": e.get("EventInSiteURL") or ""})
    return out


def civicclerk_url(tenant, skip, since, until):
    flt = quote(f"startDateTime ge {since}T00:00:00Z and startDateTime le {until}T23:59:59Z", safe="")
    return f"https://{tenant}.api.civicclerk.com/v1/Events?$filter={flt}&$orderby={quote('startDateTime desc')}&$top=15&$skip={skip}"


def parse_civicclerk(data, tenant):
    """Meetings in the shape the other readers use ({date, title, body, files}) from one Events response; events with no published file are dropped."""
    out = []
    for e in (data or {}).get("value") or []:
        files = [f"https://{tenant}.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId={f['fileId']},plainText=false)"
                 for f in e.get("publishedFiles") or [] if f.get("fileId")]
        if files:
            body = clean_ws(e.get("categoryName") or "")
            out.append({"date": (e.get("startDateTime") or "")[:10], "title": f"{clean_ws(e.get('eventName') or '')} ({body})".strip(), "body": body, "files": files,
                        "page": f"https://{tenant}.portal.civicclerk.com/"})
    return out


def read_civicclerk(key, since, max_files):
    label, tenant = CIVICCLERK[key]
    rows, skip = [], 0
    until = time.strftime("%Y-%m-%d")
    while len(rows) < max_files * 4:
        url = civicclerk_url(tenant, skip, since, until)
        try:
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code != 200:
                report_failure(url, r.status_code, "CivicClerk events call failed")
                return (rows or None), f"{label}: CivicClerk answered {r.status_code}"
            data = r.json()
        except (requests.RequestException, ValueError) as e:
            report_failure(url, "000", f"CivicClerk events call failed: {type(e).__name__}")
            return (rows or None), f"{label}: CivicClerk call failed"
        rows += parse_civicclerk(data, tenant)
        if len((data or {}).get("value") or []) < 15:
            break
        skip += 15
        time.sleep(0.2)
    return rows, ""


def read_legistar(key, since, max_files):
    label, client = LEGISTAR[key]
    out, skip = [], 0
    while True:
        url = (f"https://webapi.legistar.com/v1/{client}/events?$filter=EventDate ge datetime'{since}'&$orderby=EventDate desc&$top=1000&$skip={skip}")
        r = requests.get(url, headers=UA, timeout=180)
        if r.status_code != 200:
            report_failure(url, r.status_code, "Legistar API call failed")
            return (out or None), f"{label}: Legistar API answered {r.status_code}"
        batch = r.json()
        out += parse_legistar_events(batch, since)
        if len(batch) < 1000:
            break
        skip += 1000
    return out[:max_files * 3], ""


def parse_primegov(meetings, base, since):
    """Meetings of a PrimeGov ListArchivedMeetings reply: the agenda and minutes of each as /Public/CompiledDocument addresses."""
    out = []
    for m in meetings or []:
        date = (m.get("dateTime") or "")[:10]
        if date < since:
            continue
        files = [f"{base}/Public/CompiledDocument?meetingTemplateId={d['templateId']}&compileOutputType={d.get('compileOutputType', 1)}"
                 for d in m.get("documentList") or [] if re.fullmatch(r"(HTML )?(Agenda|Minutes)", d.get("templateName", ""), re.I) and d.get("compileOutputType") == 1]
        if files:
            out.append({"date": date, "title": f"{m.get('title') or 'Meeting'} {date}", "body": m.get("title") or "Meeting", "files": files, "page": base + "/public/portal"})
    return out


def read_primegov(key, since, max_files):
    label, base = PRIMEGOV[key]
    out = []
    for year in range(time.localtime().tm_year, int(since[:4]) - 1, -1):
        url = f"{base}/api/v2/PublicPortal/ListArchivedMeetings?year={year}"
        r = requests.get(url, headers=UA, timeout=180)
        if r.status_code != 200:
            report_failure(url, r.status_code, "PrimeGov API call failed")
            return (out or None), f"{label}: PrimeGov API answered {r.status_code} for {year}"
        out += parse_primegov(r.json(), base, since)
    return sorted(out, key=lambda x: x["date"], reverse=True)[:max_files * 2], ""


# ------------------------------------------------- records and matching ---

def plant_patterns():
    """{plant_id: [regex]} for the scope's named GEM plants (the docket harvester's list; plan placeholders have none)."""
    return dict(load_scope_module(SCOPE, "harvest_psc").PLANT_PATTERNS)


def load_plants():
    plants, seen = [], set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Colorado" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "county": r.get("Local area (taluk, county)") or ""})
    return plants


def plant_terms():
    return sorted({p["name"] for p in load_plants() if "IRP" not in p["name"] and len(p["name"]) > 4})


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "ordinance", "resolution", "staff report"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, county_plants=()):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for m in LEAD_TERMS.finditer(s):
            leads.add(m.group(0).title() if m.group(0).isupper() else m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant|blockchain|crypto", s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [],
            "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats))
    return r


def cached_text(cache, url):
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats):
    """The saved local_records.json (bodies list, records) with each record's findings rescanned from the saved text."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    for r in records:
        text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
        r.update(findings(text, pats))
    return bodies, [r for r in records if r["sentences"]]


def write_outputs(hv, bodies, records, plants, since, failed, stamp):
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_read": failed, "not_scripted": NOT_SCRIPTED,
            "not_posted": [{"name": k, "why": v} for k, v in NOT_SCRIPTED.items()]}
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        L += [f"  - \"{x[:300]}\"" for x in r["sentences"][:5]]
        return L

    L = [f"# Colorado local records, {stamp}", "",
         f"Records filed since {since}. Every file address below is citable as it stands. A record is a lead: open it and cite it there.",
         "", "## Bodies read", ""]
    L += [f"- {b['name']}: {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for pid, idx in by_plant.items():
        if idx:
            L += [f"### {names.get(pid, pid)} ({pid})", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions", ""]
    for r in records:
        if not r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Not read by a script", ""] + [f"- {x}" for x in failed] + [f"- {k}: {v}" for k, v in NOT_SCRIPTED.items()]
    (hv / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant


def scan_meetings(key, label, meetings, cache, terms, pats, max_files):
    """Read each meeting's files and return (body entry, records)."""
    records, read = [], 0
    for mt in meetings[:max_files]:
        for u in mt["files"][:2]:
            text, state = read_file(u, cache)
            read += 1 if text.strip() else 0
            if text.strip():
                records.append(make_record(key, mt["date"], mt["title"] or mt["body"], u, text, state, pats))
    body = {"id": key, "name": label, "county": "", "reader": "meetings", "index": "", "listed": len(meetings), "read": read,
            "state": f"{len(meetings)} meetings listed since the start date, {read} files read"}
    return body, [r for r in records if r["sentences"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--max-files", type=int, default=40, help="meetings (or index files) read per body")
    ap.add_argument("--only", help="comma-separated body keys")
    ap.add_argument("--match-only", action="store_true", help="rebuild local_records.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = scope_work(args.scope) / "local"
    cache.mkdir(parents=True, exist_ok=True)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    plants, pats, terms = load_plants(), plant_patterns(), plant_terms()
    if args.match_only:
        saved = json.loads((hv / "local_records.json").read_text(encoding="utf-8"))
        bodies, records = from_saved(saved, cache, pats)
        by_plant = write_outputs(hv, bodies, records, plants, saved.get("since", args.since), saved.get("not_read") or [], time.strftime("%Y-%m-%d"))
        log(f"{len(records)} records, {sum(1 for v in by_plant.values() if v)} plants named")
        return
    bodies, records, failed = [], [], []

    for key, (label, base, _c) in AGENDA_CENTERS.items():
        if only and key not in only:
            continue
        meetings, err = read_agenda_center(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key, (label, _x) in LEGISTAR.items():
        if only and key not in only:
            continue
        meetings, err = read_legistar(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key, (label, _x) in CIVICCLERK.items():
        if only and key not in only:
            continue
        meetings, err = read_civicclerk(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key, (label, _x) in PRIMEGOV.items():
        if only and key not in only:
            continue
        meetings, err = read_primegov(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key, (label, url) in INDEX_PAGES.items():
        if only and key not in only:
            continue
        page = get(url, timeout=180)
        if page.status != "200" or not page.text:
            failed.append(f"{label}: index page {url} not read (status {page.status})")
            continue
        links = parse_links(page.text, url)
        log(f"{key}: {len(links)} file links")
        meetings = [{"date": "", "title": ln["label"], "body": label, "files": [ln["url"]]} for ln in links]
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files)
        b["index"] = url
        bodies.append(b)
        records += rs
    bodies_ids = {b["id"] for b in bodies}
    log(f"bodies read: {sorted(bodies_ids)}")
    write_outputs(hv, bodies, records, plants, args.since, failed, time.strftime("%Y-%m-%d"))
    log("done")


if __name__ == "__main__":
    main()
