"""
Harvest Arkansas Public Service Commission (APSC) dockets before a research sweep (scope us-ar).

The commission's Online Services site, https://apps.apsc.arkansas.gov/olsv2/, answers without a login
and needs no script engine, only a browser User-Agent. What was found on 2026-12-08:

  1. Action search. POST ActionSearch.asp with Description=<words> (CaseNumber may be left empty)
     returns every docketed action whose description holds the words, across all years: docket,
     document number, file date and the description text. About 5 hits for "Jefferson Power Station",
     about 390 for "resource plan".
  2. Docket page. GET Docket_Search_results.asp?CaseNumber=25-047-U&docnumval=25-047-U returns the
     style (title), the parties and every action with its file date.
  3. Document page. GET Docket_Search_Documents.asp?docket=25-047-U&docnumval=<n> lists the PDF parts
     of one action; each is /olsv2/viewdoc/pdfview.asp?document=25-047-U_<n>_<part>.pdf. Those PDFs
     are the citable addresses.
  4. Daily filings, /olsv2/dailyfilings/daily_log.asp (POST a date range) lists what was filed each
     day; used to catch a brand new docket the action search has not indexed.

Steps:
  1. Run every search term (plants, owners, project words) through the action search, keep the hits
     filed on or after --since (default 2022-01-01), group them by docket.
  2. Read the docket page of every docket that has a hit or is a seed, and keep its style and parties.
  3. For the dockets with a power plant style (certificate, generating, resource plan, IRP,
     acquisition), download the PDFs of the actions that matter (application, testimony, order,
     plan, exhibit) up to --docs per docket, into scopes/us-ar/work/psc/<docket>/, extract text with
     pdftotext and keep the lines that give size, maker, county and year.
  4. Match every docket to the scope's GEM plants (by name, by search word hit and, for resource plan dockets,
     by owner to the plan placeholder plants), pull megawatt, in-service and retirement lines out of the saved
     filings, and write batches/us-ar/harvest/psc_dockets.json (the shared list shape build_state_brief.py reads:
     dockets with facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-ar/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the
saved filing texts under scopes/us-ar/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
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

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean, clean_ws, docket_cache, get,  # noqa: E402
                         log_download, merge_facts, pick, report_failure, sentences)

SCOPE = "us-ar"
BASE = "https://apps.apsc.arkansas.gov/olsv2/"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}

# Dockets known on 2026-12-08, read whether or not a search finds them.
SEEDS = {
    "25-047-U": "Entergy Arkansas certificate for the Jefferson Power Station near Redfield (about 754 MW combined cycle)",
    "26-082-U": "Oklahoma Gas and Electric notice to proceed with a gas combined cycle plant in Oklahoma (filed 2026-11-13)",
}
# Search words. Each is a phrase the action description is likely to hold.
TERMS = [
    "Jefferson Power Station", "Ironwood", "Lake Catherine", "Independence Gas", "Independence plant",
    "White Bluff", "natural gas combined cycle", "natural gas-fired", "combustion turbine",
    "Certificate of Environmental Compatibility and Public Need", "integrated resource plan",
    "resource plan", "Next Generation Arkansas", "all-source", "request for proposals", "AVAIO", "data center",
    "Solaris", "Syntex", "Mattison", "Thomas Fitzhugh", "Magnet Cove", "Union Power", "Hot Spring Generating",
    "Pine Bluff Energy", "Flint Creek", "Turk", "Plum Point", "generation acquisition", "Naples",
    "Southwestern Electric Power Company resource", "Arkansas Electric Cooperative Corporation",
    "Jonesboro City Water", "Conway Corporation", "Liberty Utilities Empire", "Oklahoma Gas and Electric generating",
]
POWER_STYLE = re.compile(r"generating|generation|certificate of environmental|power plant|combined cycle|combustion|"
                         r"resource plan|integrated resource|natural gas.*(facility|plant)|acquisition of|data center|"
                         r"coal|conversion|repower|peaking", re.I)
KEEP_ACTION = re.compile(r"application|testimony|exhibit|order|plan|report|petition|notice|motion|stipulation|"
                         r"settlement|request for proposals|rfp|certificate", re.I)
MIN_YEAR_DOCKET = 22


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


# --------------------------------------------------------------- network ---

def request(method, path, tries=3, **kw):
    url = path if path.startswith("http") else BASE + path
    last = ""
    for i in range(tries):
        try:
            r = requests.request(method, url, headers=UA, timeout=120, **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"{method} failed three times: {last}")
    return None


# --------------------------------------------------------------- parsers ---

def parse_action_search(html):
    """Rows of the action search: docket, action number, file date, description."""
    rows = []
    for tr in re.findall(r"<tr class=\"rowcolor\d\">(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td>(.*?)</td>", tr, re.S)
        if len(tds) < 4:
            continue
        docket = clean_ws(clean(tds[0]))
        rows.append({"docket": docket.upper(), "action": clean_ws(clean(tds[1])), "date": us_date(clean_ws(clean(tds[2]))),
                     "description": clean_ws(clean(tds[3]))})
    return rows


def parse_docket(html):
    """Style, parties and actions of one docket page."""
    style = re.search(r"Style:\s*(.*?)\s*Electronic:", clean(html))
    parties = []
    for who, role in re.findall(r"<tr style=\"background-color:silver[^>]*>\s*<td>(.*?)</td>\s*<td>(.*?)</td>", html, re.S):
        parties.append({"party": clean_ws(clean(who)), "role": clean_ws(clean(role))})
    actions = []
    for m in re.finditer(r"DocNumVal=(\d+)\">[^<]*<br />.*?<span style=\"color:black;\">([\d/]+)</span>.*?"
                         r"<div class=\"fivesixth gutterless\">(.*?)</div>", html, re.S | re.I):
        actions.append({"action": m.group(1), "date": us_date(m.group(2)), "description": clean_ws(clean(m.group(3)))})
    return {"style": clean_ws(style.group(1)) if style else "", "parties": parties, "actions": actions,
            "open": "Open: True" in clean(html), "comments": "has public comments" in html}


def parse_documents(html):
    """PDF part addresses of one action."""
    return [BASE + "viewdoc/pdfview.asp?document=" + d for d in re.findall(r"pdfview\.asp\?document=([^\"']+)", html)]


# ----------------------------------------------------------------- reads ---

def action_search(term):
    r = request("POST", "ActionSearch.asp", data={"Description": term, "CaseNumber": ""})
    return parse_action_search(r.text) if r else []


def docket_page(docket):
    r = request("GET", f"Docket_Search_results.asp?CaseNumber={docket}&docnumval={docket}")
    return parse_docket(r.text) if r else None


def action_documents(docket, action):
    r = request("GET", f"Docket_Search_Documents.asp?docket={docket}&docnumval={action}")
    return parse_documents(r.text) if r else []


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def filing_facts(text):
    sents = sentences(text)
    keep = [s for s in sents if (DOCKET_SIZE.search(s) or DOCKET_MAKER.search(s)) and 25 < len(s) < 400]
    years = [s for s in sents if YEAR.search(s) and re.search(r"in[- ]service|commercial operation|retire|complet|online", s, re.I)
             and 25 < len(s) < 400]
    county = [s for s in sents if re.search(r"county|located|miles", s, re.I) and 25 < len(s) < 300]
    return {"size_and_maker": keep[:10], "dates": years[:6], "location": county[:5]}


def save_pdf(url, path):
    """Download one filed PDF into the cache (reused on a later run); True when a PDF is on disk."""
    if path.exists():
        return True
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=240)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_psc: APSC filed PDF")
                return True
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        path.with_suffix(".txt").write_text(page.text, encoding="utf-8")
        log_download(path.with_suffix(".txt"), url, "harvest_psc: filed document read through the fetch ladder")
        return False
    return False


def read_docket(docket, info, cache, docs_limit):
    """Download and read the filings that matter in one docket."""
    folder = cache / slug(docket)
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    todo = [a for a in info["actions"] if KEEP_ACTION.search(a["description"])]
    # first and newest actions carry the application and the latest order
    todo = (todo[:docs_limit // 2] + todo[-(docs_limit - docs_limit // 2):]) if len(todo) > docs_limit else todo
    for a in todo:
        for url in action_documents(docket, a["action"])[:3]:
            name = slug(url.split("document=")[-1])
            path = folder / name
            ok = save_pdf(url, path)
            text = pdf_text(path) if ok else (path.with_suffix(".txt").read_text(encoding="utf-8") if path.with_suffix(".txt").exists() else "")
            if text.strip():
                path.with_suffix(".txt").write_text(text, encoding="utf-8")
                log_download(path.with_suffix(".txt"), url, "harvest_psc: text of the saved PDF")
            out.append({"action": a["action"], "date": a["date"], "description": a["description"][:200], "url": url,
                        "state": "read" if text.strip() else "not read (no text layer or not downloaded)",
                        "facts": filing_facts(text) if text.strip() else {}})
    return out


# ------------------------------------------------------- matching, facts ---

# Words of an action description or docket style that tie a docket to a GEM plant, by GEM location ID.
PLANT_PATTERNS = {
    "L100001048210": [r"jefferson power station", r"jefferson (county )?(combined|generat)"],
    "L100000401910": [r"lake catherine"],
    "L100000103797": [r"white bluff"],
    "L100000401715": [r"carl bailey"],
    "L100000401716": [r"\bfulton\b.{0,30}(generat|plant|station)"],
    "L100000401717": [r"oswald"],
    "L100000401718": [r"magnet cove"],
    "L100000401719": [r"mcclellan"],
    "L100000401720": [r"fitzhugh"],
    "L100000401818": [r"city water (and|&) light.{0,40}(generat|plant|station)"],
    "L100000401909": [r"hot spring generating"],
    "L100000401911": [r"union power"],
    "L100000402292": [r"mattison"],
    "L100000402514": [r"pine bluff energy"],
    "L100000408879": [r"syntex"],
    "L100001084866": [r"solaris"],
}
# Plan placeholder plants (name holds "IRP") belong to a utility; a resource plan docket of that utility matches them.
OWNER_PATTERNS = {"entergy arkansas": r"entergy arkansas", "southwestern electric power": r"southwestern electric power|swepco"}
PLAN_STYLE = re.compile(r"integrated resource|resource plan|\bIRP\b", re.I)
GEN_STYLE = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaking|resource plan|integrated resource|"
                       r"data cent|acquisition of|natural gas|useful lives|self-generation|monitor proposals", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
MATCH_BLOB_MIN = 8   # mentions in the filings read before a docket with no other tie is matched on the text alone


def load_plants(csv_path=None):
    """The scope's GEM plants: id, name, owners, county, plan placeholder flag."""
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Arkansas"]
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
    """Contract facts of one filing: megawatts, in_service and retirement lines (plus maker, location, as WV)."""
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, arkansas|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, url):
    """The saved text of one filed PDF (written by read_docket), or ''."""
    name = slug(url.split("document=")[-1])
    for path in (folder / name, (folder / name).with_suffix(".txt")):
        if path.suffix == ".txt" and path.exists():
            return path.read_text(encoding="utf-8", errors="replace")
    return ""


def from_saved(saved):
    """psc_dockets.json of either shape as the list shape (the first harvest wrote a dict keyed by docket)."""
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def initiating(parties):
    for p in parties or []:
        if p.get("role", "").lower().startswith("initiating") and not re.match(r"commission|apsc", p["party"], re.I):
            return p["party"]
    return next((p["party"] for p in parties or [] if not re.match(r"commission|apsc|attorney general", p["party"], re.I)), "")


def docket_record(rec, cache):
    """A docket in the shared shape: docket, utility, filed, title, url plus facts from the saved filing texts."""
    d = dict(rec)
    if "error" in d:
        return d
    d["title"] = d.get("style") or d.get("title", "")
    d["utility"] = initiating(d.get("parties")) or d.get("utility", "")
    d["filed"] = d.get("filed") or d.get("first_filed", "")
    d["url"] = d.get("address") or d.get("url", "")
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
    """A generation docket: its style is about generation, a resource plan, a retirement or a large load, not a line."""
    t = d.get("title") or ""
    if WIRES.search(t) and not re.search(r"generat|power plant|power station|combined|combustion", t, re.I):
        return False
    return bool(GEN_STYLE.search(t)) or d["docket"] in SEEDS


def match_docket(plant, d, others_by_title=False):
    """How a docket matches a plant, or None."""
    head = " ".join([d.get("title", ""), d.get("seed", ""), " ".join(a.get("description", "") for a in d.get("recent") or [])]).lower()
    if plant["plan"]:
        for key, rx in OWNER_PATTERNS.items():
            if key in plant["owners"] and PLAN_STYLE.search(d.get("title", "")) and re.search(rx, d.get("utility", "") + " " + head, re.I):
                return "resource plan docket of the plant's utility; the plan placeholder plants stand for its planned units"
        return None
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the docket style or a recent action"
    terms = " ".join(d.get("terms") or []).lower()
    if any(re.search(p, terms, re.I) for p in pats):
        return "an action filed in the docket names the plant (found by the plant name search)"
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
    """psc_dockets.json (shared list shape) and psc_dockets.md from docket records that carry facts and matches."""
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
    L = [f"# Arkansas Public Service Commission dockets, {stamp}", "",
         f"Search words: {len(terms)}. Dockets with a hit since {since} or named as a seed: {len(dockets)}. "
         "Docket addresses and filed PDF addresses below are citable as they stand.", "", "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k]['url']})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        d = r["docket"]
        if "error" in r:
            L += [f"### {d}", f"- Docket page not read: {r['error']}", ""]
            continue
        L += [f"### {d}{' (power)' if r.get('power') else ''}", f"- Style: {r['title']}", f"- Address: {r['url']}",
              f"- {r['action_count']} actions, first filed {r['first_filed']}, last filed {r['last_filed']}, "
              f"{'open' if r['open'] else 'closed'}", f"- Found by: {', '.join(r['terms']) or 'seed'}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r["matched"]]
        L += [f"- Party: {p['party']} ({p['role']})" for p in r["parties"][:6]]
        L += [f"- Recent action {a['action']} on {a['date']}: {a['description'][:220]}" for a in r["recent"]]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in r.get("filings", []):
            L.append(f"- Filing {f['action']} on {f['date']} ({f['state']}): {f['url']} {f['description'][:120]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2022-01-01", help="keep actions filed on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filings read per docket")
    ap.add_argument("--terms", help="comma-separated search words instead of the built-in list")
    ap.add_argument("--dockets", help="comma-separated docket numbers to read as well")
    ap.add_argument("--no-docs", action="store_true", help="dockets and actions only, no PDF downloads")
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
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), terms, dockets, plants, time.strftime("%Y-%m-%d"),
                                            saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    hits = {}
    for t in terms:
        rows = action_search(t)
        new = 0
        for r in rows:
            m = re.match(r"(\d\d)-", r["docket"])
            if r["date"] < args.since or not m or int(m.group(1)) < MIN_YEAR_DOCKET and r["docket"] not in SEEDS:
                continue
            h = hits.setdefault(r["docket"], {"terms": set(), "actions": {}})
            h["terms"].add(t)
            if r["action"] not in h["actions"]:
                h["actions"][r["action"]] = r
                new += 1
        log(f"{t}: {len(rows)} rows, {new} kept")
    for d in list(SEEDS) + ([x.strip().upper() for x in args.dockets.split(",")] if args.dockets else []):
        hits.setdefault(d, {"terms": set(), "actions": {}})

    out = {}
    for d, h in sorted(hits.items()):
        info = docket_page(d)
        if not info:
            out[d] = {"error": "docket page not read after three tries", "terms": sorted(h["terms"])}
            continue
        power = bool(POWER_STYLE.search(info["style"])) or d in SEEDS
        rec = {"style": info["style"], "seed": SEEDS.get(d, ""), "open": info["open"], "parties": info["parties"][:8],
               "terms": sorted(h["terms"]), "power": power, "action_count": len(info["actions"]),
               "first_filed": info["actions"][0]["date"] if info["actions"] else "",
               "last_filed": info["actions"][-1]["date"] if info["actions"] else "",
               "recent": info["actions"][-5:],
               "address": f"{BASE}Docket_Search_results.asp?CaseNumber={d}&docnumval={d}"}
        if power and not args.no_docs:
            rec["filings"] = read_docket(d, info, cache, args.docs)
        out[d] = rec
        log(f"{d}: {info['style'][:90]} ({'power' if power else 'other'})")

    dockets = [docket_record({"docket": d, **r}, cache) for d, r in sorted(out.items())]
    by_plant, unmatched = write_outputs(hv, args.since, terms, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


if __name__ == "__main__":
    main()
