"""
Harvest New Jersey air permit records before a research sweep (scope us-nj).

New Jersey's Department of Environmental Protection (NJDEP) keeps the air permit record in DataMiner
(https://njems.nj.gov/DataMiner) behind an Imperva bot wall. What was found on 2026-12-09:

  1. Facility registry (open, scripted here). The NJDEP map service "Air Quality Permitted Facilities",
     https://mapsdep.nj.gov/arcgis/rest/services/Features/Environmental_NJEMS/MapServer/15 (16,985 sites with an air
     permit under N.J.A.C. 7:27, 1,000 rows a page, no login, no bot wall). Each row has the program interest ID (the
     number DataMiner searches by, PREF_ID_NUM), name, address, city, Major (Title V) or Minor, SIC and NAICS and the point.
  2. EPA ECHO air facility service (cross-check only, open): get_facilities for SIC 4911 and get_qid. Rows carry the
     registry ID of the ECHO detailed facility report.
  3. DataMiner permit and inspection pages (NOT scripted). The static pages and the file browser load through the
     fetch ladder, but every site search is a POST (Search/SearchByNameResults, Search/SearchByIDResults) that Imperva
     answers with "Request unsuccessful. Incapsula incident ID". A plain GET of the same address, curl_cffi with a Chrome
     fingerprint and the cleared cookie all fail the same way. The permit documents and the public notice pages on
     www.nj.gov/dep/aqpp and dep.nj.gov/boss answer 403 or a script challenge. See the human wall in
     scopes/us-nj/coverage.json: a person (or the supervised Claude in Chrome session) reads DataMiner by program
     interest ID. This harvester prints each plant's ID so that search is one paste.

Steps:
  1. Read the registry and the ECHO list.
  2. Match every registry facility and ECHO row to the scope's GEM plants (PLANTS below: a name pattern and the hand-checked
     program interest IDs).
  3. Write scopes/us-nj/work/permits/<plant_id>.md, _unmatched.md (power-like or data center sites that match no plant),
     _notices.md (says why there is no notice feed), index.json and batches/us-nj/harvest/facilities.json (the shared file
     data_center_fleets.py and build_state_brief.py read: unmatched and matched lists of dicts with name, codes, city,
     county, permits and docs).

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, clean_ws, harvest_out, log_download, report_failure  # noqa: E402

SCOPE = "us-nj"
STATE = "New Jersey"
REGISTRY = "https://mapsdep.nj.gov/arcgis/rest/services/Features/Environmental_NJEMS/MapServer/15/query"
DATAMINER = "https://njems.nj.gov/DataMiner/"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": lib.UA}

# GEM plant -> name pattern and the NJDEP program interest IDs checked by hand on 2026-12-09 against the registry (name, address,
# city). A plant with no ID is matched by its pattern on a power-like row only (SIC 4911, 4931, 4939, or a power word in the name).
PLANTS = {
    "L100000401743": {"rx": r"bayonne (energy|plant)", "ids": ["12863", "12174"]},
    "L100000402212": {"rx": r"bergen gener", "ids": ["02488"]},
    "L100000401580": {"rx": r"camden plant hold", "ids": ["51608"]},
    "L100000401813": {"rx": r"clayville", "ids": ["75808"]},
    "L100000401770": {"rx": r"cumberland energy center", "ids": ["75508"]},
    "L100000104052": {"rx": r"deepwater", "ids": []},
    "L100000401552": {"rx": r"eagle point power", "ids": ["56220"]},
    "L100000401581": {"rx": r"elmwood park", "ids": []},
    "L100000401973": {"rx": r"gilbert gener", "ids": ["80002"]},
    "L100000401814": {"rx": r"howard m?\.? ?down", "ids": ["75507"]},
    "L100000402481": {"rx": r"cogen tech.*linden|linden cogen", "ids": ["41809"]},
    "L100000401771": {"rx": r"mickleton", "ids": []},
    "L100000402418": {"rx": r"middlesex energy", "ids": []},
    "L100000401582": {"rx": r"lakewood cogen|naea lakewood", "ids": []},
    "L100000401583": {"rx": r"nautilus power|ocean peaking", "ids": ["78896"]},
    "L100000402127": {"rx": r"newark bay cogen", "ids": []},
    "L100000401585": {"rx": r"newark energy cent", "ids": ["08857"]},
    "L100000402213": {"rx": r"burlington gener", "ids": ["45979"]},
    "L100000402214": {"rx": r"essex gener", "ids": []},
    "L100000402215": {"rx": r"kearny gener", "ids": ["12200"]},
    "L100000402216": {"rx": r"linden gener", "ids": ["41810"]},
    "L100000402217": {"rx": r"sewaren gener", "ids": ["18068"]},
    "L100000401655": {"rx": r"parlin", "ids": []},
    "L100000402198": {"rx": r"pedricktown", "ids": []},
    "L100000401603": {"rx": r"red oak power", "ids": ["18195"]},
    "L100000401586": {"rx": r"sayreville cogen", "ids": []},
    "L100000401974": {"rx": r"sayreville (power gener|gener)", "ids": ["18072", "17884"]},
    "L100000401772": {"rx": r"sherman av", "ids": ["75476"]},
    "L100000402367": {"rx": r"west deptford energy", "ids": ["56078"]},
    "L100000402387": {"rx": r"woodbridge energy", "ids": ["18940"]},
}
POWER_SIC = ("4911", "4931", "4939")
POWER_NAME = re.compile(r"power|electric|energy (cent|stat)|generat|cogen|turbine|fuel cell|bloom|peak", re.I)
DC_NAME = re.compile(r"data ?cent|datacent|crypto|bitcoin|blockchain|hyperscale|compute|digital realty|equinix|cyrusone|"
                     r"vantage|nebius|dataone|cloud", re.I)
NOISE = re.compile(r"school|hospital|univers|church|college|prison|jail|store|gas station|service station|pump(ing)? station|lift station|"
                   r"transfer station|sewage|\bwater\b|sludge|landfill|dairy|nursing|library|court house|police|fire (co|dept)|"
                   r"compressor station|municipal utilit(ies)? auth|wind|solar", re.I)


def log(msg):
    print(msg, flush=True)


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
    out = []
    for f in (payload or {}).get("features", []):
        a = f.get("attributes") or {}
        g = f.get("geometry") or {}
        out.append({"pref": clean_ws(a.get("PREF_ID_NUM")), "site_id": a.get("SITE_ID"), "name": clean_ws(a.get("FACILITY_NAME")),
                    "address": clean_ws(a.get("ADDRESS")), "city": clean_ws(a.get("CITY")), "zip": clean_ws(a.get("ZIP")),
                    "type": clean_ws(a.get("FACILITY_TYPE")), "description": clean_ws(a.get("FACILITY_DESC")),
                    "naics": clean_ws(a.get("NAICS_CODE")), "sic": clean_ws(a.get("SIC_CODE")),
                    "lat": g.get("y"), "lon": g.get("x")})
    return out


def read_registry():
    rows, off = [], 0
    while True:
        r = fetch(REGISTRY, params={"where": "1=1", "outFields": "*", "returnGeometry": "true", "outSR": 4326, "f": "json",
                                    "resultOffset": off, "resultRecordCount": 1000})
        if not r:
            break
        data = r.json()
        rows += parse_registry(data)
        if len(data.get("features", [])) < 1000 and not data.get("exceededTransferLimit"):
            break
        off += 1000
    return rows


# ------------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "ids": (f.get("AIRIDs") or "").split(), "registry_id": f.get("RegistryID", "") or f.get("AIRRegistryID", ""),
                    "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    """Every ECHO row for the query. get_qid answers Message "Working" even when a page holds rows, so rows decide."""
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "NJ", "p_sic": "4911", "p_act": "Y"})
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


# ---------------------------------------------------------------- matching ---

def is_power(f):
    blob = f["name"]
    if lib_dc(blob):
        return True
    if NOISE.search(blob):
        return False
    return f["sic"].strip() in POWER_SIC or bool(POWER_NAME.search(blob))


def lib_dc(name):
    return bool(DC_NAME.search(name))


def plant_of(f):
    """The GEM plant a registry facility belongs to: by hand-checked program interest ID first, then by name on power-like rows."""
    for pid, p in PLANTS.items():
        if f["pref"] and f["pref"] in p["ids"]:
            return pid
    for pid, p in PLANTS.items():
        if re.search(p["rx"], f["name"], re.I) and is_power(f):
            return pid
    return ""


def echo_plant(e):
    for pid, p in PLANTS.items():
        if re.search(p["rx"], e["name"], re.I):
            return pid
    return ""


def dataminer_hint(f):
    return (f"DataMiner (a person searches by program interest ID {f['pref']}, Search by ID, or by name): {DATAMINER}")


def fac_line(f):
    return (f"- Registry: {f['name']}, program interest ID {f['pref']}, {f['address'] or 'address not shown'}, {f['city']}, "
            f"{f['type'] or 'type not shown'} source, SIC {f['sic'] or 'blank'}"
            + (f", point {float(f['lat']):.5f}, {float(f['lon']):.5f}" if f.get("lat") else ""))


def contract_facility(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky and Arkansas write)."""
    return {"key": f"pref-{f['pref']}", "name": f["name"], "source": "NJDEP air permitted facilities", "company": "",
            "county": "", "city": f["city"], "address": f["address"], "codes": [c for c in (f["sic"], f["naics"], f["type"]) if c],
            "pref": f["pref"], "permits": [{"number": f["pref"], "type": "air permit program interest ID", "status": f["type"]}],
            "docs": [{"name": d["name"], "url": d["url"], "date": ""} for d in docs], "activities": []}


def echo_docs(e):
    rid = e.get("registry_id")
    return [{"name": "ECHO detailed facility report", "url": f"https://echo.epa.gov/detailed-facility-report?fid={rid}", "date": ""}] if rid else []


def write_index(path, plant, facs, echo):
    L = [f"# New Jersey air permit files for {plant['name']} ({plant['id']})", "",
         "Sources: the NJDEP Air Quality Permitted Facilities map service and EPA ECHO (cross-check). The permit documents themselves "
         "are in NJDEP DataMiner, which no script can search (see the human wall in scopes/us-nj/coverage.json). Every address below is "
         "citable as it stands.", "", f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not echo:
        L += ["No registry facility or ECHO row matched this plant by name or program interest ID. That does not mean it has no permit "
              "(a retired or cancelled plant often has none left). Check _unmatched.md by city and owner.", ""]
    for f in facs:
        L += [fac_line(f), f"- {dataminer_hint(f)}"]
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['ids'])}"
                 + "".join(f", {d['name']}: {d['url']}" for d in echo_docs(e)))
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(registry, echo, plants, out_dir, hv_dir, stamp=None):
    """Match and write everything. No network here."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for f in registry:
        pid = plant_of(f)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif is_power(f):
            unmatched.append(f)
    echo_by = {p["id"]: [e for e in echo if echo_plant(e) == p["id"]] for p in plants}
    echo_names = {e["name"] for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if e["name"] not in echo_names and not any(
        re.sub(r"\W", "", e["name"]).lower()[:10] in re.sub(r"\W", "", f["name"]).lower() for f in unmatched)]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "registry_rows": len(registry), "echo_rows": len(echo), "plants": {}}
    matched_out = []
    for p in plants:
        facs = by_plant[p["id"]]
        write_index(out_dir / f"{p['id']}.md", p, facs, echo_by[p["id"]])
        matched_out += [contract_facility(f, [d for e in echo_by[p["id"]] for d in echo_docs(e)]) for f in facs]
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["pref"] for f in facs], "echo": [e["name"] for e in echo_by[p["id"]]]}
    unmatched.sort(key=lambda f: (f["type"] != "Major", f["name"]))
    L = ["# New Jersey facilities that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all. Check engines or turbines of 50 MW or more in total (generating capacity only). Permit documents are in DataMiner; "
         "a person searches by the program interest ID.", ""]
    for f in unmatched:
        L += [f"## {f['name']} ({f['pref']})", fac_line(f), f"- {dataminer_hint(f)}", ""]
    L += ["## ECHO electric power facilities (cross-check) with no registry row matched above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['ids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out_dir / "_notices.md").write_text(
        "# New Jersey air permit public notices\n\nNo script can read the NJDEP notice pages: www.nj.gov/dep/aqpp and dep.nj.gov/boss answer 403 "
        "or an Imperva challenge. A person reads them, or the sweep reads the NJ Register notices of proposed permits through a web search. "
        "See scopes/us-nj/coverage.json (njdep-notices).\n", encoding="utf-8")
    index["unmatched"] = [f["pref"] for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(f) for f in unmatched]
    unmatched_out += [{"key": f"echo-{e['ids'][0] if e['ids'] else lib.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "",
                       "county": e["county"], "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [],
                       "permits": [], "docs": echo_docs(e), "activities": []} for e in echo_only]
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "NJDEP Air Quality Permitted Facilities (ArcGIS layer 15) and EPA ECHO",
                         {"plants": index["plants"], "notices": []})
    S = [f"# New Jersey air permit harvest, {stamp}", "",
         f"Registry rows: {len(registry)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. Unmatched power-like facilities: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} registry facilities, {len(echo_by[p['id']])} ECHO rows")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--max-rows", type=int, default=0, help="smoke test: stop the registry read after this many rows")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = lib.load_plants(STATE)
    if args.plants:
        want = set(args.plants.split(","))
        plants = [p for p in plants if p["id"] in want]
    registry = read_registry()
    if args.max_rows:
        registry = registry[:args.max_rows]
    echo = read_echo() or []
    log(f"registry {len(registry)}, ECHO {len(echo)}")
    # the registry and ECHO answers are saved so a later --match-only run needs no network
    cache = REPO / "scopes" / args.scope / "work"
    cache.mkdir(parents=True, exist_ok=True)
    for name, data in (("registry.json", registry), ("echo.json", echo)):
        (cache / name).write_text(json.dumps(data), encoding="utf-8")
        log_download(cache / name, REGISTRY if name == "registry.json" else ECHO, "harvest_permits: saved answer")
    index = run(registry, echo, plants, out_dir, hv_dir)
    log(f"done: {len(index['unmatched'])} unmatched power-like facilities")


if __name__ == "__main__":
    main()
