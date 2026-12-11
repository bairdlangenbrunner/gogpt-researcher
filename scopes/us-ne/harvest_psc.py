"""
Harvest the Nebraska Power Review Board record before a research sweep (scope us-ne).

Nebraska has no public service commission for electric generation. Public power (OPPD, NPPD, the Lincoln Electric System, the
municipal systems and the Municipal Energy Agency of Nebraska) needs the approval of the Nebraska Power Review Board (NPRB) for
new generation and transmission, so the Board's record stands where a commission docket list stands in other scopes. The site
(https://powerreview.nebraska.gov/, Drupal, open, no login, probed 2026-12-10) holds:

  agenda, minutes, minutes archive   one page per meeting ("Minutes of the October 21, 2026, Meeting"), the agenda page links
                                     the applications to be taken up as PDFs named
                                     "PRB-4061-G -- NPPD (1) (694 MW Nat Gas & Fuel Oil in Lancaster Co) Application.pdf".
                                     PRB-<number>-G is a generation application (-T a transmission line, -ESR storage).
  orders issued by the board         complaint orders (C-numbers), merger and charter orders.
  NPRB FERC filings, conditions certain reports, general legal documents
  Load and Capability Reports        the yearly Nebraska Power Association report filed with the Board (2022 to 2026): every
                                     utility's units, additions and retirements. Read for each GEM plant.

Each generation application (PRB-####-G) becomes one case in psc_dockets.json: the number is "docket", the title gives the
utility, the unit count, the megawatts, the fuel and the county, and the application text gives turbine models, in-service
dates and retirements. Each Board meeting's minutes are read for the applications and plants they name. The Load and
Capability Report is read for sentences naming a GEM plant. Nothing here stages a record.

Output, in batches/us-ne/harvest/: psc_dockets.json (read by build_state_brief.py --harvest) and psc_dockets.md.
Copies of documents are in scopes/us-ne/work/psc/ (not committed) and logged with log_download.

Usage (from the repo root):
    python scopes/us-ne/harvest_psc.py                       # everything since --from-year (default 2023)
    python scopes/us-ne/harvest_psc.py --no-docs             # list cases, download nothing
    python scopes/us-ne/harvest_psc.py --match-only batches/us-ne/harvest/psc_dockets.json   # re-match, no network
"""
import argparse
import csv
import datetime as dt
import html
import json
import re
import sys
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean_ws, docket_cache, get, log_download,  # noqa: E402
                         merge_facts, report_failure, sentences, wayback_url)

BASE = "https://powerreview.nebraska.gov"
INDEX_PAGES = ["/", "/agenda", "/minutes", "/minutes-archive", "/orders-issued-board", "/nprb-ferc-filings", "/conditions-certain-reports",
               "/general-legal-and-related-documents", "/deregulation-activities", "/guidance-documents"]
OUT = REPO / "batches" / "us-ne" / "harvest"
WORK = docket_cache("us-ne")

APP = re.compile(r"PRB-?\s?(\d{4})(?:-(\d{4}))?-?(G|T|ESR|PDREGF)?\b", re.I)
GEN_TITLE = re.compile(r"\bGEN\b|\bMW\b|nat(ural)? gas|fuel oil|combustion|turbine|generat|engine|coal|nuclear", re.I)
TECH = re.compile(r"combined[- ]cycle|combustion turbine|simple[- ]cycle|peaking|reciprocating|internal combustion|aeroderivative|"
                  r"frame turbine|natural gas[- ]fired|gas[- ]fired|dual[- ]fuel|co-?fir|gas conversion|convert(ed|ing)? to (natural )?gas", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
LOCATION = re.compile(r"located (at|in|on|near|approximately)|site (is|in|at)|county,? nebraska|latitude|longitude|acres?", re.I)
GEN_WORDS = re.compile(r"generat|power plant|combustion|turbine|gas|retire|capacity|megawatt|\bMW\b|station|unit", re.I)

# Applications and orders known by hand 2026-12-10 (the Board's agenda page lists only the current meeting's documents). A seed whose
# address is not on the pages read is still listed, and read through the fetch ladder (then a Wayback copy).
SEED_APPS = [
    "https://powerreview.nebraska.gov/sites/default/files/doc/PRB-4061-G%20--%20NPPD%20%281%29%20%28694%20MW%20Nat%20Gas%20%26%20Fuel%20Oil%20in%20Lancaster%20Co%29%20Application.pdf",
    "https://powerreview.nebraska.gov/sites/default/files/doc/PRB-4057-G%20--%20LES%20%281%29%20%28104%20MW%20Nat%20Gas%20%26%20Fuel%20Oil%20in%20Lancaster%20Co%29%20Application.pdf",
]
WAYBACK_PREFIX = "powerreview.nebraska.gov/sites/default/files/doc/PRB-*"

# GEM plant id -> name patterns, set 2026-12-10 from the export and the Board's own titles. Plants not listed match on name words.
PSC_KNOWN = {
    "L100001048166": [r"princeton road", r"\bPRS\b", r"PRB-4061"],
    "L100000402113": [r"beatrice"],
    "L100000402172": [r"cass county"],
    "L100000407374": [r"turtle creek", r"225 MW in Sarpy|Sarpy County & 225|\b225 MW\b.{0,30}Sarpy"],
    "L100000402048": [r"terry bundy", r"PRB-4057", r"lancaster co.{0,40}104 MW|104 MW.{0,40}lancaster"],
    "L100000104041": [r"north omaha"],
    "L100000408880": [r"standing bear"],
    "L100000402047": [r"rokeby"],
    "L100000402174": [r"sarpy county (power|station|generat)"],
    "L100000408873": [r"jones street"],
    "L100000104044": [r"whelan"],
    "L100000104042": [r"platte (generating|station)"],
    "L100000104043": [r"sheldon"],
    "L100000104040": [r"nebraska city (station|power)"],
    "L100000104038": [r"gerald gentleman"],
}


def log(msg):
    print(f"[harvest-ne-psc] {msg}", file=sys.stderr, flush=True)


def iso(s):
    s = str(s or "")
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})\b", s)
    if m:
        mon = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"].index(m.group(1).lower()) + 1
        return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"
    m = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),?\s+(\d{4})\b", s)
    if m:
        mon = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"].index(m.group(1).lower()) + 1
        return f"{m.group(3)}-{mon:02d}-{int(m.group(2)):02d}"
    return ""


def absurl(h):
    return urllib.parse.urljoin(BASE + "/", html.unescape(h))


# ----------------------------------------------------------- page parsers ---

def parse_links(page_html):
    """[(text, absolute address)] of every link on a page, menu and footer included."""
    out = []
    for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', page_html or "", re.S | re.I):
        txt = clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", m.group(2))))
        if txt and m.group(1) and not m.group(1).startswith(("#", "javascript", "mailto", "tel")):
            out.append((txt, absurl(m.group(1))))
    return out


def parse_application_title(text):
    """'PRB-4061-G -- NPPD (1) (694 MW Nat Gas & Fuel Oil in Lancaster Co) Application' and
    'PRB-4021-4022-G (consolidated) --In re OPPD to Construct 675 MW in Cass - 225 MW in Sarpy' to their parts."""
    t = clean_ws(urllib.parse.unquote(text or ""))
    m = APP.search(t)
    if not m:
        return None
    kind = (m.group(3) or "").upper()
    number = f"PRB-{m.group(1)}" + (f"-{m.group(2)}" if m.group(2) else "") + (f"-{kind}" if kind else "")
    rest = t[m.end():].lstrip(" -\u2013\u2014:")
    rest = re.sub(r"^\(consolidated\)\s*[-\u2013\u2014]*\s*", "", rest, flags=re.I)
    rest = re.sub(r"^(In re|Re:)\s+", "", rest, flags=re.I)
    utility = re.split(r"\s*\(|\s+to\s+(?:construct|acquire|build)|\s+Order|\s+Application", rest, maxsplit=1, flags=re.I)[0].strip(" -")
    paren = re.findall(r"\(([^)]*)\)", rest)
    count = next((p for p in paren if re.fullmatch(r"\d+", p.strip())), "")
    desc = next((p for p in paren if re.search(r"MW|miles|kV|\bGEN\b", p, re.I)), "") or (rest if re.search(r"\bMW\b", rest) else "")
    mws = [float(x.replace(",", "")) for x in re.findall(r"([\d,.]+)\s*MW", desc, re.I)]
    county = re.search(r"\bin ([A-Z][A-Za-z.&' ,]+?)(?: Co(?:unty|unties)?\b|$)", desc)
    fuel = ""
    if re.search(r"nat(ural)? gas", desc, re.I):
        fuel = "natural gas"
    if re.search(r"fuel oil|diesel", desc, re.I):
        fuel = (fuel + " and fuel oil").strip()
    return {"number": number, "kind": kind, "utility": utility, "count": count, "mw": mws[0] if mws else None, "mws": mws,
            "fuel": fuel, "county": clean_ws(county.group(1)) if county else "", "description": desc}


WIRES = re.compile(r"\bkv\b|miles|transmission|substation|\bline\b|\bsub\b", re.I)
NOT_GAS = re.compile(r"\bwind\b|solar|photovoltaic|battery|storage|hydro|\bESR\b", re.I)
ORDERISH = re.compile(r"\border\b|petition|intervention|motion|notice|hearing|complaint", re.I)
MIN_NUMBER = 3900   # PRB-3900 is about 2021; older numbers are listed, not read


def is_gas_application(p, title):
    """A generation application or order that may be gas, oil or another thermal plant: PRB-####-G (or an unlettered number whose
    title names generation in MW), not a line, a wind or solar farm, or storage."""
    if p["kind"] not in ("G", ""):
        return False
    if NOT_GAS.search(title) and not re.search(r"natural gas|fuel oil|combustion|turbine", title, re.I):
        return False
    if p["kind"] == "G":
        return True
    return bool(re.search(r"\bMW\b", title)) and not (WIRES.search(title) and not re.search(r"to construct \d+ MW", title, re.I))


def parse_pages(index_pages):
    """Every link on the Board's index pages, sorted into applications (PRB-numbers), meeting minutes pages, minutes files,
    load and capability reports, orders and other documents. index_pages is {path: html}."""
    apps, minutes, reports, other = {}, {}, {}, []
    seen = set()
    for path, page in index_pages.items():
        for txt, url in parse_links(page):
            if (txt, url) in seen or "powerreview.nebraska.gov" not in url:
                continue
            seen.add((txt, url))
            p = parse_application_title(txt) if APP.search(txt) else None
            if p and is_gas_application(p, txt) and url.lower().split("?")[0].endswith((".pdf", ".docx")):
                p.update({"title": txt, "url": url, "listed_on": path})
                apps.setdefault(p["number"], p)
            elif re.search(r"^Minutes of the ", txt) or re.search(r"/minutes-[a-z]+-\d", url):
                minutes[url] = {"title": txt, "url": url, "date": iso(txt)}
            elif re.match(r"Minutes\s*[-–]\s*\w", txt) and url.lower().split("?")[0].endswith((".docx", ".pdf")):
                minutes[url] = {"title": txt, "url": url, "date": iso(txt)}
            elif re.search(r"Load (and|&) Capability|Coordinated (Long-Range )?Power Supply", txt, re.I):
                ym = re.search(r"\b(20\d\d)\b", txt)
                reports[url] = {"title": txt, "url": url, "year": ym.group(1) if ym else ""}
            elif url.lower().split("?")[0].endswith((".pdf", ".docx")):
                other.append({"title": txt, "url": url, "listed_on": path})
    return apps, minutes, reports, other


def app_from_url(url, listed_on):
    """An application record from a document address whose file name is the Board's title, or None."""
    title = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    title = re.sub(r"\.(pdf|docx)$", "", title, flags=re.I)
    p = parse_application_title(title) if APP.search(title) else None
    if not p or not is_gas_application(p, title):
        return None
    p.update({"title": title, "url": url, "listed_on": listed_on})
    return p


def discover_wayback():
    """Generation applications the Board no longer links from a live page: the Wayback CDX listing of the document folder."""
    out = {}
    try:
        r = requests.get("http://web.archive.org/cdx/search/cdx", params={"url": WAYBACK_PREFIX, "output": "json", "fl": "original",
                                                                          "collapse": "urlkey", "filter": "statuscode:200", "limit": 5000}, timeout=180)
        rows = r.json()[1:] if r.status_code == 200 else []
    except (requests.RequestException, ValueError):
        rows = []
    for (orig,) in rows:
        if orig.lower().split("?")[0].endswith((".pdf", ".docx")):
            a = app_from_url(orig.replace("http://", "https://"), "wayback listing of the document folder")
            if a:
                out.setdefault(a["number"], a)
    return out


# --------------------------------------------------------------- reading ---

def facts_of(text):
    parts = {"technology": [], "megawatts": [], "equipment_maker_model": [], "in_service": [], "retirement": [], "location": []}
    for s in sentences(text):
        if TECH.search(s):
            parts["technology"].append(s)
        if DOCKET_SIZE.search(s) and GEN_WORDS.search(s):
            parts["megawatts"].append(s)
        if DOCKET_MAKER.search(s) and re.search(r"turbine|engine|generator", s, re.I):
            parts["equipment_maker_model"].append(s)
        if INSERVICE.search(s) and YEAR.search(s):
            parts["in_service"].append(s)
        if RETIRE.search(s):
            parts["retirement"].append(s)
        if LOCATION.search(s):
            parts["location"].append(s)
    return merge_facts([parts])


def read_document(url, folder, name, max_chars=400000):
    """One document through the whole fetch ladder, saved as text. Returns (state, text)."""
    folder.mkdir(parents=True, exist_ok=True)
    txt = folder / (re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:90] + ".txt")
    if txt.exists():
        return "read", txt.read_text(encoding="utf-8", errors="replace")
    page = get(url, timeout=180)
    if page.status != "200" or not (page.text or "").strip():
        wb = wayback_url(url)
        page = get(wb, timeout=180) if wb else page
        if page.status != "200" or not (page.text or "").strip():
            report_failure(url, page.status, "NPRB document read failed, Wayback copy tried")
            return f"not read (status {page.status})", ""
        url = wb
    text = page.text[:max_chars]
    txt.write_text(text, encoding="utf-8")
    log_download(txt, url, "harvest_psc: Nebraska Power Review Board document (text)")
    return "read", text


def load_plants(plants=None):
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Nebraska":
                continue
            pid = r["GEM location ID"]
            if plants and pid not in plants:
                continue
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"], "statuses": set()})
            p["statuses"].add(r["Status"])
    res = []
    for p in out.values():
        p["statuses"] = sorted(p["statuses"])
        p["name_words"] = words(p["name"])
        res.append(p)
    return res


GENERIC = {"power", "station", "plant", "generating", "energy", "center", "facility", "the", "of", "road", "street", "county", "lake"}


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if len(w) > 2 and w not in GENERIC}


def match_case(plant, d):
    """How a case matches a plant, or None."""
    head = f"{d.get('docket', '')} {d.get('title', '')} {d.get('description', '')}".lower()
    pats = PSC_KNOWN.get(plant["id"])
    if pats and any(re.search(p, head, re.I) for p in pats):
        return "name in the case title"
    blob = d.get("text_blob", "")
    if pats:
        n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
        if n >= 3:
            return f"named {n} times in the document read, check the case is about this plant"
        return None
    ws = plant["name_words"]
    if ws and ws <= words(head):
        return "name words in the title, check it is this plant"
    return None


def match_all(plants, cases):
    by_plant = {p["id"]: [] for p in plants}
    for d in cases:
        d["matched"] = []
        for p in plants:
            how = match_case(p, d)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
    return by_plant


def case_from_application(a, read=None):
    text = (read or {}).get("text", "")
    filed = iso(text[:4000]) if text else ""
    title = a["title"]
    return {"docket": a["number"], "key": True, "utility": a["utility"], "filed": filed,
            "title": f"{a['utility']} generation application: {a['description'] or title}", "name": a["utility"],
            "description": a["description"], "units": a["count"], "megawatts_title": a["mw"], "fuel": a["fuel"], "county": a["county"],
            "kind": "application", "url": a["url"], "listed_on": BASE + a["listed_on"],
            "facts": facts_of(text) if text else {}, "documents": [{"title": title, "kind": "application", "url": a["url"], "date": filed,
                                                                      "read": bool(text)}],
            "text_blob": text}


def case_from_minutes(m, text):
    s = sentences(text)
    hits = [x for x in s if APP.search(x) or re.search(r"generat|combustion|turbine|natural gas|power plant|\bMW\b", x, re.I)]
    nums = sorted({f"PRB-{n}" + (f"-{n2}" if n2 else "") + (f"-{k.upper()}" if k else "") for n, n2, k in APP.findall(text)})
    return {"docket": "minutes " + (m["date"] or m["title"]), "key": True, "utility": "Nebraska Power Review Board", "filed": m["date"],
            "title": m["title"] + (f"; applications named: {', '.join(nums)}" if nums else ""), "name": "Board meeting minutes", "kind": "minutes",
            "url": m["url"], "facts": {"megawatts": [x for x in hits if DOCKET_SIZE.search(x)][:6], "technology": [x for x in hits if TECH.search(x)][:6]},
            "documents": [{"title": m["title"], "kind": "minutes", "url": m["url"], "date": m["date"], "read": True}], "text_blob": text}


def case_from_report(r, text, plants):
    hits, by = [], {}
    for x in sentences(text):
        for p in plants:
            pats = PSC_KNOWN.get(p["id"]) or [re.escape(p["name"].split(" power")[0])]
            if any(re.search(pt, x, re.I) for pt in pats) and re.search(r"MW|megawatt|retire|\bunit|turbine|addition|\bCT\b|gas", x, re.I):
                by.setdefault(p["id"], []).append(x[:300])
                hits.append(x)
    return {"docket": f"load and capability report {r.get('year') or ''}".strip(), "key": True, "utility": "Nebraska Power Association (filed with the Board)",
            "filed": r.get("year") or "", "title": r["title"], "name": "Load and Capability Report", "kind": "report", "url": r["url"],
            "facts": {"megawatts": [x[:300] for x in hits if DOCKET_SIZE.search(x)][:8], "retirement": [x[:300] for x in hits if RETIRE.search(x)][:8],
                      "in_service": [x[:300] for x in hits if INSERVICE.search(x)][:8]},
            "documents": [{"title": r["title"], "kind": "report", "url": r["url"], "date": r.get("year") or "", "read": True}],
            "plant_sentences": by, "text_blob": text}


# ---------------------------------------------------------------- output ---

def write_outputs(out_dir, plants, cases, by_plant, sources, today, from_year):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in cases]
    unmatched = [d["docket"] for d in cases if not d["matched"] and d["kind"] == "application"]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim, "by_plant": by_plant,
            "unmatched_generation": unmatched}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str), encoding="utf-8")
    by_id = {d["docket"]: d for d in cases}
    L = [f"# Nebraska Power Review Board record on generation ({today})", "",
         f"Generation applications (PRB-####-G), Board meeting minutes and Load and Capability Reports from {from_year} on. Nebraska has no "
         "public service commission for electric generation; the Board approves new public power generation. Addresses on "
         "powerreview.nebraska.gov are public and can be cited with the application number. Copies of documents read are in "
         "scopes/us-ne/work/psc/ and are not committed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']}), {p['city'] or 'city blank'}, {p['county'] or 'county blank'} County", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["Nothing matched.", ""]
            continue
        for k in ids:
            d = by_id[k]
            L.append(f"- **{d['docket']}** ({d['kind']}, {d.get('filed') or 'date not shown'}): {d['title'][:300]}; {d['url']}")
            for lab, key in (("Megawatts", "megawatts"), ("Technology", "technology"), ("In service", "in_service"), ("Retirements", "retirement")):
                if d.get("facts", {}).get(key):
                    L.append(f"  - {lab}: " + " | ".join(d["facts"][key][:3]))
            for s in (d.get("plant_sentences") or {}).get(p["id"], [])[:4]:
                L.append(f"  - Report line: {s}")
            L.append("  - Match: " + next(m["how"] for m in d["matched"] if m["plant_id"] == p["id"]))
        L.append("")
    L += ["## Generation applications that match no GEM plant (possible new plants or uprates)", ""]
    for k in unmatched:
        d = by_id[k]
        L.append(f"- **{k}**: {d['title'][:300]}; {d['url']}")
        for key in ("megawatts", "technology", "in_service"):
            if d.get("facts", {}).get(key):
                L.append(f"  - {key}: " + " | ".join(d["facts"][key][:2]))
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return unmatched


# ------------------------------------------------------------------ main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2023)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--plants", help="comma-separated GEM location IDs")
    ap.add_argument("--no-docs", action="store_true", help="list cases and meetings, download nothing")
    ap.add_argument("--match-only", metavar="JSON", help="re-match a saved psc_dockets.json, no network")
    a = ap.parse_args()
    plants = load_plants(set(a.plants.split(",")) if a.plants else None)
    today = dt.date.today().isoformat()
    if a.match_only:
        saved = json.loads(Path(a.match_only).read_text(encoding="utf-8"))
        cases = saved["dockets"]
        for d in cases:
            d["text_blob"] = ""
        by_plant = match_all(plants, cases)
        write_outputs(Path(a.out), plants, cases, by_plant, saved["sources"], today, saved.get("from_year", a.from_year))
        return
    pages, sources = {}, []
    for path in INDEX_PAGES:
        pg = get(BASE + path, timeout=90)
        if pg.status == "200":
            pages[path] = pg.text
            sources.append({"name": f"NPRB {path}", "how": "read", "url": BASE + path})
        else:
            sources.append({"name": f"NPRB {path}", "how": f"not read, status {pg.status}", "url": BASE + path})
    apps, minutes, reports, _other = parse_pages(pages)
    for u in SEED_APPS:
        a_ = app_from_url(u, "hand-checked list")
        if a_:
            apps.setdefault(a_["number"], a_)
    if not a.no_docs:
        for k, v in discover_wayback().items():
            apps.setdefault(k, v)
    log(f"{len(apps)} applications, {len(minutes)} minutes pages, {len(reports)} reports")
    cases = []
    for a_ in sorted(apps.values(), key=lambda x: x["number"]):
        read = {}
        if not a.no_docs and int(re.search(r"\d{4}", a_["number"]).group(0)) >= MIN_NUMBER:
            st, text = read_document(a_["url"], WORK / a_["number"], a_["number"])
            read = {"text": text, "state": st}
        cases.append(case_from_application(a_, read))
    for m in sorted(minutes.values(), key=lambda x: x["date"], reverse=True):
        if m["date"] and int(m["date"][:4]) < a.from_year:
            continue
        if a.no_docs:
            continue
        st, text = read_document(m["url"], WORK / "minutes", m["date"] or m["title"])
        if text:
            cases.append(case_from_minutes(m, text))
    for r in sorted(reports.values(), key=lambda x: x["year"], reverse=True):
        if r["year"] and int(r["year"]) < a.from_year or a.no_docs:
            continue
        st, text = read_document(r["url"], WORK / "reports", r["title"])
        if text:
            cases.append(case_from_report(r, text, plants))
    by_plant = match_all(plants, cases)
    for d in cases:
        for pid, ss in (d.get("plant_sentences") or {}).items():
            if d["docket"] not in by_plant.get(pid, []):
                by_plant.setdefault(pid, []).append(d["docket"])
                d["matched"].append({"plant_id": pid, "plant": next(p["name"] for p in plants if p["id"] == pid), "how": "plant named in the report"})
    write_outputs(Path(a.out), plants, cases, by_plant, sources, today, a.from_year)
    log(f"wrote {a.out}/psc_dockets.json: {len(cases)} cases")


if __name__ == "__main__":
    main()
