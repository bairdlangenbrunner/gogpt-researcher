# Maine update plan

Scope `us-me`. Stage A written 2026-12-10 (sources, harvesters, notes). The run itself is Stage B. This is the Wave 4 small-state set for Amalia Llano's review page (Oregon, Hawaii, Washington, Montana, Maine, Rhode Island, New Hampshire), each its own scope.

## Decisions

None yet.

## What the export shows

The scoped export holds 6 plants and 11 units. Operating: Bucksport Generation (187 MW combined cycle, Bucksport), Maine Independence (550 MW combined cycle, Veazie), Rumford (275 MW combined cycle), Westbrook Energy Center (564 MW combined cycle) and four heavy fuel oil units at William F Wyman in Yarmouth (50, 50, 113.6 and 632.4 MW). Retired: the three 55 MW Androscoggin energy center turbines in Jay. Amalia's baseline file `batches/us-me/baseline_rows.json` holds no unit rows, so nothing was edited this cycle yet. The researchers on the rows are Jenny Martos and Sarah Clark.

## State context

See `note.md`. Maine is one grid (ISO New England), one air regulator (DEP) and no siting certificate for generation. The live questions are the Jay data center, the three Androscoggin turbines, Wyman's future and any gas request that data centers or the Northern Maine transmission upgrade pull in.

## Access, probed 2026-12-10

- DEP air license lists: both What's New tables load with a plain request and page with `&pg=N` (Title V 9 pages, minor source 15 pages). License PDFs download directly. This is the permit record.
- DEP comment page, Major Projects page and `/dep/ftp/projects/` folder listing load with a plain request. The jay-data folder holds a plan set and balance sheet dated 2026-11-06 and 2026-11-18. The air licensing front pages (`/dep/air/licensing/*.html`) are forms and several old addresses answer 404.
- Commission CQM site (mpuc-cms.maine.gov): the case page opens by `CaseMaster.aspx?CaseNumber=`, the case list opens by `AdvanceSearch.aspx?MC=1&FRM=0&SDF=` and pages by a postback. The bot-check script on the page does not block a cookie session. Document downloads do not work (see Human walls).
- ECHO Maine: 11 power facility rows.
- ISO New England public queue workbook downloads with no sign-in. 16 Maine rows, no gas or oil.
- Town sites: Westbrook, Veazie, Wiscasset and Lewiston answer `/AgendaCenter` with category lists. Jay and Rumford (WordPress) and Bucksport and Yarmouth (Revize) post files on board pages. cmpco.com failed a plain request and loaded through the Chrome step.
- Fetch ladder: Orrington town addresses (orringtonmaine.org, orringtonmaine.gov, townoforrington.org) did not connect by any route.

## Human walls

- Commission filing documents open through a popup that returned an empty page to curl, a session and the Chrome load. A person (or the supervised Chrome step) clicks the document title on the filing page to save a PDF.
- Orrington and Baileyville town records, Portland and South Portland agendas, Auburn and the Land Use Planning Commission project lists are not scripted.
- The Secretary of State corporate search has a CAPTCHA.

## Leads to settle

- JGT2 Redevelopment, LLC, data center, Jay (DEP license A-1177-71-A-N, amended site location and air license applications filed November 2026; two 3.25 MW diesel standby generators; the mill's three gas turbines and an 82 MW power contract were mentioned in press). Decide whether the three retired Androscoggin turbines are running again and whether the generators are an add.
- Wyman station (NextEra) retirement or fuel plans. Check the DEP Title V license A-718 history.
- ISO-NE C2026-L-004: 150 MW solar at the Androscoggin Energy Center substation. Solar is out of scope; recorded only as a site lead.
- Twin Energy, LLC (Rumford and Roxbury) is a DEP major project. Open its folder to see what it is.
- Commission case 2026-00142 (data center inquiry) and the utility comments in it.

## Stage status

Stage A done 2026-12-10: coverage, queues, plans, harvesters and offline tests built; the full harvest has not been run.
