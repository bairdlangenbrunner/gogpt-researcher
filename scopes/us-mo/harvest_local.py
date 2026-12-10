"""
Harvest Missouri city and county meeting records before a research sweep (scope us-mo).

Missouri's Public Service Commission certifies a utility generating plant and the Department of Natural Resources
permits engines, but a data center, a self-generation plant or a smaller gas project first shows in a county commission,
planning commission or city council agenda (Amazon at New Florence in Montgomery County, Project Spade, the Jefferson
County data center page, Airworld in Kansas City, the Google and Meta sites around Kansas City). What was found on
2026-12-10, with no login:

  Legistar web API (Kansas City, Lee's Summit, Jackson County): https://webapi.legistar.com/v1/<client>/events lists every
    meeting with EventAgendaFile and EventMinutesFile (PDF addresses). It answers only with a browser User-Agent (a plain
    curl gets Access Denied, and so does a client name that does not exist, so a wrong guess looks like a block). The
    clients are "kansascity", "lsmo" and "jacksonco" (Jackson County Legislature).
  CivicPlus Agenda Center (Jefferson County, St. Charles County, St. Joseph, Cass County, Cole County, Clay County):
    /AgendaCenter lists the current year of every category with links /AgendaCenter/ViewFile/Agenda/_MMDDYYYY-<id>;
    earlier years load from /AgendaCenter/UpdateCategoryList?year=<y>&catID=<id>&startDate=&endDate=&term=&prevVersionScreen=false.
  Index pages (Greene County Commission briefing and minutes pages, Springfield, Joplin, Columbia, Independence, St. Louis County
    Council, Audrain, Montgomery, Nodaway, Platte, Boone, Jasper and others): the page is fetched through the fetch ladder and
    every link that looks like an agenda, packet or minutes file dated 2024 or later is kept.

Steps:
  1. Read every body's listing since --since and keep the agenda, packet and minutes files.
  2. Download each file (PDF), extract text with pdftotext, search it for every GEM plant, lead and power or data
     center term, keep the matching sentences with the file address.
  3. Write batches/us-mo/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies,
     records with body, date, kind, title, url, named, leads and sentences, by_plant) and list every body no script
     could read (so a person or the sweep searches it by hand for the leads in its county).

Offline: `python scopes/us-mo/harvest_local.py --match-only` rebuilds the json and md from the saved json and the
saved texts under scopes/us-mo/work/local/, with no network.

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
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, clean, clean_ws, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-mo"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# reader, label, base, options. Category ids of the Agenda Centers were read from each page on 2026-12-10; None reads every category
# whose name matches AC_BODY_RX.
AGENDA_CENTERS = {
    "jefferson": ("Jefferson County council and planning and zoning commission (Big Hollow Energy Center at Festus, the county data center page)",
                  "https://www.jeffcomo.gov", None),
    "stcharles": ("St. Charles County council and planning and zoning commission (West Alton Energy Center, Sioux)", "https://www.sccmo.org", None),
    "stjoseph": ("City of St. Joseph council and planning commission (Lake Road, Buchanan County data center leads)", "https://www.stjosephmo.gov", None),
    "cass": ("Cass County commission and planning board (Dogwood, South Harper, Ralph Green, Peculiar data center leads)", "https://www.casscounty.com", None),
    "cole": ("Cole County commission (Fairgrounds, Moreau, Jefferson City)", "https://www.colecounty.org", None),
}
AC_BODY_RX = re.compile(r"commission|county council|city council|planning (and|&) zoning|planning board|port authority|zoning|board of adjustment", re.I)
LEGISTAR = {
    "kansascity": ("Kansas City City Council and City Plan Commission (Northeast, Hawthorn, Kansas City data centers, Airworld)", "kansascity"),
    "lsmo": ("Lee's Summit City Council and planning commission (Cerner and other data centers)", "lsmo"),
    "jacksonco": ("Jackson County Legislature (Greenwood, Blue Valley, Independence, Lee's Summit)", "jacksonco"),
}
LEGISTAR_BODY_RX = re.compile(r"council|commission|legislature|planning|zoning|board of adjustment|city plan", re.I)
LEGISTAR_SKIP_RX = re.compile(r"police|ethics|human rights|library|historic|arts|parks|animal|tourism", re.I)
PRIMEGOV = {}
CIVICCLERK = {
    "springfield": ("City of Springfield City Council, Planning and Zoning Commission and boards on CivicClerk (City Utilities plants, James River, Twitty, McCartney)",
                    "https://springfieldmo.api.civicclerk.com"),
}
CC_BODY_RX = re.compile(r"council|commission|planning|zoning|board of adjustment|utilities", re.I)
INDEX_PAGES = {
    "greene-briefing": ("Greene County Commission briefing agendas (James River, Twitty, McCartney at Strafford)", "https://greenecountymo.gov/commission/briefing.php"),
    "greene-minutes": ("Greene County Commission minutes", "https://greenecountymo.gov/commission/minutes.php"),
    "joplin": ("City of Joplin council agendas (State Line, Empire energy center)", "https://www.joplinmo.org/AgendaCenter"),
    "clay": ("Clay County Commission agendas and minutes (Google and other Northland data center leads)", "https://www.claycountymo.gov/129/Agendas-Minutes"),
    "stlouis-county": ("St. Louis County Council (Castle Bluff, Meramec site at Oakville)", "https://stlouiscountymo.gov/st-louis-county-government/county-council/"),
    "audrain": ("Audrain County Commission (Audrain generating station, Mexico, Vandalia)", "https://www.audraincounty.org/county-commission"),
    "nodaway": ("Nodaway County (White Cloud, Mullin Creek, Nodaway power station at Barnard and Conception Junction)", "https://www.nodawaycounty.org/"),
    "dunklin": ("Dunklin County Commission (St. Francis generating station at Kennett)", "https://dunklincounty.gov/commission/"),
    "nodaway2": ("Nodaway County, second host", "https://nodawaycountymo.com/"),
    "platte": ("Platte County (Airworld data center and Northland sites)", "https://www.plattecountymo.gov/"),
    "boone": ("Boone County Commission and the City of Columbia (Columbia Energy Center, Hawthorn)", "https://www.showmeboone.com/commission/"),
    "independence": ("City of Independence (Blue Valley, Independence Power and Light)", "https://www.indepmo.org/"),
    "montgomery": ("Montgomery County (Amazon New Florence data center)", "https://montgomerycountymo.org/"),
    "jasper": ("Jasper County (State Line, Empire energy center)", "https://jaspercountymo.gov/"),
    "buchanan": ("Buchanan County (Buchanan Bluffs near Frazier)", "https://www.co.buchanan.mo.us/"),
    "peculiar": ("City of Peculiar (data center proposals)", "https://www.cityofpeculiar.com/"),
    "festus": ("City of Festus (Big Hollow)", "https://www.cityoffestus.org/"),
}
# Bodies no script could list on 2026-12-10, with what was tried. The sweep name-searches them by hand for the leads in their county only.
NOT_SCRIPTED = {
    "Clinton County (Turney Energy Center), Stoddard County (Essex), Pike County (Peno Creek), Johnson County (Holden), Randolph County (Moberly, Thomas Hill)":
        "clintoncountymo.com, clintoncountymo.gov and similar spellings gave no connection from this network on 2026-12-10 through the fetch ladder and no Wayback or archive.today copy exists; a web search found no official Clinton County site (the county newspaper posts commission minutes on Issuu). A person asks each county clerk for the commission agendas and minutes that name the plant, and for Clinton County any Turney Energy Center permit hearing records.",
    "City of St. Louis Board of Aldermen and the City of Kansas City, Kansas side (Kansas side is scope us-ks)":
        "the St. Louis Board of Aldermen posts bills on a site the fetch ladder reads as a page, not a list; the sweep name-searches it for data center and power bills",
}
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Ameren|Evergy|Liberty|Associated Electric|AECI|City Utilities|hyperscale|crypto|bitcoin|"
                         r"backup generator|on-?site generation|energy center|large load|self-generation|behind[- ]the[- ]meter|peaker", re.I)
LEAD_TERMS = re.compile(r"Castle Bluff|Big Hollow|White Cloud|Mullin Creek|Turney|Blue Valley|McCartney|West Alton|Buchanan Bluffs|Project Spade|"
                        r"Airworld|Blitz|Amazon Data|Amazon Web Services|\bAWS\b|Diode Ventures|Google (data|LLC|Cloud)|Meta Platforms|Facebook|Microsoft (data|Corp)|"
                        r"QTS|Cerner|Oracle|Vantage Data|Aligned Data|Stack Infrastructure|TierPoint|NorthPoint|Panda|Sioux (Energy|plant|power)|Meramec|"
                        r"Labadie|Rush Island|Thomas Hill|Marshall Energy|Hannibal Energy|MJMEUC|MPUA|Fulton peaking|Sikeston|Chillicothe|Higginsville|"
                        r"fuel cell|Bloom Energy", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|files\.php|\.pdf|View\.ashx|/document/|AgendaViewer", re.I)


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
        if not re.search(r"\.pdf|ViewFile|DocumentCenter|Download|View\.ashx\?M=[AM]|agenda|minutes|files\.php\?id=", url, re.I):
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
        if date < since or not body_rx.search(body) or LEGISTAR_SKIP_RX.search(body) or str(e.get("EventAgendaStatusName", "")).lower() == "cancelled":
            continue
        files = [f for f in (e.get("EventAgendaFile"), e.get("EventMinutesFile")) if f]
        if files:
            out.append({"date": date, "title": f"{body.strip()} {date}", "body": body.strip(), "files": files, "page": e.get("EventInSiteURL") or ""})
    return out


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


def parse_civicclerk(events, base, since):
    """Meetings of a CivicClerk /v1/Events reply: the agenda, agenda packet and minutes of each as GetMeetingFileStream addresses
    (cancelled meetings and bodies that are not a council, commission or planning body are dropped)."""
    out = []
    for e in events or []:
        date = (e.get("startDateTime") or "")[:10]
        body = e.get("categoryName") or ""
        if date < since or not CC_BODY_RX.search(body) or re.search(r"cancel", e.get("eventName", ""), re.I):
            continue
        files = [f"{base}/v1/Meetings/GetMeetingFileStream(fileId={f['fileId']},plainText=false)" for f in e.get("publishedFiles") or []
                 if re.fullmatch(r"Agenda|Agenda Packet|Minutes", f.get("type", ""), re.I) and f.get("fileId")]
        if files:
            out.append({"date": date, "title": f"{e.get('eventName', 'Meeting')} {date}", "body": body, "files": files,
                        "page": base.replace("api.civicclerk.com", "portal.civicclerk.com")})
    return out


def read_civicclerk(key, since, max_files):
    """Every event since `since` (the API pages through @odata.nextLink, fewer rows than $top per page), kept by parse_civicclerk."""
    label, base = CIVICCLERK[key]
    out, pages = [], 0
    url = (f"{base}/v1/Events?$filter=startDateTime gt {since}T00:00:00Z and startDateTime lt {time.strftime('%Y-%m-%d')}T23:59:59Z"
           f"&$orderby=startDateTime desc&$top=100")
    while url and pages < 60:
        r = requests.get(url, headers=UA, timeout=180)
        if r.status_code != 200:
            report_failure(url, r.status_code, "CivicClerk API call failed")
            return (out or None), f"{label}: CivicClerk API answered {r.status_code}"
        j = r.json()
        out += parse_civicclerk(j.get("value") or [], base, since)
        url = j.get("@odata.nextLink")
        pages += 1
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
            if r["State/Province"] != "Missouri" or r["Country/Area"] != "United States" or r["GEM location ID"] in seen:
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

    L = [f"# Missouri local records, {stamp}", "",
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
