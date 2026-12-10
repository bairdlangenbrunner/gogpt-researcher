"""
Harvest Utah Public Service Commission (PSC) electric dockets on generation before a research sweep.
(The file name keeps the `build_state_brief.py --harvest` contract.)

psc.utah.gov is a WordPress site behind Cloudflare. Plain curl answers 403; fetch.py's ladder (harvest_lib.get)
answers 200. What was proven (2026-12-01):

  1. Docket list: https://psc.utah.gov/wp-json/wp/v2/posts?per_page=100&page=N&after=<date>&_fields=id,date,slug,link,title,content
     One post per docket. The title is only "Docket No: 26-035-50"; content.rendered holds the caption in
     its first <h2> and a table of filing date, description and a link. fetch_page gives no headers, so paging stops on a short page or a 400 (about 500 posts for 2025 on, all
     utilities and telecoms; a page of 100 answers 504 on page 2, so the harvester reads 40 at a time). A `search=` term narrows it.
  2. Documents: the links in the table go to https://pscdocs.utah.gov/electric/<yy>docs/<docket digits>/<file>.pdf.
     The pscdocs.utah.gov root is a stub; the PDF paths answer with the file (%PDF).
  3. Electric dockets are the ones numbered NN-035-NN (Rocky Mountain Power) and NN-NNN-NN for other electric
     filers (UAMPS 23-2xxx style numbers are telecoms and water; the caption decides).

Steps: (1) list every docket post from --from-year; (2) keep the ones whose caption names generation, a
certificate, a power purchase agreement, a resource plan, a large load or data center contract, an
acquisition, or names a GEM Utah plant or a lead from harvest_permits.LEADS; (3) search each lead name too;
(4) for each key docket download the filings whose description reads like an application, testimony, order,
report or agreement, and extract the plant facts with pdftotext -layout; (5) match dockets to plants.

Output: batches/<batch>/harvest/psc_dockets.json (read by build_state_brief.py --harvest) and psc_dockets.md.
Documents are saved in scopes/us-ut/work/psc/<docket>/ (not committed) and logged with log_download.

Usage (from the repo root):
    python scopes/us-ut/harvest_psc.py                  # full harvest
    python scopes/us-ut/harvest_psc.py --dry-run        # list and classify dockets, download nothing, write nothing
    python scopes/us-ut/harvest_psc.py --only 26-035-50 # only the named dockets
    python scopes/us-ut/harvest_psc.py --limit 5        # read the filings of 5 key dockets only
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, urljoin

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, clean_ws, docket_cache, get, log_download,  # noqa: E402
                         merge_facts, report_failure, sentences, wayback_url)
from paths import load_scope_module  # noqa: E402

SITE = "https://psc.utah.gov"
API = SITE + "/wp-json/wp/v2/posts"
FIELDS = "id,date,slug,link,title,content"
SCOPE = "us-ut"
WORK = docket_cache(SCOPE)
_hp = load_scope_module("us-ut", "harvest_permits")
LEADS = _hp.LEADS
KNOWN = _hp.KNOWN

# Dockets read whatever the captions say (plan.md, PSC bullet).
ALWAYS = ["26-035-50"]
OWNERS = ["Rocky Mountain Power", "PacifiCorp", "Utah Associated Municipal Power", "UAMPS", "Intermountain Power",
          "Deseret", "Kennecott", "Rio Tinto", "Murray City", "Heber Light"]
GEN = re.compile(r"generat|power plant|power purchase|\bppa\b|certificate of convenience|resource (plan|procurement|solicitation)|"
                 r"\birp\b|integrated resource|large load|data ?cent|hyperscal|natural gas|combustion|turbine|peaking|"
                 r"cogeneration|qualifying facilit|\bqf\b|acquisition of|battery|energy storage|retire|"
                 r"significant energy resource|electric service agreement|special contract|tariff schedule 34|schedule 32", re.I)
ELEC_NUM = re.compile(r"^\d{2}-(035|[0-9]{3})-[A-Z]?\d{1,3}$")
DOCKET_NO = re.compile(r"Docket\s*No\.?:?\s*(\d{2}-\d{3,4}-[A-Z]?\d{1,3})", re.I)
DOC_KIND = [
    ("order", re.compile(r"\border\b|report and order|approval letter", re.I)),
    ("application", re.compile(r"application|request for|petition|filing in compliance|agreement|contract|notice of", re.I)),
    ("testimony", re.compile(r"testimony|exhibit|affidavit|direct|rebuttal|surrebuttal", re.I)),
    ("report", re.compile(r"report|analysis|study|plan\b|memorandum|comments", re.I)),
]
FACT_JUNK = re.compile(r"\bQ\.|\bA\.\s|Page \d+ of|^\s*\d+\s*$")
EQUIP = re.compile(r"turbine|engine|generat|boiler|combined cycle|simple cycle|peaking|unit|facility|plant", re.I)
PLACE = re.compile(r"county|city of|town of|located|site|address|near ", re.I)
LOCATION = re.compile(r"\blocated\b|\bsite\b|county", re.I)
TECH = re.compile(r"combined[- ]cycle|simple[- ]cycle|reciprocating engine|natural gas|combustion turbine|battery|solar|wind|"
                  r"waste heat|fuel cell", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|online|operational|begin operation|come online", re.I)
RETIRE = re.compile(r"retire|retirement|closure|cease operation", re.I)
OWNER = re.compile(r"owned by|owner|applicant|developer|acquire", re.I)
COST = re.compile(r"\$\s?[\d,.]+\s*(million|billion|M|B)?", re.I)
COST_CUE = re.compile(r"cost|price|capital|invest|purchase", re.I)
LATLON = re.compile(r"(-?\d{2}\.\d{3,})\s*[,;]\s*(-?1[01]\d\.\d{3,})")


def log(msg):
    print(msg, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- parse ---

def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")))


def parse_post(post, base=SITE):
    """One REST post to a docket record, or None when the title carries no docket number."""
    title = text_of((post.get("title") or {}).get("rendered"))
    m = DOCKET_NO.search(title)
    if not m:
        return None
    docket = m.group(1)
    body = (post.get("content") or {}).get("rendered") or ""
    h2 = re.search(r"<h[1-3][^>]*>(.*?)</h[1-3]>", body, re.S | re.I)
    caption = text_of(h2.group(1)) if h2 else clean_ws(title[m.end():].lstrip(" :-"))
    filings = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S | re.I)
        link = re.search(r'href="([^"]+)"', row)
        if len(cells) < 2:
            continue
        date, desc = text_of(cells[0]), text_of(cells[1])
        if not re.search(r"\d", date) or not desc:
            continue
        filings.append({"date": us_date(date), "title": desc[:300], "url": urljoin(base, html.unescape(link.group(1))) if link else ""})
    return {"docket": docket, "title": caption or title, "filed": (post.get("date") or "")[:10], "url": post.get("link") or "",
            "post_id": post.get("id"), "filings": filings}


def us_date(s):
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s or "")
    if m:
        y = int(m.group(3))
        return f"{y + 2000 if y < 100 else y:04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"([A-Z][a-z]+)\.? (\d{1,2}), (20\d\d)", s or "")
    if m:
        try:
            return dt.datetime.strptime(f"{m.group(1)[:3]} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
        except ValueError:
            pass
    return s or ""


def docket_year(docket):
    return 2000 + int(docket[:2])


def utility_of(docket, title):
    if "-035-" in docket or re.search(r"rocky mountain power|pacificorp", title, re.I):
        return "Rocky Mountain Power (PacifiCorp)"
    m = re.search(r"(?:Request|Application|Petition|Notice)(?: of| by)\s+(.+?)(?: for | to |,| - |$)", title)
    return clean_ws(m.group(1))[:80] if m else ""


# ------------------------------------------------------------ classify ---

def name_terms(name):
    words = [w for w in re.findall(r"[A-Za-z]{4,}", name) if w.lower() not in _hp.GENERIC]
    return [re.escape(name.lower())] + ([r"\b" + re.escape(words[0].lower()) + r"\b"] if words else [])


def classify(d, plants, leads=None, owners=OWNERS, always=ALWAYS):
    """(relevant, key, reasons, matched_plant_ids, matched_lead_keys)."""
    leads = LEADS if leads is None else leads
    text = (d["title"] or "").lower()
    reasons, mp, ml = [], [], []
    if d["docket"] in always:
        reasons.append("on the hand list")
    for p in plants:
        k = next((k for k in KNOWN if re.search(k["plant"], p["name"], re.I)), None)
        pats = (k["names"] if k else []) + [t for t in p["terms"][:1]]
        if any(re.search(x, text) for x in pats):
            mp.append(p["id"])
    if mp:
        reasons.append("names a GEM plant")
    for ld in leads:
        if any(re.search(x, text) for x in ld["names"] if len(x) > 6 or ld["key"] in ("qts", "nsa")):
            if ld["key"] in ("pacificorp-cc", "veyo") and not GEN.search(text):
                continue
            ml.append(ld["key"])
    if ml:
        reasons.append("names a lead")
    gen = bool(GEN.search(text))
    if gen:
        reasons.append("caption is about generation or a large load")
    owner = any(o.lower() in text for o in owners)
    if owner and not gen:
        reasons.append("names an owner")
    relevant = bool(reasons)
    key = bool(mp or ml or gen or d["docket"] in always)
    if re.search(r"dominion energy utah|questar|utah natural gas tariff|natural gas service", text):
        key = relevant = False
    # Rate cases, tariff filings and other housekeeping never read.
    if key and re.search(r"price list|tariff approval|\bt\d+\b|general rate case|rate design|net metering|depreciation|"
                         r"communications and outreach|telecom|eligible telecommunications", text) and not (mp or ml) \
            and d["docket"] not in always:
        key = False
    return relevant, key, reasons, mp, ml


def doc_kind(title):
    for kind, rx in DOC_KIND:
        if rx.search(title):
            return kind
    return "other"


def pick_docs(filings, cap):
    """The filings worth reading: orders first, then applications and testimony, then reports; PDFs only."""
    order = {"order": 0, "application": 1, "testimony": 2, "report": 3, "other": 4}
    seen, picked = set(), []
    for f in sorted(filings, key=lambda f: (order[doc_kind(f["title"])], f["date"])):
        u = f.get("url") or ""
        if not re.search(r"\.pdf($|\?)", u, re.I) or u in seen:
            continue
        seen.add(u)
        picked.append({**f, "kind": doc_kind(f["title"])})
        if len(picked) >= cap:
            break
    return picked


def pick(text, rx, limit, lo=20, hi=420, need=None):
    out = []
    for s in sentences(text):
        if rx.search(s) and lo < len(s) < hi and s not in out and not FACT_JUNK.search(s) and (need is None or need.search(s)):
            out.append(s)
            if len(out) >= limit:
                break
    return out


def doc_facts(text):
    yr = r"(?:.*\b20[2-5]\d\b|\b20[2-5]\d\b.*)"
    return {
        "technology": sorted({m.group(0).lower() for m in TECH.finditer(text)})[:8],
        "equipment_maker_model": pick(text, DOCKET_MAKER, 8, need=re.compile(r"\b[A-Z]{2,}\b|\d")),
        "megawatts": pick(text, DOCKET_SIZE, 10),
        "in_service": pick(text, re.compile(f"({INSERVICE.pattern}){yr}", re.I), 6, need=EQUIP),
        "retirement": pick(text, re.compile(f"({RETIRE.pattern}){yr}", re.I), 8, need=EQUIP),
        "location": pick(text, LOCATION, 6, need=PLACE),
        "cost": pick(text, COST, 6, need=COST_CUE),
        "owner": pick(text, OWNER, 4, need=re.compile(r"\b(LLC|Inc\.?|Company|Corporation|Cooperative|Energy|Power|Electric)\b")),
        "coords": [f"{a}, {b}" for a, b in LATLON.findall(text)][:3],
    }


def pdf_text(path):
    t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if len(t.strip()) < 300:
        try:
            import fetch
            ocr = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            ocr = ""
        if len(ocr.strip()) > len(t.strip()):
            t = ocr
    return t


def is_pdf(data):
    return bytes(data[:5]) == b"%PDF-"


# ---------------------------------------------------------------- fetch ---

class Psc:
    """The PSC's WordPress REST API and its pscdocs.utah.gov documents, through fetch.py's ladder."""

    def posts(self, from_date, search=None, per_page=40, max_pages=30):
        """Every docket post dated from_date on (or matching search). (posts, complete).
        fetch_page gives no headers, so paging stops on a short page or on WordPress's 400 past the last page."""
        out = []
        for page in range(1, max_pages + 1):
            url = f"{API}?per_page={per_page}&page={page}&_fields={FIELDS}"
            url += f"&after={from_date}T00:00:00" if from_date else ""
            url += f"&search={quote(search)}" if search else ""
            r = None
            for i in range(3):
                r = get(url)
                if str(r.status) == "200" and r.text.lstrip().startswith("["):
                    break
                if str(r.status) == "400" and page > 1:
                    return out, True
                time.sleep(4 * (i + 1))
            if str(r.status) != "200" or not r.text.lstrip().startswith("["):
                report_failure(url, r.status, "psc docket list")
                return out, False
            try:
                rows = json.loads(r.text)
            except ValueError:
                report_failure(url, r.status, "psc docket list not JSON")
                return out, False
            out += rows
            if len(rows) < per_page:
                return out, True
            time.sleep(0.4)
        return out, False

    def download(self, url, dest, max_bytes):
        """Save a PDF. (ok, address it was read from). Plain requests first (pscdocs.utah.gov answers it), then
        fetch.py's ladder (text only), then a Wayback copy."""
        try:
            r = requests.get(url, headers={"User-Agent": CHROME_UA}, timeout=180)
            if r.status_code == 200 and is_pdf(r.content) and len(r.content) <= max_bytes:
                dest.write_bytes(r.content)
                log_download(dest, url, "us-ut harvest_psc")
                return True, url
        except requests.RequestException:
            pass
        for src in (url, wayback_url(url)):
            if not src:
                continue
            r = get(src, timeout=180)
            if str(r.status) == "200" and r.is_pdf and r.text.strip():
                dest.with_suffix(".txt").write_text(r.text)
                log_download(dest.with_suffix(".txt"), src, "us-ut harvest_psc (text)")
                return True, src
        report_failure(url, "no PDF", "psc document")
        return False, url


# ----------------------------------------------------------------- read ---

def read_docket(psc, d, cap, max_bytes):
    folder = WORK / d["docket"]
    folder.mkdir(parents=True, exist_ok=True)
    docs, parts = [], []
    for i, f in enumerate(pick_docs(d["filings"], cap)):
        raw = folder / f"{i:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', f['title'])[:40]}.pdf"
        txt = raw.with_suffix(".txt")
        text = txt.read_text(errors="replace") if txt.exists() else ""
        read_from = f["url"]
        if not text:
            ok = raw.exists() and is_pdf(raw.read_bytes()[:5])
            if not ok:
                ok, read_from = psc.download(f["url"], raw, max_bytes)
            if ok and raw.exists():
                text = pdf_text(raw)
                if text.strip():
                    txt.write_text(text)
                    log_download(txt, read_from, "us-ut harvest_psc (text)")
            elif ok and txt.exists():
                text = txt.read_text(errors="replace")
        out = {"title": f["title"][:200], "kind": f["kind"], "date": f["date"], "url": f["url"], "read_from": read_from,
               "saved": str(txt.relative_to(REPO)) if text.strip() else "", "read": len(text.strip()) >= 300}
        if out["read"]:
            out["facts"] = doc_facts(text)
            parts.append(out["facts"])
        docs.append(out)
        time.sleep(0.3)
    return docs, merge_facts(parts)


# ---------------------------------------------------------------- plants ---

def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Utah"]
    return [{"id": pid, "name": rows.iloc[0]["Plant name"], "terms": name_terms(rows.iloc[0]["Plant name"]),
             "statuses": sorted(set(rows["Status"].astype(str)))} for pid, rows in df.groupby("GEM location ID", sort=False)]


def build_dockets(posts, plants, from_year, only=None):
    """Classified docket records (one per docket number) from REST posts."""
    by_num = {}
    for post in posts:
        d = parse_post(post)
        if not d or docket_year(d["docket"]) < from_year and not (only and d["docket"] in only):
            continue
        if only and d["docket"] not in only:
            continue
        if d["docket"] in by_num:
            by_num[d["docket"]]["filings"] += [f for f in d["filings"] if f not in by_num[d["docket"]]["filings"]]
            continue
        relevant, key, reasons, mp, ml = classify(d, plants)
        if only:
            relevant = key = True
            reasons = reasons or ["named on the command line"]
        if not relevant:
            continue
        d.update({"utility": utility_of(d["docket"], d["title"]), "relevant": relevant, "key": key, "reasons": reasons,
                  "leads": ml, "_plants": mp, "status": "", "documents": [], "facts": {}, "documents_listed": len(d["filings"])})
        by_num[d["docket"]] = d
    return list(by_num.values())


def match_all(plants, dockets):
    by_plant = {p["id"]: [] for p in plants}
    matched = set()
    for d in dockets:
        d["matched"] = []
        for p in plants:
            if p["id"] in d.get("_plants", []):
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": "the docket caption names the plant"})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def docket_block(d, full=True):
    L = [f"- **{d['docket']}**, {d.get('utility') or 'applicant not shown'}: {(d.get('title') or 'title not read')[:300]}",
         f"  - opened {d.get('filed') or 'unknown'}; {d.get('documents_listed', 0)} filings listed; link {d['url']}"]
    if d.get("leads"):
        L.append("  - Leads named: " + ", ".join(d["leads"]))
    if full and d.get("facts"):
        f = d["facts"]
        for k, label in [("technology", "Technology"), ("megawatts", "Megawatts"), ("equipment_maker_model", "Equipment"),
                         ("in_service", "In service"), ("retirement", "Retirements"), ("location", "Location"),
                         ("coords", "Coordinates")]:
            if f.get(k):
                L.append(f"  - {label}: " + " | ".join(f[k][:4]))
    for doc in d.get("documents", []):
        L.append(f"  - {'read' if doc.get('read') else 'not read'}: {doc['title'][:100]} ({doc['kind']}, {doc['date']}): {doc['url']}")
    return L


def write_outputs(out_dir, plants, dockets, by_plant, matched, sources, today, from_year):
    out_dir.mkdir(parents=True, exist_ok=True)
    slim = [{k: v for k, v in d.items() if not k.startswith("_") and k != "filings"} for d in dockets]
    unmatched = [d for d in dockets if d.get("key") and d["docket"] not in matched]
    data = {"generated": today, "from_year": from_year, "sources": sources, "dockets": slim, "fulltext": {},
            "by_plant": by_plant, "unmatched_generation": [d["docket"] for d in unmatched]}
    (out_dir / "psc_dockets.json").write_text(json.dumps(data, indent=1, default=str))
    by_id = {d["docket"]: d for d in dockets}
    L = [f"# Utah Public Service Commission dockets on generation ({today})", "",
         f"Dockets from {from_year} on. A pscdocs.utah.gov document address is a stable public link and can be cited. "
         "Copies of documents read are in scopes/us-ut/work/psc/ and are not committed.", "", "## Sources", ""]
    L += [f"- {s['name']}: {s['how']} ({s['url']})" for s in sources]
    L += ["", "## Matched to GEM plants", ""]
    for p in plants:
        L += [f"### {p['name']} ({p['id']})", ""]
        ids = by_plant.get(p["id"], [])
        if not ids:
            L += ["No docket matched.", ""]
            continue
        for k in ids:
            L += docket_block(by_id[k])
        L.append("")
    L += ["## Key dockets that match no GEM plant (leads, possible new plants, uprates or retirements)", ""]
    for d in sorted(unmatched, key=lambda x: x["docket"]):
        L += docket_block(d)
    L += ["", "## Other relevant dockets (not read)", ""]
    for d in sorted((d for d in dockets if d.get("relevant") and not d.get("key")), key=lambda x: x["docket"]):
        L += docket_block(d, full=False)
    (out_dir / "psc_dockets.md").write_text("\n".join(L) + "\n")
    return unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--from-year", type=int, default=2023)
    ap.add_argument("--batch", default="us-ut")
    ap.add_argument("--only", help="comma-separated docket numbers")
    ap.add_argument("--limit", type=int, help="read the filings of this many key dockets only")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--docs-per-docket", type=int, default=10)
    ap.add_argument("--max-mb", type=float, default=80)
    ap.add_argument("--no-search", action="store_true", help="skip the per-lead search calls")
    a = ap.parse_args()
    out_dir = REPO / "batches" / a.batch / "harvest"
    plants = load_plants()
    only = {x.strip() for x in a.only.split(",") if x.strip()} if a.only else None
    psc = Psc()
    posts, ok = psc.posts(f"{a.from_year}-01-01")
    log(f"{len(posts)} docket posts from {a.from_year}" + ("" if ok else " (the list stopped early)"))
    terms = set(ALWAYS) | (only or set())
    if not a.no_search and not only:
        terms |= {ld["name"].split("(")[0].strip() for ld in LEADS if ld["key"] not in ("pacificorp-cc", "atlas")}
    for t in sorted(terms):
        extra, _ = psc.posts("", search=t, max_pages=1)
        posts += extra
    dockets = build_dockets(posts, plants, a.from_year, only)
    for d in dockets:
        if d["docket"] in ALWAYS:
            d["key"] = d["relevant"] = True
    log(f"{len(dockets)} relevant; {sum(1 for d in dockets if d['key'])} key")
    if a.dry_run:
        for d in dockets:
            print(f"{'KEY  ' if d['key'] else 'other'} {d['docket']} {d['title'][:110]}")
        return
    n = 0
    for d in dockets:
        if not d["key"] or (a.limit is not None and n >= a.limit):
            continue
        n += 1
        log(f"reading {d['docket']}: {d['title'][:90]}")
        d["documents"], d["facts"] = read_docket(psc, d, a.docs_per_docket, int(a.max_mb * 1e6))
    by_plant, matched = match_all(plants, dockets)
    sources = [{"name": "PSC docket posts (WordPress REST)", "url": API, "how": f"{len(posts)} posts from {a.from_year}"},
               {"name": "PSC filings (pscdocs.utah.gov)", "url": "https://pscdocs.utah.gov/electric/",
                "how": f"up to {a.docs_per_docket} filings read per key docket"}]
    unmatched = write_outputs(out_dir, plants, dockets, by_plant, matched, sources, dt.date.today().isoformat(), a.from_year)
    log(f"{len(matched)} dockets matched to plants; {len(unmatched)} key dockets unmatched; wrote {out_dir}")


if __name__ == "__main__":
    main()
