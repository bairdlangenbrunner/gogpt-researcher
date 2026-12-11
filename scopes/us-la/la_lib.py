"""
Shared parts of the Louisiana (us-la) harvesters, the same shapes as scopes/us-nj/njde_lib.py and scopes/us-ga/ga_lib.py (copied here so this scope loads on its
own and no other state's file is imported). The portals do not look alike, so the scope keeps its own readers
(harvest_permits.py, harvest_psc.py, harvest_local.py); everything that is the same lives here, and each file puts this folder on sys.path:

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import la_lib as lib

What is here:
  - load_plants(state): the scope's GEM plants from the scoped export.
  - plant_patterns(plants, extra): name patterns that tie a docket, notice or meeting record to a GEM plant.
  - PSC side: doc_facts, docket_record, match_all, write_psc_outputs (psc_dockets.json and .md in the shape
    build_state_brief.load_harvest reads: dockets with docket, utility, filed, title, facts and matched, plus
    by_plant and unmatched_generation).
  - Local side: parse_links, findings, make_record, write_local_outputs (local_records.json and .md in the shape
    load_harvest reads: bodies, records and by_plant).
  - Facilities side: write_facilities (facilities.json with matched and unmatched lists of dicts carrying name,
    codes, city, county, permits and docs, the shape data_center_fleets.facilities_from_harvest reads).

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urljoin

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean, clean_ws, merge_facts, sentences)  # noqa: E402

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# ----------------------------------------------------------------- plants ---

GENERIC = re.compile(r"\b(power|generating|generation|generat|station|plant|energy|center|centre|cogeneration|cogen|facility|"
                     r"holdings|company|partnership|project|the|of|la|louisiana|llc|lp|corporation|corp|inc|steam|electric)\b", re.I)


def load_plants(state, csv_path=None):
    """The scope's GEM plants: id, name, owners, city, county."""
    plants, seen = [], set()
    with open(csv_path or CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != state or r["GEM location ID"] in seen:
                continue
            seen.add(r["GEM location ID"])
            plants.append({"id": r["GEM location ID"], "name": r["Plant name"], "owners": (r.get("Owner(s)") or "").lower(),
                           "city": r.get("City") or "", "county": r.get("Local area (taluk, county)") or "",
                           "status": r.get("Status") or ""})
    return plants


def auto_patterns(name):
    """Core words of a plant name as one regex (kearny, sewaren, red oak), or [] when nothing distinctive is left."""
    core = clean_ws(GENERIC.sub(" ", name))
    core = re.sub(r"[()]", "", core).strip()
    return [r"\b" + re.escape(core.lower()).replace(r"\ ", r"[ -]") + r"\b"] if len(core) >= 4 else []


def plant_patterns(plants, extra=None):
    """{plant_id: [regex]}: the auto pattern from the plant name plus hand-checked extras (a list per plant id)."""
    pats = {p["id"]: auto_patterns(p["name"]) for p in plants}
    for pid, more in (extra or {}).items():
        pats[pid] = list(more)  # a hand list replaces the auto pattern, since it is hand-checked
    return pats


# ------------------------------------------------------------- PSC filings ---

INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
GEN_STYLE = re.compile(r"generat|power plant|power station|combined[- ]cycle|combustion|peaking|peaker|resource plan|integrated resource|"
                       r"resource adequacy|certification|data cent|large load|acquisition of|natural gas|fuel cell|self-generation|energy facility|"
                       r"capacity|retire|repower|deactivat", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution", re.I)
MATCH_BLOB_MIN = 8


def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def pick_lines(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    """Contract facts of one filing: megawatts, equipment, in_service and retirement lines, location."""
    yr = r".*\b20[2-5]\d\b|\b20[2-5]\d\b.*"
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6),
        "retirement": pick_lines(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|parish, louisiana|, la\b|parish|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(cache, docket, f):
    p = cache / slug(docket) / (f.get("file") or "")
    if f.get("file") and p.exists():
        return p.read_text(encoding="utf-8", errors="replace")
    return ""


def docket_record(rec, cache):
    """A docket in the shared shape with facts rebuilt from the saved filing texts (offline safe)."""
    d = dict(rec)
    if "error" in d:
        return d
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(cache, d["docket"], f)
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = "read"
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    return d


def is_key(d, seeds=()):
    t = (d.get("title") or "") + " " + " ".join(f.get("description", "") for f in (d.get("filings") or [])[:6])
    if WIRES.search(d.get("title") or "") and not re.search(r"generat|power plant|power station|combined|combustion", d.get("title") or "", re.I):
        return False
    return bool(GEN_STYLE.search(t)) or d["docket"] in seeds or bool(d.get("seed"))


def match_docket(plant, pats, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", ""), d.get("utility", ""),
                     " ".join(f.get("description", "") for f in (d.get("filings") or []))]).lower()
    ps = pats.get(plant["id"], [])
    if not ps:
        return None
    # a bare city or township name is only a tie when the docket also talks about generation
    powered = bool(GEN_STYLE.search(head)) or bool(re.search(r"generat|plant|station|power", head))
    if powered and any(re.search(p, head, re.I) for p in ps):
        return "name in the docket title or a filing title"
    terms = " ".join(d.get("terms") or []).lower()
    if any(re.search(p, terms, re.I) for p in ps) and not others_by_title and d.get("terms_hold_plant_name"):
        return "an action filed in the docket names the plant (found by the plant name search)"
    if others_by_title:
        return None
    blob = d.get("text_blob", "")
    n = len({m.start() for p in ps for m in re.finditer(p, blob, re.I)})
    return f"named {n} times in the filings read, check the docket is about this plant" if n >= MATCH_BLOB_MIN else None


def match_all(plants, pats, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        if "error" in d:
            continue
        titled = any(match_docket(p, pats, {**d, "text_blob": ""}) for p in plants)
        for p in plants:
            how = match_docket(p, pats, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_psc_outputs(hv, label, since, terms, dockets, plants, pats, stamp, seeds=(), harvested=None, base_note=""):
    """psc_dockets.json (shared list shape) and psc_dockets.md from docket records that carry facts."""
    by_plant, matched = match_all(plants, pats, dockets)
    for d in dockets:
        d["key"] = is_key(d, seeds) if "error" not in d else False
    unmatched = [d["docket"] for d in dockets if d.get("key") and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "terms": list(terms), "dockets": slim, "by_plant": by_plant,
                                                    "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# {label} dockets, {stamp}", "",
         f"Search words: {len(terms)}. Dockets with a hit since {since} or named as a seed: {len(dockets)}. "
         "Docket addresses and filed document addresses below are citable as they stand. " + base_note, "",
         "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k].get('title', '')[:260]} ({by_id[k].get('url', '')})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        d = r["docket"]
        if "error" in r:
            L += [f"### {d}", f"- Docket page not read: {r['error']}", ""]
            continue
        L += [f"### {d}", f"- Title: {r.get('title', '')}", f"- Address: {r.get('url', '')}",
              f"- Utility or filer: {r.get('utility') or 'not shown'}; filed {r.get('filed') or 'date not shown'}; "
              f"status {r.get('status') or 'not shown'}", f"- Found by: {', '.join(r.get('terms') or []) or 'seed'}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r["matched"]]
        for k, lab in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {lab}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        for f in (r.get("filings") or [])[:25]:
            L.append(f"- Filing {f.get('date', '')} ({f.get('state', '')}): {f.get('url', '')} {f.get('description', '')[:120]}")
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


# ------------------------------------------------------------ local records ---

POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating station|generation facility|natural gas|combined cycle|"
                         r"turbine|substation|megawatt|\bMW\b|Entergy|Cleco|SWEPCO|Venture Global|LNG|liquefaction|ITEP|hyperscale|crypto|bitcoin|"
                         r"blockchain|backup generator|on-?site generation|energy center|large load|fuel cell|Bloom Energy|peaker", re.I)
FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf|View\.ashx|/document/|DocumentCenter|ViewFile", re.I)


def parse_links(html, base, min_year=2024):
    """File links on an index page that look like a meeting record dated min_year or later."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', html, re.S | re.I):
        text = clean_ws(clean(label))
        url = urljoin(base, href.replace("&amp;", "&"))
        blob = text + " " + url
        if not url.startswith("http") or not FILE_LINK.search(blob) or url in seen:
            continue
        years = [int(y) for y in re.findall(r"(20[12]\d)", blob)]
        if years and max(years) < min_year:
            continue
        if not re.search(r"\.pdf|ViewFile|DocumentCenter|Download|View\.ashx\?M=[AM]|agenda|minutes|packet", url, re.I):
            continue
        seen.add(url)
        out.append({"label": text[:140], "url": url})
    return out


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "ordinance", "resolution", "staff report"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, lead_terms, county_plants=()):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx) and re.search(r"generat|plant|station|power|energy|turbine|MW|data cent", s, re.I):
                named.add(pid)
                hit = True
        for m in lead_terms.finditer(s):
            leads.add(m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant|blockchain|crypto|fuel cell", s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [],
            "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats, lead_terms):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats, lead_terms))
    return r


def cached_text(cache, url):
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats, lead_terms):
    """The saved local_records.json bodies and records, with each record's findings rescanned from the saved text."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    for r in records:
        text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
        r.update(findings(text, pats, lead_terms))
    return bodies, [r for r in records if r["sentences"]]


def write_local_outputs(hv, label, bodies, records, plants, since, failed, not_scripted, stamp):
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records,
            "by_plant": by_plant, "not_read": failed, "not_scripted": not_scripted,
            "not_posted": [{"name": k, "why": v} for k, v in not_scripted.items()]}
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "local_records.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        L += [f"  - \"{x[:300]}\"" for x in r["sentences"][:5]]
        return L

    L = [f"# {label} local records, {stamp}", "",
         f"Records filed since {since}. Every file address below is citable as it stands. A record is a lead: open it and cite it there.",
         "", "## Bodies read", ""]
    L += [f"- {b['name']}: {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for pid, idx in by_plant.items():
        if idx:
            L += [f"### {names.get(pid, pid)} ({pid})", ""]
            for i in idx:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions", ""]
    for r in records:
        if not r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Not read by a script", ""] + [f"- {x}" for x in failed] + [f"- {k}: {v}" for k, v in not_scripted.items()]
    (hv / "local_records.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant


# --------------------------------------------------------------- facilities ---

def write_facilities(hv, matched, unmatched, source_note, extra=None):
    """batches/<tag>/harvest/facilities.json: matched and unmatched lists of facility dicts."""
    hv.mkdir(parents=True, exist_ok=True)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "source": source_note, "matched": matched, "unmatched": unmatched}
    data.update(extra or {})
    (hv / "facilities.json").write_text(json.dumps(data, indent=1), encoding="utf-8")


# ------------------------------------------------- local record readers ---

SUB_INDEX = re.compile(r"agenda|minutes|packet|archive|meetingdetail|DocumentCenter/(Index|View)|AgendaCenter|meeting", re.I)


def sub_index_links(html, base, limit=6):
    """Links on an index page that lead to another list of meeting records (not a file itself)."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', html, re.S | re.I):
        text = clean_ws(clean(label))
        url = urljoin(base, href.replace("&amp;", "&"))
        if not url.startswith("http") or url in seen or re.search(r"\.(pdf|docx?)($|\?)|ViewFile|DocumentCenter/View|/Download|View\.ashx", url, re.I):
            continue
        if SUB_INDEX.search(text + " " + url) and url.split("/")[2] == base.split("/")[2]:
            seen.add(url)
            out.append(url)
        if len(out) >= limit:
            break
    return out


def docx_text(data):
    """Plain text of a .docx file's bytes (paragraphs on their own lines)."""
    import io
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
    except (zipfile.BadZipFile, KeyError):
        return ""
    return clean(re.sub(r"</w:p>", ". ", xml))


def link_date(label, url):
    """A meeting date (yyyy-mm-dd) read from a link's text or address, or '' (12112026, 2026-12-11, 12/11/2026, Dec 11 2026)."""
    blob = f"{label} {url}"
    m = re.search(r"(20[12]\d)[-_/.](\d{1,2})[-_/.](\d{1,2})", blob)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    m = re.search(r"(?<!\d)(\d{1,2})[-_/.](\d{1,2})[-_/.](20[12]\d)(?!\d)", blob) or re.search(r"_(\d{2})(\d{2})(20[12]\d)", blob)
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"(?<!\d)(\d\d)\.(\d\d)\.(2\d)(?!\d)", blob)  # 09.23.26
    if m:
        return f"20{m.group(3)}-{m.group(1)}-{m.group(2)}"
    months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    m = re.search(r"(?i)(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[-_ .]+(\d{1,2})[-_ ,.]+(20[12]\d)", blob)  # SEPT-23-2026, Dec 3 2025
    if m:
        return f"{m.group(3)}-{months[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"
    return ""


def crawl_index(get, url, since_year=2024, max_sub=6):
    """File links on an index page and on the sub-lists it points to. `get` is harvest_lib.get (the fetch ladder).
    Returns (links, error) where links is a list of {label, url} and error is '' or a sentence."""
    page = get(url, timeout=180)
    if page.status != "200" or not page.text:
        return [], f"index page {url} not read (status {page.status})"
    links = parse_links(page.text, url, since_year)
    seen = {x["url"] for x in links}
    for sub in sub_index_links(page.text, url, max_sub):
        if sub == url:
            continue
        p2 = get(sub, timeout=120)
        if p2.status == "200" and p2.text:
            for x in parse_links(p2.text, sub, since_year):
                if x["url"] not in seen:
                    seen.add(x["url"])
                    links.append(x)
    for x in links:
        x["date"] = link_date(x["label"], x["url"])
    links.sort(key=lambda x: x["date"], reverse=True)  # newest first; undated links last
    return links, ""


def read_file(get, log_download, url, folder):
    """Download one meeting file into the cache, return (text, state). PDF and Word files are saved; a web page is kept as text."""
    import requests
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    t = path.with_suffix(".txt")
    if t.exists():
        return t.read_text(encoding="utf-8", errors="replace"), "read"
    for i in range(2):
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=180)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                path.write_bytes(r.content)
                log_download(path, url, "harvest_local: meeting record PDF")
                text = pdf_text(path)
                t.write_text(text, encoding="utf-8")
                log_download(t, url, "harvest_local: text of the saved PDF")
                return text, "read" if text.strip() else "saved, no text layer"
            if r.status_code == 200 and r.content[:2] == b"PK":
                text = docx_text(r.content)
                t.write_text(text, encoding="utf-8")
                log_download(t, url, "harvest_local: text of a Word agenda")
                return text, "read" if text.strip() else "saved, no text"
        except requests.RequestException:
            pass
        time.sleep(3 * (i + 1))
    page = get(url, timeout=300)
    if page.status == "200" and page.text.strip():
        text = clean(page.text) if "<html" in page.text[:800].lower() else page.text
        t.write_text(text, encoding="utf-8")
        log_download(t, url, "harvest_local: record read through the fetch ladder")
        return text, "read through the fetch ladder"
    return "", "not read after two tries and the fetch ladder"


# ----------------------------------------------------- plant name patterns ---

# Hand-checked name patterns (GEM plant id -> regexes) that tie a docket filing, a permit row or a meeting record to a plant (checked against the
# scoped export of 2026-12-10). A plant not listed is matched by its name words. The Cleco and SWEPCO IRP placeholder plants are left out on
# purpose: the sweep resolves them against the plan dockets.
PLANT_EXTRA = {
    "L100000401545": [r"acadia (energy|power|generating)"],
    "L100001063931": [r"argent lng"],
    "L100000402291": [r"arsenal hill"],
    "L100000402452": [r"axiall", r"westlake.*plaquemine"],
    "L100000401544": [r"bayou cove"],
    "L100001023597": [r"leeville", r"bayou (power|generating)"],
    "L100000103954": [r"big cajun (i\b|1\b|one)"],
    "L100000103955": [r"big cajun (ii\b|2\b|two)", r"big cajun"],
    "L100001023566": [r"\bbonin\b"],
    "L100000103957": [r"\bbrame\b", r"rodemacher"],
    "L100001048547": [r"\bcp2\b", r"cp2 lng"],
    "L100001063643": [r"calcasieu pass", r"\bcp1\b", r"\bcp express\b"],
    "L100000401912": [r"calcasieu (power|generating|plant|station)"],
    "L100000402524": [r"carville"],
    "L100001080974": [r"clean hydrogen works"],
    "L100001063923": [r"commonwealth lng"],
    "L100000401822": [r"coughlin"],
    "L100000409213": [r"d\.? ?g\.? hunter", r"hunter (power|plant|station|generating)"],
    "L100000402486": [r"dow.*st\.? charles", r"st\.? charles operations"],
    "L100000402440": [r"exxon.*baton rouge.*(turbine|generator|cogen)"],
    "L100001043010": [r"exxon.*nextera", r"nextera.*exxon"],
    "L100001042995": [r"franklin farms"],
    "L100000408059": [r"\bg2 (lng|net)"],
    "L100000402457": [r"air liquide.*geismar", r"geismar cogen"],
    "L100000407447": [r"port hudson"],
    "L100001063919": [r"gulfstream lng"],
    "L100000402040": [r"hargis", r"hebert"],
    "L100000402293": [r"lamar stall", r"\bstall (unit|plant|station)"],
    "L100000407863": [r"magnolia power", r"kindle energy", r"camellia power"],
    "L100000402056": [r"\blepa\b", r"louisiana energy (&|and) power"],
    "L100000402498": [r"lao energy"],
    "L100000402415": [r"lake charles (power|generating)"],
    "L100000402295": [r"lieberman"],
    "L100000401913": [r"little gypsy"],
    "L100000407424": [r"louisiana (1|one) (power|generating|cogen)", r"louisiana 1\b"],
    "L100000401914": [r"louisiana (2|two)\b"],
    "L100000407423": [r"mansfield (mill|paper)"],
    "L100000402420": [r"new orleans power station", r"\bnops\b"],
    "L100000401915": [r"nine mile"],
    "L100000401556": [r"ouachita (power|generating|station|plant)"],
    "L100000402491": [r"powerhouse c", r"ppg.*lake charles"],
    "L100000401916": [r"perryville"],
    "L100000402525": [r"plaquemine cogen", r"dow.*plaquemine"],
    "L100001063717": [r"plaquemines lng", r"plaquemines (expansion|terminal)"],
    "L100001083552": [r"pointe coupee (power|generat|energy|station)"],
    "L100000401681": [r"\brs cogen", r"r\.s\. cogen"],
    "L100001083551": [r"richland parish (power|generat|station|data)", r"hyperion", r"meta.*(richland|rayville|holly ridge)"],
    "L100000103958": [r"roy s\.? nelson", r"nelson (plant|station|generating|unit)"],
    "L100001063737": [r"sabine pass"],
    "L100000401918": [r"st\.? charles (power|generating|station)"],
    "L100000401919": [r"sterlington (power|station|generating)"],
    "L100000402041": [r"labbe"],
    "L100000402516": [r"taft cogen", r"occidental.*taft"],
    "L100000401823": [r"teche (power|station|generating)"],
    "L100000407372": [r"washington parish (energy|power|generating)"],
    "L100000401920": [r"waterford"],
    "L100001080978": [r"westlake advanced power"],
    "L100001064065": [r"woodside louisiana", r"driftwood"],
}
PLACEHOLDER = re.compile(r"(IRP|2025 IRP|2024 IRP) power station", re.I)
