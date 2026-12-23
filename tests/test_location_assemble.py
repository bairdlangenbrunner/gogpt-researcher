"""End to end for the location step (docs/reference/location.md): a shard
that followed the ladder becomes one plant-level location record, the
record passes state_gate.gate_location and build_review_package.validate,
a second-look shard replaces the first one's location, and an untasked
move becomes a question."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from assemble_state import Assembler  # noqa: E402
from build_review_package import validate  # noqa: E402
from state_gate import gate_location  # noqa: E402

WHERE = {"kind": "state", "name": "Kansas", "slug": "kansas",
         "country": "United States", "postal": "ks"}
HEADER = ["Country/Area", "Plant name", "Unit name", "Status", "Capacity (MW)", "Latitude",
          "Longitude", "Location accuracy", "Location Data Source", "City", "State/Province",
          "GEM location ID", "GEM unit ID"]
PIN = "https://www.google.com/maps/search/?api=1&query=38.50000,-97.50000"
DOC = "https://www.kdhe.ks.gov/permits/riverside-plant.pdf"


def setup(tmp_path, tasked=True, cur=("38.4", "-97.6", "approximate")):
    (tmp_path / "briefs").mkdir()
    (tmp_path / "shards").mkdir()
    task = {"text": "Location accuracy is approximate.", "fields": list(FIELDS), "checks": [25]}
    index = {"mode": "update", "where": WHERE, "scope": "ladder", "plants": [
        {"plant_id": "L1", "plant_name": "Riverside", "unit_ids": ["G1", "G2"],
         "tasks": {"G1": [{"text": "Capacity is blank.", "fields": ["Capacity (MW)"],
                           "checks": [12]}]},
         "plant_tasks": [task] if tasked else []}]}
    (tmp_path / "briefs" / "_index.json").write_text(json.dumps(index), encoding="utf-8")
    csv_path = tmp_path / "export.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for uid, name in (("G1", "1"), ("G2", "2")):
            w.writerow(["United States", "Riverside", name, "operating", "100", cur[0], cur[1],
                        cur[2], "https://old.example.com/source", "Salina", "Kansas", "L1", uid])
    return csv_path


FIELDS = ("Latitude", "Longitude", "Location accuracy")


def finding(value):
    return {"value": value, "refs": [DOC, PIN],
            "verifications": [{"url": DOC, "ok": True, "contains_value": True, "name_found": True}],
            "tier": "high", "independent": False,
            "note": "The air permit application from May 2026 gives the plant's address."}


def shard(location=None, point=("38.50000", "-97.50000", "exact"), notes=None):
    s = {"meta": {"plant_id": "L1", "plant_name": "Riverside", "state": "Kansas",
                  "mode": "update", "model": "sonnet", "done": True},
         "units": [{"gem_unit_id": "G1", "unit_name": "1", "findings": {}, "not_found": [],
                    "notes": notes or ("The air permit application from May 2026 gives the "
                                       "address. The turbine hall and two stacks are visible "
                                       "in satellite imagery at the geocoded point.")},
                   {"gem_unit_id": "G2", "unit_name": "2", "findings": {}, "not_found": [],
                    "notes": "Same site as unit 1."}],
         "plant_findings": {f: finding(v) for f, v in zip(FIELDS, point)},
         "qa": [], "monitor": [], "newunits": [], "entities": [], "source_log": []}
    if location is not None:
        s["location"] = location
    return s


def run(tmp_path, csv_path):
    a = Assembler(tmp_path, csv_path, "2026Q4")
    a.run()
    return a


def test_ladder_shard_becomes_one_record(tmp_path):
    csv_path = setup(tmp_path)
    loc = {"method": "address", "moved_m": 0, "control_points": [], "fit_m": None,
           "image": "", "needs_review": False, "review_note": ""}
    (tmp_path / "shards" / "L1.json").write_text(json.dumps(shard(loc)), encoding="utf-8")
    a = run(tmp_path, csv_path)
    recs = [r for r in a.lanes["updates"] if "Latitude" in r.get("fields", {})]
    assert len(recs) == 1
    r = recs[0]
    assert r["record_id"] == "L1:plant:location"
    assert r["fields"] == {"Latitude": "38.50000", "Longitude": "-97.50000",
                           "Location accuracy": "exact"}
    assert r["verdict"] == "change"
    assert r["applies_to_all_units"] and r["sibling_unit_ids"] == ["G2"]
    assert set(r["sibling_current"]["G2"]) == set(FIELDS)
    assert r["location_method"] == "address"
    assert 13_000 < r["location_moved_m"] < 15_000
    assert r["checks"] == [25]
    # a map link is a source only for a built plant seen in satellite imagery (Baird 2026-12-23): this point came from an
    # address, so the document stands alone and the agent's own pin link is dropped
    assert r["refs"]["Location Data Source"] == [DOC]
    assert all("google.com/maps" not in v.get("url", "") for v in r["verifications"])
    assert r["tier"] == "high"
    assert "Latitude" not in {f for u in a.lanes["updates"] for f in u.get("fields", {})
                              if u is not r}
    index = json.loads((tmp_path / "briefs" / "_index.json").read_text())
    assert gate_location(a.lanes, index, tmp_path) == []
    assert validate(a.lanes) == []


def test_nearby_point_on_approximate_plant_is_not_staged(tmp_path):
    csv_path = setup(tmp_path, cur=("38.501", "-97.501", "approximate"))
    loc = {"method": "address", "moved_m": 140, "needs_review": False}
    (tmp_path / "shards" / "L1.json").write_text(
        json.dumps(shard(loc, point=("38.50000", "-97.50000", "approximate"))), encoding="utf-8")
    a = run(tmp_path, csv_path)
    assert not [r for r in a.lanes["updates"] if "Latitude" in r.get("fields", {})]


def test_blank_point_is_a_fill(tmp_path):
    csv_path = setup(tmp_path, cur=("", "", ""))
    loc = {"method": "dataset", "moved_m": None, "needs_review": False}
    (tmp_path / "shards" / "L1.json").write_text(
        json.dumps(shard(loc, point=("38.50000", "-97.50000", "approximate"))), encoding="utf-8")
    a = run(tmp_path, csv_path)
    r = [r for r in a.lanes["updates"] if "Latitude" in r.get("fields", {})][0]
    assert r["verdict"] == "fill" and r["location_moved_m"] is None


def test_untasked_move_becomes_a_question(tmp_path):
    csv_path = setup(tmp_path, tasked=False)
    (tmp_path / "shards" / "L1.json").write_text(json.dumps(shard()), encoding="utf-8")
    a = run(tmp_path, csv_path)
    assert not [r for r in a.lanes["updates"] if "Latitude" in r.get("fields", {})]
    qa = [q for q in a.lanes["qa"] if q.get("concern_type") == "location"]
    assert len(qa) == 1 and qa[0]["proposed_value"]["Latitude"] == "38.50000"


def test_review_shard_replaces_the_location(tmp_path):
    csv_path = setup(tmp_path)
    first = shard({"method": "address", "moved_m": 14000, "needs_review": True,
                   "review_note": "The geocoder gave two candidates 3 km apart."})
    (tmp_path / "shards" / "L1.json").write_text(json.dumps(first), encoding="utf-8")
    second = shard({"method": "imagery", "moved_m": 600, "needs_review": False},
                   point=("38.40500", "-97.60000", "exact"),
                   notes="The plant footprint with two stacks is visible in satellite "
                         "imagery 600 m north of GEM's point.")
    second["units"][0]["findings"] = {}
    (tmp_path / "shards" / "L1.review.json").write_text(json.dumps(second), encoding="utf-8")
    a = run(tmp_path, csv_path)
    r = [r for r in a.lanes["updates"] if "Latitude" in r.get("fields", {})][0]
    assert r["fields"]["Latitude"] == "38.40500"
    assert r["location_method"] == "imagery" and r["location_needs_review"] is False
    assert a.shards["L1"]["meta"]["location_review"] == "L1.review.json"


def test_exact_point_that_stays_stages_its_missing_source(tmp_path):
    """A missing Location data source is never optional (Baird 2026-10-21): an
    exact point that does not move still gets a record that adds the links."""
    csv_path = setup(tmp_path, cur=("38.5", "-97.5", "exact"))
    loc = {"method": "imagery", "moved_m": 0, "needs_review": False}
    (tmp_path / "shards" / "L1.json").write_text(json.dumps(shard(loc)), encoding="utf-8")
    a = run(tmp_path, csv_path)
    r = [r for r in a.lanes["updates"] if r["record_id"] == "L1:plant:location-source"]
    assert len(r) == 1 and r[0]["verdict"] == "match"
    assert PIN in r[0]["refs"]["Location Data Source"] and DOC in r[0]["refs"]["Location Data Source"]
    assert validate(a.lanes) == []


def test_place_change_rides_on_the_one_location_card(tmp_path):
    """City, county and district edits go on the location record with the point
    (Baird 2026-10-21), even when the point itself stays."""
    csv_path = setup(tmp_path, cur=("38.5", "-97.5", "exact"))
    s = shard({"method": "imagery", "moved_m": 0, "needs_review": False})
    s["plant_findings"]["City"] = finding("Salina City")
    (tmp_path / "shards" / "L1.json").write_text(json.dumps(s), encoding="utf-8")
    a = run(tmp_path, csv_path)
    recs = [r for r in a.lanes["updates"] if "City" in r["fields"]]
    assert len(recs) == 1 and recs[0]["record_id"] == "L1:plant:location"
    assert recs[0]["fields"]["City"] == "Salina City" and recs[0]["current"]["City"] == "Salina"
    assert "Latitude" in recs[0]["fields"]
    assert not [r for r in a.lanes["updates"] if r["record_id"].endswith("city")]
    assert validate(a.lanes) == []


def test_map_link_is_a_source_only_for_a_built_plant_seen_in_imagery():
    from geo import pin_is_source
    seen = "A satellite picture at this point shows the boiler house, stacks and switchyard."
    assert pin_is_source(["operating"], seen)
    assert pin_is_source(["construction"], "", "imagery")
    assert not pin_is_source(["announced", "pre-construction"], seen)
    assert not pin_is_source(["operating"], "The point is the geocoded address. Not yet checked in satellite imagery.")
    assert not pin_is_source(["operating"], "A satellite picture shows open farmland with no plant.")


def test_only_map_link_is_replaced_by_the_documents_that_name_the_plant():
    """Baird 2026-12-23: the web form needs a Location Data Source, so a proposal whose only location link was a map
    link gets the record's own documents instead, the ones whose check found the plant's name first."""
    import repair_staged
    rec = {"record_id": "new:x", "fields": {"Latitude": "38.5", "Longitude": "-97.5", "Location accuracy": "approximate"},
           "refs": {"Location Data Source": [PIN]},
           "verifications": [{"url": PIN, "ok": True}],
           "units": [{"fields": {"Status": "announced"},
                      "refs": {"Owner Data Source": ["https://a.org/owner"], "Status Data Source": ["https://a.org/notice.pdf"],
                               "Capacity Data Source": ["https://b.org/news"]},
                      "verifications": [{"url": "https://b.org/news", "ok": True, "name_found": True}]}]}
    assert repair_staged.strip_unseen_pins(rec, "new:x")
    assert rec["refs"]["Location Data Source"] == ["https://b.org/news", "https://a.org/notice.pdf"]
    assert rec["verifications"] == []
    bare = {"record_id": "new:y", "refs": {"Location Data Source": [PIN]}, "units": [{"fields": {"Status": "announced"}}]}
    assert not repair_staged.strip_unseen_pins(bare, "new:y") and repair_staged.PIN_ONLY[-1] == "new:y"
