"""Turn a comparison file from another database into research tasks for one scope, and write
back what the research found for the comparison's own matching script.

    python external_compare.py --country Germany            # newest file in work/external/
    python external_compare.py --state Arizona --file ../work/external/bffcompare_20261105.csv
    python external_compare.py --feedback ../batches/germany  # after the batch is assembled

Input: a CSV in the comparison contract (docs/reference/external_comparisons.md), one row per
finding, written by a separate project that compares GEM with another database. The first one is
Dan O'Beirne's R comparison with the Beyond Fossil Fuels gasDB, refreshed quarterly as
`work/external/bffcompare_<YYYYMMDD>.csv`. The newest `<source>compare_<date>.csv` under
work/external/ is read unless --file names one. The source tag is the file name's prefix (`bff`).

Writes work/external_<source>_<tag>.json and .md in the task contract build_state_brief.py reads
(`where`, `tasks`, `leads`, `problems`), so `build_state_brief.py --external <json>` briefs it:

- tasks       one whole-plant task per GEM plant, listing every disagreement (field, GEM's
              current value, the other database's value, its record ID, how the match was made).
              The other database is a lead, never a citation. Each task asks the agent to add an
              `external_checks` list to its shard, one verdict per point, for the feedback file.
- leads       rows for plants or units GEM seems to lack, sorted into new_plant, missing_unit
              (a unit at a plant GEM has) and possible_duplicate (the comparison names a GEM
              plant it may already be). The scope-wide agent answers each one (state_gate.py
              gate `external_followup`). New plants under the add threshold go to
              `below_threshold` and need no answer.
- problems    rows whose GEM ID is not in the current scoped export, or whose field is not an
              export column.
- dropped     rows set aside before briefing, each with its reason. Structural reasons are
              reported back through --feedback so the comparison stops raising them.
- rows        the disagreement rows kept, for --feedback.

--feedback <batch dir> writes work/external/feedback_<source>_<tag>_<YYYYMMDD>.csv with only the
rows the comparison's matching script should act on: `ignore` (a structural false alarm, or a GEM
value the batch confirmed) and `crosswalk_fix` (the comparison matched the wrong plant or unit).
It reads the batch's shards (`external_checks`, and findings as a fallback) and the scope-wide
answers in coverage.json. It is for the comparison's author only: nothing here reaches the review
app, the staging files or the workbook.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capacity_auctions  # noqa: E402
from paths import REPO_ROOT, US_POSTAL, gem_export_csv, gogpt_scoped_csv, scope_tag, work_dir  # noqa: E402
from schema_constants import (CAPACITY_THRESHOLD_EU_UK_MW, CAPACITY_THRESHOLD_MW,  # noqa: E402
                              EU_UK_COUNTRIES, OUT_OF_SCOPE_COLUMNS)

# --------------------------------------------------------------- settings ---
# The filters, in one place so they are easy to tune after each quarter's batches.
CAPACITY_ROUNDING_MW = 1.0       # a capacity difference this small, or ...
CAPACITY_ROUNDING_SHARE = 0.01   # ... this share of GEM's value, is rounding
LOW_CONFIDENCE_CAPACITY_SHARE = 0.20  # a low-confidence row is kept for a capacity gap this big
LOCATION_TOLERANCE_KM = 1.0      # two points closer than this are the same site
INFERRED = re.compile(r"inferred", re.I)
NO_START_YEAR = re.compile(r"shelved|cancelled", re.I)  # start year is never filled for these

# Structural reasons: the comparison raises these by construction, so they go back to its author.
STRUCTURAL = {"within_rounding", "start_year_on_shelved_or_cancelled", "same_site", "hydrogen_field"}

MATCH_WORDS = {"shared_id": "matched through the comparison's own lookup table",
               "crosswalk": "matched through the comparison's own lookup table",
               "name_and_county": "matched by name and county",
               "name_and_distance": "matched by name and distance",
               "distance_only": "matched by distance only",
               "none": "no GEM match"}
VERDICTS = ("other_right", "gem_right", "wrong_match", "not_settled")
FEEDBACK_COLUMNS = ["action", "pattern", "other_record_id", "gem_location_id", "gem_unit_id", "field",
                    "correct_gem_unit_id", "reason"]
# `pattern`: a fixed code a plain matching script can turn into a rule. The research agent picks one
# per point (external_checks); the converter's own set-asides and the lead answers map onto the rest.
PATTERNS = {
    "reserve_counted_operating": "GEM counts a unit in a grid, capacity or security reserve as operating; "
                                 "the other database calls it mothballed or similar",
    "split_or_combined": "the other database splits a GEM unit into parts or combines several GEM units, "
                         "so its values are parts or totals",
    "component_only": "the other database describes one component of a combined cycle block (only the "
                      "gas turbine, or only the steam turbine)",
    "gross_vs_net": "the same unit, rated gross in one dataset and net in the other",
    "gem_confirmed": "a source confirms GEM's value; no general pattern",
    "wrong_unit": "matched to the wrong GEM unit at the right plant (correct_gem_unit_id names the right one "
                  "when known)",
    "wrong_plant": "matched to a different plant",
    "within_rounding": "the values differ only by rounding",
    "start_year_on_shelved_or_cancelled": "GEM never records a start year on a shelved or cancelled unit",
    "same_site": "the two points are the same site",
    "hydrogen_field": "GEM does not research the hydrogen fields",
    "missed_match": "a lead that is a GEM plant already (gem_location_id names it)",
    "below_threshold": "a lead under GEM's capacity threshold",
    "out_of_scope": "a lead GOGPT does not track",
}
AGENT_PATTERNS = ("reserve_counted_operating", "split_or_combined", "component_only", "gross_vs_net",
                  "gem_confirmed", "wrong_unit", "wrong_plant")
H_LOC, H_UNIT, H_PLANT, H_UNITNAME = "GEM location ID", "GEM unit ID", "Plant name", "Unit name"


def ws(v) -> str:
    return re.sub(r"\s+", " ", str(v if v is not None else "")).strip()


def num(v):
    try:
        x = float(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


def same_value(a, b) -> bool:
    x, y = num(a), num(b)
    if x is not None and y is not None:
        return abs(x - y) < 1e-6
    return ws(a).lower() == ws(b).lower()


def km(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return None
    p = math.pi / 180
    h = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 12742 * math.asin(math.sqrt(h))


def maps_link(lat, lon) -> str:
    return f"https://www.google.com/maps?q={lat},{lon}"


def make_scope(state=None, country=None) -> dict:
    """The scope as build_state_brief.make_scope writes it into `where`."""
    if state:
        postal = US_POSTAL.get(state.strip().lower())
        if not postal:
            sys.exit(f"ERROR: unknown US state {state!r}")
        return {"kind": "state", "name": state.strip(), "slug": re.sub(r"\s+", "-", state.strip().lower()),
                "country": "United States", "postal": postal.lower()}
    return {"kind": "country", "name": country.strip(), "slug": re.sub(r"\s+", "-", country.strip().lower()),
            "country": country.strip(), "postal": ""}


def tag_of(scope) -> str:
    return scope_tag(state=scope["name"]) if scope["kind"] == "state" else scope_tag(country=scope["name"])


def threshold(scope) -> float:
    return CAPACITY_THRESHOLD_EU_UK_MW if scope["country"] in EU_UK_COUNTRIES else CAPACITY_THRESHOLD_MW


# ------------------------------------------------------------------ inputs ---

FILE_RE = re.compile(r"^([a-z0-9-]+?)(compare|awards)_(\d{8})\.csv$", re.I)


def find_files(source=None, root=None) -> list[Path]:
    """The newest file of each source under work/external/: <source>compare_<YYYYMMDD>.csv
    (a comparison with another database) or <round id>awards_<YYYYMMDD>.csv (one capacity
    auction round's results)."""
    root = Path(root) if root else work_dir() / "external"
    newest = {}
    for p in root.rglob("*.csv"):
        m = FILE_RE.match(p.name)
        if m and (not source or m.group(1).lower() == source.lower()):
            key = m.group(1).lower()
            if key not in newest or m.group(3) > newest[key][0]:
                newest[key] = (m.group(3), p)
    return [p for _, p in sorted(newest.values(), key=lambda x: x[1].name)]


def find_file(file=None, source=None, root=None) -> Path:
    """--file, else the newest file of the newest source (kept for one-file callers)."""
    if file:
        p = Path(file)
        if not p.exists():
            sys.exit(f"ERROR: {p} not found")
        return p
    files = find_files(source, root)
    if not files:
        sys.exit(f"ERROR: no <source>compare_<YYYYMMDD>.csv or <round>awards_<YYYYMMDD>.csv under "
                 f"{Path(root) if root else work_dir() / 'external'}")
    return max(files, key=lambda q: FILE_RE.match(q.name).group(3))


def source_of(path) -> str:
    m = FILE_RE.match(Path(path).name)
    return m.group(1).lower() if m else re.sub(r"[^a-z0-9]+", "", Path(path).stem.lower())[:12] or "external"


def read_rows(path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: ws(v) for k, v in r.items()} for r in csv.DictReader(f)]


def load_export(csv_path, scope):
    """The scope's rows of the scoped export: (header, {unit id: row}, {plant id: [rows]})."""
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        units, plants = {}, {}
        for r in reader:
            if ws(r.get("Country/Area")).lower() != scope["country"].lower():
                continue
            if scope["kind"] == "state" and ws(r.get("State/Province")).lower() != scope["name"].lower():
                continue
            units[ws(r.get(H_UNIT))] = r
            plants.setdefault(ws(r.get(H_LOC)), []).append(r)
    return header, units, plants


def in_scope(row, scope) -> bool:
    if row.get("country", "").lower() != scope["country"].lower():
        return False
    return scope["kind"] != "state" or row.get("state", "").lower() == scope["name"].lower()


# ------------------------------------------------------------------- build ---

def describe_unit(r, uid) -> str:
    name = ws(r.get(H_UNITNAME)) if r else ""
    return f"Unit {name} ({uid})" if name else f"Unit {uid}"


UNIT_ID = re.compile(r"\bG\d{12}\b")


def plant_value(field, r, pids, plants, units) -> str:
    """GEM's current value for a whole-plant row. The comparison names the units it summed or
    covered in its note; capacity is their total, any other field their shared value. Without
    that list, or when the units now differ, the comparison's own GEM value stands."""
    uids = [u for u in UNIT_ID.findall(r.get("note", "")) if u in units]
    if not uids:
        uids = [ws(x.get(H_UNIT)) for p in pids for x in plants[p]] if field == "Capacity (MW)" else []
    vals = [ws(units[u].get(field)) for u in uids]
    if field == "Capacity (MW)" and vals and all(num(v) is not None for v in vals):
        return f"{sum(num(v) for v in vals):g}"
    if vals and len(set(vals)) == 1:
        return vals[0]
    return ws(r.get("gem_value"))


def is_official(url, auction) -> bool:
    """True when the link is on the auction's own results site (its pages or a round's results)."""
    if not auction:
        return True
    from urllib.parse import urlparse
    host = urlparse(url).netloc.lower().removeprefix("www.")
    links = [p.get("url") for p in auction.get("pages") or []] + \
            [r.get("results_url") for r in auction.get("rounds") or []]
    return any(host and urlparse(u).netloc.lower().removeprefix("www.") == host for u in links if u)


NEW_UNIT_FIELDS = (
    "Stage each awarded project GEM lacks as its own `newunits` record at this plant, one per award, "
    "never a question: the add rule needs only one verified source naming the project, and a "
    "missing capacity never holds it back. Fill at least: Unit name (GEM's form, for a conversion "
    "\"<coal unit name> conversion, timepoint 1\" style as the plant's other units are named), "
    "Status (from the rule above) with Status Detail naming the award, Fuel (fossil gas: natural "
    "gas), Turbine/Engine Technology (unknown if no document says), Capacity (MW) (installed "
    "nameplate from the owner, the permit or the register; leave it blank rather than use the "
    "derated award figure), Start year (only if a document gives one), Owner(s) (look the "
    "entity up), and for a conversion Conversion/replacement? conversion, Conversion from/"
    "replacement of (fuel) and Conversion from/replacement of (GEM unit ID) naming the coal unit. "
    "Coordinates and place come from the plant. Each filled field gets its source link. If the "
    "sources tie no award to a particular coal unit, still stage the units and say so in the note.")


def coal_units_text(peers) -> str:
    """The plant's non-GOGPT units from the unfiltered export, for a conversion award."""
    if not peers:
        return ""
    bits = [f"{ws(r.get(H_UNITNAME)) or '?'} ({ws(r.get(H_UNIT))}, {ws(r.get('Capacity (MW)')) or '?'} MW, "
            f"{ws(r.get('Status')) or 'no status'})" for r in peers]
    return " The plant's other units in GEM (coal, from the full export): " + "; ".join(bits) + "."


def load_peers(csv_path, scope, gogpt_units):
    """{plant id: [rows]} of the scope's units in the unfiltered export that are not GOGPT units."""
    out = {}
    if not csv_path or not Path(csv_path).exists():
        return out
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if ws(r.get("Country/Area")).lower() != scope["country"].lower():
                continue
            if ws(r.get(H_UNIT)) in gogpt_units:
                continue
            out.setdefault(ws(r.get(H_LOC)), []).append(r)
    return out


def award_text(d, label, auction) -> str:
    """One capacity auction result on a GEM plant, for the brief."""
    who = f"{describe_unit(d['_row'], d['gem_unit_id'])}: " if d["gem_unit_id"] else "Whole plant: "
    rec = ", ".join(d["records"])
    if d["awarded"]:
        s = f"{who}won an award in {label} (record {rec})."
        if auction:
            s += " " + capacity_auctions.rule_text(auction)
            ms = (auction.get("award_status") or {}).get("minimum_status")
            if ms:
                s += (f" GEM has {d['gem_value'] or 'no status'}: if that is below {ms}, report {ms} with a "
                      "dated milestone from the results date.")
    else:
        s = (f"{who}bid in {label} and did not win (record {rec}). A bid is still activity: report it in "
             "Status Detail, and check whether the owner still pursues the project.")
    if d.get("url") and is_official(d["url"], auction):
        s += f" The results document is an official source you can cite: {d['url']}"
    elif d.get("url"):
        s += (f" This result comes from a press report, not the official results: {d['url']}. Cite it only "
              "once it is verified, and look for the owner's own statement.")
    else:
        s += " Cite the results document."
    if d.get("capacity"):
        s += f" Capacity in the results: {d['capacity']} (auction MW are derated; never stage them as capacity)."
    if d["notes"]:
        s += " Note: " + " ".join(d["notes"])
    return s


def point_text(d, label) -> str:
    """One disagreement as a plain sentence for the brief."""
    who = f"{describe_unit(d['_row'], d['gem_unit_id'])}: " if d["gem_unit_id"] else "Whole plant: "
    how = MATCH_WORDS.get(d["match_method"], d["match_method"] or "match method not given")
    rec = ", ".join(d["records"])
    if d["field"] == "location":
        s = (f"{who}location. GEM's point is {maps_link(d['gem_lat'], d['gem_lon'])}; {label} puts the plant "
             f"at {maps_link(d['other_lat'], d['other_lon'])}, {d['km']:.1f} km away. Find where the plant "
             "is with the location steps and report the coordinates only if GEM's point is wrong.")
    else:
        gem = d["gem_value"] or "blank"
        s = f"{who}{d['field']}. GEM has {gem}; {label} has {d['other_value']}."
        if d["field"] == "Status" and INFERRED.search(d["gem_value"]):
            s += (" GEM's status is inferred from years without news, not from a source. Look for a "
                  "dated document on the project since then; if there is none, GEM's status stands.")
    if d.get("also_plants"):
        s += f" This point covers GEM plants {d['gem_location_id']} and {', '.join(d['also_plants'])} together."
    s += f" (Record {rec}, {how}, {d['match_confidence'] or 'confidence not given'} confidence.)"
    if d["notes"]:
        s += " Note from the comparison: " + " ".join(d["notes"])
    return s


def group_missing_units(leads, source) -> list[dict]:
    """One lead per GEM plant for the units the comparison has there and GEM lacks, so a plant
    with seven small engines missing is one question, not seven."""
    out, groups = [], {}
    for d in leads:
        if d["kind"] == "missing_unit":
            groups.setdefault(d["gem_plant_id"], []).append(d)
        else:
            out.append(dict(d, records=[d["record"]]))
    for pid, ds in groups.items():
        caps = [d["capacity_mw"] for d in ds]
        names = [d.get("unit_name") or d.get("name") or d["record"] for d in ds]
        out.append({"lead_id": f"{source}:{pid}", "source": source, "kind": "missing_unit",
                    "record": ", ".join(d["record"] for d in ds), "records": [d["record"] for d in ds],
                    "name": ds[0]["gem_plant_name"] or ds[0]["name"], "unit_name": ", ".join(names),
                    "capacity_mw": sum(caps) if all(c is not None for c in caps) else None,
                    "status": ", ".join(sorted({d["status"] for d in ds if d.get("status")})),
                    "gem_plant_id": pid, "gem_plant_name": ds[0]["gem_plant_name"],
                    "match_method": ds[0]["match_method"], "match_confidence": ds[0]["match_confidence"],
                    "units": [{k: d.get(k) for k in ("record", "name", "unit_name", "capacity_mw", "status",
                                                     "start_year", "fuel")} for d in ds],
                    "note": " ".join(dict.fromkeys(d["note"] for d in ds if d.get("note")))})
    return out


def build(rows, scope, header, units, plants, source, source_name, data_date, today, path="", auction=None,
          peers=None):
    label = f"the {source_name}" if source_name else f"the {source} database"
    awards = {}
    thr = threshold(scope)
    problems, dropped, leads, below = [], [], [], []
    kept = {}
    coords = {}
    for i, r in enumerate(rows, start=2):  # line 1 is the header
        if not in_scope(r, scope):
            continue
        rid = r.get("other_record_id", "")
        if r.get("record_type") == "lead":
            pid = r.get("gem_location_id", "")
            how = r.get("match_method", "")
            if pid and pid in plants and how in ("shared_id", "crosswalk"):
                kind = "missing_unit"
            elif pid or r.get("note", "").lower().startswith("gem may already have"):
                kind = "possible_duplicate"
            else:
                kind = "new_plant"
            cap = num(r.get("lead_capacity_mw"))
            lead = {"lead_id": f"{source}:{rid}", "source": source, "record": rid,
                    "kind": kind, "name": r.get("lead_name"), "unit_name": r.get("lead_unit_name"),
                    "capacity_mw": cap, "fuel": r.get("lead_fuel"), "status": r.get("lead_status"),
                    "start_year": r.get("lead_start_year"), "owner": r.get("lead_owner"),
                    "county": r.get("lead_county"), "city": r.get("lead_city"),
                    "latitude": num(r.get("lead_latitude")), "longitude": num(r.get("lead_longitude")),
                    "gem_plant_id": pid or None,
                    "gem_plant_name": ws(plants[pid][0].get(H_PLANT)) if pid in plants else None,
                    "match_method": how, "match_confidence": r.get("match_confidence"), "note": r.get("note")}
            if kind == "new_plant" and cap is not None and cap < thr:
                below.append(lead)
            else:
                leads.append(lead)
            continue
        if r.get("record_type") == "award":
            pid, uid = r.get("gem_location_id", ""), r.get("gem_unit_id", "")
            won = r.get("other_value", "").lower().startswith("awarded")
            if pid in plants and (not uid or uid in units):
                row = units[uid] if uid else plants[pid][0]
                d = awards.setdefault((pid, uid, won), {
                    "line": i, "other_record_id": rid, "gem_location_id": pid, "gem_unit_id": uid,
                    "field": "award", "awarded": won, "gem_value": ws(row.get("Status")), "_row": row,
                    "records": [], "notes": [], "url": r.get("other_record_url"),
                    "capacity": r.get("lead_capacity_mw")})
                if rid and rid not in d["records"]:
                    d["records"].append(rid)
                if r.get("note") and r["note"] not in d["notes"]:
                    d["notes"].append(r["note"])
                continue
            note = r.get("note", "")
            if pid:
                note = (f"The results row was matched to GEM plant {pid}, which is not a GOGPT plant in "
                        "this scope (perhaps a coal plant: a conversion is a new gas unit there). " + note).strip()
                if won:
                    note += " " + NEW_UNIT_FIELDS + coal_units_text((peers or {}).get(pid))
            lead = {"lead_id": f"{source}:{rid}", "source": source, "record": rid,
                          "kind": "auction_award" if won else "auction_bid",
                          "name": r.get("lead_name"), "unit_name": r.get("lead_unit_name"),
                          "capacity_mw": num(r.get("lead_capacity_mw")), "fuel": r.get("lead_fuel"),
                          "status": r.get("lead_status") or ("awarded" if won else "bid, not awarded"),
                          "start_year": r.get("lead_start_year"), "owner": r.get("lead_owner"),
                          "county": r.get("lead_county"), "city": r.get("lead_city"),
                          "latitude": num(r.get("lead_latitude")), "longitude": num(r.get("lead_longitude")),
                          "gem_plant_id": pid or None, "gem_plant_name": r.get("gem_plant_name") or None,
                          "url": r.get("other_record_url"),
                          "match_method": r.get("match_method"), "match_confidence": r.get("match_confidence"),
                          "note": note}
            cap = lead["capacity_mw"]
            (below if cap is not None and cap < thr and not pid else leads).append(lead)
            continue
        if r.get("record_type") != "disagreement":
            problems.append({"line": i, "problem": f"record_type {r.get('record_type')!r} is not disagreement, lead or award"})
            continue
        pids = [p.strip() for p in r.get("gem_location_id", "").split(",") if p.strip()]
        pid, uid, field = (pids[0] if pids else ""), r.get("gem_unit_id", ""), r.get("field", "")
        base = {"line": i, "other_record_id": rid, "gem_location_id": pid, "gem_unit_id": uid, "field": field,
                "gem_value": r.get("gem_value"), "other_value": r.get("other_value")}
        if not pids or any(p not in plants for p in pids):
            problems.append(dict(base, gem_location_id=", ".join(pids),
                                 problem="GEM plant ID is not in the current scoped export"))
            continue
        if uid and uid not in units:
            problems.append(dict(base, problem="GEM unit ID is not in the current scoped export"))
            continue
        if field in OUT_OF_SCOPE_COLUMNS:
            dropped.append(dict(base, reason="hydrogen_field"))
            continue
        if field not in header:
            problems.append(dict(base, problem=f"field {field!r} is not an export column"))
            continue
        row = units[uid] if uid else plants[pid][0]
        current = ws(row.get(field)) if uid else plant_value(field, r, pids, plants, units)
        conf = r.get("match_confidence", "").lower()
        if field in ("Latitude", "Longitude"):
            c = coords.setdefault((pid, uid, rid), dict(base, field="location", row=row, conf=conf,
                                                        method=r.get("match_method"), notes=[]))
            c["other_" + ("lat" if field == "Latitude" else "lon")] = num(r.get("other_value"))
            if r.get("note") and r["note"] not in c["notes"]:
                c["notes"].append(r["note"])
            continue
        if same_value(current, r.get("other_value")):
            dropped.append(dict(base, reason="gem_already_matches"))
            continue
        if field == "Start year" and NO_START_YEAR.search(ws(row.get("Status"))):
            dropped.append(dict(base, reason="start_year_on_shelved_or_cancelled"))
            continue
        if field == "Capacity (MW)":
            g, o = num(current), num(r.get("other_value"))
            if g is not None and o is not None:
                gap = abs(g - o)
                if gap <= max(CAPACITY_ROUNDING_MW, CAPACITY_ROUNDING_SHARE * g):
                    dropped.append(dict(base, reason="within_rounding"))
                    continue
                if conf == "low" and gap <= LOW_CONFIDENCE_CAPACITY_SHARE * max(g, 1e-9):
                    dropped.append(dict(base, reason="low_confidence"))
                    continue
        elif conf == "low" and field != "Status":
            dropped.append(dict(base, reason="low_confidence"))
            continue
        key = (pid, uid, field, ws(r.get("other_value")).lower())
        d = kept.setdefault(key, dict(base, gem_value=current, _row=row, records=[], notes=[],
                                      match_method=r.get("match_method", ""),
                                      match_confidence=conf, also_plants=pids[1:]))
        if rid and rid not in d["records"]:
            d["records"].append(rid)
        if r.get("note") and r["note"] not in d["notes"]:
            d["notes"].append(r["note"])

    for c in coords.values():
        row = c.pop("row")
        glat, glon = num(row.get("Latitude")), num(row.get("Longitude"))
        olat, olon = c.pop("other_lat", None), c.pop("other_lon", None)
        olat = glat if olat is None else olat
        olon = glon if olon is None else olon
        dist = km(glat, glon, olat, olon)
        if dist is None:
            problems.append(dict(c, problem="coordinates missing on one side"))
            continue
        if dist < LOCATION_TOLERANCE_KM:
            dropped.append({k: c[k] for k in ("line", "other_record_id", "gem_location_id", "gem_unit_id")}
                           | {"field": "location", "gem_value": f"{glat},{glon}", "other_value": f"{olat},{olon}",
                              "reason": "same_site"})
            continue
        if c["conf"] == "low":
            dropped.append({k: c[k] for k in ("line", "other_record_id", "gem_location_id", "gem_unit_id")}
                           | {"field": "location", "reason": "low_confidence"})
            continue
        key = (c["gem_location_id"], c["gem_unit_id"], "location", f"{olat},{olon}")
        d = kept.setdefault(key, {"line": c["line"], "other_record_id": c["other_record_id"],
                                  "gem_location_id": c["gem_location_id"], "gem_unit_id": c["gem_unit_id"],
                                  "field": "location", "gem_value": f"{glat},{glon}",
                                  "other_value": f"{olat},{olon}", "_row": row, "records": [],
                                  "notes": [], "match_method": c["method"], "match_confidence": c["conf"],
                                  "gem_lat": glat, "gem_lon": glon, "other_lat": olat, "other_lon": olon,
                                  "km": dist})
        if c["other_record_id"] not in d["records"]:
            d["records"].append(c["other_record_id"])
        d["notes"] += [n for n in c["notes"] if n not in d["notes"]]

    leads = group_missing_units(leads, source)
    by_plant = {}
    for d in kept.values():
        by_plant.setdefault(d["gem_location_id"], []).append(d)
    tasks = []
    by_award = {}
    for d in awards.values():
        by_award.setdefault(d["gem_location_id"], []).append(d)
    for pid, items in by_award.items():
        fields = [f for f in ("Status", "Status Detail") if f in header]
        lines = [f"{label[0].upper() + label[1:]} (results of {data_date or 'unknown date'}) name this plant."]
        lines += [f"  - {award_text(d, label, auction)}" for d in items]
        if any(d["awarded"] and not d["gem_unit_id"] for d in items):
            lines.append("  " + NEW_UNIT_FIELDS + coal_units_text((peers or {}).get(pid)))
            fields += [f for f in ("Unit name", "Fuel", "Turbine/Engine Technology", "Capacity (MW)",
                                   "Start year", "Owner(s)", "Conversion/replacement?",
                                   "Conversion from/replacement of (fuel)",
                                   "Conversion from/replacement of (GEM unit ID)") if f in header]
        tasks.append({"kind": "fix", "plant_id": pid, "plant_name": ws(plants[pid][0].get(H_PLANT)),
                      "unit_id": None, "section": "Capacity auction", "source": source,
                      "fields": fields, "checks": [], "task": "\n".join(lines)})
    for pid, items in by_plant.items():
        items.sort(key=lambda d: (d["gem_unit_id"] or "", d["field"]))
        fields = []
        for d in items:
            for f in (["Latitude", "Longitude", "Location accuracy"] if d["field"] == "location"
                      else [d["field"]] + (["Status Detail"] if d["field"] == "Status" else [])):
                if f in header and f not in fields:
                    fields.append(f)
        lines = [f"{label[0].upper() + label[1:]} (data of {data_date or 'unknown date'}) disagrees with GEM on "
                 "this plant. It is a lead, not a source: check each point below against a document "
                 "you can cite, and change GEM only where that document supports the change."]
        lines += [f"  - {point_text(d, label)}" for d in items]
        lines += ["  When you have looked at every point, add a top-level list `external_checks` to "
                  "your shard, one entry per point: {\"record\": \"<record ID>\", \"field\": \"<field, or "
                  "location>\", \"verdict\": \"other_right\" | \"gem_right\" | \"wrong_match\" | "
                  "\"not_settled\", \"pattern\": \"<code>\", \"correct_gem_unit_id\": \"<G... or empty>\", "
                  "\"reason\": \"one plain sentence\"}. other_right means the other "
                  "database was right; wrong_match means its record is a different plant or unit from "
                  "this one. For gem_right and wrong_match give the pattern, one of: "
                  + "; ".join(f"{k} ({PATTERNS[k]})" for k in AGENT_PATTERNS)
                  + ". For a wrong unit at this plant, give the right GEM unit ID in correct_gem_unit_id. "
                  "The list only tunes the comparison and is not shown to reviewers."]
        tasks.append({"kind": "fix", "plant_id": pid, "plant_name": ws(plants[pid][0].get(H_PLANT)),
                      "unit_id": None, "section": "External comparison", "source": source,
                      "fields": fields, "checks": [], "task": "\n".join(lines)})
    tasks.sort(key=lambda t: t["plant_name"].lower())
    rows_out = [{k: v for k, v in d.items() if not k.startswith("_")} for d in kept.values()]
    return {"where": scope, "source": source, "source_name": source_name, "file": str(path),
            "kind": "awards" if awards or any(d["kind"].startswith("auction") for d in leads) else "comparison",
            "data_date": data_date, "read": today, "threshold_mw": thr,
            "tasks": tasks, "leads": leads, "below_threshold": below,
            "problems": problems, "dropped": dropped, "rows": rows_out}


def write(data, out_json: Path):
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    w, name = data["where"], data["source_name"] or data["source"]
    reasons = {}
    for d in data["dropped"]:
        reasons[d["reason"]] = reasons.get(d["reason"], 0) + 1
    awards = data.get("kind") == "awards"
    L = [f"# {w['name']}: {'capacity auction results' if awards else 'comparison with'} {name} ({data['read']})", "",
         f"File: {data['file']} (data of {data['data_date'] or 'unknown date'}). "
         + ("The results document is an official source; every point is still checked by a research agent."
            if awards else "Nothing here is cited: every point is something for the research agents to check."), "",
         f"- Plants with disagreements to check: {len(data['tasks'])} ({len(data['rows'])} points)",
         f"- Leads for the scope-wide agent: {len(data['leads'])}",
         f"- New-plant leads under the {data['threshold_mw']:g} MW add threshold (no answer needed): "
         f"{len(data['below_threshold'])}",
         f"- Rows set aside: {len(data['dropped'])}"
         + (" (" + ", ".join(f"{k.replace('_', ' ')} {v}" for k, v in sorted(reasons.items())) + ")" if reasons else ""),
         f"- Problems: {len(data['problems'])}", "", "## Plants with disagreements", ""]
    for t in data["tasks"]:
        pts = [ln[4:] for ln in t["task"].split("\n") if ln.startswith("  - ")]
        L += [f"### {t['plant_name']} ({t['plant_id']})", ""] + [f"- {p}" for p in pts] + [""]
    if not data["tasks"]:
        L += ["None.", ""]
    L += ["## Leads", ""]
    L += [f"- {d['kind'].replace('_', ' ')}: {d['name']}{' ' + d['unit_name'] if d.get('unit_name') else ''} "
          f"({d['record']}; {str(d['capacity_mw']) + ' MW' if d['capacity_mw'] is not None else 'capacity not given'}; "
          f"{d['status'] or 'status not given'})"
          + (f", GEM plant {d['gem_plant_name']} ({d['gem_plant_id']})" if d.get("gem_plant_id") else "")
          for d in data["leads"]] or ["None."]
    L += ["", "## Problems", ""]
    L += [f"- line {p['line']}: {p['problem']}"
          + (f" ({p.get('gem_location_id')} {p.get('gem_unit_id') or ''} {p.get('field') or ''})".rstrip(" )") + ")"
             if p.get("gem_location_id") else "")
          for p in data["problems"]] or ["None."]
    out_json.with_suffix(".md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- feedback ---

def shard_outcomes(batch: Path):
    """{(plant id, record, field): (verdict, reason)} from the shards' external_checks, and
    {(unit id or plant id, field): finding value} from their findings."""
    checks, found = {}, {}
    for p in sorted((batch / "shards").glob("L*.json")):
        try:
            sh = json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        pid = p.stem.split(".")[0]
        for c in sh.get("external_checks") or []:
            if isinstance(c, dict) and ws(c.get("verdict")) in VERDICTS:
                pat = ws(c.get("pattern"))
                checks[(pid, ws(c.get("record")), ws(c.get("field")).lower())] = (
                    ws(c["verdict"]), ws(c.get("reason")), pat if pat in PATTERNS else "",
                    ws(c.get("correct_gem_unit_id")))
        for f, v in (sh.get("plant_findings") or {}).items():
            if isinstance(v, dict) and "value" in v:
                found[(pid, f)] = v["value"]
        for u in sh.get("units") or []:
            for f, v in (u.get("findings") or {}).items():
                if isinstance(v, dict) and "value" in v:
                    found[(u.get("gem_unit_id"), f)] = v["value"]
    return checks, found


def feedback(batch: Path, today: str):
    """The rows the comparison's matching script should act on, per source: {source: [row]}."""
    idx_p = batch / "briefs" / "_index.json"
    if not idx_p.exists():
        sys.exit(f"ERROR: {idx_p} not found; build the briefs first")
    ext = (json.loads(idx_p.read_text(encoding="utf-8")).get("external") or {}).get("files") or []
    if not ext:
        sys.exit(f"ERROR: {batch.name} was not briefed with --external")
    checks, found = shard_outcomes(batch)
    cov_p = batch / "coverage.json"
    cov = json.loads(cov_p.read_text(encoding="utf-8")) if cov_p.exists() else {}
    answers = cov.get("external_followup") or {} if isinstance(cov, dict) else {}
    out = {}
    for f in ext:
        data = json.loads(Path(f).read_text(encoding="utf-8"))
        if data.get("kind") == "awards":
            continue  # auction results have no matching script to tune
        src, rows = data["source"], out.setdefault(data["source"], [])
        for d in data["dropped"]:
            if d["reason"] in STRUCTURAL:
                why = {"within_rounding": "The difference is within rounding.",
                       "start_year_on_shelved_or_cancelled": "GEM never records a start year on a shelved or cancelled unit.",
                       "same_site": f"The two points are under {LOCATION_TOLERANCE_KM:g} km apart, the same site.",
                       "hydrogen_field": "GEM does not research the hydrogen fields."}[d["reason"]]
                rows.append({"action": "ignore", "pattern": d["reason"], "other_record_id": d["other_record_id"],
                             "gem_location_id": d["gem_location_id"], "gem_unit_id": d.get("gem_unit_id") or "",
                             "field": d["field"], "correct_gem_unit_id": "", "reason": why})
        for d in data["rows"]:
            pid, uid, field = d["gem_location_id"], d.get("gem_unit_id") or "", d["field"]
            verdict = None
            for rec in d.get("records") or [d["other_record_id"]]:
                verdict = checks.get((pid, rec, field.lower())) or verdict
            if verdict is None and field != "location":
                v = found.get((uid or pid, field))
                if v is not None and same_value(v, d["gem_value"]):
                    verdict = ("gem_right", "The batch re-verified GEM's value with a source.", "gem_confirmed", "")
            if not verdict:
                continue
            action = {"gem_right": "ignore", "wrong_match": "crosswalk_fix"}.get(verdict[0])
            if action:
                for rec in d.get("records") or [d["other_record_id"]]:
                    pat = verdict[2] if len(verdict) > 2 else ""
                    rows.append({"action": action, "other_record_id": rec, "gem_location_id": pid,
                                 "gem_unit_id": uid, "field": field,
                                 "pattern": pat or ("gem_confirmed" if action == "ignore" else ""),
                                 "correct_gem_unit_id": verdict[3] if len(verdict) > 3 else "",
                                 "reason": verdict[1] or ("GEM's value was confirmed." if action == "ignore"
                                                          else "The record is a different plant or unit.")})
        for lead in data["leads"]:
            a = answers.get(lead["lead_id"]) if isinstance(answers, dict) else None
            if not isinstance(a, dict):
                continue
            dec = ws(a.get("decision")).lower()
            for rec in lead.get("records") or [lead["record"]]:
                if dec == "already_in_gem" and ws(a.get("gem_plant_id")):
                    rows.append({"action": "crosswalk_fix", "pattern": "missed_match", "other_record_id": rec,
                                 "correct_gem_unit_id": "",
                                 "gem_location_id": ws(a["gem_plant_id"]), "gem_unit_id": ws(a.get("gem_unit_id")),
                                 "field": "", "reason": f"The lead is already in GEM as {ws(a['gem_plant_id'])}. "
                                                        + ws(a.get("evidence"))[:300]})
                elif dec in ("below_threshold", "out_of_scope"):
                    rows.append({"action": "ignore", "pattern": dec, "other_record_id": rec, "gem_location_id": "",
                                 "gem_unit_id": "", "field": "", "correct_gem_unit_id": "",
                                 "reason": ("Below GEM's add threshold. " if dec == "below_threshold"
                                            else "Not a plant GOGPT tracks. ") + ws(a.get("evidence"))[:300]})
    return out


def write_feedback(out, tag, today, root=None):
    root = Path(root) if root else work_dir() / "external"
    root.mkdir(parents=True, exist_ok=True)
    paths = []
    for src, rows in out.items():
        p = root / f"feedback_{src}_{tag}_{today.replace('-', '')}.csv"
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FEEDBACK_COLUMNS)
            w.writeheader()
            # one record ID per row, so a script can join on it
            w.writerows(dict(r, other_record_id=rid) for r in rows
                        for rid in [x.strip() for x in str(r["other_record_id"]).split(",") if x.strip()] or [""])
        paths.append((p, len(rows)))
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--state")
    g.add_argument("--country")
    g.add_argument("--feedback", metavar="BATCH", help="a batch folder briefed with --external")
    ap.add_argument("--file", help="the comparison CSV (default: newest under work/external/)")
    ap.add_argument("--source", help="only files whose name starts with this tag (e.g. bff)")
    ap.add_argument("--csv", default=str(gogpt_scoped_csv()), help="the GOGPT-scoped export")
    ap.add_argument("--out", help="output json (default work/external_<source>_<tag>.json)")
    a = ap.parse_args()
    today = dt.date.today().isoformat()
    if a.feedback:
        batch = Path(a.feedback).resolve()
        for p, n in write_feedback(feedback(batch, today), batch.name, today):
            print(f"{n} feedback row(s) -> {p}")
        return
    scope = make_scope(state=a.state, country=a.country)
    csv_path = Path(a.csv)
    if not csv_path.exists():
        sys.exit(f"ERROR: {csv_path} not found; run the fresh pull and scope_filter.py first")
    header, units, plants = load_export(csv_path, scope)
    if not plants:
        sys.exit(f"ERROR: no GEM plants for {scope['name']!r} in {csv_path}")
    auction = capacity_auctions.entry(scope["country"])
    read_rounds = {r["id"] for e in capacity_auctions.load().values() for r in e.get("rounds") or [] if r.get("read_in")}
    paths = [find_file(a.file)] if a.file else find_files(a.source)
    outs = []
    for path in paths:
        src = source_of(path)
        if not a.file and src in read_rounds:
            print(f"{path.name}: round {src} was already read in a batch (docs/reference/capacity_auctions.json); skipped")
            continue
        rows = read_rows(path)
        if not any(in_scope(r, scope) for r in rows):
            continue
        names = sorted({r.get("other_source") for r in rows if r.get("other_source")})
        dates = sorted({r.get("other_data_date") for r in rows if r.get("other_data_date")})
        peers = (load_peers(gem_export_csv(), scope, units)
                 if any(r.get("record_type") == "award" for r in rows) else None)
        data = build(rows, scope, header, units, plants, src, " / ".join(names), dates[-1] if dates else "",
                     today, path=path, auction=auction, peers=peers)
        out = Path(a.out) if a.out and len(paths) == 1 else work_dir() / f"external_{src}_{tag_of(scope)}.json"
        write(data, out)
        outs.append(out)
        print(f"{path.name}: {len(data['tasks'])} plant task(s) ({len(data['rows'])} points), "
              f"{len(data['leads'])} lead(s), {len(data['below_threshold'])} under the threshold, "
              f"{len(data['dropped'])} set aside, {len(data['problems'])} problem(s) -> {out.with_suffix('.md')}")
    if not outs:
        print(f"{scope['name']}: no comparison or award file in work/external/ covers this scope")
        return
    print("brief with: " + " ".join(f"--external {o}" for o in outs))


if __name__ == "__main__":
    main()
