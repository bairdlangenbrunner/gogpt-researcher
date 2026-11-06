"""A comparison with another database (external_compare.py, docs/reference/external_comparisons.md):
the CSV becomes one task per GEM plant and a list of leads, structural false alarms are set
aside, the brief builder and the gate carry the leads, and --feedback reports back only what
the comparison's own matching script should act on."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import external_compare as ec  # noqa: E402
from build_state_brief import render_external_leads  # noqa: E402
from state_gate import gate_external_followup  # noqa: E402

HEADER = ["Plant name", "GEM location ID", "GEM unit ID", "Unit name", "Country/Area", "State/Province",
          "Status", "Capacity (MW)", "Start year", "Turbine/Engine Technology", "Latitude", "Longitude",
          "Location accuracy", "Status Detail"]
COLUMNS = ["record_type", "country", "state", "gem_location_id", "gem_unit_id", "gem_plant_name",
           "gem_unit_name", "field", "gem_value", "other_value", "lead_name", "lead_unit_name",
           "lead_capacity_mw", "lead_fuel", "lead_status", "lead_start_year", "lead_owner", "lead_county",
           "lead_city", "lead_latitude", "lead_longitude", "other_source", "other_record_id",
           "other_record_url", "other_data_date", "match_method", "match_confidence", "note"]
L1, L2, L3 = "L100000000001", "L100000000002", "L100000000003"
G1, G2, G3, G4 = "G100000000001", "G100000000002", "G100000000003", "G100000000004"


def export(tmp_path):
    rows = [
        ["Alpha power station", L1, G1, "1", "Germany", "", "operating", "400", "1990", "combined cycle", "50.0", "10.0", "exact", ""],
        ["Alpha power station", L1, G2, "2", "Germany", "", "operating", "100", "1992", "gas turbine", "50.0", "10.0", "exact", ""],
        ["Beta power station", L2, G3, "1", "Germany", "", "cancelled - inferred 4 y", "300", "", "combined cycle", "51.0", "11.0", "approximate", ""],
        ["Gamma power station", L3, G4, "1", "Germany", "", "operating", "60", "2001", "gas turbine", "52.0", "12.0", "exact", ""],
        ["Elsewhere power station", "L100000000009", "G100000000009", "1", "France", "", "operating", "90", "2000", "gas turbine", "45.0", "5.0", "exact", ""],
    ]
    p = tmp_path / "scoped.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)
    return p


def row(**kw):
    base = {c: "" for c in COLUMNS}
    base.update({"country": "Germany", "other_source": "Test gasDB", "other_data_date": "2026-10-26",
                 "match_method": "crosswalk", "match_confidence": "high"})
    base.update(kw)
    return base


def comparison(tmp_path, rows):
    d = tmp_path / "work" / "external"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "testcompare_20261105.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    return p


def build(tmp_path, rows):
    scope = ec.make_scope(country="Germany")
    header, units, plants = ec.load_export(export(tmp_path), scope)
    path = comparison(tmp_path, rows)
    return ec.build(ec.read_rows(path), scope, header, units, plants, ec.source_of(path), "Test gasDB",
                    "2026-10-26", "2026-11-06", path=path)


def dis(pid, uid, field, gem, other, rid, **kw):
    return row(record_type="disagreement", gem_location_id=pid, gem_unit_id=uid, field=field,
               gem_value=gem, other_value=other, other_record_id=rid, **kw)


def test_one_task_per_plant_with_duplicates_collapsed(tmp_path):
    data = build(tmp_path, [
        dis(L1, G1, "Status", "operating", "mothballed", "X-1-1"),
        dis(L1, G1, "Status", "operating", "mothballed", "X-1-2"),   # the other database splits the unit
        dis(L1, G2, "Start year", "1992", "1995", "X-1-3"),
        dis(L3, G4, "Status", "operating", "retired", "X-3-1"),
    ])
    assert [t["plant_id"] for t in data["tasks"]] == [L1, L3]
    alpha = data["tasks"][0]
    assert alpha["unit_id"] is None and alpha["checks"] == []
    assert set(alpha["fields"]) == {"Status", "Status Detail", "Start year"}
    assert alpha["task"].count("Status. GEM has operating") == 1
    assert "X-1-1, X-1-2" in alpha["task"]
    assert "external_checks" in alpha["task"] and "not a source" in alpha["task"]
    assert len(data["rows"]) == 3


def test_structural_rows_are_set_aside(tmp_path):
    data = build(tmp_path, [
        dis(L1, G1, "Capacity (MW)", "400", "400.5", "X-1-1"),                 # rounding
        dis(L2, G3, "Start year", "", "2027", "X-2-1"),                       # cancelled: never a start year
        dis(L1, G2, "Turbine/Engine Technology", "gas turbine", "steam", "X-1-2",
            match_confidence="low"),                                          # low confidence, not status
        dis(L1, G2, "Hydrogen capable?", "", "yes", "X-1-3"),                  # never researched
        dis(L3, G4, "Capacity (MW)", "60", "60", "X-3-1"),                     # already matches
    ])
    reasons = sorted(d["reason"] for d in data["dropped"])
    assert reasons == ["gem_already_matches", "hydrogen_field", "low_confidence",
                       "start_year_on_shelved_or_cancelled", "within_rounding"]
    assert not data["tasks"]


def test_inferred_status_and_location_wording(tmp_path):
    data = build(tmp_path, [
        dis(L2, G3, "Status", "cancelled - inferred 4 y", "pre-construction", "X-2-1"),
        dis(L2, "", "Latitude", "51.0", "51.05", "X-2"),
        dis(L2, "", "Longitude", "11.0", "11.0", "X-2"),
        dis(L1, "", "Latitude", "50.0", "50.001", "X-1"),   # about 100 m: the same site
        dis(L1, "", "Longitude", "10.0", "10.0", "X-1"),
    ])
    beta = data["tasks"][0]["task"]
    assert "inferred from years without news" in beta
    assert "https://www.google.com/maps?q=51.05,11.0" in beta and "5.6 km away" in beta
    assert {"Latitude", "Longitude", "Location accuracy"} <= set(data["tasks"][0]["fields"])
    assert [d["reason"] for d in data["dropped"]] == ["same_site"]


def test_whole_plant_capacity_uses_the_units_named_in_the_note(tmp_path):
    data = build(tmp_path, [
        dis(L1, "", "Capacity (MW)", "500", "300", "X-1",
            note=f"Plant-level comparison: GEM's value is the total of units {G1} (1), {G2} (2)."),
        dis(f"{L2}, {L3}", "", "Capacity (MW)", "360", "200", "X-23"),
    ])
    alpha = next(t for t in data["tasks"] if t["plant_id"] == L1)
    assert "GEM has 500;" in alpha["task"]
    both = next(t for t in data["tasks"] if t["plant_id"] == L2)
    assert f"covers GEM plants {L2} and {L3} together" in both["task"]
    assert not data["problems"]


def test_problems_and_scope(tmp_path):
    data = build(tmp_path, [
        dis("L100000000077", "", "Status", "operating", "retired", "X-7"),
        dis(L1, G1, "Not a column", "a", "b", "X-1"),
        dis("L100000000009", "G100000000009", "Status", "operating", "retired", "F-1", country="France"),
    ])
    assert [p["problem"] for p in data["problems"]] == [
        "GEM plant ID is not in the current scoped export", "field 'Not a column' is not an export column"]
    assert not data["tasks"]


def test_leads_are_sorted_grouped_and_thresholded(tmp_path):
    lead = lambda **kw: row(record_type="lead", **kw)  # noqa: E731
    data = build(tmp_path, [
        lead(lead_name="Delta", lead_capacity_mw="120", lead_status="announced", other_record_id="X-10",
             match_method="none", match_confidence="medium"),
        lead(lead_name="Tiny", lead_capacity_mw="5", other_record_id="X-11", match_method="none"),
        lead(lead_name="Alpha", lead_unit_name="E1", lead_capacity_mw="3", gem_location_id=L1,
             other_record_id="X-1-8"),
        lead(lead_name="Alpha", lead_unit_name="E2", lead_capacity_mw="4", gem_location_id=L1,
             other_record_id="X-1-9"),
        lead(lead_name="Gamma North", lead_capacity_mw="70", gem_location_id=L3, match_method="name_and_distance",
             other_record_id="X-12", note=f"GEM may already have this as Gamma power station ({L3})."),
    ])
    kinds = {d["kind"]: d for d in data["leads"]}
    assert set(kinds) == {"new_plant", "missing_unit", "possible_duplicate"}
    unit = kinds["missing_unit"]
    assert unit["lead_id"] == f"test:{L1}"
    assert unit["records"] == ["X-1-8", "X-1-9"] and unit["capacity_mw"] == 7
    assert [d["name"] for d in data["below_threshold"]] == ["Tiny"]
    text = "\n".join(render_external_leads(data["leads"], "germany"))
    assert "external_followup" in text and "[" + unit["lead_id"] + "]" in text
    assert "E1 (3 MW); E2 (4 MW)" in text


def test_gate_wants_every_lead_answered(tmp_path):
    leads = [{"lead_id": "test:X-10", "records": ["X-10"], "kind": "new_plant", "name": "Delta",
              "capacity_mw": 120, "status": "announced", "gem_plant_id": None},
             {"lead_id": f"test:{L1}", "records": ["X-1-8"], "kind": "missing_unit", "name": "Alpha",
              "capacity_mw": 7, "status": "", "gem_plant_id": L1},
             {"lead_id": "test:X-12", "records": ["X-12"], "kind": "possible_duplicate", "name": "Gamma North",
              "capacity_mw": 70, "status": "", "gem_plant_id": L3}]
    index = {"mode": "update", "where": {"kind": "country", "name": "Germany"}, "external_followup": leads}
    lanes = {"newunits": [{"record_id": "nu1", "gem_plant_id": L1, "unit_name": "E1"}]}
    (tmp_path / "coverage.json").write_text(json.dumps({"external_followup": {
        "test:X-12": {"decision": "already_in_gem", "evidence": "Same plant.", "gem_plant_id": L3}}}))
    out, _ = gate_external_followup(index, lanes, tmp_path)
    assert [o[0] for o in out] == ["test:X-10"]
    assert gate_external_followup({"mode": "update"}, {}, tmp_path)[1] == [
        "skipped: the briefs were not built with --external"]


def test_feedback_lists_only_what_the_matching_script_acts_on(tmp_path):
    data = build(tmp_path, [
        dis(L1, G1, "Status", "operating", "mothballed", "X-1-1"),
        dis(L1, G2, "Start year", "1992", "1995", "X-1-3"),
        dis(L3, G4, "Status", "operating", "retired", "X-3-1"),
        dis(L3, G4, "Capacity (MW)", "60", "80", "X-3-1"),
        dis(L2, G3, "Start year", "", "2027", "X-2-1"),
    ])
    ext = tmp_path / "external_test_germany.json"
    ext.write_text(json.dumps(data), encoding="utf-8")
    batch = tmp_path / "batch"
    (batch / "briefs").mkdir(parents=True)
    (batch / "shards").mkdir()
    (batch / "briefs" / "_index.json").write_text(json.dumps({"external": {"files": [str(ext)]}}))
    (batch / "shards" / f"{L1}.json").write_text(json.dumps({"units": [], "external_checks": [
        {"record": "X-1-1", "field": "Status", "verdict": "other_right", "reason": "Mothballed in 2025."},
        {"record": "X-1-3", "field": "Start year", "verdict": "wrong_match", "reason": "X-1-3 is unit 3."}]}))
    (batch / "shards" / f"{L3}.json").write_text(json.dumps({"units": [
        {"gem_unit_id": G4, "findings": {"Capacity (MW)": {"value": "60", "refs": ["https://example.org"]}}}]}))
    out = ec.feedback(batch, "2026-11-06")
    rows = out[data["source"]]
    got = sorted((r["action"], r["other_record_id"], r["field"]) for r in rows)
    assert got == [("crosswalk_fix", "X-1-3", "Start year"),
                   ("ignore", "X-2-1", "Start year"),
                   ("ignore", "X-3-1", "Capacity (MW)")]
    [(path, n)] = ec.write_feedback(out, "germany", "2026-11-06", root=tmp_path)
    assert n == 3 and path.name == f"feedback_{data['source']}_germany_20261106.csv"
    assert path.read_text().splitlines()[0] == ",".join(ec.FEEDBACK_COLUMNS)


def test_find_file_takes_the_newest(tmp_path):
    d = tmp_path / "external" / "bff"
    d.mkdir(parents=True)
    for name in ("bffcompare_20260805.csv", "bffcompare_20261105.csv", "notes.csv"):
        (d / name).write_text("x")
    assert ec.find_file(root=tmp_path / "external").name == "bffcompare_20261105.csv"
    assert ec.source_of(d / "bffcompare_20261105.csv") == "bff"
