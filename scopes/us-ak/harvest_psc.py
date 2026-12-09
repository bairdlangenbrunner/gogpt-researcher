"""
Harvest Regulatory Commission of Alaska (RCA) dockets before a research sweep (scope us-ak).

The commission's docket library, https://rca.alaska.gov/RCAWeb, is an ASP.NET site on the state's DataDome bot check. What was found
on 2026-12-09, with no login:

  1. Clearance. A plain request gets a 403 "Please enable JS" page. A real Chrome clears it once (scripts/cf_clearance.py render) and
     curl_cffi with the Chrome TLS fingerprint and the cookie then reads every page. This script renews the cookie when a read is refused.
  2. Matter search. The Advanced Search form, filled as Matter, redirects to a plain GET address
     /RCAWeb/RCALibrary/SearchResults.aspx?t=advmatter&p=advsearch&keywords=..&openstartdt=1/1/2024&entity=Chugach&utiltype=<electric guid>.
     It lists matter number (U-26-031, a docket; C- consumer complaints and TA- tariff advice letters are skipped), description, utility
     type and the dates opened and closed, 25 to a page, with "Next >" as an ASP.NET postback. The page is posted back with its hidden
     fields and the control named in the Next link.
  3. Docket page. /RCAWeb/Dockets/DocketDetails.aspx?id=<guid> has the summary (status, opened, notice issued, comment deadline), the
     parties, and a Documents tab (a postback, TabLink5) that lists every filing with its tracking number, date, type, description and
     a "View File(s)" link /RCAWeb/ViewFile.aspx?id=<guid> that serves the PDF directly.
  4. The Railbelt utilities' integrated resource plans and the Railbelt Reliability Council's plan are not dockets until they are filed;
     irp_plans.json lists where each is read.

Steps:
  1. Run the entity searches (the Railbelt utilities, the Alaska Energy Authority, Enstar, Hilcorp, the Council) and the keyword
     searches (generation, power plant, turbine, resource plan, large load, data center, retirement, gas sales) for matters opened
     since --since, and keep every docket whose description is about generation, a plan, a gas supply, a large load or a retirement.
  2. Read each kept docket page and its Documents tab, and download up to --docs of its filings (application, petition, order,
     testimony first) through ViewFile, extract the text with pdftotext and keep size, maker, in-service and retirement lines.
     At most --max-dockets are read with documents, so a full run stays under an hour.
  3. Match every docket to the scope's GEM plants and write batches/us-ak/harvest/psc_dockets.json (the shared list shape
     build_state_brief.py reads: dockets with facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-ak/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts under
scopes/us-ak/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from harvest_lib import (CSV, DOCKET_MAKER, DOCKET_SIZE, REPO, YEAR, clean, clean_ws, docket_cache,  # noqa: E402
                         log_download, merge_facts, report_failure, sentences)

SCOPE = "us-ak"
BASE = "https://rca.alaska.gov/RCAWeb/"
ADV = BASE + "RCALibrary/AdvancedSearch.aspx"
ELECTRIC = "fb3aa508-d4ce-40d9-8e4a-602912321bce"
NATURAL_GAS = "41ccfb21-50d0-481e-aaf3-bd9c73153227"

# Entity searches (the name the commission files the utility under) and the keyword searches, each for matters opened since --since.
ENTITIES = [("Chugach", ELECTRIC), ("Matanuska Electric", ELECTRIC), ("Golden Valley", ELECTRIC), ("Homer Electric", ELECTRIC),
            ("Alaska Electric and Energy", ELECTRIC), ("Municipality of Anchorage", ELECTRIC), ("City of Seward", ELECTRIC),
            ("Alaska Energy Authority", ""), ("Railbelt Reliability", ""), ("Enstar", NATURAL_GAS), ("Hilcorp", ""), ("Aurora Energy", ""),
            ("Doyon", ""), ("Alaska Electric Light", ELECTRIC), ("Copper Valley", ELECTRIC)]
KEYWORDS = ["generation", "power plant", "turbine", "resource plan", "integrated resource", "large load", "data center", "retire",
            "gas sales", "gas supply", "capacity", "peaking", "Railbelt", "liquefied natural gas", "power purchase"]

# Dockets known on 2026-12-09, read whether or not the title filter keeps them.
SEEDS = {
    "U-26-031": "Chugach Electric petition to sell its Beluga River Unit working interest and the amended gas sale agreement (filed 2026-12-04); fuel supply for Beluga",
    "U-26-030": "Chugach Electric petition to recover liquefied natural gas import costs (filed 2026-12-03); fuel supply for the Chugach plants",
}
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
POWER_STYLE = re.compile(r"generat|power plant|power station|natural gas|combustion|turbine|peaking|resource plan|integrated resource|\bIRP\b|data cent|"
                         r"large (load|customer)|very large|crypto|interruptible|retire|coal|gas (sale|supply|purchase|storage)|liquefied|\bLNG\b|"
                         r"power purchase|capacity|plant|certificate|energy storage|reliability|Railbelt|working interest|import", re.I)
RENEWABLE = re.compile(r"\bwind\b|solar|battery|geothermal|hydro", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|gas[- ]fired|combined cycle|peaking|reciprocating|engine|\bLNG\b|liquefied", re.I)
WIRES = re.compile(r"transmission line|\bkv\b|substation|right[- ]of[- ]way|distribution|net metering|rate case|tariff", re.I)
SKIP_DOC = re.compile(r"affidavit|proof of|mailing|certificate of service|sign.?in|service list|filing fee|public notice|notice of (hearing|appearance)|"
                      r"transcript|handout|spreadsheet|\.xls", re.I)
KEEP_DOC = re.compile(r"application|petition|order|testimony|plan|stipulation|settlement|report|letter|agreement|summary|supplement|brief|comments|"
                      r"response|filing|study|memorandum", re.I)
INSERVICE = re.compile(r"in[- ]service|commercial operation|\bCOD\b|placed in service|on[- ]line|begin operat|commence(ment of)? construction", re.I)
RETIRE = re.compile(r"retire|retirement|deactivat|mothball|cease operat|shut ?down|decommission", re.I)
MATCH_BLOB_MIN = 8
MIN_YEAR = 2024


def log(msg):
    print(msg, flush=True)


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("_") or "x"


def iso_date(s):
    """'10/02/26' or '10/2/2026' -> '2026-10-02'."""
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", s or "")
    if not m:
        return ""
    y = int(m.group(3))
    return f"{y + 2000 if y < 100 else y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"


# ---------------------------------------------------------------- network ---

class Rca:
    """An RCA session: Chrome earns the DataDome cookie, curl_cffi (Chrome fingerprint) reuses it, a 403 triggers a new render."""

    def __init__(self):
        from curl_cffi import requests as cr
        self.cr = cr
        self.s = None
        self.cookie = None
        self.ua = None

    def renew(self):
        import cf_clearance
        cf_clearance.render(BASE + "Home.aspx")
        got = cf_clearance.cookie_for(BASE)
        if not got:
            raise RuntimeError("no clearance cookie for rca.alaska.gov")
        self.cookie, self.ua = got
        self.s = self.cr.Session(impersonate="chrome")

    def request(self, method, url, tries=3, **kw):
        last = ""
        for i in range(tries):
            if self.s is None:
                try:
                    self.renew()
                except Exception as e:  # noqa: BLE001
                    last = f"clearance failed: {type(e).__name__}"
                    time.sleep(5)
                    continue
            try:
                r = self.s.request(method, url, headers={"User-Agent": self.ua, "Cookie": self.cookie, "Referer": BASE}, timeout=240, **kw)
                textual = r.headers.get("content-type", "").startswith("text")
                if r.status_code == 200 and not (textual and "captcha-delivery" in r.text[:3000]):
                    return r
                last = f"status {r.status_code}"
                if r.status_code in (403, 401):
                    self.s = None
            except Exception as e:  # noqa: BLE001
                last = type(e).__name__
            time.sleep(3 * (i + 1))
        report_failure(url, "403", f"RCA {method} failed {tries} times through the Chrome clearance route: {last}")
        return None

    def get(self, url):
        return self.request("GET", url)

    def postback(self, url, page_html, target):
        """Post a page back to itself with one control as the event target (paging, tabs)."""
        data = hidden_fields(page_html)
        data["__EVENTTARGET"] = target
        data["__EVENTARGUMENT"] = ""
        return self.request("POST", url, data=data)


def hidden_fields(page_html):
    return {m.group(1): htmllib.unescape(m.group(2)) for m in re.finditer(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', page_html or "")}


def search_url(keywords="", entity="", since="1/1/2024", utiltype=""):
    return (f"{BASE}RCALibrary/SearchResults.aspx?t=advmatter&p=advsearch&keywords={quote(keywords)}&openstartdt={since}&openenddt=&closestartdt="
            f"&closeenddt=&track=&filetype=&ordertype=&sfiling=False&sorder=False&supportdoc=False&matter=&c=&mattertype=&mattersubtype="
            f"&entity={quote(entity)}&cert=&certtype=&utiltype={utiltype}")


# ---------------------------------------------------------------- parsers ---

def parse_matters(page_html):
    """Rows of a matter search page: docket, address, description, utility type, opened, closed."""
    out = []
    for tr in re.findall(r'<tr class="RCAGrid(?:Alternating)?Item[^"]*">(.*?)</tr>', page_html or "", re.S):
        m = re.search(r'<a href="(https://rca\.alaska\.gov/RCAWeb/Dockets/DocketDetails\.aspx\?id=[0-9a-f-]+)"[^>]*>([^<]+)</a>', tr)
        if not m:
            continue
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        desc = clean_ws(clean(re.sub(r"<span.*?</span>", "", tds[2] if len(tds) > 5 else "", flags=re.S)))
        dates = re.findall(r">(\d{1,2}/\d{1,2}/\d{4})<", tr)
        out.append({"docket": clean_ws(m.group(2)), "url": m.group(1), "title": desc, "utility_type": clean_ws(clean(tds[3])) if len(tds) > 3 else "",
                    "filed": iso_date(dates[0]) if dates else "", "closed": iso_date(dates[1]) if len(dates) > 1 else ""})
    return out


def next_target(page_html):
    m = re.search(r"doPostBack\(&#39;([^&]*)&#39;,&#39;&#39;\)\">Next", page_html or "")
    return m.group(1) if m else ""


def parse_docket(page_html, url=""):
    """Title, dates, status and utility type of one docket page (summary tab), and the party names."""
    tx = re.sub(r"<script.*?</script>|<style.*?</style>", "", page_html or "", flags=re.S)
    tx = htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tx)))
    title = re.search(r"Matter Number:\s*(\S+)\s+(.*?)\s+(?:Public Notices & Comments|Summary RCA)", tx)

    def after(label, stop):
        m = re.search(label + r"\s+(.*?)\s+(?:" + stop + ")", tx)
        return clean_ws(m.group(1)) if m else ""
    parties = re.search(r"Total Results:\s*\d+\s+Name\s+(.*?)\s+RELATED MATTERS", tx)
    return {"docket": title.group(1) if title else "", "title": clean_ws(title.group(2)) if title else "",
            "short": after("Short Description", "Matter Subtype"), "status": after("Status", "Tariff Status|Certificates"),
            "utility_type": after("Utility Type", "Regions"), "filed": iso_date(after("Opened", "Notice Issued|Closed|Public Comment|Statutory")),
            "notice": iso_date(after("Notice Issued", "Public Comment|Comment - Reply|Statutory|Closed")),
            "comment_deadline": iso_date(after("Public Comment Deadline", "Comment - Reply|Statutory|Closed")),
            "parties": clean_ws(parties.group(1))[:300] if parties else ""}


def parse_documents(page_html):
    """Filings on the Documents tab: tracking number, date, type, description, View File address."""
    out = []
    for tr in re.findall(r'<tr class="RCAGrid(?:Alternating)?Item[^"]*">(.*?)</tr>', page_html or "", re.S):
        v = re.search(r'href="(https://rca\.alaska\.gov/RCAWeb/ViewFile\.aspx\?id=[0-9A-Fa-f-]+)"', tr)
        if not v:
            continue
        tn = re.search(r'class="RCALibrary">(TR\d+|[A-Z]{1,3}\d[\w-]*)</a>', tr)
        tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        date = iso_date(clean(tds[2])) if len(tds) > 3 else ""
        desc = re.search(r'lblDesc">(.*?)</span>', tr, re.S)
        out.append({"label": clean_ws(clean(re.sub(r"<br\s*/?>", " ", desc.group(1)))) if desc else "", "url": v.group(1),
                    "tracking": tn.group(1) if tn else "", "date": date, "type": clean_ws(clean(tds[3])) if len(tds) > 3 else ""})
    return out


def doc_priority(d):
    name = f"{d['label']} {d.get('type', '')}"
    if SKIP_DOC.search(name):
        return 9
    if re.search(r"^application|^petition|petition|application", name, re.I):
        return 0
    if re.search(r"order", name, re.I):
        return 1
    return 2 if KEEP_DOC.search(name) else 8


def pick_docs(documents, limit):
    ranked = sorted((d for d in documents if doc_priority(d) < 8), key=lambda d: (doc_priority(d), documents.index(d)))
    return ranked[:limit]


# ------------------------------------------------------------------ reads ---

def pdf_text(path):
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300).stdout
    except (subprocess.SubprocessError, OSError):
        return ""


def save_pdf(rca, url, path):
    if path.exists():
        return True
    r = rca.get(url) if rca else None
    if r is not None and r.content[:4] == b"%PDF":
        path.write_bytes(r.content)
        log_download(path, url, "harvest_psc: RCA filed PDF")
        return True
    return False


def read_documents(rca, folder, docs):
    out = []
    folder.mkdir(parents=True, exist_ok=True)
    for d in docs:
        path = folder / (slug(d.get("tracking") or d["url"].rsplit("=", 1)[-1]) + ".pdf")
        ok = save_pdf(rca, d["url"], path)
        text = pdf_text(path) if ok else ""
        if text.strip():
            path.with_suffix(".txt").write_text(text, encoding="utf-8")
            log_download(path.with_suffix(".txt"), d["url"], "harvest_psc: text of the saved PDF")
        out.append({"label": (d["label"] or d.get("type", ""))[:160], "url": d["url"], "tracking": d.get("tracking", ""), "date": d.get("date", ""),
                    "state": "read" if text.strip() else "not read (no text layer or not downloaded)", "facts": doc_facts(text) if text.strip() else {}})
    return out


def read_matter_search(rca, url, max_pages=6):
    """Every page of a matter search, following the Next postback."""
    rows, r, n = [], rca.get(url), 0
    while r is not None and n < max_pages:
        rows += parse_matters(r.text)
        tgt = next_target(r.text)
        if not tgt:
            break
        r = rca.postback(url, r.text, tgt)
        n += 1
    return rows


def read_docket_documents(rca, url, max_pages=3):
    """The Documents tab of a docket (TabLink5), every page up to max_pages."""
    r = rca.get(url)
    if r is None:
        return None, []
    info = parse_docket(r.text, url)
    t = rca.postback(url, r.text, "PortalPageControl1$_ctl6$PortalPageControl1$TabLink5")
    docs, n = [], 0
    while t is not None and n < max_pages:
        docs += parse_documents(t.text)
        tgt = re.search(r"doPostBack\(&#39;([^&]*filingGrid[^&]*)&#39;,&#39;&#39;\)\">Next", t.text)
        if not tgt:
            break
        t = rca.postback(url, t.text, tgt.group(1))
        n += 1
    return info, docs


# ------------------------------------------------------- matching, facts ---

def load_plants(csv_path=None):
    import pandas as pd
    df = pd.read_csv(csv_path or CSV, low_memory=False, encoding="utf-8-sig")
    df = df[df["State/Province"] == "Alaska"]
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
    def near_year(rx):
        # the key phrase and a 2020s year in one sentence, either order (a bare year alone is not a fact)
        return re.compile(f"(?:{rx.pattern}).*\\b20[2-5]\\d\\b|\\b20[2-5]\\d\\b.*(?:{rx.pattern})", re.I)
    return {
        "megawatts": pick_lines(text, DOCKET_SIZE, 10),
        "equipment_maker_model": pick_lines(text, DOCKET_MAKER, 8),
        "in_service": pick_lines(text, near_year(INSERVICE), 6),
        "retirement": pick_lines(text, near_year(RETIRE), 8),
        "location": pick_lines(text, re.compile(r"located (at|in|on|near)|borough|acres?|latitude|longitude", re.I), 5, hi=300),
    }


def saved_text(folder, rec_url, tracking=""):
    p = folder / (slug(tracking or rec_url.rsplit("=", 1)[-1]) + ".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def from_saved(saved):
    ds = saved.get("dockets") or []
    if isinstance(ds, dict):
        ds = [{"docket": k, **v} for k, v in ds.items()]
    return ds


def docket_record(rec, cache):
    """A docket in the shared shape with facts rebuilt from the saved filing texts."""
    d = dict(rec)
    folder = cache / slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f["url"], f.get("tracking", ""))
        if text.strip():
            f["facts"] = doc_facts(text)
            f["state"] = "read"
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts)
    d["text_blob"] = " ".join(blob)
    return d


PLANT_PATTERNS = {
    "L100000401777": [r"beluga (river )?(power|generat|plant|station|unit [0-9]|combined)", r"\bBRPP\b", r"beluga river unit"],
    "L100001090364": [r"bernice lake"],
    "L100000409211": [r"eklutna (generation|plant|power|station|energy)"],
    "L100000401703": [r"george (m\.? )?sullivan", r"sullivan (plant|generat|power|station)", r"\bplant (2|two)\b"],
    "L100001047663": [r"nikkels", r"\bplant (1|one)\b"],
    "L100000402528": [r"nikiski (combined|cogen|plant|co-gen)"],
    "L100000409243": [r"north pole (power|plant|generat|station)"],
    "L100001084867": [r"\bstak\b", r"stak energy", r"deadhorse.{0,60}(power|gas|data|generat)"],
    "L100000402004": [r"soldotna (combustion|power|plant|generat|station|turbine)"],
    "L100000401538": [r"southcentral power", r"\bscpp\b"],
}


def is_key(d):
    t = d.get("title") or ""
    if d["docket"] in SEEDS or d["docket"].startswith("TEN-YEAR-PLAN"):
        return True
    if not re.match(r"[A-Z]+-\d\d-\d+", d["docket"]) or d["docket"].startswith(("C-", "TA")):
        return False
    if WIRES.search(t) and not re.search(r"generat|power plant|power station|combined|combustion", t, re.I):
        return False
    if RENEWABLE.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(POWER_STYLE.search(t))


def match_docket(plant, d, others_by_title=False):
    head = " ".join([d.get("title", ""), d.get("seed", "")]).lower()
    pats = PLANT_PATTERNS.get(plant["id"], [])
    if any(re.search(p, head, re.I) for p in pats):
        return "name in the docket title or the reason it is listed"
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
        titled = any(match_docket(p, {**d, "text_blob": ""}) for p in plants if not p["plan"])
        for p in plants:
            how = match_docket(p, d, others_by_title=titled)
            if how:
                d["matched"].append({"plant_id": p["id"], "plant": p["name"], "how": how})
                by_plant[p["id"]].append(d["docket"])
                matched.add(d["docket"])
    return by_plant, matched


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    by_plant, matched = match_all(plants, dockets)
    for d in dockets:
        d["key"] = is_key(d)
    unmatched = [d["docket"] for d in dockets if d["key"] and d["docket"] not in matched]
    slim = [{k: v for k, v in d.items() if k != "text_blob"} for d in dockets]
    hv.mkdir(parents=True, exist_ok=True)
    (hv / "psc_dockets.json").write_text(json.dumps({"harvested": harvested or time.strftime("%Y-%m-%dT%H:%M:%S%z"), "since": since,
                                                    "dockets": slim, "by_plant": by_plant, "unmatched_generation": unmatched}, indent=1), encoding="utf-8")
    by_id = {d["docket"]: d for d in dockets}
    names = {p["id"]: p["name"] for p in plants}
    L = [f"# Regulatory Commission of Alaska dockets, {stamp}", "",
         f"Dockets opened since {since} that look like generation, plans, gas supply, large loads or retirements, plus the seeds: {len(dockets)}. "
         "Docket and filed document addresses below are citable as they stand.", "", "## Dockets matched to GEM plants", ""]
    for pid, ids in by_plant.items():
        if ids:
            L.append(f"- {names[pid]} ({pid}): {', '.join(ids)}")
    L += ["", "## Generation, plan or large-load dockets that match no GEM plant", ""]
    L += [f"- {k}: {by_id[k]['title'][:260]} ({by_id[k]['url']})" for k in unmatched] or ["None."]
    L += ["", "## All dockets read", ""]
    for r in sorted(dockets, key=lambda x: x["docket"]):
        L += [f"### {r['docket']}", f"- Title: {r['title']}", f"- Applicant: {r.get('utility') or 'not shown'}",
              f"- Opened {r.get('filed') or 'date not shown'}, status {r.get('status') or 'not shown'}", f"- Address: {r['url']}"]
        if r.get("seed"):
            L.append(f"- Why it is a seed: {r['seed']}")
        L += [f"- Matches {m['plant']}: {m['how']}" for m in r.get("matched", [])]
        for k, label in (("megawatts", "Megawatts"), ("in_service", "In service"), ("retirement", "Retirements")):
            L += [f"- {label}: {x}" for x in (r.get("facts") or {}).get(k, [])[:3]]
        L += [f"- Document ({f['state']}): {f['label'][:100]} {f['url']}" for f in r.get("filings", [])]
        L.append("")
    (hv / "psc_dockets.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return by_plant, unmatched


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2024-01-01", help="keep dockets opened on or after this date")
    ap.add_argument("--docs", type=int, default=6, help="filed documents read per docket")
    ap.add_argument("--max-dockets", type=int, default=60, help="dockets read with documents (newest first), to keep a run under an hour")
    ap.add_argument("--dockets", help="comma-separated docket numbers to read as well")
    ap.add_argument("--entities", help="comma-separated entity names to search (default: the list in this script)")
    ap.add_argument("--no-docs", action="store_true", help="dockets only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = load_plants()
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in from_saved(saved)]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
        return

    rca = Rca()
    m, d_, y = args.since[5:7], args.since[8:10], args.since[:4]
    since_us = f"{int(m)}/{int(d_)}/{y}"
    index = {}
    searches = [(e, "", ut) for e, ut in ENTITIES if not args.entities or e in args.entities.split(",")] + [("", k, ELECTRIC) for k in KEYWORDS if not args.entities]
    for entity, kw, ut in searches:
        rows = read_matter_search(rca, search_url(kw, entity, since_us, ut))
        new = 0
        for row in rows:
            if row["filed"] >= args.since and re.match(r"[A-Z]+-\d\d-\d+", row["docket"]) and not row["docket"].startswith(("C-", "TA")):
                if row["docket"] not in index:
                    new += 1
                index[row["docket"]] = {**row, "utility": entity or index.get(row["docket"], {}).get("utility", "")}
        log(f"search {entity or kw!r}: {len(rows)} matters, {new} new dockets")
    want = {k: v for k, v in index.items() if is_key(v)}
    extra = list(SEEDS) + ([x.strip().upper() for x in args.dockets.split(",")] if args.dockets else [])
    for k in extra:
        if k not in want:
            want[k] = index.get(k, {"docket": k, "title": "", "utility": "", "filed": "", "status": "", "url": ""})
    log(f"{len(index)} dockets since {args.since}, {len(want)} kept")

    records = []
    for n, (k, row) in enumerate(sorted(want.items(), key=lambda kv: kv[1].get("filed", ""), reverse=True)):
        rec = {"docket": k, "title": row.get("title", ""), "utility": row.get("utility", ""), "filed": row.get("filed", ""), "status": "closed" if row.get("closed") else "open",
               "url": row.get("url", ""), "seed": SEEDS.get(k, ""), "filings": []}
        if row.get("url") and not args.no_docs and (n < args.max_dockets or k in SEEDS):
            info, docs = read_docket_documents(rca, row["url"])
            if info:
                rec.update({"title": info["title"] or rec["title"], "status": info["status"] or rec["status"], "filed": info["filed"] or rec["filed"],
                            "notice": info["notice"], "comment_deadline": info["comment_deadline"], "parties": info["parties"], "document_count": len(docs)})
            if is_key(rec):
                rec["filings"] = read_documents(rca, cache / slug(k), pick_docs(docs, args.docs))
        elif not row.get("url"):
            rec["error"] = "docket page address not found in the searches"
        records.append(rec)
        log(f"{k}: {rec['title'][:90]}")
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched dockets")
    log("done")


if __name__ == "__main__":
    main()
