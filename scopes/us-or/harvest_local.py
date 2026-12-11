"""
Harvest Oregon city and county meeting records before a research sweep (scope us-or).

The Public Utility Commission of Oregon and the Energy Facility Siting Council decide a utility plant, DEQ permits the air emissions,
but a data center campus, a behind-the-meter gas plant or an engine fleet first shows in a county commission, planning commission or city
council agenda (Hillsboro and Washington County, The Dalles and Wasco County, Boardman, Hermiston, the Port of Morrow and Morrow and
Umatilla counties, Prineville and Crook County, Klamath County). Probed 2026-12-10, no login:

  CivicPlus Agenda Center (Crook County, Prineville, Klamath County): lists the current year of every category with links
  /AgendaCenter/ViewFile/Agenda/_MMDDYYYY-<id>; earlier years load from /AgendaCenter/UpdateCategoryList?year=<y>&catID=<id>.
  Index pages (Morrow and Umatilla county board and planning pages, Hillsboro, Boardman, Hermiston, The Dalles, Wasco and Gilliam
  counties, Washington County's Granicus page): the page is fetched through the fetch ladder and every link that looks like an agenda,
  packet or minutes file dated 2024 or later is kept.

Steps:
  1. Read every body's listing since --since and keep the agenda, packet and minutes files (at most --max-files meetings a body).
  2. Download each file (PDF), extract text with pdftotext, search it for every GEM plant, lead and power or data center term, keep
     the matching sentences with the file address.
  3. Write batches/us-or/harvest/local_records.md and .json in the shared shape build_state_brief.py reads (bodies, records with
     body, date, kind, title, url, named, leads and sentences, by_plant) and list every body no script could read (so a person or
     the sweep searches it by hand for the leads in its county).

Offline: `python scopes/us-or/harvest_local.py --match-only` rebuilds the json and md from the saved json and the saved texts under
scopes/us-or/work/local/, with no network.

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harvest_lib import CSV, REPO, clean, clean_ws, get, log_download, report_failure, sentences  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

SCOPE = "us-or"
STATE = "Oregon"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# reader, label, base, options. Category ids of the Agenda Centers are read from each page.
AGENDA_CENTERS = {
    "crook-county": ("Crook County commissioners and planning (Prineville data centers)", "https://www.co.crook.or.us", None),
    "prineville-city": ("City of Prineville council and planning (Meta and Apple campuses, Prineville Data Center)", "https://www.cityofprineville.com", None),
    "klamath-county": ("Klamath County commissioners and planning (Klamath cogeneration plant, Klamath Falls Energy Center)", "https://www.klamathcounty.org", None),
}
CIVICWEB = {}
# CivicWeb portals that keep meetings as folders: root folder -> year folders -> one folder per meeting ("<body> - 19 Aug 2026") -> documents.
CIVICWEB_TREES = {
    "hillsboro-planning": ("City of Hillsboro Planning and Zoning Hearings Board (data center campus land use)",
                           "https://hillsboro-oregon.civicweb.net", "/filepro/documents/7633"),
}
INDEX_PAGES = {
    "morrow-planning": ("Morrow County planning commission", "https://www.co.morrow.or.us/pc"),
    "umatilla-bcc": ("Umatilla County commissioner agendas and minutes (Hermiston plants, Umatilla and Hermiston data centers)",
                     "https://www.umatillacounty.gov/departments/board-of-commissioners/agendas-minutes-videos"),
    "boardman-agendas": ("City of Boardman agendas and minutes (Carty, Coyote Springs, data centers)", "https://www.cityofboardman.com/1447/Agendas-Minutes"),
    "hermiston-meetings": ("City of Hermiston meeting agendas and minutes (Hermiston plants, data centers)", "https://www.hermiston.or.us/meetings1"),
    "thedalles-agendas": ("City of The Dalles agendas and minutes (Google campus)", "https://www.thedalles.gov/government/meetings___agendas/index.php"),
    "wasco-county": ("Wasco County commissioner agendas, board packets and minutes",
                     "https://www.wascocountyor.gov/departments/board_of_county_commissioners/agendas,_board_packets,_minutes.php"),
    "gilliam-county-court": ("Gilliam County Court agendas and minutes (Arlington, Condon)",
                             "https://www.gilliamcountyor.gov/government/offices/county_court/agendas_and_minutes.php"),
}
# Bodies no script could list on 2026-12-10, with what was tried. The sweep name-searches them by hand for the leads in
# their county only.
NOT_SCRIPTED = {
    "Washington County board of commissioners and the city of Hillsboro council (Hillsboro data center campuses)":
        "Washington County's agendas are in Legistar (washingtoncountyor.legistar.com) and Granicus; the Legistar web API answers Akamai 'Access Denied' to curl, the browser fingerprint and Chrome on 2026-12-10, and the Calendar page is a script shell. Hillsboro's council packets sit in a CivicWeb portal whose council folders are not in the public folder tree (only the Planning and Zoning Hearings Board is, and it is read)",
    "Morrow County commissioners meeting calendar (Carty, Coyote Springs, Port of Morrow, Boardman data centers)":
        "co.morrow.or.us/meetings is a calendar page with no file links in its HTML on 2026-12-10; only the planning commission page (morrow-planning) lists files",
    "Columbia County commissioners (Port Westward and Beaver plants at Clatskanie)":
        "columbiacountyor.gov posts agendas on a page the AgendaCenter path does not serve (404); the sweep searches the county's board page by hand for the PGE plants",
    "Deschutes County and the city of Bend, Redmond and Madras (central Oregon data centers)":
        "deschutes.org answered a Cloudflare 522 timeout to curl and the fetch ladder on 2026-12-10",
    "Port of Morrow and Port of Umatilla commissions (Boardman and Umatilla data center and power sites)":
        "portofmorrow.com posts no agenda archive a script found (the commission page answers 404)",
}
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Portland General|PGE|PacifiCorp|Pacific Power|Avista|Umatilla Electric|"
                         r"hyperscale|crypto|bitcoin|blockchain|backup generator|emergency generator|on-?site generation|energy center|large load|peaker", re.I)
LEAD_TERMS = re.compile(r"Carty|Coyote Springs|Port Westward|Beaver (Generating|plant)|Hermiston (Generating|Power)|Klamath Cogeneration|"
                        r"Klamath Falls Energy Center|Wind Chaser|Amazon Data Services|Vadata|Google LLC|Meta Platforms|Facebook|Apple Inc|Apple Operations|"
                        r"QTS|Stack Infrastructure|Aligned|Digital Realty|Prineville Data Center|Principal Financial|Speedway Energy|Big River Energy|"
                        r"Umatilla Electric|Port of Morrow|Boardman Power|Hillsboro data center", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf|View\.ashx|/document/", re.I)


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
        if near and name and name not in ("Tools", "Loading"):
            cats.setdefault(int(near.group(1)), name)
    return cats


def parse_civicweb_folder(html, base):
    """Links of a CivicWeb folder page: sub folders (/filepro/documents/<id>, label a year or a name) and documents
    (/document/<id>, label '<body> - <Mon dd yyyy> - Agenda - Pdf')."""
    folders, docs = [], []
    for href, label in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        t = clean_ws(clean(label))
        if not t:
            continue
        if re.match(r"/?(?:https?://[^/]+)?/?filepro/documents/\d+", href) or "/filepro/documents/" in href:
            folders.append({"label": t, "url": urljoin(base, href)})
        elif re.search(r"/document/\d+", href):
            m = re.search(r"([A-Z][a-z]{2}) (\d{2}) (\d{4})", t)
            date = ""
            if m:
                try:
                    date = time.strftime("%Y-%m-%d", time.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y"))
                except ValueError:
                    pass
            docs.append({"label": t, "url": urljoin(base, href), "date": date})
    return folders, docs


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
    cats = cats or parse_agenda_center_cats(page.text)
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
    return out[:max_files * len(cats)], ""


def read_civicweb(key, since, max_files):
    label, base = CIVICWEB[key]
    page = get(base + "/Portal/MeetingTypeList.aspx", timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: portal not read (status {page.status})"
    docs = []
    roots = [f for f in parse_civicweb_folder(page.text, base)[0] if re.search(r"agenda", f["label"], re.I)]
    for root in roots:
        folders, files = parse_civicweb_folder(get(root["url"], timeout=180).text or "", base)
        years = [f for f in folders if re.fullmatch(r"20\d\d", f["label"]) and f["label"] >= since[:4]]
        for y in years or [root]:
            sub = parse_civicweb_folder(get(y["url"], timeout=180).text or "", base)[1] if years else files
            docs += [d for d in sub if d["date"] >= since and re.search(r"pdf", d["label"], re.I)]
    if not roots:
        # no archive folders (Pennington County): each meeting page carries its agenda as /document/<id>/<name>.docx
        for href, lab in re.findall(r'<a [^>]*href="([^"]*MeetingInformation\.aspx\?Id=\d+)"[^>]*>(.*?)</a>', page.text, re.S):
            title = clean_ws(clean(lab))
            m = re.search(r"([A-Z][a-z]{2}) (\d{2}) (\d{4})", title)
            if not m:
                continue
            date = time.strftime("%Y-%m-%d", time.strptime(" ".join(m.groups()), "%b %d %Y"))
            if date < since:
                continue
            mp = get(urljoin(base, href.replace("&amp;", "&")), timeout=180)
            for dh in re.findall(r'href="([^"]*/document/\d+/[^"]+)"', mp.text or ""):
                docs.append({"label": title + " - Agenda - Pdf", "url": urljoin(base, dh.replace("&amp;", "&")).replace("http://", "https://"), "date": date})
    out = [{"date": d["date"], "title": d["label"][:200], "body": d["label"].split(" - ")[0], "files": [d["url"]], "page": base + "/Portal/MeetingTypeList.aspx"}
           for d in sorted(docs, key=lambda d: d["date"], reverse=True)]
    return out[:max_files * 3], ""


def read_civicweb_tree(key, since, max_files):
    """Meetings of a CivicWeb folder tree since the start date: [{date, title, body, files:[documents]}]."""
    label, base, root = CIVICWEB_TREES[key]
    page = get(base + root, timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: folder {base + root} not read (status {page.status})"
    years = [f for f in parse_civicweb_folder(page.text, base)[0] if re.fullmatch(r"20\d\d", f["label"]) and f["label"] >= since[:4]]
    out = []
    for y in sorted(years, key=lambda f: f["label"], reverse=True):
        folders = parse_civicweb_folder(get(y["url"], timeout=180).text or "", base)[0]
        for mf in folders:
            m = re.search(r"(\d{1,2}) ([A-Z][a-z]{2}) (20\d\d)", mf["label"])
            if not m:
                continue
            date = time.strftime("%Y-%m-%d", time.strptime(" ".join(m.groups()), "%d %b %Y"))
            if date < since:
                continue
            docs = parse_civicweb_folder(get(mf["url"], timeout=180).text or "", base)[1]
            files = [d["url"] for d in docs if re.search(r"pdf|agenda|packet|minutes", d["label"], re.I)]
            if files:
                out.append({"date": date, "title": mf["label"], "body": label, "files": files[:3], "page": mf["url"]})
    return sorted(out, key=lambda r: r["date"], reverse=True)[:max_files * 3], ""


# ------------------------------------------------- records and matching ---

def plant_patterns():
    """{plant_id: [regex]} for the scope's named GEM plants (the docket harvester's list; plan placeholders have none)."""
    import or_lib
    return {pid: [p["rx"]] for pid, p in or_lib.PLANTS.items()}


def load_plants():
    plants, seen = [], set()
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != STATE or r["GEM location ID"] in seen:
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

    L = [f"# Oregon local records, {stamp}", "",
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
    for key, (label, base) in CIVICWEB.items():
        if only and key not in only:
            continue
        meetings, err = read_civicweb(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} agendas")
        b, rs = scan_meetings(key, label, meetings, cache, terms, pats, args.max_files * 3)
        bodies.append(b)
        records += rs
    for key in CIVICWEB_TREES:
        if only and key not in only:
            continue
        meetings, err = read_civicweb_tree(key, args.since, args.max_files)
        if meetings is None:
            failed.append(err)
            continue
        log(f"{key}: {len(meetings)} meetings")
        b, rs = scan_meetings(key, CIVICWEB_TREES[key][0], meetings, cache, terms, pats, args.max_files * 3)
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
