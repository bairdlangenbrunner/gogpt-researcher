"""
Harvest South Dakota air permit records before a research sweep (scope us-sd).

South Dakota's Department of Agriculture and Natural Resources (DANR) runs the whole air permit
record from one regulated-facility app. What was found on 2026-12-08, with no login and no script engine:

  1. Facility registry. The "Regulated Facilities" app (https://apps.sd.gov/NR34AirQuality/public.aspx)
     is an ArcGIS JavaScript map over an open feature layer,
     https://sdgis.sd.gov/host/rest/services/Facilities_NR34/MapServer/0 (2,277 facilities, 2,000 rows a
     page). Each row has the air facility ID, name, address, locality, county code, type (Power
     Generation, Gasoline Dispensing and so on), category (Title V, Minor, Area, General, Construction,
     Exempt, Terminated) and the point.
  2. Permit documents. The app's own buttons call ExportPDFs.ashx?AirFacilityID=<id> (current permits,
     one merged PDF), &Document=Statement_of_Basis and &Document=Inspection (last inspection report).
     A facility with no file online answers a one-line page that says to contact DANR Air Quality
     (605-773-3151); that is recorded as "not online", not as a failure.
  3. Public notice feed. https://danr.sd.gov/public/default.aspx embeds Caspio data pages. The air
     permit one (key 31cf100095deba2b37144ee5b0c1) is a script that writes the table: GET
     https://b4.caspio.com/dp/<key>?cbqe=<base64 of AppKey=..&js=true&cbEmbDeployWith=new_async_embedjs&
     cbDatapageAnchorId=..&pathname=<page>&cbScreenWidth=1400&cbEmbQueryStr=&cbParamList=> with the page as
     Referer. The reply is JavaScript holding the HTML as an escaped string. Each row has the business,
     description, location, comment deadline and three links (public notice, draft permit, application
     review). It lists only notices open now (7 rows on 2026-12-08, 50 a page), so it is the notice feed
     and the registry is the record.
  4. EPA ECHO air facility service (cross-check only): get_facilities for SIC 4911 and get_qid, which
     answers "Working" until the query is ready.

Steps:
  1. Read the registry, the notice feed and the ECHO list.
  2. Match every registry facility, notice and ECHO row to the scope's GEM plants (PLANTS below: a name
     pattern and the hand-checked air facility IDs).
  3. Download the permit, statement of basis and last inspection PDFs of every matched facility and of
     the power-like facilities that match no plant (newest first, --unmatched-docs), extract the text with
     pdftotext and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-sd/work/permits/<plant_id>.md (one index per plant), _unmatched.md (power or data
     center facilities that match no plant), _notices.md, index.json, and the shared
     batches/us-sd/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read
     (unmatched and matched lists of dicts with name, codes, city, county, permits and docs).

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import base64
import codecs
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

SCOPE = "us-sd"
REGISTRY = "https://sdgis.sd.gov/host/rest/services/Facilities_NR34/MapServer/0/query"
APP = "https://apps.sd.gov/NR34AirQuality/"
DOCS = APP + "ExportPDFs.ashx"
NOTICE_PAGE = "https://danr.sd.gov/public/default.aspx"
NOTICE_KEY = "31cf100095deba2b37144ee5b0c1"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

COUNTIES = {
    "003": "Aurora", "005": "Beadle", "007": "Bennett", "009": "Bon Homme", "011": "Brookings", "013": "Brown",
    "015": "Brule", "017": "Buffalo", "019": "Butte", "021": "Campbell", "023": "Charles Mix", "025": "Clark",
    "027": "Clay", "029": "Codington", "031": "Corson", "033": "Custer", "035": "Davison", "037": "Day",
    "039": "Deuel", "041": "Dewey", "043": "Douglas", "045": "Edmunds", "047": "Fall River", "049": "Faulk",
    "051": "Grant", "053": "Gregory", "055": "Haakon", "057": "Hamlin", "059": "Hand", "061": "Hanson",
    "063": "Harding", "065": "Hughes", "067": "Hutchinson", "069": "Hyde", "071": "Jackson", "073": "Jerauld",
    "075": "Jones", "077": "Kingsbury", "079": "Lake", "081": "Lawrence", "083": "Lincoln", "085": "Lyman",
    "087": "McCook", "089": "McPherson", "091": "Marshall", "093": "Meade", "095": "Mellette", "097": "Miner",
    "099": "Minnehaha", "101": "Moody", "102": "Oglala Lakota", "103": "Pennington", "105": "Perkins",
    "107": "Potter", "109": "Roberts", "111": "Sanborn", "115": "Spink", "117": "Stanley", "119": "Sully",
    "121": "Todd", "123": "Tripp", "125": "Turner", "127": "Union", "129": "Walworth", "135": "Yankton",
    "137": "Ziebach",
}

# GEM plant -> name pattern and the air facility IDs checked by hand on 2026-12-08 against the registry and ECHO
# (address and name). The plan placeholder plants (NorthWestern IRP stations) have no facility and never match.
PLANTS = {
    "L100000402140": {"name": "Aberdeen power station", "rx": r"northwestern.*aberdeen|aberdeen (iii|3)|hub city|siebrecht",
                      "ids": ["SD0000004601302060"], "terms": ["Aberdeen", "Hub City", "Siebrecht"]},
    "L100000402135": {"name": "Angus Anson power station", "rx": r"angus anson|northern states power",
                      "ids": ["SD0000004609900002"], "terms": ["Northern States Power", "Angus Anson"]},
    "L100000402392": {"name": "Astoria (Otter Tail) power station", "rx": r"astoria",
                      "ids": ["SD0000004603900017"], "terms": ["Astoria", "Otter Tail"]},
    "L100000409280": {"name": "Bob Glanzer Generating Station", "rx": r"glanzer|northwestern.*huron",
                      "ids": ["SD0000004600500002"], "terms": ["Huron", "Glanzer"]},
    "L100000401738": {"name": "Deer Creek station", "rx": r"deer creek",
                      "ids": ["SD0000004601100011"], "terms": ["Deer Creek", "Basin Electric"]},
    "L100000401739": {"name": "Groton generating station", "rx": r"groton",
                      "ids": ["SD0000004601300008"], "terms": ["Groton", "Basin Electric"]},
    "L100001047892": {"name": "Lange Generating Station", "rx": r"lange|black hills power.*(rapid|energy)|ben french",
                      "ids": ["SD0000004610300034"], "terms": ["Lange", "Black Hills Power"]},
    "L100001025778": {"name": "MRES Toronto Power Plant", "rx": r"toronto|mres toronto|missouri river energy",
                      "ids": [], "terms": ["Toronto", "Missouri River Energy", "Western Minnesota Municipal"]},
    "L100001047907": {"name": "NorthWestern Energy 2024 IRP power station 1", "rx": r"(?!)", "ids": [], "terms": []},
    "L100001082471": {"name": "NorthWestern Energy 2024 IRP power station 2", "rx": r"(?!)", "ids": [], "terms": []},
    "L100000408874": {"name": "Spirit Mound Station", "rx": r"spirit mound",
                      "ids": ["SD0000004602700001"], "terms": ["Spirit Mound", "Basin Electric"]},
    "L100000409228": {"name": "Watertown Power Plant", "rx": r"western minnesota municipal power.*watertown|watertown (power|generat)",
                      "ids": ["SD0000004602900008"], "terms": ["Watertown", "Western Minnesota"]},
}
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|biogas|renewable|utilit|light and|diesel", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital|server|hosting|\bAI\b|"
                     r"applied digital|gemini|terawulf|cloud|mining", re.I)
NOISE = re.compile(r"hutterite|hutterian|brethren|colony|wireless|cingular|verizon|t-mobile|crown castle|tower|rural water|"
                   r"water (system|treatment)|waste ?water|dairy|national guard|school|hospital|medical|landfill|ethanol|"
                   r"supply company|block company|maintenance|\bnursing\b", re.I)
SKIP_TYPES = re.compile(r"gasoline|paint|grain|concrete|dry clean|fabricat|asphalt|nonmetallic|meat|wood|incinerat", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|"
                       r"megawatt|\bMW\b|kilowatt|\bkW\b|MMBtu|horsepower|\bhp\b", re.I)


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


# --------------------------------------------------------------- registry ---

def parse_registry(payload):
    """ArcGIS feature JSON -> list of facility dicts."""
    out = []
    for f in (payload or {}).get("features", []):
        a = f.get("attributes") or {}
        g = f.get("geometry") or {}
        code = (a.get("LocationAddressCountyCode") or "").replace("SD", "")
        out.append({
            "afid": (a.get("AirFacilityID") or "").strip(), "name": clean_ws(a.get("FacilitySiteName")),
            "address": clean_ws(a.get("LocationAddressText")), "city": clean_ws(a.get("LocalityName")).title(),
            "county": COUNTIES.get(code, code), "type": clean_ws(a.get("Type")), "category": clean_ws(a.get("Category")),
            "description": clean_ws(a.get("FacilityDescription")), "registration": clean_ws(a.get("RegistrationNumber")),
            "lat": g.get("y"), "lon": g.get("x"),
        })
    return out


def read_registry():
    rows, off = [], 0
    while True:
        r = fetch(REGISTRY, params={"where": "1=1", "outFields": "*", "returnGeometry": "true", "outSR": 4326, "f": "json",
                                    "resultOffset": off, "resultRecordCount": 1000})
        if not r:
            break
        data = r.json()
        got = parse_registry(data)
        rows += got
        if len(data.get("features", [])) < 1000 and not data.get("exceededTransferLimit"):
            break
        off += 1000
    return rows


# ---------------------------------------------------------------- notices ---

def decode_caspio(js):
    """The HTML a Caspio embed script writes (the third argument of parseAndLoadDatapage, a single-quoted escaped string)."""
    m = re.search(r"parseAndLoadDatapage\('[^']*',\s*'[^']*',\s*'", js)
    if not m:
        return ""
    j = k = m.end()
    while k < len(js):
        if js[k] == "\\":
            k += 2
            continue
        if js[k] == "'":
            break
        k += 1
    return codecs.decode(js[j:k].encode("ascii", "ignore"), "unicode_escape")


def parse_notices(page_html):
    """Rows of the air permit notice table: business, description, location, comment deadline and the links."""
    out = []
    for tr in re.findall(r'<tr class="cbResultSetDataRow.*?</tr>', page_html or "", re.S):
        cells = re.findall(r'<td class="cbResultSetData.*?</td>', tr, re.S)
        if len(cells) < 4:
            continue

        def text(c):
            c = re.sub(r"<script.*?</script>", "", c, flags=re.S)
            return clean_ws(re.sub(r"^\s*\w[\w ]*:\s*", "", clean(c), count=1))
        deadline = re.search(r'var raw = "([^"]+)"', tr)
        links = [{"label": clean_ws(clean(lab)), "url": u.replace("http://", "https://")}
                 for u, lab in re.findall(r'href="([^"]+)"[^>]*class="cbResultSetDataLink">([^<]+)', tr)]
        dl = deadline.group(1) if deadline else ""
        m = re.match(r"(\d\d)/(\d\d)/(\d{4})", dl)
        out.append({"business": text(cells[0]), "description": text(cells[1]), "location": text(cells[2]),
                    "deadline": f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else dl, "links": links})
    return out


def read_notices():
    params = (f"AppKey={NOTICE_KEY}&js=true&cbEmbDeployWith=new_async_embedjs&cbDatapageAnchorId=dp_anchor_id_1&"
              f"pathname={NOTICE_PAGE}&cbScreenWidth=1400&cbEmbQueryStr=&cbParamList=")
    q = base64.b64encode(params.encode()).decode()
    r = fetch(f"https://b4.caspio.com/dp/{NOTICE_KEY}", params={"cbqe": q, "cbEmbedTimeStamp": str(int(time.time() * 1000))},
              headers={"Referer": NOTICE_PAGE}, timeout=180)
    if not r:
        return None
    return parse_notices(decode_caspio(r.text))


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
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "SD", "p_sic": "4911", "p_act": "Y"})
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


# -------------------------------------------------------------- documents ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def get_pdf(url, path, route):
    """Download one PDF into the cache (reused on a later run). Returns 'read', 'not online' or 'not read'."""
    if not path.exists():
        r = None
        for i in range(3):
            try:
                r = requests.get(url, headers=UA, timeout=240)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                r = None
            time.sleep(3 * (i + 1))
        if r is None or r.status_code != 200:
            report_failure(url, getattr(r, "status_code", "000"), "document GET failed three times")
            return "not read", ""
        if r.content[:4] != b"%PDF":
            return ("not online" if b"contact DANR" in r.content else "not read"), ""
        path.write_bytes(r.content)
        log_download(path, url, route)
    text = pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, route + " (text of the saved PDF)")
    return ("read" if text.strip() else "saved, no text layer"), text


KINDS = [("permits", ""), ("statement of basis", "Statement_of_Basis"), ("last inspection", "Inspection")]


def facility_docs(afid, folder):
    out = []
    for label, doc in KINDS:
        url = f"{DOCS}?AirFacilityID={afid}" + (f"&Document={doc}" if doc else "")
        state, text = get_pdf(url, folder / f"{afid}_{slug(label)}.pdf", "harvest_permits: DANR facility document")
        out.append({"name": label, "url": url, "state": state, "facts": doc_facts(text) if text else {}})
    return out


# ---------------------------------------------------------------- matching ---

def is_power(f):
    blob = f["name"]
    if DC_NAME.search(blob):
        return True
    if NOISE.search(blob) or SKIP_TYPES.search(f.get("type", "")):
        return False
    return f.get("type") == "Power Generation" or bool(POWER_NAME.search(blob))


def plant_of(name, afid="", fac=None):
    """The GEM plant a registry facility belongs to: by hand-checked air facility ID first. A plant with no ID is matched by its name
    pattern only on a power-like facility, so a grain elevator or a cell tower in the same town never matches."""
    for pid, p in PLANTS.items():
        if afid and afid in p["ids"]:
            return pid
    for pid, p in PLANTS.items():
        if p["ids"] and not (fac is None):
            continue
        if re.search(p["rx"], name, re.I) and (fac is None or is_power(fac)):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "South Dakota":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"],
                                     "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def fac_line(f):
    return (f"- Registry: {f['name']}, air facility ID {f['afid']}, {f['address'] or 'address not shown'}, {f['city']}, {f['county']} County, "
            f"type {f['type'] or 'not shown'}, category {f['category'] or 'not shown'}"
            + (f", state registration {f['registration']}" if f["registration"] else "")
            + (f", point {float(f['lat']):.5f}, {float(f['lon']):.5f}" if f.get("lat") else ""))


def write_index(path, plant, facs, docs, notices, echo):
    L = [f"# South Dakota air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the DANR regulated facility registry and its permit documents, the DANR public notice feed (open notices only) "
         "and EPA ECHO (cross-check). Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not notices:
        L += ["No registry facility, open notice or ECHO row matched this plant by name or air facility ID. That does not mean it has no "
              "permit. Check the facilities in _unmatched.md by county and owner. A plant not built yet has no registry row until DANR "
              "issues a permit; look at the notice feed and the application list DANR keeps (ask DANR Air Quality, 605-773-3151).", ""]
    for f in facs:
        L.append(fac_line(f))
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L.append(f"- Open public notice: {n['business']}, {n['location']}, comment deadline {n['deadline']}. {n['description']} "
                 + " ".join(f"{x['label']}: {x['url']}" for x in n["links"]))
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['afids'])}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_facility(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky and Arkansas write)."""
    permits = [{"number": f["registration"] or f["afid"], "type": f["category"], "status": f["type"]}]
    return {"key": f"afid-{f['afid']}", "name": f["name"], "source": "DANR registry", "company": "", "county": f["county"],
            "city": f["city"], "address": f["address"], "codes": [c for c in (f["type"], f["category"]) if c], "afid": f["afid"],
            "permits": permits, "docs": [{"name": d["name"], "url": d["url"], "date": ""} for d in docs if d["state"] == "read"],
            "activities": []}


def run(registry, notices, echo, plants, out_dir, hv_dir, docs_per=True, unmatched_docs=12, stamp=None, fetch_docs=facility_docs):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for f in registry:
        pid = plant_of(f["name"], f["afid"], f)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif is_power(f) and f["category"] != "Terminated":
            unmatched.append(f)
    notes_by = {p["id"]: [n for n in notices if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], n["business"], re.I)] for p in plants}
    echo_by = {p["id"]: [e for e in echo if any(a in PLANTS.get(p["id"], {"ids": []})["ids"] for a in e["afids"])
                         or re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)] for p in plants}
    seen_ids = {f["afid"] for fs in by_plant.values() for f in fs} | {f["afid"] for f in unmatched}
    # ECHO power facilities the registry rows above did not cover
    echo_only = [e for e in echo if not set(e["afids"]) & seen_ids and not any(e in v for v in echo_by.values())]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "registry_rows": len(registry), "notices": len(notices),
             "echo_rows": len(echo), "plants": {}}
    matched_out, doc_by_afid = [], {}
    for p in plants:
        facs = by_plant[p["id"]]
        docs = []
        if docs_per:
            for f in facs:
                d = fetch_docs(f["afid"], out_dir / "docs")
                doc_by_afid[f["afid"]] = d
                docs += d
        for n in notes_by[p["id"]]:
            for lk in n["links"]:
                docs.append({"name": f"{lk['label']} ({n['business']})", "url": lk["url"], "state": "listed", "facts": {}})
        write_index(out_dir / f"{p['id']}.md", p, facs, docs, notes_by[p["id"]], echo_by[p["id"]])
        matched_out += [contract_facility(f, doc_by_afid.get(f["afid"], [])) for f in facs]
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["afid"] for f in facs], "notices": len(notes_by[p["id"]]),
                                    "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    # power or data center facilities that match no plant; read the permits of the Title V and Minor ones
    unmatched.sort(key=lambda f: (f["category"] != "Title V", f["category"] != "Minor", f["name"]))
    if docs_per:
        for f in unmatched[:unmatched_docs]:
            doc_by_afid[f["afid"]] = fetch_docs(f["afid"], out_dir / "docs")
    L = ["# South Dakota facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only).", ""]
    for f in unmatched:
        L.append(f"## {f['name']} ({f['afid']})")
        L.append(fac_line(f))
        for d in doc_by_afid.get(f["afid"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    L += ["## ECHO electric power facilities (cross-check) with no registry row matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['afids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# South Dakota air permit public notices open now (DANR notice feed)", ""]
    N += [f"- {n['business']}, {n['location']}, comment deadline {n['deadline']}: {n['description']} "
          + " ".join(f"{x['label']}: {x['url']}" for x in n["links"]) for n in notices] or ["None open."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [f["afid"] for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(f, doc_by_afid.get(f["afid"], [])) for f in unmatched]
    unmatched_out += [{"key": f"echo-{e['afids'][0] if e['afids'] else slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "",
                       "county": e["county"], "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [],
                       "permits": [], "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out,
                                                       "matched": matched_out, "notices": notices}, indent=1), encoding="utf-8")
    S = [f"# South Dakota air permit harvest, {stamp}", "",
         f"Registry rows: {len(registry)}. Open notices: {len(notices)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. "
         f"Unmatched power-like facilities: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} registry facilities, {len(notes_by[p['id']])} open notices")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--unmatched-docs", type=int, default=12, help="power-like facilities with no plant whose permits are read")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    registry = read_registry()
    notices = read_notices() or []
    echo = read_echo() or []
    log(f"registry {len(registry)}, notices {len(notices)}, ECHO {len(echo)}")
    index = run(registry, notices, echo, plants, out_dir, hv_dir, docs_per=not args.no_docs, unmatched_docs=args.unmatched_docs)
    log(f"done: {len(index['unmatched'])} unmatched power-like facilities")


if __name__ == "__main__":
    main()
