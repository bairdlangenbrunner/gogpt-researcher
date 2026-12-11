"""
Harvest Rhode Island Public Utilities Commission dockets and Energy Facility Siting Board (EFSB) dockets before a research sweep (scope us-ri).

The Siting Board (three members, staffed by the Commission) licenses every major energy facility: a generating plant of 40 MW or more,
a transmission line of 69 kV or more, and some storage and LNG facilities. Its docket numbers are SB-YYYY-NN. The Commission's own
dockets (YY-NN-XX, with a letter code: EL electric, NG gas, GE gas and electric, EE efficiency, REG renewable programs, TL tariffs,
GEN general) hold utility filings, power purchase agreements, standard offer and system planning. What was found on 2026-12-10, no
login and no script engine, both sites open through fetch.py (Drupal behind Cloudflare, browser-fingerprint step):

  1. EFSB page https://ripuc.ri.gov/general-information/efsb: a table of newer dockets (SB-2022 to SB-2026, number, description, status)
     and a list of older docket pages (/efsb/2019_SB_05.html), back to SB-2012-01. Each docket page lists every filing as a PDF.
  2. Commission docket menu https://ripuc.ri.gov/events-and-actions/commission-dockets: one table of every docket since 2020 (and a few
     older numbers), with the party, the title and the filing date in the title. Each docket page lists its filings as PDFs.

Steps:
  1. Read both lists, keep entries since --since that look like generation, siting, supply, procurement, plans or large loads.
  2. Read the docket page of every kept entry and download up to --docs PDFs (application, order, advisory opinion first) into
     scopes/us-ri/work/psc/<docket>/, extract text with pdftotext and keep megawatt, maker, in-service and retirement lines.
  3. Match every entry to the scope's GEM plants (name pattern) and write batches/us-ri/harvest/psc_dockets.json (the shared shape
     build_state_brief.py reads) and psc_dockets.md.

Offline: `python scopes/us-ri/harvest_psc.py --match-only` rebuilds the json and md from the saved json and saved texts, no network.
A full run reads about 60 docket pages and 150 PDFs, under 30 minutes.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from paths import load_scope_module  # noqa: E402
from harvest_lib import REPO, docket_cache, get, merge_facts  # noqa: E402

R = load_scope_module("us-ri", "ri_lib")
L = R.NE
SCOPE = "us-ri"
STATE = "Rhode Island"
EFSB_URL = f"{R.PUC}/general-information/efsb"
DOCKETS_URL = f"{R.PUC}/events-and-actions/commission-dockets"

GEN = re.compile(r"generat|power plant|energy center|peak|combustion|turbine|cogeneration|combined cycle|biomass|landfill gas|fuel cell|data cent|large load|"
                 r"emergency|backup|natural gas|\bMW\b|megawatt|power purchase|long[- ]term contract|resource plan|least[- ]cost|system reliability|"
                 r"procurement|offshore wind|energy facility|major energy facility|retire|Manchester Street|Ocean State|Invenergy|Clear River|"
                 r"Tiverton|Johnston|Burrillville|Constellation|Rhode Island State Energy|RISEC|Block Island|Pascoag|Clear River Electric", re.I)
NOT_GEN = re.compile(r"solar|photovoltaic|battery|storage|transmission line|substation|tap line|master construction|rebuild|water|wastewater|telecom|"
                     r"demand side|energy efficiency|rate case|tariff advice|infrastructure, safety|reconciliation|termination of residential", re.I)
GAS_WORDS = re.compile(r"natural gas|combustion|turbine|combined cycle|peak|cogeneration|emergency|backup|data cent|biomass|landfill gas|fuel cell|Manchester Street|"
                       r"power plant|generating", re.I)
PLANT_RX = {
    "Manchester Street power station": r"manchester street",
    "Ocean State power station": r"ocean state power",
    "Ocean State power station II": r"ocean state power",
    "Pawtucket Power Associates power station": r"pawtucket power",
    "Rhode Island State energy center": r"rhode island state energy|risec|state energy center",
    "Tiverton power plant": r"tiverton power|tiverton.*(?:power|generat|energy)",
}


def date_in(title):
    m = re.search(r"\((?:filed\s*)?(\d{1,2}/\d{1,2}/\d{2,4})\)", title or "")
    return L.date_us(m.group(1)) if m else ""


def is_key(d):
    t = f"{d.get('title', '')} {d.get('utility', '')}"
    if d.get("seed"):
        return True
    if NOT_GEN.search(t) and not GAS_WORDS.search(t):
        return False
    return bool(GEN.search(t))


def keep_since(e, since):
    if e["docket"].startswith("EFSB"):
        m = re.search(r"SB-(\d{4})", e["number"])
        return bool(m) and int(m.group(1)) >= int(since[:4]) - 8   # siting cases run for years: keep Clear River (2015) and its successors
    f = date_in(e["title"])
    return (f or f"{e.get('year', 2020)}-06-30") >= since


def plant_rules(plants):
    return L.resolve_rules(plants, dict(PLANT_RX))


def match_docket(plant, d, rules=None):
    rx = (rules or {}).get(plant["id"], {}).get("rx")
    head = f"{d.get('title', '')} {d.get('utility', '')} {d.get('seed', '')}"
    return "plant name or owner in the docket title" if rx and re.search(rx, head, re.I) else None


def saved_text(folder, url):
    p = folder / (L.slug(url.rsplit("/", 1)[-1].split("?")[0]) + ".txt")
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def doc_priority(d):
    s = (d["label"] + " " + d["url"]).lower()
    for i, k in enumerate(("order", "advisory opinion", "application", "petition", "siting report", "power purchase", "agreement", "plan", "testimony")):
        if k in s:
            return i
    return 20


def read_documents(folder, docs):
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for d in docs:
        name = L.slug(d["url"].rsplit("/", 1)[-1].split("?")[0])
        state, text = L.get_pdf(d["url"], folder / (name if name.lower().endswith(".pdf") else name + ".pdf"), "harvest_psc: Commission or Siting Board filing PDF")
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
    return L.write_psc(hv, "Rhode Island Public Utilities Commission and Energy Facility Siting Board dockets", since, dockets, plants, stamp,
                       lambda p, d: match_docket(p, d, rules), is_key, harvested)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--since", default="2020-01-01", help="keep Commission dockets filed on or after this date; Siting Board dockets from eight years earlier")
    ap.add_argument("--docs", type=int, default=4, help="PDFs read per docket")
    ap.add_argument("--limit", type=int, default=0, help="read at most this many dockets (smoke run)")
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
    p = get(EFSB_URL, timeout=300)
    rows = R.parse_efsb_list(p.text) if p.status == "200" else []
    L.log(f"EFSB: {len(rows)} dockets (status {p.status})")
    for r in rows:
        entries[r["docket"]] = {**r, "utility": "", "filed": "", "year": int(r["number"][3:7])}
    p = get(DOCKETS_URL, timeout=300)
    rows = R.parse_puc_docket_list(p.text) if p.status == "200" else []
    L.log(f"Commission: {len(rows)} dockets (status {p.status})")
    for r in rows:
        entries[r["docket"]] = {**r, "filed": date_in(r["title"]), "status": ""}
    rules = plant_rules(plants)
    want = []
    for e in entries.values():
        if e["docket"].startswith("EFSB") and not e["title"]:
            dp = get(e["url"], timeout=180)
            if dp.status == "200":
                info = R.parse_efsb_docket(dp.text)
                e["title"] = info["title"] or info["heading"]
        if keep_since(e, args.since) and (is_key(e) or any(match_docket(pl, e, rules) for pl in plants)):
            want.append(e)
    L.log(f"{len(entries)} dockets, {len(want)} kept")
    if args.limit:
        want = want[: args.limit]
    records = []
    for e in want:
        rec = dict(e)
        rec["filings"] = []
        if e["url"] and not args.no_docs:
            cp = get(e["url"], timeout=180)
            docs = R.parse_efsb_docket(cp.text)["documents"] if cp.status == "200" else []
            rec["document_count"] = len(docs)
            rec["filings"] = read_documents(cache / L.slug(e["docket"]), sorted(docs, key=doc_priority)[: args.docs])
        records.append(rec)
        L.log(f"{e['docket']}: {e['title'][:80]}")
    dockets = [docket_record(r, cache) for r in records]
    by_plant, unmatched = write_outputs(hv, args.since, dockets, plants, time.strftime("%Y-%m-%d"))
    L.log(f"{sum(1 for v in by_plant.values() if v)} plants with dockets; {len(unmatched)} unmatched generation dockets")
    L.log("done")


if __name__ == "__main__":
    main()
