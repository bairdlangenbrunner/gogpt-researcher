"""
Harvest Wyoming county and city agendas, packets and minutes before a sweep.

Wyoming power and data center sites are approved by the county commission or the city council and planning
commission where they sit (rezonings, conditional and special use permits, development agreements, utility
and tax agreements, annexations). Those records name turbines, generator fleets and large loads long before
an air permit exists, and the state's Industrial Siting Council reviews only projects above $290 million.
This lists every posted agenda, packet and minutes file since --since (default 2024-01-01) for the bodies
below, reads each, and keeps the sentences that name a GEM plant, a lead or a power or data center project.
Nothing needs a sign-in. Routes (probed 2026-12-01):

  legistar     Laramie County: the open API at webapi.legistar.com/v1/laramiecounty (events, agenda and minutes
               files, and the files attached to every agenda item that looks like a power, zoning or land use item).
  granicus     City of Cheyenne (council and committees): cheyenne.granicus.com ViewPublisherRSS.php for agendas
               and minutes (view 5), then the ViewPublisher.php table; the city site is behind Cloudflare, so
               pages go through fetch.py.
  agendacenter CivicPlus AgendaCenter sites (Converse and Campbell counties): a GET of
               /AgendaCenter/Search/ over the date range lists every file; each is downloaded and read.

The Laramie County board's own site and the planning pages of Sweetwater, Natrona, Lincoln, Uinta, Albany
and Sublette counties and the cities of Casper, Gillette, Rock Springs and Evanston are listed as bodies for
a person to open (NOT_POSTED), each with what was tried. Scanned documents are read by OCR (fetch.py's
reader). Files are saved under scopes/us-wy/work/local/<body>/ (not committed) and logged with
harvest_lib.log_download. Nothing here stages a record.

Output, in batches/us-wy/harvest/: local_records.json and local_records.md (same contract as Virginia).

Usage (from the repo root):
    python scopes/us-wy/harvest_local.py                                  # every body since 2024
    python scopes/us-wy/harvest_local.py --only laramie-bocc --limit 5     # a smaller run
    python scopes/us-wy/harvest_local.py --dry-run                        # list documents, read nothing
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from fetch import CHROME_UA  # noqa: E402
from harvest_lib import CSV, REPO, clean_ws, get, log_download, norm_county, report_failure, sentences, tag_batch  # noqa: E402
from paths import scope_work  # noqa: E402

LEGISTAR = "https://webapi.legistar.com/v1/{client}"
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def _ac(slug, name, county, site):
    return {"id": slug, "name": name, "county": county, "reader": "agendacenter", "site": site}


BODIES = [
    {"id": "laramie-bocc", "name": "Laramie County commissioners, planning and zoning", "county": "Laramie", "reader": "legistar",
     "client": "laramiecounty", "index": "https://laramiecounty.legistar.com/Calendar.aspx"},
    {"id": "cheyenne-council", "name": "City of Cheyenne council, committees and planning", "county": "Laramie", "reader": "granicus",
     "site": "https://cheyenne.granicus.com", "views": [5], "index": "https://www.cheyennecity.org/Your-Government/City-Council/Minutes-and-Agendas"},
    _ac("converse-commission", "Converse County commissioners and planning", "Converse", "https://www.conversecountywy.gov"),
    _ac("campbell-commission", "Campbell County commissioners and planning", "Campbell", "https://www.campbellcountywy.gov"),
]

NOT_POSTED = [
    {"name": "Carbon County commissioners", "county": "Carbon", "why": "carboncountywy.gov has an Agenda Center page but it lists no files for any date (checked 2026-12-01 over 2020 to 2026)",
     "contact": "the Carbon County clerk in Rawlins"},
    {"name": "Sweetwater County commissioners", "county": "Sweetwater", "why": "sweetwatercountywy.gov answers but has no agenda center; the Rock Springs and Green River bodies post on their own city sites",
     "contact": "the Sweetwater County clerk, open the commission page at www.sweetwatercountywy.gov"},
    {"name": "Natrona County commissioners", "county": "Natrona", "why": "natronacounty-wy.gov refused a plain request and the browser route (403)", "contact": "the Natrona County clerk"},
    {"name": "Lincoln County commissioners", "county": "Lincoln", "why": "the address lincolncountywy.org is not the county's site; the county's agenda page was not found by search",
     "contact": "the Lincoln County clerk in Kemmerer"},
    {"name": "Uinta, Albany and Sublette counties", "county": "Uinta", "why": "not probed in the first pass (Evanston data center and the Naughton plant sit in Lincoln and Uinta counties)",
     "contact": "each county clerk"},
    {"name": "Cities of Casper, Gillette, Rock Springs, Evanston and Kemmerer", "county": "Natrona", "why": "not probed in the first pass; casperwy.gov has no AgendaCenter (404)",
     "contact": "each city clerk"},
]

# Names of Wyoming leads and common power words; a hit on a lead keeps the sentence.
LEADS = {
    "Cheyenne Power Hub": r"cheyenne power hub|power hub",
    "Project Jade and Crusoe": r"project jade|crusoe|tallgrass.{0,40}(data|cheyenne)|prometheus hyperscale",
    "Cheyenne Prairie": r"cheyenne prairie|prairie generating",
    "Black Hills generation": r"black hills.{0,60}(generat|gas|turbine|plant|wygen|neil simpson)|wygen|neil simpson",
    "PacifiCorp generation": r"pacificorp.{0,60}(gas|generat|turbine|naughton|bridger|plant)|rocky mountain power.{0,60}(gas|generat)|naughton|jim bridger|dave johnston",
    "Basin Electric": r"basin electric.{0,60}(gas|generat|turbine|plant)|dry fork|laramie river station",
    "Wyoming data centers": r"(meta|microsoft|google|amazon|aws|cyrusone|crusoe|vantage|compute north|ai factory).{0,60}data cent",
}
STRONG = re.compile(r"data ?cent(er|re)s?|power plant|generating (station|facility|plant|unit)|power station|"
                    r"combustion turbines?|gas turbines?|combined[- ]cycle|simple[- ]cycle|peaking (plant|units?)|peaker|"
                    r"natural gas[- ](fired|plant|power|generat)|\bmegawatts?\b|\b\d[\d,.]*\s?MW\b|energy center|"
                    r"reciprocating engines?|\bengines?\b.{0,40}(data cent|MW|megawatt|generat)|micro-?grids?|"
                    r"backup generat|standby generat|\bgenerat(ors?|ion)\b.{0,60}(data|MW|megawatt|fleet|plant|facility)|"
                    r"electric generation|large load|industrial siting|"
                    r"\b(Black Hills|PacifiCorp|Rocky Mountain Power|Basin Electric|Tri-State|Cheyenne Light)\b.{0,60}(generat|gas|plant|turbine|load|data)", re.I)
CONTEXT = re.compile(r"rezon|zoning map amendment|conditional use|special use|\bCUP\b|\bSUP\b|comprehensive plan|variance|"
                     r"development agreement|site plan|annex|moratorium|tax abatement|incentive|utility (service )?agreement|"
                     r"industrial siting|certificate of public convenience|air quality permit|plat", re.I)
INTEREST = re.compile(STRONG.pattern + "|" + CONTEXT.pattern + r"|data|power|energy|generat|substation|transmission|solar|battery|utility|zoning|land use", re.I)
GENERIC_TERMS = ["data center", "generator", "turbine", "natural gas", "power plant", "energy center", "peaker", "substation", "large load"]


def log(msg):
    print(f"[harvest-wy-local] {msg}", file=sys.stderr, flush=True)


def text_of(fragment):
    return clean_ws(html.unescape(re.sub(r"<[^>]+>", " ", fragment or "")).replace("\xa0", " "))


def date_of(s):
    """The first meeting date in a title, file name or path, as YYYY-MM-DD, or ''."""
    s = urllib.parse.unquote(str(s or ""))

    def ok(y, m, d):
        try:
            return dt.date(y, m, d).isoformat()
        except ValueError:
            return ""

    for rx, order in [(r"(?<!\d)(20[12]\d)[-_.](\d{1,2})[-_.](\d{1,2})(?!\d)", "ymd"),
                      (r"(?<!\d)(\d{1,2})[-_./](\d{1,2})[-_./](20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(\d{2})(\d{2})(20[12]\d)(?!\d)", "mdy"),
                      (r"(?<!\d)(20[12]\d)(\d{2})(\d{2})(?!\d)", "ymd")]:
        for m in re.finditer(rx, s):
            a, b, c = (int(x) for x in m.groups())
            got = ok(a, b, c) if order == "ymd" else ok(c, a, b)
            if got:
                return got
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20[12]\d)", s, re.I)
    return ok(int(m.group(3)), MONTHS[m.group(1).lower()], int(m.group(2))) if m else ""


def kind_of(s):
    s = s.lower()
    for k, rx in [("minutes", r"minute|action report|verbatim"), ("packet", r"packet|staff[ _-]?report|attachment"), ("agenda", r"agenda|action form")]:
        if re.search(rx, s):
            return k
    return "document"


def doc(body, url, title, date, kind=None, item=""):
    return {"body": body["id"], "url": url, "title": clean_ws(title)[:200], "date": date,
            "kind": kind or kind_of(title) if (kind or kind_of(title) != "document") else kind_of(url.rsplit("/", 1)[-1]),
            "item": clean_ws(item)[:300]}


# ---------------------------------------------------------------- parsers ---

def parse_legistar_events(events, base_for_files=None, body=None):
    """Agenda and minutes files of a Legistar events list."""
    docs = []
    for e in events or []:
        date = (e.get("EventDate") or "")[:10]
        for key, kind in [("EventAgendaFile", "agenda"), ("EventMinutesFile", "minutes")]:
            if e.get(key):
                docs.append(doc(body, e[key], f"{e.get('EventBodyName') or body['name']} {kind} {date}", date, kind))
    return docs


def parse_legistar_items(items, body, date, base):
    """Files attached to the agenda items that look like power, zoning or land use items."""
    docs = []
    for it in items or []:
        label = " ".join(str(it.get(k) or "") for k in ("EventItemTitle", "EventItemMatterName", "EventItemMatterFile"))
        names = " ".join(a.get("MatterAttachmentName") or "" for a in it.get("EventItemMatterAttachments") or [])
        if not INTEREST.search(label + " " + names):
            continue
        for a in it.get("EventItemMatterAttachments") or []:
            if it.get("EventItemMatterId") and a.get("MatterAttachmentId"):
                url = f"{base}/Matters/{it['EventItemMatterId']}/Attachments/{a['MatterAttachmentId']}/File"
            elif a.get("MatterAttachmentHyperlink"):
                url = a["MatterAttachmentHyperlink"]
            else:
                continue
            docs.append(doc(body, url, a.get("MatterAttachmentName") or "attachment", date, "packet", item=label))
    return docs


def parse_agendacenter(text, body):
    docs = []
    for row in re.split(r'<tr id="row', text or "")[1:]:
        m = re.search(r'id="_(\d{8})-(\d+)"', row)
        if not m:
            continue
        md = m.group(1)
        date = f"{md[4:]}-{md[:2]}-{md[2:4]}"
        title = re.search(r'aria-describedby="h4[^"]*"[^>]*>(.*?)</a>', row, re.S)
        title = text_of(title.group(1)) if title else ""
        seen = set()
        for href in re.findall(r'href="(/AgendaCenter/ViewFile/(?:Agenda|Minutes)/_[^"]+)"', row):
            href = html.unescape(href)
            if href not in seen:
                seen.add(href)
                kind = "minutes" if "/Minutes/" in href else "packet" if "packet" in href.lower() else "agenda"
                docs.append(doc(body, body["site"] + href, f"{title} {kind}", date, kind))
    return docs


def parse_granicus_rss(text, body, mode, since="0000", until="9999"):
    """Granicus ViewPublisherRSS.php items: a title with the meeting date, a viewer link and the publish parts."""
    docs = []
    for item in re.findall(r"<item>(.*?)</item>", text or "", re.S):
        title = re.search(r"<title>(.*?)</title>", item, re.S)
        link = re.search(r"<link>(.*?)</link>", item, re.S)
        if not title or not link:
            continue
        title = text_of(re.sub(r"<!\[CDATA\[|\]\]>", "", title.group(1)))
        date = date_of(title)
        if not date:
            p = re.search(r"pubDateParts yr='(\d+)' mo='(\d+)' day='(\d+)'", item)
            date = f"{p.group(1)}-{int(p.group(2)):02d}-{int(p.group(3)):02d}" if p else ""
        if date and since <= date <= until:
            docs.append(doc(body, html.unescape(link.group(1)).strip(), f"{title} {mode[:-1]}", date, mode[:-1]))
    return docs


# ---------------------------------------------------------------- listers ---

class Net:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": CHROME_UA, "Accept-Language": "en-US,en;q=0.9"})

    def json(self, url, params=None):
        err = "000"
        for attempt in range(3):
            try:
                r = self.s.get(url, params=params, timeout=120)
                if r.status_code == 200:
                    return r.json()
                err = r.status_code
            except (requests.RequestException, ValueError) as e:
                log(f"  {url}: {str(e)[:100]}")
            time.sleep(2 * (attempt + 1))
        report_failure(url, err, "local records listing failed three times")
        return None

    def page(self, url):
        p = None
        for attempt in range(3):
            p = get(url, timeout=120)
            if p.status == "200":
                return p.text
            log(f"  {url}: {p.status}")
            time.sleep(4 * (attempt + 1))
        report_failure(url, p.status if p else "000", "local records index page failed three times")
        return None


def list_legistar(net, body, since, until):
    base = LEGISTAR.format(client=body["client"])
    events = net.json(f"{base}/Events", {"$filter": f"EventDate ge datetime'{since}' and EventDate le datetime'{until}'", "$orderby": "EventDate desc"})
    if events is None:
        return None
    docs = parse_legistar_events(events, body=body)
    for e in events:
        items = net.json(f"{base}/Events/{e['EventId']}/EventItems", {"Attachments": 1})
        docs += parse_legistar_items(items, body, (e.get("EventDate") or "")[:10], base)
        time.sleep(0.2)
    return docs


def list_granicus(net, body, since, until):
    docs, seen, read = [], set(), 0
    for view in body["views"]:
        for mode in ("agendas", "minutes"):
            text = net.page(f"{body['site']}/ViewPublisherRSS.php?view_id={view}&mode={mode}")
            if text is None:
                continue
            read += 1
            for d in parse_granicus_rss(text, body, mode, since, until):
                if d["url"] not in seen:
                    seen.add(d["url"])
                    docs.append(d)
    return docs if read else None


def list_agendacenter(net, body, since, until):
    s, u = dt.date.fromisoformat(since), dt.date.fromisoformat(until)
    rng = f"&startDate={s:%m/%d/%Y}&endDate={u:%m/%d/%Y}&dateRange=&dateSelector="
    text = net.page(f"{body['site']}/AgendaCenter/Search/?term=&CIDs=all{rng}")
    if text is None:
        return None
    return [d for d in parse_agendacenter(text, body) if d["date"] and since <= d["date"] <= until]


LISTERS = {"legistar": list_legistar, "granicus": list_granicus, "agendacenter": list_agendacenter}


# ----------------------------------------------------------------- reading ---

def pdf_text(path, ocr=True):
    try:
        t = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=600).stdout
    except (subprocess.SubprocessError, OSError):
        t = ""
    if ocr and len(re.sub(r"\s", "", t)) < 400:
        import fetch
        try:
            o = fetch._pdf_ocr(str(path))
        except Exception:  # noqa: BLE001
            o = ""
        if len(o.strip()) > len(t.strip()):
            return o, True
    return t, False


def doc_file(folder, d):
    import hashlib
    tail = hashlib.sha1(d["url"].encode()).hexdigest()[:10]
    for rx, fmt in [(r"event_id=(\d+)", "agenda{}"), (r"/Matters/(\d+)/Attachments/(\d+)/File", "matter{}"),
                    (r"/ViewFile/(?:Agenda|Minutes)/_(\d+-\d+)", "ac{}")]:
        m = re.search(rx, d["url"])
        if m:
            tail = fmt.format("_".join(m.groups()))
            break
    return folder / f"{d['date'] or 'nodate'}_{d['kind']}_{tail}.pdf"


def read(net, d, folder, ocr, max_bytes):
    """(text, state). A PDF is saved and kept; a page or a host that refuses a plain request is read through fetch.py."""
    pdf = doc_file(folder, d)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        d["saved"] = str(txt.relative_to(REPO))
        return txt.read_text(errors="replace"), "saved (from an earlier run)"
    body, state = b"", ""
    try:
        r = net.s.get(d["url"], timeout=300)
        body = r.content if r.status_code == 200 and len(r.content) <= max_bytes else b""
        state = f"plain request {r.status_code}"
    except requests.RequestException as e:
        state = f"plain request failed: {str(e)[:60]}"
    text, used_ocr = "", False
    if body[:5] == b"%PDF-":
        folder.mkdir(parents=True, exist_ok=True)
        pdf.write_bytes(body)
        log_download(pdf, d["url"], "harvest_local: plain request")
        text, used_ocr = pdf_text(pdf, ocr)
    else:
        p = get(d["url"], timeout=600)
        if p.status == "200" and p.text.strip():
            text, state = (p.text if p.is_pdf else text_of(p.text)), f"read through fetch.py ({p.status})"
            used_ocr = "pdf_ocr" in (p.notes or [])
        else:
            report_failure(d["url"], p.status, "local record")
            return "", f"not read ({state}; fetch.py {p.status})"
    if text.strip():
        folder.mkdir(parents=True, exist_ok=True)
        txt.write_text(text)
        log_download(txt, d["url"], f"harvest_local: text of the document ({state})")
        d["saved"] = str(txt.relative_to(REPO))
    return text, state + (", OCR" if used_ocr else "") + ("" if text.strip() else ", no text")


# ---------------------------------------------------------------- finding ---

def load_plants(csv_path=None):
    csv = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    csv = csv[csv["State/Province"] == "Wyoming"]
    plants = []
    for pid, rows in csv.groupby("GEM location ID", sort=False):
        r = rows.iloc[0]
        county = r.get("Local area (taluk, county)")
        plants.append({"id": pid, "name": str(r["Plant name"]),
                       "county": norm_county(county).title() if isinstance(county, str) else ""})
    return plants


NAME_NOISE = re.compile(r"\b(power|plant|station|generating|generation|energy|center|facility|project|llc|inc|company|co|unit|units|the|and|of|wind|solar|farm)\b", re.I)


def plant_patterns(plants):
    """{plant id: [regex]}: the plant's distinctive name words together, case-insensitive."""
    out = {}
    for p in plants:
        words = [w for w in re.split(r"[^A-Za-z]+", NAME_NOISE.sub(" ", re.sub(r"\(.*?\)", " ", p["name"]))) if len(w) >= 4]
        if words:
            out[p["id"]] = [r"\b" + r"\W+(?:\w+\W+){0,2}".join(re.escape(w) for w in words[:3]) + r"\b"]
    return out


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
    no_minutes = [{**n, "plants": by_county.get(n["county"], [])} for n in NOT_POSTED]
    data = {"generated": today, "since": since, "bodies": bodies, "records": records, "by_plant": by_plant, "not_posted": no_minutes}
    (out_dir / "local_records.json").write_text(json.dumps(data, indent=1))
    names = {p["id"]: p["name"] for p in plants}
    bname = {b["id"]: b["name"] for b in bodies}

    def line(r):
        L = [f"- {bname.get(r['body'], r['body'])}, {r['date'] or 'date not shown'}, {r['kind']}: {r['title'][:120]}, {r['url']}"]
        if r.get("item"):
            L.append(f"  - Agenda item: {r['item'][:200]}")
        if r["leads"]:
            L.append(f"  - Leads named: {', '.join(r['leads'])}")
        if r["context"]:
            L.append(f"  - Also mentions: {', '.join(r['context'])}")
        return L + [f"  - \"{s[:300]}\"" for s in r["sentences"][:5]]

    L = [f"# Wyoming local planning and commission records ({today})", "",
         f"Agendas, packets, staff reports and minutes posted since {since} by the bodies around the GEM plants and the leads, "
         "searched for plant and developer names and for power and data center words. A record is a lead: open the document at "
         "its address and cite it there. Copies are in scopes/us-wy/work/local/ and are not committed.", "", "## Bodies read", ""]
    L += [f"- {b['name']} ({b['county']} County, {b['reader']}): {b['state']}" for b in bodies]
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
    L += ["", "## Bodies whose records are not posted or sit behind a portal a person opens", ""]
    for n in no_minutes:
        L.append(f"- {n['name']} ({n['county']}): {n['why']}. Who to ask: {n.get('contact', 'the clerk')}."
                 + (f" GEM plants in the county: {', '.join(names[x] for x in n['plants'])}." if n["plants"] else ""))
    (out_dir / "local_records.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--since", default="2024-01-01")
    ap.add_argument("--only", help="comma-separated body ids (default: every body)")
    ap.add_argument("--batch", default="us-wy", help="batch folder name (default us-wy)")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many documents per body, newest first (0: all)")
    ap.add_argument("--max-mb", type=float, default=60)
    ap.add_argument("--dry-run", action="store_true", help="list documents, read nothing")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    tag_batch("us-wy")
    until = dt.date.today().isoformat()
    plants = load_plants()
    pats = plant_patterns(plants)
    county_plants = {}
    for p in plants:
        county_plants.setdefault(p["county"], []).append(p["id"])
    wanted = set(a.only.split(",")) if a.only else None
    work = scope_work("us-wy") / "local"
    net = Net()
    bodies, records = [], []
    for b in BODIES:
        if wanted and b["id"] not in wanted:
            continue
        docs = LISTERS[b["reader"]](net, b, a.since, until)
        info = {k: b[k] for k in ("id", "name", "county", "reader")}
        info["index"] = b.get("index") or b.get("site")
        if docs is None:
            info.update(listed=0, read=0, state="the listing did not load (logged for access_audit.py --retry)")
            bodies.append(info)
            log(f"{b['id']}: listing failed")
            continue
        docs.sort(key=lambda d: d["date"], reverse=True)
        todo = docs[:a.limit] if a.limit else docs
        n_read = 0
        for d in ([] if a.dry_run else todo):
            text, state = read(net, d, work / b["id"], not a.no_ocr, int(a.max_mb * 1e6))
            d["state"] = state
            n_read += bool(text.strip())
            if text.strip():
                d.update(findings(text, pats, county_plants.get(b["county"], [])))
                if d["sentences"]:
                    records.append(d)
            time.sleep(0.2)
        info.update(listed=len(docs), read=n_read, state=f"{len(docs)} documents listed since {a.since}"
                    + ("" if a.dry_run else f", {n_read} read") + ("; no dated documents found on the index, check the address" if not docs else ""))
        bodies.append(info)
        log(f"{b['id']}: {info['state']}")
    out = REPO / "batches" / a.batch / "harvest"
    write_outputs(out, plants, bodies, records, a.since, until)
    log(f"{len(records)} records with findings; outputs in {out}")


if __name__ == "__main__":
    main()
