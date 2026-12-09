"""Offline tests for scopes/us-ak/harvest_permits.py: the DEC permit search, notice and application parsers on saved answers, the ECHO parser,
plant matching, and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ak", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ak"


def read(n):
    return (FX / n).read_text(errors="ignore")


def test_search_tables_by_permit_type():
    rows = h.parse_search(read("dec_search_chugach.html"))
    assert len(rows) == 11
    beluga = [r for r in rows if r["type"] == "TVP" and r["source"] == "Beluga River Power Plant"][0]
    assert beluga["owner"] == "Chugach Electric Association" and beluga["id"] == "AQ0106TVP05P"
    assert beluga["effective"] == "2026-06-04" and beluga["expires"] == "2031-05-05"
    assert beluga["url"].startswith("https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/")
    assert {a["label"] for a in beluga["attachments"]} >= {"Final Stmt of Basis"} or beluga["attachments"]
    six = h.parse_search(read("dec_search_tvp_six.html"))
    assert len(six) == 6 and six[1]["revisions"][0]["label"] == "Rev. 1"


def test_notices_applications_and_echo():
    notices = h.parse_notices(read("dec_tab2_notices.html"))
    assert any(n["table"] == "OutForPublicNoticesTable" and n["id"] == "AQ1983MSS01A" and n["end"] == "2026-12-21" for n in notices)
    assert any(n["table"].startswith("Expired") for n in notices)  # read_notices drops these
    apps = h.parse_applications(read("dec_tab3_applications.html"))
    assert len(apps) == len({a["id"] for a in apps}) == 111  # the page repeats applications in several tables; each is kept once
    assert apps[0]["id"] == "AQ0231TVP05A" and apps[0]["received"] == "2021-11-17"
    echo = h.parse_echo(json.loads(read("echo_qid.json")))
    assert echo[0]["afids"] == ["AK0000000209000010"] and echo[0]["city"] == "North Pole"


def test_plant_matching_needs_owner_and_source():
    assert h.plant_of("Chugach Electric Association", "Beluga River Power Plant") == "L100000401777"
    assert h.plant_of("Hilcorp Alaska, LLC", "Beluga River Unit") == ""  # the gas field is not the plant
    assert h.plant_of("Golden Valley Electric Association", "North Pole Power Plant") == "L100000409243"
    assert h.plant_of("Aurora Energy LLC", "North Pole Facility") == ""  # another owner at the same town
    assert h.plant_of("Chugach Electric Association", "George Sullivan Plant Two") == "L100000401703"
    assert h.is_power({"owner": "Example Data Center LLC", "source": "Example Data Center", "type": "MSS"})
    assert not h.is_power({"owner": "Trident Seafoods", "source": "Akutan Seafood Processing Facility", "type": "TVP"})


def test_run_writes_files_that_the_downstream_scripts_load(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    permits = h.parse_search(read("dec_search_chugach.html")) + [
        {"type": "MSS", "owner": "Example Data Center LLC", "source": "Example Data Center Campus", "id": "AQ9999MSS01P", "url": "https://dec.alaska.gov/x",
         "revisions": [], "issued": "", "effective": "2026-01-01", "expires": "", "attachments": []}]
    notices = [n for n in h.parse_notices(read("dec_tab2_notices.html")) if not n["table"].startswith("Expired")]
    apps = h.parse_applications(read("dec_tab3_applications.html"))
    echo = h.parse_echo(json.loads(read("echo_qid.json")))
    plants = [{"id": "L100000401777", "name": "Beluga power station", "city": "Beluga", "county": "Kenai Peninsula", "statuses": {"mothballed"}},
              {"id": "L100000401703", "name": "George M Sullivan Generation Plant 2", "city": "Anchorage", "county": "Anchorage", "statuses": {"operating"}}]
    out, hv = tmp_path / "permits", tmp_path / "batches" / "us-ak" / "harvest"
    index = h.run(permits, notices, apps, echo, plants, out, hv, dec=None, docs_per=0, stamp="2026-12-09")
    assert index["plants"]["L100000401777"]["sources"] == [["Chugach Electric Association", "Beluga River Power Plant"]]
    assert "AQ0106TVP05P" in (out / "L100000401777.md").read_text()
    assert "Example Data Center Campus" in (out / "_unmatched.md").read_text()
    assert "International Station Power Plant" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-ak"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
