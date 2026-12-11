"""
Harvest Rhode Island air permit records before a research sweep (scope us-ri).

The Department of Environmental Management (DEM) Office of Air Resources keeps the air permit record on four public pages and one
search site. What was found on 2026-12-10 (dem.ri.gov answers 403 to curl and opens through fetch.py's browser-fingerprint step, which
harvest_lib.get uses):

  1. Operating Permits page: a table of every Title V and State operating permit (facility, permit number, dates, type, PDF).
  2. Preconstruction Permits page: the Major Source Permit Listing PDF (every RI-PSD approval since 1984) and one page per year of
     minor source approvals 2002 to 2016 (company, town, approval number, date, description, PDF). Approvals after 2016 are not posted;
     see ePlover and the human wall in coverage.json.
  3. ePlover (eplover.dem.ri.gov), the public site search: a form that returns facilities by name, town and program. Pre-Construction
     projects of every year (PCMIN, GPEG), their status and permit numbers sit on each FacilityInfo page. Searched here by plant owner
     and facility name, and by town for the Pre-Construction program.
  4. Public notices: the "Public Notices" block on the Office of Air Resources page (current drafts) and the DEM events list (hearings).
  5. EPA ECHO air facility service (cross-check only).

Steps:
  1. Read the five sources.
  2. Match every facility to the scope's GEM plants (RULES) and read the permit PDFs of matched facilities and of power-like or
     data-center-like facilities that match no plant.
  3. Write scopes/us-ri/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and the shared
     batches/us-ri/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

A full run reads about 40 permits and 60 ePlover pages and takes about 15 minutes. Nothing here is cited; the addresses it prints are the
addresses a note may cite.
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
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, get, harvest_out, log_download  # noqa: E402

R = load_scope_module("us-ri", "ri_lib")
L = R.NE
SCOPE = "us-ri"
STATE = "Rhode Island"
OPERATING = f"{R.DEM}/environmental-protection-bureau/air-resources/air-permits/operating-permits"
PRECON = f"{R.DEM}/environmental-protection-bureau/air-resources/air-permits/preconstruction-permits"
OAR = f"{R.DEM}/environmental-protection-bureau/air-resources-oar"
EVENTS = f"{R.DEM}/events"
PLOVER_SEARCH = R.PLOVER + "search.aspx"
AIR_NOTICE = re.compile(r"\bair\b|emission|operating permit|title v|preconstruction|turbine|generator|combustion|cap\b|part \d+", re.I)
POWER_ROW = re.compile(r"power|energy|generat|electric|cogen|turbine|landfill gas|data ?cent|server|fuel cell|steam", re.I)
UA = {"User-Agent": L.UA["User-Agent"]}

# GEM plant name -> facility name pattern, checked by hand against the Operating Permits table and the Major Source Permit Listing 2026-12-10.
RULES = {
    "Manchester Street power station": r"manchester street",
    "Ocean State power station": r"ocean state power(?! dam)",
    "Ocean State power station II": r"ocean state power(?! dam)",
    "Pawtucket Power Associates power station": r"pawtucket power",
    "Rhode Island State energy center": r"rhode island state energy|risec|rhode island energy center",
    "Tiverton power plant": r"tiverton power",
}
# Facilities that have no entry on the Operating Permits table by the name above, kept so the gap is visible in each plant's file.
NOTES = {
    "Pawtucket Power Associates power station": "GEM holds this plant as retired. DEM still lists operating permit RI-18-12 (renewed 2012).",
    "Tiverton power plant": "Tiverton Power is a major source (RI-PSD-5) but is not on the Operating Permits table by that name; read the Major Source Permit Listing and ePlover.",
}


def plants_of(rules, name, city=""):
    """Every GEM plant whose pattern matches (two plants can share one facility: Ocean State power station and II)."""
    return [pid for pid, r in rules.items() if re.search(r["rx"], name, re.I) and (not r["city"] or not city or re.search(r["city"], city, re.I))]


# ------------------------------------------------------------------ pages ---

def read_precon_years(index, first=2002):
    rows = []
    for year, url in sorted(index["years"].items()):
        if year < first:
            continue
        p = get(url, timeout=120)
        got = R.parse_precon_year(p.text) if p.status == "200" else []
        L.log(f"preconstruction {year}: {len(got)} approvals (status {p.status})")
        for g in got:
            g["year"] = year
        rows += got
    return rows


class Plover:
    """The ePlover search form (ASP.NET: a view state is read from the page and posted back)."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update(UA)

    def _form(self):
        t = self.s.get(PLOVER_SEARCH, timeout=90).text
        f = {m.group(1): m.group(2) for m in re.finditer(r'<input[^>]*name="(__VIEWSTATE|__VIEWSTATEGENERATOR|__EVENTVALIDATION)"[^>]*value="([^"]*)"', t)}
        return f

    def cities(self):
        t = self.s.get(PLOVER_SEARCH, timeout=90).text
        sel = re.search(r'<select[^>]*name="ddlCity".*?</select>', t, re.S)
        return [v for v in re.findall(r'<option[^>]*value="([^"]+)"', sel.group(0))] if sel else []

    def search(self, name="", city="", program=""):
        f = self._form()
        f.update({"txtName": name, "txtPloverID": "", "txtStreetName": "", "ddlCity": city, "ddlProgram": program, "btnSearch": "Search"})
        for i in range(3):
            try:
                r = self.s.post(PLOVER_SEARCH, data=f, timeout=120)
                if r.status_code == 200:
                    return R.parse_plover_results(r.text)
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        return []

    def facility(self, pid, folder):
        path = folder / f"plover_{pid}.html"
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
        else:
            r = self.s.get(f"{R.PLOVER}FacilityInfo.aspx?ploverid={pid}", timeout=120)
            text = r.text if r.status_code == 200 else ""
            if text:
                path.write_text(text, encoding="utf-8")
                log_download(path, r.url, "harvest_permits: ePlover facility page")
        return R.parse_plover_facility(text) if text else {"name": "", "address": "", "programs": []}


def operating_docs(row, folder, limit=1):
    if not row["url"]:
        return []
    state, text = L.get_pdf(row["url"], folder / f"op_{L.slug(row['number'])}.pdf", "harvest_permits: DEM operating permit PDF")
    return [{"name": f"Operating permit {row['number']}", "url": row["url"], "date": row["renewed"] or row["issued"], "state": state,
             "facts": L.doc_facts(text) if text else {}}]


def precon_docs(row, folder):
    if not row["url"]:
        return []
    state, text = L.get_pdf(row["url"], folder / f"pc_{L.slug(row['approval'] or row['company'])}.pdf", "harvest_permits: DEM preconstruction approval PDF")
    return [{"name": f"Approval {row['approval']} ({row['company']})", "url": row["url"], "date": row["issued"], "state": state,
             "facts": L.doc_facts(text) if text else {}}]


# ------------------------------------------------------------------ build ---

def op_lines(row, docs):
    out = [f"- Operating permit {row['number']}, {row['name']}, {row['type']}; issued {row['issued'] or 'date not shown'}, renewed {row['renewed'] or 'not shown'}"
           f"{', last revised ' + row['revised'] if row['revised'] else ''}: {row['url'] or row['issued_note'] or 'no document posted'}"]
    for d in docs:
        out.append(f"  - Read ({d['state']}): {d['name']}")
        for k, lab in (("sizes", "size"), ("equipment", "equipment or fuel")):
            out += [f"    - {lab}: {x}" for x in d["facts"].get(k, [])[:3]]
    return out


def run(operating, major, precon, notices, events, plover_hits, echo, plants, out_dir, hv_dir, stamp=None, fetch_op=operating_docs, fetch_pc=precon_docs):
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    rules = L.resolve_rules(plants, RULES)
    by_plant = {p["id"]: {"op": [], "major": [], "precon": [], "plover": [], "echo": [], "notices": []} for p in plants}
    matched, unmatched, un_lines = [], [], []
    folder = out_dir / "docs"
    folder.mkdir(exist_ok=True)
    for row in operating:
        pids = plants_of(rules, row["name"])
        power = bool(POWER_ROW.search(row["name"] + " " + row["type"]))
        docs = fetch_op(row, folder) if (pids or power) else []
        item = L.contract_facility({"key": f"dem-op-{row['number']}", "name": row["name"], "source": "DEM Operating Permits page", "county": "", "city": "",
                                    "codes": ["Operating permit"], "permits": [{"number": row["number"], "type": "Operating", "status": "issued" if row["url"] else "not yet issued",
                                                                                 "date": row["renewed"] or row["issued"]}]}, docs)
        if pids:
            for pid in pids:
                by_plant[pid]["op"].append((row, docs))
            matched.append(item)
        else:
            unmatched.append(item)
            if power:
                un_lines += op_lines(row, docs)
    for row in major:
        for pid in plants_of(rules, row["company"]):
            by_plant[pid]["major"].append(row)
        if not plants_of(rules, row["company"]):
            unmatched.append(L.contract_facility({"key": f"dem-major-{row['number']}", "name": row["company"], "source": "DEM Major Source Permit Listing", "county": "", "city": "",
                                                  "codes": ["Major source"], "permits": [{"number": row["number"], "type": "Preconstruction (major)", "status": "issued", "date": row["issued"]}]}))
    for row in precon:
        pids = plants_of(rules, row["company"], row["town"])
        power = bool(POWER_ROW.search(row["company"] + " " + row["description"])) and re.search(r"generat|turbine|engine|boiler|cogen|data ?cent|\bMW\b|kW|hp\b", row["description"], re.I)
        docs = fetch_pc(row, folder) if (pids or (power and re.search(r"\b\d{3,5}\s*(?:kW|MW|hp)", row["description"], re.I))) else []
        item = L.contract_facility({"key": f"dem-pc-{L.slug(row['approval'] or row['company'])}-{row['year']}", "name": row["company"], "source": "DEM preconstruction approvals",
                                    "city": row["town"], "county": "", "codes": ["Preconstruction approval"],
                                    "permits": [{"number": row["approval"], "type": "Preconstruction", "status": "issued", "date": row["issued"]}]}, docs)
        if pids:
            for pid in pids:
                by_plant[pid]["precon"].append(row)
            matched.append(item)
        elif power:
            unmatched.append(item)
    for hit in plover_hits:
        pids = plants_of(rules, hit["name"], hit["city"])
        info = hit.get("info") or {}
        for pid in pids:
            by_plant[pid]["plover"].append(hit)
        if not pids and hit.get("power"):
            unmatched.append(L.contract_facility({"key": f"plover-{hit['id']}", "name": hit["name"], "source": "DEM ePlover", "city": hit["city"], "county": "", "address": hit["street"],
                                                  "codes": ["ePlover " + hit["id"]], "permits": [{"number": p["project"], "type": p["program"], "status": p["status"], "date": ""}
                                                                                          for p in info.get("programs", []) if p["program"] == "Pre-Construction"]}))
    for e in echo or []:
        pids = plants_of(rules, e["name"], "")
        for pid in pids:
            by_plant[pid]["echo"].append(e)
        if not pids and not any(L.slug(e["name"]).lower() in L.slug(f["name"]).lower() or L.slug(f["name"]).lower() in L.slug(e["name"]).lower() for f in unmatched + matched):
            unmatched.append(L.contract_facility({"key": f"echo-{L.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "county": e["county"], "city": e["city"], "address": e["street"],
                                                  "codes": ["SIC 4911"] + ([f"NAICS {e['naics']}"] if e["naics"] else []), "permits": []}))
    air = [n for n in (notices or []) if AIR_NOTICE.search(n["title"])]
    for n in air:
        for p in plants:
            r = rules.get(p["id"])
            if r and re.search(r["rx"], n["title"], re.I):
                by_plant[p["id"]]["notices"].append(n)
    for p in plants:
        d = by_plant[p["id"]]
        lines = [f"# {p['name']} ({p['id']}), {p['city']}, {p['county']} County", "", f"Air permit records read {stamp}. Addresses are citable as they stand.", ""]
        for row, docs in d["op"]:
            lines += op_lines(row, docs)
        lines += [f"- Major Source Permit Listing: {r['company']}, {r['number']}, issued {r['issued']}, {r['description'][:160]} ({R.DEM}/programs/benviron/air/preperms/mjrlist.pdf)" for r in d["major"]]
        lines += [f"- Preconstruction approval {r['approval']} ({r['year']}), {r['company']}, {r['town']}, issued {r['issued']}, {r['description'][:200]}: {r['url']}" for r in d["precon"]]
        for h in d["plover"]:
            info = h.get("info") or {}
            lines.append(f"- ePlover site {h['id']} {h['name']}, {h['street']} {h['city']}: {R.PLOVER}FacilityInfo.aspx?ploverid={h['id']}")
            lines += [f"  - {x['program']} {x['project']} status {x['status'] or 'not shown'} {x['permit']}".rstrip() for x in info.get("programs", []) if x["program"] != "Emissions Inventory"]
        if not (d["op"] or d["major"] or d["precon"] or d["plover"]):
            lines.append("- No operating permit, major source approval or ePlover site matched this plant.")
        if p["name"] in NOTES:
            lines.append(f"- Note: {NOTES[p['name']]}")
        lines += [f"- EPA ECHO row (cross-check only): {e['name']}, {e['street']}, {e['city']}, status {e['status']}" for e in d["echo"]]
        lines += [f"- Public notice {n['posted']}: {n['title']}, {n['url']}" for n in d["notices"]]
        (out_dir / f"{p['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "_notices.md").write_text("\n".join(
        [f"# DEM air public notices and hearings, {stamp}", "",
         f"{len(notices or [])} notices on the Office of Air Resources page, {len(air)} look like air notices. Only current drafts are posted there; older notices are not listed (see the human wall in coverage.json).", ""] +
        [f"- {n['posted']}: {n['title']}: {n['url']}" for n in air] + ["", "## Hearings and events", ""] + [f"- {e['title']}: {e['url']}" for e in events or []]) + "\n", encoding="utf-8")
    (out_dir / "_unmatched.md").write_text("\n".join([f"# Facilities that match no GEM plant but look like power or data center sites, {stamp}", ""] + (un_lines or ["None."]) +
                                                     [f"- {u['name']} ({u['source']}) {', '.join(p['number'] for p in u['permits'][:3])}" for u in unmatched if u["source"] != "DEM Operating Permits page"][:80]) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps({"stamp": stamp, "operating_rows": len(operating), "major_rows": len(major), "precon_rows": len(precon),
                                                    "matched_plants": [pid for pid, d in by_plant.items() if d["op"] or d["major"] or d["precon"] or d["plover"]],
                                                    "notices": len(notices or []), "echo_rows": len(echo or [])}, indent=1), encoding="utf-8")
    L.write_facilities(hv_dir, matched, unmatched)
    return by_plant


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--first-year", type=int, default=2002, help="first year page of preconstruction approvals to read")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--no-plover", action="store_true")
    args = ap.parse_args()
    out_dir = REPO / "scopes" / args.scope / "work" / "permits"
    harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    op = get(OPERATING, timeout=300)
    if op.status != "200":
        sys.exit(f"Operating Permits page not read (status {op.status})")
    operating = R.parse_operating_permits(op.text)
    L.log(f"{len(operating)} operating permits")
    pc = get(PRECON, timeout=300)
    index = R.parse_precon_index(pc.text) if pc.status == "200" else {"major_list": "", "years": {}}
    major = []
    if index["major_list"]:
        mp = get(index["major_list"], timeout=300)
        major = R.parse_major_list(mp.text) if mp.status == "200" else []
    L.log(f"{len(major)} major source approvals")
    precon = read_precon_years(index, args.first_year)
    oar = get(OAR, timeout=300)
    notices = R.parse_oar_notices(oar.text) if oar.status == "200" else []
    ev = get(EVENTS, timeout=300)
    events = [e for e in (R.parse_events(ev.text) if ev.status == "200" else []) if AIR_NOTICE.search(e["title"])]
    L.log(f"{len(notices)} notices, {len(events)} air events")
    hits = []
    if not args.no_plover:
        pl = Plover()
        folder = out_dir / "docs"
        folder.mkdir(parents=True, exist_ok=True)
        seen = {}
        names = sorted({re.sub(r"\b(power station|power plant|energy center|II)\b", "", n, flags=re.I).strip() for n in (p["name"] for p in plants)}) + ["Invenergy", "Clear River", "data center"]
        for n in names:
            for h in pl.search(name=n):
                seen.setdefault(h["id"], h)
        for city in pl.cities():
            for h in pl.search(city=city, program="Pre Construction"):
                seen.setdefault(h["id"], h)
        for h in list(seen.values()):
            h["power"] = bool(POWER_ROW.search(h["name"]))
            if h["power"] or plants_of(L.resolve_rules(plants, RULES), h["name"], h["city"]):
                h["info"] = pl.facility(h["id"], folder)
        hits = list(seen.values())
        L.log(f"{len(hits)} ePlover sites")
    echo = L.read_echo("RI")
    L.log(f"{len(echo)} ECHO rows")
    fetch_op = (lambda row, folder: []) if args.no_docs else operating_docs
    fetch_pc = (lambda row, folder: []) if args.no_docs else precon_docs
    run(operating, major, precon, notices, events, hits, echo, plants, out_dir, hv, fetch_op=fetch_op, fetch_pc=fetch_pc)
    L.log("done")


if __name__ == "__main__":
    main()
