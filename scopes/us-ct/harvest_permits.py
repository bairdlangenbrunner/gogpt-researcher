"""
Harvest Connecticut air permit records before a research sweep (scope us-ct).

Connecticut's Department of Energy and Environmental Protection (DEEP) has no searchable permit database. What was found on
2026-12-09, with no login and no script engine:

  1. Title V page. https://portal.ct.gov/deep/air/permits/title-v-operating-permit-program is one long static page. A summary table
     lists every Title V facility (name and town) with an anchor, and each facility has a section holding its Title V permit
     (number, issue date, PDF) and its New Source Review (NSR) permits (number, issue date, description such as "Siemens Turbine
     #1", PDF). The PDFs are plain downloads under /-/media/deep/air/permits/titlev/<facility>/. This page is the complete public
     record of large sources. DEEP's Issued Permits page says Title V permits with their NSR permits and registrations are the only
     air permit documents viewable online; minor source permits are not posted (see the human wall in coverage.json).
  2. Public notice feed. The "Proposed Individual Permits" notice list (18 pages of 10 notices on 2026-12-09, ?page=0 to 17) holds
     every notice open for comment, each with a town and a posted date. Air notices (permit, NSR, Title V, emissions) are kept.
  3. EPA ECHO air facility service (cross-check only): get_facilities for SIC 4911 and get_qid.

Steps:
  1. Read the Title V page, the notice pages and the ECHO list.
  2. Match every facility, notice and ECHO row to the scope's GEM plants (RULES below: a facility name pattern per plant name).
  3. Download the Title V and NSR permit PDFs of every matched facility (newest first, at most --docs per facility) and of power-like or
     data-center-like facilities that match no plant (at most 3 each), extract the text with pdftotext and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-ct/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and the shared
     batches/us-ct/harvest/facilities.json that data_center_fleets.py and build_state_brief.py read.

A full run reads about 20 facilities and 150 PDFs and takes about 15 minutes. Nothing here is cited; the addresses it prints are the
addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, harvest_out  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-ct"
STATE = "Connecticut"
TV_URL = "https://portal.ct.gov/deep/air/permits/title-v-operating-permit-program"
NOTICE_URL = "https://portal.ct.gov/deep/public-notices/public-notices-proposed-actions---opportunity-for-comment/proposed-individual-permits"
AIR_NOTICE = re.compile(r"\bair\b|emission|title v|new source review|\bNSR\b|turbine|generator|combustion", re.I)

# GEM plant name -> facility name pattern (and the town when two facilities share a name), checked by hand against the Title V page 2026-12-09.
# A plant with no rule gets a loose pattern from its own name. Plants with no Title V permit are listed so the gap is visible:
# GenConn Devon and GenConn Middletown (peakers, minor source or NSR only, not on the page), Capitol District energy center (retired 2021),
# Killingly energy center (cancelled, no air permit).
RULES = {
    "A L Pierce power station": r"al pierce|alfred l\.? pierce",
    "Algonquin Windsor Locks power station": r"ahlstrom power|algonquin power windsor",
    "Bridgeport Energy Project": r"^bridgeport energy",
    "Bridgeport Harbor Station": r"gb ii connecticut|psegp? power connecticut|bridgeport harbor",
    "CPV Towantic energy center": r"towantic",
    "Devon Station power station": r"devon power",
    "Kleen Energy Systems Project": r"kleen energy",
    "Lake Road generating plant (CT)": r"lake road",
    "Middletown power station": r"middletown power",
    "Milford power project": r"milford power",
    "Montville power station": r"montville power",
    "New Haven Harbor power station": r"gb ii new haven|new haven harbor",
    "Wallingford Energy power station": r"wallingford energy",
    "Waterbury Generation power station": r"waterbury generation",
}
NO_PERMIT_ONLINE = ["GenConn Devon power station", "GenConn Middletown power station", "Capitol District energy center", "Killingly energy center"]


# ---------------------------------------------------------------- parsers ---

def parse_title_v(page):
    """The Title V page -> [{anchor, name, former, city, title_v:[{number, date, url}], nsr:[{number, date, description, url}]}]."""
    summary = {}
    for m in re.finditer(r'<a href="#([^"]+)">(.*?)</a>(.*?)</td>\s*<td>(.*?)</td>', page, re.S):
        anchor, name, tail, city = m.groups()
        summary.setdefault(anchor, (clean_ws(clean(name)), clean_ws(clean(tail)).strip("() "), clean_ws(clean(city))))
    marks = []
    for m in re.finditer(r'<div[^>]*\bid="([^"]+)"[^>]*>(.*?)</div>', page, re.S):
        if m.group(1) in summary and not any(a == m.group(1) for _, a in marks):
            marks.append((m.start(), m.group(1)))
    out = []
    for i, (pos, anchor) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(page)
        chunk = page[pos:end]
        name, former, city = summary[anchor]
        fac = {"anchor": anchor, "name": name, "former": former, "city": city, "title_v": [], "nsr": []}
        for label, body in re.findall(r'<table[^>]*aria-label="([^"]*)"[^>]*>(.*?)</table>', chunk, re.S):
            kind = "nsr" if re.search(r"NSR|new source", label, re.I) else "title_v"
            for row in re.findall(r"<tr>(.*?)</tr>", body, re.S):
                cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
                link = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', cells[0], re.S) if cells else None
                if not link:
                    continue
                rec = {"number": clean_ws(clean(link.group(2))), "date": L.date_us(clean(cells[1])) if len(cells) > 1 else "",
                       "url": htmllib.unescape(link.group(1))}
                if kind == "nsr":
                    rec["description"] = clean_ws(clean(cells[2])) if len(cells) > 2 else ""
                fac[kind].append(rec)
        out.append(fac)
    return out


def parse_notices(page):
    """One page of the proposed individual permits list -> [{title, url, summary, posted}]."""
    out = []
    for m in re.finditer(r'<li class="cg-c-list__item cg-c-list__item--results">(.*?)</li>', page, re.S):
        body = m.group(1)
        link = re.search(r'<a href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
        if not link:
            continue
        intro = re.search(r'<p class="cg-c-list__intro">(.*?)</p>', body, re.S)
        posted = re.search(r"Date Posted:\s*([\d/]+)", clean(body))
        out.append({"title": clean_ws(clean(link.group(2))), "url": htmllib.unescape(link.group(1)),
                    "summary": clean_ws(clean(intro.group(1))) if intro else "", "posted": L.date_us(posted.group(1)) if posted else ""})
    return out


def read_notices(max_pages=24):
    out, seen = [], set()
    for k in range(max_pages):
        p = get(f"{NOTICE_URL}?page={k}", timeout=120)
        rows = parse_notices(p.text) if p.status == "200" else []
        new = [r for r in rows if r["url"] not in seen]
        if not new:
            break
        seen.update(r["url"] for r in new)
        out += new
    return out


# ------------------------------------------------------------------ run ---

def is_power(fac):
    return bool(L.POWER_NAME.search(fac["name"]) or L.DC_NAME.search(fac["name"]))


def permit_docs(fac, folder, limit):
    """Download (or reuse) the Title V permits then the newest NSR permits of one facility."""
    docs = []
    rows = fac["title_v"] + sorted(fac["nsr"], key=lambda r: r["date"], reverse=True)
    for r in rows[:limit]:
        state, text = L.get_pdf(r["url"], folder / f"{L.slug(fac['anchor'])}_{L.slug(r['number'])}.pdf", "harvest_permits: DEEP air permit PDF")
        docs.append({"name": f"{'NSR' if r in fac['nsr'] else 'Title V'} permit {r['number']}" + (f" ({r['description']})" if r.get("description") else ""),
                     "url": r["url"], "date": r["date"], "state": state, "facts": L.doc_facts(text) if text else {}})
    return docs


def fac_lines(fac, docs):
    out = [f"- Title V page: {fac['name']}{' (' + fac['former'] + ')' if fac['former'] else ''}, {fac['city']}; address {TV_URL}#{fac['anchor']}"]
    out += [f"  - Title V permit {r['number']}, issued {r['date'] or 'date not shown'}: {r['url']}" for r in fac["title_v"]]
    out += [f"  - NSR permit {r['number']}, issued {r['date'] or 'date not shown'}, {r.get('description') or 'no description'}: {r['url']}" for r in fac["nsr"]]
    for d in docs:
        out.append(f"  - Read ({d['state']}): {d['name']}")
        for k, lab in (("sizes", "size"), ("equipment", "equipment or fuel")):
            out += [f"    - {lab}: {x}" for x in d["facts"].get(k, [])[:3]]
    return out


def run(facs, notices, echo, plants, out_dir, hv_dir, docs_per=8, unmatched_docs=3, stamp=None, fetch_docs=permit_docs):
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    rules = L.resolve_rules(plants, RULES)
    by_plant = {p["id"]: {"facs": [], "echo": [], "notices": []} for p in plants}
    matched, unmatched, un_lines = [], [], []
    for fac in facs:
        pid = L.plant_of(rules, fac["name"] + " " + fac["former"])
        if pid and not is_power(fac):
            pid = ""
        folder = out_dir / "docs"
        folder.mkdir(exist_ok=True)
        if pid:
            docs = fetch_docs(fac, folder, docs_per)
        elif is_power(fac):
            docs = fetch_docs(fac, folder, unmatched_docs)
        else:
            docs = []
        item = L.contract_facility({"key": f"deep-{fac['anchor']}", "name": fac["name"], "source": "DEEP Title V page", "county": "", "city": fac["city"],
                                    "codes": ["Title V"], "permits": [{"number": r["number"], "type": "Title V" if r in fac["title_v"] else "NSR",
                                                                       "status": "issued", "date": r["date"]} for r in fac["title_v"] + fac["nsr"]]}, docs)
        if pid:
            by_plant[pid]["facs"].append((fac, docs))
            matched.append(item)
        else:
            unmatched.append(item)
            if is_power(fac):
                un_lines += fac_lines(fac, docs)
    for e in echo or []:
        pid = L.plant_of(rules, e["name"], e["city"])
        if pid:
            by_plant[pid]["echo"].append(e)
        elif not any(L.slug(e["name"]).lower() in L.slug(f["name"]).lower() or L.slug(f["name"]).lower() in L.slug(e["name"]).lower() for f in facs):
            unmatched.append(L.contract_facility({"key": f"echo-{L.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "county": e["county"], "city": e["city"],
                                                  "address": e["street"], "codes": ["SIC 4911"] + ([f"NAICS {e['naics']}"] if e["naics"] else []), "permits": []}))
    for n in notices or []:
        if not AIR_NOTICE.search(n["title"] + " " + n["summary"]):
            continue
        blob = n["title"] + " " + n["summary"]
        for p in plants:
            r = rules.get(p["id"])
            if r and re.search(r["rx"], blob, re.I):
                by_plant[p["id"]]["notices"].append(n)
    for p in plants:
        d = by_plant[p["id"]]
        lines = [f"# {p['name']} ({p['id']}), {p['city']}, {p['county']} County", "", f"Air permit records read {stamp}. Addresses are citable as they stand.", ""]
        if d["facs"]:
            for fac, docs in d["facs"]:
                lines += fac_lines(fac, docs)
        elif p["name"] in NO_PERMIT_ONLINE:
            lines.append("- No Title V permit is posted for this plant. DEEP posts Title V permits and their New Source Review permits only. Ask DEEP (Bureau of Air Management) for the minor source permit, see the human wall in coverage.json.")
        else:
            lines.append("- No facility on the Title V page matched this plant.")
        lines += [f"- EPA ECHO row (cross-check only): {e['name']}, {e['street']}, {e['city']}, status {e['status']}" for e in d["echo"]]
        lines += [f"- Public notice posted {n['posted']}: {n['title']}, {n['url']}" for n in d["notices"]]
        (out_dir / f"{p['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    air = [n for n in notices or [] if AIR_NOTICE.search(n["title"] + " " + n["summary"])]
    (out_dir / "_notices.md").write_text("\n".join([f"# DEEP proposed individual permit notices, {stamp}", "",
                                                    f"{len(notices or [])} notices open for comment, {len(air)} look like air or generation notices.", ""] +
                                                   [f"- {n['posted']}: {n['title']}: {n['summary'][:300]} {n['url']}" for n in air]) + "\n", encoding="utf-8")
    (out_dir / "_unmatched.md").write_text("\n".join([f"# Title V facilities that match no GEM plant but look like power or data center sites, {stamp}", ""] + (un_lines or ["None."])) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps({"stamp": stamp, "facilities": len(facs), "matched_plants": [pid for pid, d in by_plant.items() if d["facs"]],
                                                    "notices": len(notices or []), "air_notices": len(air), "echo_rows": len(echo or [])}, indent=1), encoding="utf-8")
    L.write_facilities(hv_dir, matched, unmatched)
    return by_plant


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--docs", type=int, default=8, help="permit PDFs read per matched facility")
    ap.add_argument("--only", help="comma-separated plant names to read documents for (smoke run); every plant still gets its index")
    ap.add_argument("--no-docs", action="store_true")
    args = ap.parse_args()
    out_dir = REPO / "scopes" / args.scope / "work" / "permits"
    harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    page = get(TV_URL, timeout=300)
    if page.status != "200":
        sys.exit(f"Title V page not read (status {page.status})")
    facs = parse_title_v(page.text)
    L.log(f"{len(facs)} Title V facilities")
    notices = read_notices()
    L.log(f"{len(notices)} notices")
    echo = L.read_echo("CT")
    L.log(f"{len(echo)} ECHO rows")
    fetch = permit_docs
    if args.no_docs:
        fetch = lambda fac, folder, limit: []  # noqa: E731
    elif args.only:
        want = set(args.only.split(","))
        rules = L.resolve_rules(plants, RULES)
        ids = {p["id"] for p in plants if p["name"] in want}

        def fetch(fac, folder, limit):  # noqa: F811
            return permit_docs(fac, folder, limit) if L.plant_of({k: v for k, v in rules.items() if k in ids}, fac["name"] + " " + fac["former"]) else []
    run(facs, notices, echo, plants, out_dir, hv, docs_per=args.docs, fetch_docs=fetch)
    L.log("done")


if __name__ == "__main__":
    main()
