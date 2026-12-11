"""
Harvest Connecticut Siting Council (CSC) dockets and petitions before a research sweep (scope us-ct).

The Council licenses every electric generating facility of 1 MW and over, so its two lists are the siting record for the state
(applications for a Certificate of Environmental Compatibility and Public Need are "Docket No."; petitions for a declaratory
ruling, used for small and customer-side plants, fuel cells, solar and most backup generator fleets, are "Petition No."). What was
found on 2026-12-09, no login and no script engine:

  1. Lists. Static pages on portal.ct.gov: docket-list-nos500-999 (Docket Nos. 500 and up), petition-list-1000-1499 and
     petition-list-1500-1999 (the newest petitions, with "Approved", "Denied" or "Withdrawn" and a decision date at the end of each
     entry). Each entry is one paragraph: the number, the applicant and project, the town in bold, the decision date, and links.
  2. Case pages. A paragraph's first link is the case page (.../petition-nos-1701-1800/pe1719), which lists every filed document as a
     PDF under /-/media/csc/... (application, interrogatories, hearing documents, decision).
  3. Pending matters (.../1_applications-and-other-pending-matters/pending-matters) lists what is open now.

Not scripted here: the Public Utilities Regulatory Authority (PURA) docket database. Its search is a Lotus XPages app
(https://www.dpuc.state.ct.us/SearchDB.nsf/XP_AllDocket_View.xsp) that opens through the fetch ladder but answers a search only through
a session and a partial page refresh, and shows 100 results at most. See the human wall in coverage.json.

Steps:
  1. Read the three lists and the pending matters page, keep entries decided or filed since --since that look like generation.
  2. Read the case page of every kept entry and download up to --docs PDFs (application, decision, findings first) into
     scopes/us-ct/work/psc/<case>/, extract text with pdftotext and keep megawatt, maker, in-service and retirement lines.
  3. Match every entry to the scope's GEM plants (name pattern, owner and town) and write batches/us-ct/harvest/psc_dockets.json (the
     shared shape build_state_brief.py reads) and psc_dockets.md.

Offline: `python scopes/us-ct/harvest_psc.py --match-only` rebuilds the json and md from the saved json and saved texts, no network.
A full run reads about 80 case pages and 200 PDFs, under 30 minutes.
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, docket_cache, get, merge_facts  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-ct"
STATE = "Connecticut"
BASE = "https://portal.ct.gov"
LISTS = {
    "docket-500-999": f"{BASE}/csc/decisions/docketlists/docket-list-nos500-999",
    "petition-1000-1499": f"{BASE}/csc/decisions/petition-lists/petition-list-1000-1499?archived=true",
    "petition-1500-1999": f"{BASE}/csc/decisions/petition-lists/petition-list-1500-1999",
}
PENDING = f"{BASE}/csc/1_applications-and-other-pending-matters/pending-matters"

GEN = re.compile(r"generat|power plant|energy center|fuel cell|peak|combustion|turbine|cogeneration|combined cycle|trash-to-energy|biomass|"
                 r"data cent|emergency|backup|natural gas|\bMW\b|megawatt", re.I)
SOLAR_ONLY = re.compile(r"solar|photovoltaic|battery energy storage|energy storage|telecommunications|tower|wireless|transmission line|substation", re.I)
GAS_WORDS = re.compile(r"natural gas|fuel cell|combustion|turbine|combined cycle|peak|cogeneration|emergency|backup|data cent|trash-to-energy|biomass", re.I)
# GEM plant name -> pattern for a case title (Council titles name the applicant, project and town)
PLANT_RX = {
    "A L Pierce power station": r"pierce|connecticut municipal electric energy",
    "Algonquin Windsor Locks power station": r"windsor locks.*(?:cogeneration|generat)|algonquin power windsor|ahlstrom",
    "Bridgeport Energy Project": r"bridgeport energy",
    "Bridgeport Harbor Station": r"bridgeport harbor|gb ii connecticut|alpha generation.*bridgeport|psegp? power.*bridgeport",
    "CPV Towantic energy center": r"towantic",
    "Capitol District energy center": r"capitol district",
    "Devon Station power station": r"\bdevon\b",
    "GenConn Devon power station": r"genconn.*devon|devon.*genconn",
    "GenConn Middletown power station": r"genconn.*middletown|middletown.*genconn",
    "Killingly energy center": r"killingly energy|nte connecticut|vitis",
    "Kleen Energy Systems Project": r"kleen",
    "Lake Road generating plant (CT)": r"lake road",
    "Middletown power station": r"middletown power|alpha generation.*middletown",
    "Milford power project": r"milford power",
    "Montville power station": r"montville power|alpha generation.*montville",
    "New Haven Harbor power station": r"new haven harbor|gb ii new haven|alpha generation.*new haven",
    "Wallingford Energy power station": r"wallingford energy",
    "Waterbury Generation power station": r"waterbury generation",
}


# ---------------------------------------------------------------- parsers ---

def parse_list(page, base=BASE):
    """A Council list page -> [{docket, kind, number, title, applicant, town, status, decided, url, pdfs:[{label,url}]}], one per
    paragraph or list item that starts with DOCKET NO. or PETITION NO."""
    out = []
    for m in re.finditer(r"<(?:p|li)(?:\s[^>]*)?>(.*?)</(?:p|li)>", page, re.S):
        raw = m.group(1)
        text = clean_ws(clean(raw))
        h = re.match(r"(DOCKET|PETITION)\s+NO\.?\s*([0-9]+[A-Z]?(?:-[A-Z0-9-]+)?)\s*[–—-]\s*(.*)", text, re.S)
        if not h:
            continue
        kind, number, rest = h.groups()
        links = [(htmllib.unescape(u), clean_ws(clean(t))) for u, t in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', raw, re.S)]
        case = next((u for u, t in links if re.search(r"(DOCKET|PETITION)\s+NO", t, re.I) and not re.search(r"\.pdf|/lib/", u, re.I)), "")
        pdfs = [{"label": t, "url": (u if u.startswith("http") else base + u)} for u, t in links if re.search(r"\.pdf|/lib/", u, re.I)]
        st = re.search(r"\b(Approved|Denied|Withdrawn|Dismissed|Granted|Terminated)\s+(\d\d/\d\d/\d\d)\b", rest)
        decided = L.date_us(st.group(2)) if st else ""
        title = re.sub(r"\s*\(\s*(?:Decision|Findings|Opinion)[^)]*\)", "", rest)
        title = re.sub(r"\b(Approved|Denied|Withdrawn|Dismissed|Granted|Terminated)\s+\d\d/\d\d/\d\d.*$", "", title).strip()
        who = re.match(r"(.*?)(?: application| petition| request| notice)", title, re.I)
        bold = re.findall(r"<strong>([^<]+)</strong>", raw)
        out.append({"docket": f"CSC {kind.title()} {number}", "kind": kind.lower(), "number": number, "title": title[:700],
                    "utility": clean_ws(who.group(1)) if who else "", "town": clean_ws(clean(bold[-2])) if len(bold) > 1 and st else "",
                    "status": st.group(1) if st else "pending or no decision date listed", "decided": decided,
                    "filed": decided, "url": case if case.startswith("http") else (base + case if case else ""), "pdfs": pdfs})
    return out


def parse_case_page(page, base=BASE):
    """A case page -> [{label, url}] of the PDFs it links, newest listing order kept."""
    seen, out = set(), []
    for u, t in re.findall(r'<a [^>]*href="([^"]+\.pdf[^"]*)"[^>]*>(.*?)</a>', page, re.S | re.I):
        u = htmllib.unescape(u)
        u = u if u.startswith("http") else base + u
        if u in seen:
            continue
        seen.add(u)
        out.append({"label": clean_ws(clean(t))[:160] or u.rsplit("/", 1)[-1], "url": u})
    return out


def doc_priority(d):
    s = (d["label"] + " " + d["url"]).lower()
    for i, k in enumerate(("decision and order", "decision_and_order", "d&o", "findings", "petition", "application", "opinion", "staff report", "interrogator")):
        if k in s:
            return i
    return 20


def pick_docs(docs, limit):
    return sorted(docs, key=doc_priority)[:limit]


def is_key(d):
    t = d.get("title") or ""
    if d.get("seed"):
        return True
    if SOLAR_ONLY.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(GEN.search(t))


FIRST_NUMBER = {"petition": 1380, "docket": 480}  # about January 2020; the lists give a date only for decided entries


def num(e):
    m = re.match(r"\d+", e["number"])
    return int(m.group(0)) if m else 0


def keep_since(e, since):
    if e["decided"]:
        return e["decided"] >= since
    return num(e) >= FIRST_NUMBER[e["kind"]]


def match_docket(plant, d, rules=None):
    rx = (rules or {}).get(plant["id"], {}).get("rx")
    head = f"{d.get('title', '')} {d.get('town', '')} {d.get('seed', '')}"
    if rx and re.search(rx, head, re.I):
        return "plant name or owner in the docket title"
    return None


def plant_rules(plants):
    rules = L.resolve_rules(plants, {k: v for k, v in PLANT_RX.items()})
    return rules


# ------------------------------------------------------------------ build ---

def saved_text(folder, url):
    p = folder / (L.slug(url.rsplit("/", 1)[-1].split("?")[0]) + ".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def read_documents(folder, docs):
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for d in docs:
        name = L.slug(d["url"].rsplit("/", 1)[-1].split("?")[0])
        state, text = L.get_pdf(d["url"], folder / (name if name.lower().endswith(".pdf") else name + ".pdf"), "harvest_psc: Siting Council filing PDF")
        out.append({"label": d["label"], "url": d["url"], "state": state})
    return out


def docket_record(rec, cache):
    d = dict(rec)
    folder = cache / L.slug(d["docket"])
    parts, blob = [], []
    for f in d.get("filings") or []:
        text = saved_text(folder, f["url"])
        if text.strip():
            f["facts"] = L.docket_facts(text)
            parts.append(f["facts"])
            blob.append(text)
    d["facts"] = merge_facts(parts) if parts else {}
    d["text_blob"] = " ".join(blob)
    d.setdefault("filings", [])
    return d


def write_outputs(hv, since, dockets, plants, stamp, harvested=None):
    rules = plant_rules(plants)
    return L.write_psc(hv, "Connecticut Siting Council dockets and petitions", since, dockets, plants, stamp,
                       lambda p, d: match_docket(p, d, rules), is_key, harvested)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2020-01-01", help="keep entries decided on or after this date, and entries with no date")
    ap.add_argument("--docs", type=int, default=4, help="PDFs read per case")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many cases (smoke run)")
    ap.add_argument("--no-docs", action="store_true")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and saved texts, no network")
    args = ap.parse_args()
    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = write_outputs(hv, saved.get("since", args.since), dockets, plants, time.strftime("%Y-%m-%d"), saved.get("harvested"))
        L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched")
        return
    entries = {}
    for key, url in LISTS.items():
        p = get(url, timeout=300)
        rows = parse_list(p.text) if p.status == "200" else []
        L.log(f"{key}: {len(rows)} entries (status {p.status})")
        for r in rows:
            entries[r["docket"]] = r
    pend = get(PENDING, timeout=300)
    pending_urls = set(re.findall(r'href="([^"]*(?:docket-no|/pe\d+)[^"]*)"', pend.text or "")) if pend.status == "200" else set()
    L.log(f"{len(pending_urls)} pending matters linked")
    rules = plant_rules(plants)
    want = [e for e in entries.values() if keep_since(e, args.since) and (is_key(e) or any(match_docket(p, e, rules) for p in plants))]
    L.log(f"{len(entries)} entries, {len(want)} kept")
    if args.limit:
        want = want[: args.limit]
    records = []
    for e in sorted(want, key=lambda x: (x["kind"], -num(x))):
        rec = dict(e)
        rec["filings"] = []
        if e["url"] and not args.no_docs:
            cp = get(e["url"], timeout=180)
            docs = parse_case_page(cp.text) if cp.status == "200" else []
            docs = docs + [d for d in e["pdfs"] if d["url"] not in {x["url"] for x in docs}]
            rec["document_count"] = len(docs)
            rec["filings"] = read_documents(cache / L.slug(e["docket"]), pick_docs(docs, args.docs))
        records.append(rec)
        L.log(f"{e['docket']}: {e['title'][:80]}")
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    L.log("done")


if __name__ == "__main__":
    main()
