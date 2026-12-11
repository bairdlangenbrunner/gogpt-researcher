"""Offline tests for scopes/us-ks/harvest_permits.py and scopes/us-ks/ks_keims.py: the KEIMS Data Explorer rows and
profiles, air-site and document picking, plant matching, the notice page parser, the logged downloads and the
facilities.json contract that data_center_fleets.py reads. No network. Fixtures in tests/fixtures/harvest_ks/ are saved
copies of the live answers of 2026-12-10, trimmed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ks", "harvest_permits")
import ks_keims as kk  # noqa: E402  (the scope folder is on sys.path after the load above)
import data_center_fleets as dcf  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "harvest_ks"


def jl(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


class FakeKeims:
    """Answers the profile calls from the saved Chisholm Trail air site."""
    calls = 0

    def __init__(self):
        self.map = {"1-profile/0-site-details": "details", "1-profile/1-sic-and-naics": "codes",
                    "2-environmental-interests/1-permits": "permits", "2-environmental-interests/2-submissions": "submissions",
                    "1-profile/2-active-public-notices": "notices", "4-documents/1-documents": "documents"}

    def profile(self, path, site_id):
        return jl(f"keims_profile_{self.map[path]}.json")["queryResults"]


def site():
    f = {"site_id": "-652614854971865185", "site_name": "Evergy, Inc. - Chisholm Trail Energy Center (Air)",
         "address": "North Milan Road and West 50th Avenue North", "city": "Conway Springs", "lat": 37.333425, "lon": -97.671517,
         "sources": ["SIC 4911"]}
    return kk.read_site(FakeKeims(), f)


def plant(pid, name, city="", words=None):
    return {"id": pid, "name": name, "city": city, "name_words": words if words is not None else h.words(name), "statuses": ["construction"]}


def test_explorer_rows_single_site_and_cluster():
    d = jl("keims_explorer_search.json")
    rows = {}
    for x in d["insertUpdateList"]:
        rows.update(kk.cluster_rows(x))
    assert "-652614854971865185" in rows and rows["-652614854971865185"]["site_name"].startswith("Evergy, Inc. - Chisholm")
    assert rows["5952790801676444772"]["lat"] == 37.3305779 and rows["5952790801676444772"]["lon"] == -97.6732116
    cluster = {"clusterCount": 2, "clusterSites": json.dumps([{"siteId": "1", "siteName": "A"}, {"siteId": "2", "siteName": "B"}])}
    assert set(kk.cluster_rows(cluster)) == {"1", "2"}
    assert kk.cluster_rows({"clusterCount": 40, "clusterSites": None}) == {}      # too big to list: the caller splits the box
    assert kk.parse_wkt("POINT(-97.5 38.25)") == (38.25, -97.5) and kk.parse_wkt("") == (None, None)


def test_search_body_carries_referer_and_filters(monkeypatch):
    sent = {}

    class S:
        headers = {}

        def request(self, method, url, **kw):
            sent.update(kw, method=method, url=url)
            raise AssertionError("stop")

    kx = kk.Keims(session=S())
    assert kx.s.headers["Referer"] == "https://keims.kdhe.ks.gov/nsuite/nsite/default/map/results"
    monkeypatch.setattr(kk.time, "sleep", lambda s: None)
    monkeypatch.setattr(kk, "report_failure", lambda *a, **k: None)
    try:
        kx.search("Evergy", [kk.AIR, {"attributeName": "SIC Codes", "attributeValue": "4911"}])
    except AssertionError:
        pass
    body = sent["json"]["insertUpdateList"][0]
    assert body["searchTerm"] == "Evergy" and body["filterValuesJson"][0] == {"attributeName": "Permit Program", "attributeValue": "Air"}
    assert (body["latitudeMin"], body["longitudeMax"]) == ("36.9", "-94.5")


def test_read_site_profile_and_air_test():
    f = site()
    assert f["county"] == "Sumner" and "Fossil Fuel Electric Power Generation" in f["codes"][0]
    air = [p for p in f["permits"] if p["category"] == "Air Construction"]
    assert air and air[0]["number"] == "CSD00088" and air[0]["effective"] == "2025-11-25"
    assert f["site_notices"][0]["end"] == "2026-12-21" and len(f["docs"]) == 7
    assert kk.is_air(f) and not kk.is_air({"permits": [{"category": "BOW General Stormwater Permit Coverage"}], "applications": [], "docs": []})


def test_pick_docs_puts_permits_first_and_zips_last():
    f = site()
    picked = kk.pick_docs(f["docs"], 99, "2022-01-01")
    names = [d["name"] for d in picked]
    assert names[0].startswith("1910129 CSD00088 v1.0 PSD Construction Permit") or "PN - EPA.pdf" in names[:3]
    assert names[-1] == "Electronic Files.zip"
    assert len(kk.pick_docs(f["docs"], 2)) == 2 and kk.pick_docs(f["docs"], 99, "2026-01-01")[0]["date"] >= "2026-01-01"


def test_slim_has_the_facilities_json_keys():
    s = kk.slim(site())
    assert s["name"] == "Evergy, Inc. - Chisholm Trail Energy Center" and s["ai"] == "-652614854971865185"
    assert all(a["form"].upper().startswith(("BOA", "AIR")) for a in s["applications"])
    assert s["docs"][0]["url"].startswith("https://keims.kdhe.ks.gov/nsuite/ncore/download")


def test_match_site_known_pattern_and_name_words():
    f = site()
    assert h.match_site(plant("L100001043000", "Chisholm Trail Energy Center"), f) == "checked by hand"
    assert not h.match_site(plant("L100001023601", "McNew Generating Station"), f)
    unknown = plant("LX", "Conway Springs Power Station", "Conway Springs", words=h.words("Conway Springs Power Station"))
    assert "same city" in h.match_site(unknown, {**f, "site_name": "Evergy Peaking Plant"})
    assert h.site_power_like({"site_name": "Edgerton Data Center (Air)", "codes": [], "sources": ["name search 'data center'"]})
    assert not h.site_power_like({"site_name": "Bettis Asphalt", "codes": [], "sources": []})


def test_notice_page_parser_reads_the_table():
    recs = h.parse_notice_page((FIX / "kdhe_public_notices.html").read_text(encoding="utf-8"))
    assert recs and recs[0]["facility"].startswith("Harcros Chemicals") and recs[0]["tracking"].startswith("CSP0034")
    assert recs[0]["docs"][0]["url"].startswith("https://www.kdhe.ks.gov/DocumentCenter/View/")
    merged = h.merge([], recs + recs)
    assert len(merged) == len(recs)


def test_keims_notice_rows_load():
    rows = jl("keims_publicnotices.json")["queryResults"]
    names = [x["siteName"] for x in rows]
    assert "Edgerton Data Center (Air)" in names and "Sunflower Electric - Clifton (Air)" in names


def test_download_docs_logs_the_pdf_and_its_text(tmp_path, monkeypatch):
    logged = []
    monkeypatch.setattr(kk, "log_download", lambda path, url, route="": logged.append((Path(path).name, route)))
    monkeypatch.setattr(kk, "pdf_text", lambda p: "Permit CSD00088. Two Siemens SGT6-5000F combustion turbines of 237 MW each. Located at latitude 37.333425, -97.671517.\n" * 8)

    class R:
        status_code = 200
        content = b"%PDF-1.6 " + b"x" * 800

    class Sess:
        headers = {}

        def get(self, url, **kw):
            return R()

    kx = kk.Keims(session=Sess())
    f = site()
    kk.download_docs(kx, f, tmp_path, cap=2)
    saved = [d for d in f["docs"] if d.get("saved")]
    assert saved and saved[0]["state"] == "saved" and "Siemens" in " ".join(saved[0]["facts"].get("makers", []))
    assert any(n.endswith(".pdf") for n, _ in logged) and any(n.endswith(".txt") and "text of" in r for n, r in logged)
    assert saved[0]["facts"]["coords"][0] == "37.333425, -97.671517"


def test_download_docs_reports_a_non_pdf(tmp_path, monkeypatch):
    gave_up = []
    monkeypatch.setattr(kk, "report_failure", lambda url, status, reason="": gave_up.append((url, status)))

    class R:
        status_code = 200
        content = b"<html>error</html>"

    class Sess:
        headers = {}

        def get(self, url, **kw):
            return R()

    f = site()
    kk.download_docs(kk.Keims(session=Sess()), f, tmp_path, cap=1)
    assert gave_up and any("not saved" in d.get("state", "") for d in f["docs"])


def test_site_block_and_plant_index(tmp_path):
    f = site()
    L = "\n".join(h.site_block(f, "checked by hand"))
    assert "CSD00088" in L and "37.333425" in L and "match: checked by hand" in L
    p = plant("L100001043000", "Chisholm Trail Energy Center")
    h.write_index(tmp_path / "L100001043000.md", p, [], [(f, "checked by hand")])
    t = (tmp_path / "L100001043000.md").read_text(encoding="utf-8")
    assert "KEIMS Data Explorer record" in t and "No KEIMS site or public notice matched" not in t


def test_facilities_json_loads_in_data_center_fleets(tmp_path, monkeypatch):
    f = site()
    dc = {"site_id": "7589425629928591018", "site_name": "Edgerton Data Center (Air)", "address": "31800 W 196th St", "city": "Edgerton",
          "full_address": "31800 W 196th St, Edgerton, KS, 66021", "county": "Johnson", "codes": ["Data Processing (518210)"],
          "permits": [{"number": "CSP03389", "category": "Air Construction", "type": "Class II", "status": "Pending"}],
          "applications": [{"form": "BOA - Construction Permit Application", "kind": "Application", "ref": "HQX-1", "received": "2026-09-01", "about": "",
                            "type": "BOA - Construction Permit Application", "number": "HQX-1"}],
          "docs": [{"name": "Draft permit.pdf", "url": "https://keims.kdhe.ks.gov/nsuite/ncore/downloadpdf/1", "date": "2026-11-19", "category": "Draft"}],
          "sources": ["NAICS 518210"], "site_notices": []}
    h.write_facilities(tmp_path / "batches" / "us-ks" / "harvest", {"L100001043000": [(f, "checked by hand")]}, [f], [dc], "2026-12-10")
    data = json.loads((tmp_path / "batches" / "us-ks" / "harvest" / "facilities.json").read_text())
    assert data["matches"]["L100001043000"][0]["how"] == "checked by hand" and data["unmatched"][0]["name"] == "Edgerton Data Center"
    monkeypatch.setattr(dcf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(dcf, "names_with_data_center_codes", lambda tag: set())
    cands = dcf.facilities_from_harvest({"tag": "us-ks"})
    assert [c["name"] for c in cands] == ["Edgerton Data Center"]
    assert "CSP03389" in cands[0]["permits"] and cands[0]["city"] == "Edgerton" and cands[0]["docs"][0]["date"] == "2026-11-19"
