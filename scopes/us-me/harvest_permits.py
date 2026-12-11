"""
Harvest Maine air emission license records before a research sweep (scope us-me).

Maine's Department of Environmental Protection (DEP), Bureau of Air Quality, licenses every air source. What was found on 2026-12-10
with no login and no script engine:

  1. License lists. Two "What's New" tables on www.maine.gov/tools/whatsnew/index.php, one per license class: topic "DEP Title V"
     (major sources, 9 pages) and topic "DEP Minor Source" (Chapter 115 sources, 15 pages). Each row is facility, county, town,
     license number (a link to the PDF under /dep/ftp/AIR/licenses/) and the date effective. These tables hold every finalized
     air license, including each amendment and renewal, so they are the permit record for the state. Draft licenses go to public
     comment (see 2).
  2. Comment page. https://www.maine.gov/dep/comment/index.html lists every DEP item open for comment (air comment pages are
     /dep/air/permits/comment.html?id=...). The Major Projects page (/dep/projects.html) and the project folders under
     /dep/ftp/projects/ hold application files for the large site-law and air projects (for example the Jay data center folder).
  3. EPA ECHO air facility list (cross-check only).

Steps:
  1. Read both license lists, the comment page, the Major Projects page and the projects folder listing, and the ECHO list.
  2. Match every facility to the scope's GEM plants (RULES below) and flag power-like and data-center-like facilities that match none.
  3. Download the newest licenses of each matched facility (at most --docs, newest first) and of unmatched power or data center
     facilities (at most 3 each), extract text with pdftotext, keep size, engine, turbine and fuel lines.
  4. Write scopes/us-me/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and the shared
     batches/us-me/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

A full run reads 24 list pages, about 25 matched or power-like facilities and 150 PDFs and takes about 20 minutes. Nothing here is cited;
the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, harvest_out  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-me"
STATE = "Maine"
BASE = "https://www.maine.gov"
LIST_URL = BASE + "/tools/whatsnew/index.php?topic={topic}&v=Default&id=0&tf=0&pg={pg}"
LISTS = {"titlev": ("DEP+Title+V", "Title V (major source) licenses"), "minor": ("DEP+Minor+Source", "Chapter 115 (minor source) licenses")}
COMMENT_URL = BASE + "/dep/comment/index.html"
PROJECTS_URL = BASE + "/dep/projects.html"
PROJECT_FOLDERS = BASE + "/dep/ftp/projects/"
AIR_NOTICE = re.compile(r"air|emission|part 70|title v|license renewal|generator|turbine|engine|data cent|power|energy", re.I)

# GEM plant name -> facility name pattern, checked by hand against the Title V and minor lists 2026-12-10.
RULES = {
    "Androscoggin energy center": r"androscoggin energy|jgt2|pixelle|ahlstrom|a-1177",
    "Bucksport Generation power station": r"bucksport generation|bucksport mill",
    "Maine Independence power station": r"casco bay energy",
    "Rumford power station": r"rumford power",
    "Westbrook energy center power plant": r"westbrook energy",
    "William F Wyman Hybrid power station": r"wyman",
}
POWER = re.compile(r"energy|power|generat|electric|cogen|biomass|turbine|wood|renewable|regenerate|data ?cent|server|compute|crypto|bitcoin|hyperscale|"
                   r"pellet|landfill gas|waste", re.I)
DC = re.compile(r"data ?cent|server|hyperscale|colocation|compute|crypto|bitcoin|sentinel|jgt2|digital", re.I)
MONTHS = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}


def iso_date(s):
    m = re.match(r"\s*([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", s or "")
    if m and m.group(1) in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"
    return ""


# ---------------------------------------------------------------- parsers ---

def parse_license_list(page, kind):
    """One page of a What's New license table -> [{facility, county, town, number, url, date, kind}]."""
    out = []
    for m in re.finditer(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", page, re.S):
        name, county, town, lic, date = m.groups()
        link = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', lic, re.S)
        if not link:
            continue
        out.append({"facility": clean_ws(clean(name)), "county": clean_ws(clean(county)), "town": clean_ws(clean(town)),
                    "number": clean_ws(clean(link.group(2))), "url": urljoin(BASE, htmllib.unescape(link.group(1))),
                    "date": iso_date(clean(date)), "kind": kind})
    return out


def page_count(page):
    m = re.search(r"Page\s+\d+\s+of\s+(\d+)", page)
    return int(m.group(1)) if m else 1


def parse_comment_page(page):
    """The DEP opportunity-for-comment list -> [{title, url}] (every link in the page body that is not site furniture)."""
    i = page.find('id="page-body"')
    body = page[i:] if i >= 0 else page
    out, seen = [], set()
    for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S):
        href, title = htmllib.unescape(m.group(1)), clean_ws(clean(m.group(2)))
        if not title or href in seen or not re.search(r"comment|permits|license|projects|ftp", href):
            continue
        if re.search(r"^(Major Projects|DEP Meeting Calendar|Comment Opportunities)$", title):
            continue
        seen.add(href)
        out.append({"title": title, "url": urljoin(BASE, href)})
    return out


def parse_projects(page):
    """The Major Projects page -> [{title, url}] for each project link."""
    i = page.find('id="page-body"')
    body = page[i:] if i >= 0 else page
    out, seen = [], set()
    for m in re.finditer(r'<a [^>]*href="((?:land|projects|spills|waste|air|water)/[^"]+)"[^>]*>(.*?)</a>', body, re.S):
        href, title = m.group(1), clean_ws(clean(m.group(2)))
        if title and href not in seen:
            seen.add(href)
            out.append({"title": title, "url": f"{BASE}/dep/{href}"})
    return out


def parse_folder_index(page):
    """An Apache directory index -> [name] of the subfolders and files (parent and sort links dropped)."""
    return [htmllib.unescape(h) for h in re.findall(r'href="([^"?/][^"?]*/?)"', page) if not h.startswith(("http", "/"))]


# ------------------------------------------------------------------ read ---

def read_lists(max_pages=40):
    rows = []
    for kind, (topic, label) in LISTS.items():
        first = get(LIST_URL.format(topic=topic, pg=1), timeout=180)
        if first.status != "200":
            L.log(f"{label}: first page not read (status {first.status})")
            continue
        total = min(page_count(first.text), max_pages)
        got = parse_license_list(first.text, kind)
        for pg in range(2, total + 1):
            p = get(LIST_URL.format(topic=topic, pg=pg), timeout=180)
            if p.status == "200":
                got += parse_license_list(p.text, kind)
        L.log(f"{label}: {len(got)} licenses on {total} pages")
        rows += got
    return rows


def group_facilities(rows):
    """Licenses -> facilities. One facility per name (a rename keeps its own entry; the old name sits in the text)."""
    out = {}
    for r in rows:
        key = re.sub(r"\s*\(formerly.*?\)", "", r["facility"], flags=re.I).strip().lower()
        f = out.setdefault(key, {"key": key, "name": r["facility"], "names": set(), "county": r["county"], "town": r["town"], "licenses": []})
        f["names"].add(r["facility"])
        f["licenses"].append(r)
    for f in out.values():
        f["licenses"].sort(key=lambda x: x["date"], reverse=True)
    return list(out.values())


def is_power(fac):
    return bool(POWER.search(" ".join(fac["names"])))


def license_docs(fac, folder, limit):
    docs = []
    for r in fac["licenses"][:limit]:
        state, text = L.get_pdf(r["url"], folder / f"{L.slug(fac['key'])[:40]}_{L.slug(r['number'])}.pdf", "harvest_permits: Maine DEP air license PDF")
        docs.append({"name": f"{'Title V' if r['kind'] == 'titlev' else 'Minor source'} license {r['number']}", "url": r["url"], "date": r["date"],
                     "state": state, "facts": L.doc_facts(text) if text else {}})
    return docs


def fac_lines(fac, docs):
    out = [f"- DEP license list: {' / '.join(sorted(fac['names']))}, {fac['town']}, {fac['county']} County"]
    out += [f"  - {'Title V' if r['kind'] == 'titlev' else 'Minor source'} license {r['number']}, effective {r['date'] or 'date not shown'}: {r['url']}" for r in fac["licenses"][:25]]
    for d in docs:
        out.append(f"  - Read ({d['state']}): {d['name']}")
        for k, lab in (("sizes", "size"), ("equipment", "equipment or fuel")):
            out += [f"    - {lab}: {x}" for x in d["facts"].get(k, [])[:3]]
    return out


def run(facs, notices, projects, folders, echo, plants, out_dir, hv_dir, docs_per=8, unmatched_docs=3, stamp=None, fetch_docs=license_docs):
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    rules = L.resolve_rules(plants, RULES)
    by_plant = {p["id"]: {"facs": [], "echo": [], "notices": []} for p in plants}
    matched, unmatched, un_lines = [], [], []
    folder = out_dir / "docs"
    folder.mkdir(exist_ok=True)
    for fac in facs:
        name = " ".join(fac["names"])
        pid = L.plant_of(rules, name)
        power = is_power(fac)
        docs = fetch_docs(fac, folder, docs_per) if pid else (fetch_docs(fac, folder, unmatched_docs) if power else [])
        item = L.contract_facility({"key": f"dep-{L.slug(fac['key'])[:60]}", "name": fac["name"], "source": "Maine DEP air license lists", "county": fac["county"],
                                    "city": fac["town"], "codes": sorted({"Title V" if r["kind"] == "titlev" else "Chapter 115" for r in fac["licenses"]}),
                                    "permits": [{"number": r["number"], "type": "Title V" if r["kind"] == "titlev" else "Chapter 115 minor source",
                                                 "status": "issued", "date": r["date"]} for r in fac["licenses"]]}, docs)
        if pid:
            by_plant[pid]["facs"].append((fac, docs))
            matched.append(item)
        else:
            unmatched.append(item)
            if power:
                un_lines += fac_lines(fac, docs)
    for e in echo or []:
        pid = L.plant_of(rules, e["name"], e["city"])
        if pid:
            by_plant[pid]["echo"].append(e)
    for n in notices or []:
        blob = n["title"]
        for p in plants:
            r = rules.get(p["id"])
            if r and re.search(r["rx"], blob, re.I):
                by_plant[p["id"]]["notices"].append(n)
    for p in plants:
        d = by_plant[p["id"]]
        lines = [f"# {p['name']} ({p['id']}), {p['city']}, {p['county'] or 'county not shown'}", "", f"Air license records read {stamp}. Addresses are citable as they stand.", ""]
        if d["facs"]:
            for fac, docs in d["facs"]:
                lines += fac_lines(fac, docs)
        else:
            lines.append("- No facility on the DEP Title V or minor source list matched this plant. Search the lists by town and by the owner's name.")
        lines += [f"- EPA ECHO row (cross-check only): {e['name']}, {e['street']}, {e['city']}, status {e['status']}" for e in d["echo"]]
        lines += [f"- Open for comment: {n['title']}, {n['url']}" for n in d["notices"]]
        (out_dir / f"{p['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    air = [n for n in notices or [] if AIR_NOTICE.search(n["title"])]
    nl = [f"# Maine DEP items open for comment, Major Projects and project folders, {stamp}", "",
          f"{len(notices or [])} comment items ({len(air)} look like air or generation), {len(projects or [])} major projects, {len(folders or [])} project folders.", "",
          "## Open for comment", ""] + [f"- {n['title']}: {n['url']}" for n in notices or []]
    nl += ["", "## Major projects before the Department", ""] + [f"- {x['title']}: {x['url']}" for x in projects or []]
    nl += ["", f"## Project folders at {PROJECT_FOLDERS}", ""] + [f"- {x}: {PROJECT_FOLDERS}{x}" for x in folders or []]
    (out_dir / "_notices.md").write_text("\n".join(nl) + "\n", encoding="utf-8")
    dc = [f for f in facs if DC.search(" ".join(f["names"]))]
    (out_dir / "_unmatched.md").write_text("\n".join([f"# DEP-listed facilities that match no GEM plant but look like power or data center sites, {stamp}", ""] +
                                                     (un_lines or ["None."]) + ["", "## Names that look like data centers", ""] +
                                                     ([f"- {' / '.join(sorted(f['names']))}, {f['town']}" for f in dc] or ["None."])) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps({"stamp": stamp, "facilities": len(facs), "matched_plants": [pid for pid, d in by_plant.items() if d["facs"]],
                                                    "notices": len(notices or []), "air_notices": len(air), "projects": len(projects or []),
                                                    "echo_rows": len(echo or [])}, indent=1), encoding="utf-8")
    L.write_facilities(hv_dir, matched, unmatched)
    return by_plant


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--docs", type=int, default=8, help="license PDFs read per matched facility")
    ap.add_argument("--no-docs", action="store_true")
    args = ap.parse_args()
    out_dir = REPO / "scopes" / args.scope / "work" / "permits"
    harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    rows = read_lists()
    if not rows:
        sys.exit("no license rows read")
    facs = group_facilities(rows)
    L.log(f"{len(facs)} facilities")
    cp = get(COMMENT_URL, timeout=180)
    notices = parse_comment_page(cp.text) if cp.status == "200" else []
    pp = get(PROJECTS_URL, timeout=180)
    projects = parse_projects(pp.text) if pp.status == "200" else []
    fp = get(PROJECT_FOLDERS, timeout=180)
    folders = parse_folder_index(fp.text) if fp.status == "200" else []
    echo = L.read_echo("ME")
    fetch = (lambda fac, folder, limit: []) if args.no_docs else license_docs  # noqa: E731
    run(facs, notices, projects, folders, echo, plants, out_dir, hv, docs_per=args.docs, fetch_docs=fetch)
    L.log("done")


if __name__ == "__main__":
    main()
