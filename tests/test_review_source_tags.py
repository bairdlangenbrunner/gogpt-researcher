"""The dataset fields behind the review page's source tags (Dan O'Beirne 2026-12-18): each value's own links
(refs_for, field_ref_cols) and every link the database holds now for a plant (db_refs_of)."""
from review_app.review_data import db_refs_of, refs_for_fields

LIC = "https://leap.epa.ie/docs/licence.pdf"
CASE = "https://www.pleanala.ie/en-ie/case/316789"


def test_each_value_gets_the_links_of_its_own_data_source_column():
    by, cols = refs_for_fields(
        {"Capacity (MW)": "460", "Status": "construction", "Milestone: construction": "May 2026"},
        {"Capacity Data Source": [LIC], "Status Data Source": f"{CASE}, {LIC}", "Milestone: construction Data Source": [CASE]})
    assert by == {"Capacity (MW)": [LIC], "Status": [CASE, LIC], "Milestone: construction": [CASE]}
    assert cols["Capacity (MW)"] == "Capacity Data Source" and cols["Milestone: construction"] == "Milestone: construction Data Source"


def test_status_detail_gives_only_the_links_its_new_text_adds():
    by, cols = refs_for_fields({"Status Detail": f"2026: permit granted.\n\n{CASE}\n\n2023: applied. {LIC}"}, {},
                               {"Status Detail": f"2023: applied. {LIC}"})
    assert by == {"Status Detail": [CASE]} and cols == {"Status Detail": "Status Detail"}


def test_db_refs_lists_every_link_a_plant_holds_by_column_and_unit():
    rows = {"G1": {"GEM location ID": "L1", "Capacity Data Source": f"{LIC}, {CASE}", "Status Detail": f"2023: applied. {CASE}", "Notes": ""},
            "G2": {"GEM location ID": "L1", "Capacity Data Source": LIC, "Status Detail": "", "Notes": "see https://example.org/x"},
            "G9": {"GEM location ID": "", "Capacity Data Source": LIC}}
    out = db_refs_of(rows)
    assert set(out) == {"L1"}
    assert out["L1"][LIC] == {"Capacity Data Source": ["G1", "G2"]}
    assert out["L1"][CASE] == {"Capacity Data Source": ["G1"], "Status Detail": ["G1"]}
    assert out["L1"]["https://example.org/x"] == {"Notes": ["G2"]}
