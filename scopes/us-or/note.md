# United States, Oregon

Scope tag `us-or`. The scoped export holds 10 gas plants in Oregon (14 unit rows). Every unit is operating except the cancelled Perennial Wind Chaser Station. Amalia Llano has worked Oregon since 2026-09-14, but the baseline file `batches/us-or/baseline_rows.json` has no unit rows, so treat every value as the database's and re-pull before staging. The unfiltered export holds no Oregon coal plant that could convert (Boardman coal closed in 2020 and its site holds the Carty gas plant), so there is no coal-to-gas lead.

## State context

- **Plants.** Portland General Electric (PGE) owns six of the plants: Beaver, Port Westward and Port Westward Unit 2 in Columbia County near Clatskanie, and Carty and Coyote Springs at Boardman in Morrow County. Avista owns Coyote Springs 2 at Boardman. The Hermiston generating plant in Umatilla County is split between PacifiCorp (50 percent) and Hermiston Generating Company. The Hermiston power project (Hermiston Power Partnership) is the neighboring plant. Avangrid owns the Klamath cogeneration plant in Klamath County. The cancelled Wind Chaser project was planned in Umatilla County.
- **Grid.** No regional market. PGE, PacifiCorp, Idaho Power (eastern Oregon) and the Bonneville Power Administration each run their own interconnection queue. The Berkeley Lab file through 2025 holds all four (PGE 112 Oregon rows, PacifiCorp 695, Idaho Power 135, Bonneville 547). Their own pages are on OATI OASIS and need a browser.
- **Regulators.** The Public Utility Commission of Oregon regulates PGE, PacifiCorp and Idaho Power. Each files a resource plan in an LC docket. A competitive bidding waiver or a request for proposals is a UM docket. The Energy Facility Siting Council, staffed by the Oregon Department of Energy, issues a site certificate for any gas plant of 25 MW or more and for each amendment.
- **Air permits.** The Department of Environmental Quality (DEQ) issues Air Contaminant Discharge Permits (numbers like 25-0059-ST-01) and Title V permits (30-0113-TV-01) from its Your DEQ Online portal. The Lane Regional Air Protection Agency covers Lane County only. DEQ's data center permits are Standard permits with a streamlined engine path, never Title V. Documents before November 2024 are on DEQ's older air permit page.
- **Large loads.** DEQ's July 2026 presentation counts 39 data center campuses with 2,482 large backup generators and 6,328 MW. They sit at Hillsboro (16 campuses), The Dalles (3), Boardman, Hermiston and Umatilla (16) and Bend and Prineville (4). Many engine fleets summed pass the 50 MW threshold and are adds.

## Recent events 2024 to 2026

- PGE filed its 2026 integrated resource plan and clean energy plan on 2026-09-03 (LC 88). PGE's 2025 all-source request for proposals and its waiver case (UM 2274) name Carty.
- The Energy Facility Siting Council is reviewing Carty amendment 4, which adds solar and a battery to the 450 MW combined cycle plant. The Klamath Cogeneration project amendment 6 (525 or 535 MW) has a proposed order in August 2026 and a draft final order due in November 2026.
- DEQ issued Standard permits for the Amazon Web Services campuses at Boardman in 2025 (25-0007, 25-0059, 25-0067 and 25-0072 among them). The 25-0059 permit lists engines of about 2,500 kW each.
- DEQ fined an unpermitted data center generator operator on Evergreen Parkway in Hillsboro.

## Watch items to raise with the reviewer

- Port Westward and Port Westward Unit 2 are separate plants in the export but share one DEQ source number. Check the permits for the unit split.
- Coyote Springs is PGE's plant and Coyote Springs 2 is Avista's. DEQ files both under the owner and the city, so the harvester lists the record under each Boardman plant and marks the match as loose.
- The cancelled Perennial Wind Chaser Station is the only in-development row. No new Oregon gas peaker was found on 2026-12-10, so any lead must come from the queue rows, the resource plans or a data center fleet.

## Still open

- Washington County and the Hillsboro council have agendas only in Legistar, which answers Access Denied. The sweep searches them by hand for the Hillsboro data center leads.
- Morrow, Columbia, Deschutes and Port of Morrow records have no archive a script reaches.
- The four utility queue pages need a person in a browser.
- The DEQ portal token lasts about a day, so the permit document addresses in `facilities.json` expire. The harvester also saves each permit PDF under `scopes/us-or/work/permits/docs/`.
