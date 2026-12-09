"""
Harvest Massachusetts air permit records before a research sweep (scope us-ma).

The Massachusetts Department of Environmental Protection (MassDEP) posts air permits as PDF lists on mass.gov. What was found on
2026-12-09 (mass.gov refuses plain requests; scripts/fetch.py reads it through its browser-impersonation step, and its PDFs the same way):

  1. Operating permit facilities. https://www.mass.gov/lists/massachusetts-operating-permit-facilities is a list of download links, one
     per Title V facility, titled "Town: Company" (for example "Agawam: Berkshire Power Co. LLC"), with a second kind of entry for a
     draft permit or a public notice ("Bellingham: Bellingham Power Generation LLC (draft)", "... (public notice)"). Each PDF is the
     facility's operating permit and its compliance and plan approval history.
  2. Project fact sheets. https://www.mass.gov/lists/project-fact-sheet-repository-massdep-air-permit-applications lists the environmental justice
     fact sheet of each air plan approval application MassDEP asked for one ("Acushnet: P.J. Keating Co. (English), March 2021"): a
     two to four page summary of the project, the equipment and the neighbors. It names new engine and turbine projects before a
     permit is issued.
  3. EPA ECHO air facility service (cross-check only).

Plan approvals (the permits for a new or changed emission source, including minor sources and engine fleets) are issued through the
state's ePLACE portal (https://eplace.eea.mass.gov/CitizenAccess/), an Accela Citizen Access site. Its public search page opens (the
fetch ladder reads it with relaxed certificate checks) but its results come from an ASP.NET form post that this harvester does not
script yet; see the human wall in coverage.json.

Steps:
  1. Read the two lists and the ECHO list.
  2. Match every entry to the scope's GEM plants (RULES below: a "Town: Company" pattern per plant name).
  3. Read the PDF of every matched entry (at most --docs per plant, newest kind first: draft, public notice, then permit) and of power-like
     or data-center-like entries that match no plant (at most 2 each, --unmatched-docs), keep size, engine, turbine and fuel lines.
  4. Write scopes/us-ma/work/permits/<plant_id>.md, _unmatched.md, index.json and the shared batches/us-ma/harvest/facilities.json that
     data_center_fleets.py and build_state_brief.py read.

A full run reads about 60 PDFs and takes about 10 minutes. Nothing here is cited; the addresses it prints are the addresses a note may cite.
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
from harvest_lib import REPO, clean, clean_ws, get, harvest_out  # noqa: E402

L = load_scope_module("us-ct", "ne_lib")
SCOPE = "us-ma"
STATE = "Massachusetts"
OPERATING = "https://www.mass.gov/lists/massachusetts-operating-permit-facilities"
FACT_SHEETS = "https://www.mass.gov/lists/project-fact-sheet-repository-massdep-air-permit-applications"

# GEM plant name -> pattern over the list title "Town: Company". Checked against the lists 2026-12-09. A plant with no rule gets a
# loose pattern from its own name and its town. Plants whose station is not a Title V facility have no entry on the operating list
# (Exelon West Medway II, Waters River, M Street Jet, Kendall Square were not found as separate titles); they are read from the plan approval record by hand.
RULES = {
    "ANP Bellingham Energy Project": r"bellingham: (anp bellingham|bellingham power generation)",
    "ANP Blackstone Energy Project": r"blackstone: (anp|blackstone power)",
    "Berkshire power station": r"agawam: berkshire power",
    "Canal power station": r"sandwich: .*canal|canal (?:station|generating)",
    "Cleary Flood power station": r"taunton: .*(?:municipal|cleary|flood)",
    "Dartmouth Power Associates power station": r"dartmouth: .*power associates|dartmouth power",
    "Dighton power plant": r"dighton: .*power|dighton power",
    "Essential Power Massachusetts station": r"west springfield: .*(?:essential power|naea|power)|essential power",
    "Exelon Medway LLC  power  station": r"medway: ",
    "Exelon West Medway II power station": r"medway: ",
    "Fore River generating station": r"fore river|weymouth: .*(?:calpine|fore river)",
    "Kendall Square power station": r"cambridge: .*(?:kendall|veolia)",
    "M Street Jet power station": r"boston: .*(?:m street|mbta)",
    "MMWEC Simple Cycle Gas Turbine power station": r"peabody: .*(?:municipal light|mmwec)",
    "Masspower power station": r"springfield: .*masspower|indian orchard",
    "Milford power station": r"milford: .*(?:milford power|power)",
    "Millennium power station": r"charlton: .*millennium",
    "Mystic generating station": r"(?:everett|charlestown|boston): .*mystic|mystic (?:generating|station)",
    "Pittsfield Generating power station": r"pittsfield: .*pittsfield generating",
    "Potter Station 2 power station": r"braintree: .*(?:braintree electric|potter)",
    "Salem Harbor Station": r"salem: .*(?:salem harbor|footprint)",
    "Stony Brook power station": r"ludlow: .*(?:mmwec|stony brook)",
    "Tanner Street Generation power station": r"lowell: .*(?:tanner|heorot|power)",
    "Toronto Pearson Airport cogeneration complex": r"bellingham: northeast energy associates",
    "Waters River power station": r"(?:danvers|peabody): .*waters river|waters river",
}
NO_PLAN_APPROVAL = "Plan approvals are in ePLACE, see the human wall in coverage.json."
POWER_TITLE = re.compile(r"power|energy|generat|electric|cogen|turbine|station|peak|data ?cent|compute|cloud|light|utilit|hanscom", re.I)


# ---------------------------------------------------------------- parsers ---

def parse_downloads(page):
    """A mass.gov list page -> [{title, town, company, kind, url}] from its ma__download-link entries. kind is draft, public notice or permit."""
    out = []
    for url, label in re.findall(r'<a\s[^>]*class="ma__download-link__file-link"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        label = re.sub(r"<span class=\"ma__visually-hidden\">.*?</span>", "", label, flags=re.S)
        title = clean_ws(clean(label))
        town, _, company = title.partition(":")
        low = (title + " " + url).lower()
        kind = "draft" if re.search(r"draft", low) else "public notice" if re.search(r"public.?notice", low) else "permit"
        out.append({"title": title, "town": clean_ws(town) if company else "", "company": clean_ws(company) if company else title, "kind": kind, "url": url.strip()})
    return out


# ------------------------------------------------------------------ run ---

def is_power(e):
    return bool(POWER_TITLE.search(e["title"]) or L.DC_NAME.search(e["title"]))


def entry_docs(entries, folder, limit):
    order = {"draft": 0, "public notice": 1, "permit": 2}
    docs = []
    for e in sorted(entries, key=lambda x: order[x["kind"]])[:limit]:
        state, text = L.get_pdf(e["url"], folder / (L.slug(e["url"].split("/doc/")[-1].split("/")[0]) + ".pdf"), "harvest_permits: MassDEP air permit PDF")
        docs.append({"name": f"{e['kind']}: {e['title']}", "url": e["url"], "date": "", "state": state, "facts": L.doc_facts(text) if text else {}, "text": text})
    return docs


def permit_number(text):
    m = re.search(r"(?:Transmittal|Application|Permit)\s*(?:No\.?|Number|#)\s*:?\s*([A-Z]?\d[\dA-Z-]{3,})", text or "")
    return m.group(1) if m else ""


def run(lists, echo, plants, out_dir, hv_dir, docs_per=6, unmatched_docs=2, stamp=None, fetch_docs=entry_docs):
    """lists is {"operating": entries, "fact_sheets": entries}. Network calls happen only in fetch_docs."""
    stamp = stamp or time.strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    docs_dir = out_dir / "docs"
    docs_dir.mkdir(exist_ok=True)
    rules = {}
    by_name = {p["name"]: p for p in plants}
    for name, rx in RULES.items():
        if name in by_name:
            rules[by_name[name]["id"]] = {"rx": rx, "city": ""}
    for p in plants:
        if p["id"] not in rules and not p["plan"]:
            rules[p["id"]] = {"rx": L.auto_rx(p["name"]), "city": ""}
    by_plant = {p["id"]: {"entries": [], "sheets": [], "echo": []} for p in plants}
    un_entries = []
    for key, bucket in (("operating", "entries"), ("fact_sheets", "sheets")):
        for e in lists.get(key, []):
            pid = L.plant_of(rules, e["title"])
            if pid:
                by_plant[pid][bucket].append(e)
            elif key == "operating":
                un_entries.append(e)
    for e in echo or []:
        pid = L.plant_of(rules, e["name"], "")
        if pid:
            by_plant[pid]["echo"].append(e)
    matched, unmatched = [], []
    plant_docs = {}
    for p in plants:
        d = by_plant[p["id"]]
        docs = fetch_docs(d["entries"] + d["sheets"], docs_dir, docs_per) if (d["entries"] or d["sheets"]) else []
        plant_docs[p["id"]] = docs
        for e in d["entries"]:
            mine = [x for x in docs if x["url"] == e["url"]]
            num = permit_number(mine[0]["text"]) if mine else ""
            matched.append(L.contract_facility({"key": f"massdep-{L.slug(e['title'])}", "name": e["company"], "source": "MassDEP operating permit list", "city": e["town"],
                                                "codes": ["Title V"], "permits": [{"number": num or e["title"], "type": e["kind"], "status": "listed"}]}, mine))
    un_lines = []
    for e in un_entries:
        docs = fetch_docs([e], docs_dir, unmatched_docs) if is_power(e) else []
        unmatched.append(L.contract_facility({"key": f"massdep-{L.slug(e['title'])}", "name": e["company"], "source": "MassDEP operating permit list", "city": e["town"],
                                              "codes": ["Title V"], "permits": [{"number": permit_number(docs[0]["text"]) if docs else e["title"], "type": e["kind"], "status": "listed"}]}, docs))
        if is_power(e):
            un_lines.append(f"- {e['title']} ({e['kind']}): {e['url']}")
            for d in docs:
                for k, lab in (("sizes", "size"), ("equipment", "equipment or fuel")):
                    un_lines += [f"  - {lab}: {x}" for x in d["facts"].get(k, [])[:3]]
    for e in echo or []:
        if not L.plant_of(rules, e["name"], "") and not any(L.slug(e["name"]).lower()[:14] in L.slug(u["company"]).lower() for u in un_entries):
            unmatched.append(L.contract_facility({"key": f"echo-{L.slug(e['name'])}", "name": e["name"], "source": "EPA ECHO", "county": e["county"], "city": e["city"], "address": e["street"],
                                                  "codes": ["SIC 4911"] + ([f"NAICS {e['naics']}"] if e["naics"] else []), "permits": []}))
    for p in plants:
        d = by_plant[p["id"]]
        lines = [f"# {p['name']} ({p['id']}), {p['city']}, {p['county']} County", "", f"Air permit records read {stamp}. Addresses are citable as they stand.", ""]
        if not d["entries"] and not d["sheets"]:
            lines.append(f"- No entry on the operating permit list or the fact sheet list matched this plant. {NO_PLAN_APPROVAL}")
        for e in d["entries"] + d["sheets"]:
            lines.append(f"- {'Operating permit list' if e in d['entries'] else 'Fact sheet list'}: {e['title']} ({e['kind']}), {e['url']}")
        for dd in plant_docs[p["id"]]:
            lines.append(f"  - Read ({dd['state']}): {dd['name']}")
            for k, lab in (("sizes", "size"), ("equipment", "equipment or fuel")):
                lines += [f"    - {lab}: {x}" for x in dd["facts"].get(k, [])[:3]]
        lines += [f"- EPA ECHO row (cross-check only): {e['name']}, {e['street']}, {e['city']}, status {e['status']}" for e in d["echo"]]
        (out_dir / f"{p['id']}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "_unmatched.md").write_text("\n".join([f"# Operating permit list entries that match no GEM plant but look like power or data center sites, {stamp}", ""] + (un_lines or ["None."])) + "\n", encoding="utf-8")
    (out_dir / "index.json").write_text(json.dumps({"stamp": stamp, "operating_entries": len(lists.get("operating", [])), "fact_sheets": len(lists.get("fact_sheets", [])),
                                                    "matched_plants": [pid for pid, d in by_plant.items() if d["entries"] or d["sheets"]], "echo_rows": len(echo or [])}, indent=1), encoding="utf-8")
    for m in matched + unmatched:
        for d in m["docs"]:
            d.pop("text", None)
    L.write_facilities(hv_dir, matched, unmatched)
    return by_plant


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    ap.add_argument("--scope", default=SCOPE)
    ap.add_argument("--docs", type=int, default=6, help="PDFs read per matched plant")
    ap.add_argument("--unmatched-docs", type=int, default=2)
    ap.add_argument("--only", help="comma-separated plant names to read documents for (smoke run)")
    ap.add_argument("--no-docs", action="store_true")
    args = ap.parse_args()
    out_dir = REPO / "scopes" / args.scope / "work" / "permits"
    harvest_out(args.scope)
    hv = REPO / "batches" / args.scope / "harvest"
    plants = L.load_plants(STATE)
    lists = {}
    for key, url in (("operating", OPERATING), ("fact_sheets", FACT_SHEETS)):
        p = get(url, timeout=300)
        lists[key] = parse_downloads(p.text) if p.status == "200" else []
        L.log(f"{key}: {len(lists[key])} entries (status {p.status})")
    echo = L.read_echo("MA")
    L.log(f"{len(echo)} ECHO rows")
    fetch = entry_docs
    if args.no_docs:
        fetch = lambda entries, folder, limit: []  # noqa: E731
    elif args.only:
        want = {p["id"] for p in plants if p["name"] in set(args.only.split(","))}
        rules = {p["id"]: RULES.get(p["name"], "") for p in plants if p["id"] in want}

        def fetch(entries, folder, limit):  # noqa: F811
            keep = [e for e in entries if any(rx and re.search(rx, e["title"], re.I) for rx in rules.values())]
            return entry_docs(keep, folder, limit) if keep else []
        args.unmatched_docs = 0
    run(lists, echo, plants, out_dir, hv, docs_per=args.docs, unmatched_docs=args.unmatched_docs, fetch_docs=fetch)
    L.log("done")


if __name__ == "__main__":
    main()
