# United States — Nebraska

Scope tag `us-ne`. The scoped export holds 42 unit rows at 15 plants (checked 2026-12-10): 27 operating, 7 construction, 5 pre-construction, 2 shelved and 1 cancelled. Twelve units are in development, all at four sites: Cass County and Turtle Creek (OPPD), Princeton Road (NPPD) and Terry Bundy (LES). Amalia Llano edited 22 of the units on 2026-10-27 and 2026-10-28; those values are the baseline and change only when a verified document disagrees.

## State context

- **All public power.** Generation belongs to the Omaha Public Power District (OPPD), the Nebraska Public Power District (NPPD), the Lincoln Electric System (LES), the Municipal Energy Agency of Nebraska (MEAN, run by NMPP Energy), Hastings Utilities, Grand Island Utilities and Fremont. There is no public service commission for electric generation. The board packets and minutes of these utilities are the primary evidence for status, capacity and dates.
- **Siting.** The Nebraska Power Review Board approves new generation (applications named `PRB-<number>-G`, for example PRB-4057-G for LES 104 MW and PRB-4061-G for NPPD 694 MW). Its yearly Load and Capability Report lists every utility's units, additions and retirements.
- **Grid.** All of Nebraska is in the Southwest Power Pool (SPP). OPPD, NPPD and LES are the transmission owners in the queue.
- **Air permits.** The Department of Water, Energy and Environment (DWEE, formerly the Department of Environment and Energy) issues air permits. Its documents sit in an OnBase store at ecmp.nebraska.gov/PublicAccess. A facility number is the county's federal code and a five digit number ("067 00036", 067 is Gage County). Lincoln-Lancaster County and Douglas County (Omaha) have local air programs of their own.
- **Private generation.** Nebraska law lets a private fossil plant run only if it does not connect to the grid, so a data center's gas plant is behind the meter.

## Things that trip people up

- The department changed its name in 2026. Old addresses at dee.ne.gov and dwee.nebraska.gov are the same agency. `deq-iis.ne.gov` does not answer; use the OnBase store.
- An OnBase result row never names the plant. Read the permit (it names the permit holder and source location) or match the facility number to EPA ECHO.
- GEM's Beatrice power station unit 2 is cancelled at 717 MW, but the SPP queue shows NPPD requests of 478 and 239 MW (GEN-2023-222 and 223) at the new Beatrice 345 kV substation for 2027. Settle whether this is a revival before touching the status.
- OPPD's Wire article gives the new Cass County units as about 225 MW each; GEM holds 264 MW. Read the Power Review Board application and the OPPD committee update for nameplate.
- Princeton Road is dual fuel (gas and fuel oil) and has combustion turbines plus a reciprocating engine block. GEM has no CT3.
- North Omaha units 4 and 5 appear twice: coal timepoint 1 (operating) and gas conversion timepoint 2 (shelved). Do not merge them.

## Where records live

- **Power Review Board.** `harvest_psc.py` reads the agenda, minutes, minutes archive, orders, FERC filings, the generation applications and the Load and Capability Reports.
- **Air permits.** `harvest_permits.py` reads the OnBase store, the DWEE notice list and EPA ECHO.
- **Utility boards and local bodies.** `harvest_local.py` reads OPPD, NPPD, LES, NMPP Energy, Sarpy County, Papillion, Fremont and Hastings. Grand Island, Omaha, Lincoln, Douglas County and Cass County open only through Chrome or need a person; see the plan.
