"""
Harvest the California Energy Commission's power plant cases before a research sweep.

The Commission licenses thermal plants of 50 MW and up and, for plants under 100 MW, grants Small Power Plant Exemptions. Data
centers file for the exemption to cover backup generator fleets, so this record names fleets long before an air permit is public.
Probed 2026-12-08, no sign-in, no wall (notes in scopes/us-ca/plan.md).

  1. Power Plant Listing (energy.ca.gov/proceedings/power-plant-listing): one link per case, /powerplant/<technology>/<slug>.
     Plain curl works. 110 cases on 2026-12-08, backup generating systems included.
  2. Each case page: owner, docket number, capacity, location, technology, status, type and a description (engine counts and MW).
  3. The docket log of each case (efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=<docket>): one row per filing with its
     TN number, date, title and a GetDocument link. A GET, no paging.
  4. Dockets the listing lacks: the docket log answers "No project selected" for a number that does not exist, so
     --scan-dockets walks YY-SPPE-NN, YY-AFC-NN, YY-OPT-NN and YY-ESP-NN (the newest years) and stops after three misses in a row.
     A new application shows up here before it reaches the listing.
  5. Key filings (the application, staff assessment, initial study, order, executive director's recommendation) are read in full
     through fetch.py (PDF text, OCR when scanned); engine counts, makers, MW and fuels are pulled out. Every save is logged.

Output in scopes/us-ca/work/cec/: <docket>.md and .json per case, _cases.md (the whole listing), _new_dockets.md (dockets found by the scan
that the listing lacks), docs/<docket>/<TN>.txt (read documents). batches/us-ca/harvest/cec.json and cec_summary.md.
build_state_brief.py --harvest and data_center_fleets.py read batches/us-ca/harvest/facilities.json, written by harvest_permits.py;
this script adds its cases to a "cec" key there when that file exists (see merge_into_facilities).
The Energy Commission cases are California's siting dockets, so this script also writes batches/us-ca/harvest/psc_dockets.json in
the shared shape build_state_brief.py --harvest reads (dockets with docket, utility, filed, title, url, facts and matched; by_plant;
unmatched_generation) and psc_dockets.md. A case with no GEM plant match and a recent or open status is an unmatched generation case.

    python scopes/us-ca/harvest_cec.py --batch batches/us-ca                 # everything
    python scopes/us-ca/harvest_cec.py --only 26-SPPE-03 --limit 2          # one docket, 2 documents
    python scopes/us-ca/harvest_cec.py --scan-dockets --from-year 24        # scan for dockets the listing lacks
    python scopes/us-ca/harvest_cec.py --dry-run                            # list reads, no writes
    python scopes/us-ca/harvest_cec.py --match-only --batch batches/us-ca   # rebuild cec.json and psc_dockets.json from the saved
                                                                            # case files and texts, no network
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ca_common as cc  # noqa: E402
from ca_common import REPO, WORK, clean_ws, iso_date, log_download, save_text  # noqa: E402
from harvest_lib import DOCKET_MAKER, DOCKET_SIZE, clean, get, merge_facts, pick, report_failure, sentences  # noqa: E402

CEC = WORK / "cec"
BASE = "https://www.energy.ca.gov"
LISTING = BASE + "/proceedings/power-plant-listing"
LOG = "https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber="
KEY_TITLE = re.compile(r"application|staff assessment|initial study|mitigated negative|order|recommendation|data request response|"
                       r"notice of preparation|environmental impact report|project description|air quality|supplement", re.I)
ENGINE = re.compile(r"\b(\d[\d,]*)\s*(?:\(\d+\)\s*)?(?:diesel|natural gas|gas|emergency|standby|backup)?[- ]?(?:fired )?"
                    r"(?:generators?|engines?|gensets?|turbines?)\b", re.I)
SCAN_KINDS = ("SPPE", "AFC", "OPT", "ESP")


def parse_listing(html):
    """[{title, url, slug, technology}] from the Power Plant Listing page."""
    out, seen = [], set()
    for m in re.finditer(r'<a [^>]*href="(/powerplant/([a-z0-9-]+)/([a-z0-9-]+))"[^>]*>(.*?)</a>', html, re.S | re.I):
        href, tech, slug, label = m.groups()
        if href in seen:
            continue
        seen.add(href)
        out.append({"title": clean(label), "url": BASE + href, "slug": slug, "technology": tech})
    return out


LABELS = ["Project Owner", "Docket Number", "Capacity", "Location", "Technology", "Project Status", "Project Type", "Project Description"]


def parse_case(html):
    """Fields of one case page: owner, docket, capacity_mw, location, technology, status, type, description, links."""
    t = clean(html)
    i = t.find("Project Owner")
    t = t[i:] if i >= 0 else t
    parts = {}
    for k, label in enumerate(LABELS):
        m = re.search(re.escape(label) + r"\s+(.*?)(?=\s+(?:" + "|".join(re.escape(x) for x in LABELS[k + 1:]) + r")\s|$)", t) if k + 1 < len(LABELS) \
            else re.search(re.escape(label) + r"\s+(.*)", t)
        parts[label] = clean_ws(m.group(1)) if m else ""
    desc = parts["Project Description"]
    cut = re.search(r"\s(?:Related Documents|Contact|Docket Log|Share|Back to Top)\b", desc)
    if cut:
        desc = desc[:cut.start()]
    cap = re.search(r"([\d,.]+)\s*MW", parts["Capacity"], re.I)
    return {"owner": parts["Project Owner"], "docket": parts["Docket Number"], "capacity_text": parts["Capacity"],
            "capacity_mw": float(cap.group(1).replace(",", "")) if cap else None, "location": parts["Location"],
            "technology": parts["Technology"], "status": parts["Project Status"], "type": parts["Project Type"], "description": desc[:1500],
            "dockets": sorted(set(re.findall(r"\b\d{2}-[A-Z]{2,5}-\d{1,3}\b", html)))}


def parse_docket_log(html):
    """(title, [filings]) from a docket log page. title is '' when the docket does not exist."""
    m = re.search(r'spanProjectTitle">([^<]*)', html)
    title = clean_ws(m.group(1)) if m else ""
    if not title or title.lower().startswith("no project"):
        return "", []
    rows = []
    for tr in re.findall(r"<tr>\s*(<td>.*?)</tr>", html, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(cells) < 6:
            continue
        a = re.search(r'<a [^>]*href="([^"]*GetDocument[^"]*)"[^>]*>(.*?)</a>', cells[2], re.S)
        pages = re.search(r"(\d+)\s*page", clean(cells[2]))
        rest = clean(cells[2])
        rows.append({"tn": clean(cells[0]), "date": iso_date(clean(cells[1])), "title": clean(a.group(2)) if a else rest[:160],
                     "url": a.group(1).replace("&amp;", "&") if a else "", "summary": rest[len(clean(a.group(2))):].strip()[:300] if a else "",
                     "pages": int(pages.group(1)) if pages else None, "to": clean(cells[4]), "from": clean(cells[5])})
    return title, rows


def facts_of(text):
    """Engine counts, sizes, makers and the sentences that carry them, from a filing's text."""
    sents = sentences(text)
    eng = [s[:260] for s in sents if ENGINE.search(s) and DOCKET_SIZE.search(s)][:14]
    return {"engines": eng, "sizes": pick(text, DOCKET_SIZE, 8, 8, 220), "makers": pick(text, DOCKET_MAKER, 8, 8, 220),
            "fuel": [s[:240] for s in sents if re.search(r"diesel|natural gas|renewable diesel|hydrogen", s, re.I)][:6]}


class Net:
    def __init__(self):
        self.calls = 0

    def page(self, url, timeout=90):
        self.calls += 1
        p = get(url, timeout=timeout)
        if p.status != "200":
            report_failure(url, p.status)
            return None
        return p


def read_docs(net, docket, filings, limit, dry=False):
    """Download and read the key filings of one docket (newest first), at most `limit`."""
    out, picked = [], [f for f in filings if f["url"] and KEY_TITLE.search(f["title"]) and (f["pages"] or 2) >= 2]
    for f in picked[:limit]:
        dest = CEC / "docs" / docket / f"{f['tn']}.txt"
        if dry:
            out.append({"tn": f["tn"], "title": f["title"], "url": f["url"], "read": False})
            continue
        if dest.exists():
            text = dest.read_text(encoding="utf-8")
        else:
            p = net.page(f["url"], timeout=240)
            if not p or len(p.text) < 200:
                out.append({"tn": f["tn"], "title": f["title"], "url": f["url"], "read": False, "note": "did not open; check the saved copy or ask for the document"})
                continue
            text = p.text
            save_text(dest, text, f["url"], "harvest_cec.read_docs")
            time.sleep(1)
        out.append({"tn": f["tn"], "title": f["title"], "url": f["url"], "date": f["date"], "read": True, "facts": facts_of(text)})
    return out


def case_md(c):
    L = [f"# {c['title']} ({c.get('docket') or 'no docket'})", "", f"- Energy Commission page: {c['url']}",
         f"- Owner: {c.get('owner') or 'not shown'}. Capacity: {c.get('capacity_text') or 'not shown'}. Status: {c.get('status') or 'not shown'}. "
         f"Type: {c.get('type') or 'not shown'}. Location: {c.get('location') or 'not shown'}.", f"- Description: {c.get('description') or 'none'}"]
    if c.get("docket"):
        L.append(f"- Docket log: {LOG}{c['docket']}")
    for f in (c.get("filings") or [])[:12]:
        L.append(f"    - {f['date']} TN {f['tn']}: {f['title']} {f['url']}")
    for d in c.get("documents") or []:
        L.append(f"- Read: {d['title']} ({d['url']})" if d.get("read") else f"- Not read: {d['title']} ({d['url']}) {d.get('note', '')}")
        for k, v in (d.get("facts") or {}).items():
            for s in v[:3]:
                L.append(f"    - {k}: {s}")
    return L


def scan_dockets(net, from_year, to_year, known, kinds=SCAN_KINDS):
    """Dockets found by number that the listing lacks: [{docket, title, filings}]."""
    found = []
    for yy in range(from_year, to_year + 1):
        for kind in kinds:
            miss = 0
            for n in range(1, 40):
                d = f"{yy:02d}-{kind}-{n:02d}"
                p = net.page(LOG + d)
                title, rows = parse_docket_log(p.text) if p else ("", [])
                if not title:
                    miss += 1
                    if miss >= 3:
                        break
                    continue
                miss = 0
                if d not in known:
                    found.append({"docket": d, "title": title, "filings": rows})
    return found


def write_outputs(cases, plants, new, out_dir, today, calls, ok):
    CEC.mkdir(parents=True, exist_ok=True)
    matches = {}
    for c in cases:
        mp, ml = cc.match({"name": c["title"], "company": c.get("owner", ""), "hint": c.get("description", "")}, plants)
        c["matched_plants"] = [p["id"] for p in mp]
        c["leads"] = ml
        for p in mp:
            matches.setdefault(p["id"], []).append(c["docket"] or c["slug"])
        key = c["docket"] or c["slug"]
        (CEC / f"{key}.md").write_text("\n".join(case_md(c)) + "\n", encoding="utf-8")
        (CEC / f"{key}.json").write_text(json.dumps(c, indent=1), encoding="utf-8")
    (CEC / "_cases.md").write_text("# Energy Commission power plant cases (Power Plant Listing)\n\n" + "\n".join(
        f"- {c['title']} | {c.get('docket') or '-'} | {c.get('capacity_text') or '-'} | {c.get('status') or '-'} | {c.get('type') or '-'} | {c['url']}"
        for c in cases) + "\n", encoding="utf-8")
    (CEC / "_new_dockets.md").write_text("# Dockets found by number that the listing lacks\n\n" + ("\n".join(
        f"- {n['docket']}: {n['title']} ({len(n['filings'])} filings, newest {n['filings'][0]['date'] if n['filings'] else '-'}) {LOG}{n['docket']}" for n in new)
        or "None found.") + "\n", encoding="utf-8")
    data = write_batch(cases, new, plants, out_dir, today, calls, ok, matches)
    write_psc(out_dir, cases, [{**n} for n in new], plants, today)
    return data


def write_batch(cases, new, plants, out_dir, today, calls, ok, matches=None):
    """cec.json and cec_summary.md in the batch's harvest folder."""
    if matches is None:
        matches = {}
        for c in cases:
            mp, ml = cc.match({"name": c["title"], "company": c.get("owner", ""), "hint": c.get("description", "")}, plants)
            c["matched_plants"] = [p["id"] for p in mp]
            c["leads"] = ml
            for p in mp:
                matches.setdefault(p["id"], []).append(c.get("docket") or c.get("slug"))
    data = {"harvested": today, "complete": ok, "cases": [{k: c.get(k) for k in ("title", "url", "docket", "owner", "capacity_mw", "status", "type", "location",
                                                                                 "matched_plants", "leads")} for c in cases],
            "matches": matches, "new_dockets": [{"docket": n["docket"], "title": n["title"], **({"filed": min((x["date"] for x in n["filings"] if x.get("date")), default="")} if n.get("filings") else {})} for n in new], "calls": calls}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "cec.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (out_dir / "cec_summary.md").write_text(
        f"# California Energy Commission harvest, {today}\n\n{len(cases)} cases from the Power Plant Listing, {len(matches)} GEM plants matched by name, "
        f"{len(new)} dockets found by the number scan that the listing lacks. Calls: {calls}." + ("" if ok else " Some reads failed; run again before concluding anything.") + "\n",
        encoding="utf-8")
    return data


# ------------------------------------------------- shared psc_dockets.json ---

INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|start of operation|"
                       r"commence(ment of)? (construction|operation)|construction (will|to) (begin|start|commence)", re.I)
RETIRE = re.compile(r"retire|retirement|decommission|deactivat|cease operat|shut ?down|mothball", re.I)
FINISHED = re.compile(r"operational|operating|closed|decommission|withdrawn|terminated|denied|suspended|retired|complete", re.I)
YEAR = re.compile(r"\b20[2-5]\d\b")
RECENT_FROM = "2023-01-01"


def case_key(c):
    """The docket a case is filed under (its docket number, or its listing slug when the page shows none)."""
    return c.get("docket") or c.get("slug") or c.get("title", "")


def newest(c):
    return max((f.get("date", "") for f in c.get("filings") or []), default="")


def oldest(c):
    return min((f["date"] for f in c.get("filings") or [] if f.get("date")), default="")


def is_generation_case(c):
    """A case a researcher should answer when it matches no GEM plant: a siting or exemption docket since 2022, an open case, or
    one with filings since RECENT_FROM. Old licensed plants that finished (operational, closed) are not leads."""
    d = c.get("docket") or ""
    m = re.match(r"(\d\d)-(SPPE|AFC|OPT|ESP|EPS)-", d)
    if m and int(m.group(1)) >= 22:
        return True
    return newest(c) >= RECENT_FROM or not FINISHED.search(c.get("status") or "")


def line_facts(text, lo=20, hi=420):
    """megawatts, in_service and retirement lines of one text (a case description or a filing)."""
    def lines(rx, n):
        return [x for x in sentences(text) if rx.search(x) and lo < len(x) < hi][:n]
    return {"megawatts": lines(DOCKET_SIZE, 8),
            "in_service": [s for s in lines(INSERVICE, 12) if YEAR.search(s)][:5],
            "retirement": [s for s in lines(RETIRE, 12) if YEAR.search(s)][:5]}


def saved_doc(cec_dir, c, tn):
    p = Path(cec_dir) / "docs" / (c.get("docket") or case_key(c)) / f"{tn}.txt"
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def case_facts(c, cec_dir):
    """Contract facts of a case: the Commission's capacity line, then lines from the description and every saved document text.
    A document without a saved text keeps the engine and size lines saved when it was read."""
    parts = [{"megawatts": [f"Energy Commission case page: capacity {c['capacity_text']}, {c.get('type') or 'type not shown'}, "
                            f"{c.get('status') or 'status not shown'}."] if c.get("capacity_text") else []},
             line_facts(c.get("description") or "")]
    for d in c.get("documents") or []:
        text = saved_doc(cec_dir, c, d.get("tn", "")) if d.get("tn") else ""
        if text.strip():
            parts.append(line_facts(text))
        elif d.get("facts"):
            parts.append({"megawatts": (d["facts"].get("sizes") or []) + (d["facts"].get("engines") or [])})
    return merge_facts(parts)


def psc_record(c, plants, cec_dir):
    mp, ml = cc.match({"name": c["title"], "company": c.get("owner", ""), "hint": c.get("description", "")}, plants)
    d = case_key(c)
    return {"docket": d, "utility": c.get("owner") or "", "filed": oldest(c), "latest_filing": newest(c),
            "title": f"{c['title']} ({c.get('type') or 'type not shown'}; {c.get('status') or 'status not shown'}; "
                     f"{c.get('capacity_text') or 'capacity not shown'}; {c.get('location') or 'place not shown'})",
            "url": c.get("url") or LOG + d, "docket_log": LOG + d if c.get("docket") else "", "status": c.get("status") or "",
            "type": c.get("type") or "", "technology": c.get("technology") or "", "capacity_mw": c.get("capacity_mw"),
            "location": c.get("location") or "", "description": (c.get("description") or "")[:600], "leads": ml,
            "facts": case_facts(c, cec_dir), "key": is_generation_case(c),
            "documents": [{"tn": x.get("tn"), "title": x.get("title"), "url": x.get("url"), "read": x.get("read")} for x in c.get("documents") or []],
            "matched": [{"plant_id": p["id"], "plant": p["name"], "how": "name in the case title, owner or description, check it is this plant"} for p in mp]}


def new_docket_record(n, plants):
    mp, ml = cc.match({"name": n["title"], "company": "", "hint": ""}, plants)
    f = n.get("filings") or []
    return {"docket": n["docket"], "utility": "", "filed": min((x["date"] for x in f if x.get("date")), default=n.get("filed", "")),
            "latest_filing": max((x["date"] for x in f if x.get("date")), default=""),
            "title": f"{n['title']} (found by the docket number scan; the Power Plant Listing does not carry it)", "url": LOG + n["docket"],
            "docket_log": LOG + n["docket"], "status": "not listed", "type": "", "technology": "", "capacity_mw": None, "location": "",
            "description": "", "leads": ml, "facts": {}, "key": True, "documents": [],
            "matched": [{"plant_id": p["id"], "plant": p["name"], "how": "name in the docket title, check it is this plant"} for p in mp]}


def write_psc(out_dir, cases, new, plants, today, cec_dir=CEC):
    """batches/us-ca/harvest/psc_dockets.json and .md: every Energy Commission case and scanned docket in the shared shape."""
    dockets = [psc_record(c, plants, cec_dir) for c in cases] + [new_docket_record(n, plants) for n in new]
    by_plant = {p["id"]: [] for p in plants}
    for d in dockets:
        for m in d["matched"]:
            by_plant[m["plant_id"]].append(d["docket"])
    unmatched = [d["docket"] for d in dockets if d["key"] and not d["matched"]]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "psc_dockets.json").write_text(json.dumps({"harvested": today, "source": "California Energy Commission Power Plant Listing and docket logs",
                                                         "dockets": dockets, "by_plant": by_plant, "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# California Energy Commission siting and exemption cases, {today}", "",
         f"{len(dockets)} cases and dockets: the Power Plant Listing plus dockets found by the number scan. Docket log and case page addresses are citable as they stand. "
         "A name match is a lead; open the case and check it is the same plant.", "", "## Matched to GEM plants", ""]
    L += [f"- {names[pid]} ({pid}): {', '.join(ids)}" for pid, ids in by_plant.items() if ids] or ["None."]
    L += ["", "## Generation cases that match no GEM plant (possible new plants, data center backup fleets, uprates)", ""]
    for k in unmatched:
        d = by_id[k]
        L.append(f"- {k}: {d['title'][:300]} {d['url']}")
        L += [f"    - {x[:240]}" for x in d["facts"].get("megawatts", [])[:2]]
    L += ["", f"## Other cases (finished or old, no GEM plant match): {sum(1 for d in dockets if not d['key'] and not d['matched'])}", ""]
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def load_saved_cases(cec_dir=CEC):
    """The case files harvest_cec.py saved, one <docket>.json per case."""
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(cec_dir).glob("*.json")) if not p.name.startswith("_")]


def match_only(out_dir, plants, cec_dir=CEC):
    """Rebuild cec.json and psc_dockets.json from the saved case files and texts, with no network."""
    cases = load_saved_cases(cec_dir)
    old = json.loads((out_dir / "cec.json").read_text(encoding="utf-8")) if (out_dir / "cec.json").exists() else {}
    new = old.get("new_dockets") or []
    data = write_batch(cases, new, plants, out_dir, old.get("harvested") or dt.date.today().isoformat(), old.get("calls", 0), old.get("complete", True))
    by_plant, unmatched = write_psc(out_dir, cases, new, plants, dt.date.today().isoformat(), cec_dir)
    merge_into_facilities(out_dir, data)
    return cases, by_plant, unmatched


def merge_into_facilities(out_dir, data):
    """Put the cases into batches/us-ca/harvest/facilities.json (written by harvest_permits.py) under 'cec', if it exists."""
    f = out_dir / "facilities.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        d["cec"] = data["cases"]
        f.write_text(json.dumps(d, indent=1), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--batch", default="batches/us-ca")
    ap.add_argument("--only", help="one docket number, for example 26-SPPE-03")
    ap.add_argument("--limit", type=int, default=3, help="documents read per docket (default 3)")
    ap.add_argument("--scan-dockets", action="store_true")
    ap.add_argument("--from-year", type=int, default=24)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild cec.json and psc_dockets.json from the saved case files, no network")
    args = ap.parse_args(argv)
    plants = cc.load_plants()
    if args.match_only:
        out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
        cases, by_plant, unmatched = match_only(out, plants)
        print(f"wrote {out}/psc_dockets.json: {len(cases)} saved cases, {sum(1 for v in by_plant.values() if v)} plants matched, {len(unmatched)} unmatched generation cases")
        return 0
    net, ok = Net(), True
    p = net.page(LISTING)
    if not p:
        print("Power Plant Listing did not open")
        return 1
    cases = []
    for item in parse_listing(p.text):
        q = net.page(item["url"])
        if not q:
            ok = False
            continue
        c = {**item, **parse_case(q.text)}
        if args.only and c["docket"] != args.only:
            continue
        if c["docket"]:
            lp = net.page(LOG + c["docket"])
            if lp:
                _, c["filings"] = parse_docket_log(lp.text)
                c["documents"] = read_docs(net, c["docket"], c["filings"], args.limit, args.dry_run)
        cases.append(c)
    new = []
    if args.scan_dockets:
        known = {c["docket"] for c in cases}
        new = scan_dockets(net, args.from_year, dt.date.today().year % 100, known)
    if args.dry_run:
        for c in cases:
            print(c["title"], c["docket"], c["capacity_text"], c["status"])
        print(len(new), "new dockets")
        return 0
    out = (Path(args.batch) if Path(args.batch).is_absolute() else REPO / args.batch) / "harvest"
    data = write_outputs(cases, plants, new, out, dt.date.today().isoformat(), net.calls, ok)
    merge_into_facilities(out, data)
    print(f"wrote {out}/cec.json: {len(cases)} cases, {len(data['matches'])} plants matched, {len(new)} new dockets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
