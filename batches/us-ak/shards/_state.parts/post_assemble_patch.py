"""Rerun after every assemble_state.py for us-ak (merge step, 2026-12-09).
The assembler reads 'Hank Nikkels  power plant 1' and 'Hank Nikkels power plant 1'
as the same name (it ignores spacing), so it stages the validation fix as a
no-change re-check. This turns it back into the edit and tags it check 7."""
import json, pathlib
p = pathlib.Path(__file__).resolve().parents[2] / "staging" / "staged_updates.json"
d = json.loads(p.read_text(encoding="utf-8"))
for r in d["records"]:
    if r.get("record_id") == "L100001047663:plant:plant-name":
        r["fields"] = {"Plant name": "Hank Nikkels power plant 1"}
        r["verdict"] = "change"
        r.pop("reverified", None)
        r["checks"] = [7]
        r["action"] = ("Set Plant name to Hank Nikkels power plant 1, with one space between Nikkels and power. "
                       "It now has two spaces, which the web form reports as a validation error. "
                       "A name has no Data Source box, so there is no link to add.")
        r["researcher_notes"] = ("This fixes the validation report item on the plant name.\n\n"
                                 "Name:\n- GEM's name has two spaces between Nikkels and power. The web form reports "
                                 "'Project name should not contain double spaces'.\n- The federal monthly generator table "
                                 "for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, "
                                 "sheet Operating, plant 75, names the plant Hank Nikkels Plant 1.")
        print("patched", r["record_id"])
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
