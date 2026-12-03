"""
Harvest Utah county, city and town planning, zoning, council and commission records before a sweep.

Utah data center and power sites are approved by the county commission, council, planning commission or
board of adjustment where they sit (rezonings, conditional and special use permits, development agreements,
tax increment and abatement items), and those records name generator fleets and peaking plants long before an
air permit exists. Two routes were proven on 2026-12-01 and neither needs a sign-in:

  pmn          The statewide Utah Public Notice Website (www.utah.gov/pmn), which every public body must post to
               (Utah Code 52-4-202). The search form posts to /pmn/search.html with a CSRF token from the page
               (_csrf hidden input) and searches the full agenda text (field `agenda`) and the title between two
               dates. It answers 25 rows a page (table browseResults-table; the pager's data-rel is the next
               startingRow). Each row links /pmn/sitemap/notice/<id>.html (the description is the agenda text) and
               its attached files at /pmn/files/<id>.pdf. This one route covers every county, city and town in the
               state, including the Millard, Juab, Iron, Tooele, Salt Lake, Utah and Box Elder bodies, so each
               lead name, GEM plant name and power word is searched statewide.
  agendacenter CivicPlus AgendaCenter sites (Cedar City, Saratoga Springs, Box Elder County, Nephi): a GET of
               /AgendaCenter/Search/ over the date range lists every agenda and minutes file. Every file is downloaded
               and read.
  civicclerk   Eagle Mountain City and Salt Lake County (checked 2026-12-02): the open OData API at
               <host>.api.civicclerk.com/v1/Events lists every meeting and its published files; the reader is the one
               scopes/us-ky/harvest_local.py proved. Eagle Mountain moved off AgendaCenter (its /AgendaCenter is a 404 on
               the city's WordPress site), and Grand County's AgendaCenter holds nothing after 2022, so Grand County is
               read only through the statewide notices.

The generic readers (the plain-request-then-fetch.py document download with OCR, the AgendaCenter parser, the page
lister) are the ones scopes/us-va/harvest_local.py proved; they are loaded from there, not copied.
Documents are saved under scopes/us-ut/work/local/<body>/ (not committed) and logged with log_download.
Bodies whose records are not posted anywhere reachable are listed for a person with the clerk's contact.
Nothing here stages a record.

Output, in batches/us-ut/harvest/: local_records.json and local_records.md (same contract as Virginia).

Usage (from the repo root):
    python scopes/us-ut/harvest_local.py                       # pmn and every AgendaCenter body since 2025
    python scopes/us-ut/harvest_local.py --only pmn --limit 20 # just the statewide search, read 20 documents
    python scopes/us-ut/harvest_local.py --dry-run             # list documents, read nothing
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import REPO, clean_ws, report_failure, sentences, tag_batch  # noqa: E402
from paths import load_scope_module, scope_work  # noqa: E402

_va = load_scope_module("us-va", "harvest_local")
_ky = load_scope_module("us-ky", "harvest_local")
_hp = load_scope_module("us-ut", "harvest_permits")
Net, doc, read, parse_agendacenter = _va.Net, _va.doc, _va.read, _va.parse_agendacenter
list_agendacenter = _va.list_agendacenter_va
text_of = _va.text_of

SCOPE = "us-ut"
OUT = REPO / "batches" / SCOPE / "harvest"
CSV = REPO / "scripts" / "gem_export_gogpt_scoped.csv"
PMN = "https://www.utah.gov/pmn"


def log(msg):
    print(f"[harvest-ut-local] {msg}", file=sys.stderr, flush=True)


def _ac(slug, name, county, host):
    return {"id": slug, "name": name, "county": county, "reader": "agendacenter", "site": f"https://{host}"}


def _civic(slug, name, county, host):
    return {"id": slug, "name": name, "county": county, "reader": "civicclerk", "site": f"https://{host}.portal.civicclerk.com",
            "api": f"https://{host}.api.civicclerk.com/v1"}


BODIES = [
    {"id": "pmn", "name": "Utah Public Notice Website (every public body in the state)", "county": "", "reader": "pmn", "site": PMN},
    _ac("cedar-city", "Cedar City", "Iron", "www.cedarcityut.gov"),
    _ac("saratoga-springs", "Saratoga Springs", "Utah", "www.saratogasprings-ut.gov"),
    _ac("box-elder", "Box Elder County", "Box Elder", "www.boxeldercountyut.gov"),
    _ac("nephi", "Nephi City", "Juab", "nephi.utah.gov"),
    _civic("eagle-mountain", "Eagle Mountain City", "Utah", "eaglemountainut"),
    _civic("salt-lake", "Salt Lake County (Council and Planning)", "Salt Lake", "saltlakecounty"),
]

# Bodies whose own site posts nothing reachable by script; pmn is still searched for them. A person asks the clerk.
NOT_POSTED = [
    {"id": "millard", "name": "Millard County Commission", "county": "Millard",
     "why": "millardcounty.gov has no AgendaCenter (404) and posts agendas as loose pages; only the notices on the statewide public notice website are read",
     "contact": "the Millard County Clerk in Fillmore"},
    {"id": "fillmore", "name": "Fillmore City", "county": "Millard",
     "why": "fillmorecity.org answers HTTP 521 (origin down behind Cloudflare) on every try; the statewide notices are read",
     "contact": "the Fillmore City Recorder"},
    {"id": "delta", "name": "Delta City", "county": "Millard",
     "why": "deltacity.net posts no agenda archive; the statewide notices are read", "contact": "the Delta City Recorder"},
    {"id": "juab", "name": "Juab County Commission", "county": "Juab",
     "why": "juabcounty.gov has no AgendaCenter; the statewide notices are read", "contact": "the Juab County Clerk in Nephi"},
    {"id": "iron", "name": "Iron County Commission", "county": "Iron",
     "why": "ironcountyut.gov uses a portal with no AgendaCenter; the statewide notices are read", "contact": "the Iron County Clerk"},
    {"id": "tooele", "name": "Tooele County Council", "county": "Tooele",
     "why": "the county site is unreachable from here (connection refused); the statewide notices are read", "contact": "the Tooele County Clerk"},
    {"id": "west-jordan", "name": "West Jordan City", "county": "Salt Lake",
     "why": "westjordan.utah.gov has no AgendaCenter (404); the statewide notices are read", "contact": "the West Jordan City Recorder"},
    {"id": "grand", "name": "Grand County Commission", "county": "Grand",
     "why": "the county AgendaCenter holds nothing after 2022 (checked 2026-12-02); the statewide notices are read",
     "contact": "the Grand County Clerk in Moab"},
    {"id": "utah-county", "name": "Utah County Commission", "county": "Utah",
     "why": "agendas sit behind a script portal (eScribe); the statewide notices are read", "contact": "the Utah County Clerk"},
]

LEADS = {
    "west-valley": r"west valley (generation|power)|west valley city.{0,40}(power|generat)",
    "millcreek": r"millcreek power|st\.? george.{0,40}(power|energy) (plant|project)",
    "granite-fortress": r"granite fortress",
    "nydig": r"nydig",
    "running-foxes": r"running foxes|grand central",
    "qts": r"\bqts\b",
    "stadion": r"stadion",
    "aligned": r"aligned (data|energy)",
    "databank": r"databank",
    "novva": r"novva",
    "joule": r"joule",
    "mosida": r"mosida|quicksilver",
    "creekstone": r"creekstone|gigasite",
    "stratos": r"stratos|westgen|hansel valley",
    "red-butte": r"red butte|brightnight",
    "fairfield": r"fairfield.{0,40}(power|generat|enyo)|enyo",
    "veyo": r"\bveyo\b|\buamps\b|utah associated municipal",
    "ipp": r"intermountain (power|generat)|\bipa\b",
    "atlas": r"atlas energy",
}
LEAD_TERMS = ["data center", "datacenter", "hyperscale", "generator", "natural gas", "power plant", "turbine", "microgrid",
              "behind the meter", "peaking", "energy campus", "Granite Fortress", "NYDIG", "Running Foxes", "Stadion", "QTS",
              "Joule", "Mosida", "Novva", "Creekstone", "Stratos", "Hansel Valley", "Red Butte", "BrightNight", "Enyo",
              "Veyo", "UAMPS", "Intermountain Power", "West Valley Generation", "Millcreek Power", "Atlas Energy"]
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|natural gas|"
                    r"turbine|peaking|peaker|microgrid|behind[- ]the[- ]meter|backup generator|generators?\b|megawatt|\bMW\b|"
                    r"hyperscale|cogeneration|energy campus|substation", re.I)
CONTEXT = re.compile(r"rezon|zone change|conditional use|special use|\bCUP\b|development agreement|annex|general plan amendment|"
                     r"variance|tax increment|abatement|site plan|subdivision|ordinance|moratorium|air quality|DAQ|air permit", re.I)


def norm_county(s):
    return re.sub(r"\s+county$", "", str(s or "").strip(), flags=re.I).title()


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Utah"]
    out = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        out.append({"id": pid, "name": str(r["Plant name"]), "county": norm_county(county) if isinstance(county, str) else "",
                    "statuses": sorted(set(rows["Status"].astype(str)))})
    return out


def plant_patterns(plants):
    """GEM plant id to name patterns: the hand list in harvest_permits.KNOWN, else the plant name without its plain words."""
    pats = {}
    for p in plants:
        k = next((k for k in _hp.KNOWN if re.search(k["plant"], p["name"], re.I)), None)
        if k and k["names"]:
            pats[p["id"]] = list(k["names"])
            continue
        n = re.sub(r"\s+", " ", re.sub(r"\b(power|station|plant|generating|generation|facility|energy|center|data|ut|utah|cogeneration)\b",
                                       " ", re.sub(r"[()]", " ", p["name"]), flags=re.I)).strip()
        if len(n) >= 5:
            pats[p["id"]] = [re.escape(n.lower())]
    return pats


# ------------------------------------------------------------------- pmn ---

def parse_pmn_results(text):
    """Rows of a pmn search answer: notice id, title, event date, public body, entity and attachments."""
    rows = []
    for tr in re.findall(r"<tr class=\"(?:on|off)\">(.*?)</tr>", text or "", re.S):
        m = re.search(r'href="/pmn/sitemap/notice/(\d+)\.html"[^>]*>(.*?)</a>', tr, re.S)
        if not m:
            continue
        tds = re.findall(r"<td>(.*?)</td>", tr, re.S)
        date = re.search(r"(20\d\d)/(\d\d)/(\d\d)", tds[1] if len(tds) > 1 else "")
        files = [{"url": PMN.replace("/pmn", "") + html.unescape(h) if h.startswith("/") else html.unescape(h), "label": text_of(lbl)}
                 for h, lbl in re.findall(r'<a href="([^"]+/pmn/files/[^"]+|/pmn/files/[^"]+)"[^>]*>(.*?)</a>', tr, re.S)]
        rows.append({"id": m.group(1), "title": text_of(m.group(2)),
                     "date": f"{date.group(1)}-{date.group(2)}-{date.group(3)}" if date else "",
                     "body": text_of(tds[2]) if len(tds) > 2 else "", "entity": text_of(tds[3]) if len(tds) > 3 else "", "files": files})
    return rows


def parse_notice_text(text):
    """The agenda text of a notice page (the Description/Agenda block)."""
    t = text_of(text or "")
    i = t.find("Description/Agenda")
    t = t[i + len("Description/Agenda"):] if i >= 0 else t
    j = t.find("Contact Information")
    return t[:j] if j > 200 else t[:8000]


def next_rows(text):
    return [int(x) for x in re.findall(r"data-rel='(\d+)'", text or "")]


class Pmn:
    def __init__(self, net):
        self.net = net
        self.token = ""

    def start(self):
        for i in range(3):
            try:
                r = self.net.s.get(PMN + "/search.html", timeout=60)
                m = re.search(r'name="_csrf" value="([^"]+)"', r.text)
                if r.status_code == 200 and m:
                    self.token = m.group(1)
                    return True
            except requests.RequestException:
                pass
            time.sleep(3 * (i + 1))
        report_failure(PMN + "/search.html", "no token", "pmn search page")
        return False

    def search(self, term, since, until, max_pages=8):
        """Every notice whose agenda text holds the term (25 a page)."""
        out, start = [], 0
        for _ in range(max_pages):
            data = {"searchType": "on", "entityName": "", "publicBodyName": "", "title": "", "agenda": term, "tags": "",
                    "startDate": since, "endDate": until, "deadlineDate": "", "createdDate": "", "sortColumn": "", "sortOrder": "",
                    "startingRow": str(start), "_csrf": self.token}
            text = None
            for i in range(3):
                try:
                    r = self.net.s.post(PMN + "/search.html", data=data, headers={"Referer": PMN + "/search.html"}, timeout=90)
                    if r.status_code == 200 and "browseResults" in r.text:
                        text = r.text
                        break
                except requests.RequestException:
                    pass
                time.sleep(3 * (i + 1))
            if text is None:
                report_failure(PMN + "/search.html", "failed", f"pmn search {term!r}")
                return out, False
            rows = parse_pmn_results(text)
            out += rows
            nxt = [n for n in next_rows(text) if n > start]
            if not rows or not nxt:
                break
            start = min(nxt)
            time.sleep(0.3)
        return out, True


def list_pmn(net, body, since, until, terms=(), **_):
    """One record per notice (its agenda text) and per attached file, for every search term. None when the site fails."""
    p = Pmn(net)
    if not p.start():
        return None
    seen, docs, ok_any = {}, [], False
    for term in terms:
        rows, ok = p.search(term, since, until)
        ok_any = ok_any or ok
        log(f"pmn {term!r}: {len(rows)} notices")
        for r in rows:
            e = seen.setdefault(r["id"], {**r, "terms": []})
            e["terms"].append(term)
    for e in seen.values():
        url = f"{PMN}/sitemap/notice/{e['id']}.html"
        item = f"{e['entity']} {e['body']}: {e['title']}"
        d = doc(body, url, f"{e['entity']} {e['body']}: {e['title']}", e["date"], "agenda", item)
        d["search_terms"] = e["terms"]
        d["entity"], d["public_body"] = e["entity"], e["body"]
        d["page"] = True
        docs.append(d)
        for f in e["files"]:
            fd = doc(body, f["url"], f"{e['entity']} {e['body']}: {f['label']}", e["date"], None, item)
            fd["search_terms"] = e["terms"]
            fd["entity"], fd["public_body"] = e["entity"], e["body"]
            docs.append(fd)
    return docs if ok_any else None


LISTERS = {"pmn": list_pmn, "agendacenter": list_agendacenter,
           "civicclerk": lambda net, body, since, until, **_: _ky.list_civicclerk(net, body, since, until)}


# ------------------------------------------------------------- findings ---

def findings(text, pats, county_plants):
    named, leads, keep = set(), set(), []
    for s in sentences(re.sub(r"[ \t]+", " ", text)):
        if len(s) < 15 or len(s) > 600:
            continue
        hit = False
        for pid, rx in pats.items():
            if any(re.search(r, s, re.I) for r in rx):
                named.add(pid)
                hit = True
        for lead, rx in LEADS.items():
            if re.search(rx, s, re.I):
                leads.add(lead)
                hit = True
        if (hit or STRONG.search(s)) and s not in keep:
            keep.append(s)
    return {"named": sorted(named), "leads": sorted(leads), "nearby": sorted(set(county_plants) - named) if keep and county_plants else [],
            "context": sorted({m.group(0).lower() for s in keep for m in CONTEXT.finditer(s)})[:8], "sentences": keep[:12]}


def write_outputs(out_dir, plants, bodies, records, since, today):
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    for i, r in enumerate(records):
        for pid in r["named"]:
            by_plant[pid].append(i)
    by_county = {}
    for p in plants:
        by_county.setdefault(p["county"], []).append(p["id"])
    not_posted = [{**n, "plants": by_county.get(n["county"], [])} for n in NOT_POSTED]
    (out_dir / "local_records.json").write_text(json.dumps({"generated": today, "since": since, "bodies": bodies, "records": records,
                                                            "by_plant": by_plant, "not_posted": not_posted}, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        who = f"{r.get('entity', '')} {r.get('public_body', '')}".strip() or bname.get(r["body"], r["body"])
        L = [f"- {who}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r.get("leads"):
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r.get("context"):
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        L += [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]
        return L

    L = [f"# Utah local planning and commission records ({today})", "",
         f"Notices, agendas, packets and minutes posted since {since}, searched for plant and developer names and for power and "
         "data center words. A record is a lead: open the document at its address and cite it there. Copies are in "
         "scopes/us-ut/work/local/ and are not committed.", "", "## Bodies read", ""]
    L += [f"- {b['name']} ({b.get('county') or 'statewide'}, {b['reader']}): {b['state']}" for b in bodies]
    L += ["", "## Records that name a GEM plant", ""]
    for p in plants:
        if by_plant[p["id"]]:
            L += [f"### {p['name']} ({p['id']}), {p['county'] or 'county blank'} County", ""]
            for i in by_plant[p["id"]]:
                L += line(records[i])
            L.append("")
    L += ["## Records that name a lead", ""]
    for r in records:
        if r["leads"] and not r["named"]:
            L += line(r)
    L += ["", "## Other power or data center mentions (check whether they are a new project)", ""]
    for r in records:
        if not r["leads"] and not r["named"] and r["sentences"]:
            L += line(r)
            if r["nearby"]:
                L.append(f"  - GEM plants in the same county: {', '.join(names[x] for x in r['nearby'])}")
    L += ["", "## Bodies whose own records a person opens (the statewide notices are still read)", ""]
    for n in not_posted:
        L.append(f"- {n['name']} ({n['county']}): {n['why']}. Who to ask: {n['contact']}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")


def read_page_text(net, d):
    """A pmn notice's agenda text, taken from its page."""
    p = net.page(d["url"])
    d["text"] = parse_notice_text(p) if p else ""
    return d["text"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2025-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default=SCOPE)
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=60)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--max-terms", type=int, default=0)
    a = ap.parse_args()
    tag_batch(SCOPE)
    until = (dt.date.today() + dt.timedelta(days=90)).isoformat()
    today = dt.date.today().isoformat()
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    plant_terms = sorted({re.sub(r"\s+(power station|power plant|generating station)$", "", p["name"], flags=re.I) for p in plants})
    terms = LEAD_TERMS + [t for t in plant_terms if len(t) >= 5 and not re.search(r"\d", t)]
    if a.max_terms:
        terms = terms[:a.max_terms]
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work(SCOPE) / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = (list_pmn(net, b, a.since, until, terms=terms) if b["reader"] == "pmn"
                else LISTERS[b["reader"]](net, b, a.since, today, terms=LEAD_TERMS[:12]))
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b["site"]
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs[:a.limit] if a.limit else docs
        n_read = 0
        for d in ([] if a.dry_run else todo):
            if d.pop("page", False):
                text = read_page_text(net, d)
                state = "text taken from the notice page"
                if text.strip():
                    d["state"] = state
                    n_read += 1
                    pdf = work / b["id"] / f"{d['url'].rsplit('/', 1)[-1]}.txt"
                    pdf.parent.mkdir(parents=True, exist_ok=True)
                    pdf.write_text(text)
                    from harvest_lib import log_download
                    log_download(pdf, d["url"], "us-ut harvest_local (pmn notice text)")
                    d["saved"] = str(pdf.relative_to(REPO))
            else:
                text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
                d["state"] = state
                n_read += bool(text.strip())
            if text.strip():
                d.update(findings(text, pats, county_plants.get(b["county"], []) if b["county"] else []))
                if d["sentences"]:
                    records.append(d)
            d.pop("text", None)
            time.sleep(0.2)
        info.update(listed=len(docs), read=n_read,
                    state=f"{len(docs)} documents listed since {a.since}" + ("" if a.dry_run else f", {n_read} read")
                    + ("; no dated documents found on the index, check the address" if not docs else ""))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}; {sum(1 for r in records if r['body'] == b['id'])} with findings")
    out = REPO / "batches" / a.batch / "harvest"
    if a.dry_run:
        return
    write_outputs(out, plants, bodies, records, a.since, today)
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
