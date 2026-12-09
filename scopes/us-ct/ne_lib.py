"""
Shared code for the New England harvesters (scopes us-ct and us-ma). The two scopes read different agencies but write the
same files, so the plant list, the matching, the document cache, the CivicPlus and CivicWeb meeting readers and the writers of
the three shared files live here. Each scope's harvest_permits.py, harvest_psc.py and harvest_local.py loads this module with
paths.load_scope_module("us-ct", "ne_lib") and passes its own state name and settings.

Shared files written (the shapes Virginia, Kentucky and Arkansas write, read by build_state_brief.load_harvest and
data_center_fleets.facilities_from_harvest):
  batches/<tag>/harvest/facilities.json    {"unmatched": [...], "matched": [...]}, each a dict with name, codes, city, county,
                                           permits:[{number}] and docs:[{name, url, date}]
  batches/<tag>/harvest/psc_dockets.json   {"dockets": [{docket, utility, filed, title, facts, matched:[{plant_id, how}]}],
                                           "by_plant": {...}, "unmatched_generation": [...]}
  batches/<tag>/harvest/local_records.json {"bodies": [...], "records": [...], "by_plant": {...}}

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, SIZE, YEAR, clean, clean_ws, get, log_download, merge_facts, pick, report_failure, sentences  # noqa: E402,F401

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
ECHO = "https://echodata.epa.gov/echo/"
GENERIC = re.compile(r"\b(power|energy|generating|generation|station|plant|project|center|centre|facility|cogeneration|associates|company|llc|lp|inc|"
                     r"the|of|and|jet|simple|cycle|gas|turbine|ma|ct)\b", re.I)
FUEL_LINE = re.compile(r"natural gas|fuel oil|ultra low sulfur|diesel|turbine|engine|generator|boiler|combined cycle|emergency", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|begin (?:commercial )?operation|start of construction|construction (?:will |is )?(?:begin|start)|online", re.I)
RETIRE = re.compile(r"retire|retirement|decommission|shut ?down|cease operation|deactivat", re.I)
POWER_NAME = re.compile(r"power|energy|generat|electric|cogen|turbine|station|peaker|light (?:plant|department)|fuel cell|data ?cent|server|compute|cloud", re.I)
DC_NAME = re.compile(r"data ?cent|server|hyperscale|colocation|cloud|compute|crypto|bitcoin|digital realty|equinix|cyrus|qts|vantage", re.I)
POWER_TERMS = re.compile(r"data cent|datacent|power plant|power station|generating|generation facility|natural gas|combined cycle|turbine|substation|"
                         r"megawatt|\bMW\b|hyperscale|crypto|bitcoin|blockchain|backup generator|on-?site generation|energy center|large load|"
                         r"peaker|fuel cell|battery storage|energy storage", re.I)


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_")[-120:] or "x"


# ---------------------------------------------------------------- plants ---

def load_plants(state):
    """The scoped export's plants for one State/Province value: id, name, city, county, owners and statuses."""
    out = {}
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["State/Province"] != state:
                continue
            pid = r["GEM location ID"]
            p = out.setdefault(pid, {"id": pid, "name": r["Plant name"], "city": r["City"], "county": r["Local area (taluk, county)"],
                                     "owners": (r.get("Owner(s)") or "").lower(), "statuses": set(),
                                     "plan": bool(re.search(r"\bIRP\b", r["Plant name"]))})
            p["statuses"].add(r["Status"])
    return list(out.values())


def auto_rx(name):
    """A loose name pattern: the plant name without its generic words ('Kleen Energy Systems Project' -> 'kleen')."""
    core = re.sub(r"\(.*?\)", " ", name)
    words = [w for w in re.findall(r"[A-Za-z0-9']+", core) if not GENERIC.fullmatch(w) and len(w) > 2]
    return r"\b" + r"\W+".join(re.escape(w) for w in words[:2]) + r"\b" if words else re.escape(name)


def resolve_rules(plants, rules):
    """{plant_id: {"rx": name regex, "city": city regex or ''}} from a state's hand rules keyed by plant name; a plant with no rule
    gets auto_rx(name) and its own city."""
    by_name = {p["name"]: p for p in plants}
    out = {}
    for name, rule in rules.items():
        if name in by_name:
            rx, city = rule if isinstance(rule, tuple) else (rule, "")
            out[by_name[name]["id"]] = {"rx": rx, "city": city}
    for p in plants:
        if p["id"] not in out and not p["plan"]:
            out[p["id"]] = {"rx": auto_rx(p["name"]), "city": re.escape(p["city"]) if p["city"] else ""}
    return out


def plant_of(rules, name, city=""):
    """The GEM plant a facility belongs to: the name pattern, and the city pattern when the rule has one."""
    for pid, r in rules.items():
        if re.search(r["rx"], name, re.I) and (not r["city"] or not city or re.search(r["city"], city, re.I)):
            return pid
    return ""


# ------------------------------------------------------------- documents ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def doc_facts(text):
    return {"sizes": pick(text, SIZE, 8), "equipment": pick(text, FUEL_LINE, 10)}


def get_pdf(url, path, route):
    """Download one PDF into the cache (reused on a later run), keep its text beside it. Returns (state, text). A host that blocks
    plain requests (mass.gov) is read through the fetch ladder, which returns the extracted text."""
    path = Path(path)
    t = path.with_suffix(".txt")
    if not path.exists() and t.exists():
        return "read", t.read_text(encoding="utf-8", errors="replace")
    if not path.exists():
        ok = False
        for i in range(2):
            try:
                r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=240)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, url, route)
                    ok = True
                    break
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            page = get(url, timeout=300)
            if page.status == "200" and page.text.strip():
                t.write_text(page.text, encoding="utf-8")
                log_download(t, url, route + " (text through the fetch ladder)")
                return "read through the fetch ladder", page.text
            return "not read", ""
    text = pdf_text(path)
    t.write_text(text, encoding="utf-8")
    log_download(t, url, route + " (text of the saved PDF)")
    return ("read" if text.strip() else "saved, no text layer"), text


def date_us(s):
    """'June 16, 2026' or '3/13/2026' to '2026-06-16'; '' when it is not a date."""
    s = clean_ws(s)
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return time.strftime("%Y-%m-%d", time.strptime(s, fmt))
        except ValueError:
            continue
    return ""


# ------------------------------------------------------------------ ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "afids": (f.get("AIRIDs") or "").split(), "lat": f.get("FacLat"), "lon": f.get("FacLong")})
    return out


def fetch_json(url, params=None, tries=3):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=120)
            if r.status_code == 200:
                return r.json()
            last = f"status {r.status_code}"
        except (requests.RequestException, ValueError) as e:
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed {tries} times: {last}")
    return None


def read_echo(state_abbr):
    """Every ECHO active SIC 4911 air facility of the state. get_qid answers Message 'Working' even when a page holds rows, so rows decide."""
    res = (fetch_json(ECHO + "air_rest_services.get_facilities", {"output": "JSON", "p_st": state_abbr, "p_sic": "4911", "p_act": "Y"}) or {}).get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while qid and len(out) < total and page <= 10:
        rows = []
        for _ in range(6):
            rows = parse_echo(fetch_json(ECHO + "air_rest_services.get_qid", {"qid": qid, "pageno": page, "output": "JSON"}, 2))
            if rows:
                break
            time.sleep(3)
        if not rows:
            break
        out += rows
        page += 1
    return out


# ------------------------------------------------------- facilities.json ---

def contract_facility(f, docs=()):
    """One facilities.json dict (the shape Virginia, Kentucky and Arkansas write). f carries name, city, county, address, codes,
    source and permits [{number, type, status}]."""
    return {"key": f.get("key") or slug(f["name"]), "name": f["name"], "source": f.get("source", ""), "company": f.get("company", ""),
            "county": f.get("county", ""), "city": f.get("city", ""), "address": f.get("address", ""), "codes": list(f.get("codes") or []),
            "permits": [{"number": p["number"], "type": p.get("type", ""), "status": p.get("status", ""), "date": p.get("date", "")}
                        for p in f.get("permits", []) if p.get("number")],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs if d.get("url")], "activities": []}


def write_facilities(hv, matched, unmatched, harvested=None):
    """matched and unmatched are lists of contract_facility dicts."""
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "facilities.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                                    "matched": matched, "unmatched": unmatched}, indent=1), encoding="utf-8")


# ------------------------------------------------------------ psc output ---

def write_psc(hv, label, since, dockets, plants, stamp, match_fn, key_fn, harvested=None):
    """Match every docket to the scope's plants and write psc_dockets.json and .md. match_fn(plant, docket) returns the reason or None;
    key_fn(docket) says whether a docket looks like generation. Returns (by_plant, unmatched)."""
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        for p in plants:
            how = match_fn(p, d)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
        d["key"] = key_fn(d)
    unmatched = [d["docket"] for d in dockets if d["key"] and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "dockets": slim,
                                                    "by_plant": by_plant, "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# {label}, {stamp}", "", f"Dockets and petitions filed since {since} that look like generation, siting, plans or large loads: {len(dockets)}. "
         "The docket and document addresses below are citable as they stand.", "", "## Dockets matched to GEM plants", ""]
    L += [f"- {names[pid]} ({pid}): {', '.join(ids)}" for pid, ids in by_plant.items() if ids]
    L += ["", "## Generation dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k].get('url', '')})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r['title'][:400]}", f"- Applicant: {r.get('utility') or 'not shown'}",
              f"- Filed {r.get('filed') or 'date not shown'}, status {r.get('status') or 'not shown'}", f"- Address: {r.get('url', '')}"]
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r.get("matched", [])]
        for k, lab in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {lab}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        L += [f"- Document ({f['state']}): {f['label'][:100]} {f['url']}" for f in r.get("filings", [])]
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def pick_lines(text, rx, limit, lo=20, hi=420):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out:
            out.append(s)
            if len(out) >= limit:
                break
    return out


def docket_facts(text):
    def near_year(rx):
        return re.compile(f"(?:{rx.pattern}).*\\b20[2-5]\\d\\b|\\b20[2-5]\\d\\b.*(?:{rx.pattern})", re.I)
    return {"megawatts": pick_lines(text, DOCKET_SIZE, 10), "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
            "in_service": pick_lines(text, near_year(INSERVICE), 6), "retirement": pick_lines(text, near_year(RETIRE), 8),
            "location": pick_lines(text, re.compile(r"located (at|in|on|near)|county, (connecticut|massachusetts)|acres?|latitude|longitude", re.I), 5, hi=300)}


# ------------------------------------------------------------- local records ---

FILE_LINK = re.compile(r"agenda|packet|minutes|ordinance|resolution|staff report|\.pdf|View\.ashx|/document/", re.I)


def parse_agenda_center(html, base, since, body=""):
    """Rows of a CivicPlus Agenda Center page: date, label and the PDF and minutes addresses of each meeting."""
    out = []
    for m in re.finditer(r'<tr[^>]*class="catAgendaRow"[^>]*>(.*?)</tr>', html, re.S):
        row = m.group(1)
        link = re.search(r'href="(/AgendaCenter/ViewFile/Agenda/_(\d{2})(\d{2})(\d{4})-(\d+))"[^>]*>(.*?)</a>', row, re.S)
        if not link:
            continue
        href, mm, dd, yy, _id, label = link.groups()
        date = f"{yy}-{mm}-{dd}"
        if date < since:
            continue
        files = [urljoin(base, href)]
        mins = re.search(r'href="(/AgendaCenter/ViewFile/Minutes/[^"]+)"', row)
        if mins:
            files.append(urljoin(base, mins.group(1)))
        out.append({"date": date, "title": clean_ws(clean(label))[:200], "body": body, "files": files, "page": urljoin(base, "/AgendaCenter")})
    return out


def parse_agenda_center_cats(html):
    """{category id: name} of an Agenda Center page (each category is an h2 followed by its category-panel-<id>)."""
    cats = {}
    for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", html, re.S):
        near = re.search(r'category-panel-(\d+)', html[m.end(): m.end() + 8000])
        name = clean_ws(clean(m.group(1)))
        if near and name and name not in ("Tools", "Loading"):
            cats.setdefault(int(near.group(1)), name)
    return cats


def read_agenda_center(label, base, cats, since, max_files):
    page = get(base + "/AgendaCenter", timeout=180)
    if page.status != "200" or not page.text:
        return None, f"{label}: Agenda Center not read (status {page.status})"
    cats = cats or parse_agenda_center_cats(page.text)
    rows = []
    for cid, name in cats.items():
        for year in range(int(since[:4]), time.localtime().tm_year + 1):
            url = f"{base}/AgendaCenter/UpdateCategoryList?year={year}&catID={cid}&startDate=&endDate=&term=&prevVersionScreen=false"
            r = get(url, timeout=180)
            if r.status == "200" and r.text:
                rows += parse_agenda_center(r.text, base, since, name)
    seen, out = set(), []
    for r in sorted(rows, key=lambda x: x["date"], reverse=True):
        if r["files"][0] not in seen:
            seen.add(r["files"][0])
            out.append(r)
    return out[:max_files * max(1, len(cats))], ""


def docx_text(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
    except (zipfile.BadZipFile, KeyError):
        return ""
    return clean(re.sub(r"</w:p>", ". ", xml))


def read_file(url, folder):
    """Download one meeting file into the cache, return (text, state)."""
    path = folder / (slug(url.split("://")[-1]) + ".pdf")
    t = path.with_suffix(".txt")
    if not path.exists() and t.exists():
        return t.read_text(encoding="utf-8", errors="replace"), "read"
    if not path.exists():
        ok = False
        for i in range(3):
            try:
                r = requests.get(url, headers={**UA, "Accept": "*/*"}, timeout=180)
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    path.write_bytes(r.content)
                    log_download(path, url, "harvest_local: meeting record PDF")
                    ok = True
                    break
                if r.status_code == 200 and r.content[:2] == b"PK":
                    text = docx_text(r.content)
                    t.write_text(text, encoding="utf-8")
                    log_download(t, url, "harvest_local: text of a Word record")
                    return text, "read" if text.strip() else "saved, no text"
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        if not ok:
            page = get(url, timeout=300)
            if page.status == "200" and page.text.strip():
                t.write_text(clean(page.text) if "<html" in page.text[:500].lower() else page.text, encoding="utf-8")
                log_download(t, url, "harvest_local: record read through the fetch ladder")
                return t.read_text(encoding="utf-8"), "read through the fetch ladder"
            return "", "not read after three tries and the fetch ladder"
    text = pdf_text(path)
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_local: text of the saved PDF")
    return text, "read" if text.strip() else "saved, no text layer"


def kind_of(label, url=""):
    blob = f"{label} {url}".lower()
    for k in ("minutes", "packet", "agenda", "ordinance", "resolution", "staff report"):
        if k in blob:
            return k
    return "record"


def findings(text, pats, lead_terms, county_plants=()):
    """Sentences of one record that name a GEM plant (pats: {plant_id: [regex]}), a lead (lead_terms regex) or power with a size or fuel."""
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 25 or len(s) > 500:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for m in lead_terms.finditer(s):
            leads.add(m.group(0).title() if m.group(0).isupper() else m.group(0))
            hit = True
        if (hit or (POWER_TERMS.search(s) and re.search(r"data cent|generat|turbine|megawatt|\bMW\b|power plant|blockchain|crypto|fuel cell", s, re.I))) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep else [], "sentences": keep[:12]}


def make_record(body, date, title, url, text, state, pats, lead_terms):
    r = {"body": body, "date": date, "kind": kind_of(title, url), "title": title[:200], "url": url, "state": state}
    r.update(findings(text, pats, lead_terms))
    return r


def cached_text(cache, url):
    t = (cache / (slug(url.split("://")[-1]) + ".pdf")).with_suffix(".txt")
    return t.read_text(encoding="utf-8", errors="replace") if t.exists() else ""


def from_saved(saved, cache, pats, lead_terms):
    """The saved local_records.json with each record's findings rescanned from the saved text (--match-only, no network)."""
    bodies, records = saved.get("bodies") or [], saved.get("records") or []
    for r in records:
        text = cached_text(cache, r["url"]) or " ".join(r.get("sentences") or [])
        r.update(findings(text, pats, lead_terms))
    return bodies, [r for r in records if r["sentences"]]


def scan_meetings(key, label, meetings, cache, pats, lead_terms, max_files):
    records, read = [], 0
    for mt in meetings[:max_files]:
        for u in mt["files"][:2]:
            text, state = read_file(u, cache)
            read += 1 if text.strip() else 0
            if text.strip():
                records.append(make_record(key, mt["date"], mt["title"] or mt["body"], u, text, state, pats, lead_terms))
    body = {"id": key, "name": label, "county": "", "reader": "meetings", "index": "", "listed": len(meetings), "read": read,
            "state": f"{len(meetings)} meetings listed since the start date, {read} files read"}
    return body, [r for r in records if r["sentences"]]


def write_local(hv, state_label, bodies, records, plants, since, failed, not_scripted, stamp):
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant.setdefault(pid, []).append(i)
    data = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since, "bodies": bodies, "records": records, "by_plant": by_plant,
            "not_read": failed, "not_scripted": not_scripted, "not_posted": [{"name": k, "why": v} for k, v in not_scripted.items()]}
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

    L = [f"# {state_label} local records, {stamp}", "", f"Records filed since {since}. Every file address below is citable as it stands. "
         "A record is a lead: open it and cite it there.", "", "## Bodies read", ""]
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
