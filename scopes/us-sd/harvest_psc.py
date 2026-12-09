"""
Harvest South Dakota Public Utilities Commission (PUC) electric dockets before a research sweep (scope us-sd).

The commission's site, https://puc.sd.gov, is plain server-rendered pages with no login and no script
engine. What was found on 2026-12-08:

  1. Year index. https://puc.sd.gov/Dockets/Electric/<year>/default.aspx lists every electric docket of
     the year, one paragraph each: docket number (EL26-031), the title with the applicant in bold, the
     date filed and the status (Pending and so on). 2026 had 36 dockets, 2025 had 41.
  2. Docket page. https://puc.sd.gov/Dockets/Electric/<year>/<docket>.aspx has the title, date filed,
     intervention date, status, agendas and minutes, orders and every filed document as a link to
     /commission/dockets/electric/<year>/<docket>/<file>.pdf. Energy facility permit dockets (a plant of
     100 MW or more needs one, SDCL 49-41B) also carry the application, public input meeting notice and
     party status papers. Confidential files sit under /conf/ and are not read.
  3. Ten-year plans. Every investor-owned utility and Basin Electric files a ten-year plan every two years
     (https://puc.sd.gov/10utilityyearplan/default.aspx; PDFs under /commission/commissionaction/10yearplan/):
     the newest are BHE2026, mdu2026, NWE2026, OTP2026, Xcel2026 and BasinElectric2024. Each is read as
     a pseudo-docket named TEN-YEAR-PLAN-<utility>-<year> so its plant and megawatt lines reach the briefs.
  4. Large-load and data center dockets (EL26-021 Otter Tail very large customer class, EL26-008 Black Hills
     blockchain interruptible service, EL25-015 a 155 MW storage-site large load) are seeds below.

Steps:
  1. Read the year index of every docket year since --since and keep every docket whose title is about
     generation, a facility permit, a resource or ten-year plan, a large load, a data center, blockchain
     or a retirement, plus the seeds.
  2. Read each kept docket page and download up to --docs of its filed documents (application, petition,
     notice, orders first; maps and exhibits of maps are skipped), extract text with pdftotext and keep
     size, maker, in-service and retirement lines.
  3. Read the newest ten-year plan of each utility the same way.
  4. Match every docket to the scope's GEM plants and write batches/us-sd/harvest/psc_dockets.json (the shared
     list shape build_state_brief.py reads: dockets with facts and matched, by_plant, unmatched_generation)
     and psc_dockets.md.

Offline: `python scopes/us-sd/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the
saved filing texts under scopes/us-sd/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean, clean_ws, docket_cache, get,  # noqa: E402
                         log_download, merge_facts, report_failure, sentences)

SCOPE = "us-sd"
BASE = "https://puc.sd.gov/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# Dockets known on 2026-12-08, read whether or not the title filter keeps them.
SEEDS = {
    "EL26-031": "NorthWestern Energy facility permit for the Hub City Energy Park (Aberdeen III), about 131 MW of gas turbines near Aberdeen, filed 2026-10-02",
    "EL25-028": "Western Minnesota Municipal Power Agency (Missouri River Energy Services) facility permit for the Toronto Power Plant, 145 MW, Deuel County",
    "EL25-038": "NorthWestern Energy notice of intent for the Aberdeen gas plant (the Hub City project's first filing)",
    "EL26-024": "Black Hills Power phase-in rate plan amendment for the Lange II plant at Rapid City",
    "EL26-021": "Otter Tail Power new class for very large customers and a data center rate schedule (75 MW and larger)",
    "EL26-008": "Black Hills Power blockchain interruptible electric service agreement",
    "EL25-015": "Otter Tail Power service agreement for the Big Stone South storage large load (155 MW partly controllable)",
    "EL26-019": "NorthWestern Energy phase-in rate rider petition tied to its generation additions",
    "EL25-022": "Otter Tail Power application (read for generation)",
    "EL25-030": "Basin Electric facility permit application in Haakon County (a transmission line; read to settle that it is not generation)",
}
TEN_YEAR_PLANS = {
    "Black Hills Power": ("BHE2026", 2026), "Montana-Dakota Utilities": ("mdu2026", 2026), "NorthWestern Energy": ("NWE2026", 2026),
    "Otter Tail Power": ("OTP2026", 2026), "Xcel Energy": ("Xcel2026", 2026), "Basin Electric Power Cooperative": ("BasinElectric2024", 2024),
}
PLAN_BASE = BASE + "commission/commissionaction/10yearplan/"
POWER_STYLE = re.compile(r"generat|energy conversion|conversion facility|power plant|power station|natural gas|combustion|peaking|"
                         r"resource plan|integrated resource|ten[- ]year|10[- ]year|energy facility plan|data cent|large (load|customer)|"
                         r"very large|blockchain|crypto|interruptible|retire|coal|phase[- ]in|plant", re.I)
RENEWABLE = re.compile(r"\bwind\b|solar|storage|battery|geothermal|hydro", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|gas[- ]fired|combined cycle|peaking|reciprocating|engine", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution|interconnection agreement", re.I)
SKIP_DOC = re.compile(r"exh\d|exhibit \d|map|affidavit|proof of|mailing|return mail|sign.?in|service list|party status|filing fee|"
                      r"recording|presentation|handout|guide", re.I)
KEEP_DOC = re.compile(r"application|petition|notice|order|testimony|plan|stipulation|settlement|report|letter|ltr|agreement|summary|"
                      r"supplement|brief|comments", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
MATCH_BLOB_MIN = 8
MIN_YEAR = 2024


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

def parse_year_index(html, year):
    """Dockets of one year index page: docket, title, utility (the first bold name), filed, status, address.
    The pages are hand-edited, so each docket is the stretch from its link to the next docket link."""
    out, seen = [], set()
    marks = list(re.finditer(r'<a href="(EL\d\d-\d{3})\.aspx">(.*?)</a>', html, re.S))
    for i, m in enumerate(marks):
        docket = m.group(1)
        if docket in seen:
            continue
        seen.add(docket)
        chunk = html[m.end(): marks[i + 1].start() if i + 1 < len(marks) else m.end() + 600]
        chunk = chunk.split("</p>")[0][:600]
        bold = re.search(r"<strong>(.*?)</strong>", m.group(2), re.S)
        title = re.sub(r"^EL\d\d-\d{3}\s*[-\u2013]\s*", "", clean_ws(clean(m.group(2))))
        filed = re.search(r"Date Filed:\s*([\d/]+)", clean(chunk))
        status = re.search(r"(?:\u2666|\u25c6|&diams;)\s*(.*)", clean(chunk))
        out.append({"docket": docket, "title": title, "utility": clean_ws(clean(bold.group(1))) if bold else "",
                    "filed": iso_date(filed.group(1)) if filed else "", "status": clean_ws(status.group(1))[:40] if status else "",
                    "url": f"{BASE}Dockets/Electric/{year}/{docket}.aspx"})
    return out


def parse_docket(html, url):
    """Title, dates, status and the filed documents of one docket page."""
    t = re.search(r"<strong>\s*(EL\d\d-\d{3})\s*[-–]\s*(.*?)</strong>", html, re.S)
    head = clean(html[html.find("Date Filed"):html.find("Date Filed") + 400]) if "Date Filed" in html else ""
    docs, seen = [], set()
    for href, label in re.findall(r'<a href="([^"]+\.pdf)"[^>]*>(.*?)</a>', html, re.S | re.I):
        full = urljoin(url, href.replace("&amp;", "&"))
        if "/conf/" in full.lower() or full in seen:
            continue
        seen.add(full)
        docs.append({"label": clean_ws(clean(label)), "url": full})
    return {"docket": t.group(1) if t else "", "title": clean_ws(clean(t.group(2))) if t else "",
            "filed": iso_date(re.search(r"Date Filed:\s*([\d/]+)", head).group(1)) if re.search(r"Date Filed:\s*([\d/]+)", head) else "",
            "intervention": iso_date(re.search(r"Intervention Date:\s*([\d/]+)", head).group(1)) if re.search(r"Intervention Date:\s*([\d/]+)", head) else "",
            "status": status_of(html),
            "documents": docs}


def status_of(html):
    """Pending, Closed: 03/13/25 and so on, the words after the diamond that follows the notice date."""
    i = html.find("Date of Notice of Filing")
    m = re.search(r"(?:&diams;|\u2666|\u25c6|\u2666)\s*(.*?)(?:<|$)", html[i:i + 400] if i >= 0 else "", re.S)
    return clean_ws(clean(m.group(1)))[:40] if m else ""


def doc_priority(d):
    name = f"{d['label']} {d['url'].rsplit('/', 1)[-1]}"
    if SKIP_DOC.search(name):
        return 9
    if re.search(r"^application|^petition|application\.pdf|petition\.pdf", name, re.I):
        return 0
    if re.search(r"order|notice", name, re.I):
        return 1
    return 2 if KEEP_DOC.search(name) else 8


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
                log_download(path, url, "harvest_psc: PUC filed PDF")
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
        path = folder / slug(d["url"].rsplit("/", 1)[-1])
        ok = save_pdf(d["url"], path)
        text = pdf_text(path) if ok else (path.with_suffix(".txt").read_text(encoding="utf-8") if path.with_suffix(".txt").exists() else "")
        if text.strip():
            path.with_suffix(".txt").write_text(text, encoding="utf-8")
            log_download(path.with_suffix(".txt"), d["url"], "harvest_psc: text of the saved PDF")
        out.append({"label": d["label"][:160], "url": d["url"], "state": "read" if text.strip() else "not read (no text layer or not downloaded)",
                    "facts": doc_facts(text) if text.strip() else {}})
    return out


# ------------------------------------------------------- matching, facts ---

PLANT_PATTERNS = {
    "L100000402140": [r"hub city", r"aberdeen (iii|3)\b", r"aberdeen.{0,40}(gas|generat|plant)", r"siebrecht"],
    "L100000402135": [r"angus anson"],
    "L100000402392": [r"astoria"],
    "L100000409280": [r"glanzer", r"huron.{0,30}(generat|plant|station)"],
    "L100000401738": [r"deer creek"],
    "L100000401739": [r"groton"],
    "L100001047892": [r"\blange\b"],
    "L100001025778": [r"toronto (power|plant)", r"toronto.{0,40}(generat|plant)", r"\bmres\b.{0,60}toronto",
                      r"western minnesota municipal power agency.{0,120}energy conversion facility"],
    "L100000408874": [r"spirit mound"],
    "L100000409228": [r"western minnesota municipal power agency.{0,40}watertown", r"watertown (power|generat)"],
}
OWNER_PATTERNS = {"northwestern": r"northwestern"}
PLAN_STYLE = re.compile(r"integrated resource|resource plan|ten[- ]year|10[- ]year|energy facility plan|\bIRP\b", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "South Dakota"]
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
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, south dakota|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, url):
    p = (folder / slug(url.rsplit("/", 1)[-1])).with_suffix(".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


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
        text = saved_text(folder, f["url"])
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
    L = [f"# South Dakota Public Utilities Commission dockets, {stamp}", "",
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


def plan_records(cache, do_read):
    """The newest ten-year plans as pseudo-dockets."""
    out = []
    for util, (stem, year) in TEN_YEAR_PLANS.items():
        url = f"{PLAN_BASE}{stem}.pdf"
        rec = {"docket": f"TEN-YEAR-PLAN-{slug(util)}-{year}", "title": f"{util} Ten-Year Plan, {year}", "utility": util, "filed": f"{year}-07-01",
               "status": "filed", "url": url, "seed": "newest ten-year plan on the commission's 10-year plan page", "filings": []}
        if do_read:
            rec["filings"] = read_documents(cache / slug(rec["docket"]), [{"label": f"{util} ten-year plan {year}", "url": url}])
        out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="keep dockets filed on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filed documents read per docket")
    ap.add_argument("--dockets", help="comma-separated docket numbers to read as well")
    ap.add_argument("--no-docs", action="store_true", help="dockets only, no PDF downloads")
    ap.add_argument("--no-plans", action="store_true", help="skip the ten-year plans")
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

    first_year = max(int(args.since[:4]), MIN_YEAR)
    index = {}
    for year in range(first_year, time.localtime().tm_year + 1):
        r = request(f"Dockets/Electric/{year}/default.aspx")
        rows = parse_year_index(r.text, year) if r else []
        log(f"{year}: {len(rows)} dockets listed")
        for row in rows:
            if row["filed"] >= args.since:
                index[row["docket"]] = row
    want = {k: v for k, v in index.items() if is_key(v)}
    extra = list(SEEDS) + ([x.strip().upper() for x in args.dockets.split(",")] if args.dockets else [])
    for d in extra:
        if d not in want:
            want[d] = index.get(d, {"docket": d, "title": "", "utility": "", "filed": "", "status": "",
                                   "url": f"{BASE}Dockets/Electric/20{d[2:4]}/{d}.aspx"})
    log(f"{len(index)} dockets since {args.since}, {len(want)} kept")

    records = []
    for d, row in sorted(want.items()):
        r = request(row["url"])
        if not r:
            records.append({**row, "seed": SEEDS.get(d, ""), "filings": [], "error": "docket page not read after three tries"})
            continue
        info = parse_docket(r.text, row["url"])
        rec = {"docket": d, "title": info["title"] or row["title"], "utility": row.get("utility", ""), "filed": info["filed"] or row["filed"],
               "status": info["status"] or row.get("status", ""), "intervention": info["intervention"], "url": row["url"],
               "seed": SEEDS.get(d, ""), "document_count": len(info["documents"]), "filings": []}
        if not args.no_docs and is_key(rec):
            rec["filings"] = read_documents(cache / slug(d), pick_docs(info["documents"], args.docs))
        records.append(rec)
        log(f"{d}: {rec['title'][:90]}")
    if not args.no_plans:
        records += plan_records(cache, not args.no_docs)
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
    log("done")


if __name__ == "__main__":
    main()
