"""
Harvest Florida air permits before a research sweep (scope us-fl).

The Florida Department of Environmental Protection (DEP), Division of Air Resource Management, issues every air permit in the state except
in the counties whose own air programs hold a delegation (Broward, Miami-Dade, Hillsborough EPC, Pinellas, Duval and Orange keep their own
permit records for minor sources; their big power plants are still DEP Title V and construction permits). The complete record is the Air
Permit Documents Search (APDS), https://fldep.dep.state.fl.us/air/emission/apds/. What was found on 2026-12-10, no sign-in, no CAPTCHA:

  1. default.asp holds the search form (frm_facility: txtFacilityID, txtSIC, selCounty, txtCity, txtSite, txtOwner). The page that the form
     posts to only paints a progress bar; the real call is a GET to listpermits_get_data.asp with the same field names. It returns every
     matching facility with each project (number such as 0310047-025-AV, name, permit activity) and, per issued, proposed or draft version,
     the zip file of the permit documents at https://arm-permit2k.dep.state.fl.us/adh/prod/pdf_permit_zip_files/<facility>.<project>.<type>.<F|P|D>_pdf.zip.
     A statewide SIC 49 search is cut off (6.5 MB), so this script searches SIC 49 and SIC 73 one county at a time (about 8 seconds a county).
     Draft and proposed versions are the public notice stage: a project that has only D or P rows is an application in progress.
  2. A zip is slow (about 6 MB a minute) and holds the permit, the final determination, the notice and the appendices as PDFs. The permit
     documents name the units, engines or turbines and the sizes.
  3. The Siting Coordination Office (power plants of 75 MW and up) and the Public Service Commission are read by harvest_psc.py.

Steps:
  1. Search by county for SIC 49 and 73, then by words (data center names, utility names, project words). Save the results.
  2. Match facilities to GEM plants (fl_lib.PLANT_EXTRA hand patterns, then the plant name words, and the county must agree).
  3. Download the permit zips issued since --since for matched plants and for power or data center leads (never more than --doc-limit a facility).
  4. Write the outputs the sweep and the downstream readers need.

Output, in scopes/us-fl/work/permits/ (what the sweep agents read): one plain-text index per plant (<GEM location id>.md), _unmatched.md, _applications.md
(projects whose newest version is a draft or proposed permit), _notices.md, index.json; the zips and text in work/permits/docs/ (never committed).
batches/us-fl/harvest/facilities.json is the shared shape data_center_fleets.py and build_state_brief.py read. Nothing here stages a record and nothing is
cited; the addresses it prints are the addresses a note may cite.

Usage (from the repo root):
    python scopes/us-fl/harvest_permits.py                         # everything, about an hour
    python scopes/us-fl/harvest_permits.py --plants L100000103820  # one plant
    python scopes/us-fl/harvest_permits.py --match-only            # rebuild the outputs from the saved search results, no network
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import html as htmllib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fl_lib as lib  # noqa: E402
from harvest_lib import REPO, SIZE, YEAR, clean_ws, harvest_out, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-fl"
STATE = "Florida"
APDS = "https://fldep.dep.state.fl.us/air/emission/apds/"
FORM = APDS + "default.asp"
DATA = APDS + "listpermits_get_data.asp"
UA = {"User-Agent": lib.UA}

# Words that find power or data center facilities by site name, and utilities by owner name (the form's boxes match part of the text).
NAME_WORDS = ["Data Center", "Datacenter", "Cloud", "Compute", "Digital", "QTS", "Coresite", "Equinix", "Switch", "Stack", "Vantage",
              "Amazon", "Google", "Meta ", "Microsoft", "Edge", "Cogeneration", "Power Plant", "Generating", "Energy Center", "Peaking",
              "Combined Cycle", "Turbine", "Power Park", "Power Station", "Bloom", "DCIP", "Crusoe"]
OWNER_WORDS = ["Florida Power", "Duke Energy Florida", "Tampa Electric", "JEA", "Jacksonville Electric", "Seminole Electric", "Orlando Utilities",
               "Gainesville", "Lakeland", "Tallahassee", "Municipal Power", "Kissimmee", "Reedy Creek", "Central Florida Tourism", "NextEra",
               "Calpine", "Tenaska", "Northern Star", "Shady Hills", "Hardee Power", "Oleander", "DCIP", "Ascend Performance"]
POWER_SICS = ["49", "73"]
POWER_SITE = re.compile(r"power|energy|generat|cogen|electric|data ?cent|cloud|compute|digital|turbine|peak|steam|utilit|plant|station", re.I)
POWER_DROP = re.compile(r"landfill|waste|sewage|wwtf|disposal|recycl|lime|mine|quarry|asphalt|crematory|sterili|boat|compost|organics|fertiliz|"
                        r"compressor station|space launch|oil storage|brewery|concrete", re.I)
LEAD_TYPES = ("AC", "AF")
# APDS gives the two-digit major SIC only. A SIC 73 (business services) site named like a data center is reported with the data center code 7374 so data_center_fleets.py reads it.
DC_WORDS = re.compile(r"data ?cent|cloud|compute|digital|core ?site|equinix|colocation|switch|stack|vantage|qts|edge|server|hyperscale|\bdc\d|datacenter", re.I)


def log(msg):
    print(msg, flush=True)


# ------------------------------------------------------------------- parsing ---

def parse_counties(form_html):
    """{county name: option value} from the form's County select."""
    out = {}
    for val, name in re.findall(r"<option value='(\d+)'>([^<]+)</option>", form_html):
        if val != "0":
            out[htmllib.unescape(name).strip()] = val
    return out


def parse_facilities(page):
    """Facilities in one listpermits_get_data.asp response: [{id, owner, site, city, county, sic, title_v, projects: [...]}].
    A project is {number, name, type, versions: [{activity, issued, posted, status, zip}]}."""
    out = []
    for blk in page.split('summary="Facility information."')[1:]:
        flat = re.sub(r"\s+", " ", blk)
        vals = [htmllib.unescape(v).strip() for v in re.findall(r'font-weight:bold;">([^<]*)<', flat[:4000])]
        if len(vals) < 7:
            continue
        fac = {"owner": vals[0], "site": vals[1], "city": vals[2], "county": vals[3], "sic": vals[4].split(" - ")[0].strip(),
               "title_v": vals[5], "id": vals[6], "projects": []}
        for pm in re.split(r"Project Number:&nbsp;", flat)[1:]:
            num = re.match(r"\s*([0-9A-Z-]+)", pm)
            name = re.search(r"Project Name:&nbsp;\s*([^<]*)<", pm)
            if not num:
                continue
            proj = {"number": num.group(1), "name": htmllib.unescape(name.group(1)).strip() if name else "",
                    "type": num.group(1).rsplit("-", 1)[-1], "versions": []}
            for row in re.findall(r'<tr align="left">(.*?)</tr>', pm, re.S):
                cells = re.findall(r"<td[^>]*>(.*?)</td>|<td/>", row, re.S)
                tds = re.findall(r"<td(?:[^>]*)/>|<td[^>]*>.*?</td>", row, re.S)
                txt = [clean_ws(re.sub(r"<[^>]+>", "", t)) for t in tds]
                z = re.search(r'href="(https://arm-permit2k[^"]+\.zip)"', row)
                if len(txt) >= 5 and z:
                    proj["versions"].append({"activity": txt[0], "issued": txt[1], "posted": txt[3], "status": txt[4], "zip": z.group(1)})
            if proj["versions"] or proj["number"]:
                fac["projects"].append(proj)
        out.append(fac)
    return out


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


def newest(proj):
    """The project's final version if it has one, else the newest proposed or draft one: (version, stage) where stage is final|proposed|draft."""
    order = {"Final": 0, "Proposed": 1, "Draft": 2}
    vs = sorted(proj["versions"], key=lambda v: (order.get(v["status"], 3), 0))
    if not vs:
        return None, ""
    v = vs[0]
    return v, v["status"].lower()


def when(v):
    return us_date(v.get("issued")) or us_date(v.get("posted"))


# --------------------------------------------------------------------- search ---

def search(params, retries=3, http=None):
    """One APDS search (GET listpermits_get_data.asp): the facility list as parsed dicts."""
    q = {"form_name": "frm_facility", "selCounty": "0", "txtFacilityID": "", "txtSIC": "", "txtSite": "", "txtCity": "", "txtOwner": ""}
    q.update(params)
    for i in range(retries):
        try:
            r = (http or requests.get)(DATA, params=q, headers=UA, timeout=240)
            if r.status_code == 200:
                return parse_facilities(r.text)
            report_failure(DATA + "?" + "&".join(f"{k}={v}" for k, v in q.items() if v and v != "0"), r.status_code)
        except requests.RequestException as e:
            if i == retries - 1:
                report_failure(DATA, "error", type(e).__name__)
        time.sleep(5 * (i + 1))
    return []


def merge(into, facs):
    for f in facs:
        cur = into.setdefault(f["id"], {**f, "projects": []})
        have = {p["number"] for p in cur["projects"]}
        cur["projects"] += [p for p in f["projects"] if p["number"] not in have]


# ------------------------------------------------------------------- matching ---

def county_key(s):
    return re.sub(r"[^a-z]", "", (s or "").lower().replace("saint", "st"))


def pattern_hits(plant, pats, fac):
    ps = pats.get(plant["id"], [])
    head = f"{fac['site']} {fac['owner']}".lower()
    return any(re.search(p, head, re.I) for p in ps)


def facility_matches(plants, pats, fac):
    """[(plant, how)] for one facility. A name pattern ties it, and the county must agree when GEM shows one."""
    out = []
    for p in plants:
        if re.search(r"IRP power station", p["name"], re.I):
            continue
        if pattern_hits(p, pats, fac):
            if p["county"] and county_key(p["county"]) != county_key(fac["county"]):
                continue
            out.append((p, "site or owner name matches the GEM plant name, same county"))
    return out


def is_power(fac):
    if POWER_DROP.search(fac["site"]):
        return False
    return fac["sic"] in ("49", "73") or bool(POWER_SITE.search(fac["site"] + " " + fac["owner"]))


# -------------------------------------------------------------------- documents ---

FACT_KEYS = (("project", re.compile(r"construct|install|modif|new (unit|turbine|engine|generator)|combined cycle|repower|replace|retire", re.I)),
             ("counts", re.compile(r"\b(\d+|one|two|three|four|five|six|eight|ten|twelve)\b.{0,30}(engines?|generators?|turbines?|units?|boilers?)", re.I)),
             ("sizes", SIZE),
             ("maker_model", re.compile(r"general electric|\bGE\b|siemens|mitsubishi|solar turbines|wartsila|rolls[- ]royce|caterpillar|cummins|"
                                        r"kohler|generac|pratt|hitachi|\b7H[AF]|\bLM ?\d{4}|\bSGT|\bM501|\bJ-?class", re.I)),
             ("location", re.compile(r"located (at|in|on|near)|latitude|longitude|UTM|street address|county", re.I)))


def facts_of(text):
    """Equipment lines from permit text (the same keys harvest_permits readers show in the plant index)."""
    return {k: pick(text, rx, 6 if k != "sizes" else 8) for k, rx in FACT_KEYS}


def zip_to_text(path, folder):
    """Extract a permit zip's PDFs and return [(name, text)]."""
    out = []
    try:
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if not n.lower().endswith(".pdf"):
                    continue
                dest = folder / lib.slug(n)
                dest.write_bytes(z.read(n))
                txt = subprocess.run(["pdftotext", "-layout", str(dest), "-"], capture_output=True, text=True, timeout=300).stdout
                out.append((n, txt))
                dest.unlink()  # the zip is kept, the loose PDF is not
    except (zipfile.BadZipFile, OSError, subprocess.SubprocessError):
        pass
    return out


def fetch_zip(url, dest, http=None):
    if dest.exists() and dest.stat().st_size > 1000:
        return True
    for i in range(2):
        try:
            r = (http or requests.get)(url, headers=UA, timeout=900, stream=True)
            if r.status_code == 200:
                tmp = dest.with_suffix(".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                if tmp.read_bytes()[:2] == b"PK":
                    tmp.replace(dest)
                    log_download(dest, url, "harvest_permits: DEP permit zip")
                    return True
                tmp.unlink()
            else:
                report_failure(url, r.status_code)
        except requests.RequestException as e:
            if i:
                report_failure(url, "error", type(e).__name__)
        time.sleep(5)
    return False


def read_docs(fac, since, limit, docs_dir, fetch=None):
    """Permit versions issued or posted since `since` (newest first), downloaded and read: [{name, url, date, state, facts}]."""
    docs_dir.mkdir(parents=True, exist_ok=True)
    cands = []
    for pr in fac["projects"]:
        v, stage = newest(pr)
        if v and when(v) >= since:
            cands.append((when(v), pr, v, stage))
    cands.sort(key=lambda x: x[0], reverse=True)
    out = []
    for date, pr, v, stage in cands[:limit]:
        dest = docs_dir / f"{fac['id']}_{lib.slug(pr['number'])}_{stage}.zip"
        ok = (fetch or fetch_zip)(v["zip"], dest)
        d = {"name": f"{pr['number']} {pr['name']} ({stage})".strip(), "url": v["zip"], "date": date, "state": "read" if ok else "not downloaded",
             "facts": {}}
        if ok and dest.exists():
            parts = [facts_of(t) for _, t in zip_to_text(dest, docs_dir)]
            merged = {}
            for p in parts:
                for k, vs in p.items():
                    cur = merged.setdefault(k, [])
                    cur += [x for x in vs if x not in cur]
            d["facts"] = {k: v2[:8] for k, v2 in merged.items()}
            if not any(d["facts"].values()):
                d["state"] = "saved, no text layer"
        out.append(d)
    return out


# ---------------------------------------------------------------------- output ---

def summary_url(fid):
    return f"{FORM}?facility={fid}"


def search_url(fac):
    return f"{DATA}?form_name=frm_facility&txtFacilityID={fac['id']}"


def fac_line(f, how=""):
    return (f"- Facility {f['id']}, {f['site']} ({f['owner']}), {f['city']}, {f['county'].title()} County, SIC {f['sic']}, Title V {f['title_v']}"
            + (f". Matched: {how}" if how else ""))


def contract_facility(f, docs):
    perms = []
    for pr in f["projects"]:
        v, stage = newest(pr)
        if v:
            perms.append({"number": pr["number"], "type": pr["type"], "status": f"{stage} {when(v)}", "issued": when(v)})
    apps = [{"number": pr["number"], "type": pr["type"], "received": when(newest(pr)[0])} for pr in f["projects"]
            if newest(pr)[1] in ("draft", "proposed")]
    return {"key": f"dep-{f['id']}", "name": f["site"], "source": "Florida DEP Air Permit Documents Search", "company": f["owner"],
            "county": f["county"].title(), "city": f["city"].title(), "address": "", "codes": [f["sic"]] + (["7374"] if f["sic"] == "73" and DC_WORDS.search(f["site"] + " " + f["owner"]) else []), "srn": f["id"],
            "permits": perms, "docs": [{"name": d["name"], "url": d["url"], "date": d["date"]} for d in docs], "applications": apps, "activities": []}


def write_index(path, plant, facs, stamp):
    L = [f"# Florida DEP air permit files for {plant['name']} ({plant['id']})", "",
         "Source: the DEP Air Permit Documents Search (https://fldep.dep.state.fl.us/air/emission/apds/). Every address below is citable as it stands. "
         "A permit zip names staff and company contacts; the files stay under work/ and are never committed.", "",
         f"Harvested: {stamp}. GEM statuses: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: "
         f"{plant['county'] or 'blank'}.", ""]
    if not facs:
        L += ["No DEP facility matched this plant by name and county. That does not mean it has no permit (a retired or cancelled plant often has none, "
              "and a plant GEM names for its owner may be filed under the operator). Search _unmatched.md by city, county and owner.", ""]
    for f, how in facs:
        L += [fac_line(f, how), f"  - Search: {search_url(f)}"]
        for pr in f["projects"][:40]:
            for v in pr["versions"][:3]:
                L.append(f"  - Project {pr['number']} {pr['name']}: {v['activity'] or pr['type']}, {v['status']}, issued {v['issued'] or 'not yet'}, "
                         f"posted {v['posted']}: {v['zip']}")
        for d in f.get("docs", []):
            L.append(f"  - Read {d['name']} ({d['date']}, {d['state']})")
            for k, label in (("project", "Project"), ("counts", "Engine counts"), ("sizes", "Sizes"), ("maker_model", "Maker or model"),
                             ("location", "Location")):
                L += [f"    - {label}: {x}" for x in (d.get("facts") or {}).get(k, [])[:5]]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(plants, facilities, out_dir, hv_dir, since, stamp, fetch=None, doc_limit=4, lead_limit=2):
    """Write every output from the merged facility list. `fetch(url, path)` is injectable (the tests pass a fake)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir = out_dir / "docs"
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    by_plant = {p["id"]: [] for p in plants}
    matched_ids = set()
    for fid, f in facilities.items():
        for p, how in facility_matches(plants, pats, f):
            by_plant[p["id"]].append((f, how))
            matched_ids.add(fid)
    index = {"harvested": stamp, "facilities_listed": len(facilities), "plants": {}}
    matched_out = []
    for p in plants:
        seen = set()
        uniq = [(f, h) for f, h in by_plant[p["id"]] if not (f["id"] in seen or seen.add(f["id"]))]
        for f, _ in uniq:
            f["docs"] = read_docs(f, since, doc_limit, docs_dir, fetch)
        write_index(out_dir / f"{p['id']}.md", p, uniq, stamp)
        matched_out += [contract_facility(f, f["docs"]) for f, _ in uniq]
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["id"] for f, _ in uniq]}
    leads = [f for fid, f in facilities.items() if fid not in matched_ids and is_power(f)
             and any(newest(pr)[0] and when(newest(pr)[0]) >= since and (pr["type"] in LEAD_TYPES + ("AV",) or f["sic"] == "73") for pr in f["projects"])]
    leads.sort(key=lambda f: (f["sic"] != "73", f["site"]))
    unmatched_out, apps = [], []
    L = ["# Florida facilities that look like power or data center sites but match no GEM plant in this batch", "",
         f"Projects with a permit issued, proposed or drafted since {since}, from the DEP Air Permit Documents Search. Each may be a plant outside this batch, "
         "a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power plant at all. Check engines or turbines of 50 MW or more "
         "in total (generating capacity only).", ""]
    for f in leads:
        f["docs"] = read_docs(f, since, lead_limit, docs_dir, fetch)
        L += [f"## {f['site']} ({f['id']})", fac_line(f)]
        for d in f["docs"]:
            L.append(f"- {d['name']} ({d['date']}): {d['url']}")
            L += [f"  - {x}" for x in ((d.get("facts") or {}).get("project", [])[:2] + (d.get("facts") or {}).get("counts", [])[:2])]
        L.append("")
        unmatched_out.append(contract_facility(f, f["docs"]))
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    A = ["# Florida projects whose newest permit version is a draft or proposed permit (the public notice stage)", "",
         "A draft or proposed permit is a project in progress. Find the final permit in the search when it issues; the draft zip holds the application summary.", ""]
    for fid, f in facilities.items():
        if not is_power(f):
            continue
        for pr in f["projects"]:
            v, stage = newest(pr)
            if v and stage in ("draft", "proposed") and when(v) >= since:
                A.append(f"- {f['site']} ({f['id']}, {f['county'].title()} County), project {pr['number']} {pr['name']}: {stage} {when(v)}: {v['zip']}")
                apps.append(pr["number"])
    (out_dir / "_applications.md").write_text("\n".join(A) + "\n", encoding="utf-8")
    index["unmatched"] = [f["id"] for f in leads]
    index["applications"] = apps
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "Florida DEP Air Permit Documents Search (fldep.dep.state.fl.us/air/emission/apds)")
    return index


# ------------------------------------------------------------------------ main ---

def collect(plants, use_cache, folder):
    """Run every search (or read the saved results) and return the merged {facility id: facility}."""
    saved = folder / "search_results.json"
    if use_cache:
        return json.loads(saved.read_text(encoding="utf-8"))["facilities"]
    page = requests.get(FORM, headers=UA, timeout=120)
    counties = parse_counties(page.text)
    log(f"{len(counties)} counties on the form")
    facs = {}
    for name, val in counties.items():
        for sic in POWER_SICS:
            got = search({"selCounty": val, "txtSIC": sic})
            merge(facs, got)
            log(f"{name} SIC {sic}: {len(got)} facilities")
    for w in NAME_WORDS:
        merge(facs, search({"txtSite": w}))
    for w in OWNER_WORDS:
        merge(facs, search({"txtOwner": w}))
    for p in plants:  # plant names, last word of the pattern core
        core = lib.auto_patterns(p["name"])
        if core:
            word = re.sub(r"\\b|\\|\[ -\]", " ", core[0]).strip().split()
            if word:
                merge(facs, search({"txtSite": max(word, key=len).upper()}))
    log(f"{len(facs)} facilities in all")
    saved.write_text(json.dumps({"harvested": time.strftime("%Y-%m-%d %H:%M"), "facilities": facs}), encoding="utf-8")
    return facs


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2023-01-01")
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--match-only", action="store_true", help="rebuild outputs from the saved search results, no network")
    ap.add_argument("--doc-limit", type=int, default=4, help="permit zips read per matched facility")
    args = ap.parse_args()
    out = harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = lib.load_plants(STATE)
    if args.plants:
        keep = set(args.plants.split(","))
        plants = [p for p in plants if p["id"] in keep]
    facs = collect(plants, args.match_only, out)
    stamp = time.strftime("%Y-%m-%d %H:%M")
    fetch = (lambda url, dest: dest.exists()) if args.match_only else None
    index = run(plants, facs, out, hv, args.since, stamp, fetch=fetch, doc_limit=args.doc_limit)
    (out / "_notices.md").write_text(
        "# Florida air permit notices\n\nThe DEP Air Permit Documents Search lists the draft and proposed (public notice) version of each project beside the final one; "
        "_applications.md lists the projects whose newest version is still a draft or proposed permit. Newspaper notices are mirrored at "
        "https://floridapublicnotices.com (search 'Department of Environmental Protection' and the county) and are read by the sweep by hand.\n", encoding="utf-8")
    log(f"done: {len(index['plants'])} plants, {len(index['unmatched'])} unmatched facilities, {len(index['applications'])} draft or proposed projects")


if __name__ == "__main__":
    main()
