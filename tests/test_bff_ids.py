"""bff_ids.py: the BFF IDs GEM holds, and a missing one only when the crosswalk is sure (Dan O'Beirne 2026-12-21)."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import bff_ids  # noqa: E402

MAP_COLS = ["BFF plant ID", "BFF unit ID", "GEM unit ID in BFF if different", "GEM unit ID", "Comments"]


def _write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


def _row(lid, uid, loc="", unit="", lat="53.0", lon="-7.0"):
    return {"GEM location ID": lid, "GEM unit ID": uid, "Unit name": uid[-1], "Other IDs (location)": loc,
            "Other IDs (unit)": unit, "Latitude": lat, "Longitude": lon}


def _cw(tmp_path, monkeypatch, mapping, all_rows):
    monkeypatch.setenv("GOGPT_BFF_DIR", str(tmp_path))
    _write(tmp_path / "bff-to-gem-mapping-2026-10-26.csv", MAP_COLS, mapping)
    _write(tmp_path / "gasDB_units-2026-10-26.csv", ["BFF unit ID", "Latitude", "Longitude"],
           [{"BFF unit ID": "IE-25-1", "Latitude": "53.001", "Longitude": "-7.0"},
            {"BFF unit ID": "IE-25-2", "Latitude": "53.001", "Longitude": "-7.0"},
            {"BFF unit ID": "IE-26-1", "Latitude": "56.0", "Longitude": "-7.0"}])
    return bff_ids.Crosswalk(all_rows)


def test_sure_unit_and_plant_code(tmp_path, monkeypatch):
    rows = [_row("L1", "G1"), _row("L1", "G2")]
    cw = _cw(tmp_path, monkeypatch, [
        {"BFF plant ID": "IE-25", "BFF unit ID": "IE-25-1", "GEM unit ID": "G1"},
        {"BFF plant ID": "IE-25", "BFF unit ID": "IE-25-2", "GEM unit ID": "G2", "Comments": "BFF excluded: retired"}], rows)
    b = cw.plant("L1", rows)
    assert b["plant"] == {"have": [], "add": "IE-25"}
    assert [u["add"] for u in b["units"]] == [["IE-25-1"]]      # the excluded one is a known doubt


def test_far_point_other_plant_and_disagreement_are_not_sure(tmp_path, monkeypatch):
    rows = [_row("L1", "G1"), _row("L2", "G9", unit="Beyond Fossil Fuels: IE-25-2"), _row("L3", "G3")]
    cw = _cw(tmp_path, monkeypatch, [
        {"BFF plant ID": "IE-25", "BFF unit ID": "IE-25-2", "GEM unit ID": "G1"},              # held at another plant
        {"BFF plant ID": "IE-26", "BFF unit ID": "IE-26-1", "GEM unit ID": "G3"},              # 330 km away
        {"BFF plant ID": "IE-25", "BFF unit ID": "IE-25-1", "GEM unit ID": "G3",
         "GEM unit ID in BFF if different": "G7"}], rows)
    assert cw.plant("L1", rows[:1]) is None
    assert cw.plant("L3", rows[2:]) is None


def test_held_codes_read_every_label(tmp_path, monkeypatch):
    rows = [_row("L1", "G1", loc="BNA: BNA1, Beyond Fossil Fuels: IE-25",
                 unit="Beyond Fossil Fuels (on converted unit): IE-25-1, Beyond Fossil Fuels: IE-25-2")]
    cw = _cw(tmp_path, monkeypatch, [], rows)
    b = cw.plant("L1", rows)
    assert b["plant"] == {"have": ["IE-25"], "add": ""}
    assert b["units"][0]["have"] == ["IE-25-1", "IE-25-2"]


def _cw_free(tmp_path, monkeypatch, units, all_rows, mapping=()):
    monkeypatch.setenv("GOGPT_BFF_DIR", str(tmp_path))
    _write(tmp_path / "bff-to-gem-mapping-2026-10-26.csv", MAP_COLS, list(mapping))
    _write(tmp_path / "gasDB_units-2026-10-26.csv",
           ["BFF unit ID", "Country", "Plant name", "Plant name local", "Unit name", "Capacity (MW)", "Latitude", "Longitude"], units)
    return bff_ids.Crosswalk(all_rows)


def _bu(code, name, unit, cap, lat="53.3", lon="-6.4", country="Ireland"):
    return {"BFF unit ID": code, "Country": country, "Plant name": name, "Unit name": unit, "Capacity (MW)": cap,
            "Latitude": lat, "Longitude": lon}


def test_new_plant_by_name_and_capacity_without_a_point(tmp_path, monkeypatch):
    cw = _cw_free(tmp_path, monkeypatch, [_bu("IE-35-1", "Grange Backup Power station", "IC1-6", "111"),
                                          _bu("IE-36-1", "Grange Castle", "1", "50")], [])
    b = cw.new_plant("Ireland", "Grange Backup Power power station", (None, None), [("Engines 1-6", 111.2)])
    assert b["plant"]["add"] == "IE-35" and b["units"][0]["add"] == ["IE-35-1"]
    assert cw.new_plant("Ireland", "Grange Backup Power power station", (None, None), [("Engines 1-6", 150.0)]) is None


def test_new_plant_needs_the_point_close_and_a_free_plant(tmp_path, monkeypatch):
    held_row = _row("L5", "G5", unit="Beyond Fossil Fuels: IE-40-1")
    cw = _cw_free(tmp_path, monkeypatch, [_bu("IE-35-1", "Zanders Paper", "1", "21", lat="50.99", lon="7.13"),
                                          _bu("IE-40-2", "Kilmore", "2", "30")], [held_row])
    assert cw.new_plant("Ireland", "Zanders Paper power station", ("50.991", "7.13"), [("ST1", 21.5)])["plant"]["add"] == "IE-35"
    assert cw.new_plant("Ireland", "Zanders Paper power station", ("52.0", "7.13"), [("ST1", 21.5)]) is None
    # IE-40 already has a unit at a GEM plant: a new plant never takes it
    assert cw.new_plant("Ireland", "Kilmore power station", ("53.3", "-6.4"), [("2", 30.0)]) is None


def test_new_units_pair_by_name_and_leave_a_tie(tmp_path, monkeypatch):
    rows = [_row("L7", "G7", loc="Beyond Fossil Fuels: IE-7", unit="Beyond Fossil Fuels: IE-7-1")]
    cw = _cw_free(tmp_path, monkeypatch, [_bu("IE-7-2", "Cushaling", "ED3", "58"), _bu("IE-7-3", "Cushaling", "ED5", "58"),
                                          _bu("IE-7-4", "Cushaling", "GuD1 neu (GT11, DT12)", "219.7")], rows)
    b = cw.new_units("L7", rows, [("GUD 1 neu, timepoint 1", 219.7)])
    assert b["units"][0]["add"] == ["IE-7-4"]
    assert cw.new_units("L7", rows, [("1 timepoint 2", 58.0)]) is None       # two BFF units of that size: no pair
