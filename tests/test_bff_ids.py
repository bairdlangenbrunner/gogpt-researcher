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
