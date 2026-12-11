# Second pass: the first pass on this plant was too thin

The first agent on this plant stopped early and left tasks undone (its file is in `batches/us-tn/shards/_first_pass/`; read it, keep what it verified, and finish the rest). Work every task in the plant brief to the end. Specifically:

- Every unit gets each field the brief asks for, with a verified source, or a `not_found` sentence saying what was searched. "Not researched" or "time-limited" is never acceptable.
- TVA documents: read the TVA environmental review for this plant (the environmental assessment or impact statement and the finding or record of decision), the TVA plant page and the TVA Board items that name it. The harvest under `scopes/us-tn/work/` and `batches/us-tn/harvest/psc_dockets.json` holds saved copies and their addresses. The statewide plans agent reads the full resource plan, so you need only the plan pages that name this plant.
- Permits: the TDEC viewer is behind a firewall. Read the permit through EPA ECHO (facility report and its permit links), the TVA review's air quality section, the Shelby County Health Department for Memphis plants, or news that attaches the permit. Record each route with `python scripts/access_ledger.py --scope us-tn --add ...`.
- Backup Power: a plant page that says nothing is not a source. State "no" only from a document that describes the units' duty (peaking, baseload, combined cycle), and say where.
- Kingston: the federal court ruling reported in September 2026 on TVA's Kingston review. Find the order (CourtListener, the court's site, the parties' posted copies) and say what it does to the gas plant's status.
