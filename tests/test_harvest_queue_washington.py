"""Offline test for scopes/us-wa/harvest_bpa_queue.py on a small workbook built in the test (BPA's layout: title rows, a header row that starts
'Request Number', then one row per request). No network."""
import datetime
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wa", "harvest_bpa_queue", "wa_harvest_bpa_queue")
HDR = ["Request Number", "Request Date", "Project Name", "Requestor", "Connection Type", "Interconnection Type", "Surplus", "Repower", "Replacement", "State",
       "County", "Comments", "Status", "Original Requested In-Service Date", "Agreed To: (Blank=TBD)", "Max Summer Interconnection Service MW",
       "Max Winter Interconnection Service MW", "Generator Type\n1", "Fuel Source\n1", "Nameplate MW1", "Nameplate MW Total", "Point of Interconnection ", "Cluster"]


def make(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append([None, None, None, "Bonneville Power Administration Interconnection Request Queue"])
    ws.append(["Note: example"])
    ws.append(["Please see the Comments"])
    ws.append(["Generator Interconnection technical study reports are available upon request"])
    ws.append(["Info For Specific Request"])
    ws.append(HDR)
    d = datetime.datetime(2026, 11, 1)

    def row(rid, name, ct, state, county, status, gen, fuel, mw):
        r = {h_: None for h_ in HDR}
        r.update({"Request Number": rid, "Request Date": d, "Project Name": name, "Requestor": "Example LLC", "Connection Type": ct, "State": state, "County": county,
                  "Status": status, "Generator Type\n1": gen, "Fuel Source\n1": fuel, "Nameplate MW Total": mw, "Point of Interconnection ": "Example 230kV"})
        ws.append([r[h_] for h_ in HDR])
    row("G1", "Peaker One", "GI", "WA", "Grant", "STUDY", "Combustion Turbine", "Natural Gas", 200)
    row("G2", "Solar One", "GI", "WA", "Grant", "STUDY", "Photovoltaic", "Solar", 100)
    row("G3", "Oregon Gas", "GI", "OR", "Morrow", "STUDY", "Combustion Turbine", "Natural Gas", 300)
    row("L1", "Campus", "LL", "WA", "Grant", "STUDY", None, "Other", 400)
    row("L2", "Small load", "LL", "WA", "Grant", "STUDY", None, "Other", 20)
    row("L3", "Withdrawn campus", "LL", "WA", "Douglas", "WITHDRAWN", None, "Other", 500)
    wb.save(path)


def test_read_and_classify(tmp_path):
    p = tmp_path / "q.xlsx"
    make(p)
    rows = h.read_rows(p)
    assert len(rows) == 6 and rows[0]["Request Number"] == "G1"
    gens, loads = h.classify(rows, "WA")
    assert [g["queue_id"] for g in gens] == ["G1"] and gens[0]["fuel"] == "Natural Gas" and gens[0]["request_date"] == "2026-11-01"
    assert [x["queue_id"] for x in loads] == ["L1"]
    out = tmp_path / "harvest"
    h.write(out, gens, loads, len(rows), "WA")
    assert "Peaker One" in (out / "bpa_queue.md").read_text() and (out / "bpa_queue.json").exists()
