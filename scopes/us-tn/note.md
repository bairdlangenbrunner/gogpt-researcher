# United States - Tennessee

Scope tag `us-tn`. The scoped export pulled on 2026-12-09 holds 95 unit rows at 17 plants: 58 operating, 8 retired, 19 under construction, 4 pre-construction, 5 announced and 1 shelved. This note holds what is true of every Tennessee run. The unfiltered export adds the Tennessee Valley Authority (TVA) coal units at Allen, Bull Run, Cumberland, Gallatin, John Sevier, Johnsonville, Kingston and Watts Bar, which matter because the new gas plants replace or sit beside them.

## State context

- **TVA is the story.** TVA is a federal corporation. Nearly every gas plant in Tennessee is TVA's, and TVA is not regulated by the state. There is no Tennessee commission docket for a TVA plant. The public record is TVA's own website: the environmental review pages (a notice of intent, scoping report, draft and final statement, record of decision for each new gas project), the Board of Directors meeting pages (agenda, slides, minutes, board action), and the integrated resource plan page. The Final 2026 Integrated Resource Plan was approved by the Board on 2026-08-20.
- **Reading TVA.** The readers are in `scopes/us-tn/tva_lib.py` and `harvest_psc.py`. The Alabama, Mississippi and Kentucky scopes import the same module, so a TVA fact found in one state is not found twice.
- **Retirement reversals.** In February 2026 TVA published supplemental environmental statements for Kingston and Cumberland that keep every coal unit running next to the new gas plants. A coal retirement year in the export may be out of date.
- **Air permits.** The Tennessee Department of Environment and Conservation (TDEC) issues them, except in four counties. Shelby County (Memphis), Knox County, Hamilton County (Chattanooga) and Davidson County (Nashville) run their own programs and issue their own permits. The TDEC record is the Air Pollution Control Permits and Inspections Data Viewer, with every permit, application, calculation and comment letter. A firewall rate limits it, and a captcha answer means wait and rerun. The four local programs post only current notices and no archive.
- **Shelby County is the data center county.** xAI's Colossus 1 turbines (permit of 2025-07-02 for 15 Solar SMT-130 turbines, about 247 MW) and the TVA Allen aeroderivative turbines are permitted by the Shelby County Health Department. Neither permit file is online. Colossus 2 at 5420 Tulane Road is powered from a plant in Southaven, Mississippi, which belongs in the Mississippi scope.
- **The 2026 self-generation law.** A 2026 Tennessee law lets a data center generate its own power with limited state review. A site may have no TDEC permit at all, so local planning records matter.
- **Queue.** TVA runs its own generator interconnection queue, behind a sign-in on OATI OASIS. The Berkeley Lab Queued Up file carries TVA rows through 2025, and `pull_queues.py --state TN` reads them. Newer requests need a person with a login.
- **Resource plans.** TVA is the only planner for the 17 plants. Memphis Light, Gas and Water published its own plan in 2020. The 150 local power companies buy power from TVA and publish no generation plan.
- **Placeholders.** Four announced rows (TVA 2026 IRP power station 1 to 4, 1,430, 1,430, 884 and 2,145 MW) stand for the plan's new gas. Resolve each to a real TVA project when the board slides and environmental reviews name one.

## Recent events 2024 to 2026

- TVA's Cheatham County Generation Site (900 MW of simple cycle turbines) and the Allen aeroderivative project (six turbines, about 200 MW) both have a final environmental decision.
- Kingston Fossil Plant has a TDEC construction permit (981915) for the new gas sources, issued 2024-11-15 and appealed. A federal court ruling in September 2026 was reported to vacate TVA's statement and decision for the Kingston gas plant. This is unverified until a court document is read.
- TVA is planning four more turbines at Lagoon Creek, and combustion turbine reviews exist for Johnsonville, Paradise (Kentucky), Colbert (Alabama) and New Caledonia (Mississippi).
- The August 2026 budget funds about 4,120 MW of new TVA generation. The May 2026 Board affirmed 3,770 MW under construction.
- TVA approved selling up to 300 MW to xAI in February 2026.

## Watch items to raise with the reviewer

- Project River (Bradley County, 1,000 MW onsite generation within a 1,860 MW load) is not confirmed by any permit, local record or queue entry found so far.
- The Lagoon Creek rows carry the Q4 2026 note under an older researcher and an old Last Updated date.
- Johnsonville has two plant records (the fossil plant and Combustion Turbine Plant 2) that one TVA review can name together.

## Still open

- The Shelby County Health Department permit files for Allen and every xAI site need a public records request.
- The current TVA generator interconnection queue needs a TVA OASIS login.
- The county sites of Stewart, Haywood and Warren did not connect to a script on 2026-12-10.
