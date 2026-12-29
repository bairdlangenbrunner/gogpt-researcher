"""scripts/owner_check.py: which owners GEM has, which are new, which look like a duplicate; and gate owner-check."""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import owner_check as oc  # noqa: E402
import state_gate  # noqa: E402


def test_two_owners_in_one_box():
    assert oc.parse_owners("Acme LLC [60%]; Bolt Corp [40%]") == ["Acme LLC", "Bolt Corp"]
    assert oc.parse_owners("Excursion I, LLC [50%], Excursion II, LLC [50%]") == ["Excursion I, LLC", "Excursion II, LLC"]
    assert oc.parse_owners("") == []


def test_every_settled_answer_has_a_reason():
    for name, c in json.loads((ROOT / "review_app/owner_calls.json").read_text()).items():
        assert c.get("why") and bool(c.get("use")) != bool(c.get("create")), name


def gate(tmp_path, data):
    (tmp_path / "staging").mkdir(exist_ok=True)
    if data is not None:
        (tmp_path / oc.FILE).write_text(json.dumps(data))
    lanes = {"newplants": [{"record_id": "x:new:a", "fields": {"Owner(s)": "Acme LLC [100%]"}}]}
    return state_gate.gate_owner_check(lanes, tmp_path)[0]


def test_gate(tmp_path):
    now = datetime.datetime.now().astimezone()
    names = {"Acme LLC": {"act": "create", "name": "Acme", "type": "LLC", "etype": "legal entity"}}
    assert "never checked" in gate(tmp_path, None)[0][1]
    assert gate(tmp_path, {"checked": now.isoformat(), "names": names}) == []
    assert "not in the entity check" in gate(tmp_path, {"checked": now.isoformat(), "names": {}})[0][1]
    old = (now - datetime.timedelta(hours=30)).isoformat()
    assert "hours old" in gate(tmp_path, {"checked": old, "names": names})[0][1]
