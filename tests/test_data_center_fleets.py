"""Offline tests for scripts/data_center_fleets.py (no network, no database)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import data_center_fleets as dcf  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "data_center_fleets"


def one(units):
    assert len(units) == 1, units
    return units[0]


def test_count_word_then_rating():
    u = one(dcf.parse_generator_lines("The site has forty-eight (48) 3,000 kW diesel-fired emergency generators."))
    assert u["count"] == 48 and u["mw_each"] == 3.0 and u["fuel"] == "diesel"
    assert dcf.sum_fleet([u]) == 144.0


def test_range_each():
    u = one(dcf.parse_generator_lines("Emergency Generators EU-001 through EU-032: Caterpillar 3516C, 2,500 kWe each"))
    assert u["count"] == 32 and u["mw_each"] == 2.5


def test_n_times_mw_natural_gas():
    u = one(dcf.parse_generator_lines("The plan is 12 x 2.5 MW natural gas-fired engine generator sets."))
    assert u["count"] == 12 and u["mw_each"] == 2.5 and u["fuel"] == "natural gas"
    assert dcf.sum_fleet([u]) == 30.0


def test_horsepower_only_is_unknown():
    units = dcf.parse_generator_lines("Four (4) 4,332 HP diesel-fired emergency generator engines.")
    assert units and all(u["mw_each"] is None for u in units)
    assert dcf.sum_fleet(units) is None
    assert dcf.classify(None, 50, True) == "unknown_capacity"


def test_mechanical_kw_is_not_electrical():
    units = dcf.parse_generator_lines("Two (2) 4,332 HP (3,230 mechanical kilowatts) diesel generator engines.")
    assert dcf.sum_fleet(units) is None


def test_stated_total():
    u = one(dcf.parse_generator_lines("installation of emergency back-up generators with a total power capacity of approximately 250 Megawatts and tanks"))
    assert u["mw_each"] == 250.0 and u.get("total_only")


def test_heat_input_only_counts_engines():
    u = one(dcf.parse_generator_lines("Fifteen diesel-powered emergency generators, each with a maximum heat input rating of 18.76 MMBtu/hr"))
    assert u["count"] == 15 and u["mw_each"] is None


def test_classify():
    assert dcf.classify(None, 50, False) == "no_generators"
    assert dcf.classify(49.9, 50, True) == "below_threshold"
    assert dcf.classify(50.0, 50, True) == "at_threshold"
    assert dcf.classify(20.0, 20, True) == "at_threshold"
    assert dcf.classify(30.0, 50, True, incomplete=True) == "unknown_capacity"
    assert dcf.classify(80.0, 50, True, incomplete=True) == "at_threshold"
    assert dcf.classify(None, 50, False, has_documents=False) == "no_documents"


def test_site_without_documents_is_no_documents():
    site = {"name": "Nimbus Data Center", "operator": "Nimbus", "address": "", "city": "Ames",
            "permits": [], "docs": [], "source": "lead", "lead_notes": "named in a county notice"}
    rec = dcf.analyze_site(site, {}, 50, 12, {}, offline=True)
    assert rec["verdict"] == "no_documents"
    assert "No permit document is on record" in rec["source_notes"]
    assert "Lead note: named in a county notice" in rec["source_notes"]


def test_threshold_eu():
    assert dcf.threshold_for({"country": "Germany"}) == 20.0
    assert dcf.threshold_for({"country": "United Kingdom"}) == 20.0
    assert dcf.threshold_for({"country": "United States"}) == 50.0


def test_genset_table_groups_and_no_double_count():
    r = dcf.parse_genset_specs((FIX / "ms_genset_table.txt").read_text())
    assert len(r["units"]) == 4
    assert round(sum(u["mw_each"] for u in r["units"]), 3) == 2.75 * 3 + 0.75
    labels = list(r["groups"])
    assert labels == ["Building 1", "Building 2"]
    assert r["groups"]["Building 1"]["engines"] == 3


def test_extract_fleet_prefers_unit_lines_and_builds_phases():
    f = dcf.extract_fleet((FIX / "ms_genset_table.txt").read_text())
    assert f["method"] == "numbered generator lines"
    assert dcf.sum_fleet(f["units"]) == 9.0  # 3 x 2.75 + 0.75
    assert [p["label"] for p in f["phases"]] == ["Building 1", "Building 2"]


def test_inventory_form_label_beats_design_capacity():
    units = dcf.parse_inventory_form((FIX / "mi_inventory_form.txt").read_text())
    assert len(units) == 4
    assert units[2]["mw_each"] == 1.25 and "design capacity" in units[2]["note"]
    assert units[3]["mw_each"] is None and units[3]["heat_input_only"]
    assert dcf.sum_fleet(units) == 3 + 3 + 1.25
    assert dcf.classify(dcf.sum_fleet(units), 50, True, incomplete=True) == "unknown_capacity"


def test_eu_rows_skip_fire_pump():
    units = dcf.parse_eu_rows((FIX / "mi_pti_rows.txt").read_text())
    assert len(units) == 2 and dcf.sum_fleet(units) == 5.5
    assert units[0]["fuel"] == "diesel"


def test_match_gem_by_brand_and_city():
    plants = {"L1": {"id": "L1", "name": "Amazon Web Services Ridgeland Data Center power station", "city": "Ridgeland",
                     "operator": "Amazon Data Services", "rows": [{}]},
              "L2": {"id": "L2", "name": "Compass Meridian", "city": "Meridian", "operator": "Compass", "rows": [{}]}}
    site = {"name": "Amazon Data Services Inc, JAN200", "operator": "Amazon Data Services Inc", "city": "Ridgeland", "address": ""}
    assert dcf.match_gem(site, plants)["id"] == "L1"
    other = {"name": "Amazon Data Services Inc, JAN250", "operator": "Amazon Data Services", "city": "Clinton", "address": ""}
    assert dcf.match_gem(other, plants) is None


def test_city_from_address():
    assert dcf.city_from_address("1001 Industrial Park Drive Clinton, MS 39056") == "Clinton"
    assert dcf.city_from_address("10 Main St, Saline, MI 48176") == "Saline"


def test_candidate_detection():
    assert dcf.looks_like_data_center("Compass Datacenters JAN I, LLC")
    assert dcf.looks_like_data_center("Amazon Data Services Inc, JAN250 Site")
    assert dcf.looks_like_data_center("Acme Plastics", "NAICS 518210")
    assert not dcf.looks_like_data_center("Acme Plastics")


def test_site_ids_are_stable_and_unique():
    sites = [{"operator": "Amazon", "name": "a", "city": "Canton"}, {"operator": "Amazon", "name": "b", "city": "Canton"}]
    dcf.assign_site_ids(sites)
    assert sites[0]["site_id"] == "amazon-canton" and sites[1]["site_id"] == "amazon-canton-2"


def test_writes_only_under_work(tmp_path):
    try:
        dcf.write_outputs({"name": "X", "tag": "x"}, 50.0, [], [], tmp_path)
    except SystemExit as e:
        assert "outside work" in str(e)
    else:
        raise AssertionError("expected refusal")


# ---------------------------------------------------------------- Virginia DEQ equipment tables (ekW)

VA = Path(__file__).parent / "fixtures" / "data_center_fleets_va"


def va(name):
    return (VA / name).read_text()


def test_ekw_is_an_electrical_rating():
    u = one(dcf.parse_generator_lines("Four (4) Cummins 900DQFAD 900 ekW diesel emergency generators."))
    assert u["count"] == 4 and u["mw_each"] == 0.9 and u["kw_each"] == 900
    # a space after the thousands comma is read as one number
    u = one(dcf.parse_generator_lines("Six (6) emergency diesel generators, 2, 000 ekW each."))
    assert u["count"] == 6 and u["mw_each"] == 2.0


def test_va_table_counts_phrase_and_adds_both_tables():
    units = dcf.parse_va_equipment_table(va("74232_table.txt"))
    assert sorted((u["count"], u["kw_each"]) for u in units) == [(1, 1500.0), (1, 1588.0), (62, 2250.0)]
    assert round(dcf.sum_fleet(units), 3) == 142.588     # the bhp column is never used
    assert not any(u.get("uncertain") for u in units)


def test_va_table_units_tags_and_reference_ranges():
    units = dcf.parse_va_equipment_table(va("74085_table.txt"))
    assert sorted((u["count"], u["kw_each"]) for u in units) == [
        (1, 600.0), (1, 750.0), (1, 1600.0), (1, 2000.0), (6, 2500.0), (90, 2500.0)]
    assert round(dcf.sum_fleet(units), 2) == 244.95


def test_va_table_bare_parenthesis_counts():
    units = dcf.parse_va_equipment_table(va("74342_table.txt"))
    assert sorted((u["count"], u["kw_each"]) for u in units) == [
        (1, 400.0), (1, 600.0), (1, 750.0), (2, 750.0), (2, 2000.0), (44, 2800.0), (52, 2750.0)]
    assert round(dcf.sum_fleet(units), 2) == 273.45


def test_va_table_one_engine_per_row_with_ekw_on_its_own_line():
    units = dcf.parse_va_equipment_table(va("73643_rows.txt"))
    assert units and all(u["count"] == 1 and u["kw_each"] == 2500.0 for u in units)


def test_va_table_word_counts_and_wrapped_references():
    units = dcf.parse_va_equipment_table(va("74086_table.txt"))
    assert sorted((u["count"], u["kw_each"]) for u in units) == [(1, 750.0), (10, 2250.0), (28, 2250.0)]


def test_va_table_spaced_thousands_and_prefixed_ranges():
    units = dcf.parse_va_equipment_table(va("72367_range.txt"))
    u = one(units)
    assert u["count"] == 7 and u["kw_each"] == 2000.0


def test_va_table_wins_in_extract_fleet_and_names_its_basis():
    fleet = dcf.extract_fleet(va("74232_table.txt"))
    assert fleet["method"] == "equipment table"
    assert round(dcf.sum_fleet(fleet["units"]), 3) == 142.588
    assert dcf.classify(dcf.sum_fleet(fleet["units"]), 50, True) == "at_threshold"


def test_va_table_ignores_text_without_a_table():
    assert dcf.parse_va_equipment_table("Each engine shall operate at 300 ekW (electrical kilowatt) output.") == []


def _va_sum(name):
    units = dcf.parse_va_equipment_table(va(name))
    return sum(u["count"] for u in units), round(dcf.sum_fleet(units), 2), units


def test_va_table_alternative_models_are_one_row():
    # Aligned IAD03: "(48) Caterpillar C175-16 and/or Caterpillar 3516E", two 3,000 ekW ratings for one row
    assert _va_sum("74247_alternate_models.txt")[:2] == (50, 146.0)


def test_va_table_row_without_rating_takes_the_row_above():
    # Scout: "Thirty-six (36) Cummins ... with SCR controls" has no rating cell of its own
    n, mw, units = _va_sum("52629_inherited_row.txt")
    assert (n, mw) == (92, 272.0)
    assert [u["count"] for u in units if u.get("uncertain")] == [36]


def test_va_table_spaced_hyphen_count_words():
    # Vantage VA16: "Twenty- two (22)" over "EG-01 through EG-22"
    assert _va_sum("74287_split_words.txt")[:2] == (22, 60.5)


def test_va_table_rating_split_over_lines_and_mwe_turbines():
    # Vantage VA2: "2,750" and "ekW" on separate lines; eight 16.5 MWe gas turbines
    n, mw, units = _va_sum("74242_split_units_mwe.txt")
    assert (n, mw) == (59, 272.25)
    assert (8, 16500.0) in [(u["count"], u["kw_each"]) for u in units]


def test_va_table_plain_kw_in_previously_permitted_table():
    # Amazon DCA-51: older rows are rated "2,000 kW (each unit)"
    assert _va_sum("74198_plain_kw.txt")[:2] == (17, 44.5)


def test_va_table_count_goes_to_its_own_row():
    # Microsoft AVC43: "Forty (40) ... 3,100 kWe, each" then "Two (2) ... 500 kWe, each"
    assert _va_sum("53071_counts_by_row.txt")[:2] == (42, 125.0)


def test_va_table_fire_pumps_never_take_a_count_or_rating():
    # Microsoft Manassas: one 750 ekW gen-set, twenty 3,100 ekW, two 110 bhp fire pumps
    assert _va_sum("74237_fire_pumps.txt")[:2] == (21, 62.75)


def test_va_table_either_size_row_takes_the_larger_rating():
    # QTS Richmond V: 247 sets at "2,500 kW each Or, 2,250 kW each", plus eight 1,250 kW house sets
    assert _va_sum("53259_or_sizes.txt")[:2] == (255, 627.5)
    # QTS Richmond: twelve rows; the 99-engine row allows 2,500 kW or 2,250 kW
    assert _va_sum("51232_or_sizes_large.txt")[:2] == (544, 1331.15)


def test_va_table_derated_figure_is_not_a_second_engine():
    # CyrusOne Northern Virginia: "1,500 ekW (de-rated to 1,125 ekW)" is one set at nameplate
    assert _va_sum("74164_derated.txt")[:2] == (21, 49.5)
