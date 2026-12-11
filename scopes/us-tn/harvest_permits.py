"""
Harvest Tennessee air permit records before a research sweep (scope us-tn).

Tennessee's air permits sit in five places. What was found on 2026-12-10 (details and the firewall limits in tdec_lib.py):

  1. TDEC Division of Air Pollution Control, https://dataviewers.tdec.tn.gov/dataviewers/f?p=19031 (the complete record for every county
     except the four below): every permit with its documents. Scripted here through tdec_lib.TdecSession (Chrome-earned firewall cookie
     replayed through curl_cffi, the APEX report search, the permit page, the document files). The firewall is rate based, so the
     run paces itself and stops cleanly when it is blocked.
  2. TDEC air notices and hearings, https://www.tn.gov/environment/ppo/air.html: the notice PDFs of proposed permits (113 on 2026-12-10).
  3. Shelby County Health Department Pollution Control (Memphis and all of Shelby County: TVA Allen, xAI Colossus 1 and the second xAI site),
     https://www.shelbytnhealth.com/310/Air-Pollution-Control-Public-Notices: only the current notices (draft permits and application
     evaluations) are posted. There is no permit search. Older permits need a public records request: see the human wall in coverage.json.
  4. Knox County Air Quality Management (public_notices.php), the Chattanooga-Hamilton County Air Pollution Control Bureau (apcb.org public
     notice pages) and Metro Nashville Public Health Pollution Control (nashville.gov news posts titled "Public Notice"): notices only.

Steps:
  1. Search the TDEC report for each search word (TVA, every GEM plant's site words, data center and generation words).
  2. Match every row to a GEM plant (PLANTS below) or list it as unmatched when it looks like a power or data center permit.
  3. For every matched or power-like permit issued since --since (or still open), read the permit page and download the newest documents
     (permit, application, calculations, emission summary), extract text with pdftotext and keep the equipment lines.
  4. Read the notice pages of items 2 to 4 and keep the notices that name a plant, a lead or a power or data center word.
  5. Write scopes/us-tn/work/permits/<plant_id>.md, _unmatched.md, _notices.md, index.json and batches/us-tn/harvest/facilities.json
     (the shared file data_center_fleets.py and build_state_brief.py read).

Offline: `python scopes/us-tn/harvest_permits.py --match-only` rebuilds the markdown, index.json and facilities.json from the saved
rows (work/permits/_rows.json) and the saved document texts, with no network.

Nothing here is cited; the addresses it prints are the addresses a note may cite.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "us-nj"))
import njde_lib as lib  # noqa: E402
import tdec_lib  # noqa: E402
from harvest_lib import REPO, clean, clean_ws, get, harvest_out, log_download, report_failure  # noqa: E402

SCOPE = "us-tn"
STATE = "Tennessee"
TDEC_NOTICES = "https://www.tn.gov/environment/ppo/air.html"
SHELBY_NOTICES = "https://www.shelbytnhealth.com/310/Air-Pollution-Control-Public-Notices"
KNOX_NOTICES = "https://www.knoxcounty.org/airquality/public_notices.php"
APCB_NOTICES = "https://apcb.org/public-notice-announcements/"
NASHVILLE_NEWS = "https://www.nashville.gov/departments/health/news"

# GEM plant -> name pattern (against the permittee or site name) and the county that makes a bare TVA permit a match.
# TVA permits read "Tennessee Valley Authority (TVA) - Kingston Fossil Plant", so a pattern needs only the site word.
PLANTS = {
    "L100000104184": {"rx": r"\ballen\b", "county": "Shelby", "program": "Shelby County Health Department"},
    "L100000402314": {"rx": r"brownsville", "county": "Haywood"},
    "L100001025926": {"rx": r"cheatham county (generation|gas|combustion)|cheatham.*(generation|ct\b)", "county": "Cheatham"},
    "L100001047326": {"rx": r"xai|x\.ai|colossus|ctc property|tulane", "county": "Shelby", "program": "Shelby County Health Department"},
    "L100000104186": {"rx": r"cumberland (fossil|steam|reservation|energy|combined)", "county": "Stewart"},
    "L100000104187": {"rx": r"gallatin", "county": "Sumner"},
    "L100000402317": {"rx": r"gleason", "county": "Weakley"},
    "L100000104188": {"rx": r"john sevier", "county": "Hawkins"},
    "L100001023646": {"rx": r"johnsonville", "county": "Humphreys"},
    "L100000104189": {"rx": r"johnsonville", "county": "Humphreys"},
    "L100001047059": {"rx": r"kingston", "county": "Roane"},
    "L100000402321": {"rx": r"lagoon creek", "county": "Haywood"},
    "L100001089353": {"rx": r"project river", "county": "Bradley"},
}
# TVA's other Tennessee generation sites and neighbors (searched so each TVA permit lands on its plant or in _unmatched.md)
TVA_SITES = ["Bull Run", "Watts Bar", "Sequoyah", "Raccoon Mountain", "Caledonia", "John Sevier", "Allen", "Gallatin", "Johnsonville",
             "Kingston", "Cumberland", "Lagoon Creek", "Brownsville", "Gleason", "Cheatham", "Dyersburg", "Southaven"]
POWER_RX = re.compile(r"power|energy|generat|turbine|combined cycle|cogeneration|electric|utility|fuel cell|compress|plant|station", re.I)
DC_RX = re.compile(r"data ?cent|datacent|compute|cloud|hyperscale|\bai\b|xai|x\.ai|colossus|crypto|bitcoin|meta platforms|google|amazon|"
                   r"microsoft|oracle|vantage|qts|cyrusone|stack infra|aligned|crusoe|lancium|nscale|digital realty|switch\b", re.I)
SEARCH_WORDS = (["Tennessee Valley Authority"] + TVA_SITES +
                ["xAI", "Colossus", "data center", "datacenter", "compute", "cloud", "Meta Platforms", "Google", "Amazon Data", "Microsoft",
                 "Oracle", "Vantage", "QTS", "CyrusOne", "Digital", "Crusoe", "Lancium", "Project River", "Wright", "generating",
                 "power station", "energy center", "cogeneration", "turbine", "combustion", "peaking", "Gas Transmission",
                 "Tennessee Gas Pipeline", "East Tennessee Natural Gas", "Texas Eastern", "Kinder Morgan", "Nashville Gas",
                 "Piedmont Natural Gas", "Chattanooga Gas", "Memphis Light", "Cheatham County", "Weakley", "Haywood", "Humphreys",
                 "Roane", "Stewart", "Sumner", "Hawkins", "Bradley", "Shelby"])
DOC_TYPES = ("Permit", "Application", "Calculations", "Emission Summary", "Statement of Basis", "Fact Sheet", "Public Notice")
EQUIP_RX = re.compile(r"\b(turbine|combustion turbine|combined cycle|engine|generator|genset|boiler|duct burner|heat recovery|"
                      r"reciprocating|emergency|black start)\b.*\b(\d[\d,.]*\s*(MW|kW|MMBtu|hp|horsepower)|source\s*\d+|units?\s*\d+)", re.I)


# ------------------------------------------------------------- parsers ---

def parse_tdec_notices(page):
    """[{name, date, url, label, kind}] for the notice PDFs on the TDEC air notices page."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        href = href.replace("&amp;", "&")
        if "publicnotices" not in href:
            continue
        url = href if href.startswith("http") else "https://www.tn.gov" + href
        if url in seen:
            continue
        seen.add(url)
        stem = url.rsplit("/", 1)[-1].replace(".pdf", "")
        d = re.search(r"(20\d\d)(\d\d)(\d\d)", stem)
        name = re.sub(r"^apc_ppo-?", "", stem)
        name = re.sub(r"-?(pn-)?20\d{6}.*$|-\d{6}[a-z]?$", "", name).replace("-", " ").strip()
        text = clean_ws(clean(label))
        out.append({"name": name, "date": f"{d.group(1)}-{d.group(2)}-{d.group(3)}" if d else "", "url": url, "label": text[:160],
                    "kind": "notice"})
    return out


def parse_local_notices(page, base, rx=r"notice|permit|draft|evaluation|hearing|comment|title v|part 70|construct"):
    """Notice links on a local air program page: [{label, url}] (document files and posts whose label says notice, permit or draft)."""
    out, seen = [], set()
    for href, label in re.findall(r'<a [^>]*href="([^"#]+)"[^>]*>(.*?)</a>', page or "", re.S | re.I):
        href = href.replace("&amp;", "&")
        text = clean_ws(clean(label))
        url = lib.urljoin(base, href)
        if url in seen or not text or len(text) < 6:
            continue
        if not re.search(rx, text + " " + url, re.I) or re.search(r"privacy|copyright|forms|instructions|minimal activity", text, re.I):
            continue
        if not re.search(r"DocumentCenter|\.pdf|/news/|public-notice|notice|wp-content", url, re.I):
            continue
        seen.add(url)
        out.append({"label": text[:200], "url": url})
    return out


# ------------------------------------------------------------ matching ---

def match_row(row, plant_id, cfg):
    """A TDEC row names the plant (pattern) and is TVA's or sits in the plant's county."""
    name = f"{row.get('permittee', '')} {row.get('facility', '')}"
    if not re.search(cfg["rx"], name, re.I):
        return False
    tva = bool(re.search(r"tennessee valley|\btva\b", name, re.I))
    return tva or row.get("county", "").lower() == cfg.get("county", "").lower()


def power_like(row):
    name = row.get("permittee", "")
    return bool(re.search(r"tennessee valley|\btva\b", name, re.I)) or bool(DC_RX.search(name)) or (
        bool(POWER_RX.search(name)) and row.get("category") in ("T5", "CM", "TM", "SM") and bool(re.search(r"electric|power|generat|energy", name, re.I)))


def equipment_lines(text, limit=14):
    return lib.pick_lines(text, EQUIP_RX, limit, lo=20, hi=300)


def doc_summary(text):
    f = lib.doc_facts(text)
    f["equipment"] = equipment_lines(text)
    return f


def facility_record(name, rows, docs, plant=None):
    r0 = rows[0] if rows else {}
    return {"key": f"tdec-{r0.get('facility_id', name)}", "name": name, "source": "TDEC air permit viewer", "company": "",
            "county": r0.get("county", ""), "city": r0.get("city", ""), "address": r0.get("address", ""),
            "codes": sorted({r.get("category", "") for r in rows if r.get("category")}), "ai": r0.get("facility_id", ""),
            "permits": [{"number": r["permit_no"], "type": r["type"], "status": r["status"], "issued": r["issued"]} for r in rows[:30]],
            "docs": [{"name": d["name"], "url": d["url"], "date": d.get("date", "")} for d in docs[:40]],
            "activities": [], "plant": plant or ""}


# --------------------------------------------------------------- writing ---

def write_outputs(rows, permit_docs, notices, plants, out_dir, hv_dir, stamp, blocked=""):
    """Everything the downstream readers load, from the saved rows and documents. Returns (by_plant, unmatched_names)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    by_plant = {p["id"]: [] for p in plants}
    names = {p["id"]: p["name"] for p in plants}
    taken = set()
    for pid, cfg in PLANTS.items():
        if pid not in by_plant:
            continue
        for i, r in enumerate(rows):
            if match_row(r, pid, cfg):
                by_plant[pid].append(i)
                taken.add(i)
    # one TVA site word can fit two GEM plants (Johnsonville): keep the row on both, the note says which
    unmatched = [i for i, r in enumerate(rows) if i not in taken and power_like(r)]
    matched_fac, unmatched_fac = [], []
    for pid, idx in by_plant.items():
        L = [f"# {names[pid]} ({pid}), TDEC air permits, {stamp}", ""]
        prog = PLANTS.get(pid, {}).get("program")
        if prog:
            L += [f"This plant is in a county where {prog} issues the air permits, not TDEC. Rows below, if any, are TDEC rows that matched by "
                  "name only. Read that program's notices in `_notices.md` and ask it for the permit file.", ""]
        if blocked:
            L += [f"Run stopped early: {blocked}", ""]
        if not idx:
            L += ["No TDEC permit matched this plant's name patterns.", ""]
        grouped = {}
        for i in idx:
            grouped.setdefault(rows[i]["facility_id"] or rows[i]["permittee"], []).append(rows[i])
        for fid, rs in grouped.items():
            docs = []
            L += [f"## {rs[0]['permittee']} (facility {fid}, {rs[0]['city']}, {rs[0]['county']} County)", ""]
            for r in sorted(rs, key=lambda x: x["issued"], reverse=True):
                L.append(f"- Permit {r['permit_no']} ({r['type']}, {r['status']}), issued {r['issued'] or 'date not shown'}, expires {r['expires'] or 'none'}: "
                         f"{tdec_lib.PERMIT_PAGE.format(r['permit_id'])}" if r["permit_id"] else f"- Permit {r['permit_no']} ({r['type']})")
                pd = permit_docs.get(r["permit_id"]) or {}
                if pd.get("documents_total", 0) > len(pd.get("documents", [])):
                    L.append(f"  - The permit page lists {pd['documents_total']} documents; this reader listed {len(pd['documents'])} (the newest). "
                             "Open the permit page for the rest.")
                for d in pd.get("documents", []):
                    state = d.get("state", "listed")
                    L.append(f"  - {d['date'] or 'date not shown'} {d['file_type']}: {d['description']}, {d['url']} ({state})")
                    docs.append({"name": f"{d['file_type']}: {d['description']}", "url": d["url"], "date": d["date"]})
                    for k, lab in (("megawatts", "Megawatts"), ("equipment", "Equipment"), ("in_service", "In service")):
                        for x in (d.get("facts") or {}).get(k, [])[:3]:
                            L.append(f"    - {lab}: {x}")
            L.append("")
            matched_fac.append(facility_record(rs[0]["permittee"], rs, docs, pid))
        (out_dir / f"{pid}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    U = [f"# TDEC air permits that match no GEM plant but look like power or data center sites, {stamp}", "",
         "A permit here is a lead. Open the permit page, read the permit and the application, and decide whether it is a plant GEM lacks.", ""]
    grouped = {}
    for i in unmatched:
        grouped.setdefault(rows[i]["facility_id"] or rows[i]["permittee"], []).append(rows[i])
    for fid, rs in grouped.items():
        docs = []
        U.append(f"## {rs[0]['permittee']} (facility {fid}, {rs[0]['city']}, {rs[0]['county']} County)")
        for r in sorted(rs, key=lambda x: x["issued"], reverse=True)[:8]:
            U.append(f"- Permit {r['permit_no']} ({r['type']}, {r['status']}), issued {r['issued']}: "
                     f"{tdec_lib.PERMIT_PAGE.format(r['permit_id']) if r['permit_id'] else ''}")
            for d in (permit_docs.get(r["permit_id"]) or {}).get("documents", []):
                docs.append({"name": f"{d['file_type']}: {d['description']}", "url": d["url"], "date": d["date"]})
                U.append(f"  - {d['date']} {d['file_type']}: {d['description']}, {d['url']}")
        U.append("")
        unmatched_fac.append(facility_record(rs[0]["permittee"], rs, docs))
    (out_dir / "_unmatched.md").write_text("\n".join(U) + "\n", encoding="utf-8")
    N = [f"# Air permit notices, {stamp}", "", "Notices are a lead, not the permit. Open the notice and cite it at its own address.", ""]
    for prog, items in notices.items():
        N += [f"## {prog}", ""]
        N += [f"- {x.get('date') or 'date not shown'} {x.get('label') or x.get('name')}: {x['url']}" for x in items] or ["- None read."]
        N.append("")
    (out_dir / "_notices.md").write_text("\n".join(N) + "\n", encoding="utf-8")
    index = {"harvested": stamp, "rows": len(rows), "by_plant": {pid: [rows[i]["permit_no"] for i in idx] for pid, idx in by_plant.items()},
             "unmatched_facilities": len(unmatched_fac), "notices": {k: len(v) for k, v in notices.items()}, "blocked": blocked}
    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    lib.write_facilities(hv_dir, matched_fac, unmatched_fac, "TDEC air permit viewer (dataviewers.tdec.tn.gov), local program notices",
                         {"plants": {pid: names[pid] for pid in by_plant}, "notice_counts": index["notices"]})
    return by_plant, [f["name"] for f in unmatched_fac]


# --------------------------------------------------------------- network ---

def read_documents(sess, pdata, out_dir, per_permit, since):
    """Download the newest documents of one permit page and attach their facts."""
    chosen = [d for d in pdata.get("documents", []) if d["file_type"] in DOC_TYPES]
    chosen = sorted(chosen, key=lambda d: (d["date"] < since, DOC_TYPES.index(d["file_type"]), d["date"]), reverse=False)[:per_permit]
    for d in pdata.get("documents", []):
        d["state"] = "listed"
    for d in chosen:
        path = out_dir / "docs" / pdata["permit_id"] / f"{d['file_id']}.pdf"
        txt = path.with_suffix(".txt")
        if not txt.exists():
            try:
                n = sess.document(d["file_id"], path)
            except tdec_lib.TdecBlocked:
                raise
            except Exception as e:  # noqa: BLE001
                report_failure(d["url"], "error", str(e)[:80])
                d["state"] = "not read: " + str(e)[:60]
                continue
            if not n or path.read_bytes()[:4] != b"%PDF":
                d["state"] = "answer was not a PDF"
                continue
            log_download(path, d["url"], "harvest_permits: TDEC permit document")
            text = lib.pdf_text(path)
            txt.write_text(text, encoding="utf-8")
            log_download(txt, d["url"], "harvest_permits: text of the saved PDF")
        text = txt.read_text(encoding="utf-8", errors="replace")
        d["facts"] = doc_summary(text)
        d["state"] = "read" if text.strip() else "saved, no text layer"
    return pdata


def read_notice_pages():
    notices, failed = {}, []
    for prog, url, parser in (("TDEC air notices and hearings", TDEC_NOTICES, lambda p, u: parse_tdec_notices(p)),
                              ("Shelby County Health Department", SHELBY_NOTICES, parse_local_notices),
                              ("Knox County Air Quality Management", KNOX_NOTICES, parse_local_notices),
                              ("Chattanooga-Hamilton County Air Pollution Control Bureau", APCB_NOTICES, parse_local_notices),
                              ("Metro Nashville Public Health Pollution Control", NASHVILLE_NEWS,
                               lambda p, u: parse_local_notices(p, u, r"public notice"))):
        page = get(url, timeout=180)
        if page.status != "200" or not page.text:
            failed.append(f"{prog}: {url} not read (status {page.status})")
            notices[prog] = []
            continue
        notices[prog] = parser(page.text, url)
    return notices, failed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--since", default="2023-01-01", help="read documents of permits issued on or after this date")
    ap.add_argument("--rows", type=int, default=300, help="rows asked of each search")
    ap.add_argument("--max-permits", type=int, default=70)
    ap.add_argument("--docs-per-permit", type=int, default=4)
    ap.add_argument("--pace", type=float, default=tdec_lib.PACE)
    ap.add_argument("--match-only", action="store_true", help="rebuild the outputs from the saved rows and texts, no network")
    ap.add_argument("--no-tdec", action="store_true", help="read only the notice pages")
    args = ap.parse_args()
    stamp = time.strftime("%Y-%m-%d %H:%M")
    out_dir = harvest_out(SCOPE)
    hv = REPO / "batches" / SCOPE / "harvest"
    plants = lib.load_plants(STATE)
    rows_p, docs_p, notes_p = out_dir / "_rows.json", out_dir / "_permit_pages.json", out_dir / "_notices.json"
    rows = json.loads(rows_p.read_text()) if rows_p.exists() else []
    permit_docs = json.loads(docs_p.read_text()) if docs_p.exists() else {}
    notices = json.loads(notes_p.read_text()) if notes_p.exists() else {}
    blocked = ""
    if not args.match_only:
        notices, failed = read_notice_pages()
        notes_p.write_text(json.dumps(notices, indent=1), encoding="utf-8")
        for f in failed:
            lib.log(f)
        if not args.no_tdec:
            sess = tdec_lib.TdecSession(pace=args.pace)
            seen = {(r["permit_no"], r["permit_id"]) for r in rows}
            try:
                for word in SEARCH_WORDS:
                    got, total = sess.search(word, args.rows)
                    new = 0
                    for r in got:
                        r["found_by"] = word
                        if (r["permit_no"], r["permit_id"]) not in seen:
                            seen.add((r["permit_no"], r["permit_id"]))
                            rows.append(r)
                            new += 1
                    lib.log(f"search {word!r}: {len(got)} rows ({new} new){'' if total is None else f' of {total}'}")
                rows_p.write_text(json.dumps(rows, indent=1), encoding="utf-8")
                # permit pages: matched plants first, then power-like rows, newest first, capped
                want = []
                for pid, cfg in PLANTS.items():
                    want += [r for r in rows if match_row(r, pid, cfg)]
                want += [r for r in rows if power_like(r)]
                todo, seen_ids = [], set()
                for r in sorted(want, key=lambda x: x["issued"], reverse=True):
                    if r["permit_id"] and r["permit_id"] not in seen_ids and (r["issued"] >= args.since or r["status"] == "Active"):
                        seen_ids.add(r["permit_id"])
                        todo.append(r)
                for r in todo[:args.max_permits]:
                    if r["permit_id"] in permit_docs:
                        continue
                    pdata = sess.permit(r["permit_id"])
                    permit_docs[r["permit_id"]] = read_documents(sess, pdata, out_dir, args.docs_per_permit, args.since)
                    r["address"] = pdata.get("address", "")
                    docs_p.write_text(json.dumps(permit_docs, indent=1), encoding="utf-8")
                    lib.log(f"permit {r['permit_no']} {r['permittee'][:40]}: {len(pdata.get('documents', []))} documents listed")
            except tdec_lib.TdecBlocked as e:
                blocked = str(e)
                report_failure(tdec_lib.REPORT, "blocked", blocked[:80])
                lib.log(f"STOPPED: {blocked}. The rows and permit pages read so far are saved; run again later (it skips what it has).")
            finally:
                rows_p.write_text(json.dumps(rows, indent=1), encoding="utf-8")
                docs_p.write_text(json.dumps(permit_docs, indent=1), encoding="utf-8")
    # facts come from the saved texts, so an offline rebuild keeps them
    for pdata in permit_docs.values():
        for d in pdata.get("documents", []):
            txt = out_dir / "docs" / pdata["permit_id"] / f"{d['file_id']}.txt"
            if txt.exists():
                d["facts"] = doc_summary(txt.read_text(encoding="utf-8", errors="replace"))
                d["state"] = "read"
    by_plant, unmatched = write_outputs(rows, permit_docs, notices, plants, out_dir, hv, stamp, blocked)
    lib.log(f"wrote {out_dir} ({sum(1 for v in by_plant.values() if v)} plants with TDEC permits, {len(unmatched)} unmatched power or data center sites)")


if __name__ == "__main__":
    main()
