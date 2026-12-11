"""
Harvest Idaho air permit records before a research sweep (scope us-id).

Idaho's Department of Environmental Quality (DEQ) publishes its whole issued-permit record, and nothing needs a login.
What was found on 2026-12-09:

  1. Issued permits table. https://www.deq.idaho.gov/permits/issued-permits-and-water-quality-certifications/ holds one
     static table of every issued permit (about 1,770 rows): permittee, number (P-2025.0035 is a permit to construct,
     T1-2018.0023 a Tier I operating permit, T2 a Tier II), type (Air - PTC, Air - Tier I, Air - Tier II, rock crusher and
     dairy registrations and non-air types), effective and expiration dates and the document links. A link is either a
     direct download (api/document/download/<id>) or a folder in DEQ's document system (LEIA).
  2. LEIA document system. https://www2.deq.idaho.gov/admin/LEIA/ is a script app over a JSON API. A session cookie and the
     request token from POST api/Security/GetSecurityModel (sent as the RequestVerificationToken header) open
     GET api/Folder/GetChildren?id=<folder>&init=true, which lists the folder's documents (permit, statement of basis, permit
     letter, and for new permits the application). api/document/download/<id> serves each PDF.
  3. Public comment notices. DEQ posts each notice as a WordPress post, so https://www.deq.idaho.gov/wp-json/wp/v2/posts?search=<term>
     lists them (draft permits to construct, Tier I renewals, public hearings). A notice for a draft permit links its draft
     permit, statement of basis and application in LEIA. Only permits that went to public notice appear here; the issued table
     is the record.
  4. EPA ECHO air facility service (cross-check only): get_facilities for SIC 4911 and get_qid.

Steps:
  1. Read the issued table, the notices and the ECHO list.
  2. Match every air row, notice and ECHO row to the scope's GEM plants (PLANTS below: a name pattern and the permit numbers).
  3. Open each matched permit's LEIA folder (or direct links), download the permit and statement of basis (at most --docs a
     permit, newest first), extract text with pdftotext and keep size, engine, turbine and fuel lines. Do the same for the
     power-like air rows that match no plant (--unmatched-docs of them, newest first, at most --docs each).
  4. Write scopes/us-id/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json, and the shared
     batches/us-id/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

A full run is about 60 permit folders and finishes in a few minutes.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import csv
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, SIZE, clean, clean_ws, harvest_out, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-id"
STATE = "Idaho"
ISSUED = "https://www.deq.idaho.gov/permits/issued-permits-and-water-quality-certifications/"
WP = "https://www.deq.idaho.gov/wp-json/wp/v2/posts"
LEIA = "https://www2.deq.idaho.gov/admin/LEIA/"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
AIR_TYPES = re.compile(r"^Air - (PTC|Tier I|Tier II)", re.I)
NOTICE_TERMS = ["permit to construct", "tier i operating permit", "tier ii", "air quality permit", "natural gas", "data center", "power plant",
                "turbine", "generator", "engine"]

# GEM plant -> name pattern and DEQ permit numbers checked by hand on 2026-12-09 against the issued table.
PLANTS = {
    "L100000402007": {"name": "Bennett Mountain power station", "rx": r"bennett mountain", "ids": ["P-2025.0035", "T1-2021.0037"],
                      "terms": ["Bennett Mountain", "Idaho Power"]},
    "L100000402008": {"name": "Evander Andrews power Complex", "rx": r"evander andrews|danskin", "ids": ["P-2020.0004", "T1-2019.0037"],
                      "terms": ["Evander Andrews", "Danskin", "Idaho Power"]},
    "L100001064649": {"name": "Idaho Power 2025 IRP power stations", "rx": r"(?!)", "ids": [], "terms": []},
    "L100000402009": {"name": "Langley Gulch power plant", "rx": r"langley gulch", "ids": ["P-2009.0092", "T1-2018.0023"],
                      "terms": ["Langley Gulch", "Idaho Power"]},
    "L100001083295": {"name": "PNGC - Kindle Energy power station", "rx": r"kindle|pngc|pacific northwest lng", "ids": [], "terms": ["Kindle", "PNGC", "Rathdrum"]},
    "L100001083007": {"name": "Peregrine Energy Center", "rx": r"peregrine", "ids": [], "terms": ["Peregrine", "Idaho Power"]},
    "L100001047789": {"name": "Power County Plant", "rx": r"power county|american falls.*(power|generat)|utah associated municipal", "ids": [],
                      "terms": ["Power County", "UAMPS", "Utah Associated Municipal"]},
    "L100000401736": {"name": "Rathdrum power station", "rx": r"rathdrum power|avista.*rathdrum|rathdrum.*avista", "ids": ["P-2014.0014", "T1-2019.0036", "T1-2021.0018", "055-00040"],
                      "terms": ["Rathdrum", "Avista"]},
    "L100001084612": {"name": "South Hills Power Plant", "rx": r"south hills", "ids": [], "terms": ["South Hills", "Idaho Power"]},
}
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|digester|renewable|utilit|light|diesel|"
                        r"idaho power|avista|pacificorp|rocky mountain|compressor|lng|gas company|gas transmission", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital|server|hosting|\bAI\b|qlevr|terravolt|"
                     r"cloud|mining|rhea|gemstone", re.I)
NOISE = re.compile(r"lumber|mill\b|timber|forest|asphalt|concrete|gravel|rock|aggregate|quarry|dairy|cheese|potato|sugar|beef|packing|"
                   r"foods?\b|farms?\b|grain|seed|ethanol|landfill|hospital|school|university|college|wood|pellet|cabinet|coating|paint|"
                   r"printing|publishing|plywood|veneer|brewing|winery|hot mix|batch plant|tank farm|terminal|refin", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|"
                       r"megawatt|\bMW\b|kilowatt|\bkW\b|MMBtu|horsepower|\bhp\b", re.I)
CITIES = {"mountain home": "Elmore", "new plymouth": "Payette", "rathdrum": "Kootenai", "hayden": "Kootenai", "coeur d'alene": "Kootenai",
          "boise": "Ada", "meridian": "Ada", "kuna": "Ada", "nampa": "Canyon", "caldwell": "Canyon", "idaho falls": "Bonneville",
          "pocatello": "Bannock", "american falls": "Power", "twin falls": "Twin Falls", "burley": "Cassia", "rupert": "Minidoka",
          "blackfoot": "Bingham", "jerome": "Jerome", "lewiston": "Nez Perce", "eastport": "Boundary", "athol": "Kootenai"}


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


# ---------------------------------------------------------------- network ---

def fetch(url, tries=3, **kw):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=kw.pop("timeout", 120), **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed three times: {last}")
    return None


# ----------------------------------------------------------- issued table ---

def parse_issued(page_html):
    """Rows of DEQ's issued-permits table: permittee, number, type, effective, expiration, links (direct documents and LEIA folders)."""
    out = []
    for row in re.findall(r'<tr class="row-\d+">(.*?)</tr>', page_html, re.S):
        tds = re.findall(r'<td class="column-\d">(.*?)</td>', row, re.S)
        if len(tds) < 7:
            continue
        t = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", x))) for x in tds]
        links = [htmllib.unescape(x) for x in re.findall(r'href="([^"]+)"', tds[6])]
        folders = [re.search(r"id=(\d+)", x).group(1) for x in links if "view=folder" in x and re.search(r"id=(\d+)", x)]
        docs = [x for x in links if "/document/download/" in x]
        out.append({"permittee": t[0], "number": t[1].strip(), "type": t[2], "effective": t[3], "expiration": t[4],
                    "folders": folders, "direct": docs})
    return out


def read_issued():
    r = fetch(ISSUED, timeout=300)
    return parse_issued(r.text) if r else []


def city_of(permittee):
    low = permittee.lower()
    for c in CITIES:
        if c in low:
            return c.title(), CITIES[c]
    return "", ""


def iso(s):
    """'2026 November 12' -> '2026-11-12'."""
    try:
        return time.strftime("%Y-%m-%d", time.strptime(s.strip(), "%Y %B %d"))
    except ValueError:
        return ""


def facility(row):
    city, county = city_of(row["permittee"])
    return {"name": row["permittee"], "number": row["number"], "type": row["type"], "category": row["type"].replace("Air - ", ""),
            "effective": iso(row["effective"]), "expiration": iso(row["expiration"]), "city": city, "county": county,
            "folders": row["folders"], "direct": row["direct"]}


# ---------------------------------------------------------------- notices ---

def parse_notices(posts):
    """WordPress posts (JSON list) -> notices about air permits: title, date, address."""
    out, seen = [], set()
    for p in posts or []:
        title = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", (p.get("title") or {}).get("rendered", ""))))
        link = p.get("link", "")
        if link in seen or not re.search(r"permit to construct|tier i\b|tier ii|air quality permit|air permit|\bptc\b|air quality (operating|construction)", title, re.I):
            continue
        seen.add(link)
        out.append({"business": title, "location": "", "deadline": "", "date": (p.get("date") or "")[:10], "description": title,
                    "links": [{"label": "DEQ notice", "url": link}]})
    return out


def read_notices(since="2024-01-01"):
    posts, seen = [], set()
    for term in NOTICE_TERMS:
        r = fetch(WP, params={"search": term, "per_page": 50, "after": since + "T00:00:00", "_fields": "id,date,link,title"})
        for p in (r.json() if r else []):
            if p.get("id") not in seen:
                seen.add(p.get("id"))
                posts.append(p)
    return parse_notices(posts)


# ------------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "afids": (f.get("AIRIDs") or "").split(), "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    """Every ECHO row for the query. get_qid answers Message "Working" even when a page holds rows, so rows decide, not the message."""
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "ID", "p_sic": "4911", "p_act": "Y"})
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


# ------------------------------------------------------------------ LEIA ---

class Leia:
    """A session on DEQ's document system: the cookie and the request token its own page gets from GetSecurityModel."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update(UA)
        self.token = ""

    def open(self):
        try:
            self.s.get(LEIA + "index.html?view=folder&id=0", timeout=60)
            r = self.s.post(LEIA + "api/Security/GetSecurityModel", data=b"", timeout=60)
            self.token = r.json()["Payload"]["Token"]
        except (requests.RequestException, KeyError, ValueError) as e:
            report_failure(LEIA, "000", f"LEIA session did not open: {type(e).__name__}")
        return bool(self.token)

    def folder(self, fid):
        """Documents in one folder: [{id, title, filename}]."""
        if not self.token and not self.open():
            return []
        try:
            r = self.s.get(LEIA + "api/Folder/GetChildren", params={"id": fid, "init": "true"},
                           headers={"RequestVerificationToken": self.token}, timeout=60)
            return parse_folder(r.json())
        except (requests.RequestException, ValueError):
            report_failure(LEIA + f"index.html?view=folder&id={fid}", "000", "folder listing failed")
            return []


def parse_folder(payload):
    """GetChildren JSON -> the documents inside the browse tree node for the folder."""
    docs, seen = [], set()

    def walk(n):
        if isinstance(n, list):
            for x in n:
                walk(x)
        elif isinstance(n, dict):
            if n.get("Type") == "Document" and n.get("FileName") and n.get("Id") not in seen:
                seen.add(n["Id"])
                docs.append({"id": n["Id"], "title": clean_ws(n.get("Title") or ""), "filename": n.get("FileName") or ""})
            for k in ("Payload", "children", "data"):
                if isinstance(n.get(k), (list, dict)):
                    walk(n[k])
    walk(payload)
    return docs


def doc_url(doc_id):
    return f"{LEIA}api/document/download/{doc_id}"


def folder_url(fid):
    return f"{LEIA}index.html?view=folder&id={fid}"


# -------------------------------------------------------------- documents ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def get_pdf(url, path, route):
    """Download one PDF into the cache (reused on a later run). Returns (state, text)."""
    if not path.exists():
        r = fetch(url, timeout=240)
        if r is None:
            return "not read", ""
        if r.content[:4] != b"%PDF":
            return "not read", ""
        path.write_bytes(r.content)
        log_download(path, url, route)
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, route + " (text of the saved PDF)")
    return ("read" if text.strip() else "saved, no text layer"), text


KEEP = re.compile(r"permit|statement of basis|sob|application|fact sheet", re.I)
SKIP = re.compile(r"letter|ltr|cover|redline|comment|response|public notice|notice", re.I)


def pick_doc_list(docs, limit):
    """Permit first, then statement of basis, then application; letters and comments are skipped."""
    def rank(d):
        n = d["title"] + " " + d["filename"]
        if SKIP.search(n) and not re.search(r"statement of basis|\bsob\b", n, re.I):
            return 9
        if re.search(r"statement of basis|\bsob\b", n, re.I):
            return 1
        if re.search(r"permit", n, re.I):
            return 0
        return 2 if KEEP.search(n) else 8
    return [d for d in sorted(docs, key=rank) if rank(d) < 8][:limit]


def facility_docs(fac, folder, leia=None, limit=3):
    """The permit documents of one issued row: the LEIA folder listing, or the direct links."""
    items = []
    for fid in fac["folders"]:
        docs = (leia or Leia()).folder(fid)
        items += [{"name": d["title"] or d["filename"], "url": doc_url(d["id"]), "filename": d["filename"], "title": d["title"]} for d in pick_doc_list(docs, limit)]
        if not docs:
            items.append({"name": f"folder {fid}", "url": folder_url(fid), "filename": "", "title": "", "listed": True})
    for u in fac["direct"][:limit]:
        items.append({"name": u.rsplit("/", 1)[-1], "url": u, "filename": "", "title": ""})
    out = []
    for i, it in enumerate(items):
        if it.get("listed"):
            out.append({"name": it["name"], "url": it["url"], "state": "listed", "facts": {}})
            continue
        state, text = get_pdf(it["url"], folder / f"{slug(fac['number'])}_{i}_{slug(it['filename'] or it['name'])[:60]}.pdf",
                              "harvest_permits: DEQ LEIA permit document")
        out.append({"name": htmllib.unescape(it["name"])[:120], "url": it["url"], "state": state, "facts": doc_facts(text) if text else {}})
    return out


# ---------------------------------------------------------------- matching ---

def is_power(f):
    blob = f["name"]
    if DC_NAME.search(blob):
        return True
    if NOISE.search(blob):
        return False
    return bool(POWER_NAME.search(blob))


def plant_of(name, number="", fac=None):
    """The GEM plant an air row belongs to: by hand-checked permit number first, then by name on a power-like row."""
    for pid, p in PLANTS.items():
        if number and number in p["ids"]:
            return pid
    for pid, p in PLANTS.items():
        if re.search(p["rx"], name, re.I) and (fac is None or is_power(fac)):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != STATE:
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"],
                                     "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def fac_line(f):
    return (f"- Issued permit: {f['name']}, number {f['number']}, {f['type']}, effective {f['effective'] or 'date not shown'}"
            + (f", expires {f['expiration']}" if f["expiration"] else "") + (f", {f['city']}" if f["city"] else "")
            + (f", {f['county']} County" if f["county"] else ""))


def write_index(path, plant, facs, docs, notices, echo):
    L = [f"# Idaho air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: DEQ's issued-permits table and the permit documents in its LEIA document system, DEQ public comment notices and EPA ECHO "
         "(cross-check). Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not notices:
        L += ["No issued permit, notice or ECHO row matched this plant by name or permit number. That does not mean it has no permit. A plant "
              "not built yet has no issued permit until DEQ acts; check the unmatched list, the notices and the DEQ air permits staff "
              "(air.permits@deq.idaho.gov).", ""]
    for f in facs:
        L.append(fac_line(f))
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L.append(f"- DEQ notice {n.get('date', '')}: {n['business']} " + " ".join(f"{x['label']}: {x['url']}" for x in n["links"]))
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['afids'])}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_facility(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky, Arkansas and South Dakota write)."""
    return {"key": f"permit-{f['number']}", "name": f["name"], "source": "DEQ issued permits", "company": "", "county": f["county"],
            "city": f["city"], "address": "", "codes": [c for c in (f["category"], "Idaho DEQ") if c], "afid": f["number"],
            "permits": [{"number": f["number"], "type": f["type"], "status": f["effective"]}],
            "docs": [{"name": d["name"], "url": d["url"], "date": f["effective"]} for d in docs if d["state"] in ("read", "listed")],
            "activities": []}


def newest_first(rows):
    return sorted(rows, key=lambda f: f["effective"] or "", reverse=True)


def run(issued, notices, echo, plants, out_dir, hv_dir, docs_per=True, unmatched_docs=12, stamp=None, fetch_docs=facility_docs, docs_limit=3):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    air = [facility(r) for r in issued if AIR_TYPES.match(r["type"])]
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for f in air:
        pid = plant_of(f["name"], f["number"], f)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif is_power(f):
            unmatched.append(f)
    notes_by = {p["id"]: [n for n in notices if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], n["business"], re.I)] for p in plants}
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)] for p in plants}
    echo_only = [e for e in echo if not any(e in v for v in echo_by.values())]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "issued_rows": len(issued), "air_rows": len(air), "notices": len(notices),
             "echo_rows": len(echo), "plants": {}}
    matched_out, doc_by_num = [], {}
    for p in plants:
        facs = newest_first(by_plant[p["id"]])
        docs = []
        if docs_per:
            for f in facs:
                d = fetch_docs(f, out_dir / "docs", limit=docs_limit) if fetch_docs is facility_docs else fetch_docs(f, out_dir / "docs")
                doc_by_num[f["number"]] = d
                docs += d
        for n in notes_by[p["id"]]:
            for lk in n["links"]:
                docs.append({"name": f"{lk['label']} ({n['business'][:80]})", "url": lk["url"], "state": "listed", "facts": {}})
        write_index(out_dir / f"{p['id']}.md", p, facs, docs, notes_by[p["id"]], echo_by[p["id"]])
        matched_out += [contract_facility(f, doc_by_num.get(f["number"], [])) for f in facs]
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["number"] for f in facs], "notices": len(notes_by[p["id"]]),
                                    "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    unmatched = newest_first(unmatched)
    if docs_per:
        for f in unmatched[:unmatched_docs]:
            doc_by_num[f["number"]] = fetch_docs(f, out_dir / "docs", limit=docs_limit) if fetch_docs is facility_docs else fetch_docs(f, out_dir / "docs")
    L = ["# Idaho air permits that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all (compressor stations and gas utility sites are listed on purpose). Check engines or turbines of 50 MW or more in "
         "total (generating capacity only).", ""]
    for f in unmatched:
        L.append(f"## {f['name']} ({f['number']})")
        L.append(fac_line(f))
        for d in doc_by_num.get(f["number"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    L += ["## ECHO electric power facilities (cross-check) not matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['afids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Idaho air permit public comment notices since 2024 (DEQ notice posts)", ""]
    N += [f"- {n['date']}: {n['business']} " + " ".join(x["url"] for x in n["links"]) for n in notices] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["number"] for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(f, doc_by_num.get(f["number"], [])) for f in unmatched]
    unmatched_out += [{"key": f"echo-{e['afids'][0] if e['afids'] else slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "",
                       "county": e["county"], "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [],
                       "permits": [], "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out,
                                                       "matched": matched_out, "notices": notices}, indent=1), encoding="utf-8")
    S = [f"# Idaho air permit harvest, {stamp}", "",
         f"Issued rows: {len(issued)} ({len(air)} air permits to construct and operating permits). Notices: {len(notices)}. ECHO rows: {len(echo)}. "
         f"Plants: {len(plants)}. Unmatched power-like permits: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} issued permits, {len(notes_by[p['id']])} notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--unmatched-docs", type=int, default=12, help="power-like permits with no plant whose documents are read")
    ap.add_argument("--docs", type=int, default=3, help="documents read per permit")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    issued = read_issued()
    notices = read_notices() or []
    echo = read_echo() or []
    log(f"issued rows {len(issued)}, notices {len(notices)}, ECHO {len(echo)}")
    leia = Leia()

    def docs_fn(fac, folder, limit=args.docs):
        return facility_docs(fac, folder, leia=leia, limit=limit)
    index = run(issued, notices, echo, plants, out_dir, hv_dir, docs_per=not args.no_docs, unmatched_docs=args.unmatched_docs,
                fetch_docs=docs_fn, docs_limit=args.docs)
    log(f"done: {len(index['unmatched'])} unmatched power-like permits")


if __name__ == "__main__":
    main()
