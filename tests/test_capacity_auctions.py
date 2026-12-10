"""Capacity auctions (docs/reference/capacity_auctions.json): what an award means for GEM's status
per country, the rounds still to read, the blocks every brief of the country carries, award files
through external_compare.py, and the auction source in the statewide coverage gate."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import capacity_auctions as ca  # noqa: E402
import external_compare as ec  # noqa: E402
from state_gate import gate_source_coverage  # noqa: E402

REGISTRY = {"countries": {
    "Germany": {"mechanism": "Test tenders", "runs_it": "the regulator", "coverage_id": "test-tenders",
                "pages": [{"name": "Results", "url": "https://example.org/results"}],
                "derated": "Awards are derated MW.",
                "award_status": {"confirmed": True, "minimum_status": "pre-construction",
                                 "rule": "An awarded plant is at least pre-construction.", "ruling": "test"},
                "rounds": [{"id": "de-r1", "name": "Round 1", "results_date": "2026-11-03",
                            "results_url": "https://example.org/r1", "read_in": None},
                           {"id": "de-r0", "name": "Round 0", "results_date": "2026-01-01", "read_in": "batches/x"},
                           {"id": "de-r2", "name": "Round 2", "results_date": None, "read_in": None}]},
    "Poland": {"mechanism": "Capacity market", "runs_it": "PSE", "pages": [], "derated": "",
               "award_status": {"confirmed": False, "minimum_status": None, "rule": "Activity only.", "ruling": None},
               "rounds": []}}}


def registry(tmp_path):
    p = tmp_path / "capacity_auctions.json"
    p.write_text(json.dumps(REGISTRY), encoding="utf-8")
    return p


def test_entry_due_rounds_and_rule(tmp_path):
    p = registry(tmp_path)
    e = ca.entry("germany", p)
    assert e["country"] == "Germany" and ca.source_id(e) == "test-tenders"
    assert [r["id"] for r in ca.due_rounds(e, "2026-11-06")] == ["de-r1"]
    assert ca.due_rounds(e, "2026-11-01") == []
    text, fields, checks = ca.plant_task(e)
    assert "at least pre-construction" in text and fields == ["Status Detail", "Status"] and checks == []
    pl = ca.entry("Poland", p)
    assert ca.source_id(pl) == "capacity-auctions"
    assert ca.plant_task(pl)[1] == ["Status Detail"] and "not yet agreed" in ca.plant_task(pl)[0]
    assert ca.entry("Spain", p) is None


def test_scope_block_and_mark_read(tmp_path):
    p = registry(tmp_path)
    block = "\n".join(ca.scope_block(ca.entry("Germany", p), "germany", "2026-11-06"))
    assert "de-r1" in block and "de-r0" not in block and "id `test-tenders`" in block
    assert ca.mark_read("de-r1", "germany", p)
    assert ca.due_rounds(ca.entry("Germany", p), "2026-11-06") == []
    assert not ca.mark_read("nope", "germany", p)


HEADER = ["Plant name", "GEM location ID", "GEM unit ID", "Unit name", "Country/Area", "State/Province",
          "Status", "Capacity (MW)", "Status Detail", "Latitude", "Longitude"]


def test_award_file_becomes_plant_tasks_and_leads(tmp_path):
    exp = tmp_path / "scoped.csv"
    with open(exp, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerow(["Alpha power station", "L100000000001", "G100000000001", "1", "Germany", "", "announced", "500", "", "50", "10"])
        w.writerow(["Beta power station", "L100000000002", "G100000000002", "1", "Germany", "", "pre-construction", "300", "", "51", "11"])
    rows = [{c: "" for c in ec_columns()} | {"country": "Germany", "other_source": "Test tenders round 1",
                                             "other_data_date": "2026-11-03",
                                             "other_record_url": "https://example.org/r1", **kw}
            for kw in ({"record_type": "award", "gem_location_id": "L100000000001", "gem_unit_id": "G100000000001",
                        "other_value": "awarded", "other_record_id": "B-1", "lead_capacity_mw": "425"},
                       {"record_type": "award", "gem_location_id": "L100000000002", "other_value": "not awarded",
                        "other_record_id": "B-2"},
                       {"record_type": "award", "other_value": "awarded", "other_record_id": "B-3",
                        "lead_name": "Gamma GuD", "lead_capacity_mw": "600"},
                       {"record_type": "award", "gem_location_id": "L100000000099", "other_value": "awarded",
                        "other_record_id": "B-4", "lead_name": "Coal site conversion",
                        "gem_plant_name": "Coal power station"},
                       {"record_type": "award", "other_value": "not awarded", "other_record_id": "B-5",
                        "lead_name": "Small engines", "lead_capacity_mw": "10"},
                       {"record_type": "award", "gem_location_id": "L100000000002", "gem_unit_id": "G100000000002",
                        "other_value": "not awarded", "other_record_id": "B-6",
                        "other_record_url": "https://press.example.com/story"})]
    scope = ec.make_scope(country="Germany")
    header, units, plants = ec.load_export(exp, scope)
    data = ec.build(rows, scope, header, units, plants, "de-r1", "Test tenders round 1", "2026-11-03",
                    "2026-11-06", auction=ca.entry("Germany", registry(tmp_path)))
    assert data["kind"] == "awards" and not data["rows"] and not data["problems"]
    alpha = next(t for t in data["tasks"] if t["plant_id"] == "L100000000001")
    assert "won an award" in alpha["task"] and "report pre-construction" in alpha["task"]
    assert "https://example.org/r1" in alpha["task"] and "never stage them as capacity" in alpha["task"]
    assert alpha["fields"] == ["Status", "Status Detail"] and alpha["section"] == "Capacity auction"
    beta = next(t for t in data["tasks"] if t["plant_id"] == "L100000000002")
    assert "did not win" in beta["task"] and "official source" in beta["task"]
    press = [ln for ln in beta["task"].split("\n") if "B-6" in ln]
    assert press and "press report" in press[0] and "official source" not in press[0]
    assert [d["record"] for d in data["below_threshold"]] == ["B-5"]
    kinds = {d["record"]: d["kind"] for d in data["leads"]}
    assert kinds == {"B-3": "auction_award", "B-4": "auction_award"}
    conv = next(d for d in data["leads"] if d["record"] == "B-4")
    assert "not a GOGPT plant" in conv["note"] and conv["gem_plant_name"] == "Coal power station"


def ec_columns():
    return ["record_type", "country", "state", "gem_location_id", "gem_unit_id", "gem_plant_name",
            "gem_unit_name", "field", "gem_value", "other_value", "lead_name", "lead_unit_name",
            "lead_capacity_mw", "lead_fuel", "lead_status", "lead_start_year", "lead_owner", "lead_county",
            "lead_city", "lead_latitude", "lead_longitude", "other_source", "other_record_id",
            "other_record_url", "other_data_date", "match_method", "match_confidence", "note"]


def test_find_files_newest_per_source(tmp_path):
    d = tmp_path / "external"
    d.mkdir()
    for name in ("bffcompare_20260805.csv", "bffcompare_20261105.csv", "de-r1awards_20261103.csv",
                 "de-r1awards_20261104.csv", "other.csv"):
        (d / name).write_text("x")
    got = sorted(p.name for p in ec.find_files(root=d))
    assert got == ["bffcompare_20261105.csv", "de-r1awards_20261104.csv"]
    assert ec.source_of(d / "de-r1awards_20261104.csv") == "de-r1"


def test_gate_wants_the_auction_source(tmp_path):
    batch = tmp_path / "germany"
    batch.mkdir()
    cov_dir = tmp_path / "lists"
    cov_dir.mkdir()
    (cov_dir / "germany.json").write_text(json.dumps([{"id": "register", "name": "Register", "url": "u", "what": "w"}]))
    (batch / "coverage.json").write_text(json.dumps({"sources": {
        "register": {"status": "searched", "how": "read it", "found": "nothing new"}}}))
    index = {"capacity_auctions": {"source": {"id": "test-tenders", "name": "Test tenders", "url": "u"}}}
    out, _ = gate_source_coverage(batch, index, coverage_dir=cov_dir)
    assert [o[0] for o in out] == ["test-tenders"]
    assert gate_source_coverage(batch, {}, coverage_dir=cov_dir)[0] == []


def test_the_real_registry_parses():
    countries = ca.load()
    assert {"Germany", "Poland", "United Kingdom", "Ireland", "Italy", "Belgium", "France"} <= set(countries)
    for name, e in countries.items():
        assert e["mechanism"] and e["runs_it"] and "award_status" in e, name
        # A minimum status only on a confirmed rule; a confirmed rule may have none (Ireland: Status Detail only).
        if e["award_status"]["minimum_status"] is not None:
            assert e["award_status"]["confirmed"], name
        if e["award_status"]["confirmed"]:
            assert e["award_status"]["ruling"], name
        for r in e.get("rounds") or []:
            assert r["id"] and r["name"], name


def test_unsourceable_values_get_no_source_task():
    import build_state_brief as bsb
    r = {"Backup Power": "no", "Backup Power Data Source": "", "Owner(s)": "Acme [100%]",
         "Owners Data Source": "", "Equipment Manufacturer/Model": "not found",
         "Equipment Manufacturer/Model Data Source": ""}
    got = [h for h, _ in bsb.empty_source_values(r)]
    assert "Backup Power" not in got and "Equipment Manufacturer/Model" not in got and "Owner(s)" in got


def test_whole_plant_award_asks_for_new_units_with_the_coal_units(tmp_path):
    exp = tmp_path / "scoped.csv"
    with open(exp, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER + ["Fuel"])
        w.writerow(["Coal site", "L100000000003", "G100000000003", "CC1", "Germany", "", "pre-construction", "900", "", "51", "14", "fossil gas"])
    scope = ec.make_scope(country="Germany")
    header, units, plants = ec.load_export(exp, scope)
    peers = {"L100000000003": [{"Unit name": "Unit A", "GEM unit ID": "G100000000009",
                                "Capacity (MW)": "535", "Status": "operating"}]}
    rows = [{c: "" for c in ec_columns()} | {"record_type": "award", "country": "Germany",
            "gem_location_id": "L100000000003", "other_value": "awarded", "other_record_id": "Z-1",
            "other_record_url": "https://example.org/r1"}]
    data = ec.build(rows, scope, header, units, plants, "de-r1", "Round 1", "2026-11-03", "2026-11-06",
                    auction=ca.entry("Germany", registry(tmp_path)), peers=peers)
    t = data["tasks"][0]
    assert "newunits" in t["task"] and "Unit A (G100000000009, 535 MW, operating)" in t["task"]
    assert {"Unit name", "Fuel", "Capacity (MW)"} <= set(t["fields"])


def test_skip_exact_location_source():
    import build_state_brief as bsb
    r = {"Latitude": "50", "Latitude Data Source": "", "Location accuracy": "exact",
         "Owner(s)": "Acme [100%]", "Owners Data Source": ""}
    bsb.SKIP.clear()
    before = [h for h, _ in bsb.empty_source_values(r)]
    bsb.SKIP.add("exact-location-source")
    after = [h for h, _ in bsb.empty_source_values(r)]
    bsb.SKIP.clear()
    assert "Owner(s)" in after and not set(after) & set(bsb.LOCATION_POINT_FIELDS)
    assert len(before) >= len(after)


def test_confirmed_rule_without_minimum_status_never_moves_status():
    e = {"country": "Ireland", "mechanism": "SEM auctions", "runs_it": "EirGrid", "derated": "",
         "award_status": {"confirmed": True, "minimum_status": None, "rule": "Status Detail only.",
                          "ruling": "Dan O'Beirne, 2026-11-17"}}
    text, fields, _ = ca.plant_task(e)
    assert fields == ["Status Detail"]
    assert "GEM rule for Ireland" in text
