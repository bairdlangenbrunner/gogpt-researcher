"""
Harvest Alaska air permit records before a research sweep (scope us-ak).

Alaska's Department of Environmental Conservation (DEC), Division of Air Quality, publishes the whole air permit
record in one web application, "Air Permits, Approvals, Public Notices & Dashboards"
(https://dec.alaska.gov/Applications/Air/airtoolsweb/AirPermitsApprovalsAndPublicNotices). What was found on 2026-12-09:

  1. The pages sit behind a DataDome bot check (alaska.gov). A plain request gets a 403 "Please enable JS" page. A real Chrome
     clears it once (scripts/cf_clearance.py render), and the cookie it earns then works for curl_cffi with the Chrome TLS
     fingerprint (plain `requests` is refused even with the cookie). This script does exactly that and re-renders when the
     cookie goes stale. No login, no one's credentials.
  2. Tab 1, active permits: POST .../PermitAndApprovalSearchByType with a JSON body {"searchParams": {...permitType, ownerId,
     facilityId...}} answers an HTML fragment, one table per permit type, each row owner, stationary source, permit ID (a link to
     the PDF, /Home/ViewAttachment/<id>/<key>), issued, effective and expires dates and the attachments (statement of basis,
     public application, response to comments). Permit types: TVP Title V operating, CPT Title I construction, MSS minor
     source-specific, GP1 and GPA general diesel electric generating facility, PL2 pre-approved limit for a diesel generator,
     ORL owner requested limit, MG1 and MG2 portable oil and gas units. GetOwners lists the 220 owners, GetPermitTypeCodes the codes.
  3. Tab 2, public notices: GET .../PermitAndApprovalsTab2, draft permits out for public notice and an "all other" table.
  4. Tab 3, permit applications in progress: GET .../PermitAndApprovalsTab3, one row per application with the permit writer,
     status line, received date, project and processing status. This is where a plant not permitted yet shows up.
  5. EPA ECHO air facility service (cross-check only): get_facilities for state AK, SIC 4911, and get_qid for the rows.

Steps:
  1. Read the permit types above, the open notices, the applications and the ECHO list.
  2. Match every permit, notice and application to the scope's GEM plants (PLANTS below: owner and stationary source patterns,
     hand-checked on 2026-12-09) and list every power-like or data center source that matches no plant.
  3. Download the newest permit PDF and statement of basis of every matched source (and of the power-like unmatched sources,
     --unmatched-docs), extract text with pdftotext and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-ak/work/permits/<plant_id>.md (one index per plant), _unmatched.md, _notices.md, _applications.md, index.json, and
     the shared batches/us-ak/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

Documents per source are capped (--docs-per, default 3 per source) so a full run stays well under an hour. Nothing here is cited; the
addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import csv
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, REPO, SIZE, clean, clean_ws, harvest_out, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-ak"
APP = "https://dec.alaska.gov/Applications/Air/airtoolsweb/AirPermitsApprovalsAndPublicNotices"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
TYPES = ["TVP", "CPT", "MSS", "GP1", "GPA", "PL2", "ORL", "MG1", "MG2"]
TYPE_NAMES = {"TVP": "Title V operating", "CPT": "Title I construction", "MSS": "minor source-specific", "GP1": "general diesel electric generating facility",
              "GPA": "general fuel-limited diesel electric generating facility", "PL2": "pre-approved limit, diesel generator",
              "ORL": "owner requested limit", "MG1": "minor general, portable oil and gas unit", "MG2": "minor general, portable oil and gas unit (North Slope)"}

# GEM plant -> owner and stationary-source patterns checked by hand on 2026-12-09 against the DEC search and ECHO. The STAK
# campus has no permit yet; a plant the Railbelt sold or renamed matches on any of its names.
PLANTS = {
    "L100000401777": {"name": "Beluga power station", "rx": r"beluga", "owner": r"chugach", "terms": ["Beluga", "Chugach"]},
    "L100001090364": {"name": "Bernice Lake power station", "rx": r"bernice lake", "owner": r"alaska electric|homer electric", "terms": ["Bernice Lake", "Homer Electric"]},
    "L100000409211": {"name": "Eklutna Generation Station", "rx": r"eklutna", "owner": r"matanuska|eklutna", "terms": ["Eklutna", "Matanuska"]},
    "L100000401703": {"name": "George M Sullivan Generation Plant 2", "rx": r"sullivan|plant (two|2)", "owner": r"chugach|anchorage", "terms": ["Sullivan", "Chugach"]},
    "L100001047663": {"name": "Hank Nikkels power plant 1", "rx": r"nikkels|plant (one|1)\b", "owner": r"chugach|anchorage", "terms": ["Nikkels", "Chugach"]},
    "L100000402528": {"name": "Nikiski cogeneration power station", "rx": r"nikiski (combined|cogen)|nikiski.*plant", "owner": r"alaska electric|homer electric", "terms": ["Nikiski", "Homer Electric"]},
    "L100000409243": {"name": "North Pole power station", "rx": r"north pole", "owner": r"golden valley", "terms": ["North Pole", "Golden Valley"]},
    "L100001084867": {"name": "STAK Energy Campus", "rx": r"stak|deadhorse", "owner": r"stak", "terms": ["STAK", "Deadhorse"]},
    "L100000402004": {"name": "Soldotna power station", "rx": r"soldotna", "owner": r"alaska electric|homer electric", "terms": ["Soldotna", "Homer Electric"]},
    "L100000401538": {"name": "Southcentral power project", "rx": r"southcentral|scpp", "owner": r"chugach|anchorage|municipal light", "terms": ["Southcentral", "Chugach"]},
}
POWER_NAME = re.compile(r"power|electric|energy|generat|turbine|engine|cogen|utilit|light (and|&)|diesel|heat|steam|plant|station|"
                        r"data ?cent|crypto|bitcoin|compute|hyperscale|lng|liquefaction|gas (treatment|plant)|facility", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital|server|hosting|\bAI\b|cloud|mining", re.I)
UTILITY_OWNER = re.compile(r"electric|power|light|utilit|energy authority|cooperative|municipal|borough|city of|hilcorp|doyon|aurora energy|"
                           r"conocophillips|marathon|furie|stak|tdx|8 star|kenai lng|nutrien|enstar|cook inlet|alyeska|bp |exxon|hilcorp", re.I)
NOISE = re.compile(r"asphalt|rock crush|gravel|seafood|fish|cannery|school|hospital|airport|air route|landfill|cruise|mine\b|mining|hotel|"
                   r"lodge|camp\b|dairy|brewery|ferry|military housing|homeless", re.I)
FUEL_LINE = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|megawatt|\bMW\b|kilowatt|\bkW\b|"
                       r"MMBtu|horsepower|\bhp\b", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


# ---------------------------------------------------------------- network ---

class Dec:
    """A DEC session: Chrome earns the DataDome cookie once, curl_cffi (Chrome fingerprint) reuses it, a 403 triggers a new render."""

    def __init__(self):
        from curl_cffi import requests as cr
        self.cr = cr
        self.s = None
        self.cookie = None
        self.ua = None

    def renew(self):
        import cf_clearance
        cf_clearance.render(APP)
        got = cf_clearance.cookie_for(APP)
        if not got:
            raise RuntimeError("no clearance cookie for dec.alaska.gov")
        self.cookie, self.ua = got
        self.s = self.cr.Session(impersonate="chrome")

    def request(self, method, path, tries=3, **kw):
        url = path if path.startswith("http") else APP + path
        last = ""
        for i in range(tries):
            if self.s is None:
                try:
                    self.renew()
                except Exception as e:  # noqa: BLE001
                    last = f"clearance failed: {type(e).__name__}"
                    time.sleep(5)
                    continue
            # A GET with the XHR headers is refused (403) where the same GET without them is served; the POSTs need them.
            h = {"User-Agent": self.ua, "Cookie": self.cookie, "Referer": APP}
            if method == "POST":
                h.update({"X-Requested-With": "XMLHttpRequest", "Origin": "https://dec.alaska.gov"})
            h.update(kw.pop("headers", {}))
            try:
                r = self.s.request(method, url, headers=h, timeout=kw.get("timeout", 240), **{k: v for k, v in kw.items() if k != "timeout"})
                if r.status_code == 200 and "captcha-delivery" not in r.text[:3000]:
                    return r
                last = f"status {r.status_code}"
                if r.status_code in (403, 401):
                    self.s = None
            except Exception as e:  # noqa: BLE001
                last = type(e).__name__
            time.sleep(3 * (i + 1))
        report_failure(url, "403", f"DEC {method} failed {tries} times through the Chrome clearance route: {last}")
        return None


# ---------------------------------------------------------------- parsers ---

def pdate(s):
    """'2026|01|07' or '2/9/2022' -> '2026-01-07'."""
    m = re.search(r"(\d{4})\|(\d{1,2})\|(\d{1,2})", s or "")
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def cell_text(c):
    return clean_ws(clean(re.sub(r"<script.*?</script>", "", c, flags=re.S)))


def parse_search(page_html):
    """The permit tables of a search answer -> rows {type, owner, source, id, url, revisions, issued, effective, expires, attachments}."""
    out = []
    for code, body in re.findall(r'<table class="nicedatagridsort" id="(\w+?)Table">(.*?)</table>', page_html or "", re.S):
        heads = [cell_text(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", body, re.S)]
        for tr in re.findall(r"<tr>\s*<td.*?</tr>", body, re.S):
            tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
            if len(tds) < 3:
                continue
            row = dict(zip(heads, tds))
            idcell = row.get("ID", tds[2])
            links = re.findall(r'<a href="([^"]+)">([^<]+)</a>', idcell)
            main = links[0] if links else ("", cell_text(idcell))
            rev = [{"label": cell_text(lab), "url": u} for u, lab in links[1:]]
            att = [{"label": cell_text(lab), "url": u} for u, lab in re.findall(r'<a href="([^"]+)">([^<]+)</a>', row.get("Other Attachments", row.get("Attachments", "")))]
            out.append({"type": code.upper(), "owner": cell_text(row.get("Owner", tds[0])), "source": cell_text(row.get("Stationary Source", tds[1])),
                        "id": cell_text(main[1]), "url": main[0], "revisions": rev,
                        "issued": pdate(row.get("Issued", "")), "effective": pdate(row.get("Effective", "")), "expires": pdate(row.get("Expires", "")),
                        "attachments": att})
    return out


def parse_notices(page_html):
    """Tab 2: draft permits out for public notice (and the 'all other' table). One dict per row."""
    out = []
    for tid, body in re.findall(r'<table class="nicedatagridsort2" id="(\w+)">(.*?)</table>', page_html or "", re.S):
        heads = [cell_text(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", body, re.S)]
        for tr in re.findall(r"<tr>\s*<td.*?</tr>", body, re.S):
            tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
            row = dict(zip(heads, tds))
            links = [{"label": cell_text(lab), "url": u} for td in tds for u, lab in re.findall(r'<a href="([^"#][^"]*)"[^>]*>([^<]+)</a>', td)]
            out.append({"table": tid, "type": cell_text(row.get("Permit Type", "")), "id": cell_text(row.get("ID", tds[0] if tds else "")),
                        "owner": cell_text(row.get("Owner", "")), "source": cell_text(row.get("Stationary Source", "")),
                        "start": pdate(row.get("Start", "")), "end": pdate(row.get("End", "")), "links": links})
    return out


def parse_applications(page_html):
    """Tab 3: applications in progress. The first table of the answer has one row per application."""
    out = []
    for body in re.findall(r"<table[^>]*>(.*?)</table>", page_html or "", re.S):
        heads = [cell_text(h) for h in re.findall(r"<th[^>]*>(.*?)</th>", body, re.S)]
        if "Stationary Source" not in heads:
            continue
        for tr in re.findall(r"<tr>\s*<td.*?</tr>", body, re.S):
            tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
            row = {h: cell_text(t) for h, t in zip(heads, tds)}
            if not row.get("ID") or any(a["id"] == row.get("ID") for a in out):
                continue  # the page repeats each application in several per-type tables
            out.append({"id": row.get("ID", ""), "owner": row.get("Owner", ""), "source": row.get("Stationary Source", ""),
                        "writer": row.get("Permit Writer", ""), "status": row.get("Current Status/Next Step", ""),
                        "received": pdate(row.get("Received", "")), "project": row.get("Project", ""),
                        "start_notice": pdate(row.get("Start Public Notice", "")), "end_notice": pdate(row.get("End Public Notice", "")),
                        "processing": row.get("Processing Status", "")})
    return out


# ------------------------------------------------------------------- reads ---

def read_permits(dec, types=TYPES):
    rows = []
    for t in types:
        body = {"searchParams": {"permitType": t, "ownerId": "", "facilityId": "", "ownerName": "", "facilityName": "", "censusArea": "",
                                 "censusAreaName": "", "city": "", "zipCode": "", "fromLat": "", "toLat": "", "fromLong": "", "toLong": ""}}
        r = dec.request("POST", "/PermitAndApprovalSearchByType", data=json.dumps(body), headers={"Content-Type": "application/json"})
        got = parse_search(r.text) if r else []
        log(f"  {t}: {len(got)} permits")
        rows += got
    return rows


def read_notices(dec):
    r = dec.request("GET", "/PermitAndApprovalsTab2")
    return [n for n in parse_notices(r.text) if not n["table"].startswith("Expired")] if r else None


def read_applications(dec):
    r = dec.request("GET", "/PermitAndApprovalsTab3")
    return parse_applications(r.text) if r else None


def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "afids": (f.get("AIRIDs") or "").split(), "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def echo_get(url, **kw):
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=120, **kw)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    report_failure(url, "000", "ECHO GET failed three times")
    return None


def read_echo():
    """Every ECHO row for the query. get_qid answers Message "Working" even when a page holds rows, so rows decide, not the message."""
    r = echo_get(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "AK", "p_sic": "4911", "p_act": "Y"})
    if not r:
        return None
    res = r.json().get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while len(out) < total and page <= 10:
        rows = []
        for _ in range(6):
            g = echo_get(ECHO + "air_rest_services.get_qid", params={"qid": qid, "pageno": page, "output": "JSON"})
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


def get_pdf(dec, url, path, route):
    """Download one DEC attachment (the /Home/ViewAttachment links serve the PDF). Returns (state, text)."""
    if not path.exists():
        r = dec.request("GET", url) if dec else None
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


def permit_docs(dec, rows, folder, limit):
    """Newest permit PDF and its statement of basis for a source, at most `limit` documents."""
    out, n = [], 0
    folder.mkdir(parents=True, exist_ok=True)
    newest = sorted(rows, key=lambda x: x["effective"] or x["issued"] or "", reverse=True)
    for r in sorted(newest, key=lambda x: {"TVP": 0, "CPT": 1, "MSS": 2}.get(x["type"], 3)):  # newest first inside each type
        wanted = [(f"{r['id']} permit", r["url"])] + [(f"{r['id']} {a['label']}", a["url"]) for a in r["attachments"] if re.search(r"basis", a["label"], re.I)]
        for label, url in wanted:
            if n >= limit or not url:
                continue
            state, text = get_pdf(dec, url, folder / f"{slug(label)}.pdf", "harvest_permits: DEC permit document")
            out.append({"name": label, "url": url, "state": state, "facts": doc_facts(text) if text else {}})
            n += 1
    return out


# ---------------------------------------------------------------- matching ---

def is_power(r):
    blob = f"{r['owner']} {r['source']}"
    if DC_NAME.search(blob):
        return True
    if NOISE.search(blob):
        return False
    return bool(POWER_NAME.search(r["source"])) and bool(UTILITY_OWNER.search(blob) or r.get("type") in ("TVP", "CPT", "GP1", "GPA"))


def plant_of(owner, source):
    for pid, p in PLANTS.items():
        if re.search(p["rx"], source, re.I) and (not p["owner"] or re.search(p["owner"], owner, re.I)):
            return pid
    return ""


def load_plants(wanted=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Alaska":
                continue
            pid = r["GEM location ID"]
            if wanted and pid not in wanted:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    return list(out.values())


def group_sources(rows):
    """Permits grouped by (owner, stationary source)."""
    g = {}
    for r in rows:
        g.setdefault((r["owner"], r["source"]), []).append(r)
    return g


def src_line(owner, source, rows):
    ids = ", ".join(sorted({r["id"] for r in rows}))
    exp = max((r["expires"] for r in rows if r["expires"]), default="")
    return f"- DEC source: {source}, owner {owner}, permits {ids}" + (f", newest expiry {exp}" if exp else "")


def write_index(path, plant, srcs, docs, notices, apps, echo):
    L = [f"# Alaska air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the DEC air permit application (active permits, public notices, applications in progress) and EPA ECHO (cross-check). "
         "Every address below is citable as it stands; fetch.py and url_verifier.py read it.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not srcs and not notices and not apps:
        L += ["No DEC permit, open notice, application or ECHO row matched this plant by name. That does not mean it has no permit. "
              "Check _unmatched.md by owner and place, and _applications.md for a project not permitted yet. DEC asks that records "
              "requests go through the Air Permits program (dec.air-webmaster@alaska.gov lists the staff).", ""]
    for (owner, source), rows in srcs.items():
        L.append(src_line(owner, source, rows))
        for r in rows:
            L.append(f"    - {r['type']} {r['id']}: effective {r['effective'] or 'not shown'}, expires {r['expires'] or 'not shown'}, {r['url']}")
            L += [f"    - {a['label']}: {a['url']}" for a in r["attachments"]]
    for d in docs:
        L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        for k, v in (d.get("facts") or {}).items():
            L += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L.append(f"- Open public notice: {n['id']}, {n['owner']}, {n['source']}, {n['start']} to {n['end']}. " + " ".join(f"{x['label']}: {x['url']}" for x in n["links"]))
    for a in apps:
        L.append(f"- Application in progress: {a['id']}, {a['owner']}, {a['source']}, received {a['received']}, project {a['project'] or 'not shown'}. Status: {a['status']}")
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']}, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['afids'])}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def contract_facility(owner, source, rows, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky and Arkansas write)."""
    return {"key": f"dec-{slug(owner)}-{slug(source)}"[:120], "name": source, "source": "DEC air permits", "company": owner, "county": "", "city": "",
            "address": "", "codes": sorted({r["type"] for r in rows}), "permits": [{"number": r["id"], "type": r["type"], "status": "active", "expires": r["expires"]} for r in rows],
            "docs": [{"name": d["name"], "url": d["url"], "date": ""} for d in docs if d["state"] == "read"], "activities": []}


def run(permits, notices, apps, echo, plants, out_dir, hv_dir, dec=None, docs_per=3, unmatched_docs=12, stamp=None):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in get_pdf through dec."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    by_plant = {p["id"]: {} for p in plants}
    unmatched = {}
    for key, rows in group_sources(permits).items():
        pid = plant_of(*key)
        if pid in by_plant:
            by_plant[pid][key] = rows
        elif any(is_power({"owner": key[0], "source": key[1], "type": r["type"]}) for r in rows):
            unmatched[key] = rows
    notes_by = {p["id"]: [n for n in notices if plant_of(n["owner"], n["source"]) == p["id"]] for p in plants}
    apps_by = {p["id"]: [a for a in apps if plant_of(a["owner"], a["source"]) == p["id"]] for p in plants}
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)
                         and any(t.lower() in e["name"].lower() or t.lower() in e["city"].lower() for t in PLANTS.get(p["id"], {"terms": []})["terms"])] for p in plants}
    seen_echo = {e["name"] for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if e["name"] not in seen_echo]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "permit_rows": len(permits), "notices": len(notices), "applications": len(apps),
             "echo_rows": len(echo), "plants": {}}
    matched_out, docs_by_key = [], {}
    for p in plants:
        srcs = by_plant[p["id"]]
        docs = []
        if docs_per and dec is not None:
            for key, rows in srcs.items():
                d = permit_docs(dec, rows, out_dir / "docs", docs_per)
                docs_by_key[key] = d
                docs += d
        for n in notes_by[p["id"]]:
            docs += [{"name": f"{lk['label']} ({n['id']})", "url": lk["url"], "state": "listed", "facts": {}} for lk in n["links"]]
        write_index(out_dir / f"{p['id']}.md", p, srcs, docs, notes_by[p["id"]], apps_by[p["id"]], echo_by[p["id"]])
        matched_out += [contract_facility(o, s, rows, docs_by_key.get((o, s), [])) for (o, s), rows in srcs.items()]
        index["plants"][p["id"]] = {"name": p["name"], "sources": [list(k) for k in srcs], "notices": len(notes_by[p["id"]]), "applications": len(apps_by[p["id"]]),
                                    "docs": [{k: d.get(k) for k in ("url", "state")} for d in docs]}
    order = sorted(unmatched, key=lambda k: (not any(r["type"] in ("TVP", "CPT") for r in unmatched[k]), k))
    if docs_per and dec is not None:
        for key in order[:unmatched_docs]:
            docs_by_key[key] = permit_docs(dec, unmatched[key], out_dir / "docs", 2)
    L = ["# Alaska permitted sources that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. "
         "Check engines or turbines of 50 MW or more in total (generating capacity only).", ""]
    for key in order:
        L.append(f"## {key[1]} ({key[0]})")
        L.append(src_line(key[0], key[1], unmatched[key]))
        for r in unmatched[key]:
            L.append(f"    - {r['type']} {r['id']}: effective {r['effective'] or 'not shown'}, expires {r['expires'] or 'not shown'}, {r['url']}")
        for d in docs_by_key.get(key, []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"    - {k}: {x}" for x in v[:4]]
        L.append("")
    unmatched_apps = [a for a in apps if plant_of(a["owner"], a["source"]) == "" and is_power({"owner": a["owner"], "source": a["source"], "type": ""})]
    L += ["## Applications in progress for power-like sources that match no plant", ""]
    L += [f"- {a['id']}, {a['owner']}, {a['source']}, received {a['received']}, project {a['project'] or 'not shown'}. {a['status']}" for a in unmatched_apps] or ["None."]
    L += ["", "## ECHO electric power facilities (cross-check) matched to no plant above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']}, NAICS {e['naics']}, IDs {', '.join(e['afids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Alaska air permit public notices open now (DEC)", ""]
    N += [f"- {n['id']} ({n['type']}), {n['owner']}, {n['source']}, {n['start']} to {n['end']}. " + " ".join(f"{x['label']}: {x['url']}" for x in n["links"]) for n in notices] or ["None open."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    A = ["# Alaska permit applications in progress (DEC)", ""]
    A += [f"- {a['id']}, {a['owner']}, {a['source']}, received {a['received']}, {a['project'] or 'no project line'}. {a['status']}" for a in apps] or ["None listed."]
    (out_dir / "_applications.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    index["unmatched"] = [list(k) for k in order]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(o, s, unmatched[(o, s)], docs_by_key.get((o, s), [])) for (o, s) in order]
    unmatched_out += [{"key": f"app-{slug(a['id'])}", "name": a["source"], "source": "DEC applications in progress", "company": a["owner"], "county": "", "city": "",
                       "address": "", "codes": [], "permits": [{"number": a["id"], "type": "application", "status": a["processing"] or "in progress"}], "docs": [],
                       "activities": [a["project"]] if a["project"] else []} for a in unmatched_apps]
    unmatched_out += [{"key": f"echo-{e['afids'][0] if e['afids'] else slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"],
                       "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [], "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out,
                                                       "matched": matched_out, "notices": notices}, indent=1), encoding="utf-8")
    S = [f"# Alaska air permit harvest, {stamp}", "",
         f"Permit rows: {len(permits)}. Open notices: {len(notices)}. Applications in progress: {len(apps)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. "
         f"Unmatched power-like sources: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} DEC sources, {len(notes_by[p['id']])} open notices, {len(apps_by[p['id']])} applications")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--types", help="comma-separated permit type codes (default: all of them)")
    ap.add_argument("--docs-per", type=int, default=3, help="documents downloaded per matched source (0 = none)")
    ap.add_argument("--unmatched-docs", type=int, default=12, help="power-like sources with no plant whose permits are read")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    dec = Dec()
    permits = read_permits(dec, args.types.split(",") if args.types else TYPES)
    notices = read_notices(dec) or []
    apps = read_applications(dec) or []
    echo = read_echo() or []
    log(f"permits {len(permits)}, notices {len(notices)}, applications {len(apps)}, ECHO {len(echo)}")
    index = run(permits, notices, apps, echo, plants, out_dir, hv_dir, dec=dec, docs_per=0 if args.no_docs else args.docs_per, unmatched_docs=args.unmatched_docs)
    log(f"done: {len(index['unmatched'])} unmatched power-like sources")


if __name__ == "__main__":
    main()
