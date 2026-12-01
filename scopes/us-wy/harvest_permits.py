"""
Harvest Wyoming air permit, public notice and Industrial Siting records for a research sweep.
(The file name keeps the `build_state_brief.py --harvest` contract.)

Three record systems, all proven by hand on 2026-12-01. None needs a sign-in.

  1. Wyoming Open Air (https://openair.wyo.gov), the Air Quality Division's record system for every
     facility, application and permit. It is an Oracle ADF Faces (JSF) page set with a session:
       - GET /disclaimer.jsf, then POST the form with source=_idJsp1:agreeBtn (the page's hidden fields
         oracle.adf.faces.FORM and oracle.adf.faces.STATE_TOKEN go back on every POST; the form name and
         action change from page to page, so they are read from each page; the answers are cp1252).
       - The "Facilities" link opens the facility search. Name, company and Facility ID take wildcards
         ("%power%"; a plain word matches nothing). Results are 25 a page; the next page is a POST with
         event=goto, source=t0:_idJsp42 and value=<first row number>.
       - A result row opens the facility profile (description, status, place, related facilities). The tab
         links (Applications, Permits) are found by their label on every page, because their ids move.
       - The Permits tab holds the MSOP/NSR and Title V tables with direct links to the public notice,
         the permit analysis, the public comments and the signed permit. Those files sit under
         /filestore/Facilities/<id>/Permits/ and answer only with the session cookie (a plain request is
         sent to the disclaimer page). They are slow (about 100 KB/s), so they are streamed.
  2. The DEQ's GovDelivery bulletins (public.govdelivery.com/topics/WYDEQ_<n>/feed.rss): 3 is Air
     Quality New Source Review, 19 is Air Title V, 6 is Industrial Siting. They list a permit only after
     it goes to public notice, so they supplement Open Air and never replace it.
  3. The Industrial Siting Division (deq.wyoming.gov/industrial-siting-2/permitting/): 88 permit folders
     (one per project since 1975) and the Council's agendas are public Google Drive folders, listed
     without a sign-in through https://drive.google.com/embeddedfolderview?id=<folder>#list. Plants of
     the size the Council reviews (construction cost above $290,444,666, the figure the page gives) have a
     folder here whatever Open Air says.

Steps: (1) read the GovDelivery feeds and the two Drive folders; (2) open Open Air and search each GEM
plant by name words and by owner; (3) sweep Open Air for power-like facility names ("%power%",
"%generat%", "%data center%" and the rest of SWEEP_TERMS); (4) for every matched or power-like facility
read the profile, applications and permits, download the newest analysis, signed permit and public
notice, extract with pdftotext -layout and keep the lines that give turbines, engines, megawatts, maker
and model, address and coordinates; (5) write the reports.

Output: scopes/us-wy/work/permits/ (one <plant id>.md per plant, _unmatched.md, index.json, notices.json,
isd_folders.json, documents under docs/) and batches/us-wy/harvest/facilities.json and
harvest_summary.md (read by data_center_fleets.py and build_state_brief.py). Every saved file is logged
with harvest_lib.log_download. Nothing here stages a record.

Usage (from the repo root):
  python scopes/us-wy/harvest_permits.py --scope us-wy
  python scopes/us-wy/harvest_permits.py --scope us-wy --plants L100000123456,L100000123457
  python scopes/us-wy/harvest_permits.py --scope us-wy --match-only      (matches only, no document reads)
"""
import argparse
import html
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, REPO, SIZE, clean_ws, get, harvest_out, log_download,  # noqa: E402
                         norm_county, pick, report_failure)

BASE = "https://openair.wyo.gov"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
FEEDS = {3: "Air Quality New Source Review", 19: "Air Title V", 6: "Industrial Siting"}
FEED_URL = "https://public.govdelivery.com/topics/WYDEQ_{n}/feed.rss"
ISD_PERMITTING = "https://deq.wyoming.gov/industrial-siting-2/permitting/"
ISD_COUNCIL = "https://deq.wyoming.gov/industrial-siting-2/council/"
ISD_APPS_FOLDER = "1qTJr8dLMvaG0XDMWAZnorAvugnT4ztrR"
ISD_COUNCIL_FOLDER = "1sDRlfH2eizyaRFOhCI2-cflW14HFZl8u"
DRIVE_LIST = "https://drive.google.com/embeddedfolderview?id={id}#list"
DRIVE_FILE = "https://drive.google.com/uc?export=download&id={id}"

SWEEP_TERMS = ["power", "generat", "data center", "datacenter", "energy", "turbine", "cogen", "compute", "crypto",
               "bitcoin", "blockchain", "hub", "electric", "cheyenne", "ai ", "campus"]
POWER_NAME = re.compile(r"power|generat|energy|electric|turbine|cogen|data ?cent|compute|crypto|bitcoin|blockchain|"
                        r"campus|hub|plant|station|peak|combined|steam", re.I)
POWER_DROP = re.compile(r"oil|well|battery|compressor|gas plant|processing|pipeline|trona|soda|mine|quarry|"
                        r"ethanol|refiner|temporary power|portable|office|construction|LAUST|landfill", re.I)
NAME_NOISE = re.compile(r"\b(power|plant|station|generating|generation|energy|center|facility|project|llc|inc|"
                        r"company|co|unit|units|the|and|of|wind|solar|farm)\b", re.I)
FACILITY_LINE = re.compile(r"(NAME OF FACILITY|FACILITY NAME|TYPE OF OPERATION|Facility Description)\s*:?\s*\S", re.I)
EQUIPMENT = re.compile(r"turbine|engine|generator|boiler|combined[- ]cycle|simple[- ]cycle|reciprocating|"
                       r"emergency|cogenerat|heater", re.I)
PROJECT = re.compile(r"PURPOSE OF APPLICATION|proposes to|is requesting|application from|received an application", re.I)
LOCATION = re.compile(r"Lat(itude)?:?\s*-?\d|Section \d+, T\d+N|FACILITY LOCATION|County, Wyoming", re.I)
MAKER = DOCKET_MAKER
READ_FIRST = re.compile(r"analysis|final permit|signed|application", re.I)
DOC_KINDS = ("Analysis", "Final Permit", "Signed", "Public Notice", "comments")


def log(msg):
    print(f"[harvest-wy] {msg}", file=sys.stderr, flush=True)


def words(text):
    t = NAME_NOISE.sub(" ", re.sub(r"\(.*?\)", " ", str(text or "")))
    return {w.lower() for w in re.split(r"[^A-Za-z]+", t) if len(w) >= 4}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", str(s or "").lower()).strip("-")[:60] or "x"


def iso(s):
    """'8/6/2026' or '2026-08-06' to 2026-08-06, or ''."""
    s = str(s or "")
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def text_of(fragment):
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<select.*?</select>", " ", fragment or "", flags=re.S)
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " "))


# ------------------------------------------------------------ Open Air pages ---

def nav_sources(page):
    """{label: source} for the page's tab and menu links (their ids move from page to page)."""
    out = {}
    for m in re.finditer(r"source:\\?'([^'\\]+)\\?'\}\);return false;[^>]*>([^<]{2,40})</a>", page):
        out.setdefault(clean_ws(html.unescape(m.group(2))), m.group(1))
    return out


def parse_results(page):
    """Facility search rows: id, name, company id and name, address, city, status, class, type, county, point
    and the source name that opens the profile."""
    rows = []
    for m in re.finditer(r"<tr>(?:(?!</tr>).)*?source:'(t0:_idJsp42:\d+:_idJsp44)'\}\);return false;(?:(?!</tr>).)*?</tr>",
                         page, flags=re.S):
        cells = [text_of(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(0), flags=re.S)]
        if len(cells) < 12 or not re.match(r"F\d{6}", cells[0]):
            continue
        rows.append({"id": cells[0], "name": cells[1], "company_id": cells[2], "company": cells[3],
                     "address": cells[4], "city": cells[5], "status": cells[6], "class": cells[7],
                     "type": cells[9], "county": re.sub(r"\s*County$", "", cells[10] or cells[5]),
                     "latlon": cells[11], "source": m.group(1)})
    return rows


def next_start(page):
    """The row number the facility list's Next link goes to, or ''."""
    m = re.search(r"_navSubmit\('_idJsp\d+', 'goto', 't0:_idJsp42',1,'(\d+)'\);return false\" class=\"x52\">Next", page)
    return m.group(1) if m else ""


def parse_profile(page):
    t = text_of(page)

    t = t.replace("\x00", "")

    def between(a, b):
        m = re.search(re.escape(a) + r"\s*(.*?)\s*" + re.escape(b), t)
        return clean_ws(m.group(1)) if m else ""

    latlon = re.search(r"(-?\d{2}\.\d{3,6})/(-?\d{2,3}\.\d{3,6})", t)
    plss = re.search(r"\bS\d+-T\d+N-R\d+W\b", t)
    related = re.findall(r"(F\d{6}) ([^|]{3,60}?) (CMP\d+) ([^|]{3,60}?) (?:Section|\d)", t[t.find("Facilities Of Interest"):][:6000])
    return {"description": between("Facility Description:", "Facility Class:"),
            "class": (re.search(r"Facility Class:\s*(.*?)\s*Mega Facility", t) or [None, ""])[1],
            "type": (re.search(r"Facility Type:\s*(\S+)", t) or [None, ""])[1],
            "status": between("Operating Status:", "FRS/Programmatic"),
            "point": f"{latlon.group(1)}, {latlon.group(2)}" if latlon else "", "plss": plss.group(0) if plss else "",
            "related": [{"id": a, "name": clean_ws(b), "company": clean_ws(d)} for a, b, c, d in related][:12]}


def parse_applications(page):
    """Applications tab rows: number, type, received, state, previous, permit numbers."""
    out = []
    for m in re.finditer(r"<tr>(?:(?!</tr>).)*?>(A\d{7})</a>(?:(?!</tr>).)*?</tr>", page, flags=re.S):
        cells = [text_of(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(0), flags=re.S)]
        if len(cells) >= 6:
            out.append({"number": cells[0], "type": cells[1], "received": iso(cells[2]), "state": cells[3],
                        "previous": cells[4], "permits": re.findall(r"P\d{7}", cells[5])})
    return out


def parse_permits(page):
    """Permits tab rows: permit number, application numbers, program, action, reason, dates and the document links."""
    out = []
    for row in re.split(r"(?=<tr><td headers=\"[^\"]*\" class=\"x2l x60\"><table)", page):
        cells = [text_of(c) for c in re.findall(r"<td headers=[^>]*>(.*?)</td></tr></table></td>", row, flags=re.S)]
        if not cells or not re.fullmatch(r"P\d{7}", cells[0]):
            continue
        links = [{"kind": clean_ws(html.unescape(t)), "url": html.unescape(u).replace(":443", "")}
                 for u, t in re.findall(r"href=\"(https://openair\.wyo\.gov[^\"]*filestore[^\"]*)\"[^>]*>([^<]*)</a>", row)]
        out.append({"number": cells[0], "applications": re.findall(r"A\d{7}", cells[2] if len(cells) > 2 else ""),
                    "program": cells[3] if len(cells) > 3 else "", "action": cells[4] if len(cells) > 4 else "",
                    "reason": cells[5] if len(cells) > 5 else "",
                    "dates": [iso(d) for d in re.findall(r"\b\d{1,2}/\d{1,2}/\d{4}\b", " ".join(cells[6:]))], "links": links})
    return out


class OpenAir:
    """One Open Air session: the disclaimer, the facility search and a facility's tabs."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        self.html = ""
        self.errors = []
        self.calls = 0
        self.start()

    def start(self):
        for _ in range(3):
            try:
                self.html = self.s.get(BASE + "/disclaimer.jsf", timeout=90).text
                self.post("_idJsp1:agreeBtn")
                if "Facilities" in nav_sources(self.html):
                    return
            except requests.RequestException as e:
                self.errors.append(f"start: {e}")
            time.sleep(5)
        report_failure(BASE + "/disclaimer.jsf", "000", "Open Air disclaimer")

    def form(self):
        m = re.search(r'<form [^>]*?name="([^"]+)"[^>]*action="([^"]+)"', self.html)
        return (m.group(1), m.group(2)) if m else ("", "")

    def fields(self):
        d = {}
        for m in re.finditer(r"<input[^>]*>", self.html):
            tag = m.group(0)
            n, v, ty = (re.search(f'{k}="([^"]*)"', tag) for k in ("name", "value", "type"))
            if n and ty and ty.group(1) in ("hidden", "text"):
                d[n.group(1)] = html.unescape(v.group(1)) if v else ""
        return d

    def post(self, source, extra=None, tries=3):
        _, action = self.form()
        d = self.fields()
        d["source"] = source
        d.update(extra or {})
        for i in range(tries):
            try:
                self.calls += 1
                r = self.s.post(BASE + action if action.startswith("/") else action, data=d, timeout=120)
                self.html = r.content.decode("cp1252", "replace")
                return self.html
            except requests.RequestException as e:
                self.errors.append(f"{source}: {e}")
                time.sleep(6 * (i + 1))
        return ""

    def click(self, label):
        src = nav_sources(self.html).get(label)
        return self.post(src) if src else ""

    def search(self, name="", fid="", company_text=""):
        """All facility rows for a name wildcard, Facility ID or company name wildcard (every page)."""
        if "Facilities" in nav_sources(self.html):
            self.click("Facilities")
        elif "Facility Search" in nav_sources(self.html):
            self.click("Facility Search")
        extra = {"t0:_idJsp15": fid, "t0:_idJsp16": name}
        if company_text:
            m = re.search(r'<option value="(\d+)"[^>]*>\s*' + re.escape(company_text) + r"\s*</option>", self.html, re.I)
            if m:
                extra["t0:_idJsp17"] = m.group(1)
        page = self.post("t0:facilitySearchBtn", extra)
        rows = parse_results(page)
        seen_pages = 0
        while next_start(page) and seen_pages < 40:
            nxt = next_start(page)
            page = self.post("t0:_idJsp42", {"event": "goto", "value": nxt, "t0:_idJsp42:rangeStart": str(int(nxt) - 1)})
            more = parse_results(page)
            if not more:
                break
            rows += more
            seen_pages += 1
        return rows

    def open_facility(self, fid):
        """Search by Facility ID and open the profile; the profile page is then the current page."""
        rows = self.search(fid=fid)
        row = next((r for r in rows if r["id"] == fid), None)
        if not row:
            return None
        self.post(row["source"])
        return parse_profile(self.html)

    def tab(self, label):
        return self.click(label)

    def download(self, url, path):
        """Stream a filestore file with the session cookie (about 100 KB/s, so a long read timeout)."""
        path = Path(path)
        if path.exists() and path.stat().st_size > 0:
            return "saved (from an earlier run)"
        path.parent.mkdir(parents=True, exist_ok=True)
        for i in range(3):
            try:
                with self.s.get(url, stream=True, timeout=(30, 400)) as r:
                    if r.status_code != 200 or "pdf" not in r.headers.get("content-type", "").lower():
                        self.errors.append(f"{url}: {r.status_code} {r.headers.get('content-type')}")
                        time.sleep(5)
                        continue
                    tmp = path.with_suffix(".part")
                    with tmp.open("wb") as f:
                        for chunk in r.iter_content(65536):
                            f.write(chunk)
                    tmp.rename(path)
                log_download(path, url, "harvest_permits.py Open Air filestore, session cookie")
                return "downloaded"
            except requests.RequestException as e:
                self.errors.append(f"{url}: {e}")
                time.sleep(8 * (i + 1))
        return "download failed"


# ------------------------------------------------------- feeds and Drive ---

def parse_rss(xml_text):
    """GovDelivery items: title, date, link, facility ids and application numbers named in the title."""
    try:
        root = ET.fromstring(xml_text.encode("utf-8") if isinstance(xml_text, str) else xml_text)
    except ET.ParseError:
        return []
    items = []
    for it in root.iter("item"):
        title = clean_ws(it.findtext("title"))
        body = text_of(it.findtext("description") or "")
        m = re.search(r"Public Notices?:\s*", title)
        items.append({"title": title, "date": iso(re.sub(r"^\w+, ", "", it.findtext("pubDate") or "")) or "",
                      "pub": it.findtext("pubDate") or "", "link": clean_ws(it.findtext("link")),
                      "facility_ids": sorted(set(re.findall(r"F\d{6}", title))),
                      "applications": sorted(set(re.findall(r"A\d{7}", title))),
                      "name": re.split(r"\s*\(", title[m.end():] if m else title, 1)[0],
                      "text": body[:600]})
    for x in items:
        d = re.match(r"(\d{1,2}) (\w{3}) (\d{4})", re.sub(r"^\w+, ", "", x["pub"]))
        if d:
            mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(d.group(2)) + 1
            x["date"] = f"{d.group(3)}-{mon:02d}-{int(d.group(1)):02d}"
    return items


def parse_drive(page):
    """[(title, url, kind, modified)] from a Drive embedded folder view."""
    out = []
    for m in re.finditer(r'<div class="flip-entry"[^>]*>.*?<a href="(https://drive\.google\.com/[^"]+)"[^>]*>.*?'
                         r'<div class="flip-entry-title">([^<]*)</div>.*?<div class="flip-entry-last-modified"><div>([^<]*)</div>',
                         page, flags=re.S):
        url = html.unescape(m.group(1))
        out.append({"title": clean_ws(html.unescape(m.group(2))), "url": url,
                    "kind": "folder" if "/folders/" in url else "file", "modified": clean_ws(m.group(3)),
                    "id": (re.search(r"/(?:folders|d)/([\w-]+)", url) or [None, ""])[1]})
    return out


def isd_year(title):
    m = re.match(r"(\d{4})-(\d{2}) ?(.*)", title)
    return (m.group(1), m.group(3)) if m else ("", title)


def list_drive(folder_id):
    r = get(DRIVE_LIST.format(id=folder_id))
    return parse_drive(r.text) if r.status == "200" else []


# ------------------------------------------------------------------ files ---

def pdf_text(path, pages=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(pages)] if pages else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"ids": sorted(set(re.findall(r"\b[AP]\d{7}\b|\bF\d{6}\b", text)))[:8],
            "facility": pick(text, FACILITY_LINE, 6), "project": pick(text, PROJECT, 6),
            "equipment": pick(text, EQUIPMENT, 14), "makers": pick(text, MAKER, 8),
            "sizes": pick(text, SIZE, 12), "location": pick(text, LOCATION, 8)}


def doc_path(out_dir, fid, link):
    tail = re.search(r"/Permits/(\d+)/(\d+)\.pdf", link["url"])
    return out_dir / "docs" / fid / f"{slug(link['kind'])[:30]}_{'_'.join(tail.groups()) if tail else slug(link['url'])[-20:]}.pdf"


def pick_links(permits, limit):
    """The newest permits' analysis, final permit and public notice links, newest first."""
    ordered = sorted(permits, key=lambda p: max(p["dates"] or [""]), reverse=True)
    keep = []
    for p in ordered:
        for lk in p["links"]:
            if re.search(r"analysis|signed|final|notice", lk["kind"], re.I) and "comment" not in lk["kind"].lower():
                keep.append({**lk, "permit": p["number"]})
    return keep[:limit]


# ----------------------------------------------------------- facilities ---

def new_fac(row, source="Open Air"):
    return {"key": row["id"], "name": row["name"], "source": source, "company": row.get("company", ""),
            "county": row.get("county", ""), "city": row.get("city", ""), "address": row.get("address", ""),
            "status": row.get("status", ""), "class": row.get("class", ""), "type": row.get("type", ""),
            "latlon": row.get("latlon", ""), "profile": {}, "applications": [], "permits": [], "docs": [],
            "found_by": [], "notices": [], "isd": [], "hint": ""}


def is_power(f):
    if POWER_DROP.search(f["name"]) and not re.search(r"generat|power plant|data ?cent", f["name"], re.I):
        return False
    return bool(POWER_NAME.search(f"{f['name']} {f['company']} {f['type']}") or "power" in f["type"].lower()
                or re.search(r"generat|turbine|data ?cent", f["profile"].get("description", ""), re.I))


def load_plants(args=None, csv_path=None):
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Wyoming"]
    wanted = set(args.plants.split(",")) if args is not None and getattr(args, "plants", None) else None
    plants = []
    for pid, rows in csv.groupby("GEM location ID", sort=False):
        if wanted is not None and pid not in wanted:
            continue
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        owner = r.get("Owner(s)") if isinstance(r.get("Owner(s)"), str) else ""
        plants.append({"id": pid, "name": r["Plant name"], "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_county(county).title() if isinstance(county, str) else "",
                       "owner": owner, "statuses": sorted(set(rows["Status"].astype(str))),
                       "name_words": words(r["Plant name"])})
    return plants


def match(plant, facs):
    """[(facility, how)] by the plant's distinctive name words (all of them in the facility name)."""
    out = []
    for f in facs:
        if plant["name_words"] and plant["name_words"] <= words(f["name"]) \
                and (not plant["county"] or not f["county"] or plant["county"].lower() == f["county"].lower()):
            out.append((f, "matched by name and county, check it is this plant"))
    return out


def match_notices(f, notices):
    return [n for n in notices if f["key"] in n["facility_ids"]
            or (words(f["name"]) and words(f["name"]) <= words(n["name"]))]


def match_isd(plant_words, folders):
    return [x for x in folders if plant_words and plant_words <= words(isd_year(x["title"])[1])]


def fac_block(f, how=None):
    where = ", ".join(x for x in (f["city"], f"{f['county']} County" if f["county"] else "") if x)
    L = [f"- {f['name']} ({f['key']}; {where or 'place not shown'}; {f['source']}; status {f['status'] or 'not shown'}; "
         f"{f['class'] or 'class not shown'}; owner or company {f['company'] or 'not shown'})"]
    pr = f["profile"]
    if pr.get("description"):
        L.append(f"    - description: {pr['description']}")
    if pr.get("point"):
        L.append(f"    - point: {pr['point']} ({pr.get('plss', '')})")
    for a in f["applications"][:20]:
        L.append(f"    - application {a['number']}: {a['type']}, received {a['received']}, {a['state']}"
                 + (f", permits {', '.join(a['permits'])}" if a["permits"] else ""))
    for p in f["permits"]:
        L.append(f"    - permit {p['number']}: {p['program']} {p['action']} {p['reason']}, dates {', '.join(d for d in p['dates'] if d)}")
        for lk in p["links"]:
            L.append(f"        - {lk['kind']}: {lk['url']}")
    for n in f["notices"][:10]:
        L.append(f"    - notice {n['date']}: {n['title']}: {n['link']}")
    for x in f["isd"][:6]:
        L.append(f"    - Industrial Siting folder: {x['title']}: {x['url']}")
    for d in f["docs"]:
        L.append(f"    - document ({d.get('state', 'not read')}): {d['kind']} ({d.get('permit', '')}): {d['url']}")
        for key, label in (("ids", "numbers"), ("facility", "facility"), ("project", "project"), ("equipment", "equipment"),
                           ("makers", "maker or model"), ("sizes", "size"), ("location", "location")):
            for line in (d.get("facts") or {}).get(key, []):
                L.append(f"        - {label}: {line}")
    for fb in f["found_by"]:
        L.append(f"    - found by: {fb}")
    if how:
        L.insert(0, f"Matched: {how}.")
    return L


def write_index(path, plant, matched, isd):
    L = [f"# Wyoming air permit files for {plant['name']} ({plant['id']})", "",
         f"Sources: Wyoming Open Air ({BASE}), the Department of Environmental Quality's public notice bulletins "
         "(public.govdelivery.com/topics/WYDEQ_3, _19 and _6) and the Industrial Siting Division's permit folders. "
         "A permit document address under openair.wyo.gov/filestore is citable as it stands and needs no sign-in "
         "when opened in a browser after the disclaimer; fetch.py and url_verifier.py read it through the "
         "session route. The PDFs and their text are saved under work/permits/docs/.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(plant['statuses'])}. County in GEM: {plant['county'] or 'blank'}. "
         f"Owner in GEM: {plant['owner'] or 'blank'}.", ""]
    if not matched:
        L += ["No Open Air facility matched this plant by name. That does not mean it has no permits: it may be filed "
              "under the owner, a contractor or another site name. Search Open Air by the owner's name and read "
              "_unmatched.md.", ""]
    for f, how in matched:
        L += fac_block(f, how) + [""]
    if isd:
        L += ["Industrial Siting Division folders that match the name (the Council's permit record, a separate record "
              "system from Open Air):", ""] + [f"- {x['title']}: {x['url']}" for x in isd] + [""]
    path.write_text("\n".join(L), encoding="utf-8")


def slim(f):
    return {"key": f["key"], "name": f["name"], "source": f["source"], "company": f["company"], "county": f["county"],
            "city": f["city"], "address": f["address"], "codes": [], "hint": f["hint"] or f["profile"].get("description", ""),
            "ai": None, "found_by": f["found_by"], "activities": [], "links": [],
            "permits": [{"number": p["number"], "type": f"{p['program']} {p['action']}".strip(), "status": "",
                         "step": p["reason"], "comment_ends": ""} for p in f["permits"]],
            "docs": [{k: d.get(k, "") for k in ("kind", "url", "state", "file", "facts", "permit")} | {"name": d["kind"]}
                     for d in f["docs"]]}


# ------------------------------------------------------------------- main ---

def read_facility(oa, f, out_dir, max_docs, read_docs=True):
    """Profile, applications, permits, then the newest documents."""
    prof = oa.open_facility(f["key"])
    if prof is None:
        f["found_by"].append("the profile did not open; retry")
        return
    f["profile"] = prof
    f["status"] = f["status"] or prof["status"]
    if oa.tab("Applications"):
        f["applications"] = parse_applications(oa.html)
    if oa.tab("Permits"):
        f["permits"] = parse_permits(oa.html)
    if not read_docs:
        return
    for lk in pick_links(f["permits"], max_docs):
        path = doc_path(out_dir, f["key"], lk)
        state = oa.download(lk["url"], path)
        d = {**lk, "state": state, "file": str(path.relative_to(REPO)) if path.exists() else ""}
        if path.exists():
            txt = pdf_text(path, 12)
            path.with_suffix(".txt").write_text(txt, encoding="utf-8")
            log_download(path.with_suffix(".txt"), lk["url"], "pdftotext of the saved PDF")
            d["facts"] = doc_facts(txt)
        f["docs"].append(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", required=True, help="batch folder name, e.g. us-wy")
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant); skips the sweep")
    ap.add_argument("--match-only", action="store_true", help="list matches only, no profile or document reads")
    ap.add_argument("--no-sweep", action="store_true")
    ap.add_argument("--docs-per-facility", type=int, default=4)
    ap.add_argument("--sweep-profiles", type=int, default=120, help="read the profile of this many power-like facilities")
    args = ap.parse_args()

    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    hv_dir.mkdir(parents=True, exist_ok=True)
    plants = load_plants(args)

    notices = []
    for n, label in FEEDS.items():
        r = get(FEED_URL.format(n=n))
        if r.status == "200":
            notices += [{**x, "feed": label} for x in parse_rss(r.text)]
        else:
            report_failure(FEED_URL.format(n=n), r.status, f"GovDelivery {label}")
    isd_folders = list_drive(ISD_APPS_FOLDER)
    council = list_drive(ISD_COUNCIL_FOLDER)
    (out_dir / "notices.json").write_text(json.dumps(notices, indent=1), encoding="utf-8")
    (out_dir / "isd_folders.json").write_text(json.dumps({"permits": isd_folders, "council": council}, indent=1), encoding="utf-8")
    log(f"notices {len(notices)}, Industrial Siting folders {len(isd_folders)}, council files {len(council)}")

    oa = OpenAir()
    facs = {}
    for p in plants:
        terms = sorted(p["name_words"], key=len, reverse=True)[:2] or [p["name"].split()[0].lower()]
        for t in terms:
            for row in oa.search(name=f"%{t}%"):
                facs.setdefault(row["id"], new_fac(row))["found_by"].append(f"name search %{t}% for {p['name']}")
        log(f"searched {p['name']}: {len(facs)} facilities so far")
    if not args.no_sweep and not args.plants:
        for t in SWEEP_TERMS:
            for row in oa.search(name=f"%{t}%"):
                facs.setdefault(row["id"], new_fac(row))["found_by"].append(f"sweep %{t}%")
    for f in facs.values():
        f["notices"] = match_notices(f, notices)
    matches = {p["id"]: match(p, list(facs.values())) for p in plants}
    matched_keys = {f["key"] for ms in matches.values() for f, _ in ms}
    power = [f for f in facs.values() if f["key"] in matched_keys or is_power(f)]
    log(f"{len(facs)} facilities, {len(power)} power-like, {len(matched_keys)} matched")

    if not args.match_only:
        todo = [f for f in power if f["key"] in matched_keys] + [f for f in power if f["key"] not in matched_keys][:args.sweep_profiles]
        for k, f in enumerate(todo, 1):
            read_facility(oa, f, out_dir, args.docs_per_facility, read_docs=f["key"] in matched_keys or bool(f["notices"])
                          or "Title V" in f["class"])
            log(f"({k}/{len(todo)}) {f['name']}: {len(f['applications'])} applications, {len(f['permits'])} permits, {len(f['docs'])} documents")
        power = [f for f in power if f["key"] in matched_keys or is_power(f)]

    unmatched = [f for f in power if f["key"] not in matched_keys]
    for p in plants:
        write_index(out_dir / f"{p['id']}.md", p, matches[p["id"]], match_isd(p["name_words"], isd_folders))
    L = ["# Wyoming facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup generator fleet at a data center or another "
         "site, or not a power plant at all. Check turbines and engines of 50 MW or more in total.", ""]
    for f in sorted(unmatched, key=lambda f: f["name"].lower()):
        L += fac_block(f) + [""]
    L += ["## Industrial Siting Division folders (the Council's permit record), newest first", ""]
    L += [f"- {x['title']}: {x['url']}" for x in sorted(isd_folders, key=lambda x: x["title"], reverse=True)[:40]]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "notices": len(notices),
             "isd_folders": len(isd_folders), "open_air_calls": oa.calls, "errors": oa.errors[:60],
             "plants": {p["id"]: {"name": p["name"], "facilities": [{"key": f["key"], "name": f["name"], "how": how}
                                                                    for f, how in matches[p["id"]]]} for p in plants},
             "facilities": {f["key"]: slim(f) for f in power}}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    (hv_dir / "facilities.json").write_text(json.dumps({
        "harvested": index["harvested"], "matches": index["plants"], "unmatched": [slim(f) for f in unmatched],
        "matched": [slim(f) for f in power if f["key"] in matched_keys]}, indent=1), encoding="utf-8")
    S = [f"# Wyoming air permit harvest, {time.strftime('%Y-%m-%d')}", "",
         f"Open Air facilities found: {len(facs)}. Power-like: {len(power)}. Matched to GEM plants: {len(matched_keys)}. "
         f"Unmatched: {len(unmatched)}. DEQ notices: {len(notices)}. Industrial Siting folders: {len(isd_folders)}.", ""]
    if oa.errors:
        S += ["Calls that failed after three tries (retry before concluding anything):", ""] + [f"- {e}" for e in oa.errors[:40]] + [""]
    S += ["## Matches per GEM plant", ""]
    for p in plants:
        ms = matches[p["id"]]
        S.append(f"- {p['name']} ({p['id']}): " + ("; ".join(f"{f['name']} ({f['key']})" for f, _ in ms) if ms else "no facility matched"))
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
