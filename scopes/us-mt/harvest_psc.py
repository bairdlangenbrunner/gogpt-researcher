"""
Harvest Montana Public Service Commission dockets on generation before a research sweep.

The commission (MPSC) runs all dockets and filings through REDDI (reddi.mt.gov), a Pega web application. Probed 2026-12-10:

  * A plain request to a docket address answers a login page. The page's own "Continue as Guest" button points at
    https://reddi.mt.gov/prweb/PRAuth2/PSCWebUnAuth (the public guest entry), and that address plus the encoded
    "?pzuiactionzzz=..." deep link the commission puts on its home page opens the docket as a guest, but only in a real browser
    (the page is built by script). fetch.py's full Chrome load (force_render) does this without a person.
  * The commission home page (https://psc.mt.gov) links the dockets it features (a resource plan, a large load tariff, the data
    center resource adequacy investigation, a merger, rate cases). Those deep links are read here: each docket page gives the
    docket number, title, who filed, status, schedule and the table of filings (case id, document indexes, filing type,
    description, filed by, date).
  * The REDDI search ("Dockets & Filings") and a filing's attached documents need clicks inside the Pega page. This script does
    not click: the coverage entry for REDDI names that as the human step (or a Chrome session) and `--docket-text` reads a docket
    page a person saved. A filing's text is also read when a utility posts it itself (NorthWestern's IRP page).

Steps:
  1. Read psc.mt.gov, list every REDDI deep link with its label.
  2. Open each through the guest entry in Chrome, parse the docket and its filings.
  3. Keep the dockets about generation, a resource plan, a large load or a data center; match them to Montana plants by name and
     owner (a NorthWestern docket on its plan matches the plants named in the plan, so the plan's "IRP power station" placeholders).

Output, in batches/us-mt/harvest/: psc_dockets.json (read by build_state_brief.py --harvest; "docket" is the docket number) and
psc_dockets.md. Nothing here stages a record.

    python scopes/us-mt/harvest_psc.py                    # every featured docket
    python scopes/us-mt/harvest_psc.py --no-render        # list the deep links only
    python scopes/us-mt/harvest_psc.py --docket-text saved_docket_page.html
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import fetch  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, log_download, norm_county,  # noqa: E402
                         pick, report_failure)

HOME = "https://psc.mt.gov"
GUEST = "https://reddi.mt.gov/prweb/PRAuth2/PSCWebUnAuth"
OUT = REPO / "batches" / "us-mt" / "harvest"
WORK = docket_cache("us-mt")
KEY = re.compile(r"integrated resource|resource plan|generat|large load|data cent|resource adequacy|power plant|combined cycle|"
                 r"peaking|merger|acquisition|certificate|colstrip|interconnection|power purchase|natural gas plant", re.I)
SKIP = re.compile(r"area code|wildfire|telecom|rate case|water|gas &amp; electric rate|pccam", re.I)
GEN_FACT = re.compile(r"megawatt|\bMW\b|peaking|combustion turbine|reciprocating|gas[- ]fired|data center|large load|retire|Colstrip|"
                      r"Laurel|Yellowstone County|Dave Gates|Basin Creek", re.I)


def log(msg):
    print(f"[harvest-mt-psc] {msg}", file=sys.stderr, flush=True)


def deep_links(page):
    """Featured docket links on the commission home page: [{label, url}], each url opened through the guest entry."""
    out, seen = [], set()
    for href, label in re.findall(r"<a\s[^>]*?href=[\"'](https://reddi\.mt\.gov/prweb/\?pzuiactionzzz=[^\"']+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).rstrip("*")
        text = clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", label)))
        if href in seen or not text:
            continue
        seen.add(href)
        out.append({"label": text, "url": GUEST + href[href.index("?"):], "source_url": href})
    return out


def parse_docket(page):
    """One rendered REDDI docket page: {docket, case, title, status, on_behalf, industry, created, schedule[], filings[]}."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page or "", "html.parser")
    for x in soup(["script", "style"]):
        x.decompose()
    text = clean_ws(soup.get_text(" "))

    def field(label, stop):
        m = re.search(label + r"\s+(.+?)\s+(?:" + stop + ")", text)
        return clean_ws(m.group(1)) if m else ""
    d = {"case": (re.search(r"\bDCKT-\d+", text) or [""])[0] if re.search(r"\bDCKT-\d+", text) else "",
         "docket": field(r"Docket Number", r"Docket Type|Industry"),
         "title": field(r"Docket Title", r"Docket Caption"),
         "status": field(r"Status", r"Docket Number"),
         "on_behalf": clean_ws((re.findall(r"Filing On Behalf Of\s+(.{2,60}?)\s+Industry", text) or [""])[-1]),
         "industry": field(r"Industry", r"Docket Number"),
         "created": field(r"Created Date", r"Docket Schedule|Filings")}
    d["schedule"] = [clean_ws(m) for m in re.findall(r"(\d{1,2}/\d{1,2}/\d{2,4}\s+[A-Za-z ]+Session)", text)][:6]
    filings = []
    for tr in soup.find_all("tr"):
        cells = [clean_ws(td.get_text(" ")) for td in tr.find_all("td")]
        cells = [c for c in cells if c != ""]
        if cells and re.match(r"FIL-\d+", cells[0]) and len(cells) >= 5:
            filings.append({"filing": cells[0], "indexes": cells[1], "type": cells[2], "description": cells[3] if len(cells) > 5 else "",
                            "filed_by": cells[-2], "date": cells[-1]})
    d["filings"] = filings
    return d


def iso(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s or "")
    if not m:
        return ""
    y = int(m.group(3))
    return f"{2000 + y if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"


def docket_record(link, d):
    """The psc_dockets.json record: same keys as the other states (docket, filed, name, description, url, key, reasons, facts)."""
    filings = d["filings"]
    dates = sorted(x for x in (iso(f["date"]) for f in filings) if x)
    blob = " ".join([d["title"], link["label"]] + [f["description"] + " " + f["type"] for f in filings])
    facts = {"megawatts": pick(blob, DOCKET_SIZE, 6), "equipment_maker_model": pick(blob, DOCKET_MAKER, 4)}
    rec = {"docket": d["docket"] or link["label"], "case_id": d["case"], "filed": iso(d["created"]) or (dates[0] if dates else ""),
           "closed": "" if d["status"].lower().startswith("open") else (dates[-1] if dates else ""),
           "name": d["on_behalf"] or link["label"], "utility": d["on_behalf"], "description": d["title"] or link["label"],
           "title": d["title"] or link["label"], "url": link["url"], "latest_filing": dates[-1] if dates else "",
           "relevant": bool(KEY.search(blob)) and not SKIP.search(link["label"]),
           "reasons": ["its title or filings are about a resource plan, generation, a large load or a data center"] if KEY.search(blob) else [],
           "schedule": d["schedule"],
           "documents": [{"title": f"{f['filing']} {f['type']}: {f['description']}"[:200], "kind": f["type"], "date": iso(f["date"]),
                          "read": False, "url": link["url"], "filed_by": f["filed_by"]} for f in filings[:60]],
           "filings_total": len(filings), "facts": {k: v for k, v in facts.items() if v}}
    rec["key"] = rec["relevant"]
    return rec


PLANT_ALIASES = {"yellowstone county generating station": [r"laurel generating", r"yellowstone county generating"],
                 "dave gates generating station": [r"dave gates"], "basin creek plant": [r"basin creek"],
                 "glendive gt power station": [r"glendive"], "culbertson generation station": [r"culbertson"]}


def _s(v):
    return v if isinstance(v, str) else ""


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Montana"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        out.append({"id": pid, "name": r["Plant name"], "owner": clean_ws(str(r.get("Owner(s)", "") or "")),
                    "city": _s(r.get("City")), "county": norm_county(_s(r.get("Local area (taluk, county)")))})
    return out


def match_docket(plant, d):
    head = f"{d.get('name', '')} {d.get('description', '')} {' '.join(x['title'] for x in d.get('documents', [])[:60])}".lower()
    pats = PLANT_ALIASES.get(plant["name"].lower(), [])
    if "irp power station" in plant["name"].lower():
        return "plan placeholder plant; the docket is the plan it comes from" if re.search(r"integrated resource", head) and "northwestern" in head else None
    core = re.sub(r"\s+(generating station|generation station|power station|plant|gt power station)$", "", plant["name"].lower())
    if any(re.search(p, head) for p in pats) or (len(core) >= 6 and re.search(r"\b" + re.escape(core) + r"\b", head)):
        return "plant name in the docket title or a filing, check it is this plant"
    return None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        for p in plants:
            how = match_docket(p, d)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": 2024, "sources": sources, "dockets": dockets, "by_plant": by_plant,
            "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Montana Public Service Commission dockets on generation ({today})", "",
         "Dockets the commission features on its home page, opened as a guest in REDDI. A docket's REDDI address works only through "
         "the guest entry in a browser; cite the docket number, the filing number and the filer, and attach the document a person saves. "
         "The REDDI search and each filing's attachments are a human step (coverage entry reddi-dockets).", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No docket matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L.append(f"- **{d['docket']}**, {d['name']}: {d['description'][:300]} (filed {d['filed'] or 'unknown'}, newest filing {d['latest_filing']}, {d['filings_total']} filings)")
        L.append("")
    L += ["## Generation dockets that match no GEM plant (possible new plants, data center loads, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L.append(f"- **{d['docket']}**, {d['name']}: {d['description'][:300]} (filed {d['filed'] or 'unknown'}, newest filing {d['latest_filing']}, {d['filings_total']} filings)")
        for doc in d["documents"][:8]:
            L.append(f"  - {doc['date']} {doc['title'][:160]} ({doc['filed_by']})")
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--no-render", action="store_true", help="list the deep links, open nothing")
    ap.add_argument("--docket-text", help="a docket page a person saved from REDDI (HTML); parsed instead of opened")
    ap.add_argument("--only", help="comma-separated words; only links whose label contains one")
    a = ap.parse_args()
    plants = load_plants()
    links, dockets = [], []
    if a.docket_text:
        d = parse_docket(Path(a.docket_text).read_text(errors="replace"))
        dockets.append(docket_record({"label": d["title"], "url": a.docket_text}, d))
    else:
        home = fetch.fetch_page(HOME, timeout=90)
        if home.status != "200":
            report_failure(HOME, home.status, "commission home page")
            log("home page did not load")
            return 1
        links = deep_links(home.text)
        if a.only:
            words = a.only.lower().split(",")
            links = [x for x in links if any(w in x["label"].lower() for w in words)]
        log(f"{len(links)} featured dockets linked on {HOME}")
        for ln in links:
            if SKIP.search(ln["label"]) or a.no_render:
                continue
            for attempt in range(3):   # the guest page sometimes answers the login page; a second load opens it
                p = fetch.fetch_page(ln["url"], timeout=240, force_render=True)
                if p.status == "200" and "Docket Number" in (p.text or ""):
                    break
                time.sleep(6 * (attempt + 1))
            if p.status != "200" or "Docket Number" not in (p.text or ""):
                report_failure(ln["url"], p.status, "REDDI docket page (guest, full Chrome load) did not show a docket")
                log(f"  {ln['label']}: not read")
                continue
            d = parse_docket(p.text)
            saved = WORK / (re.sub(r"[^0-9A-Za-z]+", "_", d["docket"] or ln["label"])[:40] + ".html")
            saved.write_text(p.text, encoding="utf-8")
            log_download(saved, ln["url"], "harvest_psc: REDDI docket page (guest, Chrome render)")
            dockets.append(docket_record(ln, d))
            log(f"  {d['docket']}: {len(d['filings'])} filings")
            time.sleep(2)
    by_plant, matched = match_all(plants, dockets)
    sources = [{"name": "Montana PSC home page, featured dockets", "url": HOME, "how": f"{len(links)} REDDI deep links"},
               {"name": "REDDI docket pages (guest entry, full Chrome load)", "url": GUEST, "how": f"{len(dockets)} dockets read"}]
    write_outputs(Path(a.out), plants, dockets, by_plant, matched, sources, dt.date.today().isoformat())
    log(f"outputs in {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
