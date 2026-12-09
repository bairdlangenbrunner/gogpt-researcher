"""
Harvest Idaho Public Utilities Commission (IPUC) electric cases before a research sweep (scope us-id).

The commission's site, https://puc.idaho.gov, is server-rendered with no login. What was found on 2026-12-09:

  1. Case list. https://puc.idaho.gov/Case/Index/electric?closed=0|1&pn=1&ps=500&sc=1&sd=1&fv=<text>&fc=<column> lists cases (column 1
     is the case number, 3 the description; closed=1 lists closed cases). Each row is the case number, company and description with
     a link to /Case/Details/<id>. Case numbers read IPC-E-26-04 (Idaho Power electric, 2026, number 04), AVU-E (Avista), PAC-E
     (PacifiCorp).
  2. Case page. /Case/Details/<id> has the summary (last updated, case number, date filed, type, status, description) and every
     filed document under Case Files, Orders and Notices, Company, Staff, Intervenor and Public Comments, each a link to the
     commission's document system, https://lf-puc.idaho.gov/WebLink/DocView.aspx?dbid=0&id=<n>. The PDF itself comes from
     https://lf-puc.idaho.gov/WebLink/ElectronicFile.aspx?docid=<n>&dbid=0. The DocView address is the one to cite.
  3. Resource plans. Idaho Power's 2025 integrated resource plan is case IPC-E-25-23 (the plan is a Company document there).
     Avista and PacifiCorp file theirs in their home states, and their Idaho cases here carry the avoided-cost updates.

Steps:
  1. Read the case list for each utility and each year since --since, plus description searches for data centers, large loads and plants,
     and keep every case whose description is about generation, a certificate for a plant, a resource plan, a large load, a data center,
     a power purchase agreement for a plant or a retirement, plus the seeds.
  2. Read each kept case page and download up to --docs of its filed documents (application, orders, notices, company and staff papers
     first; public comments and petitions to intervene are skipped), extract text with pdftotext and keep size, maker, in-service and
     retirement lines.
  3. Match every case to the scope's GEM plants and write batches/us-id/harvest/psc_dockets.json (the shared list shape build_state_brief.py
     reads: dockets with facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-id/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts under
scopes/us-id/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean, clean_ws, docket_cache, get,  # noqa: E402
                         log_download, merge_facts, report_failure, sentences)

SCOPE = "us-id"
STATE = "Idaho"
BASE = "https://puc.idaho.gov/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
LF = "https://lf-puc.idaho.gov/WebLink/"

# Cases known on 2026-12-09, read whether or not the title filter keeps them. Looked up in the case list by number.
SEEDS = {
    "IPC-E-26-04": "Idaho Power certificates of public convenience and necessity for the South Hills and Peregrine gas plants, filed 2026-03-11",
    "IPC-E-25-29": "Idaho Power certificate for the Bennett Mountain expansion (nine engines, about 169 MW)",
    "IPC-E-25-23": "Idaho Power 2025 integrated resource plan (the source of the placeholder gas units)",
    "IPC-E-25-28": "Idaho Power petition to withdraw certificate no. 559 and a build transfer agreement",
    "IPC-E-25-08": "Idaho Power certificate for an owned resource (read for generation)",
    "IPC-E-26-30": "Idaho Power annual avoided cost forecast update (names the next resource of the plan)",
}
YEARS = (24, 25, 26)
PREFIXES = ("IPC-E", "AVU-E", "PAC-E")
DESC_SEARCHES = ("DATA CENTER", "LARGE LOAD", "NATURAL GAS", "POWER PLANT", "GENERATING", "PEAKER", "RETIRE", "RESOURCE PLAN", "TOLLING")
POWER_STYLE = re.compile(r"generat|power plant|natural gas|combustion|peaking|resource plan|integrated resource|\bIRP\b|data cent|large (load|customer)|"
                         r"retire|retirement|coal|plant|certificate|cpcn|tolling|energy sales agreement|power purchase|capacity|reciprocating", re.I)
RENEWABLE = re.compile(r"\bwind\b|solar|storage|battery|geothermal|hydro|biogas|digester", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|gas[- ]fired|combined cycle|peaking|reciprocating|engine|power plants?\b", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution|interconnection rules", re.I)
SKIP_DOC = re.compile(r"comments?_\d|public comment|petition to intervene|intervenor|affidavit|proof of|mailing|service list|news release|"
                      r"notice of parties|exh\b|exhibit \d|map|supplemental table|glossary", re.I)
KEEP_DOC = re.compile(r"application|petition|notice|order|testimony|direct|plan|stipulation|settlement|report|agreement|summary|"
                      r"comments|decision memo|reply|certificate|supplement", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
MATCH_BLOB_MIN = 8
MIN_YEAR = 2024
KEEP_SECTIONS = ("Case Files", "Orders & Notices", "Company", "Staff")


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def iso_date(s):
    """'10/02/26' or '10/02/2026' -> '2026-10-02'."""
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s or "")
    if not m:
        return ""
    y = int(m.group(3))
    return f"{y + 2000 if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"


# ---------------------------------------------------------------- network ---

def request(path, tries=3, **kw):
    url = path if path.startswith("http") else BASE + path
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=120, **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    page = get(url, timeout=300)  # the fetch ladder, then give up
    if page.status == "200" and page.text.strip():
        class _R:  # noqa: D401
            status_code, text, content = 200, page.text, page.text.encode()
        return _R()
    report_failure(url, "000", f"GET failed three times and the fetch ladder: {last}")
    return None


# ---------------------------------------------------------------- parsers ---

def parse_case_list(page_html):
    """Rows of the case list page: case number, internal id, company, description, address."""
    out = []
    for cid, no, comp, desc in re.findall(r'<a href="/[Cc]ase/Details/(\d+)">([^<]+)</a></td>\s*<td>([^<]*)</td>\s*<td>([^<]*)</td>', page_html):
        out.append({"docket": no.strip(), "case_id": cid, "utility": clean_ws(htmllib.unescape(comp)),
                    "title": clean_ws(htmllib.unescape(desc)), "url": f"{BASE}Case/Details/{cid}"})
    return out


def case_year(no):
    m = re.search(r"-(\d\d)-\d+$", no)
    return int(m.group(1)) if m else 0


def parse_case(page_html, url):
    """Summary and filed documents of one case page. Each document: label, address (the DocView page), download address, date, section."""
    cells = dict(re.findall(r'<td data-title="([^"]+)">(.*?)</td>', page_html, re.S))
    cells = {k: clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", v))) for k, v in cells.items()}
    docs, seen = [], set()
    for sec_html in re.split(r'<div class="div-header-box">', page_html)[1:]:
        name, _, body = sec_html.partition("</div>")
        section = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", name)))
        for date, href, label in re.findall(r'<div>\s*([\d/]+)\s*(?:&nbsp;|\s)*<a href="([^"]+)"[^>]*>(.*?)</a>', body, re.S):
            href = htmllib.unescape(href)
            m = re.search(r"[?&]id=(\d+)", href)
            if href in seen or not m:
                continue
            seen.add(href)
            docs.append({"label": clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", "", label))), "url": href, "date": iso_date(date), "section": section,
                         "download": f"{LF}ElectronicFile.aspx?docid={m.group(1)}&dbid=0"})
    return {"docket": cells.get("Case Number", ""), "title": cells.get("Description", ""), "filed": iso_date(cells.get("Date Filed", "")),
            "status": cells.get("Status", ""), "case_type": cells.get("Case Type", ""), "updated": iso_date(cells.get("Last Updated", "")),
            "documents": docs}


def doc_priority(d):
    name = f"{d['label']}"
    if SKIP_DOC.search(name) or d.get("section") not in KEEP_SECTIONS:
        return 9
    if re.search(r"^application|^petition|application", name, re.I):
        return 0
    if re.search(r"order|notice|certificate", name, re.I):
        return 1
    if re.search(r"direct|testimony", name, re.I):
        return 2
    return 3 if KEEP_DOC.search(name) else 8


def pick_docs(documents, limit):
    ranked = sorted((d for d in documents if doc_priority(d) < 8), key=lambda d: (doc_priority(d), documents.index(d)))
    return ranked[:limit]


# ------------------------------------------------------------------ reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def save_pdf(url, path):
    if path.exists():
        return True
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=240)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_psc: IPUC filed PDF")
                return True
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        path.with_suffix(".txt").write_text(page.text, encoding="utf-8")
        log_download(path.with_suffix(".txt"), url, "harvest_psc: filed document read through the fetch ladder")
    return False


def read_documents(folder, docs):
    out = []
    folder.mkdir(parents=True, exist_ok=True)
    for d in docs:
        path = folder / slug(d["label"])
        ok = save_pdf(d.get("download") or d["url"], path.with_suffix(".pdf"))
        pdf = path.with_suffix(".pdf")
        text = pdf_text(pdf) if ok else (path.with_suffix(".txt").read_text(encoding="utf-8") if path.with_suffix(".txt").exists() else "")
        if text.strip():
            path.with_suffix(".txt").write_text(text, encoding="utf-8")
            log_download(path.with_suffix(".txt"), d["url"], "harvest_psc: text of the saved PDF")
        out.append({"label": d["label"][:160], "url": d["url"], "date": d.get("date", ""), "name": d["label"][:160],
                    "state": "read" if text.strip() else "not read (no text layer or not downloaded)",
                    "facts": doc_facts(text) if text.strip() else {}})
    return out


def saved_text(folder, url, label=""):
    p = folder / (slug(label) + ".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


# ------------------------------------------------------- matching, facts ---

PLANT_PATTERNS = {
    "L100000402007": [r"bennett mountain"],
    "L100000402008": [r"evander andrews", r"danskin"],
    "L100000402009": [r"langley gulch"],
    "L100001083295": [r"kindle", r"\bpngc\b"],
    "L100001083007": [r"peregrine"],
    "L100001084612": [r"south hills"],
    "L100001047789": [r"power county (plant|generat|power|energy)", r"\buamps\b", r"utah associated municipal"],
    "L100000401736": [r"rathdrum"],
}
OWNER_PATTERNS = {"idaho power": r"idaho power"}
PLAN_STYLE = re.compile(r"integrated resource|resource plan|\bIRP\b|capacity deficiency|2025 integrated", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == STATE]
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
    def near_year(rx):
        # the key phrase and a 2020s year in one sentence, either order (a bare year alone is not a fact)
        return re.compile(f"(?:{rx.pattern}).*\\b20[2-5]\\d\\b|\\b20[2-5]\\d\\b.*(?:{rx.pattern})", re.I)
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, near_year(INSERVICE), 6),
        "retirement": pick_lines(text, near_year(RETIRE), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, idaho|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A docket in the shared shape with facts rebuilt from the saved filing texts."""
    d = dict(rec)
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f["url"], f.get("label", ""))
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = "read"
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    return d


def is_key(d):
    t = d.get("title") or ""
    if d["docket"] in SEEDS or d["docket"].startswith("TEN-YEAR-PLAN"):
        return True
    if WIRES.search(t) and not re.search(r"generat|power plant|power station|combined|combustion", t, re.I):
        return False
    if RENEWABLE.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(POWER_STYLE.search(t))


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", "")]).lower()
    if plant["plan"]:
        for key, rx in OWNER_PATTERNS.items():
            if key in plant["owners"] and PLAN_STYLE.search(d.get("title", "")) and re.search(rx, d.get("utility", "") + " " + head, re.I):
                return "resource or ten-year plan of the plant's utility; the plan placeholder plants stand for its planned units"
        return None
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the docket title or the reason it is listed"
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
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants if not p["plan"])
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d)
    unmatched = [d["docket"] for d in dockets if d["key"] and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "dockets": slim, "by_plant": by_plant, "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Idaho Public Utilities Commission cases, {stamp}", "",
         f"Electric dockets filed since {since} that look like generation, facility permits, plans, large loads or retirements, the seeds, and the "
         f"newest ten-year plan of each utility: {len(dockets)}. Docket and filed document addresses below are citable as they stand.", "",
         "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation, plan or large-load dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k]['url']})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r['title']}", f"- Applicant: {r.get('utility') or 'not shown'}",
              f"- Filed {r.get('filed') or 'date not shown'}, status {r.get('status') or 'not shown'}", f"- Address: {r['url']}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r.get("matched", [])]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        L += [f"- Document ({f['state']}): {f['label'][:100]} {f['url']}" for f in r.get("filings", [])]
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched



def list_cases(since_year):
    """Every electric case of the three utilities since the year, plus description searches, deduplicated by case number."""
    rows = {}

    def add(found):
        for r in found:
            if case_year(r["docket"]) >= since_year and re.match(r"(IPC|AVU|PAC)-E-", r["docket"]) or r["docket"] in SEEDS:
                rows.setdefault(r["docket"], r)
    for closed in (0, 1):
        for pre in PREFIXES:
            for y in YEARS:
                if y < since_year:
                    continue
                r = request("Case/Index/electric", params={"closed": closed, "pn": 1, "ps": 500, "sc": 1, "sd": 1, "fv": f"{pre}-{y}", "fc": 1})
                add(parse_case_list(r.text) if r else [])
        for term in DESC_SEARCHES:
            r = request("Case/Index/electric", params={"closed": closed, "pn": 1, "ps": 500, "sc": 1, "sd": 1, "fv": term, "fc": 3})
            for x in (parse_case_list(r.text) if r else []):
                if case_year(x["docket"]) >= since_year and "-E-" in x["docket"]:
                    rows.setdefault(x["docket"], x)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="keep cases filed on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filed documents read per case")
    ap.add_argument("--dockets", help="comma-separated case numbers to read as well")
    ap.add_argument("--only", help="comma-separated case numbers: read only these (smoke runs)")
    ap.add_argument("--no-docs", action="store_true", help="cases only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
        return

    index = list_cases(max(int(args.since[2:4]), MIN_YEAR - 2000))
    extra = list(SEEDS) + ([x.strip().upper() for x in args.dockets.split(",")] if args.dockets else [])
    want = {k: v for k, v in index.items() if is_key(v) or k in extra}
    if args.only:
        only = {x.strip().upper() for x in args.only.split(",")}
        want = {k: v for k, v in want.items() if k in only}
    log(f"{len(index)} cases listed, {len(want)} kept")
    records = []
    for d, row in sorted(want.items()):
        r = request(row["url"])
        if not r:
            records.append({**row, "seed": SEEDS.get(d, ""), "filings": [], "error": "case page not read after three tries"})
            continue
        info = parse_case(r.text, row["url"])
        rec = {"docket": d, "title": info["title"] or row["title"], "utility": row.get("utility", ""), "filed": info["filed"], "status": info["status"],
               "url": row["url"], "seed": SEEDS.get(d, ""), "document_count": len(info["documents"]), "filings": []}
        if not args.no_docs and is_key(rec):
            rec["filings"] = read_documents(cache / slug(d), pick_docs(info["documents"], args.docs))
        if rec["filed"] and rec["filed"] < args.since and d not in SEEDS:
            continue
        records.append(rec)
        log(f"{d}: {rec['title'][:90]}")
    for s_ in extra:
        if s_ not in want and not args.only:
            records.append({"docket": s_, "title": "", "utility": "", "filed": "", "status": "", "url": "", "seed": SEEDS.get(s_, ""), "filings": [],
                            "error": "seed case number not in the case list"})
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
    log("done")


if __name__ == "__main__":
    main()
