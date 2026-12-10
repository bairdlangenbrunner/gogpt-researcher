# Standing instructions for this run (Baird 2026-12-09: be persistent on every source)

In Tennessee, six of seventeen first-pass agents stopped early and wrote "time-limited", "not researched" or "shallow". That is not acceptable. Work every task in your brief to the end before you write the file.

- Every field the brief asks about gets a verified source or a `not_found` sentence that says what you searched. Never write "not researched", "time-limited" or "did not search beyond".
- Read the harvested documents for your plant first: the permit index and texts under `scopes/<tag>/work/`, and `batches/<tag>/harvest/` (commission filings, local records, queues). Cite the source address, never a local path.
- Read the permit itself. If the state viewer is walled, use EPA ECHO (facility report and its permit links), the utility's or the commission's filed copy, the environmental review's air section, or news that attaches the permit.
- Backup Power: state "no" only from a document that describes the units' duty (peaking, baseload, combined cycle, or a grid operator listing as a market resource), and say where. A plant page that says nothing is not a source.
- A blocked or dead link goes through `python scripts/fetch.py "<url>" --head 3000`, then `--render`, then the Wayback lookup, then other forms of the address and other copies, before you call it blocked or dead. Record each route you tried with `python scripts/access_ledger.py --scope <tag> --add --source "<site>" --url "<url>" --route <route> --result <ok|partial|fail> --detail "<one plain sentence>"`.
- The statewide agents read the full resource plans and the queues; you read only the plan pages and queue rows that name your plant.
