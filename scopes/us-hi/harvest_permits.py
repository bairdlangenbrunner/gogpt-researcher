"""
Harvest Hawaii air permit records and environmental notices before a research sweep (scope us-hi).

Hawaii has one air permit authority, the Department of Health Clean Air Branch (CAB). It posts no permit database and its
online permit system (eha-cloud.doh.hawaii.gov/epermit) answered 503 on 2026-12-10. What is open on the web, probed
2026-12-10 with no login (notes in scopes/us-hi/plan.md):

  1. CAB public notices page (health.hawaii.gov/cab/public-notices/). A table of draft covered source permits now in a
     comment period: the permit number, applicant, equipment, site, closing date and the "Administrative Record" PDF (draft
     permit, permit review, public notice). The page lists open notices only.
  2. Every older Administrative Record. The PDFs are filed as health.hawaii.gov/cab/files/<year>/<month>/<permit>-Admin-Record.pdf
     and the Wayback CDX list of that folder names every one saved since 2020 (CDX route, see scopes/us-hi/access_attempts.jsonl).
     The harvester lists them for --since and reads the ones whose permit number matches a GEM plant's permit or that name
     engines or turbines.
  3. The Environmental Notice (planning.hawaii.gov/erp, the semimonthly bulletin under HRS chapter 343). Issues are PDFs at
     files.hawaii.gov/dbedt/erp/The_Environmental_Notice/<yyyy-mm-dd>-TEN.pdf, dated the 8th and 23rd. A power plant, a data
     center or a fuel storage project on state or county land, near the shoreline or in a conservation district files an
     environmental assessment that is announced there months before any air permit. The harvester reads every issue since
     --since and keeps the entries that name generation, engines, turbines, fuel or a data center.
  4. EPA ECHO (cross-check only): air facilities, SIC 4911, state HI.

The Greenhouse Gas permits page lists the 2020 covered source permit modifications that put emission caps on the large
fuel burners (Kahe, Waiau, Campbell Industrial Park, Kalaeloa, Maalaea, Keahole, Hamakua). The harvester keeps that list in
_notices.md as reference.

Steps:
  1. Read the notices page, the Wayback list of Administrative Records, the Environmental Notice issues and ECHO.
  2. Match each notice to the scope's GEM plants (PLANTS below), mark every notice that names engines, turbines, generators,
     a data center or a power plant, and keep the equipment sentence.
  3. Download up to --docs documents of every matched notice and of the power-like unmatched ones (capped at
     --max-doc-notices notices), extract text with pdftotext and keep size, engine, turbine and fuel lines.
  4. Write scopes/us-hi/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and
     batches/us-hi/harvest/facilities.json (the shared file data_center_fleets.py and build_state_brief.py read).

    python scopes/us-hi/harvest_permits.py --since 2024-01-01 --docs 3 --max-doc-notices 40

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, SIZE, clean, clean_ws, get, harvest_out, log_download, pick, report_failure  # noqa: E402

SCOPE = "us-hi"
STATE = "Hawaii"
NOTICES = "https://health.hawaii.gov/cab/public-notices/"
GHG_PAGE = "https://health.hawaii.gov/cab/greenhouse-gas-ghg-permits/"
CDX = "https://web.archive.org/cdx/search/cdx"
TEN_BASE = "https://files.hawaii.gov/dbedt/erp/The_Environmental_Notice/"
ECHO = "https://echodata.epa.gov/echo/"
UA = {"User-Agent": lib.UA}

# GEM plant -> patterns that name it in a notice, permit or bulletin entry (hand-checked 2026-12-10).
PLANTS = {
    "L100000409218": {"rx": r"campbell industrial|\bCIP\b|kapolei.{0,40}(generat|power)|hawaiian electric.{0,30}campbell"},
    "L100000409220": {"rx": r"hamakua energy|hamakua.{0,20}(plant|power)|haina|paauilo"},
    "L100000409250": {"rx": r"\bkahe\b"},
    "L100000409221": {"rx": r"kalaeloa (cogen|partners|power)|kalaeloa partners"},
    "L100000409226": {"rx": r"keahole|hawaii electric light.{0,30}(kona|keahole)"},
    "L100000409206": {"rx": r"maalaea|ma[ʻ‘']?alaea|maui electric.{0,30}(power plant|generating)"},
    "L100001083293": {"rx": r"jera|o[ʻ‘']?ahu power station|kalaeloa.{0,60}(lng|gas turbine|combined.cycle)|genco"},
    "L100001047665": {"rx": r"port allen|kauai island utility|\bkiuc\b|kapaia"},
    "L100000409249": {"rx": r"\bwaiau\b|waiau repower"},
}
POWER_TEXT = re.compile(r"turbine|generator|\bengines?\b|cogeneration|combined cycle|fuel cell|power plant|power station|firm (power|generation)|data ?cent|"
                        r"\bkW\b|\bMW\b|megawatt|boiler|peaking|electric generat|biodiesel|\bLNG\b|liquefied natural gas|heat input", re.I)
DC_TEXT = re.compile(r"data ?cent|hyperscale|server|colocation|compute|digital realty|crypto", re.I)
NOT_POWER = re.compile(r"crushing|screening plant|asphalt|concrete batch|aggregate", re.I)
ENGINE_WORDS = re.compile(r"natural gas|diesel|fuel oil|combustion turbine|reciprocating|engine|generator|\bRICE\b|biodiesel|LNG", re.I)
PERMIT_NO = re.compile(r"(\d{4}-\d{2}-C[A-Z]?)\b")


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


# ----------------------------------------------------------------- parsers ---

def parse_notices(html):
    """Rows of the CAB public notices table: permit number, applicant and equipment text, admin record address, closing date."""
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(tds) < 3:
            continue
        text = clean_ws(clean(re.sub(r"<br\s*/?>", ". ", tds[0])))
        m = re.search(r"No\.\s*(\d{4}-\d{2}-C[A-Z]?)", text)
        link = re.search(r'href="([^"]+\.pdf)"', tds[1])
        if not m:
            continue
        due = re.search(r"(\d{1,2}/\d{1,2}/\d{4})", clean(tds[2]))
        kind = "CSP-T" if m.group(1).endswith("CT") else "CSP"
        out.append({"number": m.group(1), "kind": kind, "title": text[:120], "link": NOTICES, "date": "",
                    "published": "", "comments_due": due.group(1) if due else "", "text": text[:1200], "permit": m.group(1),
                    "docs": [{"name": "Administrative Record (draft permit, review, public notice)", "url": link.group(1)}] if link else []})
    return out


def parse_cdx(rows, since_year=2024):
    """Wayback list of Administrative Record PDFs: {number, url, year, snapshot} for files filed in since_year or later."""
    out, seen = [], set()
    for r in rows[1:] if rows and rows[0][0] == "timestamp" else rows:
        ts, url = r[0], r[1]
        m = re.search(r"/cab/files/(\d{4})/(\d{2})/", url)
        if not m or int(m.group(1)) < since_year or not re.search(r"admin", url, re.I) or "SIP" in url:
            continue
        url = url.replace("http://", "https://")
        if url in seen:
            continue
        seen.add(url)
        n = PERMIT_NO.search(url.replace("_", "-"))
        out.append({"number": n.group(1) if n else "", "url": url, "year": m.group(1), "month": m.group(2), "snapshot": ts})
    return out


def admin_notice(rec):
    """A notice dict for an Administrative Record found in the Wayback list (its text is filled after the PDF is read)."""
    num = rec["number"] or Path(rec["url"]).stem
    return {"number": num, "kind": "CSP", "title": f"Administrative Record {num} (filed {rec['year']}-{rec['month']})", "link": rec["url"], "date": f"{rec['year']}-{rec['month']}-01",
            "published": f"{rec['year']}-{rec['month']}", "comments_due": "", "text": "", "permit": num, "docs": [{"name": "Administrative Record", "url": rec["url"]}], "archived": True}


def ten_urls(since, today=None):
    """Environmental Notice issue addresses dated the 8th and 23rd of each month from since to today."""
    today = today or dt.date.today()
    y, m = int(since[:4]), int(since[5:7])
    out = []
    while (y, m) <= (today.year, today.month):
        for d in (8, 23):
            day = dt.date(y, m, d)
            if dt.date.fromisoformat(since) <= day <= today:
                out.append((day.isoformat(), f"{TEN_BASE}{day.isoformat()}-TEN.pdf"))
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


TEN_POWER = re.compile(r"\b(?:power plant|power station|generating (?:station|facility|plant)|combustion turbines?|gas turbines?|simple.cycle|combined.cycle|"
                       r"reciprocating|(?:diesel|engine|emergency|backup|standby) generators?|data ?cent(?:er|re)s?|\d[\d,.]*\s*(?:MW|megawatts?)|LNG|"
                       r"liquefied natural gas|biodiesel|fuel cells?|firm (?:power|generation|capacity)|cogeneration|Hawaiian Electric|Maui Electric|"
                       r"Hawaii Electric Light|Kauai Island Utility|KIUC|JERA|Kalaeloa|Kahe|Waiau)\b", re.I)


def parse_ten(text, issue, url):
    """Entries of one Environmental Notice issue that name generation, engines, fuel or a data center: a window of the page around each hit
    (about 600 characters), one notice dict per hit, hits within 600 characters of each other kept once."""
    flat = clean_ws(text)
    out, last = [], -1000
    for m in TEN_POWER.finditer(flat):
        if m.start() - last < 600 or "TABLE OF CONTENTS" in flat[max(0, m.start() - 200):m.end() + 200]:
            continue
        last = m.start()
        win = flat[max(0, m.start() - 250):m.end() + 350]
        out.append({"number": f"TEN {issue} #{len(out) + 1}", "kind": "TEN", "title": win[200:300].strip() or win[:100], "link": url, "date": issue, "published": issue,
                    "comments_due": "", "text": win, "permit": "", "docs": [{"name": f"Environmental Notice {issue}", "url": url}]})
    return out


def parse_echo(payload):
    out = []
    for f in ((payload or {}).get("Results") or {}).get("Facilities") or []:
        out.append({"name": clean_ws(f.get("AIRName")), "street": clean_ws(f.get("AIRStreet")), "city": clean_ws(f.get("AIRCity")).title(),
                    "county": clean_ws(f.get("AIRCounty")), "status": f.get("AIRStatus", ""), "naics": f.get("AIRNAICS", ""),
                    "ids": (f.get("AIRIDs") or "").split(), "registry_id": f.get("RegistryID", "") or f.get("AIRRegistryID", "")})
    return out


# ------------------------------------------------------------ live readers ---

def read_notices():
    page = get(NOTICES, timeout=180)
    return parse_notices(page.text) if page.status == "200" and page.text else []


def read_cdx(since_year):
    for i in range(3):
        try:
            r = requests.get(CDX, params={"url": "health.hawaii.gov/cab/files/", "matchType": "prefix", "output": "json", "fl": "timestamp,original",
                                          "filter": "original:.*Admin.*", "collapse": "urlkey", "limit": 1000}, timeout=180)
            if r.status_code == 200:
                return parse_cdx(r.json(), since_year)
        except (requests.RequestException, ValueError):
            pass
        time.sleep(8 * (i + 1))
    report_failure(CDX, "000", "Wayback list of CAB Administrative Records failed three times")
    return []


def read_ten(since, cache, max_issues=80):
    notes = []
    for issue, url in ten_urls(since)[-max_issues:]:
        path = cache / f"{issue}-TEN.pdf"
        if not path.exists():
            r = fetch(url, tries=1, timeout=240)
            if not r or r.content[:4] != b"%PDF":
                continue
            path.write_bytes(r.content)
            log_download(path, url, "harvest_permits: Environmental Notice issue")
        text = lib.pdf_text(path)
        t = path.with_suffix(".txt")
        t.write_text(text, encoding="utf-8")
        log_download(t, url, "harvest_permits: text of the saved issue")
        notes += parse_ten(text, issue, url)
    return notes


def read_echo():
    r = fetch(ECHO + "air_rest_services.get_facilities", params={"output": "JSON", "p_st": "HI", "p_sic": "4911", "p_act": "Y"})
    if not r:
        return None
    res = r.json().get("Results") or {}
    qid, total = res.get("QueryID"), int(res.get("QueryRows") or 0)
    out, page = [], 1
    while len(out) < total and page <= 3:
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


def get_pdf(url, path):
    if not path.exists():
        r = fetch(url, timeout=240)
        if not r or r.content[:4] != b"%PDF":
            return "not read", ""
        path.write_bytes(r.content)
        log_download(path, url, "harvest_permits: CAB document")
    text = lib.pdf_text(path)
    t = path.with_suffix(".txt")
    t.write_text(text, encoding="utf-8")
    log_download(t, url, "harvest_permits: text of the saved PDF")
    return ("read" if text.strip() else "saved, no text layer"), text


def notice_docs(n, folder, limit):
    out = []
    for i, d in enumerate(n["docs"][:limit]):
        state, text = get_pdf(d["url"], folder / f"{lib.slug(n['number'])}_{i}.pdf")
        out.append({"name": d["name"], "url": d["url"], "state": state, "text": text[:4000],
                    "facts": {"sizes": pick(text, SIZE, 8), "equipment": pick(text, ENGINE_WORDS, 8)} if text else {}})
    return out


# --------------------------------------------------------------- matching ---

def plant_of(n):
    blob = f"{n['title']} {n['text']}"
    for pid, p in PLANTS.items():
        if re.search(p["rx"], blob, re.I):
            return pid
    return ""


def is_power(n):
    blob = f"{n['title']} {n['text']}"
    return bool(POWER_TEXT.search(blob)) and not NOT_POWER.search(blob[:300])


def facility_name(n):
    m = re.search(r"(?:for (?:Initial Permit|Renewal|Minor Modification|Significant Modification)[^.]*\.\s*)([^.]{4,80})\.", n["text"])
    return (clean_ws(m.group(1)) if m else n["title"])[:90]


def contract_facility(n, docs=()):
    blob = f"{n['title']} {n['text']}"
    city = (re.search(r"(?:Location|Located At):[^.]*?,\s*([A-Z][A-Za-z ʻ‘']+?),\s*Island", blob) or [None, ""])[1]
    island = (re.search(r"Island of ([A-Z][a-z]+)", blob) or [None, ""])[1]
    county = {"Oahu": "Honolulu", "Maui": "Maui", "Hawaii": "Hawaii", "Kauai": "Kauai"}.get(island, "")
    codes = ["data center"] if DC_TEXT.search(blob) else []
    return {"key": n["number"], "name": facility_name(n), "source": "Hawaii DOH Clean Air Branch" if n["kind"] != "TEN" else "Environmental Notice",
            "company": "", "county": county, "city": city, "address": "", "codes": codes,
            "permits": [{"number": n["permit"] or n["number"], "type": n["title"][:80], "status": f"comments due {n['comments_due']}" if n["comments_due"] else "see document"}],
            "docs": [{"name": d["name"], "url": d["url"], "date": n["published"]} for d in docs] or [{"name": n["title"][:80], "url": n["link"], "date": n["published"]}],
            "activities": [], "notice": n["number"], "equipment": n["text"][:400]}


def write_index(path, plant, notes, echo):
    L = [f"# Hawaii air permit notices and environmental notices for {plant['name']} ({plant['id']})", "",
         "Sources: Clean Air Branch public notices and Administrative Records (open notices, and older records found through the Wayback list), "
         "the Environmental Notice bulletin, and EPA ECHO (cross-check). Issued covered source permits are not posted in a searchable form "
         "(see scopes/us-hi/coverage.json). Every address below is citable as it stands.", "",
         f"Harvested: {time.strftime('%Y-%m-%d %H:%M %Z')}", "",
         f"GEM status: {plant['status'] or 'not shown'}. City in GEM: {plant['city'] or 'blank'}. County in GEM: {plant['county'] or 'blank'}.", ""]
    if not notes and not echo:
        L += ["No notice or ECHO row matched this plant by name. That does not mean it has no permit: the notices cover only applications that went to "
              "public comment and bulletin entries. Check _unmatched.md by site, and ask the Clean Air Branch for the plant's covered source permit.", ""]
    for n in notes:
        L.append(f"- {n['kind']} {n['number']}, {n['published'] or 'date not shown'}, comments due {n['comments_due'] or 'not shown'}: {n['title']}. {n['text'][:500]} {n['link']}")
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
        elif n["kind"] == "TEN" and is_power(n) or n["kind"] != "TEN" and (is_power(n) or n.get("archived")):
            unmatched.append(n)
    budget = max_doc_notices
    doc_by_notice = {}
    ordered = [x for v in by_plant.values() for x in v if x["docs"]] + \
        sorted([x for x in unmatched if x["docs"] and x["kind"] != "TEN"], key=lambda x: not DC_TEXT.search(x["title"] + x["text"]))
    for n in ordered:
        if budget <= 0 or not docs:
            break
        doc_by_notice[n["number"]] = fetch_docs(n, out_dir / "docs", docs)
        n["docs_read"] = doc_by_notice[n["number"]]
        if n.get("archived"):  # an archived record has no text until its PDF is read
            n["text"] = clean_ws(" ".join(d.get("text", "")[:600] for d in n["docs_read"]))[:1200]
        budget -= 1
    # an archived record that read as a power source joins its plant or stays in the unmatched list
    for n in list(unmatched):
        if n.get("archived") and n["text"]:
            pid = plant_of(n)
            if pid in by_plant:
                by_plant[pid].append(n)
                unmatched.remove(n)
            elif not is_power(n):
                unmatched.remove(n)
    echo_by = {p["id"]: [e for e in echo if re.search(PLANTS.get(p["id"], {"rx": "(?!)"})["rx"], e["name"], re.I)] for p in plants}
    echo_names = {e["name"] for v in echo_by.values() for e in v}
    echo_only = [e for e in echo if e["name"] not in echo_names]
    index = {"harvested": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "notices": len(notices), "echo_rows": len(echo), "plants": {}}
    matched_out = []
    for p in plants:
        write_index(out_dir / f"{p['id']}.md", p, by_plant[p["id"]], echo_by[p["id"]])
        matched_out += [contract_facility(n, doc_by_notice.get(n["number"], [])) for n in by_plant[p["id"]]]
        index["plants"][p["id"]] = {"name": p["name"], "notices": [n["number"] for n in by_plant[p["id"]]], "echo": [e["name"] for e in echo_by[p["id"]]]}
    L = ["# Hawaii notices that look like power, engine or data center sites but match no GEM plant in this batch", "",
         "Each may be an engine fleet at a data center or another site, a plant GEM lacks, or not a power plant at all. Check engines or turbines of "
         "50 MW or more in total (generating capacity only; emergency generators count only when the fleet sums to the threshold).", ""]
    for n in unmatched:
        L += [f"## {facility_name(n)} ({n['number']})", f"- {n['kind']}, {n['published'] or 'date not shown'}, comments due {n['comments_due'] or 'not shown'}: "
              f"{n['title']}. {n['text'][:600]} {n['link']}"]
        for d in doc_by_notice.get(n["number"], []):
            L.append(f"- Document ({d['state']}): {d['name']}, {d['url']}")
        L.append("")
    L += ["## ECHO electric power facilities (cross-check) matching no plant above", ""]
    L += [f"- {e['name']}, {e['street']}, {e['city']}, {e['county']} County, NAICS {e['naics']}, IDs {', '.join(e['ids'])}" for e in echo_only] or ["None."]
    (out_dir / "_unmatched.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    N = ["# Hawaii air permit notices, Administrative Records and Environmental Notice entries since the window opened", "",
         f"Reference: the Greenhouse Gas permits page lists the 2020 covered source permit changes that cap emissions at the large fuel burners: {GHG_PAGE}", ""]
    N += [f"- {n['kind']} {n['number']}, {n['published'] or 'date not shown'}, comments due {n['comments_due'] or 'not shown'}: {n['title']}. {n['text'][:300]} {n['link']}"
          for n in notices if n["kind"] != "TEN" or is_power(n)] or ["None."]
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index["unmatched"] = [n["number"] for n in unmatched]
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    unmatched_out = [contract_facility(n, doc_by_notice.get(n["number"], [])) for n in unmatched]
    unmatched_out += [{"key": f"echo-{e['ids'][0] if e['ids'] else lib.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "company": "", "county": e["county"],
                       "city": e["city"], "address": e["street"], "codes": [e["naics"]] if e["naics"] else [], "permits": [], "docs": [], "activities": []}
                      for e in echo_only]
    lib.write_facilities(hv_dir, matched_out, unmatched_out, "Hawaii DOH Clean Air Branch public notices and Administrative Records, Environmental Notice and EPA ECHO",
                         {"plants": index["plants"], "notices": [{k: n[k] for k in ("number", "title", "published", "comments_due", "link", "permit")} for n in notices]})
    S = [f"# Hawaii air permit harvest, {stamp}", "",
         f"Notices and bulletin entries: {len(notices)}. ECHO rows: {len(echo)}. Plants: {len(plants)}. Unmatched power-like entries: {len(unmatched)}.", ""]
    for p in plants:
        S.append(f"- {p['name']} ({p['id']}): {len(by_plant[p['id']])} entries, {len(echo_by[p['id']])} ECHO rows")
    (hv_dir / "air_permits.md").write_text("\n".join(S) + "\n", encoding="utf-8")
    return index


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="read notices and bulletin issues on or after this date")
    ap.add_argument("--docs", type=int, default=3, help="documents read per notice")
    ap.add_argument("--max-doc-notices", type=int, default=40, help="notices whose documents are downloaded")
    ap.add_argument("--no-ten", action="store_true", help="skip the Environmental Notice issues")
    args = ap.parse_args()
    out_dir = harvest_out(args.scope)
    hv_dir = REPO / "batches" / args.scope / "harvest"
    plants = lib.load_plants(STATE)
    cache = REPO / "scopes" / args.scope / "work" / "ten"
    cache.mkdir(parents=True, exist_ok=True)
    notices = read_notices()
    log(f"open public notices: {len(notices)}")
    open_numbers = {n["number"] for n in notices}
    archived = [admin_notice(r) for r in read_cdx(int(args.since[:4]))]
    notices += [a for a in archived if a["number"] not in open_numbers]
    log(f"archived Administrative Records since {args.since[:4]}: {len(archived)}")
    if not args.no_ten:
        ten = read_ten(args.since, cache)
        log(f"Environmental Notice entries naming power: {len(ten)}")
        notices += ten
    echo = read_echo() or []
    (REPO / "scopes" / args.scope / "work").mkdir(parents=True, exist_ok=True)
    saved = REPO / "scopes" / args.scope / "work" / "notices.json"
    saved.write_text(json.dumps(notices), encoding="utf-8")
    log_download(saved, NOTICES, "harvest_permits: saved notice list")
    index = run(notices, echo, plants, out_dir, hv_dir, docs=args.docs, max_doc_notices=args.max_doc_notices)
    log(f"done: {len(index['unmatched'])} unmatched power-like entries")


if __name__ == "__main__":
    main()
