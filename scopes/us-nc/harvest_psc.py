"""
Harvest North Carolina Utilities Commission (NCUC) dockets before a research sweep (scope us-nc).

The NCUC approves a certificate of public convenience and necessity (CPCN) for every generating plant, utility or merchant, and hears the
Carolinas Resource Plan, the Dominion Energy North Carolina plan and the large load (data center) dockets. What was found on 2026-12-10:

  1. The docket system is https://starw1.ncuc.gov (Cloudflare managed challenge). fetch.py earns a clearance cookie through a real Chrome;
     the same cookie and User-Agent replayed from curl_cffi open every page and every ViewFile.aspx PDF (see scopes/us-nc/nc_lib.py, class NCUC).
  2. Search for Dockets (/NCUC/page/Dockets/portal.aspx) is an ASP.NET form: docket number (a prefix match written "E-2 Sub 1349"), company
     name, date filed on or after. Ten rows a page, oldest first, every page reachable by postback.
  3. A docket page (DocketDetails.aspx?DocketId=<guid>) gives the number, opened date, status, description and companies. Its Documents tab
     (page/docket-docs/PSC/DocketDetails.aspx?DocketId=<guid>) lists every filing and order with a ViewFile.aspx address, 100 a page.

Steps:
  1. Search by company (Duke Energy Progress, Duke Energy Carolinas, Dominion Energy North Carolina, the cooperatives and the project
     companies) and by docket prefix (E-100 resource plans, EC-, E-34) for dockets filed on or after --since, and read every seed docket by number.
  2. Keep the dockets whose title is about generation, a certificate, a resource plan, a large load or a retirement (or that are seeds).
  3. For each kept docket read the docket page and the Documents tab, download up to --docs filings (applications and orders first, then the
     newest testimony, reports and notices) into scopes/us-nc/work/psc/<docket>/, extract text with pdftotext and keep the megawatt, equipment,
     in-service and retirement lines.
  4. Match every docket to the scope's GEM plants and write batches/us-nc/harvest/psc_dockets.json (the shared list shape build_state_brief.py
     reads: dockets with docket, utility, filed, title, facts and matched, by_plant, unmatched_generation) and psc_dockets.md.

Offline: `python scopes/us-nc/harvest_psc.py --match-only` rebuilds the json and md from the saved json and the saved filing texts under
scopes/us-nc/work/psc/, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "us-nj"))
import nc_lib as nc  # noqa: E402
import njde_lib as lib  # noqa: E402
from harvest_lib import REPO, docket_cache, log_download  # noqa: E402

SCOPE = "us-nc"
STATE = "North Carolina"

# Dockets known on 2026-12-10, read whether or not a search finds them. Keys are docket numbers as the NCUC writes them.
SEEDS = {
    "E-2 Sub 1318": "Roxboro combined cycle block 1 certificate, 1,360 MW, Person County (Duke Energy Progress and NCEMC)",
    "E-2 Sub 1349": "Roxboro combined cycle block 2 certificate, 1,360 MW, Person County; order of October 2025, ongoing cost review filed October 2026",
    "EC-67 Sub 57": "NCEMC share of the Roxboro combined cycle block 2 (Joint Application of DEP and NCEMC)",
    "EC-67 Sub 55": "NCEMC share of the Roxboro combined cycle block 1",
    "E-2 Sub 1395": "Sherwood H Smith Jr unit 7, 240 MW simple cycle turbine, Richmond County",
    "E-2 Sub 1420": "255 MW simple cycle turbine at 198 Energy Way, Hamlet, Richmond County (filed 2026-12-03, not in GEM)",
    "EC-67 Sub 58": "860 MW at 749 Blewett Falls Road, Lilesville, Anson County (filed 2026-10-13, not in GEM)",
    "E-7 Sub 1297": "Marshall combustion turbines, 850 MW, Terrell, Catawba County",
    "E-7 Sub 1330": "850 MW at 1555 Dukeville Road, Salisbury, Rowan County (Buck combustion turbines)",
    "E-7 Sub 1352": "Duke Energy Carolinas certificate of environmental compatibility, filed 2026-02-16",
    "E-7 Sub 1357": "Duke Energy Carolinas need determination for a 1,365 MW combined cycle in Anderson County, South Carolina",
    "E-7 Sub 1368": "Duke Energy Carolinas certificate for a 2,730 MW natural gas generating facility, filed 2026-09-28",
    "E-7 Sub 1372": "Duke Energy Carolinas certificate of environmental compatibility, filed 2026-10-26",
    "E-100 Sub 207": "2025 Biennial Carolinas Resource Plan (Duke Energy Carolinas and Duke Energy Progress)",
    "E-100 Sub 204": "Dominion Energy North Carolina 2024 Integrated Resource Plan",
    "E-100 Sub 220": "Dominion Energy North Carolina 2026 Integrated Resource Plan",
    "E-100 Sub 208": "Large Load Additions (data centers)",
}
COMPANIES = ["Duke Energy Progress", "Duke Energy Carolinas", "Dominion Energy North Carolina", "North Carolina Electric Membership",
             "North Carolina Municipal Power", "ElectriCities", "Vitis", "Energy Storage Solutions", "Natelli", "Tapaha", "Fayetteville Public Works",
             "Greenville Utilities", "Central Electric Membership", "Piedmont Natural Gas", "Enbridge Gas", "Google", "Apple", "Microsoft", "Amazon"]
PREFIXES = ["E-100", "EC-", "E-34"]
KEEP_DOC = re.compile(r"application|petition|order|testimony|exhibit|notice|report|plan|certificate|motion|comments|brief|proposed|supplement", re.I)
FIRST_DOC = re.compile(r"application|petition|order granting|order issuing|order approving|certificate|resource plan|plan", re.I)
MIN_DATE = "2023-01-01"
UTILITY = {"E-2": "Duke Energy Progress", "E-7": "Duke Energy Carolinas", "E-22": "Dominion Energy North Carolina", "EC-67": "Duke Energy Progress and NCEMC",
           "E-100": "generic electric docket", "E-34": "North Carolina Electric Membership Corporation"}


def log(msg):
    print(msg, flush=True)


def base_docket(label):
    """'E-2 Sub 1349A' -> 'E-2 Sub 1349' (the suffix dockets hold exhibits and consumer statements)."""
    return re.sub(r"(?<=\d)[A-Z]{1,2}$", "", label)


def utility_of(label, companies=""):
    for k in sorted(UTILITY, key=len, reverse=True):
        if label.startswith(k + " "):
            return UTILITY[k]
    return clean_first(companies)


def clean_first(companies):
    return (companies or "").split("  ")[0][:80]


def pick_docs(docs, limit):
    """Filings to download: skip confidential exhibits; applications and orders first, then the newest."""
    ok = [d for d in docs if d["files"] and KEEP_DOC.search(d["description"]) and "CONFIDENTIAL" not in d["description"].upper()]
    first = [d for d in ok if FIRST_DOC.search(d["description"]) or d["kind"] == "Order"]
    rest = [d for d in ok if d not in first]
    first.sort(key=lambda d: d["date"])
    rest.sort(key=lambda d: d["date"], reverse=True)
    out = first[:max(2, limit // 2)] + rest
    seen, res = set(), []
    for d in out:
        if d["document_id"] not in seen:
            seen.add(d["document_id"])
            res.append(d)
    return res[:limit]


def read_docket(client, rec, cache, docs_limit, download=True):
    """Download and read the filings that matter in one docket."""
    folder = cache / lib.slug(rec["docket"])
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for d in pick_docs(rec["docs"], docs_limit):
        f = d["files"][0]
        pdf, txt = folder / f"{f['id']}.pdf", folder / f"{f['id']}.txt"
        text = txt.read_text(encoding="utf-8", errors="replace") if txt.exists() else ""
        state = "read" if text.strip() else "not downloaded"
        if not text and download and client.download(f["id"], pdf):
            text = lib.pdf_text(pdf)
            txt.write_text(text, encoding="utf-8")
            log_download(txt, f["url"], "harvest_psc: text of the saved PDF")
            state = "read" if text.strip() else "saved, no text layer"
        out.append({"description": f"{d['kind']}: {d['description']}"[:200], "date": d["date"], "id": f["id"], "url": f["url"],
                    "file": f"{f['id']}.txt" if text.strip() else "", "state": state, "facts": lib.doc_facts(text) if text.strip() else {}})
    return out


CERT_TITLE = re.compile(r"\bCPCN\b|certificate of (public convenience|environmental)|\d[\d,.]*\s*(MW|megawatt)", re.I)


def seed_text(label, title):
    """Why a docket is read: the hand-written seed reason, or a plain phrase for a certificate docket (NCUC titles often say CPCN and a size
    but never 'generating'; the shared matcher needs a generation word to tie a docket to a plant)."""
    if SEEDS.get(label):
        return SEEDS[label]
    return "certificate for a generating facility (title says CPCN or a size in MW)" if CERT_TITLE.search(title or "") else ""


def make_record(row, info, docs, terms, label):
    return {"docket": label, "docket_id": row["id"], "utility": utility_of(label, info.get("companies", "")), "filed": info.get("opened") or row["filed"],
            "title": info.get("title") or row["title"], "status": info.get("status", ""), "url": row["url"], "terms": sorted(terms),
            "terms_hold_plant_name": False, "seed": seed_text(label, info.get("title") or row["title"]), "companies": info.get("companies", "")[:300],
            "docs": [{"kind": d["kind"], "description": d["description"][:200], "date": d["date"], "document_id": d["document_id"], "files": d["files"][:2]}
                 for d in docs[:150]]}


def is_generation(title):
    t = title or ""
    if re.search(r"^(Consumer Statement|Exhibit|Reports?$)", t, re.I):
        return False
    return bool(lib.GEN_STYLE.search(t) or CERT_TITLE.search(t)) and not (lib.WIRES.search(t) and not re.search(r"generat|power plant|combined|combustion", t, re.I))


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default=MIN_DATE, help="dockets filed on or after this date (yyyy-mm-dd)")
    ap.add_argument("--docs", type=int, default=6, help="filings read per docket")
    ap.add_argument("--max-dockets", type=int, default=60, help="dockets read in full (the rest are listed only)")
    ap.add_argument("--companies", help="comma-separated company names instead of the built-in list")
    ap.add_argument("--only-seeds", action="store_true", help="read the seed dockets only (a quick test)")
    ap.add_argument("--no-docs", action="store_true", help="dockets and document lists only, no PDF downloads")
    ap.add_argument("--match-only", action="store_true", help="rebuild psc_dockets.json and .md from the saved json and filing texts, no network")
    args = ap.parse_args()

    cache = docket_cache(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    hv.mkdir(parents=True, exist_ok=True)
    plants = lib.load_plants(STATE)
    pats = lib.plant_patterns(plants, PLANT_EXTRA)
    terms = list(PREFIXES) + (args.companies.split(",") if args.companies else COMPANIES)
    if args.match_only:
        saved = json.loads((hv / "psc_dockets.json").read_text(encoding="utf-8"))
        dockets = [lib.docket_record(d, cache) for d in saved.get("dockets") or []]
        by_plant, unmatched = lib.write_psc_outputs(hv, "North Carolina Utilities Commission", saved.get("since", args.since), saved.get("terms") or terms,
                                                    dockets, plants, pats, time.strftime("%Y-%m-%d"), set(SEEDS.values()), saved.get("harvested"))
        log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
        return

    client = nc.NCUC()
    found = {}  # label -> (row, terms)

    def add(row, term):
        if row["filed"] and row["filed"] < args.since and base_docket(row["docket"]) not in SEEDS:
            return
        label = row["docket"]
        if label in found and found[label][0]["id"] != row["id"]:
            label = f"{label} ({row['id'][:4]})"
        found.setdefault(label, (row, set()))[1].add(term)

    for seed in SEEDS:
        rows = client.search(docketNumberTextBox=seed, max_pages=2)
        hit = [r for r in rows if r["docket"] == seed]
        for r in hit[:1]:
            add(r, "seed")
        log(f"seed {seed}: {'found' if hit else 'NOT found'}")
    if not args.only_seeds:
        since_us = f"{int(args.since[5:7])}/{int(args.since[8:10])}/{args.since[:4]}"
        for t in PREFIXES:
            rows = client.search(docketNumberTextBox=t, filedOnOrAfterTextBox=since_us)
            for r in rows:
                add(r, t)
            log(f"docket prefix {t}: {len(rows)} dockets since {args.since}")
        for t in (args.companies.split(",") if args.companies else COMPANIES):
            rows = client.search(companyNameTextBox=t, filedOnOrAfterTextBox=since_us)
            for r in rows:
                add(r, t)
            log(f"company {t}: {len(rows)} dockets since {args.since}")
    dockets = []
    keep = [(label, row, tm) for label, (row, tm) in sorted(found.items()) if "seed" in tm or is_generation(row["title"])]
    log(f"{len(found)} dockets found, {len(keep)} about generation, a certificate, a plan or a seed")
    for n, (label, row, tm) in enumerate(keep):
        info = client.docket_page(row["id"])
        if info is None:
            dockets.append({"docket": label, "error": "docket page not read after three tries", "terms": sorted(tm), "url": row["url"]})
            continue
        docs = client.docket_documents(row["id"])
        rec = make_record(row, info, docs, tm, label)
        if n < args.max_dockets:
            rec["filings"] = read_docket(client, rec, cache, args.docs, download=not args.no_docs)
        dockets.append(lib.docket_record(rec, cache))
        log(f"{label}: {rec['title'][:90]} ({len(docs)} filings listed, {len(rec.get('filings', []))} read)")
    # dockets found but not about generation are kept as one-line rows so the list is complete
    for label, (row, tm) in sorted(found.items()):
        if not any(d["docket"] == label for d in dockets):
            dockets.append({"docket": label, "docket_id": row["id"], "utility": utility_of(label), "filed": row["filed"], "title": row["title"], "status": "",
                            "url": row["url"], "terms": sorted(tm), "terms_hold_plant_name": False, "seed": "", "filings": []})
    by_plant, unmatched = lib.write_psc_outputs(hv, "North Carolina Utilities Commission", args.since, terms, dockets, plants, pats, time.strftime("%Y-%m-%d"),
                                                set(SEEDS.values()))
    log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    log("done")


# Hand-checked name patterns that replace the automatic ones (the automatic pattern is the plant name without generic words).
PLANT_EXTRA = {
    "L100000104086": [r"\broxboro\b", r"person county"],
    "L100000104073": [r"\bbuck\b", r"dukeville road"],
    "L100000104082": [r"\bmarshall\b", r"\bterrell\b", r"highway 150 e"],
    "L100001080696": [r"belews"],
    "L100000401885": [r"sherwood h?\.? ?smith", r"richmond county", r"energy way", r"\bhamlet\b"],
    "L100000402129": [r"ncemc.*hamlet", r"hamlet (plant|generating)"],
    "L100000401861": [r"lincoln (combustion|ct|county comb)", r"\blcts\b"],
    "L100000104075": [r"\brogers\b", r"cliffside"],
    "L100000401863": [r"rockingham (county )?(ct|comb)", r"reidsville"],
    "L100000402425": [r"reidsville", r"vitis"],
    "L100000402128": [r"anson (county )?(plant|generat)"],
    "L100000402288": [r"plant rowan", r"rowan power station"],
    "L100001080712": [r"gastonia energy", r"vitis"],
    "L100001080698": [r"davie[- ]davidson", r"natural gas.{0,120}davie county", r"davie county.{0,80}(natural gas|combined cycle)"],
    "L100000401883": [r"\bsutton\b"],
    "L100000104080": [r"h\.? ?f\.? lee", r"\blee (steam|plant|energy|combined)"],
    "L100000409223": [r"rosemary"],
    "L100000401886": [r"wayne county (power|plant|station)"],
    "L100001083380": [r"tapaha", r"google.{0,20}lenoir"],
    "L100001083381": [r"new hill digital", r"natelli"],
    "L100001080716": [r"kingsboro"],
    "L100001080720": [r"tarboro netzero"],
    "L100001080717": [r"fayetteville netzero"],
}


if __name__ == "__main__":
    main()
