"""
Harvest Indiana county and city planning, zoning and commissioners records before a sweep.

Indiana data center and power sites are approved by the county commissioners, council, plan commission
and board of zoning appeals, or by the town or city where they sit, and those records (agendas, packets,
staff reports, minutes, rezonings, tax abatement or economic revitalization area resolutions, development
agreements) name backup generator fleets and turbines long before an air permit exists. This reads every
posted record since --since (default 2024-01-01) for the bodies listed below and keeps the sentences that
name a plant, a lead or a power or data center project. Nothing needs a sign-in. Routes (probed 2026-12-10):

  agendacenter CivicPlus AgendaCenter sites (Porter, Hamilton, Lawrence and Henry counties):
               /AgendaCenter/Search/?CIDs=all with a date range; files at /AgendaCenter/ViewFile/Agenda|Minutes/_MMDDYYYY-ID.
  wpmedia      WordPress sites (La Porte and Boone counties): the open media API /wp-json/wp/v2/media, PDFs uploaded
               since --since whose titles are agendas, minutes, orders or packets (Word agendas on Boone are not read).
  legistar, civicclerk, pages  readers kept from the Kentucky harvester for bodies added later.

Scanned minutes are read by OCR (pdftoppm then tesseract, through fetch.py). Documents are saved under
scopes/us-in/work/local/<body>/ (not committed). Bodies the harvester does not read are listed in NOT_POSTED and
become the coverage list's human wall. Nothing here stages a record.

Output, in batches/us-in/harvest/: local_records.json and local_records.md.

Usage (from the repo root):
    python scopes/us-in/harvest_local.py                          # every body since 2024
    python scopes/us-in/harvest_local.py --bodies porter-county --since 2026-01-01
    python scopes/us-in/harvest_local.py --list-only              # list documents, read nothing
    python scopes/us-in/harvest_local.py --no-ocr
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import REPO, clean_ws, get, log_download, report_failure, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_permits = load_scope_module("us-in", "harvest_permits")
_psc = load_scope_module("us-in", "harvest_psc")
load_plants = _permits.load_plants

OUT = REPO / "batches" / "us-in" / "harvest"
LEGISTAR = "https://webapi.legistar.com/v1/{client}"

BODIES = [
    {"id": "porter-county", "name": "Porter County commissioners, council, plan commission and board of zoning appeals",
     "county": "Porter", "reader": "agendacenter", "site": "https://www.portercountyin.gov"},
    {"id": "hamilton-county", "name": "Hamilton County commissioners, council and plan commission", "county": "Hamilton",
     "reader": "agendacenter", "site": "https://www.hamiltoncounty.in.gov"},
    {"id": "lawrence-county", "name": "Lawrence County commissioners and council", "county": "Lawrence",
     "reader": "agendacenter", "site": "https://www.lawrencecounty.in.gov"},
    {"id": "henry-county", "name": "Henry County commissioners and council", "county": "Henry",
     "reader": "agendacenter", "site": "https://www.henrycounty.in.gov"},
    {"id": "la-porte-county", "name": "La Porte County commissioners and plan commission (agendas posted as WordPress uploads)",
     "county": "La Porte", "reader": "wpmedia", "site": "https://laporteco.in.gov"},
    {"id": "boone-county", "name": "Boone County commissioners, council and area plan commission (agendas and minutes posted as WordPress uploads)",
     "county": "Boone", "reader": "wpmedia", "site": "https://boonecounty.in.gov"},
    {"id": "michigan-city", "name": "City of Michigan City", "county": "La Porte", "reader": "pages", "pages": ["https://michigancityin.gov/government/boards-commissions/city-council/", "https://michigancityin.gov/government/boards-commissions/planning-commission/", "https://michigancityin.gov/government/boards-commissions/board-of-zoning-appeals/"]},
    {"id": "st-joseph-county", "name": "St. Joseph County", "county": "St Joseph", "reader": "agendacenter", "site": "https://www.sjcindiana.gov"},
    {"id": "new-carlisle", "name": "Town of New Carlisle", "county": "St Joseph", "reader": "pages", "pages": ["https://townofnewcarlisle.in.gov/town-council", "https://townofnewcarlisle.in.gov/council-years/2026/", "https://townofnewcarlisle.in.gov/council-years/2025/"]},
    {"id": "portage", "name": "City of Portage", "county": "Porter", "reader": "agendacenter", "site": "https://www.portagein.gov"},
    {"id": "burns-harbor", "name": "Town of Burns Harbor", "county": "Porter", "reader": "pages", "pages": ["https://www.in.gov/towns/burns-harbor/government/agendas-minutes", "https://www.in.gov/towns/burns-harbor/government/town-council/meetings-agendas", "https://www.in.gov/towns/burns-harbor/government/boards-commissions/plan-commission/minutes-agendas"]},
    {"id": "lake-county", "name": "Lake County", "county": "Lake", "reader": "pages", "pages": ["https://lakecountyin.gov/departments/council/agendas-c/2026/", "https://lakecountyin.gov/departments/council/meeting-minutes-c/", "https://lakecountyin.gov/departments/commissioners/agendas-c/"]},
    {"id": "gary", "name": "City of Gary", "county": "Lake", "reader": "pages", "pages": ["https://garycommoncouncil.gov/minutes-and-agenda/", "https://garycommoncouncil.gov/minutes-agendas-2024/", "https://garycommoncouncil.gov/calendar/"]},
    {"id": "hammond", "name": "City of Hammond", "county": "Lake", "reader": "pages", "pages": ["https://www.gohammond.com/departments/city-clerk/common-council-meeting-minutes-and-agendas/", "https://www.gohammond.com/departments/city-council/", "https://www.gohammond.com/departments/planning-and-development/zoning-division/"]},
    {"id": "east-chicago", "name": "City of East Chicago", "county": "Lake", "reader": "agendacenter", "site": "https://www.eastchicago.com"},
    {"id": "whiting", "name": "Town of Whiting", "county": "Lake", "reader": "pages", "pages": ["https://www.whitingindiana.com/government/agendas_minutes/city_council.php", "https://www.whitingindiana.com/government/agendas_minutes/plan_commission_.php", "https://www.whitingindiana.com/government/agendas_minutes/board_of_zoning_appeals_.php"]},
    {"id": "plainfield-town", "name": "Town of Plainfield", "county": "Hendricks", "reader": "agendacenter", "site": "https://www.townofplainfield.com"},
    {"id": "avon-town", "name": "Town of Avon", "county": "Hendricks", "reader": "agendacenter", "site": "https://avonindiana.gov"},
    {"id": "tipton-county", "name": "Tipton County", "county": "Tipton", "reader": "pages", "pages": ["https://www.tiptongov.com/egov/apps/document/center.egov"]},
    {"id": "allen-county", "name": "Allen County", "county": "Allen", "reader": "agendacenter", "site": "https://www.allencounty.in.gov"},
    {"id": "fort-wayne-city", "name": "City of Fort Wayne", "county": "Allen", "reader": "agendacenter", "site": "https://www.cityoffortwayne.in.gov"},
    {"id": "plymouth-city", "name": "City of Plymouth", "county": "Marshall", "reader": "pages", "pages": ["https://www.plymouthin.com/find-document/agendas-minutes", "https://www.plymouthin.com/meeting-center", "https://www.plymouthin.com/common-council"]},
    {"id": "spencer-county", "name": "Spencer County", "county": "Spencer", "reader": "pages", "pages": ["https://www.in.gov/counties/spencer/government/agendas-and-minutes/county-commissioners", "https://www.in.gov/counties/spencer/government/agendas-and-minutes", "https://www.in.gov/counties/spencer/government/agendas-and-minutes/county-council"]},
    {"id": "jasper-county", "name": "Jasper County", "county": "Jasper", "reader": "pages", "pages": ["https://jaspercountyin.gov/government/documents/meeting-documents/county-commissioners", "https://www.jaspercountyin.gov/government/documents/meeting-documents/county-council", "https://www.jaspercountyin.gov/boards/plan-commission"]},
    {"id": "knox-county", "name": "Knox County", "county": "Knox", "reader": "pages", "pages": ["https://knoxcounty.in.gov/meeting-documents", "https://knoxcounty.in.gov/county-recorded-meetings", "https://knoxcounty.in.gov/county-commissioners-2020"]},
    {"id": "gibson-county", "name": "Gibson County", "county": "Gibson", "reader": "wpmedia", "site": "https://gibsoncounty-in.gov"},
    {"id": "pike-county", "name": "Pike County", "county": "Pike", "reader": "pages", "pages": ["https://www.pikecounty.in.gov/government/county_commissioners/agenda_minutes.php", "https://www.pikecounty.in.gov/government/county_council/agenda_minutes.php", "https://www.pikecounty.in.gov/government/public_meetings.php"]},
    {"id": "anderson-city", "name": "City of Anderson", "county": "Madison", "reader": "agendacenter", "site": "https://www.cityofanderson.com"},
    {"id": "noblesville-city", "name": "City of Noblesville", "county": "Hamilton", "reader": "agendacenter", "site": "https://www.noblesville.in.gov"},
    {"id": "greene-county", "name": "Greene County", "county": "Greene", "reader": "pages", "pages": ["https://www.co.greene.in.us/commissioners", "https://www.co.greene.in.us/council/", "https://www.co.greene.in.us/egov/apps/document/center.egov"]},
    {"id": "vigo-county", "name": "Vigo County", "county": "Vigo", "reader": "pages", "pages": ["https://www.vigocounty.in.gov/meetings/", "https://www.vigocounty.in.gov/commissioners/", "https://www.vigocounty.in.gov/council/"]},
    {"id": "terre-haute-city", "name": "City of Terre Haute", "county": "Vigo", "reader": "pages", "pages": ["https://www.terrehaute.in.gov/government/city_council/ordinances,_resolutions_and_agendas.php", "https://www.terrehaute.in.gov/government/agendas_minutes.php", "https://www.terrehaute.in.gov/government/city_council/tax_abatements/index.php"]},
    {"id": "wells-county", "name": "Wells County", "county": "Wells", "reader": "wpmedia", "site": "https://wellscounty.org"},
    {"id": "morgan-county", "name": "Morgan County", "county": "Morgan", "reader": "agendacenter", "site": "https://www.morgancounty.in.gov"},
]

# Bodies whose records are not read by the harvester. Each is a human wall for that body alone
# (scopes/us-in/coverage.json, local_records). Reasons come from what the probe of 2026-12-10 found.
NOT_POSTED = [
    {"name": "Tipton County commissioners and plan commission", "county": "Tipton",
     "why": "agendas and minutes are PDFs in the CivicPlus document center at tiptongov.com/egov/apps/document/center.egov, which the harvester's index reader finds no dated links on; a person opens it (Amazon and Microsoft data centers)"},
    {"name": "Hendricks County commissioners", "county": "Hendricks",
     "why": "the county document center (co.hendricks.in.us/egov) is a script-driven list; the Town of Plainfield petition files (RadiusDC) are on iWorQ at s3.amazonaws.com/iworq-upload/PLAINFIELD/; a person opens both"},
    {"name": "Marshall County commissioners and Plymouth", "county": "Marshall",
     "why": "co.marshall.in.us posts through a CivicPlus document center a script cannot page through (the city of Plymouth is read); a person opens it (Chesco Marshall County plant)"},
    {"name": "Lake County, City of Gary and City of Hammond", "county": "Lake",
     "why": "council agendas are on pages with no dated links a script can read (lakecountyin.gov, garycommoncouncil.gov, gohammond.com); a person opens them (Gary Works, Whiting Clean Energy, Ironside, North Lake)"},
    {"name": "Jasper, Greene and Vigo counties", "county": "Jasper",
     "why": "the meeting document pages (jaspercountyin.gov, co.greene.in.us, vigocounty.in.gov) answer but list no dated documents a script can read; a person opens them (Schahfer, Worthington, Sugar Creek, Wabash River)"},
    {"name": "Sullivan County commissioners and the Town of Merom area", "county": "Sullivan",
     "why": "events.sullivancounty.in.gov lists meetings with no minutes; a person asks the auditor for minutes naming Merom, Sycamore Riverside or Maple Creek"},
    {"name": "Warrick, Posey and Vermillion counties", "county": "Warrick",
     "why": "warrickcountymeetings.vivabove.com is a video site, poseycountyin.gov posts a calendar of livestreams, and vermilliongov.us has no agenda list; a person asks the clerk (Culley, A. B. Brown, SABIC, Cayuga, Vermillion)"},
    {"name": "Marion County and City of Indianapolis (City-County Council, Metropolitan Development Commission)", "county": "Marion",
     "why": "agendas are PDFs in the indymarion Municode Meetings site, which refuses a plain request (403 from curl, 500 from fetch.py on 2026-12-10); a person opens it (Harding Street, Georgetown)"},
    {"name": "Madison County commissioners, City of Lawrenceburg and Dearborn County, City of Rockport and Town of Fairbanks", "county": "Madison",
     "why": "madison county's site has no agenda list, Lawrenceburg and Rockport post no minutes, and the Dearborn eGov document center is not paged by a script; a person asks the clerk (Anderson, Lawrenceburg, Rockport, Rock Hill, Sycamore Riverside)"},
]

# Projects that are not GEM plants yet (developers and sites from the plan and the permit harvest).
LEADS = {
    "Lavender Fields (Project Maize)": r"lavender fields|project maize", "Amazon Data Services": r"amazon data services|\baws\b.{0,40}data cent|project rainier",
    "Hatchworks (Google, Fort Wayne)": r"hatchworks|google.{0,40}fort wayne", "RadiusDC": r"radius ?dc|radius data cent|allpoints",
    "Razor5": r"razor ?5", "Microsoft data center": r"microsoft.{0,60}data cent", "Sycamore Riverside": r"sycamore riverside",
    "Life Cycle Power": r"life cycle power", "Rock Hill Energy": r"rock hill (energy|power|generat)",
    "Rockport energy center": r"rockport (energy center|combined|natural gas)", "Meta data center": r"\bmeta\b.{0,40}data cent",
    "Chesco Energy": r"chesco", "Cayuga new gas units": r"cayuga.{0,60}(gas|combined|combustion)",
    "Edwardsport": r"edwardsport", "Culley": r"culley", "Merom": r"\bmerom\b",
}

STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|"
                    r"combustion turbines?|gas turbines?|combined[- ]cycle|simple[- ]cycle|peaking (plant|units?)|"
                    r"natural gas[- ](fired|plant|power|generat)|\bmegawatts?\b|\b\d[\d,.]*\s?MW\b|energy center|"
                    r"reciprocating engines?|backup generat|standby generat|\bgenerators?\b.{0,60}(data|MW|megawatt|fleet)|"
                    r"electric generation|substation.{0,40}(data|generat)|large load", re.I)
CONTEXT = re.compile(r"rezon|zone change|map amendment|conditional use|variance|industrial revenue bond|\bIRB\b|"
                     r"payment in lieu|\bPILOT\b|tax (abatement|incentive)|development agreement|site plan|plat|"
                     r"annex|economic revitalization|statement of benefits|abatement|data center ordinance|moratorium", re.I)
DOC_KEEP = re.compile(r"agenda|minute|packet|order|staff report|county commissioners|planning|zoning|council|"
                      r"commission|FCM|board|hearing|ordinance|resolution", re.I)
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def log(msg):
    print(f"[harvest-in-local] {msg}", file=sys.stderr, flush=True)


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")))


def date_of(s):
    """The first meeting date in a file name, link text or path, as YYYY-MM-DD, or ''."""
    s = urllib.parse.unquote(str(s or ""))

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""

    for rx, order in [(r"(?<!\d)(20[12]\d)[-_.](\d{1,2})[-_.](\d{1,2})(?!\d)", "ymd"),
                      (r"(?<!\d)(\d{1,2})[-_./](\d{1,2})[-_./](20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(\d{2})(\d{2})(20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(20[12]\d)(\d{2})(\d{2})(?!\d)", "ymd"),
                      (r"(?<!\d)(\d{1,2})[-_.](\d{1,2})[-_.](\d{2})(?!\d)", "mdy2"),
                      (r"(?:^|/)(\d{2})(\d{2})(\d{2})(?=[ _-]?[A-Za-z])", "mdy2")]:
        for m in re.finditer(rx, s):
            a, b, c = (int(x) for x in m.groups())
            got = ok(a, b, c) if order == "ymd" else ok(c, a, b) if order == "mdy" else ok(2000 + c, a, b)
            if got:
                return got
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20[12]\d)", s, re.I)
    if m:
        return ok(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2)))
    m = re.search(r"/uploads/(20[12]\d)/(\d{2})/", s)
    return ok(int(m.group(1)), int(m.group(2)), 1) if m else ""


def kind_of(s):
    s = s.lower()
    for k, rx in [("minutes", r"minute|fcm|order book"), ("packet", r"packet|staff[ _-]?report|attachment"),
                  ("agenda", r"agenda|action form")]:
        if re.search(rx, s):
            return k
    return "document"


def doc(body, url, title, date, kind=None, item=""):
    return {"body": body["id"], "url": url, "title": clean_ws(title)[:200], "date": date,
            "kind": kind or (kind_of(title) if kind_of(title) != "document" else kind_of(url.rsplit("/", 1)[-1])),
            "item": clean_ws(item)[:300]}


# ---------------------------------------------------------------- listers ---

class Net:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9"})

    def json(self, url, params=None):
        for attempt in range(3):
            try:
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return r.json()
                err = r.status_code
            except (requests.RequestException, ValueError) as e:
                err = "000"
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        report_failure(url, err, "local records listing failed three times")
        return None

    def page(self, url):
        for attempt in range(3):
            p = get(url, timeout=120)
            if p.status == "200":
                return p.text
            log(f"  {url}: {p.status}")
            time.sleep(5 * (attempt + 1))
        report_failure(url, p.status, "local records index page failed three times")
        return None


def list_legistar(net, body, since, until):
    base = LEGISTAR.format(client=body["client"])
    flt = (f"EventBodyId eq {body['body_id']} and EventDate ge datetime'{since}' "
           f"and EventDate le datetime'{until}'")
    events = net.json(f"{base}/Events", {"$filter": flt, "$orderby": "EventDate desc"})
    if events is None:
        return None
    docs = []
    for e in events:
        date = (e.get("EventDate") or "")[:10]
        for key, kind in [("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")]:
            if e.get(key):
                docs.append(doc(body, e[key], f"{body['name']} {kind} {date}", date, kind))
        items = net.json(f"{base}/Events/{e['EventId']}/EventItems", {"Attachments": 1})
        for it in items or []:
            label = " ".join(str(it.get(k) or "") for k in ("EventItemTitle", "EventItemMatterName", "EventItemMatterFile"))
            names = " ".join(a.get("MatterAttachmentName") or "" for a in it.get("EventItemMatterAttachments") or [])
            if not (STRONG.search(label + " " + names) or any(re.search(p, label, re.I) for p in LEADS.values())):
                continue
            for a in it.get("EventItemMatterAttachments") or []:
                # The attachment's own hyperlink (louisville.legistar1.com/model/attachments/...) answers
                # 404 since 2026; the API's file endpoint serves the same PDF (checked 2026-11-05).
                if it.get("EventItemMatterId") and a.get("MatterAttachmentId"):
                    url = f"{base}/Matters/{it['EventItemMatterId']}/Attachments/{a['MatterAttachmentId']}/File"
                elif a.get("MatterAttachmentHyperlink"):
                    url = a["MatterAttachmentHyperlink"]
                else:
                    continue
                docs.append(doc(body, url, a.get("MatterAttachmentName") or "attachment", date, "packet", item=label))
        time.sleep(0.2)
    return docs


def list_civicclerk(net, body, since, until):
    url = f"{body['api']}/Events"
    params = {"$filter": f"startDateTime ge {since}T00:00:00Z and startDateTime le {until}T23:59:59Z",
              "$orderby": "startDateTime desc"}
    docs = []
    while url:
        data = net.json(url, params)
        if data is None:
            return None if not docs else docs
        for e in data.get("value", []):
            date = (e.get("startDateTime") or "")[:10]
            for f in e.get("publishedFiles") or []:
                if f.get("fileId"):
                    docs.append(doc(body, f"{body['api']}/Meetings/GetMeetingFileStream(fileId={f['fileId']},plainText=false)",
                                    f"{e.get('eventName', '')} {f.get('name') or f.get('type') or ''}", date,
                                    kind_of(f.get("type") or f.get("name") or "")))
        url, params = data.get("@odata.nextLink"), None
    return docs


def parse_agendacenter(text, body):
    docs = []
    for row in re.split(r'<tr id="row', text or "")[1:]:
        m = re.search(r'id="_(\d{8})-(\d+)"', row)
        if not m:
            continue
        md = m.group(1)
        date = f"{md[4:]}-{md[:2]}-{md[2:4]}"
        title = re.search(r'aria-describedby="h4[^"]*"[^>]*>(.*?)</a>', row, re.S)
        title = text_of(title.group(1)) if title else ""
        seen = set()
        for href in re.findall(r'href="(/AgendaCenter/ViewFile/(?:Agenda|Minutes)/_[^"]+)"', row):
            href = html.unescape(href)
            if href in seen:
                continue
            seen.add(href)
            kind = "minutes" if "/Minutes/" in href else "packet" if "packet" in href.lower() else "agenda"
            docs.append(doc(body, body["site"] + href, f"{title} {kind}", date, kind))
    return docs


def list_agendacenter(net, body, since, until):
    s, u = dt.date.fromisoformat(since), dt.date.fromisoformat(until)
    url = (f"{body['site']}/AgendaCenter/Search/?term=&CIDs=all&startDate={s:%m/%d/%Y}&endDate={u:%m/%d/%Y}"
           "&dateRange=&dateSelector=")
    text = net.page(url)
    return None if text is None else parse_agendacenter(text, body)


def list_wpmedia(net, body, since, until):
    docs, page = [], 1
    while True:
        data = net.json(f"{body['site']}/wp-json/wp/v2/media",
                        {"per_page": 100, "page": page, "after": f"{since}T00:00:00", "mime_type": "application/pdf"})
        if not data:
            break
        for m in data:
            title = text_of((m.get("title") or {}).get("rendered", ""))
            src = m.get("source_url") or ""
            if not DOC_KEEP.search(f"{title} {src.rsplit('/', 1)[-1]}"):
                continue
            date = date_of(title) or date_of(src.rsplit("/", 1)[-1]) or (m.get("date") or "")[:10]
            docs.append(doc(body, src, title, date))
        if len(data) < 100:
            break
        page += 1
    return docs if docs or page > 1 else ([] if data == [] else docs)


def parse_links(text, base, body, since):
    """Every dated document link on an index page."""
    docs, seen = [], set()
    text = text or ""
    tag = re.search(r'<base\b[^>]*href=["\']([^"\']+)["\']', text, re.I)
    if tag:   # a page's <base> tag sets where its relative links point, as in a browser
        base = urllib.parse.urljoin(base, html.unescape(tag.group(1)).strip())
    for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.S | re.I):
        href, label = m.groups()
        href = html.unescape(href).strip()
        if not re.search(r"\.pdf($|\?)|/DocumentCenter/View/|/AgendaCenter/ViewFile/|/files/\d+/", href, re.I):
            continue
        url = urllib.parse.urljoin(base, href).replace(" ", "%20")
        if url in seen:
            continue
        seen.add(url)
        label = text_of(label)
        path = urllib.parse.urlsplit(href).path
        row = text.rfind("<tr", 0, m.start())
        row = text_of(text[row:m.start()]) if row != -1 and text.rfind("</tr>", row, m.start()) == -1 else ""
        date = date_of(label) or date_of(path.rsplit("/", 1)[-1]) or date_of(path) or date_of(row)
        if not date:
            y = re.search(r"\b(20[12]\d)\b", f"{label} {href}")
            date = f"{y.group(1)}-01-01" if y else ""
        if not date or date < since[:4] + "-01-01" or (date < since and not date.endswith("-01-01")):
            continue
        docs.append(doc(body, url, label or href.rsplit("/", 1)[-1], date))
    return docs


def list_pages(net, body, since, until):
    docs, read = [], 0
    for url in body["pages"]:
        text = net.page(url)
        if text is None:
            continue
        read += 1
        docs += [d for d in parse_links(text, url, body, since) if d["url"] not in {x["url"] for x in docs}]
    return docs if read else None


LISTERS = {"legistar": list_legistar, "civicclerk": list_civicclerk, "agendacenter": list_agendacenter,
           "wpmedia": list_wpmedia, "pages": list_pages}


# ---------------------------------------------------------------- reading ---

def pdf_text(path, ocr=True):
    try:
        t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        t = ""
    if ocr and len(re.sub(r"\s", "", t)) < 400:
        import fetch
        try:
            o = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            o = ""
        if len(o.strip()) > len(t.strip()):
            return o, True
    return t, False


def doc_file(folder, d):
    tail = urllib.parse.unquote(urllib.parse.urlsplit(d["url"]).path.rsplit("/", 1)[-1]) or "document"
    tail = re.sub(r"[^A-Za-z0-9._-]+", "_", re.sub(r"\.pdf$", "", tail, flags=re.I))[-80:]
    m = re.search(r"fileId=(\d+)", d["url"])
    if m:
        tail = f"file{m.group(1)}"
    m = re.search(r"/Matters/(\d+)/Attachments/(\d+)/File", d["url"])
    if m:
        tail = f"matter{m.group(1)}_attachment{m.group(2)}"
    return folder / f"{d['date'] or 'nodate'}_{d['kind']}_{tail}.pdf"


def read(net, d, folder, ocr, max_bytes):
    """(text, state). A PDF is saved and kept; a host that refuses a plain request is read
    through fetch.py's ladder and only its text is kept."""
    pdf = doc_file(folder, d)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        d["saved"] = str(txt.relative_to(REPO))
        return txt.read_text(errors="replace"), "saved (from an earlier run)"
    body, state = b"", ""
    try:
        r = net.s.get(d["url"], timeout=300)
        body = r.content if r.status_code == 200 and len(r.content) <= max_bytes else b""
        state = f"plain request {r.status_code}"
    except requests.RequestException as e:
        state = f"plain request failed: {str(e)[:60]}"
    text, used_ocr = "", False
    if body[:5] == b"%PDF-":
        folder.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(body)
        log_download(pdf, d["url"], "harvest_local: plain request")
        text, used_ocr = pdf_text(pdf, ocr)
    else:
        p = get(d["url"], timeout=600)
        if p.status == "200" and p.text.strip():
            text, state = (p.text if p.is_pdf else text_of(p.text)), f"read through fetch.py ({p.status})"
            used_ocr = "pdf_ocr" in (p.notes or [])
        else:
            report_failure(d["url"], p.status, "local record")
            return "", f"not read ({state}; fetch.py {p.status})"
    if text.strip():
        folder.mkdir(parents=True, exist_ok=True)
        txt.write_text(text)
        log_download(txt, d["url"], "harvest_local: text of the document, " + state)
        d["saved"] = str(txt.relative_to(REPO))
    return text, state + (", OCR" if used_ocr else "") + ("" if text.strip() else ", no text")


# ---------------------------------------------------------------- finding ---

# Plant names that are also surnames, rivers, roads or county names. In council minutes a bare
# "Brown", "Reid" or "Trimble County" is a person or a place, so these need a plant word next
# to them. They replace the commission's patterns for the local records only.
PLANT_WORD = r"(station|generating|generation|power|plant|unit|units|cc|ct|combined|combustion|peaker|fossil|energy)"
LOCAL_KNOWN = {
    "L100000103895": [r"rockport " + PLANT_WORD, r"\bi ?& ?m\b.{0,40}rockport", r"rockport energy center"],
    "L100000103885": [r"edwardsport"],
    "L100000103880": [r"cayuga " + PLANT_WORD, r"duke.{0,40}cayuga"],
    "L100000103889": [r"gibson " + PLANT_WORD, r"duke.{0,40}gibson"],
    "L100000103893": [r"petersburg " + PLANT_WORD, r"aes.{0,40}petersburg"],
    "L100000103891": [r"merom " + PLANT_WORD, r"hallador.{0,40}merom"],
    "L100000103896": [r"schahfer", r"nipsco.{0,40}michigan city"],
    "L100000103886": [r"culley " + PLANT_WORD, r"\bf\.? ?b\.? culley"],
    "L100000103878": [r"\bbrown " + PLANT_WORD, r"\ba\.? ?b\.? brown"],
    "L100000401876": [r"henry county " + PLANT_WORD],
    "L100000401879": [r"wheatland " + PLANT_WORD],
    "L100000401878": [r"noblesville " + PLANT_WORD],
    "L100000402134": [r"sugar creek " + PLANT_WORD],
    "L100000402012": [r"anderson " + PLANT_WORD],
    "L100000401562": [r"lawrence (county )?" + PLANT_WORD],
    "L100000402005": [r"worthington " + PLANT_WORD],
    "L100000401550": [r"vermillion " + PLANT_WORD],
    "L100000103883": [r"eagle valley"],
    "L100000402014": [r"harding street"],
    "L100000401563": [r"georgetown " + PLANT_WORD],
    "L100000402036": [r"montpelier " + PLANT_WORD],
    "L100000402521": [r"whiting clean energy"],
    "L100000103899": [r"wabash river " + PLANT_WORD],
    "L100001023645": [r"sycamore riverside"],
    "L100001025708": [r"maple creek " + PLANT_WORD, r"maple creek energy"],
    "L100001084868": [r"life cycle power"],
    "L100001084863": [r"chesco"],
    "L100001084658": [r"rock hill " + PLANT_WORD],
}


def plant_patterns(plants):
    pats = {}
    for p in plants:
        rx = list(LOCAL_KNOWN.get(p["id"]) or _psc.PSC_KNOWN.get(p["id"], []))
        if not rx and p["name_words"]:
            rx = [r"\b" + r"\W+".join(map(re.escape, sorted(p["name_words"]))) + r"\b"] if len(p["name_words"]) == 1 else []
        if rx:
            pats[p["id"]] = rx
    return pats


def findings(text, pats, county_plants):
    """What a document says: plants and leads named, and the sentences about power or data
    center projects (a plant or lead name, or a strong power word)."""
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 15 or len(s) > 600:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for lead, rx in LEADS.items():
            if re.search(rx, s, re.I):
                leads.add(lead)
                hit = True
        if hit or STRONG.search(s):
            if s not in keep:
                keep.append(s)
    nearby = sorted(set(county_plants) - named) if keep else []
    return {"named": sorted(named), "leads": sorted(leads), "nearby": nearby,
            "context": sorted({m.group(0).lower() for s in keep for m in CONTEXT.finditer(s)})[:8],
            "sentences": keep[:12]}


# ----------------------------------------------------------------- output ---

def write_outputs(out_dir, plants, bodies, records, since, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    by_county = {}
    for p in plants:
        by_county.setdefault(p["county"], []).append(p["id"])
    no_minutes = [{**n, "plants": by_county.get(n["county"], [])} for n in NOT_POSTED]
    data = {"generated": today, "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r.get("item"):
            L.append(f"  - Agenda item: {r['item'][:200]}")
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        L += [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]
        return L

    L = [f"# Indiana local planning and county commissioners records ({today})", "",
         f"Agendas, packets, staff reports and minutes posted since {since} by the bodies around the GEM plants "
         "and the leads, searched for plant and developer names and for power and data center words. A record "
         "is a lead: open the document at its address and cite it there. Copies are in scopes/us-in/work/local/ "
         "and are not committed.", "", "## Bodies read", ""]
    for b in bodies:
        L.append(f"- {b['name']} ({b['county']} County, {b['reader']}): {b['state']}")
    L += ["", "## Records that name a GEM plant", ""]
    for p in plants:
        idx = by_plant[p["id"]]
        if idx:
            L += [f"### {p['name']} ({p['id']}), {p['county'] or 'county blank'} County", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions (check whether they are a new project)", ""]
    for r in records:
        if not r["leads"] and not r["named"] and r["sentences"]:
            L += line(r)
            if r["nearby"]:
                L.append(f"  - GEM plants in the same county: {', '.join(names[x] for x in r['nearby'])}")
    L += ["", "## Bodies whose records are not posted or sit behind a portal a person opens", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county']} County): {n['why']}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--bodies", help="comma-separated body ids (default: every body)")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--max-docs", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=60)
    ap.add_argument("--list-only", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true", help="skip OCR of scanned documents")
    a = ap.parse_args()
    tag_batch("us-in")
    until = dt.date.today().isoformat()
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.bodies.split(",")) if a.bodies else None
    work = scope_work("us-in") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since, until)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b.get("index") or b.get("site") or b.get("api") or b["pages"][0]
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs if not a.max_docs else docs[:a.max_docs]
        n_read = n_ocr = 0
        for d in ([] if a.list_only else todo):
            text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            n_ocr += "OCR" in state
            if text.strip():
                d.update(findings(text, pats, county_plants.get(b["county"], [])))
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        info.update(listed=len(docs), read=n_read, ocr=n_ocr,
                    state=(f"{len(docs)} documents listed since {a.since}"
                           + ("" if a.list_only else f", {n_read} read" + (f" ({n_ocr} by OCR)" if n_ocr else ""))
                           + (f", newest {len(todo)} only" if a.max_docs and len(docs) > len(todo) else "")
                           + ("; no dated documents found on the index, check the address" if not docs else "")))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}; {sum(1 for r in records if r['body'] == b['id'])} with findings")
    write_outputs(Path(a.out), plants, bodies, records, a.since, until)
    log(f"{len(records)} records with findings; outputs in {a.out}")


if __name__ == "__main__":
    main()
