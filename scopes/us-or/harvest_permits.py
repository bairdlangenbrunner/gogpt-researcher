"""
Harvest Oregon air permit records before a research sweep (scope us-or).

Oregon has one state air permit authority, the Department of Environmental Quality (DEQ), plus the Lane Regional Air Protection Agency
(LRAPA) in Lane County. The Energy Facility Siting Council (EFSC, staffed by the Oregon Department of Energy) holds the site certificates
of the large plants. Probed 2026-12-10, none needs a login:

  1. Your DEQ Online public records (YDO). Every air permit (Title V, Standard, Simple and Construction ACDP, Notice of Construction,
     general permits for engines), its issued documents and the public notices, through the portal's own JSON service (details in
     scopes/us-or/or_lib.py). A filter on a facility name, a city or a permit number lists the records. Since the Tier 4 streamlined
     data center permit (2024) the data center backup engine fleets are Standard ACDPs here, and the permit PDF lists every engine.
  2. DEQ's older air permit site (documents before November 2024), a plain GET form (SearchResult.asp). Read by source name for each GEM
     plant owner, only to find review reports the new system lacks.
  3. LRAPA's public notice calendar (an RSS feed). Lane County has no GEM gas plant, so it is read for leads only.
  4. EFSC "Facilities Under Review" pages (oregon.gov/energy/facilities). Each project page opens with the technology and megawatts.
  5. EPA ECHO air facility service (cross-check only): get_facilities for SIC 4911, 4931 and 7374 in Oregon.

Steps:
  1. Search YDO for every plant term, owner term, data center operator and each sweep city (or_lib.SWEEP_CITIES) and keep the air records.
  2. Match each to the scope's GEM plants (or_lib.PLANTS). Power-like and data center records that match no plant are kept as leads.
  3. Read the issued permit PDF of each matched record and of the newest leads (--docs a record, --unmatched-docs of the leads): pdftotext,
     then size, engine, turbine and fuel lines. Every save is logged with harvest_lib.log_download.
  4. Write scopes/us-or/work/permits/<plant id>.md, _unmatched.md, _notices.md, _efsc.md, index.json, and the shared
     batches/us-or/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read, plus air_permits.md.

A full run is a few hundred searches and about 150 permit PDFs; plan on 20 to 40 minutes.

    python scopes/us-or/harvest_permits.py                        # everything
    python scopes/us-or/harvest_permits.py --no-docs              # lists and matches only
    python scopes/us-or/harvest_permits.py --plants L100000402206 # one plant

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harvest_lib import REPO, clean, clean_ws, get, harvest_out, report_failure  # noqa: E402
import or_lib as L  # noqa: E402
from or_lib import (AIR_TYPES, ECHO, LEGACY, PLANTS, SCOPE, STATE, UA, Ydo, air_candidate, contract_facility,  # noqa: E402
                    doc_facts, fac_line, is_power, load_plants, log, pick_attachments, plant_of, save_pdf, slug)

EFSC_PAGE = "https://www.oregon.gov/energy/facilities/Pages/EFSC-Project-Updates.aspx"
LRAPA_FEED = "https://www.lrapa-or.gov/events/feed"
GAS_WORDS = re.compile(r"natural gas|gas-fired|combined[- ]cycle|combustion turbine|peaking|reciprocating|hydrogen|generator", re.I)


def fetch(url, tries=3, **kw):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=kw.pop("timeout", 120), **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed three times: {last}")
    return None


# ------------------------------------------------------- legacy air site ---
def parse_legacy(page_html):
    """Rows of the older DEQ air permit search result: source number and name, city, county, permit number and type, document type, year, link."""
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page_html, re.S):
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", c))) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        link = re.search(r'href="([^"]+\.pdf)"', row, re.I)
        if len(cells) < 12 or not link or not re.match(r"\d\d-\d{4}", cells[0]):
            continue
        out.append({"source": cells[0], "name": cells[1], "site": cells[2], "street": cells[3], "city": cells[4].title(),
                    "county": cells[6].title(), "permit": cells[8], "type": cells[9], "doc_type": cells[10], "year": cells[11],
                    "current": cells[13] if len(cells) > 13 else "", "url": link.group(1)})
    return out


def read_legacy(name):
    r = fetch(LEGACY + "SearchResult.asp", params={"sourcenumber": "", "sourcename": name, "streetaddress": "", "city": "", "zip": "",
                                                     "county": "", "deqregion": "", "permitnumber": "", "permittype": ""})
    return parse_legacy(r.text) if r else []


# ---------------------------------------------------------------- notices ---
def parse_lrapa_feed(xml):
    """RSS items of LRAPA's public notice calendar -> notices about air permits."""
    out = []
    for item in re.findall(r"<item>(.*?)</item>", xml or "", re.S):
        title = clean_ws(htmllib.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", (re.search(r"<title>(.*?)</title>", item, re.S) or [None, ""])[1])))
        link = clean_ws((re.search(r"<link>(.*?)</link>", item, re.S) or [None, ""])[1])
        date = (re.search(r"<pubDate>(.*?)</pubDate>", item, re.S) or [None, ""])[1]
        try:
            d = time.strftime("%Y-%m-%d", time.strptime(date[:16].strip(), "%a, %d %b %Y"))
        except ValueError:
            d = ""
        if link and re.search(r"permit|acdp|air|title v|notice", title, re.I):
            out.append({"business": title, "location": "Lane County", "deadline": "", "date": d, "description": title,
                        "links": [{"label": "LRAPA notice", "url": link}]})
    return out


def read_lrapa():
    page = get(LRAPA_FEED, timeout=120)
    return parse_lrapa_feed(page.text) if page.status == "200" else []


def air_notice(n):
    return n.get("program", "").lower().startswith("air") or "acdp" in n.get("application", "").lower() or "air" in n.get("application", "").lower()


# ------------------------------------------------------------------ EFSC ---
def parse_efsc_list(page_html):
    """Facilities Under Review on the EFSC project updates page: [{name, url}]."""
    out, seen = [], set()
    m = re.search(r"Facilities Under Review(.*?)(?:Facility Siting in Oregon|</nav>)", page_html, re.S)
    for href, txt in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', m.group(1) if m else page_html, re.S):
        name = clean(txt)
        href = htmllib.unescape(href)
        if "/energy/facilities/Pages/" not in href or not name or href.lower() in seen:
            continue
        if re.search(r"efsc-project-updates|facilities-under-efsc|federal-facilities|default", href, re.I):
            continue
        seen.add(href.lower())
        out.append({"name": name, "url": href if href.startswith("http") else "https://www.oregon.gov" + href})
    return out


def parse_efsc_project(page_html):
    t = clean(page_html)
    i = t.find("Under Review")
    body = t[i:] if i >= 0 else t
    first = re.search(r"((?:The|This)\s[^.]{20,400}(?:megawatt|MW|facility)[^.]{0,300}\.)", body)
    gas = [s.strip() for s in re.split(r"(?<=[.])\s+", body) if GAS_WORDS.search(s) and 30 < len(s) < 400][:4]
    return {"summary": first.group(1).strip() if first else "", "gas_lines": gas}


def read_efsc():
    page = get(EFSC_PAGE, timeout=120)
    if page.status != "200":
        return []
    projects = parse_efsc_list(page.text)
    for p in projects:
        pg = get(p["url"], timeout=120)
        p.update(parse_efsc_project(pg.text) if pg.status == "200" else {"summary": "", "gas_lines": []})
    return projects


# ------------------------------------------------------------------- ECHO ---
def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "afids": (f.get("AIRIDs") or "").split(), "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def read_echo():
    out, seen = [], set()
    for sic in ("4911", "4931", "7374"):
        r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "OR", "p_sic": sic, "p_act": "Y"})
        if not r:
            continue
        res = r.json().get("Results") or {}
        qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
        got, page = 0, 1
        while got < total and page <= 10:
            rows = []
            for _ in range(6):
                g = fetch(ECHO + "air_rest_services.get_qid", params={"qid": qid, "pageno": page, "output": "JSON"})
                rows = parse_echo(g.json()) if g else []
                if rows:
                    break
                time.sleep(3)
            if not rows:
                break
            got += len(rows)
            for e in rows:
                key = (e["name"], e["street"])
                if key not in seen:
                    seen.add(key)
                    out.append(e)
            page += 1
    return out


# ------------------------------------------------------------- documents ---
def record_docs(ydo, f, folder, limit):
    """The issued documents of one permit record: the attachments YDO lists, the newest permit first."""
    atts = pick_attachments(ydo.issuances(f["product"], f["rid"]), limit)
    out = []
    for i, a in enumerate(atts):
        state, text = save_pdf(ydo, a, folder / f"{slug(f['number'])}_{f['rid']}_{i}_{slug(a['name'])[:50]}.pdf",
                               "harvest_permits: YDO permit document")
        out.append({"name": a["name"][:120], "url": ydo.file_url(a["schema"], a["rid"]), "state": state,
                    "facts": doc_facts(text) if text else {}, "date": a["date"]})
    if not atts:
        out.append({"name": f"permit record {f['number']}", "url": f["review"], "state": "listed", "facts": {}, "date": f["issued"]})
    return out


def notice_docs(ydo, n, limit=3):
    out = []
    for a in pick_attachments(ydo.submittal(n["product"], n["rid"]), limit):
        out.append({"label": a["name"][:80], "url": ydo.file_url(a["schema"], a["rid"])})
    return out


# ------------------------------------------------------------------ write ---
def newest_first(rows):
    return sorted(rows, key=lambda f: f["issued"] or "", reverse=True)


def write_index(path, plant, facs, docs, notices, echo, legacy):
    L_ = [f"# Oregon air permit files for {plant['name']} ({plant['id']})", "",
          "Sources: DEQ's Your DEQ Online public records (permits and issued documents), DEQ's older air permit site, public comment notices and "
          "EPA ECHO (cross-check). The permit record address is a page DEQ's app opens; the permit PDF is read through the app's file service.", "",
          f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
          f"GEM statuses: {', '.join(sorted(plant['statuses']))}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not facs and not notices and not legacy:
        L_ += ["No permit record, notice or older record matched this plant by name. That does not mean it has no permit. A plant not built "
               "yet has none until DEQ acts, and a plant filed under a project company name needs a search by owner and address.", ""]
    L_ += [fac_line(f) for f in facs]
    for d in docs:
        L_.append(f"- Document ({d['state']}): {d['name']}, {d['url'].split('?token=')[0]}")
        for k, v in (d.get("facts") or {}).items():
            L_ += [f"    - {k}: {line}" for line in v]
    for n in notices:
        L_.append(f"- DEQ notice {n.get('date', '')}: {n['business']} ({n.get('application', '')}), comments to {n.get('deadline') or 'date not shown'}")
    for g in legacy[:12]:
        L_.append(f"- Older record: {g['name']} {g['permit']} {g['doc_type']} {g['year']}: {g['url']}")
    for e in echo:
        L_.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['afids'])}")
    path.write_text("\n".join(L_) + "\n", encoding="utf-8")


def run(records, notices, echo, efsc, plants, out_dir, hv_dir, ydo=None, docs_limit=3, unmatched_docs=40, legacy=None, stamp=None, fetch_docs=record_docs):
    """Match, write the per-plant indexes and the shared files. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    legacy = legacy or {}
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for f in records:
        pid = plant_of(f)
        if pid in by_plant:
            by_plant[pid].append(f)
        elif L.loose_plants(f) and not NOISE_TYPES_RX.search(f["type"]):
            for lp in L.loose_plants(f):
                if lp in by_plant:
                    by_plant[lp].append({**f, "how": "owner name and city only, check it is this plant"})
        elif air_candidate(f):
            unmatched.append(f)
    rx = lambda pid: PLANTS.get(pid, {"rx": "(?!)"})["rx"]  # noqa: E731
    notes_by = {p["id"]: [n for n in notices if re.search(rx(p["id"]), n["business"], re.I)] for p in plants}
    echo_by = {p["id"]: [e for e in echo if re.search(rx(p["id"]), e["name"], re.I)] for p in plants}
    echo_only = [e for e in echo if not any(e in v for v in echo_by.values())]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "records": len(records), "notices": len(notices), "echo_rows": len(echo),
             "efsc_projects": len(efsc), "plants": {}}
    matched_out, doc_by = [], {}
    for p in plants:
        facs = newest_first(by_plant[p["id"]])
        docs = []
        for f in facs[:6]:
            d = fetch_docs(ydo, f, out_dir / "docs", docs_limit) if ydo else []
            doc_by[(f["number"], f["rid"])] = d
            docs += d
        for n in notes_by[p["id"]]:
            for lk in n["links"]:
                docs.append({"name": f"{lk['label']} ({n['business'][:80]})", "url": lk["url"], "state": "listed", "facts": {}})
        write_index(out_dir / f"{p['id']}.md", p, facs, docs, notes_by[p["id"]], echo_by[p["id"]], legacy.get(p["id"], []))
        matched_out += [contract_facility(f, doc_by.get((f["number"], f["rid"]), [])) for f in facs]
        index["plants"][p["id"]] = {"name": p["name"], "facilities": [f["number"] for f in facs], "notices": len(notes_by[p["id"]]),
                                    "docs": [{"url": d["url"].split("?token=")[0], "state": d["state"]} for d in docs]}
    unmatched = newest_first({(f["number"], f["rid"]): f for f in unmatched}.values())
    for f in unmatched[:unmatched_docs]:
        if ydo:
            doc_by[(f["number"], f["rid"])] = fetch_docs(ydo, f, out_dir / "docs", docs_limit)
    U = ["# Oregon air permit records that look like power or data center sites but match no GEM plant in this batch", "",
         "Each may be a plant outside this batch, a plant GEM lacks, a backup engine fleet at a data center or another site, or not a power "
         "plant at all (compressor stations and gas utility sites are listed on purpose). Check engines or turbines of 50 MW or more in total "
         "(generating capacity only; summed backup nameplate counts for a data center).", ""]
    for f in unmatched:
        U += [f"## {f['name']} ({f['number']})", fac_line(f)]
        for d in doc_by.get((f["number"], f["rid"]), []):
            U.append(f"- Document ({d['state']}): {d['name']}, {d['url'].split('?token=')[0]}")
            for k, v in (d.get("facts") or {}).items():
                U += [f"    - {k}: {x}" for x in v[:4]]
        U.append("")
    U += ["## ECHO electric power and data center facilities (cross-check) not matched above", ""]
    U += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['afids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(U) + "\n", encoding="utf-8")
    N = ["# Oregon air permit public comment notices (DEQ Your DEQ Online and LRAPA)", ""]
    N += [f"- {n['date']}: {n['business']} ({n.get('application', '')}) {n.get('location', '')}, comments to {n.get('deadline') or 'date not shown'}"
          for n in notices] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    E = ["# Oregon Energy Facility Siting Council projects under review or operating (EFSC project updates page)", ""]
    for p in efsc:
        E += [f"## {p['name']}", f"- Page: {p['url']}", f"- Summary: {p.get('summary') or 'not shown'}"]
        E += [f"- Gas or generator line: {g}" for g in p.get("gas_lines", [])]
        E.append("")
    (out_dir / "_efsc.md").write_text("\n".join(E) + "\n", encoding="utf-8")
    index["unmatched"] = [f["number"] for f in unmatched]
    index["echo_only"] = [e["name"] for e in echo_only]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(f, doc_by.get((f["number"], f["rid"]), [])) for f in unmatched]
    unmatched_out += [{"key": f"echo-{e['afids'][0] if e['afids'] else slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "",
                       "county": e["county"], "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [],
                       "permits": [], "docs": [], "activities": []} for e in echo_only]
    (hv_dir / "facilities.json").write_text(json.dumps({"harvested": index["harvested"], "plants": index["plants"], "unmatched": unmatched_out,
                                                       "matched": matched_out, "notices": notices, "efsc": efsc}, indent=1), encoding="utf-8")
    S = [f"# Oregon air permit harvest, {stamp}", "",
         f"Air permit records kept: {len(records)}. Notices: {len(notices)}. ECHO rows: {len(echo)}. EFSC projects: {len(efsc)}. "
         f"Plants: {len(plants)}. Unmatched power-like or data center records: {len(unmatched)}.", ""]
    S += [f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} permit records, {len(notes_by[p['id']])} notices" for p in plants]
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def collect_records(ydo, terms, max_pages=12):
    """Every air permit record the filter terms find, deduplicated by record id, with the term that found it."""
    seen = {}
    for t in terms:
        for f in ydo.search_permits(t, max_pages=max_pages):
            if f["rid"] in seen or NOISE_TYPES_RX.search(f["type"]) or not AIR_TYPES.search(f["type"]):
                continue
            f["found_by"] = t
            seen[f["rid"]] = f
        log(f"{t}: {len(seen)} air records so far")
    return list(seen.values())


NOISE_TYPES_RX = L.NOISE_TYPES


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--plants", help="comma-separated GEM location IDs (default: every plant)")
    ap.add_argument("--unmatched-docs", type=int, default=40, help="power-like or data center records with no plant whose documents are read")
    ap.add_argument("--docs", type=int, default=3, help="documents read per permit record")
    ap.add_argument("--no-docs", action="store_true", help="indexes only, no PDF downloads")
    ap.add_argument("--no-sweep", action="store_true", help="skip the city and data center operator sweeps (plant and owner terms only)")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = load_plants(set(args.plants.split(",")) if args.plants else None)
    ydo = Ydo()
    terms = [t for p in plants for t in PLANTS.get(p["id"], {}).get("terms", [])] + L.OWNER_TERMS
    if not args.no_sweep:
        terms += L.DC_TERMS + L.SWEEP_CITIES
    records = collect_records(ydo, list(dict.fromkeys(terms)))
    notices = [n for n in ydo.search_notices("") if air_notice(n)]
    if not args.no_docs:
        for n in notices:
            if is_power(n | {"name": n["business"]}):
                n["links"] = [{"label": d["label"], "url": d["url"]} for d in notice_docs(ydo, n)]
    notices += read_lrapa()
    echo = read_echo()
    efsc = read_efsc()
    legacy = {}
    for p in plants:
        for t in PLANTS.get(p["id"], {}).get("terms", [])[:1]:
            legacy.setdefault(p["id"], []).extend(read_legacy(t))
    log(f"records {len(records)}, notices {len(notices)}, ECHO {len(echo)}, EFSC {len(efsc)}")
    index = run(records, notices, echo, efsc, plants, out_dir, hv_dir, ydo=None if args.no_docs else ydo, docs_limit=args.docs,
                unmatched_docs=args.unmatched_docs, legacy=legacy)
    log(f"done: {len(index['unmatched'])} unmatched power-like or data center records")


if __name__ == "__main__":
    main()
