"""
Harvest Delaware air permit notices before a research sweep (scope us-de).

Delaware's Department of Natural Resources and Environmental Control (DNREC) Division of Air Quality publishes every permit
application it takes in as a public notice, and notices are the record that is open on the web (issued permits sit in an
Environmental Navigator that did not answer from here, see scopes/us-de/coverage.json). What was found on 2026-12-09, with no
login and no script engine:

  1. Public notice feed. The DNREC site is WordPress and its notices are a REST post type:
     https://dnrec.delaware.gov/wp-json/wp/v2/public-notices?per_page=100&page=<n>&after=<date>&_fields=id,date,link,slug,title,content
     (X-WP-TotalPages says how many pages). Each notice has its number (AQ20260397 is air, CCE the Coastal Zone Act, WR water, WHS waste),
     the published and comment-due dates, the applicant, the site, the permit number and the equipment ("one diesel-fired emergency
     generator rated 2,280 kW") in the text, and links to the application, the draft permit and other documents on docs.dnrec.delaware.gov.
  2. Coastal Zone Act decisions, e.g. https://documents.dnrec.delaware.gov/Admin/CZICB/Decisions/CZ-2026-01-Starwood-Digital-Ventures.pdf
     (Starwood's Project Washington data center, Delaware City, and its generator fleet), listed by CCE notices.
  3. EPA ECHO air facility service (cross-check only): get_facilities for SIC 4911 and get_qid.

Steps:
  1. Read every air (AQ) and Coastal Zone (CCE) notice published on or after --since (default 2025-01-01).
  2. Match each notice to the scope's GEM plants (PLANTS below: name and owner patterns), mark every notice that names engines, turbines,
     generators or a data center, and keep the equipment sentence.
  3. Download up to --docs documents of every matched notice and of the power-like unmatched ones (capped at --max-doc-notices notices),
     extract the text with pdftotext and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-de/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and batches/us-de/harvest/facilities.json (the
     shared file data_center_fleets.py and build_state_brief.py read: unmatched and matched lists of dicts with name, codes, city, county,
     permits and docs).

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, SIZE, clean, clean_ws, harvest_out, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-de"
STATE = "Delaware"
FEED = "https://dnrec.delaware.gov/wp-json/wp/v2/public-notices"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": lib.UA}

# GEM plant -> patterns that name it in a notice (applicant, site or text), checked by hand against 2025 to 2026 notices on 2026-12-09.
PLANTS = {
    "L100000402448": {"rx": r"delaware city (refining|plant)|pbf|4550 wrangle hill", "owner": r"delaware city refining"},
    "L100000103818": {"rx": r"edge ?moor", "owner": r"calpine mid-atlantic"},
    "L100000402436": {"rx": r"energy center dover|kd-2|dover sun|ec dover", "owner": r"energy center dover"},
    "L100000401964": {"rx": r"garrison energy|garrison, 1|garrison dover", "owner": r"garrison"},
    "L100000401768": {"rx": r"hay road", "owner": r"calpine mid-atlantic"},
    "L100000401541": {"rx": r"mckee run", "owner": r"city of dover"},
    "L100000401844": {"rx": r"beasley|demec|delaware municipal electric", "owner": r"delaware municipal"},
}
POWER_TEXT = re.compile(r"turbine|generator|engine|cogeneration|combined cycle|fuel cell|battery|data ?cent|\bkW\b|\bMW\b|megawatt|"
                        r"boiler|peaking|electric generat", re.I)
DC_TEXT = re.compile(r"data ?cent|crypto|bitcoin|hyperscale|server|colocation|compute|digital|Starwood|Project Washington|DaSTOR", re.I)
ENGINE_SENT = re.compile(r"(\d[\d,.]*\s*(kW|MW|HP|horsepower|MMBtu))", re.I)


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- network ---

def fetch(url, tries=3, **kw):
    last = ""
    for i in range(tries):
        try:
            r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=kw.pop("timeout", 120), **kw)
            if r.status_code == 200:
                return r
            last = f"status {r.status_code}"
        except requests.RequestException as e:  # noqa: BLE001
            last = type(e).__name__
        time.sleep(3 * (i + 1))
    report_failure(url, "000", f"GET failed three times: {last}")
    return None


def read_feed(since, max_pages=40):
    rows, page = [], 1
    while page <= max_pages:
        r = fetch(FEED, params={"per_page": 100, "page": page, "after": f"{since}T00:00:00", "orderby": "date", "order": "desc",
                                "_fields": "id,date,link,slug,title,content"})
        if not r:
            break
        rows += r.json()
        if page >= int(r.headers.get("X-WP-TotalPages", "1")):
            break
        page += 1
    return rows


def parse_notice(item):
    """One feed item -> notice dict (number, kind, dates, applicant sentence, equipment, documents)."""
    html = item.get("content", {}).get("rendered", "")
    text = clean(html)
    slug = item.get("slug", "")
    title = clean_ws(clean((item.get("title") or {}).get("rendered", "")))
    pub = re.search(r"Published:\s*([A-Z][a-z]{2,4}\.? \d{1,2}, \d{4})", text)
    due = re.search(r"Comments Due:\s*([A-Z][a-z]{2,4}\.? \d{1,2}, \d{4})", text)
    given = re.search(r"(?:Notice is hereby given that|Notice has been given that:?)\s*(.*?)(?:\.\s+(?:The|This|A|An)\s|$)", text)
    body = clean_ws(given.group(1)) if given else ""
    if not body:
        rest = re.search(r"(Pursuant to .*|DNREC has received .*|The Department .*)", text, re.S)
        body = clean_ws(rest.group(1)) if rest else ""
    permit = re.search(r"\(Permit:?\s*([^)]+)\)", text)
    docs = []
    for u in re.findall(r'href="(https://docs\.dnrec\.delaware\.gov/[^"]+|https://documents\.dnrec\.delaware\.gov/[^"]+)"', html):
        if u not in [d["url"] for d in docs]:
            docs.append({"name": "document for review", "url": u})
    for u, lab in re.findall(r'href="(https://docs\.dnrec\.delaware\.gov/[^"]+)"[^>]*>(.*?)</a>', html, re.S):
        for d in docs:
            if d["url"] == u and clean(lab):
                d["name"] = clean_ws(clean(lab))[:80]
    m = re.match(r"([a-z]+)(\d{8})", slug)
    return {"number": slug.upper() if m else slug, "kind": (m.group(1) if m else "").upper(), "title": title, "link": item.get("link", ""),
            "date": (item.get("date") or "")[:10], "published": pub.group(1) if pub else "", "comments_due": due.group(1) if due else "",
            "text": body[:1200], "permit": clean_ws(permit.group(1)) if permit else "", "docs": docs[:8]}


def wanted(n):
    """Air and Coastal Zone Act notices (the Spanish copies carry -espanol in the slug and are skipped)."""
    return n["kind"] in ("AQ", "CCE") and "espanol" not in n["number"].lower()


# ------------------------------------------------------------------- ECHO ---

def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "ids": (f.get("AIRIDs") or "").split(), "registry_id": f.get("RegistryID", "") or f.get("AIRRegistryID", "")})
    return out


def read_echo():
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "DE", "p_sic": "4911", "p_act": "Y"})
    if not r:
        return None
    res = r.json().get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while len(out) < total and page <= 5:
        rows = []
        for _ in range(6):
            g = fetch(ECHO + "air_rest_services.get_qid", params={"qid": qid, "pageno": page, "output": "JSON"})
            rows = parse_echo(g.json()) if g else []
            if rows:
                break
            time.sleep(3)
        if not rows:
            break
        out += rows
        page += 1
    return out or None


# -------------------------------------------------------------- documents ---

def get_pdf(url, path):
    if not path.exists():
        r = fetch(url, timeout=240)
        if not r or r.content[:4] != b"%PDF":
            return "not read", ""
        path.write_bytes(r.content)
        log_download(path, url, "harvest_permits: DNREC notice document")
    text = lib.pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_permits: text of the saved PDF")
    return ("read" if text.strip() else "saved, no text layer"), text


def notice_docs(n, folder, limit):
    out = []
    for i, d in enumerate(n["docs"][:limit]):
        state, text = get_pdf(d["url"], folder / f"{n['number']}_{i}.pdf")
        out.append({"name": d["name"], "url": d["url"], "state": state,
                    "facts": {"sizes": pick(text, SIZE, 8), "equipment": pick(text, re.compile(r"natural gas|diesel|combustion turbine|reciprocating|engine|generator|\bRICE\b", re.I), 8)} if text else {}})
    return out


# --------------------------------------------------------------- matching ---

def plant_of(n):
    blob = f"{n['title']} {n['text']}"
    for pid, p in PLANTS.items():
        if re.search(p["rx"], blob, re.I):
            return pid
    return ""


def is_power(n):
    return bool(POWER_TEXT.search(f"{n['title']} {n['text']}"))


def facility_name(n):
    m = re.match(r"(.*?)\s*(?:having|located|requests|request|is requesting|submitted)", n["text"])
    who = clean_ws(m.group(1)) if m and not n["text"].startswith(("Pursuant", "DNREC", "The Department")) else \
        re.sub(r"\s+(Request for|Application|Status Decision).*$", "", n["title"])
    return who[:90] or n["title"][:90]


def contract_facility(n, docs=()):
    city = ""
    m = re.search(r"in ([A-Z][A-Za-z .]+?), (?:New Castle|Kent|Sussex)? ?(?:County,? )?Delaware", n["text"])
    if m:
        city = m.group(1)
    county = (re.search(r"\b(New Castle|Kent|Sussex) County", n["text"]) or [None, ""])[1]
    codes = ["data center"] if DC_TEXT.search(f"{n['title']} {n['text']}") else []
    return {"key": n["number"], "name": facility_name(n), "source": "DNREC public notice", "company": "", "county": county, "city": city,
            "address": "", "codes": codes, "permits": [{"number": n["permit"] or n["number"], "type": n["title"][:80], "status": f"comments due {n['comments_due']}"}],
            "docs": [{"name": d["name"], "url": d["url"], "date": n["published"]} for d in docs] or [{"name": n["title"][:80], "url": n["link"], "date": n["published"]}],
            "activities": [], "notice": n["number"], "equipment": n["text"][:400]}


def write_index(path, plant, notes, echo):
    L = [f"# Delaware air permit notices for {plant['name']} ({plant['id']})", "",
         "Sources: DNREC public notices (air and Coastal Zone Act) and EPA ECHO (cross-check). Issued permits are not on the web in a form a script "
         "can search (see scopes/us-de/coverage.json). Every address below is citable as it stands.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM status: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not notes and not echo:
        L += ["No notice or ECHO row matched this plant by name. That does not mean it has no permit: DNREC notices only permit applications "
              "and changes, and a plant that has not changed since the window opened has none. Check _unmatched.md by site.", ""]
    for n in notes:
        L.append(f"- Notice {n['number']}, published {n['published']}, comments due {n['comments_due']}: {n['title']}. {n['text'][:500]} {n['link']}")
        for d in n.get("docs_read", []):
            L.append(f"    - Document ({d['state']}): {d['name']}, {d['url']}")
            for k, v in (d.get("facts") or {}).items():
                L += [f"        - {k}: {x}" for x in v]
    for e in echo:
        L.append(f"- ECHO: {e['name']}, {e['street']}, {e['city']}, {e['county']} County, {e['status']}, NAICS {e['naics']}, IDs {', '.join(e['ids'])}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run(notices, echo, plants, out_dir, hv_dir, docs=3, max_doc_notices=40, stamp=None, fetch_docs=notice_docs):
    """Match and write everything. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    hv_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "docs").mkdir(exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    unmatched = []
    for n in notices:
        pid = plant_of(n)
        if pid in by_plant:
            by_plant[pid].append(n)
        elif is_power(n):
            unmatched.append(n)
    read_budget = max_doc_notices
    doc_by_notice = {}
    for n in [x for v in by_plant.values() for x in v] + sorted(unmatched, key=lambda x: not DC_TEXT.search(x["title"] + x["text"])):
        if read_budget <= 0 or not docs:
            break
        doc_by_notice[n["number"]] = fetch_docs(n, out_dir / "docs", docs)
        n["docs_read"] = doc_by_notice[n["number"]]
        read_budget -= 1
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)] for p in plants}
    echo_names = {e["name"] for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if e["name"] not in echo_names]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "notices": len(notices), "echo_rows": len(echo), "plants": {}}
    matched_out = []
    for p in plants:
        write_index(out_dir / f"{p['id']}.md", p, by_plant[p["id"]], echo_by[p["id"]])
        matched_out += [contract_facility(n, doc_by_notice.get(n["number"], [])) for n in by_plant[p["id"]]]
        index["plants"][p["id"]] = {"name": p["name"], "notices": [n["number"] for n in by_plant[p["id"]]], "echo": [e["name"] for e in echo_by[p["id"]]]}
    L = ["# Delaware notices that look like power, engine or data center sites but match no GEM plant in this batch", "",
         "Each may be an engine fleet at a data center or another site, a plant GEM lacks, or not a power plant at all. Check engines or turbines "
         "of 50 MW or more in total (generating capacity only; emergency generators count only when the fleet sums to the threshold).", ""]
    for n in unmatched:
        L += [f"## {facility_name(n)} ({n['number']})", f"- {n['title']}, published {n['published']}, comments due {n['comments_due']}. {n['text'][:600]} {n['link']}"]
        for d in doc_by_notice.get(n["number"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        L.append("")
    L += ["## ECHO electric power facilities (cross-check) matching no plant above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['ids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Delaware air and Coastal Zone Act notices since the window opened (DNREC public notice feed)", ""]
    N += [f"- {n['number']}, published {n['published']}, comments due {n['comments_due']}: {n['title']}. {n['text'][:300]} {n['link']}" for n in notices] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [n["number"] for n in unmatched]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(n, doc_by_notice.get(n["number"], [])) for n in unmatched]
    unmatched_out += [{"key": f"echo-{e['ids'][0] if e['ids'] else lib.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"],
                       "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [], "docs": [], "activities": []}
                      for e in echo_only]
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "DNREC public notice feed (WordPress REST public-notices) and EPA ECHO",
                         {"plants": index["plants"], "notices": [{k: n[k] for k in ("number", "title", "published", "comments_due", "link", "permit")} for n in notices]})
    S = [f"# Delaware air permit harvest, {stamp}", "",
         f"Air and Coastal Zone notices: {len(notices)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. Unmatched power-like notices: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} notices, {len(echo_by[p['id']])} ECHO rows")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2025-01-01", help="read notices published on or after this date")
    ap.add_argument("--docs", type=int, default=3, help="documents read per notice")
    ap.add_argument("--max-doc-notices", type=int, default=40, help="notices whose documents are downloaded")
    ap.add_argument("--max-pages", type=int, default=40)
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = lib.load_plants(STATE)
    items = read_feed(args.since, args.max_pages)
    notices = [n for n in (parse_notice(i) for i in items) if wanted(n)]
    echo = read_echo() or []
    log(f"feed items {len(items)}, air and coastal zone notices {len(notices)}, ECHO {len(echo)}")
    cache = REPO / "scopes" / args.scope / "work"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "notices.json").write_text(json.dumps(notices), encoding="utf-8")
    log_download(cache / "notices.json", FEED, "harvest_permits: saved notice feed")
    index = run(notices, echo, plants, out_dir, hv_dir, docs=args.docs, max_doc_notices=args.max_doc_notices)
    log(f"done: {len(index['unmatched'])} unmatched power-like notices")


if __name__ == "__main__":
    main()
