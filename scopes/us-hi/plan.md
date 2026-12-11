# Hawaii update plan

Scope tag `us-hi`. Stage A written 2026-12-10 from the export as pulled that day: 23 unit rows at 9 plants. Hawaii is one of the seven small states of Wave 4 (`notes/amalia_states_run_plan_2026-12-09.md`) and runs as its own scope with its own gate and packet in `update` mode, every plant, in `worklist.py` order.

## Decisions

None yet. Defaults the run takes unless Baird says otherwise are listed under the leads below.

## What the export shows

- 23 unit rows at 9 plants: 20 operating (about 2,140 MW), 2 retired (Waiau W3 and W4) and 1 announced (Oʻahu power station, 500 MW, JERA Energy America LLC).
- Plants and islands: Kahe, Waiau and Campbell Industrial Park (Hawaiian Electric, Oahu), Kalaeloa Cogen (Kalaeloa Partners, Oahu), Maalaea (Maui Electric, Maui), Keahole (Hawaii Electric Light) and Hamakua Energy (Harbert, Hawaii Island), Port Allen (KIUC, Kauai).
- Amalia Llano's edits this cycle (`batches/us-hi/baseline_rows.json`): Oʻahu power station unit 1 (announced), and Waiau W3 and W4 (retired), all dated 2026-10-07. They change only when a verified document disagrees, and the card says so.

## State context

See `scopes/us-hi/note.md`. Separate island grids, no queue file, the Public Utilities Commission approves each project, the Clean Air Branch permits air emissions and the counties and the Land Use Commission decide land use.

## Access, probed 2026-12-10

Every probe ran through `scripts/fetch.py`, curl or the harvesters; every attempt is in `scopes/us-hi/access_attempts.jsonl`.

- **Clean Air Branch public notices.** Plain fetch works. The page lists open drafts with Administrative Record PDFs that download without a login.
- **Older Administrative Records.** The Wayback CDX list of `health.hawaii.gov/cab/files/` names every one; the PDFs download from the live site.
- **Environmental Notice.** Plain fetch of `files.hawaii.gov/dbedt/erp/The_Environmental_Notice/<date>-TEN.pdf` works for the 8th and 23rd of each month.
- **ePermit (eha-cloud.doh.hawaii.gov).** 503 from curl, the fetch ladder and a host variant. Wayback holds the sign-in page only. See human walls.
- **PUC CDMS.** The old `dms.puc.hawaii.gov` does not answer. CDMS (Salesforce) needs a real Chrome render, which the fetch ladder does. The Documents tab opens with `?tabset-<id>=3`. See human walls.
- **Hawaiian Electric and KIUC.** Plain fetch works. HECO posts RFP exhibits and the status board as PDFs.
- **County sites.** `mauicounty.gov`, `hawaiicounty.gov` and `kauai.gov` answer 403 to plain curl and open with the browser fingerprint rung. Maui's Legistar API answers Access Denied; its calendar page loads.
- **EPA ECHO.** Works with no key.

## Human walls

- **ePermit.** A person opens it when it is up and searches by facility name.
- **CDMS documents.** Only the first rows of the Documents tab load and the PDFs open from a row menu. A person saves the newest filings for dockets 2025-0211, 2024-0258, 2017-0352 and 2018-0165, or uses Download Filing Documents as CSV.
- **Honolulu City Council and Planning Commission records.** A form and a page the scripts do not read. A person searches them by name.
- **Interconnection queue.** None exists. A person asks Hawaiian Electric, Maui Electric and KIUC.

## Leads the research must settle

- **Oʻahu power station (JERA).** GEM has it announced at 500 MW. Settle site (Kalaeloa or Kapolei), technology (hybrid combined cycle and simple cycle, LNG), owner (JERA Americas, with a planned regulated wholesale generation company), the 2026-07-17 notice of intent, the commission's 2026-08-06 finding and the state energy office's announcement.
- **Waiau Repower Project.** Docket 2025-0211, approved 2026-03-23: six simple-cycle combustion turbines, 253 MW, fuel flexible. It is a replacement for W3 to W8. Settle whether it needs new GEM units and how W5 to W8 statuses read; W3 and W4 are Amalia's retired rows.
- **Stage 3 and IGP RFP awards.** The commission earlier approved two companies for 307 MW of firm capacity on Oahu; the 2026 IGP RFP seeks about 111 MW of firm generation. Read the status board and award documents for fuel-burning projects.
- **Kahe.** Retirement dates for Kahe units in Hawaiian Electric's filings.
- **Port Allen (KIUC) and Kapaia.** Kapaia (27.5 MW fossil) is not a GEM plant in this export; check threshold and fuel.
- **Data centers.** None known. Search the Clean Air Branch records for engine fleets at 50 MW summed (a Kapolei or Mililani site) and The Environmental Notice for data center assessments.
- **Par Hawaii refinery and Aloha Petroleum, Navy and Department of Defense generation on Oahu.** Check for cogeneration at the 50 MW threshold.

## The run

Models: harvesters and the per-plant sweep on Sonnet; the scope-wide agent, resource plan reading and location review on Opus; gates and merge in the main loop.

- Stage B: fresh pull and scope filter, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `check_existing_links.py`, `data_center_fleets.py --state Hawaii`, `pull_queues.py --state HI` (prints no market), `irp_plans.py`, `dedup_check.py`, `location_candidates.py`, `build_state_brief.py` with every option, `build_sweep_args.py`. Wave 4 shares one sweep across the seven small states.
- Stage C and later: as in `scopes/us-az/plan.md`.

## What done looks like

- Every one of the 9 plants has a record or a plain answer, every lead above has a record or a coverage answer, every validation item is cleared by an edit, and every resource plan is answered.
- The permit record, permit notice and local records entries in `coverage.json` each have an answer, and every data center site at the threshold has a `data_centers` answer.
- All gates pass and `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN.

## Stage status

- Stage A (2026-12-10): tools, tests, coverage, queues and resource plan list written. Access proof recorded in `batches/us-hi/access_proof.md`. Nothing staged.
