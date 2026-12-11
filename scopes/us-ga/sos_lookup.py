"""Georgia Secretary of State business search by name, for the LLCs behind a data center or plant lead (scope us-ga).

The search page https://ecorp.sos.ga.gov/BusinessSearch sits behind a Cloudflare check that plain curl fails and a Chrome-fingerprint
client (curl_cffi) passes. The Search button is a form post to the same address with the fields search.SearchType (BusinessName,
ControlNo, AgentName or PrincipalName), search.SearchValue and search.SearchCriteria (StartsWith, Contains or ExactMatch). The answer is a
table of business name, control number, type, principal office address, registered agent and status (a page of 1 to 25 rows).
Found 2026-12-10: a search for "VoltaGrid" returned VoltaGrid LLC, control number 26059860, Houston principal office, active.

    python scopes/us-ga/sos_lookup.py "VoltaGrid" "Morning Hornet" "DCB Atlanta"     # prints one JSON line per name
"""
from __future__ import annotations

import json
import re
import sys

URL = "https://ecorp.sos.ga.gov/BusinessSearch"


def parse_results(page_html):
    """[{name, control_number, type, address, agent, status}] from a results page."""
    body = re.sub(r"<script.*?</script>", "", page_html, flags=re.S)
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) >= 6 and re.fullmatch(r"\d{5,}", cells[1]):
            rows.append(dict(zip(("name", "control_number", "type", "address", "agent", "status"), cells[:6])))
    return rows


def lookup(name, criteria="Contains", session=None):
    from curl_cffi import requests as r
    s = session or r.Session(impersonate="chrome")
    s.get(URL, timeout=60)
    p = s.post(URL, data={"search.SearchType": "BusinessName", "search.SearchValue": name, "search.SearchCriteria": criteria}, timeout=90)
    return parse_results(p.text) if p.status_code == 200 else []


if __name__ == "__main__":
    for n in sys.argv[1:]:
        print(json.dumps({"query": n, "results": lookup(n)}))
