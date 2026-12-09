"""
Harvest West Virginia county commission, planning and zoning records before a sweep.

West Virginia counties approve land use, tax agreements and county-level permits for power and data center sites, and
a county commission agenda often names a developer, a megawatt figure or a generator fleet long before an air permit
exists. There is no state-wide system: each county runs its own website, so this reads the pages the counties around the
GEM plants and the leads post (probed 2026-12-08). Nothing needs a sign-in. It reads every posted agenda, packet and
minutes file since --since (default 2024-01-01) and keeps the sentences that name a plant, a lead or a power or data
center project.

Routes:

  linkpage  An index page whose links are the agenda and minutes PDFs (Tucker County Commission on Squarespace, the
            Monongalia County Commission and Planning Commission on Revize, the Mason County commission page on
            WordPress, the Grant County agenda and minutes pages). The date comes from the link text or the file name.
  textpage  A page that holds the agenda or minutes as text, one page per year (Wayne County). The page itself is
            the document and is read as text.

Counties whose records are not posted in a form a script can walk are listed for a person, with the plants in the county
and what to ask for (NOT_POSTED). Scanned documents are read by OCR (pdftoppm then tesseract, through fetch.py).
Documents are saved under scopes/us-wv/work/local/<body>/ (not committed) and logged with log_download.

Output, in batches/us-wv/harvest/: local_records.json and local_records.md (same contract as Arizona and Virginia).

Usage (from the repo root):
    python scopes/us-wv/harvest_local.py                              # every body since 2024
    python scopes/us-wv/harvest_local.py --only tucker,grant --limit 5 --batch /tmp/x
    python scopes/us-wv/harvest_local.py --dry-run                    # list documents, read nothing
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import REPO, CSV, clean, clean_ws, get, log_download, norm_county, report_failure, sentences, tag_batch  # noqa: E402

from paths import load_scope_module, scope_work  # noqa: E402

_az = load_scope_module("us-az", "harvest_local")
Net, doc, kind_of, text_of, plant_patterns, read = _az.Net, _az.doc, _az.kind_of, _az.text_of, _az.plant_patterns, _az.read

OUT = REPO / "batches" / "us-wv" / "harvest"
DOC_EXT = re.compile(r"\.(pdf|docx?)(\?|$)", re.I)


def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "West Virginia"]
    plants = []
    for pid, rows in df.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]), "city": r.get("City") if isinstance(r.get("City"), str) else "",
                       "county": norm_county(county) if isinstance(county, str) else "", "statuses": sorted(set(rows["Status"].astype(str)))})
    return plants


AGENDA_WORDS = r"agenda|minutes|packet|meeting|special|work ?session|public hearing"
BODIES = [
    {"id": "tucker", "name": "Tucker County Commission", "county": "Tucker", "reader": "linkpage",
     "pages": ["https://tuckercountycommission.com/agendas"], "link": r"/s/.*agenda|agenda|minutes"},
    {"id": "monongalia", "name": "Monongalia County Commission", "county": "Monongalia", "reader": "linkpage",
     "pages": ["https://www.monongaliacounty.gov/commission/meeting_schedule/index.php"], "link": r"document_center/(Agenda|Minutes)"},
    {"id": "monongalia-planning", "name": "Monongalia County Planning Commission", "county": "Monongalia", "reader": "linkpage",
     "pages": ["https://www.monongaliacounty.gov/moncpc/agendas.php", "https://www.monongaliacounty.gov/moncpc/minutes.php"],
     "link": r"document_center/MONCPC|agenda|minutes"},
    {"id": "mason", "name": "Mason County Commission", "county": "Mason", "reader": "linkpage",
     "pages": ["https://masoncountywv.gov/agenda/", "https://masoncountywv.gov/minutes/"], "link": r"agenda|minutes|special[-_ ]meeting"},
    {"id": "grant", "name": "Grant County Commission", "county": "Grant", "reader": "linkpage",
     "pages": ["https://www.grantcountywv.org/agencies/agendas/CommissionAgendas.php", "https://www.grantcountywv.org/agencies/minutes/CommissionMinutes.php"],
     "link": r"agenda|minutes|mtg"},
    {"id": "wayne", "name": "Wayne County Commission", "county": "Wayne", "reader": "textpage",
     "pages": ["https://www.waynecountywv.org/agendas.php", "https://www.waynecountywv.org/agendas25.php", "https://www.waynecountywv.org/agendas24.php",
               "https://www.waynecountywv.org/minutes.php", "https://www.waynecountywv.org/minutes25.php", "https://www.waynecountywv.org/minutes24.php"]},
]
# Bodies a script did not read. "why" says what was tried; "contact" says what a person does.
NOT_POSTED = [
    {"name": "Mingo County Commission (agendas and minutes since 2024)", "county": "Mingo",
     "why": "the county site at mingocountywv.com answers with a 'Site Under Construction' page and no records (checked 2026-12-08); the two Adams Fork data center campuses (TransGas) are in Mingo County",
     "contact": "Mingo County Commission clerk, Williamson, West Virginia; ask for the agendas, minutes and any development or tax agreement naming TransGas, Adams Fork, Wharncliffe or Harless since 2025"},
    {"name": "Doddridge County Commission", "county": "Doddridge",
     "why": "the county site (doddridgecountywv.gov) posts forms and a calendar page for each meeting but no agenda or minutes files a script found (checked 2026-12-08); CPV Shay Clean Energy Center is in Doddridge County",
     "contact": "Doddridge County Commission clerk, West Union, West Virginia"},
    {"name": "Harrison County Commission", "county": "Harrison",
     "why": "harrisoncountywv.com has a records page and an archive page, but the files are not linked in the page text a script receives (checked 2026-12-08); Wolf Summit Energy and Harrison power station are in Harrison County",
     "contact": "Harrison County Commission clerk, Clarksburg, West Virginia"},
    {"name": "Marshall County Commission", "county": "Marshall",
     "why": "marshallcountywv.gov posts the meeting schedule and rules as PDFs but not agendas or minutes (checked 2026-12-08); Moundsville power station is in Marshall County",
     "contact": "Marshall County Commission clerk, Moundsville, West Virginia"},
    {"name": "Brooke County Commission", "county": "Brooke",
     "why": "no county site was found at the addresses tried on 2026-12-08 (brookecountywv.org, brookecounty.wv.gov, brookecountycommission.com did not connect); the cancelled ESC Brooke County project and the Empire Green Generation permit at Follansbee are in Brooke County",
     "contact": "Brooke County Commission clerk, Wellsburg, West Virginia"},
    {"name": "Pleasants County Commission", "county": "Pleasants",
     "why": "the county site did not connect at the address tried on 2026-12-08; Pleasants Energy and Pleasants power station are in Pleasants County",
     "contact": "Pleasants County Commission clerk, St. Marys, West Virginia"},
    {"name": "Putnam County Commission", "county": "Putnam",
     "why": "putnamcountywv.gov posts one event page per meeting (the page text carries no agenda files a script could walk); Cumulus Group's Buffalo permit application is in Putnam County, and a data center there has been certified under the state's large load law",
     "contact": "Putnam County Commission clerk, Winfield, West Virginia"},
    {"name": "Hancock County Commission", "county": "Hancock",
     "why": "minutes are on a separate portal (hancockwv.compiled-technologies.com) that was not read",
     "contact": "Hancock County Commission clerk, New Cumberland, West Virginia"},
    {"name": "Tucker County Planning Commission and Board of Zoning Appeals", "county": "Tucker",
     "why": "the county site lists the planning commission and the Canaan Valley zoning board but posts no agendas or minutes for them; Ridgeline Facility (Fundamental Data) is in Tucker County and its zoning is a county matter outside towns",
     "contact": "Tucker County Commission office, Parsons, West Virginia"},
    {"name": "Berkeley County Council and Jefferson County Commission", "county": "Berkeley",
     "why": "no GEM plant is in either county but both have data center projects named in news (Project Blue Jay in Berkeley County); not probed",
     "contact": "Berkeley County Council clerk, Martinsburg, West Virginia"},
]
LEADS = {
    "Monarch Cloud Campus": r"monarch cloud|power pleasant|point pleasant (campus|data)", "Adams Fork": r"adams fork|transgas|twisted gun|harless",
    "Ridgeline": r"ridgeline|fundamental data", "Mount Storm combined cycle": r"mt\.? storm|mount storm|terraspark|terra spark",
    "Fort Martin": r"fort martin|ft\.? martin", "CPV Shay": r"cpv shay|shay clean", "Wolf Summit": r"wolf summit",
    "Moundsville": r"moundsville power|calpine", "Longview": r"longview", "Cumulus Buffalo": r"cumulus", "Project Blue Jay": r"blue jay",
    "Microgrid": r"microgrid"}
LEAD_TERMS = ["Monarch", "Adams Fork", "TransGas", "Ridgeline", "Fundamental Data", "Mount Storm", "TerraSpark", "Fort Martin", "CPV Shay",
              "Wolf Summit", "Longview", "Cumulus", "microgrid"]
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|combined[- ]cycle|"
                    r"combustion turbine|simple[- ]cycle|peaker|peaking|aeroderivative|backup generators?|generator fleet|microgrid|"
                    r"megawatts?|\bMW\b|natural gas[- ]fired|gas[- ]fired|energy campus|battery (energy )?storage|substation|"
                    r"large load|power generation", re.I)
CONTEXT = re.compile(r"rezon|zoning|special use|conditional use|variance|development agreement|tax (abatement|incentive|increment)|"
                     r"payment in lieu|PILOT|site plan|planned unit development|annex|utility agreement|power purchase|air quality|"
                     r"memorandum of understanding|\bMOU\b|certified microgrid", re.I)


def log(msg):
    print(f"[harvest-wv-local] {msg}", file=sys.stderr, flush=True)


def date_of(s):
    """First meeting date in link text or a file name, as YYYY-MM-DD, or ''. Handles 'February 18th, 2025', '26-1-13',
    '11.30.26' and the forms of the Arizona reader."""
    s = urllib.parse.unquote(str(s or ""))
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", s)

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""
    got = _az.date_of(s)
    if got:
        return got
    m = re.search(r"(?<!\d)(\d{1,2})[._-](\d{1,2})[._-](2[3-9])(?!\d)", s)          # 11.30.26
    if m:
        return ok(2000 + int(m.group(3)), int(m.group(1)), int(m.group(2)))
    m = re.search(r"(?<!\d)(2[3-9])[._-](\d{1,2})[._-](\d{1,2})(?!\d)", s)           # 26-1-13
    if m:
        return ok(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"(?<!\d)(2[3-9])(\d{2})(\d{2})(?!\d)", s)                         # 260218
    if m:
        return ok(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return ""


def parse_linkpage(page, base, body):
    """Document links of an index page: [{body, url, title, date, kind, item}]. Only links that match the body's `link`
    pattern in the address or the link text, and only agenda, minutes and packet files, are kept."""
    out, seen = [], set()
    keep = re.compile(body.get("link", AGENDA_WORDS), re.I)
    for href, label in re.findall(r"<a\s[^>]*?href=[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", page or "", re.S | re.I):
        href = html.unescape(href).strip()
        text = text_of(label)
        url = urllib.parse.urljoin(base, href.replace(" ", "%20"))
        if not DOC_EXT.search(url.split("?")[0]) or url in seen:
            continue
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if not keep.search(f"{url} {text}") or re.search(r"holiday|rules for|schedule\.pdf|schedule[_-]|precinct|fee|legal[- ]aid|homestead", name, re.I):
            continue
        seen.add(url)
        out.append(doc(body, url, text or name, date_of(text) or date_of(name)))
    return out


def list_linkpage(net, body, since):
    docs = []
    for page_url in body["pages"]:
        text = net.page(page_url)
        if text is None:
            return None if not docs else docs
        for d in parse_linkpage(text, page_url, body):
            if d["date"] and d["date"] < since:
                continue
            if d["url"] not in [x["url"] for x in docs]:
                docs.append(d)
    return docs


def list_textpage(net, body, since):
    """Pages that are themselves the documents: one record per page, dated by its newest meeting date."""
    docs = []
    for page_url in body["pages"]:
        text = net.page(page_url)
        if text is None:
            continue
        body_text = clean(text)
        dates = [date_of(m) for m in re.findall(r"[A-Z][a-z]{2,8}\.? \d{1,2}(?:st|nd|rd|th)?,? 20\d\d|\d{1,2}[/.-]\d{1,2}[/.-]20\d\d", body_text)]
        dates = [d for d in dates if d]
        newest = max(dates) if dates else ""
        if newest and newest < since:
            continue
        d = doc(body, page_url, f"{body['name']} page {page_url.rsplit('/', 1)[-1]}", newest,
                kind="minutes" if "minutes" in page_url else "agenda")
        d["inline_text"] = body_text
        docs.append(d)
    return docs


LISTERS = {"linkpage": list_linkpage, "textpage": list_textpage}


def findings(text, pats, county_plants):
    """Plants and leads a document names, and the sentences about power or data center projects."""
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
    nearby = sorted(set(county_plants) - named) if keep else []
    return {"named": sorted(named), "leads": sorted(leads), "nearby": nearby,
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
    no_minutes = [{**n, "plants": by_county.get(norm_county(n["county"]), [])} for n in NOT_POSTED]
    data = {"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        L += [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]
        return L

    L = [f"# West Virginia local county records ({today})", "",
         f"Agendas, packets and minutes posted since {since} by the county bodies around the GEM plants and the leads, searched for plant and "
         "developer names and for power and data center words. A record is a lead: open the document at its address and cite it there. "
         "Copies are in scopes/us-wv/work/local/ and are not committed.", "", "## Bodies read", ""]
    for b in bodies:
        L.append(f"- {b['name']} ({b['county']} County, {b['reader']}): {b['state']}")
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
    L += ["", "## Bodies a script did not read (a person opens them)", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county']}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")


def merge_previous(path, bodies, records):
    path = Path(path)
    if not path.exists():
        return bodies, records
    old = json.loads(path.read_text())
    new_ids = {b["id"] for b in bodies}
    merged = {b["id"]: b for b in [b for b in old.get("bodies", []) if b["id"] not in new_ids] + bodies}
    order = {b["id"]: i for i, b in enumerate(BODIES)}
    return (sorted(merged.values(), key=lambda b: order.get(b["id"], len(order))),
            [r for r in old.get("records", []) if r["body"] not in new_ids] + records)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default=str(OUT), help="output directory (default batches/us-wv/harvest)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=200)
    ap.add_argument("--dry-run", dest="dry", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    tag_batch("us-wv")
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-wv") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b["pages"][0]
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs if not a.limit else docs[:a.limit]
        n_read = n_ocr = 0
        for d in ([] if a.dry else todo):
            if d.get("inline_text"):
                text, state = d.pop("inline_text"), "page text"
            else:
                text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            n_ocr += "OCR" in state
            if text.strip():
                d.update(findings(text, pats, county_plants.get(norm_county(b["county"]), [])))
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        for d in docs:
            d.pop("inline_text", None)
        info.update(listed=len(docs), read=n_read, ocr=n_ocr,
                    state=(f"{len(docs)} documents listed since {a.since}"
                           + ("" if a.dry else f", {n_read} read" + (f" ({n_ocr} by OCR)" if n_ocr else ""))
                           + (f", newest {len(todo)} only" if a.limit and len(docs) > len(todo) else "")
                           + ("; no dated documents found on the index, check the address" if not docs else "")))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}; {sum(1 for r in records if r['body'] == b['id'])} with findings")
    out = Path(a.batch)
    if "/" not in a.batch and not out.exists():
        out = REPO / "batches" / a.batch / "harvest"
    if wanted:
        bodies, records = merge_previous(out / "local_records.json", bodies, records)
    write_outputs(out, plants, bodies, records, a.since, dt.date.today().isoformat())
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
