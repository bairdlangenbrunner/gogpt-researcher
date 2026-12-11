"""
Harvest Missouri air permit records before a research sweep (scope us-mo).

Missouri has one air permit authority, the Department of Natural Resources Air Pollution Control Program, and its
public record is three server-rendered Drupal lists that answer a plain GET with no login (probed 2026-12-10):

  Issued permits   https://dnr.mo.gov/air/business-industry/permits/issued   every construction and operating permit
                   since 1996 (about 9,000 rows, 40 a page). Columns: facility ("<name>, <permit number>", a link to
                   /air/business-industry/air-permits/<slug>), site ID (<county number>-<site number>, for example
                   147-0052), city and county, permit type (Construction Permit: De Minimis, Minor or Major, Operating
                   Permit: Part 70 or Intermediate, Temporary, Portable Plant, No Permit Required), permit number and date
                   issued. Query string: combine=<words in the facility name>, order=field_date_issued, sort=desc, page=<n>.
  Pending permits https://dnr.mo.gov/air/business-industry/permits/pending   every application the program has deemed
                   administratively complete and not yet closed (about 350 rows). The application number links to
                   /document-search/<slug>, a node whose iframe carries the application PDF (data-src). A pending project
                   is how a new plant or engine fleet shows up months before any permit: White Cloud Generating (2026-06-032),
                   Mullin Creek (2025-...), Turney (052025-007), Amazon Data Center New Florence and Project Spade New
                   Florence are all listed here before or beside their permit.
  Public notices   https://dnr.mo.gov/air/what-were-doing/public-notices   open comment periods and hearings (draft permits
                   go out for 40 days for construction and 30 days for operating permits).

A permit page (/air/business-industry/air-permits/<slug>) carries the permit PDF as the iframe's data-src, an address under
dnr.mo.gov/sites/dnr/files/vfc/<year>/<month>/main/ that is citable as it stands. EPA ECHO (cross-check only) is read for
Missouri electric services (SIC 4911). The St. Louis area is also covered by this program (the City of St. Louis and St. Louis
County have no separate air agency for these sources); Kansas City, Missouri's air program issues no permits of its own for
stationary sources of this kind (the Kansas City Health Department monitors only).

Steps:
  1. Walk the issued list newest first back to --since (default 2023-01-01) and the whole pending list, and search both lists
     by every word in SEARCH_TERMS (owners, plant names and data center words, newest first, up to --pages pages each).
  2. Match each facility to the scope's GEM plants by DNR site ID or name (PLANTS below) and list every power-like or data
     center facility that matches no plant (POWER_NAME, DC_NAME).
  3. Open the newest permits of each matched facility, each pending application and the newest permits of the unmatched
     data center and power facilities, download the PDFs and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-mo/work/permits/<plant_id>.md (one index per plant), _unmatched.md, _notices.md, index.json and
     batches/us-mo/harvest/facilities.json, the list data_center_fleets.py and build_state_brief.py read.

Offline: `python scopes/us-mo/harvest_permits.py --rebuild` rebuilds the files from the saved row lists under
scopes/us-mo/work/permits/rows.json and the saved texts, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote_plus, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, REPO, SIZE, clean, clean_ws, get, harvest_out, log_download, pick, report_failure)  # noqa: E402

SCOPE = "us-mo"
DNR = "https://dnr.mo.gov"
LISTS = {"issued": DNR + "/air/business-industry/permits/issued", "pending": DNR + "/air/business-industry/permits/pending"}
ORDER = {"issued": "field_date_issued", "pending": "field_permit_application_submit"}
NOTICES = DNR + "/air/what-were-doing/public-notices"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# GEM plant -> DNR site IDs (read from the issued and pending lists on 2026-12-10) and a name pattern. Plan placeholders
# (Ameren 2023 IRP power station N, Evergy Metro 2025 IRP power station N, Liberty 2025 IRP power station 2, City Utilities
# 2025 IRP power station) have no site and are matched by the sweep and the leads, never here.
PLANTS = {
    "L100001088998": {"sites": ["139-0055"], "rx": r"amazon data center|amazon data services"},
    "L100000402335": {"sites": ["007-0053"], "rx": r"audrain (energy|power|generating)"},
    "L100001047875": {"sites": ["099-0180"], "rx": r"big hollow"},
    "L100000104014": {"sites": ["095-0050"], "rx": r"blue valley (power|plant|station)|independence power.{0,20}blue valley"},
    "L100001088986": {"sites": [], "rx": r"buchanan bluffs|frazier"},
    "L100001023661": {"sites": ["189-0010"], "rx": r"castle bluff|meramec (energy|power|plant)"},
    "L100000401549": {"sites": [], "rx": r"dogwood"},
    "L100000401905": {"sites": ["097-0062"], "rx": r"empire district-sarcoxie|empire energy center|riverton"},
    "L100000401725": {"sites": [], "rx": r"essex (power|plant)|aeci.{0,3}essex"},
    "L100000409240": {"sites": [], "rx": r"fairgrounds"},
    "L100000402030": {"sites": ["095-0139"], "rx": r"greenwood (generating|power|energy)|light.{0,10}greenwood"},
    "L100000104016": {"sites": ["095-0022"], "rx": r"hawthorn (generating|power|station)|hawthorne"},
    "L100000401726": {"sites": ["101-0051"], "rx": r"holden (power|energy)|aeci.{0,4}holden"},
    "L100000104019": {"sites": ["077-0005"], "rx": r"james river"},
    "L100000104029": {"sites": ["077-0039"], "rx": r"twitty (energy|power)|john twitty"},
    "L100000104021": {"sites": ["021-0004"], "rx": r"lake road"},
    "L100000401817": {"sites": [], "rx": r"mccartney"},
    "L100000104022": {"sites": ["189-0010"], "rx": r"meramec (energy|power|plant)"},
    "L100000409232": {"sites": ["007-0012"], "rx": r"mexico combustion|ameren missouri.{0,3}mexico"},
    "L100000409231": {"sites": [], "rx": r"ameren.{0,12}moberly|moberly (power|combustion|energy)"},
    "L100000409230": {"sites": ["051-0008"], "rx": r"moreau"},
    "L100001042998": {"sites": ["147-0051"], "rx": r"mullin creek"},
    "L100000401727": {"sites": ["147-0032"], "rx": r"nodaway power"},
    "L100000409246": {"sites": ["095-0023"], "rx": r"northeast generating"},
    "L100000402339": {"sites": [], "rx": r"peno creek"},
    "L100000402032": {"sites": [], "rx": r"ralph green"},
    "L100000402033": {"sites": ["037-0063"], "rx": r"south harper"},
    "L100000401728": {"sites": ["069-0066"], "rx": r"st\.? francis power|st francis power"},
    "L100000401555": {"sites": ["097-0104"], "rx": r"state ?line"},
    "L100001023583": {"sites": ["049-0034"], "rx": r"turney (energy|power)"},
    "L100001047876": {"sites": ["183-0001"], "rx": r"sioux (energy|plant|power|combined)|ameren.{0,20}sioux|aeren.{0,20}sioux"},
    "L100001088958": {"sites": ["147-0052"], "rx": r"white cloud"},
}
SEARCH_TERMS = ["Ameren", "Union Electric", "Evergy", "Kansas City Power", "Empire District", "Liberty", "Associated Electric", "AECI",
                "City Utilities", "Independence Power", "Missouri Joint", "MJMEUC", "MPUA", "Sikeston", "Chillicothe", "Higginsville",
                "Castle Bluff", "Big Hollow", "White Cloud", "Mullin Creek", "Turney", "Sioux", "Blue Valley", "McCartney", "Power Plant",
                "Generating", "Generation", "Energy Center", "Power Station", "Cogeneration", "Peaking", "Data Center", "Datacenter", "Amazon",
                "Google", "Meta ", "Microsoft", "QTS", "Diode", "Project Spade", "Airworld", "Blitz", "Cloud", "Compute", "Cyrus", "Vantage",
                "Stack", "Aligned", "TierPoint", "Panda", "Crypto", "Bitcoin", "Hosting"]
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|hyperscale|compute|server farm|hosting|project spade|airworld|blitz|\bqts\b|\bvantage\b|"
                     r"tierpoint|cyrusone|\baligned\b|stack infra|amazon data|\bgoogle\b|microsoft|\bmeta\b|diode|equinix|digital realty|\bswitch\b", re.I)
POWER_NAME = re.compile(r"power (plant|station|company|partners)|energy center|generating (station|plant)|generation|cogen|peak|turbine|electric (utilit|power|coop)|"
                        r"municipal (utilit|power|light)|utilities|\bAECI\b|associated electric|\bMJMEUC\b|\bMPUA\b|evergy|ameren|empire district|"
                        r"liberty (utilities|empire)|city utilities|kansas city power|independence power", re.I)
NOISE = re.compile(r"solar|landfill gas|quarry|asphalt|concrete|aggregate|stone|ready mix|lime|cement|school|hospital|prison|grain|elevator|"
                   r"ethanol|poultry|packing|mill\b|substation|water treatment|wastewater|pipeline|compressor", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|megawatt|\bMW\b|kilowatt|\bkW\b|"
                       r"MMBtu|horsepower|\bhp\b|emergency", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


def iso(s):
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""


# ---------------------------------------------------------------- parsers ---

def parse_list(html, kind):
    """Rows of the issued or pending list: facility, permit number, site ID, city, county, type, date and the page address.
    The facility text is "<name>, <permit number>"; the name is what is left of the last comma."""
    out = []
    body = html[html.find("<tbody>"):] if "<tbody>" in html else html
    for tr in re.findall(r"<tr>(.*?)</tr>", body, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 6:
            continue
        title_cell, site, loc, ptype, num_cell, date_cell = tds[:6]
        title = clean_ws(clean(title_cell))
        name, _, tail = title.rpartition(", ")
        a_title = re.search(r'href="([^"]+)"', title_cell)
        a_num = re.search(r'href="([^"]+)"', num_cell)
        href = (a_title or a_num).group(1) if (a_title or a_num) else ""
        parts = [clean_ws(clean(x)) for x in re.split(r"<br\s*/?>", loc)]
        dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', date_cell)
        out.append({"kind": kind, "facility": name or title, "number": tail if re.fullmatch(r"[A-Za-z0-9./ -]{3,30}", tail or "") else clean_ws(clean(num_cell)), "site": clean_ws(clean(site)),
                    "city": (parts[0] if parts else "").strip(" ,"), "county": (parts[1] if len(parts) > 1 else "").strip(),
                    "type": clean_ws(clean(ptype)), "date": dt.group(1) if dt else iso(clean(date_cell)),
                    "page": urljoin(DNR, href.replace("&amp;", "&")) if href else ""})
    return out


def parse_pdf_link(html):
    """The permit or application PDF address of a permit or document-search page (the iframe's data-src), or ''."""
    m = re.search(r'data-src="(https://dnr\.mo\.gov/sites/dnr/files/[^"]+\.pdf)"', html, re.I)
    if m:
        return m.group(1)
    m = re.search(r"viewer\.html\?file=([^\"#&]+)", html)
    from urllib.parse import unquote
    return unquote(m.group(1)) if m else ""


def parse_notices(html):
    """Rows of the public notices list: title, link, topic, county, start and end of the comment period."""
    out = []
    body = html[html.find("<tbody>"):] if "<tbody>" in html else html
    for tr in re.findall(r"<tr>(.*?)</tr>", body, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 5:
            continue
        a = re.search(r'href="([^"]+)"', tds[0])
        out.append({"title": clean_ws(clean(tds[0]))[:300], "url": urljoin(DNR, a.group(1)) if a else "", "topic": clean_ws(clean(tds[1])),
                    "county": clean_ws(clean(tds[2])), "start": clean_ws(clean(tds[3])), "end": clean_ws(clean(tds[4])),
                    "air": bool(re.search(r"air", clean(tds[0]) + clean(tds[1]), re.I))})
    return out


def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "source_id": f.get("SourceID", ""), "registry": f.get("RegistryID", ""), "programs": f.get("AIRPrograms", "")})
    return out


# ---------------------------------------------------------------- network ---

def list_url(kind, combine="", page=0):
    q = (f"?combine={quote_plus(combine)}&field_municipality_target_id&field_county_target_id=All&field_tags_target_id"
         f"&order={ORDER[kind]}&sort=desc")
    return LISTS[kind] + q + (f"&page={page}" if page else "")


def read_list(kind, combine="", since="", max_pages=300):
    """Rows of a list, newest first, stopping at the first page whose newest row is older than `since` (issued and pending lists are
    sorted by date). Returns (rows, pages read, failed)."""
    rows, failed = [], False
    for p in range(max_pages):
        page = get(list_url(kind, combine, p), timeout=120)
        if page.status != "200" or not page.text:
            failed = True
            break
        got = parse_list(page.text, kind)
        if not got:
            break
        rows += [r for r in got if not since or (r["date"] or "9999") >= since]
        if since and got and all((r["date"] or "9999") < since for r in got):
            break
        if len(got) < 40:
            break
    return rows, p + 1, failed


def pdf_text(path, first=80):
    try:
        return subprocess.run(["pdftotext", "-layout", "-l", str(first), str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def read_permit(row, folder, offline=False):
    """Open a permit or application page, download its PDF into the cache and read it. Returns a doc dict or None."""
    if not row.get("page"):
        return None
    base = slug(f"{row['site']}_{row['number']}")
    txt, pdf = folder / (base + ".txt"), folder / (base + ".pdf")
    link_f = folder / (base + ".link")
    url = link_f.read_text().strip() if link_f.exists() else ""
    if offline and not url:
        return None
    if not url:
        page = get(row["page"], timeout=120)
        url = parse_pdf_link(page.text) if page.status == "200" else ""
        if url:
            link_f.write_text(url)
    if not url:
        return {"name": f"{row['kind']} {row['number']}", "url": row["page"], "state": "page listed, no PDF link", "date": row["date"], "facts": {}}
    if txt.exists():
        text, state = txt.read_text(encoding="utf-8", errors="replace"), "read"
    else:
        if not pdf.exists():
            r = None
            for i in range(3):
                try:
                    r = requests.get(url, headers=UA, timeout=300)
                    if r.status_code == 200 and r.content[:4] == b"%PDF":
                        pdf.write_bytes(r.content)
                        log_download(pdf, url, "harvest_permits: DNR permit PDF")
                        break
                    r = None
                except requests.RequestException:
                    r = None
                time.sleep(3 * (i + 1))
            if r is None:
                report_failure(url, "000", "DNR permit PDF download failed three times")
                return {"name": f"{row['kind']} {row['number']}", "url": url, "state": "not read", "date": row["date"], "facts": {}}
        text = pdf_text(pdf)
        state = "read" if text.strip() else "saved, no text layer"
        txt.write_text(text, encoding="utf-8")
        log_download(txt, url, "harvest_permits: text of the saved PDF")
    return {"name": f"{row['type']} {row['number']} ({row['kind']})", "url": url, "state": state, "date": row["date"], "facts": doc_facts(text) if text else {}}


def read_echo():
    for _ in range(3):
        try:
            r = requests.get(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "MO", "p_sic": "4911", "p_act": "Y"},
                             headers=UA, timeout=120)
            if r.status_code == 200:
                res = r.json().get("Results") or {}
                qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
                out, pg = [], 1
                while len(out) < total and pg <= 10:
                    rows = []
                    for _ in range(5):
                        g = requests.get(ECHO + "air_rest_services.get_qid", params={"qid": qid, "pageno": pg, "output": "JSON"}, headers=UA, timeout=120)
                        rows = parse_echo(g.json()) if g.status_code == 200 else []
                        if rows:
                            break
                        time.sleep(3)
                    if not rows:
                        break
                    out += rows
                    pg += 1
                return out
        except (requests.RequestException, ValueError):
            pass
        time.sleep(4)
    report_failure(ECHO + "air_rest_services.get_facilities", "000", "ECHO facility list failed three times")
    return []


# --------------------------------------------------------------- matching ---

def load_plants(csv_path=None):
    plants, seen = [], {}
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Missouri" or r["Country/Area"] != "United States":
                continue
            p = seen.get(r["GEM location ID"])
            if not p:
                p = seen[r["GEM location ID"]] = {"id": r["GEM location ID"], "name": r["Plant name"], "city": r.get("City") or "",
                                                  "county": r.get("Local area (taluk, county)") or "", "statuses": set()}
                plants.append(p)
            p["statuses"].add(r["Status"])
    return plants


def plants_of(row):
    """GEM plant ids for a list row by site ID or name pattern. A site can serve two plants (Castle Bluff and Meramec share the
    Meramec Energy Center site 189-0010)."""
    return [pid for pid, p in PLANTS.items() if row.get("site") in p["sites"] or re.search(p["rx"], row.get("facility", ""), re.I)]


def plant_of(row):
    ids = plants_of(row)
    return ids[0] if ids else ""


def is_power(name):
    return bool(DC_NAME.search(name)) or (bool(POWER_NAME.search(name)) and not NOISE.search(name))


def group_facilities(rows):
    """{site ID or name: facility} with every row (permit or application) of the facility, newest first."""
    out = {}
    for r in rows:
        key = r["site"] or r["facility"]
        f = out.setdefault(key, {"site": r["site"], "name": r["facility"], "city": r["city"], "county": r["county"], "rows": []})
        if r["number"] not in {x["number"] for x in f["rows"]}:
            f["rows"].append(r)
    for f in out.values():
        f["rows"].sort(key=lambda x: x["date"] or "", reverse=True)
        f["name"] = re.sub(r"\s*[-,]\s*[A-Z]*[\d-]+[A-Z]?$", "", f["rows"][0]["facility"]).strip() or f["name"]
    return out


def contract(f, docs=()):
    """One facilities.json dict (the shape the other scopes write): permits, applications and documents of a facility."""
    pend = [r for r in f["rows"] if r["kind"] == "pending"]
    return {"key": f"dnr-{f['site'] or slug(f['name'])}", "name": f["name"], "source": "Missouri DNR air permit lists", "company": "", "county": f["county"],
            "city": f["city"], "address": "", "ai": f["site"], "codes": sorted({r["type"] for r in f["rows"]}),
            "permits": [{"number": r["number"], "type": r["type"], "status": f"issued {r['date']}"} for r in f["rows"] if r["kind"] == "issued"],
            "applications": [["Air", r["type"], r["number"], r["date"], "pending"] for r in pend],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs if d["state"].startswith("read")], "activities": []}


def write_index(path, plant, facs, docs, notices, echo):
    L = [f"# Missouri air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the Department of Natural Resources issued and pending air permit lists, its public notices and EPA ECHO (cross-check). "
         "Every address below is citable as it stands.", "", f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs:
        L += ["No DNR site matched this plant by site ID or name. That does not mean it has no permit. Search the issued and pending lists by the "
              "owner's parent name and read _unmatched.md for power-like facilities in the same county. A plant not built yet may hold only an application.", ""]
    for f in facs:
        L.append(f"- Site {f['site'] or 'no site ID'}: {f['name']}, {f['city']}, {f['county']} County, {len(f['rows'])} permits or applications")
        for r in f["rows"][:12]:
            L.append(f"    - {r['kind']} {r['number']}, {r['type']}, {r['date']}, {r['page']}")
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L.append(f"- Notice: {n['title']}, {n['start']} to {n['end']}, {n['url']}")
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, source ID {e['source_id']}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(rows, notices, echo, plants, out_dir, hv_dir, docs_fn=read_permit, doc_limit=4, unmatched_docs=12, stamp=None):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in docs_fn."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    facs = group_facilities(rows)
    by_plant = defaultdict(list)
    unmatched = []
    for k, f in facs.items():
        ids = plants_of({"site": f["site"], "facility": f["name"]})
        for pid in ids:
            by_plant[pid].append(f)
        if ids:
            continue
        if is_power(f["name"]):
            unmatched.append(f)
    pids = {p["id"] for p in plants}
    notes_by = defaultdict(list)
    for n in notices:
        for pid in pids:
            if re.search(PLANTS.get(pid, {"rx": "(?!)"})["rx"], n["title"], re.I):
                notes_by[pid].append(n)
    echo_by = {pid: [e for e in echo if re.search(PLANTS.get(pid, {"rx": "(?!)"})["rx"], e["name"], re.I)] for pid in pids}
    used = {id(e) for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if id(e) not in used]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rows": len(rows), "notices": len(notices), "echo_rows": len(echo), "plants": {}}
    matched_out, docs_by = [], {}
    for p in plants:
        docs = []
        for f in by_plant.get(p["id"], []):
            pend = [r for r in f["rows"] if r["kind"] == "pending"]
            issued = [r for r in f["rows"] if r["kind"] == "issued"]
            d = [x for x in (docs_fn(r, out_dir / "docs") for r in (pend + issued)[:doc_limit]) if x]
            docs_by[f["site"] or f["name"]] = d
            docs += d
            matched_out.append(contract(f, d))
        write_index(out_dir / f"{p['id']}.md", p, by_plant.get(p["id"], []), docs, notes_by[p["id"]], echo_by[p["id"]])
        index["plants"][p["id"]] = {"name": p["name"], "sites": [f["site"] for f in by_plant.get(p["id"], [])], "notices": len(notes_by[p["id"]]),
                                    "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    unmatched.sort(key=lambda f: (0 if DC_NAME.search(f["name"]) else 1, -(int((f["rows"][0]["date"] or "0").replace("-", "")))))
    for f in unmatched[:unmatched_docs]:
        docs_by[f["site"] or f["name"]] = [x for x in (docs_fn(r, out_dir / "docs") for r in f["rows"][:2]) if x]
    L = ["# Missouri facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", ""]
    for f in unmatched:
        r0 = f["rows"][0]
        L += [f"- {f['name']} (site {f['site'] or 'none'}, {f['city']}, {f['county']} County): {len(f['rows'])} permits or applications, newest {r0['kind']} {r0['number']} "
              f"{r0['type']} {r0['date']} {r0['page']}"]
        for d in docs_by.get(f["site"] or f["name"], []):
            L.append(f"    - Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"        - {k}: {x}" for x in v[:4]]
    L += ["", "## ECHO electric power facilities (cross-check) with no GEM plant matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, source ID {e['source_id']}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Missouri air permit public notices", "", "Open comment periods and hearings on the DNR public notices list.", ""]
    N += [f"- {n['start']} to {n['end']}: {n['title']} ({n['county']}) {n['url']}" for n in notices if n["air"]] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["site"] or f["name"] for f in unmatched]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract(f, docs_by.get(f["site"] or f["name"], [])) for f in unmatched]
    unmatched_out += [{"key": f"echo-{e['source_id'] or slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"], "city": e["city"],
                       "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [{"number": e["source_id"]}] if e["source_id"] else [],
                       "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out, "matched": matched_out,
                                                       "notices": notices}, indent=1), encoding="utf-8")
    S = [f"# Missouri air permit harvest, {stamp}", "",
         f"List rows read: {len(rows)}. Notices: {len(notices)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. Unmatched power-like facilities: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant.get(p['id'], []))} DNR sites, {len(notes_by[p['id']])} notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def read_all(since, pages):
    rows, notes = [], []
    for kind in ("issued", "pending"):
        got, n, failed = read_list(kind, since=since)
        log(f"{kind}: {len(got)} rows since {since} in {n} pages{' (a page failed)' if failed else ''}")
        rows += got
        for term in SEARCH_TERMS:
            got, n, failed = read_list(kind, combine=term, max_pages=pages)
            rows += got
        log(f"{kind} term searches done, {len(rows)} rows so far")
    seen, uniq = set(), []
    for r in rows:
        k = (r["kind"], r["site"], r["number"])
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    page = get(NOTICES, timeout=120)
    notices = parse_notices(page.text) if page.status == "200" else []
    log(f"notices {len(notices)}")
    return uniq, notices, read_echo()


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01", help="walk the issued list back to this date")
    ap.add_argument("--pages", type=int, default=6, help="pages per term search")
    ap.add_argument("--docs", type=int, default=4, help="documents read per matched facility")
    ap.add_argument("--unmatched-docs", type=int, default=12, help="power-like or data center facilities with no plant whose newest permits are read")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    ap.add_argument("--rebuild", action="store_true", help="rebuild from the saved rows.json, no network (documents come from the saved texts)")
    ap.add_argument("--saved-rows", action="store_true", help="reuse the saved rows.json but read documents from the network")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants()
    if args.rebuild or args.saved_rows:
        saved = json.loads((out_dir / "rows.json").read_text(encoding="utf-8"))
        rows, notices, echo = saved["rows"], saved["notices"], saved["echo"]
    else:
        rows, notices, echo = read_all(args.since, args.pages)
        (out_dir / "rows.json").write_text(json.dumps({"rows": rows, "notices": notices, "echo": echo}), encoding="utf-8")
    fn = (lambda r, folder: None) if args.no_docs else ((lambda r, folder: read_permit(r, folder, offline=True)) if args.rebuild else read_permit)
    index = run(rows, notices, echo, plants, out_dir, hv_dir, docs_fn=fn, doc_limit=args.docs, unmatched_docs=args.unmatched_docs)
    log(f"done: {len(index['unmatched'])} unmatched power-like facilities")


if __name__ == "__main__":
    main()
