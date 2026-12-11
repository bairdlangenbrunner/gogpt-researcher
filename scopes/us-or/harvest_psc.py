"""
Harvest Public Utility Commission of Oregon (OPUC) electric dockets before a research sweep (scope us-or).

The commission's eDockets site, https://apps.puc.state.or.us/edockets/, is server-rendered with no login. Probed 2026-12-10:

  1. Docket lists. srchlist.asp?SearchType=Docket&Category=<prefix>&Company= lists every docket of one category as rows: docket number
     (LC 88 is the PGE 2026 integrated resource plan and clean energy plan, LC 85 PacifiCorp 2025, LC 87 Idaho Power 2025, UM is a
     miscellaneous docket such as a competitive bidding, large load or certification case, UE a rate case, UP a property or stock
     transfer), docket name, filing date, order number and date, and a link to docket.asp?DocketID=<id>. The prefix is sent with a trailing space
     ("LC ", "UM ").
  2. Docket page. docket.asp?DocketID=<id> lists every filing as a date, an action type and a description with a link to
     edocs.asp?FileType=<type>&FileName=<name>.pdf. The PDF itself is https://edocs.puc.state.or.us/efdocs/<type>/<name>.pdf.
  3. Resource plans. The integrated resource plan is the initial filing of an LC docket. PGE (LC 88, filed 2026-09-03), PacifiCorp (LC 85) and
     Idaho Power (LC 87) file them here; Avista and the other utilities file where they are regulated.

Steps:
  1. Read the docket lists of the categories in CATEGORIES and keep every docket filed since --since whose name is about generation, a
     resource plan, a request for proposals, a large load or data center tariff, a power purchase or build transfer agreement, a
     certificate, a retirement or a property sale, plus the seeds.
  2. Read each kept docket page and download up to --docs filings (initial filing, orders, notices, applications, testimony first;
     service lists, protective orders and public comments are skipped), extract text with pdftotext and keep size, maker, in-service
     and retirement lines.
  3. Match each docket to the scope's GEM plants and write batches/us-or/harvest/psc_dockets.json (the shared shape build_state_brief.py
     reads: dockets with facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-or/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts under
scopes/us-or/work/psc/, with no network.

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from harvest_lib import (DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, get, log_download,  # noqa: E402
                         merge_facts, report_failure, sentences)
from or_lib import PLANTS, UA, load_plants, log, slug  # noqa: E402

SCOPE = "us-or"
BASE = "https://apps.puc.state.or.us/edockets/"
EFDOCS = "https://edocs.puc.state.or.us/efdocs/"
CATEGORIES = ("LC ", "UM ", "UE ", "UP ", "UI ")
# Dockets known on 2026-12-10, read whether or not the title filter keeps them. Looked up in the docket lists by number.
SEEDS = {
    "LC 88": "Portland General Electric 2026 integrated resource plan and clean energy plan, filed 2026-09-03",
    "LC 85": "PacifiCorp 2025 integrated resource plan and clean energy plan, filed 2025-03-31",
    "LC 87": "Idaho Power 2025 integrated resource plan, filed 2025-06-27",
    "LC 80": "Portland General Electric 2023 integrated resource plan (acknowledged December 2024)",
    "UM 2274": "turned up in a 2026-12-10 search of resource dockets; read to see what it is",
    "UM 2273": "turned up in a 2026-12-10 search of resource dockets; read to see what it is",
    "UM 2317": "turned up in a 2026-12-10 search of resource dockets; read to see what it is",
}
MIN_YEAR = 2024
POWER_STYLE = re.compile(r"generat|power plant|natural gas|combustion|peaking|resource plan|integrated resource|\bIRP\b|data cent|large (load|customer)|"
                         r"retire|retirement|coal|plant|certificate|tolling|power purchase|\bppa\b|capacity|reciprocating|request for proposal|\brfp\b|"
                         r"competitive bid|all-source|resource (adequacy|acquisition)|build transfer|clean energy plan|beaver|carty|coyote|port westward|"
                         r"hermiston|klamath|boardman|transfer of|sale of", re.I)
RENEWABLE = re.compile(r"\bwind\b|solar|storage|battery|geothermal|hydro|biogas|community solar|net metering", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|gas[- ]fired|combined cycle|peaking|reciprocating|engine|power plants?\b|all-source", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution|interconnection rules|net metering|low income", re.I)
SKIP_ACTION = re.compile(r"signator|service list|protective order|public comment|certificate of service|motion to intervene|petition to intervene|"
                         r"notice of (appearance|withdrawal)|errata|letter|calendar|prehearing|conference|exhibit", re.I)
KEEP_ACTION = re.compile(r"initial|order|notice|application|testimony|stipulation|settlement|report|staff|comments|reply|brief|supplement|plan", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
OWNER_PATTERNS = {"portland general": r"portland general|\bpge\b", "pacificorp": r"pacificorp|pacific power", "avista": r"avista",
                  "idaho power": r"idaho power", "avangrid": r"avangrid"}
PLAN_STYLE = re.compile(r"integrated resource|resource plan|\bIRP\b|clean energy plan", re.I)
MATCH_BLOB_MIN = 8


def iso_date(s):
    """'3/31/2025' -> '2025-03-31'."""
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
                r.encoding = "latin-1"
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
def parse_docket_list(page_html):
    """Rows of an eDockets list: docket number, internal id, name, filing date, order number."""
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page_html, re.S):
        m = re.search(r'href="(?:\./)?docket\.asp\?DocketID=(\d+)"', row)
        if not m:
            continue
        cells = [clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", c))) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        cells = [c for c in cells if c not in ("", "[PDF]")]
        if len(cells) < 3:
            continue
        no = re.sub(r"\s*\[PDF\]", "", cells[0].replace("\xa0", " "))
        out.append({"docket": re.sub(r"\s+", " ", no).strip(), "case_id": m.group(1), "title": cells[1], "filed": iso_date(cells[2]),
                    "order": re.sub(r"\s*\[PDF\]", "", cells[3]) if len(cells) > 3 and re.match(r"\d\d-\d+", cells[3]) else "",
                    "url": f"{BASE}docket.asp?DocketID={m.group(1)}"})
    return out


def parse_docket(page_html, url):
    """Filings of one docket page: date, action type, description, PDF address, in page order (newest first)."""
    title = ""
    m = re.search(r"Docket Name[^<]*</[^>]+>\s*(?:<[^>]+>\s*)*([^<]+)", page_html)
    if m:
        title = clean_ws(htmllib.unescape(m.group(1)))
    docs = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page_html, re.S):
        link = re.search(r'href="edocs\.asp\?FileType=(\w+)&amp;FileName=([^&"]+)&amp;DocketID=\d+&amp;numSequence=(\d+)"', row)
        if not link:
            continue
        txt = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", row)))
        date = iso_date(txt)
        action = clean_ws(re.sub(r"^.*?Action:", "", txt)) if "Action:" in txt else ""
        docs.append({"label": "", "action": action[:90], "date": date, "pdf": f"{EFDOCS}{link.group(1)}/{link.group(2)}",
                     "url": f"{BASE}edocs.asp?FileType={link.group(1)}&FileName={link.group(2)}", "seq": int(link.group(3))})
    # Descriptions sit in the row after each filing row.
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", page_html, re.S)
    k = 0
    for i, row in enumerate(rows):
        if "edocs.asp?FileType=" in row and k < len(docs):
            nxt = clean_ws(htmllib.unescape(re.sub(r"<[^>]+>", " ", rows[i + 1]))) if i + 1 < len(rows) else ""
            docs[k]["label"] = clean_ws(re.sub(r"^Description\s*", "", nxt))[:200] or docs[k]["action"]
            k += 1
    return {"title": title, "documents": docs}


def doc_priority(d):
    name = f"{d['action']} {d['label']}"
    if SKIP_ACTION.search(d["action"]):
        return 9
    if re.search(r"^initial", d["action"], re.I):
        return 0
    if re.search(r"application|order|notice", d["action"], re.I):
        return 1
    if re.search(r"testimony|stipulation|settlement|report", name, re.I):
        return 2
    return 3 if KEEP_ACTION.search(name) else 8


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
                log_download(path, url, "harvest_psc: OPUC filed PDF")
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
        path = folder / slug(d["pdf"].rsplit("/", 1)[-1])
        ok = save_pdf(d["pdf"], path.with_suffix(".pdf"))
        pdf = path.with_suffix(".pdf")
        text = pdf_text(pdf) if ok else (path.with_suffix(".txt").read_text(encoding="utf-8") if path.with_suffix(".txt").exists() else "")
        if text.strip():
            path.with_suffix(".txt").write_text(text, encoding="utf-8")
            log_download(path.with_suffix(".txt"), d["pdf"], "harvest_psc: text of the saved PDF")
        label = (d["label"] or d["action"])[:160]
        out.append({"label": label, "url": d["pdf"], "date": d.get("date", ""), "name": label, "file": path.with_suffix(".txt").name,
                    "state": "read" if text.strip() else "not read (no text layer or not downloaded)",
                    "facts": doc_facts(text) if text.strip() else {}})
    return out


def saved_text(folder, f):
    p = folder / f.get("file", "x")
    return p.read_text(encoding="utf-8", errors="replace") if f.get("file") and p.exists() else ""


# ------------------------------------------------------- matching, facts ---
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
        return re.compile(f"(?:{rx.pattern}).*\\b20[2-5]\\d\\b|\\b20[2-5]\\d\\b.*(?:{rx.pattern})", re.I)
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, near_year(INSERVICE), 6),
        "retirement": pick_lines(text, near_year(RETIRE), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, oregon|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def plant_list(csv_path=None):
    plants = []
    for p in load_plants(csv_path=csv_path):
        plants.append({"id": p["id"], "name": p["name"], "owners": p["owners"], "county": p["county"], "plan": bool(re.search(r"\bIRP\b", p["name"]))})
    return plants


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
    t = d.get("title") or ""
    if d["docket"] in SEEDS:
        return True
    if WIRES.search(t) and not re.search(r"generat|power plant|power station|combined|combustion", t, re.I):
        return False
    if RENEWABLE.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(POWER_STYLE.search(t))


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", "")]).lower()
    pat = PLANTS.get(plant["id"], {}).get("rx")
    if plant["plan"]:
        for key, rx in OWNER_PATTERNS.items():
            if key in plant["owners"] and PLAN_STYLE.search(d.get("title", "")) and re.search(rx, d.get("utility", "") + " " + head, re.I):
                return "resource plan of the plant's utility; the plan placeholder plants stand for its planned units"
        return None
    if pat and re.search(pat, head, re.I):
        return "name in the docket title or the reason it is listed"
    if others_by_title or not pat:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for m in re.finditer(pat, blob, re.I)})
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
    Ls = [f"# Public Utility Commission of Oregon dockets, {stamp}", "",
          f"Electric dockets filed since {since} that look like generation, plans, bidding, large loads, certificates or retirements, and the seeds: "
          f"{len(dockets)}. Docket and filed document addresses below are citable as they stand.", "", "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            Ls.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    Ls += ["", "## Generation, plan or large-load dockets that match no GEM plant", ""]
    Ls += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k]['url']})" for k in unmatched] or ["None."]
    Ls += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        Ls += [f"### {r['docket']}", f"- Title: {r['title']}", f"- Applicant: {r.get('utility') or 'not shown'}",
               f"- Filed {r.get('filed') or 'date not shown'}, status {r.get('status') or 'not shown'}", f"- Address: {r['url']}"]
        if r.get("seed"):
            Ls.append(f"- Why it is a seed: {r['seed']}")
        Ls += [f"- Matches {m['plant']}: {m['how']}" for m in r.get("matched", [])]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            Ls += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        Ls += [f"- Document ({f['state']}): {f['label'][:100]} {f['url']}" for f in r.get("filings", [])]
        Ls.append("")
    (hv / "psc_dockets.md").write_text("\n".join(Ls) + "\n", encoding="utf-8")
    return by_plant, unmatched


def utility_of(title):
    t = title.lower()
    for key, rx in OWNER_PATTERNS.items():
        if re.search(rx, t):
            return key.title()
    return ""


def list_cases(since_year):
    """Every docket of the listed categories filed since the year, deduplicated by docket number, plus the seeds."""
    rows = {}
    for cat in CATEGORIES:
        r = request("srchlist.asp", params={"SearchType": "Docket", "Category": cat, "Company": ""})
        for x in (parse_docket_list(r.text) if r else []):
            if (x["filed"] and int(x["filed"][:4]) >= since_year) or x["docket"] in SEEDS:
                x["utility"] = utility_of(x["title"])
                rows.setdefault(x["docket"], x)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="keep dockets filed on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filed documents read per docket")
    ap.add_argument("--only", help="comma-separated docket numbers like 'LC 88,UM 2274': read only these (smoke runs)")
    ap.add_argument("--no-docs", action="store_true", help="dockets only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = plant_list()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
        return
    index = list_cases(max(int(args.since[:4]), MIN_YEAR))
    want = {k: v for k, v in index.items() if is_key(v) or k in SEEDS}
    if args.only:
        only = {x.strip().upper() for x in args.only.split(",")}
        want = {k: v for k, v in want.items() if k.upper() in only}
    log(f"{len(index)} dockets listed, {len(want)} kept")
    records = []
    for d, row in sorted(want.items()):
        r = request(row["url"])
        if not r:
            records.append({**row, "seed": SEEDS.get(d, ""), "filings": [], "error": "docket page not read after three tries"})
            continue
        info = parse_docket(r.text, row["url"])
        rec = {"docket": d, "title": row["title"] or info["title"], "utility": row.get("utility", ""), "filed": row["filed"], "status": "",
               "url": row["url"], "seed": SEEDS.get(d, ""), "document_count": len(info["documents"]), "filings": []}
        if not args.no_docs and is_key(rec):
            rec["filings"] = read_documents(cache / slug(d), pick_docs(info["documents"], args.docs))
        records.append(rec)
        log(f"{d}: {rec['title'][:90]}")
    for s_ in SEEDS:
        if s_ not in want and not args.only:
            records.append({"docket": s_, "title": "", "utility": "", "filed": "", "status": "", "url": "", "seed": SEEDS[s_], "filings": [],
                            "error": "seed docket number not in the docket lists"})
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
    log("done")


if __name__ == "__main__":
    main()
