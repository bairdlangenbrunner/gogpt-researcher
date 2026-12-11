"""
Harvest Public Utilities Commission of Nevada (PUCN) dockets before a research sweep (scope us-nv).

The commission's Document Search site, https://puc-onbase.nv.gov/, is a Hyland OnBase Public Access app. It
answers without a login and its page calls a JSON service under /api that a script can call too. What was found
on 2026-12-09:

  1. Dockets by filing date. POST /api/CustomQuery/KeywordSearch with {"QueryID": "125", "FromDate": ..,
     "ToDate": .., "QueryLimit": 5000} (query 125 is "PUC - Public Search - Dockets") returns one row per filed
     document. Each row's Name is "DOCKETS - <docket> - <document type> - <filed> - <case code> - <industry
     code> - <company code>" and its columns are docket, document type, filing date and a note (the filer, or a
     volume label). Industry UEL and UEG are electric. A fortnight comes back in one call (about 8 seconds, never
     truncated at 5000). A docket number alone also works: Keywords [{"ID": 369, "Value": "24-05041"}].
     Only dockets filed after October 2023 are in this site. Older ones are on the legacy list
     (pucweb1.state.nv.us/puc2/Dktinfo.aspx?Util=All), which the --seeds below do not need.
  2. Documents. GET /api/Document/<row ID, url-encoded>/ returns the filed PDF (a transmittal letter, the
     application, testimony, an order). The row ID is stable, so that address is the citable address. Many PDFs
     are scans; the harvester reads the text layer and falls back to OCR on the first pages only.
  3. There is no docket title in the data. The harvester reads the first pages of a docket's first original
     filing and takes the "RE:" or "Application of" sentence as the title.

Steps:
  1. List every document filed since --since (default 2024-01-01) in fortnight windows and group them by docket.
  2. Keep the electric dockets (industry UEL or UEG) whose case code is a generation, resource plan, siting or
     large-load code (GEN_CODES) or that a seed names, and read each one's title from its first original filing.
  3. For the dockets that look like generation (GEN_STYLE in the title, a seed, or a plant name in the text),
     download up to --docs filings (original filings and orders), extract the text and keep the lines that give
     size, maker, county and year.
  4. Match every docket to the scope's GEM plants (by name and by owner), and write
     batches/us-nv/harvest/psc_dockets.json (the shared list shape build_state_brief.py reads: dockets with facts
     and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-nv/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the
saved filing texts under scopes/us-nv/work/psc/, with no network.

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
import urllib.parse
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, docket_cache, log_download, merge_facts,  # noqa: E402
                         report_failure, sentences)

SCOPE = "us-nv"
BASE = "https://puc-onbase.nv.gov/api"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
DOCKET_QUERY = "125"       # "PUC - Public Search - Dockets"
KW_DOCKET = 369            # keyword "PUC Docket Number"

# Dockets known on 2026-12-09, read whether or not a window lists them.
SEEDS = {
    "24-05041": "NV Energy 2024 joint integrated resource plan (filed 2024-05-31, decided 2024-12-20: two gas peakers at North Valmy)",
    "23-08015": "NV Energy fifth amendment to the 2021 integrated resource plan (March 2024: North Valmy coal units converted to gas)",
    "26-06016": "Nexus Fulcrum (Switch) utility environmental protection act permit for a 510 MW gas plant at the Tahoe Reno Industrial Center (filed 2026-06-17)",
    "26-05007": "Nevada Power Company filing of 2026-05-07 with Fleet Data Centers comments (large-load and new generation; read the filing)",
    "25-09008": "Reno Power NR 1 permit application (filed 2025-09-15; a power project, read the filing)",
    "25-10025": "NV Energy filing of 2025-10-22, an amendment to the 2025-2027 energy supply plan for the Extended Day-Ahead Market (read it)",
    "25-10028": "NV Energy filing of 2025-10-28 (an amendment filing in the plan family; read it)",
    "26-04007": "utility environmental protection act permit, company code SVR (probably Fleet Data Centers South Valley; approved 2026-09-17 by news reports)",
    "26-04026": "utility environmental protection act permit, company code SVR (probably Fleet South Valley; read the filing)",
    "26-04027": "utility environmental protection act permit, company code PRR (probably Fleet Peru Ridge; read the filing)",
    "26-03027": "Nevada Power and Sierra Pacific filing of 2026-03-20 (permit application, read the filing)",
}
# Case codes (the third to last part of a document name) of generation, resource plan, siting and large-load dockets on
# the electric side. Read from the electric dockets filed since 2024-01-01 on 2026-12-09: AAP is a plan amendment (23-08015,
# 25-10025), RPF a resource plan filing (24-05041, 26-05007), EPA a utility environmental protection act permit (26-06016,
# Nexus Fulcrum), PAO a permit application by a project company (25-09008 Reno Power NR 1), AAR, AES and AAE acquisitions and
# energy supply plan changes, AGN a general docket that holds large-load comments. AIR (rate cases), MPR (trailer park
# master meters), ALE (power marketers), EPF, INF, QTR, CIR, ARF, ATN, ATA and DEF (fuel and tariff routine) are not read.
GEN_CODES = {"AAP", "RPF", "EPA", "PAO", "AAR", "AES", "AAE", "AIS", "ESP", "APE", "EPS", "PRU", "MIC", "NDC", "NDM", "NDP", "DRP",
             "ADM", "AEC", "APR", "AGN"}
ELECTRIC = {"UEL", "UEG"}
GEN_STYLE = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaker|peaking|resource plan|integrated resource|"
                       r"permit to construct|utility environmental protection|data cent|natural gas|gas[- ]fired|self[- ]generation|"
                       r"behind[- ]the[- ]meter|large load|megawatt|\bMW\b|retire|repower|conversion|acquisition of", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission|convert", re.I)
KEEP_DOC = re.compile(r"ORIGINAL FILING|ORDER|EXHIBIT|TESTIMONY|APPLICATION|PLAN", re.I)
MATCH_BLOB_MIN = 6
NAME_RX = re.compile(r"(?:PUC )?Dockets - (\d\d-\d{5}) - (.+?) - (\d{1,2}/\d{1,2}/\d{4}) - (\w+) - (\w+) - (\w+)\s*$", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-100:] or "x"


def us_date(s):
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""


# --------------------------------------------------------------- network ---

def api(path, body, tries=3):
    last = ""
    for i in range(tries):
        try:
            r = requests.post(BASE + path, json=body, headers=UA, timeout=300)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(4 * (i + 1))
    report_failure(BASE + path, "000", f"POST failed three times: {last}")
    return None


def doc_url(token):
    return f"{BASE}/Document/{urllib.parse.quote(token, safe='')}/"


# --------------------------------------------------------------- parsers ---

def parse_rows(payload):
    """Rows of a docket search reply: docket, document type, filed (ISO), note, case code, industry, company, token."""
    out = []
    for x in (payload or {}).get("Data") or []:
        m = NAME_RX.search(x.get("Name", ""))
        if not m:
            continue
        cols = [c.get("Value", "") for c in x.get("DisplayColumnValues") or []]
        out.append({"docket": m.group(1), "doctype": m.group(2).strip(), "filed": us_date(m.group(3)), "code": m.group(4).upper(),
                    "industry": m.group(5).upper(), "company": m.group(6).upper(),
                    "note": cols[3] if len(cols) > 3 else "", "token": x.get("ID", "")})
    return out


def group_dockets(rows):
    """{docket: summary} with first and last filed, codes and the documents worth reading (token, type, date, note)."""
    out = {}
    for r in rows:
        d = out.setdefault(r["docket"], {"docket": r["docket"], "code": r["code"], "industry": r["industry"], "company": r["company"],
                                         "first_filed": r["filed"], "last_filed": r["filed"], "documents": 0, "filings": []})
        d["first_filed"] = min(d["first_filed"], r["filed"])
        d["last_filed"] = max(d["last_filed"], r["filed"])
        d["documents"] += 1
        if KEEP_DOC.search(r["doctype"]) and not re.search(r"COMMENT|SERVICE LIST|MOTION|INTERVENTION", r["doctype"], re.I):
            d["filings"].append({"token": r["token"], "doctype": r["doctype"], "filed": r["filed"], "note": r["note"], "url": doc_url(r["token"])})
    for d in out.values():
        d["filings"].sort(key=lambda f: (0 if "ORIGINAL" in f["doctype"] else 1 if "ORDER" in f["doctype"] else 2, f["filed"]))
    return out


def title_of(text):
    """The docket title from the first pages of a filing: the sentence after 'RE:' (with or without 'Docket No.') or 'Application of',
    cut before the salutation."""
    t = re.sub(r"\s+", " ", text or "")
    t = re.split(r"\bDear\b|\bTo the Honorable\b", t)[0]
    m = re.search(r"\bRE:\s*(?:In the Matter of\s*)?(?:(?:Docket|Dkt\.?)\s*(?:No\.?|Nos\.?)?\s*\d\d-\d{5}[^A-Za-z]{0,6})?(.{20,420})$", t, re.I)
    if m:
        return m.group(1).strip(" -:.,")[:420]
    m = re.search(r"((?:Joint )?Application of .{20,420}?(?:\.|$))", t)
    return m.group(1).strip()[:420] if m else ""


# ----------------------------------------------------------------- reads ---

def list_since(since, until, step=14):
    rows, failed = [], []
    d0 = dt.date.fromisoformat(since)
    while d0 <= until:
        d1 = min(d0 + dt.timedelta(days=step - 1), until)
        r = api("/CustomQuery/KeywordSearch", {"QueryID": DOCKET_QUERY, "FromDate": d0.isoformat(), "ToDate": d1.isoformat(), "QueryLimit": 5000})
        if r is None:
            failed.append(f"{d0}..{d1}")
        else:
            rows += parse_rows(r)
            if r.get("Truncated"):
                failed.append(f"{d0}..{d1} truncated at 5000 rows; rerun with a smaller --step")
        d0 = d1 + dt.timedelta(days=1)
    return rows, failed


def docket_rows(docket):
    r = api("/CustomQuery/KeywordSearch", {"QueryID": DOCKET_QUERY, "Keywords": [{"ID": KW_DOCKET, "Value": docket}], "QueryLimit": 5000})
    return parse_rows(r)


def pdf_text_pages(path, first=None):
    """Text layer of a PDF (first N pages when given); '' when there is none."""
    cmd = ["pdftotext", "-layout"] + (["-l", str(first)] if first else []) + [str(path), "-"]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def ocr_pages(path, pages=3):
    """OCR of the first pages of a scanned PDF (pdftoppm then tesseract). Only the first pages, never the whole filing."""
    out = []
    tmp = Path(path).with_suffix(".ocr")
    tmp.mkdir(exist_ok=True)
    try:
        subprocess.run(["pdftoppm", "-r", "130", "-f", "1", "-l", str(pages), "-png", str(path), str(tmp / "p")], capture_output=True, timeout=300)
        for png in sorted(tmp.glob("p*.png")):
            r = subprocess.run(["tesseract", str(png), "-", "-l", "eng"], capture_output=True, text=True, timeout=300)
            out.append(r.stdout)
            png.unlink()
    except (subprocess.SubprocessError, OSError):
        pass
    try:
        tmp.rmdir()
    except OSError:
        pass
    return "\n".join(out)


def save_filing(f, folder, max_mb=80):
    """Download one filed PDF into the cache (reused on a later run) and write its text. Returns (text, state)."""
    name = slug(f["token"][:40] + "_" + f["doctype"])
    path = folder / (name + ".pdf")
    txt = path.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8", errors="replace"), "read"
    if not path.exists():
        ok = False
        for i in range(3):
            try:
                r = requests.get(doc_url(f["token"]), headers=UA, timeout=300, stream=True)
                if r.status_code == 200:
                    body = r.content
                    if body[:4] == b"%PDF" and len(body) < max_mb * 1_000_000:
                        path.write_bytes(body)
                        log_download(path, doc_url(f["token"]), "harvest_psc: PUCN filed PDF")
                        ok = True
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            report_failure(doc_url(f["token"]), "000", "document GET failed three times or the file is over the size cap")
            return "", "not read (download failed or over the size cap)"
    text = pdf_text_pages(path, 60)
    state = "read"
    if len(text.strip()) < 200:
        text = ocr_pages(path, 4)
        state = "read by OCR (first four pages only)" if text.strip() else "saved, no text"
    txt.write_text(text, encoding="utf-8")
    log_download(txt, doc_url(f["token"]), "harvest_psc: text of the saved PDF")
    return text, state


def filing_facts(text):
    sents = sentences(text)
    keep = [s for s in sents if (DOCKET_SIZE.search(s) or DOCKET_MAKER.search(s)) and 25 < len(s) < 400]
    years = [s for s in sents if YEAR.search(s) and re.search(r"in[- ]service|commercial operation|retire|complet|online", s, re.I) and 25 < len(s) < 400]
    county = [s for s in sents if re.search(r"county|located|miles", s, re.I) and 25 < len(s) < 300]
    return {"size_and_maker": keep[:10], "dates": years[:6], "location": county[:5]}


def read_docket(rec, cache, docs_limit):
    """Download and read the filings that matter in one docket; the first filing also gives the title."""
    folder = cache / slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    todo = rec["filings"][:docs_limit]
    for f in todo:
        text, state = save_filing(f, folder)
        out.append({"doctype": f["doctype"], "filed": f["filed"], "note": f["note"], "url": f.get("url") or doc_url(f["token"]), "state": state,
                    "text_file": f"{slug(f['token'][:40] + '_' + f['doctype'])}.txt", "facts": filing_facts(text) if text.strip() else {}})
    return out


# ------------------------------------------------------- matching, facts ---

# Words of a docket title, filer or filing text that tie a docket to a GEM plant, by GEM location ID.
PLANT_PATTERNS = {
    "L100000402050": [r"\bapex generating", r"apex (power|station|plant)"],
    "L100000402116": [r"chuck lenzie", r"lenzie"],
    "L100000402117": [r"clark (nve |generating |power )?(station|plant)", r"clark generating"],
    "L100000402266": [r"desert star"],
    "L100000402274": [r"fort churchill (generating|power|peaker|station|plant|units?)"],
    "L100000402118": [r"harry allen"],
    "L100000402119": [r"higgins"],
    "L100000402120": [r"las vegas generating"],
    "L100001080993": [r"monarch data center", r"copia power", r"monarch dc"],
    "L100000401666": [r"nevada cogeneration associates (no\. ?)?1|nca ?1"],
    "L100000401665": [r"nevada cogeneration associates (no\. ?)?2|nca ?2"],
    "L100001084862": [r"nexus fulcrum", r"sierra biofuels", r"switch.{0,40}510"],
    "L100000104045": [r"north valmy|valmy (generating|power|station|plant|peaker)"],
    "L100001090338": [r"peru ridge", r"fleet data centers"],
    "L100001090335": [r"south valley (power|technology|plant|station)", r"fleet data centers"],
    "L100000401664": [r"saguaro (power|generating)"],
    "L100000401584": [r"silverhawk"],
    "L100001083817": [r"stella power"],
    "L100000402121": [r"sun peak"],
    "L100000104048": [r"\bTS power", r"nevada gold energy", r"dunphy"],
    "L100000402275": [r"tracy (generating|power|station|plant)|tracy clark mountain"],
    "L100000408877": [r"western 102", r"nevada gold mines.{0,60}(power|cogeneration)"],
}
GEN_ONLY = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaker|data cent|self[- ]generation|resource plan|integrated resource", re.I)


def load_plants(csv_path=None):
    import csv
    plants, seen = [], set()
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != "Nevada" or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "owners": (r.get("Owner(s)") or "").lower(),
                           "county": r.get("Local area (taluk, county)") or ""})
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
    """Contract facts of one filing: megawatts, in_service and retirement lines (plus maker and location)."""
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, nevada|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, filing):
    t = folder / filing.get("text_file", "")
    return t.read_text(encoding="utf-8", errors="replace") if filing.get("text_file") and t.exists() else ""


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A docket in the shared shape: docket, utility, filed, title, url plus facts from the saved filing texts."""
    d = dict(rec)
    d.setdefault("utility", d.get("company", ""))
    d["filed"] = d.get("filed") or d.get("first_filed", "")
    d["url"] = d.get("url") or next((f["url"] for f in d.get("filings") or [] if f.get("url")), "")
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f)
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = f.get("state", "read")
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    if not d.get("title") and blob:
        d["title"] = title_of(blob[0][:6000])
    return d


def is_key(d):
    """A generation docket: its title or case code says so, or a seed names it. Wires-only dockets are not."""
    t = d.get("title") or ""
    if d["docket"] in SEEDS:
        return True
    if WIRES.search(t) and not GEN_ONLY.search(t):
        return False
    return bool(GEN_STYLE.search(t)) or d.get("code") in {"AAP", "RPF", "EPA", "PAO"}


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", ""), " ".join(f.get("note", "") for f in d.get("filings") or [])]).lower()
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the docket title or a filer name"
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
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants)
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, dockets, plants, stamp, harvested=None, failed=()):
    """psc_dockets.json (shared list shape) and psc_dockets.md."""
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d)
    unmatched = [d["docket"] for d in dockets if d.get("key") and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "failed_windows": list(failed), "dockets": slim, "by_plant": by_plant,
                                                    "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Public Utilities Commission of Nevada dockets, {stamp}", "",
         f"Electric dockets with a generation, plan, siting or large-load code filed since {since}, plus seeds: {len(dockets)}. "
         "Document addresses below (puc-onbase.nv.gov/api/Document/...) are citable as they stand.", "",
         "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation dockets that match no GEM plant", ""]
    L += [f"- {k}: {(by_id[k].get('title') or 'title not read')[:260]} ({by_id[k].get('url', '')})" for k in unmatched] or ["None."]
    L += ["", "## Windows that failed", ""] + ([f"- {w}" for w in failed] or ["None."]) + ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r.get('title') or 'not read'}", f"- Case code {r.get('code')}, industry {r.get('industry')}, company {r.get('company')}; "
              f"{r.get('documents', 0)} documents, first filed {r.get('first_filed')}, last filed {r.get('last_filed')}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r["matched"]]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in r.get("filings", []):
            if f.get("url"):
                L.append(f"- Filing {f['doctype']} on {f['filed']} ({f.get('state', 'listed')}): {f['url']} {f.get('note', '')[:80]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def build_candidates(groups, seeds):
    """Electric dockets with a generation-side case code, plus the seeds, as records to read."""
    out = {}
    for k, g in groups.items():
        if (g["industry"] in ELECTRIC and g["code"] in GEN_CODES) or k in seeds:
            out[k] = g
    for k in seeds:
        out.setdefault(k, {"docket": k, "code": "", "industry": "", "company": "", "first_filed": "", "last_filed": "", "documents": 0, "filings": []})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="list documents filed on or after this date")
    ap.add_argument("--until", default=dt.date.today().isoformat())
    ap.add_argument("--step", type=int, default=14, help="days per listing window")
    ap.add_argument("--docs", type=int, default=5, help="filings read per generation docket")
    ap.add_argument("--max-titles", type=int, default=120, help="dockets whose first filing is read for a title")
    ap.add_argument("--title-since", default="2025-01-01", help="dockets last filed before this date are listed but not read (seeds always are)")
    ap.add_argument("--dockets", help="comma-separated docket numbers to read as well")
    ap.add_argument("--no-docs", action="store_true", help="dockets and document lists only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"),
                                            saved.get("harvested"), saved.get("failed_windows") or [])
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    rows, failed = list_since(args.since, dt.date.fromisoformat(args.until), args.step)
    groups = group_dockets(rows)
    log(f"{len(rows)} documents in {len(groups)} dockets; {len(failed)} failed windows")
    seeds = dict(SEEDS)
    for d in [x.strip() for x in (args.dockets or "").split(",") if x.strip()]:
        seeds.setdefault(d, "named on the command line")
    cands = build_candidates(groups, seeds)
    for k in list(seeds):
        if k in cands and not cands[k]["filings"]:
            g = group_dockets(docket_rows(k)).get(k)
            if g:
                cands[k] = g
    out = []
    for n, (k, g) in enumerate(sorted(cands.items())):
        rec = {**g, "seed": seeds.get(k, "")}
        recent = (g.get("last_filed") or "9999") >= args.title_since
        if not args.no_docs and ((n < args.max_titles and recent) or k in seeds):
            rec["filings"] = read_docket(rec, cache, args.docs)
            first = next((f for f in rec["filings"] if f["state"].startswith("read")), None)
            if first:
                rec["title"] = title_of(saved_text(cache / slug(k), first)[:6000])
        out.append(docket_record(rec, cache))
        log(f"{k}: {(out[-1].get('title') or 'title not read')[:90]}")
    by_plant, unmatched = write_outputs(hv, args.since, out, plants, time.strftime("%Y-%m-%d"), failed=failed)
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


if __name__ == "__main__":
    main()
