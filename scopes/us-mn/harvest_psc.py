"""
Harvest Minnesota Public Utilities Commission dockets before a research sweep (scope us-mn).

The Commission's eFiling site (https://efiling.web.commerce.state.mn.us, the successor of the old eDockets site, which no longer
connects) holds every filing in every docket: certificates of need (CN), power plant site permits (GS), resource plans (RP),
cogeneration (CG), energy storage (ESS), miscellaneous petitions (M), large load and data center tariffs. It answers without a
login, but behind a Cloudflare Turnstile check that only a real Chrome passes (mn_browser.py drives one; curl gets a "security
check" page). What was found on 2026-12-09:

  1. Docket list API. GET /api/dockets?description=<words>&docketTypeCodes=<CN|GS|RP|...>&receivedYear=<yyyy>&year=<yyyy>&number=<n>
     returns JSON {totalResults, content:[{fullNumber, simpleDocketNumber, description, docketType, companies:[{name}], year}]}.
     fullNumber looks like E002/RP-24-67 (utility code, type, two-digit year, number).
  2. Document search. GET /documents?doSearch=true&dockets=<yy-n>[&content=<words>][&receivedFrom=MM/DD/YYYY] returns a table, up to
     1000 rows: document id (20257-221343-01), a download link /documents/{GUID}/download?contentSequence=0, class, docket number and
     type in brackets, filer, document type, a short description and the date received. Several dockets can share one yy-n number, so
     the rows are filtered on the docket's type code. The `content` search reads the text of every filed document.
  3. Files. The download link returns the filed PDF (or Word or Excel file). A plain request gets the Turnstile page, so the file is
     saved through Chrome with its PDF viewer switched off.

Steps:
  1. Read every docket the type sweeps (CN, GS, RP, CG, ESS, PA, M with generation words) and the word searches return, plus seeds.
  2. Read each power docket's document table and download the filings that matter (applications, orders, notices, reports, plans)
     up to --docs per docket into scopes/us-mn/work/psc/<docket>/, extract text with pdftotext and keep the lines that give size,
     maker, county and year.
  3. Match every docket to the scope's GEM plants (by name, by search word hit and, for resource plan dockets, by owner to the plan
     placeholder plants) and write batches/us-mn/harvest/psc_dockets.json (the list shape build_state_brief.py reads: dockets with
     facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-mn/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts
under scopes/us-mn/work/psc/, with no network.

Nothing here is cited; a note may cite the addresses it prints. A filed document opens in a browser that has passed the Turnstile
check; the document id (for example 20257-221343-01) is the plain way to name it.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean, clean_ws, docket_cache, log_download,  # noqa: E402
                         merge_facts, report_failure, sentences)
from mn_browser import Browser  # noqa: E402

SCOPE = "us-mn"
BASE = "https://efiling.web.commerce.state.mn.us"

# Dockets known on 2026-12-09, read whether or not a search finds them: docket type, yy-n number, why.
SEEDS = {
    "CN-25-145": "Xcel Energy certificate of need for the Lyon County Generating Station (two 210 MW gas and diesel combustion turbines near Marshall)",
    "GS-25-154": "Lyon County Generating Station site permit (Xcel Energy)",
    "RP-24-67": "Xcel Energy (Northern States Power) 2025-2040 resource plan",
    "RP-25-127": "Minnesota Power (ALLETE) 2025 resource plan, with the Boswell Unit 3 gas refuel and the 750 MW gas plant it denied",
    "CN-24-435": "Amazon Becker data center certificate of need (about 250 diesel generators, up to 600 MW)",
    "GS-22-122": "Great River Energy minor alteration to the 170 MW Cambridge 2 gas peaking plant",
}
TYPES = ["CN", "GS", "RP", "CG", "ESS", "PA"]
YEARS = [2022, 2023, 2024, 2025, 2026]
# Words searched in the docket description (every docket type).
TERMS = ["natural gas", "combustion turbine", "peaking", "combined cycle", "generating station", "power plant", "data center",
         "large load", "large energy", "backup generator", "diesel", "Boswell", "Sherco", "Black Dog", "Riverside", "High Bridge",
         "Blue Lake", "Pleasant Valley", "Lakefield", "Cambridge", "Elk River", "Cannon Falls", "Faribault", "Hutchinson", "Rochester Public",
         "Solway", "Syl Laskin", "Steele", "Austin Energy", "Fairmont Energy", "Lyon County", "Mankato Energy", "Cottage Grove",
         "Inver Hills", "St. Bonifacius", "Glencoe", "Pine Bend", "Amazon", "Meta", "Tract", "Google", "Microsoft", "resource plan",
         "integrated resource", "request for proposals", "competitive resource acquisition", "Minnesota Power", "Otter Tail",
         "Great River Energy", "Southern Minnesota Municipal", "Minnesota Municipal Power", "Missouri River Energy", "Dairyland"]
# Words searched in the text of every filing since --since (the document search `content` field).
CONTENT_TERMS = ["data center natural gas generation", "behind the meter generation data center", "backup generators data center",
                 "combustion turbine certificate of need", "large load tariff generation"]
POWER_STYLE = re.compile(r"generat|power plant|power station|combined cycle|combustion|peaking|resource plan|integrated resource|"
                         r"natural gas.{0,40}(facility|plant|fired)|data cent|large load|large energy|acquisition|energy center|"
                         r"cogeneration|battery|storage|electric (service|vehicle)|gas-fired|refuel|retire|coal", re.I)
GEN_STYLE = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaking|resource plan|integrated resource|"
                       r"data cent|acquisition|natural gas|large load|large energy|refuel|retire|coal|dispatchable|firm", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution|pipeline|solar|wind", re.I)
KEEP_DOC = re.compile(r"initial filing|order|decision|notice|report|briefing|scoping|exhibit|testimony|comments|plan|letter|"
                      r"compliance filing|supplemental|response|reply", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission|refuel", re.I)
MATCH_BLOB_MIN = 8


def log(msg):
    print(f"[harvest-mn-psc] {msg}", file=sys.stderr, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


# ----------------------------------------------------------------- network ---

class Net:
    """eFiling through a real Chrome (answers cached by address under `cache`); `responder(url)` replaces it in tests."""

    def __init__(self, cache=None, responder=None):
        self.cache = cache
        self.responder = responder
        self.browser = None

    def close(self):
        if self.browser:
            self.browser.close()
            self.browser = None

    def _browser(self):
        if self.browser is None:
            self.browser = Browser(wait=75, max_requests=30)
        return self.browser

    def page(self, path):
        """(mime, text) of one eFiling page or API answer, or None after three tries."""
        url = path if path.startswith("http") else BASE + path
        if self.responder:
            r = self.responder(url)
            return None if r is None else ("application/json" if not isinstance(r, str) else "text/html", r if isinstance(r, str) else json.dumps(r))
        for i in range(3):
            status, mime, text = self._browser().get(url)
            if status == "200" and text.strip() and "Security check" not in text[:3000]:
                return mime, text
            time.sleep(3 * (i + 1))
        report_failure(url, "000", "eFiling page not answered after three tries through Chrome")
        return None

    def json(self, path):
        got = self.page(path)
        if not got:
            return None
        try:
            return json.loads(got[1])
        except ValueError:
            return None

    def download(self, url, dest):
        if self.responder:
            return None
        if dest.exists() and dest.stat().st_size > 0:
            return dest
        got = self._browser().download(url, dest, timeout=150)
        if got:
            log_download(dest, url, "harvest_psc: eFiling filed document through Chrome")
        else:
            report_failure(url, "000", "eFiling document did not download through Chrome")
        return got


# ----------------------------------------------------------------- parsers ---

def parse_dockets(j):
    """Docket rows of /api/dockets."""
    out = []
    for c in (j or {}).get("content") or []:
        code = (c.get("docketType") or {}).get("code") or ""
        out.append({"docket": c.get("fullNumber") or "", "simple": c.get("simpleDocketNumber") or "", "type": code,
                    "title": clean_ws(c.get("description")), "year": c.get("year"),
                    "companies": [clean_ws(x.get("name")) for x in c.get("companies") or []]})
    return [d for d in out if d["docket"]]


def parse_doc_rows(html):
    """Rows of the document search table."""
    rows = []
    for tr in re.findall(r"<tr>\s*<th scope=\"row\"[^>]*>.*?</tr>", html or "", re.S):
        link = re.search(r'<a href="(/documents/\{[^"]+\}/download\?[^"]*)"[^>]*title="([^"]*)"[^>]*>([^<]+)</a>', tr)
        if not link:
            continue
        cells = re.findall(r'<td class="edockets ([a-z-]+)">(.*?)</td>', tr, re.S)
        c = {k: clean_ws(clean(v)) for k, v in cells}
        spans = re.findall(r"<span>([^<]*)</span>", dict(cells).get("docket-id", ""))
        company = re.search(r'edockets docket-id">.*?</td>\s*<td>(.*?)</td>', tr, re.S)
        href = link.group(1).replace("&amp;", "&")
        guid = re.search(r"\{([^}]+)\}", href).group(1)
        rows.append({"id": link.group(3).strip(), "guid": guid, "size": link.group(2),
                     "url": f"{BASE}/documents/{{{guid}}}/download?contentSequence=0", "class": c.get("classification", ""),
                     "docket": spans[0].strip() if spans else "", "type_code": (spans[1].strip("() ") if len(spans) > 1 else ""),
                     "company": clean_ws(clean(company.group(1))) if company else "", "type": c.get("document-type", ""),
                     "info": c.get("additional-info", ""), "date": us_date(c.get("received-date", ""))})
    return rows


def docs_url(simple, extra=None):
    q = {"doSearch": "true", "dockets": simple, "pageSize": "1000"}
    q.update(extra or {})
    return f"{BASE}/documents?{urlencode(q)}"


# ------------------------------------------------------------------- reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def file_text(path):
    head = Path(path).read_bytes()[:8]
    if head.startswith(b"%PDF"):
        return pdf_text(path)
    if head.startswith(b"PK"):
        import zipfile
        try:
            with zipfile.ZipFile(path) as z:
                if "word/document.xml" in z.namelist():
                    return re.sub(r"<[^>]+>", " ", re.sub(r"</w:p>", "\n", z.read("word/document.xml").decode("utf-8", "replace")))
        except zipfile.BadZipFile:
            return ""
        return ""
    return ""


def read_docket(net, d, rows, cache, docs_limit):
    """Download and read the filings that matter in one docket (rows of its document table)."""
    folder = cache / slug(d["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    todo = [r for r in rows if KEEP_DOC.search(r["type"]) and r["class"].lower() == "public"
            and not re.search(r"\.(xlsx?|csv)", r["info"], re.I)]
    todo = sorted(todo, key=lambda r: r["date"])
    # first and newest filings carry the application and the latest order
    todo = (todo[:docs_limit // 2] + todo[-(docs_limit - docs_limit // 2):]) if len(todo) > docs_limit else todo
    out = []
    for r in todo:
        dest = folder / f"{slug(r['id'])}.pdf"
        got = net.download(r["url"], dest)
        text = file_text(got) if got else ""
        txt = folder / f"{slug(r['id'])}.txt"
        if got and text.strip():
            txt.write_text(text, encoding="utf-8")
            log_download(txt, r["url"], "harvest_psc: text of the saved filing")
        elif txt.exists():
            text = txt.read_text(encoding="utf-8", errors="replace")
        out.append({"action": r["id"], "date": r["date"], "description": f"{r['type']}: {r['info']} (filed by {r['company']})"[:240], "url": r["url"],
                    "document_id": r["id"], "state": "read" if text.strip() else "not read (no text layer or not downloaded)",
                    "facts": filing_facts(text) if text.strip() else {}})
    return out


def filing_facts(text):
    sents = sentences(text)
    keep = [s for s in sents if (DOCKET_SIZE.search(s) or DOCKET_MAKER.search(s)) and 25 < len(s) < 400]
    years = [s for s in sents if YEAR.search(s) and re.search(r"in[- ]service|commercial operation|retire|complet|online", s, re.I) and 25 < len(s) < 400]
    county = [s for s in sents if re.search(r"county|located|miles", s, re.I) and 25 < len(s) < 300]
    return {"size_and_maker": keep[:10], "dates": years[:6], "location": county[:5]}


# ------------------------------------------------------- matching, facts ---

# Words of a docket title that tie it to a GEM plant, by GEM location ID.
PLANT_PATTERNS = {
    "L100000103997": [r"black dog"],
    "L100000402137": [r"blue lake"],
    "L100000103998": [r"boswell"],
    "L100000401987": [r"cambridge (2 )?(peaking|plant|station|generat)", r"great river energy.{0,60}cambridge"],
    "L100000402020": [r"cannon falls (energy|power|generat)"],
    "L100000407483": [r"cascade creek"],
    "L100000401988": [r"elk river (station|peaking|power|energy|generat)", r"great river energy.{0,60}elk river"],
    "L100000402093": [r"faribault energy"],
    "L100000408058": [r"pine bend"],
    "L100001047815": [r"glencoe (light|power|electric|municipal)"],
    "L100000104685": [r"high bridge"],
    "L100000402006": [r"hutchinson (utilities|plant|power)"],
    "L100001047793": [r"inver hills"],
    "L100000401675": [r"cottage grove (cogeneration|power|energy|plant|facility)", r"\blsp\b.{0,30}cottage grove"],
    "L100000401989": [r"lakefield"],
    "L100001047834": [r"lyon county generating", r"lyon county.{0,40}(combustion|gas|peaking|turbine)"],
    "L100000402287": [r"mankato energy"],
    "L100001047810": [r"minnesota river (power|station|generat|plant)"],
    "L100000401990": [r"pleasant valley.{0,30}(station|peaking|generat|power)"],
    "L100000104694": [r"riverside.{0,30}(generat|plant|power|station|repower)"],
    "L100001047842": [r"rochester public utilities.{0,80}(gas|peaking|generat|engine|turbine|resource)"],
    "L100001047812": [r"shakopee energy"],
    "L100000402182": [r"solway"],
    "L100000409229": [r"bonifacius"],
    "L100001047844": [r"steele energy", r"austin energy station"],
    "L100000104006": [r"laskin"],
    "L100001047833": [r"westside energy"],
    "L100001047926": [r"amazon.{0,60}(becker|data cent|generat)", r"becker.{0,60}data cent"],
}
# Plan placeholder plants (name holds "IRP") belong to a utility; its resource plan docket matches them.
OWNER_PATTERNS = {"xcel energy": r"northern states power|xcel", "minnesota power": r"minnesota power|allete"}
PLAN_STYLE = re.compile(r"integrated resource|resource plan|\bIRP\b|resource acquisition|all-source", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Minnesota"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        owners = r.get("Owner(s)") if isinstance(r.get("Owner(s)"), str) else ""
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "owners": owners.lower(),
                       "county": county if isinstance(county, str) else "", "plan": bool(re.search(r"\bIRP\b", str(r["Plant name"])))})
    return plants


def pick_lines(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, minnesota|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, filing):
    p = folder / f"{slug(filing.get('document_id') or filing.get('action'))}.txt"
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A docket in the shared shape: docket, utility, filed, title, url plus facts from the saved filing texts."""
    d = dict(rec)
    if "error" in d:
        return d
    names = [c if isinstance(c, str) else c.get("company", "") for c in d.pop("companies", None) or d.get("company_names") or []]
    d["company_names"] = names   # build_state_brief reads a `companies` key as a list of dicts, so ours is named differently
    d["utility"] = ", ".join(names) or d.get("utility", "")
    d["filed"] = d.get("filed") or d.get("first_filed", "")
    d["url"] = d.get("url") or docs_url(d.get("simple", ""))
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f)
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = "read"
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    return d


def is_key(d):
    """A generation docket: its title is about generation, a resource plan, a retirement or a large load, not a line."""
    t = d.get("title") or ""
    if WIRES.search(t) and not re.search(r"generat|power plant|power station|combined|combustion|natural gas", t, re.I):
        return False
    return bool(GEN_STYLE.search(t)) or d.get("seed_key") in SEEDS or d["docket"].split("/")[-1] in SEEDS


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", ""), " ".join(a.get("description", "") for a in d.get("recent") or [])]).lower()
    if plant["plan"]:
        for key, rx in OWNER_PATTERNS.items():
            if key in plant["owners"] and PLAN_STYLE.search(d.get("title", "")) and re.search(rx, d.get("utility", "") + " " + head, re.I):
                return "resource plan docket of the plant's utility; the plan placeholder plants stand for its planned units"
        return None
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the docket title or a recent filing"
    terms = " ".join(d.get("terms") or []).lower()
    if any(re.search(p, terms, re.I) for p in pats):
        return "found by a search for the plant name (check the docket is about this plant)"
    if others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in pats for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the filings read, check the docket is about this plant" if n >= MATCH_BLOB_MIN else None


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        if "error" in d:
            continue
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants if not p["plan"])
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, terms, dockets, plants, stamp, harvested=None):
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d) if "error" not in d else False
    unmatched = [d["docket"] for d in dockets if d.get("key") and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "dockets": slim, "by_plant": by_plant, "unmatched_generation": unmatched},
                                                   indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Minnesota Public Utilities Commission dockets, {stamp}", "",
         f"Search words: {len(terms)}. Dockets found since {since} or named as a seed: {len(dockets)}. Docket addresses and filing ids below are "
         "citable as they stand (a filing opens in a browser that has passed the site's check).", "", "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k]['url']})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        d = r["docket"]
        if "error" in r:
            L += [f"### {d}", f"- Docket not read: {r['error']}", ""]
            continue
        L += [f"### {d}{' (power)' if r.get('power') else ''}", f"- Title: {r['title']}", f"- Utility: {r.get('utility') or 'not shown'}",
              f"- Address: {r['url']}", f"- {r.get('action_count', 0)} filings, first filed {r.get('first_filed', '')}, last filed {r.get('last_filed', '')}",
              f"- Found by: {', '.join(r.get('terms') or []) or 'seed'}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r.get("matched", [])]
        L += [f"- Recent filing {a['action']} on {a['date']}: {a['description'][:220]}" for a in r.get("recent") or []]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in r.get("filings", []):
            L.append(f"- Filing {f['action']} on {f['date']} ({f['state']}): {f['url']} {f['description'][:120]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


# -------------------------------------------------------------------- main ---

def discover(net, since, terms, content_terms, log=log):
    """Dockets by type and year, by description word and by filing text: simple number + type -> record."""
    found = {}

    def add(rows, how):
        for r in rows:
            e = found.setdefault(r["docket"], dict(r, terms=set()))
            e["terms"].add(how)

    for t in TYPES:
        for y in YEARS:
            if y < int(since[:4]):
                continue
            add(parse_dockets(net.json(f"/api/dockets?{urlencode({'docketTypeCodes': t, 'receivedYear': y})}")), f"type {t} {y}")
        log(f"type {t}: {sum(1 for e in found.values() if e['type'] == t)} dockets so far")
    for w in terms:
        rows = parse_dockets(net.json(f"/api/dockets?{urlencode({'description': w})}"))
        rows = [r for r in rows if (r["year"] or 0) >= int(since[:4]) or r["docket"].split("/")[-1] in SEEDS]
        add(rows, w)
        log(f"{w}: {len(rows)} dockets")
    for w in content_terms:
        got = net.page(docs_url("", {"content": w, "dockets": "", "receivedFrom": dt.date.fromisoformat(since).strftime("%m/%d/%Y")}))
        rows = parse_doc_rows(got[1]) if got else []
        for r in rows:
            e = found.setdefault(f"{r['docket']}~{r['type_code']}", {"docket": f"{r['type_code']}-{r['docket']}", "simple": r["docket"], "type": r["type_code"],
                                                                      "title": f"(found only by a filing text search: {r['type']} {r['info']})",
                                                                      "year": None, "companies": [r["company"]], "terms": set()})
            e["terms"].add(f"filing text: {w}")
        log(f"filing text '{w}': {len(rows)} filings")
    return found


def seed_records(net, found):
    for key, why in SEEDS.items():
        typ, yy, n = key.split("-")
        have = [k for k in found if k.split("/")[-1] == key]
        if have:
            found[have[0]]["seed"] = why
            continue
        rows = parse_dockets(net.json(f"/api/dockets?{urlencode({'docketTypeCodes': typ, 'year': 2000 + int(yy), 'number': n})}"))
        if rows:
            found[rows[0]["docket"]] = dict(rows[0], terms=set(), seed=why)
        else:
            found[f"?/{key}"] = {"docket": f"?/{key}", "simple": f"{yy}-{n}", "type": typ, "title": why, "year": 2000 + int(yy), "companies": [],
                                 "terms": set(), "seed": why}


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2022-01-01", help="keep dockets filed on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filings read per docket")
    ap.add_argument("--terms", help="comma-separated description search words instead of the built-in list")
    ap.add_argument("--dockets", help="comma-separated docket keys like CN-25-145 to read as well")
    ap.add_argument("--no-docs", action="store_true", help="dockets and document lists only, no downloads")
    ap.add_argument("--only-seeds", action="store_true", help="read only the seeds and --dockets (a smoke test)")
    ap.add_argument("--match-only", action="store_true",
                    help="rebuild psc_dockets.json and .md from the saved json and saved filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    terms = [t.strip() for t in args.terms.split(",")] if args.terms else TERMS
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), terms, dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    net = Net()
    try:
        run(net, plants, args, terms, cache, hv)
    finally:
        net.close()


def run(net, plants, args, terms, cache, hv):
    found = {} if args.only_seeds else discover(net, args.since, terms, CONTENT_TERMS)
    for extra in [x.strip() for x in (args.dockets or "").split(",") if x.strip()]:
        SEEDS.setdefault(extra, "named on the command line")
    seed_records(net, found)
    if args.only_seeds:
        found = {k: v for k, v in found.items() if v.get("seed")}
    out = {}
    for key, h in sorted(found.items()):
        if "error" in h:
            continue
        power = bool(POWER_STYLE.search(h["title"])) or bool(h.get("seed"))
        rec = {"docket": h["docket"], "simple": h["simple"], "type": h["type"], "title": h["title"], "seed": h.get("seed", ""), "companies": h["companies"],
               "terms": sorted(h["terms"]), "power": power, "parties": [{"party": c, "role": "company"} for c in h["companies"]],
               "url": docs_url(h["simple"], {}), "open": False}
        rows = []
        if power and h["simple"]:
            got = net.page(docs_url(h["simple"]))
            rows = [r for r in parse_doc_rows(got[1] if got else "") if r["type_code"] == h["type"]] if got else []
            rows.sort(key=lambda r: r["date"])
            rec.update(action_count=len(rows), first_filed=rows[0]["date"] if rows else "", last_filed=rows[-1]["date"] if rows else "",
                       recent=[{"action": r["id"], "date": r["date"], "description": f"{r['type']}: {r['info']} (filed by {r['company']})"[:220]} for r in rows[-5:]])
            if not args.no_docs and rows:
                rec["filings"] = read_docket(net, rec, rows, cache, args.docs)
        else:
            rec.update(action_count=0, first_filed="", last_filed="", recent=[])
        out[key] = rec
        log(f"{h['docket']}: {h['title'][:80]} ({len(rows)} filings)")
    dockets = [docket_record(r, cache) for r in out.values()]
    by_plant, unmatched = write_outputs(hv, args.since, terms, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


if __name__ == "__main__":
    main()
