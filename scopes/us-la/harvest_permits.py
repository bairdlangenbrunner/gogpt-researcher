"""
Harvest Louisiana air permit records before a research sweep (scope us-la).

The Louisiana Department of Environmental Quality (LDEQ) keeps every permit, application, inspection and enforcement record in one
electronic document system, EDMS (https://edms.deq.louisiana.gov/edmsv2). The site is an Angular app, but its own data calls are open JSON
with no login and no captcha (probed 2026-12-10; the attempts are in scopes/us-la/access_attempts.jsonl):

  1. Agency Interest (AI) lookup: POST /edmsv2/aiSearch/filter with {"filter": {"keywordSearchType": "Name", "keyword": "\\"Franklin Farms\\"",
     "fuzzyMatch": false, "exactMatch": false}, "rows": 200, "start": 0}. A quoted keyword is a phrase search; an unquoted one matches any
     word and returns thousands of rows. One row per facility (AI number, name, alternate names and ids, addresses, parish, point).
  2. Document search: POST /edmsv2/documentSearch/filter with the filter of the Advanced Search page (aiInformation = the AI number), a
     refinerFilter (functions, medias, documentTypes, documentSubtypes) and start, rows, sort. One row per document: id, date, type,
     subtype, description, pages, media. The citable address of a document is https://edms.deq.louisiana.gov/app/doc/view?doc=<id>.
  3. The document viewer (/app/doc/view) serves page images, not text. Its page carries a documentToken and
     /app/ImageProvider.ashx?action=getPage&documentToken=<token>&pageID=<n>&... answers a JPEG of the page for an anonymous session, so a
     permit is read by downloading the page images of its first pages and running tesseract on them. The "Download Document" button asks
     for a Google reCAPTCHA, so the PDF itself is a human step; the page images are not. Page text from the scan is rough: numbers and
     equipment tables can be wrong, so every value is checked on the page image at the citable address before it is staged.
  4. Statewide lists: the quarterly "Air Permits Issued" workbooks (/assets/docs/Air/PermitsIssuedByCalendarQuarter/<q>Q_<yy>.xlsx, one row
     per action with AI number, name, parish, permit type, permit number, activity number and decision date) and the public notice table
     at https://www.deq.louisiana.gov/public-notices (the notice feed: only permits that go to public notice).

Steps:
  1. Read the notice table and the quarterly workbooks (2024 on).
  2. For each GEM plant, phrase-search the AI lookup by each name term, keep the facilities whose name or alternate name matches the plant's
     pattern, list the permit documents of each (document search, type Permits), and read the first pages of the newest final permits and
     applications (--docs per plant, --pages per document).
  3. Sweep the AI lookup for data center, hyperscale and compute names, and add every power or data center facility from the workbooks and
     notices that matches no GEM plant; list the newest permit documents of each.
  4. Write one index per plant under scopes/us-la/work/permits/, _unmatched.md, _notices.md, _data_center_sweep.md, the raw JSON
     (raw.json, so --rebuild runs with no network) and, under batches/us-la/harvest/, facilities.json and harvest_summary.md.

Offline: `python scopes/us-la/harvest_permits.py --rebuild` rewrites every index from raw.json and the saved page texts.

Never cites anything; the document addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import la_lib as lib  # noqa: E402
from harvest_lib import (REPO, SIZE, DOCKET_MAKER, clean, clean_ws, get, harvest_out, log_download,  # noqa: E402
                         pick, report_failure)

SCOPE = "us-la"
STATE = "Louisiana"
EDMS = "https://edms.deq.louisiana.gov/edmsv2"
VIEW = "https://edms.deq.louisiana.gov/app/doc/view?doc={}"
IMAGE = ("https://edms.deq.louisiana.gov/app/ImageProvider.ashx?action=getPage&documentToken={tok}&pageID={n}&revisionId=0&fileTypeId=2"
         "&overlay=false&inverted=false&encoding=0&scaleToGray=false&rotation=0&viewPortHeight=2200&viewPortWidth=1700"
         "&scrollBarWidth=0&constraintWidth=true&constraintHeight=false")
NOTICES = "https://www.deq.louisiana.gov/public-notices"
ISSUED_PAGE = "https://www.deq.louisiana.gov/page/permits-issued-by-calendar-quarter"
UA = {"User-Agent": lib.UA}

# Phrases searched in the AI lookup for each GEM plant (phrase search, so each is a whole phrase). The match test is la_lib.PLANT_EXTRA.
PLANT_TERMS = {
    "L100000401545": ["Acadia Energy Center", "Acadia Power Partners"],
    "L100001063931": ["Argent LNG"],
    "L100000402291": ["Arsenal Hill"],
    "L100000402452": ["Axiall Plaquemine", "Westlake Plaquemine"],
    "L100000401544": ["Bayou Cove"],
    "L100001023597": ["Leeville", "Bayou Power Station"],
    "L100000103954": ["Big Cajun"],
    "L100000103955": ["Big Cajun"],
    "L100001023566": ["Bonin"],
    "L100000103957": ["Brame Energy Center", "Rodemacher"],
    "L100001048547": ["CP2 LNG", "CP2"],
    "L100001063643": ["Calcasieu Pass", "CP Express"],
    "L100000401912": ["Calcasieu Power", "Calcasieu Generating"],
    "L100000402524": ["Carville Energy"],
    "L100001080974": ["Clean Hydrogen Works"],
    "L100001063923": ["Commonwealth LNG"],
    "L100000401822": ["Coughlin"],
    "L100000409213": ["Hunter Power", "DG Hunter"],
    "L100000402486": ["Dow St Charles", "St Charles Operations"],
    "L100000402440": ["ExxonMobil Baton Rouge"],
    "L100001043010": ["ExxonMobil NextEra", "Exxon NextEra"],
    "L100001042995": ["Franklin Farms"],
    "L100000408059": ["G2 LNG", "G2 Net-Zero"],
    "L100000402457": ["Air Liquide Geismar", "Geismar Utility"],
    "L100000407447": ["Port Hudson"],
    "L100001063919": ["Gulfstream LNG"],
    "L100000402040": ["Hargis-Hebert", "Hargis Hebert"],
    "L100000402293": ["Lamar Stall", "Stall Unit"],
    "L100000407863": ["Magnolia Power", "Kindle Energy", "Camellia Power"],
    "L100000402056": ["Louisiana Energy and Power Authority", "LEPA"],
    "L100000402498": ["LaO Energy"],
    "L100000402415": ["Lake Charles Power"],
    "L100000402295": ["Lieberman"],
    "L100000401913": ["Little Gypsy"],
    "L100000407424": ["Louisiana 1", "Louisiana One"],
    "L100000401914": ["Louisiana 2", "Louisiana Two"],
    "L100000407423": ["Mansfield Mill"],
    "L100000402420": ["New Orleans Power Station"],
    "L100000401915": ["Nine Mile Point"],
    "L100000401556": ["Ouachita Power", "Ouachita Generating"],
    "L100000402491": ["PPG Powerhouse", "Westlake US 2"],
    "L100000401916": ["Perryville"],
    "L100000402525": ["Plaquemine Cogeneration", "Dow Plaquemine"],
    "L100001063717": ["Plaquemines LNG", "Venture Global Plaquemines"],
    "L100001083552": ["Pointe Coupee Power", "Pointe Coupee Generating"],
    "L100000401681": ["RS Cogeneration"],
    "L100001083551": ["Richland Parish Power", "Richland Parish Data Center", "Hyperion"],
    "L100000103958": ["Nelson Plant", "Roy S Nelson"],
    "L100001063737": ["Sabine Pass"],
    "L100000401918": ["St Charles Power"],
    "L100000401919": ["Sterlington"],
    "L100000402041": ["Labbe"],
    "L100000402516": ["Taft Cogeneration"],
    "L100000401823": ["Teche Power"],
    "L100000407372": ["Washington Parish Energy"],
    "L100000401920": ["Waterford"],
    "L100001080978": ["Westlake Advanced Power"],
    "L100001064065": ["Woodside Louisiana LNG", "Driftwood"],
}
# Statewide sweeps of the AI lookup for sites GEM may lack. Each is a phrase.
DC_TERMS = ["data center", "datacenter", "data centre", "hyperscale", "Hyperion", "Meta Platforms", "QTS", "CyrusOne", "Amazon Data", "AWS",
            "Google", "Microsoft", "Compass Datacenters", "Aligned", "Vantage", "Switch", "Crusoe", "Stargate", "compute", "bitcoin", "crypto"]
POWER_TERMS = ["power station", "power plant", "generating station", "energy center", "cogeneration", "peaking", "combined cycle", "LNG",
               "liquefaction", "turbine", "generation facility"]
POWER_NAME = re.compile(r"power|electric|generat|energy|turbine|cogen|data ?cent|datacent|compute|bitcoin|crypto|hyperscal|peaking|"
                        r"combined cycle|entergy|cleco|swepco|lng|liquefaction|fuel cell|\bbloom\b|\bmeta\b|hyperion|\bqts\b|cyrusone|google|"
                        r"microsoft|amazon|\baws\b|aligned|vantage|crusoe|stargate", re.I)
POWER_TYPE = re.compile(r"electric|4911|power", re.I)
EQUIPMENT = re.compile(r"turbine|\bct\b|engine|rice\b|generat|\bgen\b|boiler|duct burner|hrsg|combined cycle|simple cycle|peaking|diesel|"
                       r"reciprocating|genset|EQT\s?\d+|emission point", re.I)
LOCATION = re.compile(r"latitude|longitude|\blat\b|\blong\b|\bUTM\b|located (at|in|on|near|approximately)|physical address|parish,? louisiana|"
                      r", LA 7\d{4}", re.I)
PROJECT = re.compile(r"proposes|propose to|will consist|project (is|will|consists)|construction of|to construct|new (electric|power|generat)|"
                     r"install(ation)? of|combined cycle|authorization to construct", re.I)
DOC_SCORE = {"final permit": 4, "statement of basis": 3, "application": 3, "draft permit": 2, "technical review": 2, "permit": 1}


def log(msg):
    print(msg, flush=True)


def slug(s):
    return lib.slug(s)


# ---------------------------------------------------------------- network ---

def post_json(path, body, tries=3):
    """One JSON POST to the EDMS site; None (and a give-up record) after three failures."""
    last = ""
    for i in range(tries):
        try:
            r = requests.post(EDMS + path, json=body, headers=UA, timeout=120)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(2 * (i + 1))
    report_failure(EDMS + path, "000", f"POST failed {tries} times: {last}")
    return None


def ai_search(phrase, rows=200):
    """AI facility rows for one phrase (quoted, so the whole phrase must match), up to `rows`."""
    kw = phrase if phrase.startswith('"') else f'"{phrase}"'
    out, start = [], 0
    while True:
        d = post_json("/aiSearch/filter", {"filter": {"keywordSearchType": "Name", "keyword": kw, "fuzzyMatch": False, "exactMatch": False},
                                          "rows": min(rows, 200), "start": start, "skip": start})
        if not d:
            break
        out += d.get("data") or []
        if len(out) >= int(d.get("total") or 0) or len(out) >= rows or not d.get("data"):
            break
        start = len(out)
    return out


def doc_filter(ai, types=("Permits",), rows=100, subtypes=(), medias=()):
    """The document-search body of the Advanced Search page for one AI number."""
    f = {"numberOfRecordsPerPage": 25, "skip": 0, "totalCount": 0, "filters": [], "aiInformation": str(ai), "documentIds": [],
         "documentDateRange": {}, "descriptionMode": "Exact", "descriptionFuzzy": False, "entryDateRange": {}, "batchNames": [],
         "documentClass": "", "submittalIds": [], "schemeId": 0, "schemeName": "", "keywords": [], "contentSearchMode": "Exact",
         "keywordValues": [], "udlKeywordFilter": []}
    r = {"documentDates": [], "functions": [], "medias": list(medias), "documentTypes": list(types), "documentSubtypes": list(subtypes),
         "ais": [], "activities": [], "classifications": [], "pwsids": []}
    return {"filter": f, "refinerFilter": r, "start": 0, "rows": rows, "sort": "documentDate", "asc": False, "highlight": False}


def doc_search(ai, types=("Permits",), rows=100, medias=()):
    d = post_json("/documentSearch/filter", doc_filter(ai, types, rows, medias=medias))
    return (d or {}).get("data") or [], int((d or {}).get("total") or 0)


# ---------------------------------------------------------------- parsers ---

def slim_ai(r):
    return {"ai": str(r.get("id")), "name": r.get("name") or "", "alt_names": r.get("alternateNames") or [],
            "alt_ids": r.get("alternateIds") or [], "address": clean_ws((r.get("physicalAddress") or "").replace("\n", " ")),
            "mailing": clean_ws((r.get("mailingAddress") or "").replace("\n", " ")), "type": r.get("typeName") or "",
            "region": r.get("region") or "", "parish": r.get("parish") or "", "city": r.get("city") or "",
            "lat": r.get("latitude"), "lon": r.get("longitude")}


def slim_doc(r):
    return {"id": r.get("id"), "date": (r.get("documentDate") or "")[:10], "type": r.get("documentType") or "",
            "subtype": r.get("documentSubtype") or "", "description": clean_ws(r.get("description") or "")[:240],
            "pages": r.get("pages") or 0, "media": ", ".join(r.get("media") or []), "function": r.get("function") or "",
            "url": VIEW.format(r.get("id"))}


def parse_notices(html):
    """Rows of the LDEQ public notice table: company, AI, activity, permit number, subject, media, dates and the attachment links."""
    rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 10:
            continue
        cells = [clean_ws(clean(t)) for t in tds]
        ai = re.search(r"AI\s*(\d+)", cells[1])
        links = re.findall(r'href="(https://edms\.deq\.louisiana\.gov/app/doc/view\?doc=\d+[^"]*)"', tr)
        rows.append({"company": cells[0], "ai": ai.group(1) if ai else "", "activity": cells[2], "permit": cells[3], "subject": cells[4],
                     "media": cells[5], "published": cells[6], "deadline": cells[7], "hearing": cells[8], "issued": cells[9],
                     "docs": links})
    return rows


def attach_notice_docs(html, rows):
    """The notice table keeps each row's attachments in a hidden block (aria-controls="attachments-N"); add their links to the rows."""
    blocks = dict(re.findall(r'id="attachments-(\d+)"(.*?)(?=id="attachments-\d+"|$)', html, re.S))
    for tr, row in zip([t for t in re.findall(r"<tr>(.*?)</tr>", html, re.S) if t.count("<td") >= 10], rows):
        m = re.search(r'aria-controls="attachments-(\d+)"', tr)
        if m and m.group(1) in blocks:
            for u in re.findall(r'href="(https://edms\.deq\.louisiana\.gov/app/doc/view\?doc=\d+[^"]*)"', blocks[m.group(1)]):
                if u not in row["docs"]:
                    row["docs"].append(u)
    return rows


def parse_issued_xlsx(data, source=""):
    """Rows of one quarterly 'Air Permits Issued' workbook (bytes)."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    out = []
    for ws in wb:
        head = None
        for row in ws.iter_rows(values_only=True):
            if head is None:
                if row and row[0] and "AI" in str(row[0]):
                    head = [str(c or "").strip() for c in row]
                continue
            if not row or row[0] in (None, ""):
                continue
            d = dict(zip(head, row))
            when = d.get("Issue Final Decision")
            out.append({"ai": str(d.get("AI Number") or "").strip(), "name": str(d.get("AI Name") or "").strip(),
                        "parish": str(d.get("Parish") or "").strip(), "type": str(d.get("Permit Type") or "").strip(),
                        "permit": str(d.get("Permit Number") or "").strip(), "activity": str(d.get("Activity Number") or "").strip(),
                        "issued": when.strftime("%Y-%m-%d") if hasattr(when, "strftime") else str(when or ""), "source": source})
    return out


def issued_links(html):
    """(label, url) of the quarterly workbooks the page links, 2024 and later, each address once."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"]+\.xlsx)"[^>]*>(.*?)</a>', html, re.S):
        m = re.search(r"([1-4])Q_(\d\d)", href)
        if not m or int(m.group(2)) < 24 or href in seen:
            continue
        seen.add(href)
        url = href if href.startswith("http") else "https://www.deq.louisiana.gov" + href
        out.append((f"{m.group(1)}Q 20{m.group(2)}", url))
    return out


def is_power(name, ptype=""):
    return bool(POWER_NAME.search(name or "")) or bool(POWER_TYPE.search(ptype or ""))


# ----------------------------------------------------------- reading scans ---

def pdf_like_facts(text):
    return {"project": pick(text, PROJECT, 6), "equipment": pick(text, EQUIPMENT, 10), "makers": pick(text, DOCKET_MAKER, 8),
            "sizes": pick(text, SIZE, 10), "location": pick(text, LOCATION, 6)}


def read_scan(doc_id, pages, folder, max_pages=12):
    """Download the first `max_pages` page images of one EDMS document and run tesseract on them. Returns (text, state). The text is
    cached as <folder>/<doc id>.txt (and logged); the images are deleted after reading."""
    folder.mkdir(parents=True, exist_ok=True)
    txt = folder / f"{doc_id}.txt"
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read (saved text)"
    if not shutil.which("tesseract"):
        return "", "tesseract is not installed"
    s = requests.Session()
    s.headers.update(UA)
    try:
        page = s.get(VIEW.format(doc_id), timeout=120).text
    except requests.RequestException as e:
        return "", f"viewer page not read ({type(e).__name__})"
    tok = re.search(r'documentToken":"([a-f0-9-]+)', page)
    if not tok:
        return "", "viewer page held no document token"
    n_pages = min(int(pages or max_pages), max_pages)
    parts, tmp = [], Path(tempfile.mkdtemp(prefix="ldeq_", dir=str(folder)))
    try:
        for n in range(n_pages):
            try:
                r = s.get(IMAGE.format(tok=tok.group(1), n=n), timeout=180)
            except requests.RequestException:
                break
            if r.status_code != 200 or len(r.content) < 3000:  # a 1x1 image means no such page
                break
            img = tmp / f"p{n}.jpg"
            img.write_bytes(r.content)
            out = subprocess.run(["tesseract", str(img), "-", "--psm", "4"], capture_output=True, text=True, timeout=240).stdout
            parts.append(f"[page {n + 1}]\n{out}")
    except (subprocess.SubprocessError, OSError) as e:
        return "", f"tesseract failed ({type(e).__name__})"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    text = "\n".join(parts)
    if text.strip():
        txt.write_text(text, encoding="utf-8")
        log_download(txt, VIEW.format(doc_id), f"harvest_permits: tesseract text of the first {len(parts)} page images")
    return text, (f"read {len(parts)} of {pages or '?'} pages by scan text" if text.strip() else "no page images came back")


def pick_docs(docs, limit):
    """The most useful permit documents: final permits, statements of basis and applications, newest first."""
    def score(d):
        sub = (d.get("subtype") or "").lower()
        return max([v for k, v in DOC_SCORE.items() if k in sub] or [0])
    ranked = sorted((d for d in docs if score(d) >= 2), key=lambda d: (-score(d), d["date"] and -int(d["date"].replace("-", "")) or 0))
    # keep the newest of each score band so a final permit and a newer application both show up
    out, seen = [], set()
    for d in sorted(ranked, key=lambda d: d["date"], reverse=True):
        key = (score(d), d["subtype"])
        if key in seen and len(out) >= 2:
            continue
        seen.add(key)
        out.append(d)
        if len(out) >= limit:
            break
    return out


# ----------------------------------------------------------------- plants ---

def match_plant(pid, ai_row, pats):
    blob = " ".join([ai_row.get("name", "")] + list(ai_row.get("alt_names") or [])).lower()
    return any(re.search(p, blob, re.I) for p in pats.get(pid, []))


def facility_dict(ai_row, docs, permits=(), source="EDMS"):
    permit_nums = sorted({p["permit"] for p in permits if p.get("permit") and p["permit"] != "-"})
    return {"key": f"ai-{ai_row['ai']}", "name": ai_row["name"], "source": source, "company": "", "county": ai_row.get("parish", ""),
            "city": ai_row.get("city", ""), "address": ai_row.get("address", ""), "codes": [], "ai": ai_row["ai"],
            "permits": [{"number": n, "type": next((p.get("type", "") for p in permits if p.get("permit") == n), ""), "status": "issued"}
                        for n in permit_nums],
            "docs": [{"name": f"{d.get('subtype') or d.get('type')} {d.get('description', '')[:60]}".strip(), "url": d["url"], "date": d["date"]}
                     for d in docs], "activities": sorted({p["activity"] for p in permits if p.get("activity")})}


def write_index(path, plant, ais, docs_by_ai, read, notices, issued):
    L = [f"# Louisiana air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the LDEQ EDMS agency interest lookup and document search, the quarterly Air Permits Issued workbooks and the public notice "
         "table. Every document address below opens the page viewer and is citable as it stands (a Wayback copy is not needed). The page text "
         "below comes from a scan read by tesseract and can be wrong; check each value on the page image.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {plant['status']}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not ais and not notices and not issued:
        L += ["Nothing matched this plant by name in the agency interest lookup, the quarterly workbooks or the notice table. That does not "
              "mean it has no permit. Search _unmatched.md by parish and owner, then the facility under the owner's or the developer's "
              "name, then ask LDEQ Public Records for the file.", ""]
    for a in ais:
        L += [f"## AI {a['ai']}: {a['name']}", f"- Address: {a['address'] or 'not shown'}; parish {a['parish'] or 'not shown'}; "
              f"point {a.get('lat')}, {a.get('lon')}; region {a['region']}; type {a['type']}",
              f"- Other names: {'; '.join(a['alt_names'][:6]) or 'none'}; other ids: {', '.join(a['alt_ids'][:8]) or 'none'}",
              f"- All permit documents in EDMS: https://edms.deq.louisiana.gov/edmsv2/advanced-search (type the AI number {a['ai']})"]
        for d in docs_by_ai.get(a["ai"], [])[:40]:
            L.append(f"- {d['date']} {d['type']} / {d['subtype'] or 'no subtype'}, {d['pages']} pages: {d['description']}. {d['url']}")
        L.append("")
    for r in issued:
        L.append(f"- Quarterly workbook {r['source']}: {r['name']} (AI {r['ai']}), {r['type']}, permit {r['permit']}, activity {r['activity']}, "
                 f"decision {r['issued']}")
    for n in notices:
        L.append(f"- Public notice: {n['company']} (AI {n['ai']}), {n['subject']}, permit {n['permit']}, activity {n['activity']}, published "
                 f"{n['published']}, comments until {n['deadline']}; documents {', '.join(n['docs']) or 'none listed'}")
    for doc_id, r in read.items():
        if any(str(d["id"]) == str(doc_id) for ds in docs_by_ai.values() for d in ds):
            L += ["", f"### Scan text of document {doc_id} ({r['state']})", f"Address: {VIEW.format(doc_id)}"]
            for k, v in (r.get("facts") or {}).items():
                L += [f"- {k}: {x}" for x in v]
            L.append(f"Saved text: {r.get('file', '')}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def collect(args, plants, pats, out_dir):
    """The network pass: everything that goes into raw.json."""
    raw = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "ai_by_plant": {}, "docs": {}, "notices": [], "issued": [], "sweep": {},
           "read": {}}
    page = get(NOTICES, timeout=120)
    raw["notices"] = attach_notice_docs(page.text, parse_notices(page.text)) if page.status == "200" else []
    log(f"public notices: {len(raw['notices'])} rows")
    idx = get(ISSUED_PAGE, timeout=120)
    for label, url in (issued_links(idx.text) if idx.status == "200" else []):
        try:
            r = requests.get(url, headers=UA, timeout=120)
        except requests.RequestException:
            continue
        if r.status_code == 200 and r.content[:2] == b"PK":
            f = out_dir / "issued" / Path(url).name
            f.parent.mkdir(exist_ok=True)
            f.write_bytes(r.content)
            log_download(f, url, "harvest_permits: quarterly Air Permits Issued workbook")
            raw["issued"] += parse_issued_xlsx(r.content, label)
    log(f"quarterly workbooks: {len(raw['issued'])} rows")
    for p in plants:
        found = {}
        for term in PLANT_TERMS.get(p["id"], [p["name"]]):
            for a in ai_search(term):
                s = slim_ai(a)
                if match_plant(p["id"], s, pats):
                    found[s["ai"]] = s
        raw["ai_by_plant"][p["id"]] = list(found.values())[:12]
        for ai in raw["ai_by_plant"][p["id"]]:
            if ai["ai"] not in raw["docs"]:
                rows, total = doc_search(ai["ai"], medias=("Air Quality",))
                raw["docs"][ai["ai"]] = [slim_doc(r) for r in rows]
        log(f"searched {p['name']}: {len(raw['ai_by_plant'][p['id']])} facilities")
    # statewide data center and power sweep of the AI lookup
    matched_ai = {a["ai"] for v in raw["ai_by_plant"].values() for a in v}
    for term in DC_TERMS + POWER_TERMS:
        for a in ai_search(term, rows=200):
            s = slim_ai(a)
            if s["ai"] not in matched_ai and is_power(s["name"], ""):
                raw["sweep"].setdefault(s["ai"], {**s, "terms": []})["terms"].append(term)
    for r in raw["issued"] + raw["notices"]:
        nm = r.get("name") or r.get("company") or ""
        if r["ai"] and r["ai"] not in matched_ai and r["ai"] not in raw["sweep"] and is_power(nm, r.get("type", "")):
            raw["sweep"][r["ai"]] = {"ai": r["ai"], "name": nm, "alt_names": [], "alt_ids": [], "address": "", "mailing": "", "type": "",
                                     "region": "", "parish": r.get("parish", ""), "city": "", "lat": None, "lon": None,
                                     "terms": ["workbook or notice"]}
    log(f"sweep: {len(raw['sweep'])} facilities outside the GEM plants")
    for ai in list(raw["sweep"])[: args.sweep_docs]:
        rows, _ = doc_search(ai, medias=("Air Quality",))
        raw["docs"][ai] = [slim_doc(r) for r in rows]
    (out_dir / "raw.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return raw


def read_documents(args, raw, out_dir):
    """Read the first pages of the newest permit documents of each matched facility; fills raw['read']."""
    folder = out_dir / "docs"
    jobs = []
    for pid, ais in raw["ai_by_plant"].items():
        pool = [d for a in ais for d in raw["docs"].get(a["ai"], [])]
        jobs += pick_docs(pool, args.docs)
    for ai in raw["sweep"]:
        sweep_name = raw["sweep"][ai]["name"]
        if re.search(r"data ?cent|datacent|hyperscal|compute|meta|hyperion|qts|cyrus|stargate", sweep_name, re.I):
            jobs += pick_docs(raw["docs"].get(ai, []), 1)
    seen = set()
    for d in jobs:
        if d["id"] in seen:
            continue
        seen.add(d["id"])
        text, state = read_scan(d["id"], d["pages"], folder, args.pages)
        raw["read"][str(d["id"])] = {"state": state, "file": str((folder / f"{d['id']}.txt").relative_to(REPO)) if text.strip() else "",
                                      "facts": pdf_like_facts(text)}
        log(f"read {d['id']} ({d['subtype']}, {d['date']}): {state}")


def build(raw, plants, pats, out_dir, hv_dir, stamp):
    """Everything derived from raw.json: indexes, _unmatched.md, _notices.md, facilities.json, harvest_summary.md. No network."""
    index = {"harvested": raw["harvested"], "plants": {}}
    matched_ai = set()
    for p in plants:
        ais = raw["ai_by_plant"].get(p["id"], [])
        ai_set = {a["ai"] for a in ais}
        matched_ai |= ai_set
        pat = pats.get(p["id"], [])
        issued = [r for r in raw["issued"] if r["ai"] in ai_set or any(re.search(x, r["name"], re.I) for x in pat)]
        notes = [n for n in raw["notices"] if n["ai"] in ai_set or any(re.search(x, n["company"], re.I) for x in pat)]
        docs_by_ai = {a["ai"]: raw["docs"].get(a["ai"], []) for a in ais}
        write_index(out_dir / f"{p['id']}.md", p, ais, docs_by_ai, raw["read"], notes, issued)
        index["plants"][p["id"]] = {"name": p["name"], "facilities": len(ais), "documents": sum(len(v) for v in docs_by_ai.values()),
                                    "issued_rows": len(issued), "notices": len(notes)}
    placeholder_notes = []
    facs = []
    L = ["# Louisiana facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only). Document addresses open the EDMS "
         "viewer and are citable as they stand.", ""]
    for ai, s in sorted(raw["sweep"].items(), key=lambda kv: kv[1]["name"].lower()):
        if ai in matched_ai:
            continue
        docs = raw["docs"].get(ai, [])
        issued = [r for r in raw["issued"] if r["ai"] == ai]
        facs.append(facility_dict(s, pick_docs(docs, 4), issued))
        L += [f"## {s['name']} (AI {ai})", f"- Parish {s['parish'] or 'not shown'}; address {s['address'] or 'not shown'}; found by "
              f"{', '.join(sorted(set(s['terms'])))}"]
        L += [f"- {d['date']} {d['type']} / {d['subtype']}, {d['pages']} pages: {d['description']}. {d['url']}" for d in docs[:8]]
        L += [f"- Workbook {r['source']}: {r['type']}, permit {r['permit']}, decision {r['issued']}" for r in issued[:4]]
        L.append("")
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# LDEQ public notices open when this harvest ran", ""]
    for n in raw["notices"]:
        flag = " (power or data center)" if is_power(n["company"]) else ""
        N.append(f"- {n['company']} (AI {n['ai']}){flag}: {n['subject']}, {n['media']}, permit {n['permit']}, published {n['published']}, "
                 f"comments until {n['deadline']}; {', '.join(n['docs']) or 'no documents listed'}")
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    I = ["# Power-like rows in the quarterly Air Permits Issued workbooks (2024 on)", ""]
    for r in sorted((r for r in raw["issued"] if is_power(r["name"], r["type"]) and "Admin Amend" not in r["type"]),
                    key=lambda r: r["issued"], reverse=True):
        I.append(f"- {r['issued']} {r['name']} (AI {r['ai']}), {r['parish']}: {r['type']}, permit {r['permit']}, activity {r['activity']} "
                 f"({r['source']})")
    (out_dir / "_issued_power.md").write_text("\n".join(I) + "\n", encoding="utf-8")
    index["sweep"] = sorted(raw["sweep"])
    index["notices"] = len(raw["notices"])
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    matched_facs = []
    for p in plants:
        for a in raw["ai_by_plant"].get(p["id"], []):
            matched_facs.append(facility_dict(a, pick_docs(raw["docs"].get(a["ai"], []), 4),
                                              [r for r in raw["issued"] if r["ai"] == a["ai"]]))
    lib.write_facilities(hv_dir, matched_facs, facs, "LDEQ EDMS agency interest lookup and document search, quarterly Air Permits Issued "
                         "workbooks, public notice table", {"plants": index["plants"]})
    S = [f"# Louisiana air permit harvest, {stamp}", "",
         f"Public notices: {len(raw['notices'])}. Workbook rows: {len(raw['issued'])}. Plants: {len(plants)}. Facilities outside the GEM "
         f"plants: {len(facs)}.", "", "Document text comes from page images read by tesseract; the PDF download needs a captcha.", "",
         "## Matches per GEM plant", ""]
    S += [f"- {v['name']} ({k}): {v['facilities']} facilities, {v['documents']} documents, {v['issued_rows']} workbook rows, "
          f"{v['notices']} notices" for k, v in index["plants"].items()]
    (hv_dir / "harvest_summary.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--docs", type=int, default=3, help="permit documents read per facility group (newest final permits and applications)")
    ap.add_argument("--pages", type=int, default=12, help="pages read per document")
    ap.add_argument("--sweep-docs", type=int, default=150, help="statewide sweep facilities whose permit documents are listed")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no page images")
    ap.add_argument("--rebuild", action="store_true", help="rewrite every index from raw.json, no network")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    hv_dir.mkdir(parents=True, exist_ok=True)
    plants = [p for p in lib.load_plants(STATE) if not lib.PLACEHOLDER.search(p["name"])]
    if args.plants:
        plants = [p for p in plants if p["id"] in set(args.plants.split(","))]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    stamp = time.strftime("%Y-%m-%d")
    if args.rebuild:
        raw = json.loads((out_dir / "raw.json").read_text(encoding="utf-8"))
        for doc_id, r in raw["read"].items():
            t = out_dir / "docs" / f"{doc_id}.txt"
            if t.exists():
                r["facts"] = pdf_like_facts(t.read_text(encoding="utf-8", errors="replace"))
    else:
        raw = collect(args, plants, pats, out_dir)
        if not args.no_docs:
            read_documents(args, raw, out_dir)
            (out_dir / "raw.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")
    idx = build(raw, plants, pats, out_dir, hv_dir, stamp)
    log(f"done: {len(idx['plants'])} plants, {len(idx['sweep'])} facilities outside the plants")


if __name__ == "__main__":
    main()
