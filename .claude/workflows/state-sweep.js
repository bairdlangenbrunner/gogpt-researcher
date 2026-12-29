export const meta = {
  name: 'state-sweep',
  description: 'Scope sweep (one US state or one country) for the GOGPT tracker: one research subagent per plant (or plant group) reads its brief, researches the plant in blind or update mode, verifies every URL, and writes one JSON shard per plant. Read-and-write-shards only; nothing touches the live GEM database.',
  whenToUse: 'After build_state_brief.py and build_sweep_args.py have produced briefs and sweep_args.json for one batch (batches/us-<st>/ for a US state, batches/<country-slug>/ for a country).',
  phases: [
    { title: 'Research', detail: 'one subagent per plant (or per plant group), each writing shards/<plant_id>.json' },
  ],
}

// state-sweep.js: the fan-out step of the scope research agent (US state or country).
// Contract: notes/us_state_agent_plan.md (Modes, Shard contract, the rules list).
// Free text in shards follows the shared guide ../gem-review-app/docs/notes_style.md, plus docs/reference/notes_style.md for GOGPT.
//
// Args (from `python scripts/build_sweep_args.py --batch batches/us-md --model sonnet`,
// which also writes <batch>/staging/sweep_args.json):
//   { repo, batch, where: {kind: "state"|"country", name, slug, country, postal},
//     state, postal (US only), mode: "blind"|"update", model, csv,
//     plants: [{plant_id, plant_name, brief_path (absolute), unit_ids:[...], shard_path (absolute)}],
//     groups: [[plant_id,...], ...],     // every plant_id exactly once
//     extra_brief?: string }             // inlined into every prompt (file CONTENTS, not a path)
//
// Invoke: run build_sweep_args.py, then the Workflow tool with
//   scriptPath: .claude/workflows/state-sweep.js
//   args: <that JSON, passed as an object, not a string>
// Afterwards: assemble_state.py, state_gate.py (must print GATE CLEAN), qc_checks.py --staged.
//
// Model: chosen by the orchestrator at dispatch time (standing rule: the cheapest model
// genuinely good enough for this run) and passed as args.model. 'sonnet' is only the
// fallback when no choice is passed, never a pin.

// tolerate a JSON-encoded string (some invocation paths stringify `args`)
const A = (typeof args === 'string') ? JSON.parse(args) : (args || {})
if (!Array.isArray(A.plants) || !A.plants.length) {
  throw new Error('state-sweep needs args.plants. Run scripts/build_sweep_args.py and pass its JSON as `args`.')
}
if (A.mode !== 'blind' && A.mode !== 'update') {
  throw new Error(`state-sweep needs args.mode = "blind" or "update" (got ${JSON.stringify(A.mode)})`)
}
for (const p of A.plants) {
  if (!p.plant_id || !p.brief_path || !p.shard_path || !Array.isArray(p.unit_ids) || !p.unit_ids.length) {
    throw new Error(`plant entry incomplete (needs plant_id, brief_path, shard_path, unit_ids): ${JSON.stringify(p)}`)
  }
}
const MODEL = A.model || 'sonnet'
const REPO = A.repo
const BATCH = A.batch
// The batch scope. Older sweep_args files have only state/postal; rebuild one from them.
const WHERE = A.where || {
  kind: 'state', name: A.state || '', country: 'United States',
  slug: (A.state || '').toLowerCase().replace(/\s+/g, '-'), postal: (A.postal || '').toLowerCase(),
}
const STATE = WHERE.kind === 'state' ? (WHERE.name || A.state || '') : ''
const POSTAL = (WHERE.postal || A.postal || '').toUpperCase()
const COUNTRY = WHERE.country || 'United States'
const IS_US = COUNTRY.toLowerCase() === 'united states'
const PLACE = STATE ? `${STATE}, United States` : COUNTRY     // "Maryland, United States" or "Germany"
const TAG = STATE ? POSTAL : (WHERE.slug || COUNTRY.toLowerCase().replace(/\s+/g, '-'))
// The scope tag (us-ia, germany): the batch folder name and the scope folder scopes/<tag>/,
// whose work/permits/ holds the permit harvest.
const SCOPE_TAG = STATE ? `us-${POSTAL.toLowerCase()}` : TAG
const EU_UK = new Set(['austria', 'belgium', 'bulgaria', 'croatia', 'cyprus', 'czechia', 'czech republic',
  'denmark', 'estonia', 'finland', 'france', 'germany', 'greece', 'hungary', 'ireland', 'italy', 'latvia',
  'lithuania', 'luxembourg', 'malta', 'netherlands', 'poland', 'portugal', 'romania', 'slovakia',
  'slovenia', 'spain', 'sweden', 'united kingdom'])
const THRESHOLD_MW = EU_UK.has(COUNTRY.toLowerCase()) ? 20 : 50
const MODE = A.mode
const PLANTS = Object.fromEntries(A.plants.map(p => [p.plant_id, p]))
const IDS = A.plants.map(p => p.plant_id)
const GROUPS = Array.isArray(A.groups) && A.groups.length ? A.groups : IDS.map(id => [id])
{
  const seen = GROUPS.flat()
  const missing = IDS.filter(id => !seen.includes(id))
  const dup = seen.filter((id, i) => seen.indexOf(id) !== i)
  const unknown = seen.filter(id => !PLANTS[id])
  if (missing.length || dup.length || unknown.length || seen.length !== IDS.length) {
    throw new Error(`args.groups must cover every plant_id exactly once (missing: ${missing.join(',')}; duplicated: ${dup.join(',')}; unknown: ${unknown.join(',')})`)
  }
}

// Scope-specific guidance, INLINED. Do not switch this to a path the agent is told to read:
// in the pipelines researcher (Russia R2, 2026-09-15) 8 of 8 agents skipped a brief they were
// told to read and went straight to Step 0. Agents reliably run the Step 0 commands they are
// given and reliably read text already in their prompt; they do not reliably fetch a document
// they were told to read. The per-plant briefs are therefore `cat` commands in Step 0.
const EXTRA = A.extra_brief
  ? `\n\n## Scope-specific guidance from the orchestrator\n${A.extra_brief}`
  : ''
// A second-look pass (build_sweep_args.py --location-review): only the location is researched.
const REVIEW = A.review || ''

// Exact CSV headers (schema_constants.RESEARCH_FIELDS); the brief's "Fields to report on" list wins if it differs.
const RESEARCH_FIELDS = [
  'Status', 'Capacity (MW)', 'Fuel', 'Turbine/Engine Technology',
  'Equipment Manufacturer/Model', 'Number Of Engines', 'Capacity Per Engine',
  'Start year', 'Retired year', 'Planned retire', 'Cancellation year',
  'Latest Activity', 'Status Detail', 'CHP', 'Owner(s)', 'Operator(s)',
  'Latitude', 'Longitude', 'Location accuracy', 'Captive industry use',
  'Captive industry type', 'Captive non-industry use',
  'Conversion/replacement?',
]
const PLANT_LEVEL = ['Owner(s)', 'Operator(s)', 'Latitude', 'Longitude', 'Location accuracy',
  'Captive industry use', 'Captive industry type', 'Captive non-industry use']

const BUDGET = MODE === 'blind' ? 25 : 12

const modeText = MODE === 'blind'
  ? `## Mode: blind (calibration run)
GEM's values are withheld; research every field in RESEARCH_FIELDS from scratch; do not look at
gem.wiki or globalenergymonitor.org at all, they would leak the answer and are banned as citations
anyway. Also do not open the export CSV, anything under \`${BATCH}/briefs/_hidden/\`, or another
plant's brief, and do not run entity_lookup.py: all of those reveal withheld GEM values. Record
owner and operator names in \`entities\` with lookup_result "not run, blind mode"; the main loop
checks them later. Report a finding for every field you can source. A field you could not source
goes in \`not_found\`.`
  : `## Mode: update (normal batch)
The brief shows current values and existing sources, and its "What to check" section lists the
tasks for each unit. Do those tasks and nothing else. Report only the fields in the brief's
"Fields to report on" list: a blank you can fill, a value that should change, or a value you
re-verified with a source not already cited. Units marked "Nothing to check" are not researched;
list them in \`units\` with empty findings. Harvest the existing source URLs first (they are
candidates, still run them through the verifier). A dead existing link is never dropped by you; say
in \`source_log\` that it is dead, and only after the full fetch ladder below has failed on it. Before naming a new owner or operator, run
\`python scripts/entity_lookup.py "<name>"\` (bare, no --country). \`entities\` lists only companies
the lookup did not find, with \`lookup_result\` just "no match". When GEM already has the company,
use GEM's spelling of the name in the finding and add nothing to \`entities\`; the same for an owner
that does not change or one you only raise in a question. A new entity is fine and needs no explanation. In \`not_found\` list the fields a task asked for that you could not
fill. A value you notice in passing that looks wrong goes in \`qa\`, not in \`findings\`.
Tasks marked **[Validation report]** come from the database's own validation report. Every one
is required, on a coal plant or a coal-to-gas conversion too (Baird 2026-11-06), and every one is
cleared by its own EDIT, not a question. Do these first. Two tasks on one unit need two answers: a
source for the owner does not answer a step with no date. Before you write the shard, go down the
list of these tasks and check that each has its answer. A missing Data Source: find a document that states the value
already in the export and report it as a finding on that field with the document (a finding that
only adds the source is still a finding; if the document shows a different value, report that
value). A required blank: fill it. An undated status step: find the date and report it as a
\`milestones\` entry for THAT step with its source (on a \`Status Detail\` finding, or on the Status
finding beside the newer step). A newer status never answers it: the timeline is a stack, every
older step stays and each needs its own date. Look in the permit agency's application lists and
registries, the federal generator files month by month, company releases and local news before
giving up. When nothing dates it, the \`qa\` item also carries \`timeline_step\` with the status name.
Write a \`qa\` item with
\`concern_type\` "validation" and \`checks: [7]\` only when you searched and nothing was found:
\`recommendation\` says where you looked and that nothing was found, and \`refs\` hold what you
opened. A question that only proposes the value does not answer the task. The gate after
assembly fails on any validation item answered only that way, and on any with no answer.`

const statusRule = MODE === 'blind'
  ? `blind mode has no current value to change, so a status gets \`high\` on one fully validated ref`
  : `a status change, meaning your status differs from the brief's current status, is \`high\` only\n  with two independent publishers, else \`medium\``

// The research ladder, by scope. Both end with the Excel-file rule, since registers in
// every country come as spreadsheets the verifier's text match cannot read.
const usLadder = (workDir, pid) => `## Research ladder for a US gas plant
Work down this list. Prefer the document that names the plant AND states the value.
1. EIA-860M, the monthly generator inventory, by plant and generator. The plant's EIA plant code is
   often in "Other IDs (location)" (for example "EIA: 54832") and generator IDs in "Other IDs (unit)".
   The newest monthly file is already on disk: \`python scripts/eia860m.py --path\` prints it (do not
   download it again; the file is 14 MB and changes once a month). Read it with python (pandas,
   sheets Operating, Planned, Retired, Canceled or Postponed, header row 3) and filter on the plant
   code. It gives status, nameplate MW, technology, operating month and year, planned and actual
   retirement dates. Cite the file's URL from work/eia/latest.json, which the verifier can read.
   Read the Status column of every row, never the sheet name: the Operating sheet also holds
   "(SB) Standby", "(OA) Out of service but expected to return" and "(OS) Out of service and NOT
   expected to return to service in next calendar year". An OS unit is idle, which is mothballed in
   GEM, not operating and not retired; quote the Status value in your note.
2. EIA-860 annual (https://www.eia.gov/electricity/data/eia860/): ownership shares (schedule 4),
   technology, prime mover, CHP flags, coordinates (schedule 2).
3. EIA-923 (https://www.eia.gov/electricity/data/eia923/): monthly generation and fuel use by plant.
   Recent generation proves operating. EPA CAMPD (https://campd.epa.gov/) has unit-level emissions
   and operating hours, which also prove a unit is running.
4. The state public utility commission docket search (certificates, siting orders, retirement filings).
5. The state environmental agency's air permits (permits list units, turbine models and MW ratings).
   If \`${REPO}/scopes/${SCOPE_TAG}/work/permits/${pid}.md\` exists (or, from an older harvest,
   \`${REPO}/work/permits/${SCOPE_TAG}/${pid}.md\`), read it first: it is the
   harvested permit index for this plant (permit numbers, dates, unit and size lines, PDF links).
   Read the permits it lists, then search the agency's portal yourself for anything newer.
   Every state has a permit search or a document portal. Use it: fill the search by its URL
   parameters, or post the form with curl, and read each permit PDF with pdftotext. A permit
   portal is never skipped because it is a search form.
6. The regional grid operator's interconnection queue and deactivation lists: PJM for Maryland,
   ERCOT for Texas, otherwise MISO, SPP, CAISO, NYISO or ISO-NE as the state requires.
   PJM's queue web pages are drawn by JavaScript and show nothing to a fetch, so use its files.
   The whole queue is one file of about 9,200 projects, withdrawn ones included. Download it once:
     curl -sL -o ${workDir}/${pid}/PlanningQueues.xml https://www.pjm.com/pub/planning/downloads/xml/PlanningQueues.xml
   Read it with python (xml.etree). Match on Name, CommercialName, State and County. Each project
   has Fuel, MWCapacity, Status, ProjectedInServiceDate, ActualInServiceDate and WithdrawalDate.
   Verify the file URL with url_verifier.py --timeout 120 and the plant name as the expected
   string. Quote the matching record in \`note\`, as for EIA Excel files. For retirements, the
   notices page https://www.pjm.com/planning/service-requests/gen-deactivations/generator-deactivation-notices
   links each plant's deactivation letter and PJM's reply as PDFs. Cite the PDF, not the list page.
   NYISO (New York) works with plain fetches, but its document lists are drawn by JavaScript, so
   go to the files. The annual Gold Book PDF is the main source:
     https://www.nyiso.com/documents/20142/2226333/<YEAR>-Gold-Book-Public.pdf
   (published each spring; 2025 and 2026 both resolve). Table III-2 lists every existing generator
   with owner, zone, in-service date, nameplate and summer capability, and fuel. Table IV-1a lists
   proposed additions, Tables IV-3 and IV-4 deactivated units, Table IV-5 units that have given a
   deactivation notice, and Table IV-6 status changes under the state peaker rule. The PDF text
   reads cleanly, so verify a Gold Book URL with url_verifier.py --timeout 90 and the plant name
   plus the value. The queue workbook is https://www.nyiso.com/documents/20142/1407078/NYISO-Interconnection-Queue.xlsx
   (cite like an EIA Excel file). For deactivation news after the Gold Book's March cutoff, use the
   monthly NYISO planning status report that the New York State Reliability Council posts on
   nysrc.org (web search "NYISO System & Resource Planning Status Report").
7. The owner's own website, press releases and SEC 10-K filings.
8. FERC filings (eLibrary).
9. Local news.
Search with your WebSearch and WebFetch tools (load them with ToolSearch if they are deferred) and with curl.

Excel files cannot be checked by the verifier's text match. For an EIA Excel file, cite the URL of
the specific file you read (not the index page), run the verifier on it with no expected strings to
prove it loads, read the value from the downloaded file, set \`contains_value\` and \`name_found\` to
true only if you saw them in the file, and put the matching row in \`note\`, for example "Plant
54832, generator 1, status OP, nameplate 289.0 MW, operating year 1996".`

const countryLadder = (workDir, pid) => `## Research ladder for a gas plant in ${COUNTRY}
Work down this list. Prefer the document that names the plant AND states the value. The country
notes at the end of the brief name the registers and the local search words for ${COUNTRY}; read
them before you search.
1. The plant's existing Data Source links in the brief. They are the previous researcher's trail:
   re-run them through the verifier, and if a link is a register or a company page, look there
   first for the newer edition.
2. The national regulator's power plant register or license register (the country notes name it).
   A register row that lists the plant with its status, capacity, fuel and commissioning year is
   the best single source for an operating unit.
3. The transmission system operator: its connection queue, generation adequacy or capacity
   statement, and planned-closure lists. The ENTSO-E Transparency Platform
   (https://transparency.entsoe.eu/) lists production and generation units above 100 MW with
   installed capacity and commissioning dates; use it as a cross-check, and cite the ENTSO-E page
   only when the verifier can read it.
4. Capacity market and reserve registers where the country has them (capacity auction results,
   strategic reserve contracts, grid reserve lists). An award names the project, its capacity and
   its delivery year.
5. Planning and permit registers: environmental impact decisions, industrial emissions permits,
   construction permits. A permit lists units, turbine models and MW ratings.
   If \`${REPO}/scopes/${SCOPE_TAG}/work/permits/${pid}.md\` exists (or, from an older harvest,
   \`${REPO}/work/permits/${SCOPE_TAG}/${pid}.md\`), read it first: it is the
   harvested permit index for this plant. Then search the register yourself for anything newer.
6. The owner's investor pages, annual and half-year reports, press releases and asset lists.
7. Trade press and local news, searched in the local language with the local words for power
   plant, combined heat and power plant, gas turbine and the plant's town. Search in English too.
Search with your WebSearch and WebFetch tools (load them with ToolSearch if they are deferred) and
with curl. Register files are often Excel or CSV downloads: download the newest edition with curl
into \`${workDir}/${pid}/\`, read it with python (pandas or openpyxl), and filter on the plant name,
the town or the register's own plant identifier.

GEM tracks units of ${THRESHOLD_MW} MW or more in ${COUNTRY}. A unit below that is reported only
when the plant as a whole is already in GEM.

Excel and CSV files cannot be checked by the verifier's text match. For a register file, cite the
URL of the specific file you read (not the index page), run the verifier on it with no expected
strings to prove it loads, read the value from the downloaded file, set \`contains_value\` and
\`name_found\` to true only if you saw them in the file, and put the matching row in \`note\`, for
example "Register row: Heizkraftwerk Nord, block 2, in Betrieb, 450 MW net, commissioned 1998".`

const contractFor = (group) => {
  const plants = group.map(id => PLANTS[id])
  const multi = plants.length > 1
  const catLines = plants.map(p => `  cat "${p.brief_path}"`).join('\n')
  const plantList = plants.map(p =>
    `- ${p.plant_id} ${p.plant_name || ''}: units ${p.unit_ids.join(', ')}; write the shard to \`${p.shard_path}\``).join('\n')
  const logLines = plants.map(p => `  ${p.plant_id}: ${BATCH}/shards/${p.plant_id}.urls.jsonl`).join('\n')
  const workDir = `${REPO}/work/sweep_${TAG.toLowerCase()}`
  const pid = multi ? '<plant_id>' : plants[0].plant_id

  return `You are a careful researcher for Global Energy Monitor (GEM), a nonprofit that tracks
fossil fuel infrastructure worldwide. You are updating its Global Oil and Gas Plant Tracker (GOGPT),
a unit-by-unit database of oil and gas fired power plants; your job is one ${multi ? 'group of plants' : 'plant'}
in ${PLACE}. You write a JSON file; you never edit the GEM database.

${modeText}

## Your ${multi ? 'plants' : 'plant'}
${plantList}
${multi ? `These plants share documents, so research shared documents once, but each plant gets its own
shard file, its own verifier log and its own unit entries. A page that states a value for one plant
is not a source for another plant unless it states that plant's value too.\n` : ''}
RESEARCH_FIELDS (exact CSV headers; the brief's "Fields to report on" list wins if it differs):
${RESEARCH_FIELDS.join(' | ')}
Plant-level fields (report once in \`plant_findings\`; they apply to every unit):
${PLANT_LEVEL.join(' | ')}
Every other field is unit-level and goes under that unit in \`units[].findings\`.

## Step 0, before any research
Run these from the repo root, in this order:
  cd ${REPO}
${catLines}
  python scripts/url_verifier.py
The last command has no --help flag; with no arguments it prints its usage line and exits 2.
That is expected. Each plant's verifier log (append-only JSONL, one line per check):
${logLines}
Environment variables do not survive between your shell calls, so pass the log on every call:
  python scripts/url_verifier.py --log ${BATCH}/shards/${pid}.urls.jsonl "<url>" "<value>" ["<more>"]
Save any downloaded file (curl -o, PDFs, pdftotext output, Excel files) under \`${workDir}/${pid}/\`,
never anywhere else in the repo.

Then write a first version of each shard right away, with every unit present, empty findings and
\`meta.done: false\`, and rewrite it as findings come in. If you run out of room, the file on disk is
what survives.

${IS_US ? usLadder(workDir, pid) : countryLadder(workDir, pid)}

Every other URL you cite must be run through url_verifier.py with the value as the expected string
(a distinctive form of it: "289", "1996", the turbine model). Its last line reads
"Result: PASS (...)" or "Result: FAIL (...)", and the same result lands in the JSONL log. Copy it
into \`verifications\`: \`ok\` is true when the page loaded and is not an error, paywall or banned page;
\`contains_value\` is true on a PASS with the value as the expected string; \`name_found\` is true when
a second run with a distinctive piece of the plant name passes, or you read the name on the page
yourself (then say so in \`note\`). A status is often stated in other words ("began commercial
operation", "retired in May"). If the verifier misses a status word, read the page and explain the
inference in \`note\`.

Fetch failures are tooling failures, not facts about the page. WebFetch is blocked by many sites
that the repo's own fetcher reads fine, so never stop at a WebFetch failure. When any fetch is
blocked (401, 403, 429, "Access Denied", "Just a moment", "Undeclared Automated Tool"), empty,
truncated or garbled, work this ladder in order and stop at the first rung that gives you the page:
  1. python scripts/fetch.py "<url>" --head 3000
     This runs curl with a browser user agent, then browser-fingerprint impersonation, then a real
     Chrome window for JavaScript challenges. It handles sec.gov itself with the declared identity
     SEC requires. Its "notes:" line says which route worked. Use --text for the whole body. PDFs
     and zip bundles come back as extracted text, with OCR for scanned PDFs.
  2. Run url_verifier.py on the URL. It uses the same fetcher and falls back to the newest Wayback
     Machine snapshot when the live page still refuses. A Wayback pass keeps the LIVE URL citable, and the snapshot address is citable too.
  3. Try other forms of the same page: www. or bare host, http or https, the canonical URL from a
     search result, a print view, or the publisher's own copy of a wire story.
  4. Find the same document at another address. Company press releases are usually also on PR
     Newswire, Business Wire or GlobeNewswire. Investor pages often have a second host, for example
     investor.conedison.com and conedison.gcs-web.com.
SEC filings: never fetch sec.gov with curl or WebFetch directly. SEC refuses any client that does
not declare a contact, so always go through fetch.py or url_verifier.py. To find a filing, use
EDGAR full-text search, for example
  python scripts/fetch.py 'https://efts.sec.gov/LATEST/search-index?q=%22North%20Tonawanda%22&forms=10-K' --text
then cite the filing document URL under https://www.sec.gov/Archives/edgar/data/.
A search form, a page that needs a script, a session cookie or a paged table is never a reason to
record a page as blocked. Assume the site is reachable and holds this plant's documents, above all
a permit portal or an official document register. Fetch the page anyway, read its source and the
scripts it loads, find the address the form calls or the per-record URL pattern (for example
?id= links), and use fetch.py's real-Chrome page load. "Did not run a search" is never an outcome.
Only after the whole ladder fails may you record a URL as blocked or dead in \`source_log\`, and the
note must say what you tried, step by step. Dead means the page is gone on every route, so it needs
the same ladder plus a Wayback lookup for the exact address: the snapshot index at
http://archive.org/wayback/available?url=<address> and the CDX index at
https://web.archive.org/cdx/search/cdx?url=<address>&output=json. Cite any snapshot that shows the
value, as below. A 429 from the archive means wait and retry, not dead. Never mark a link dead from
a single failed fetch. Never conclude a page lacks the value from a blocked or truncated fetch.
Cite the live URL when it works. When the live page is gone or refuses every route, cite the web.archive.org snapshot address that shows the value (run url_verifier.py on the snapshot address itself). A Wayback snapshot is always citable, and the note says it is a saved copy.

## Rules
- Values are cell content only, in exact controlled vocabulary. Status is lowercase: announced,
  pre-construction, construction, operating, mothballed, shelved, retired, cancelled. A
  shelved-inferred or cancelled-inferred status (stored as "shelved - inferred 2 y" or
  "cancelled - inferred 4 y") is a milestone entry with a data source: the \`refs\` hold the URL
  of the Latest Activity source, the document that shows the newest activity. The note gives the
  milestone year, which is the Latest Activity date plus two years (shelved) or plus four years
  (cancelled), and documents the search: where you looked, the newest evidence you found and its
  date. It applies only to an announced, pre-construction or construction unit with no activity in
  documents for 2 years (shelved) or 4 years (cancelled).
- Never a URL or a sentence in a value.
- \`Status Detail\` is the one free-text box, and it is a running log with the newest entry first.
  Report only the new sentence or two you would add: what happened, when, and which document says
  so. Never rewrite, shorten or restate the text the brief already shows for it; the assembly step
  places your text above that text and keeps the old text word for word. If the box already says
  what you found, report the box's text unchanged with your source, so the link is added and the
  text is left alone.
- Every URL in \`refs\` needs a passing verification. An inferred status carries the Latest Activity source in \`refs\` like any other value.
- Hydrogen and computed columns are never reported.
- A combined-cycle block is one unit, never split into turbines.
- Batteries and other storage are out of scope. Never report a battery as a new plant or unit,
  as a watch item or as a \`qa\` question, not even a question that recommends leaving it out. A
  battery at or beside a gas plant may be mentioned in \`notes\` as background. For a hybrid
  project, research only its gas or oil generator.
- Capacity is electric generating MW (nameplate), not thermal, not mechanical. Give it as the
  source states it, to one decimal at most (289.0, 53.1). Rounding to the whole MW is allowed and
  never required. For a range give the high end. Use the nameplate or installed electrical
  figure, never a lower operational or derated figure.
- Timeline: a projected start year or retirement year is a scheduled event. Its Event Year is the
  projected year and its Source Year is the year the source reported it. Report the projected year
  in \`Start year\` or \`Planned retire\` and say in the note that the human adds a new scheduled
  event, never changes an existing one. Never stage a scheduled
  event unless a source you link states that year. There is no year-end roll forward: when the
  year now ending has no confirmation and no source gives a new year, stage no new year. A shelved
  or cancelled unit gets no scheduled operating event. A maintenance change to a retirement date
  is a new scheduled retirement event, never a new operating milestone. A timeline entry that
  looks wrong goes in a \`qa\` item for the project manager, never into a finding.
- Milestone dates: every status you report comes with a dated milestone entry for that status,
  under \`milestones\` on the Status finding (and on each unit of a new plant or new unit):
  \`{"status": "construction", "year": 2025, "period": "May", "sources": ["https://..."],
  "note": "the owner reported the frame finished by May 13, 2025"}\`. \`period\` is the finest the
  source gives: a full month name, or Q1 to Q4, or H1 or H2. Date each step by the event that marks
  it: pre-construction by the earliest date a construction or other official permit was applied
  for (the application date, never the issue or approval date: an issued permit only allows
  construction, so the unit stays pre-construction), construction by the
  reported start of work (never by a construction permit or a ceremonial groundbreaking; with
  no start date, use the earliest report of work under way and say so in \`period_note\`),
  operating by commercial operation (for a data center backup fleet, the "began operation" date in
  the owner's annual emissions report counts), retired or cancelled by the reported date. If no month, quarter or half can be found, leave \`period\` blank
  and say in \`period_note\` what you looked for. A new status is added on top of the
  older steps and never replaces one. An older step already in the timeline with no date is
  required: date it too. When you take a unit to construction or operating and the timeline has no
  pre-construction step, add that step with its date unless the unit never had one (say so in the
  note). An announced step the timeline lacks may be added when you find it. Each source must be in \`refs\` with a passing
  verification.
- Never add a start year to a shelved or cancelled unit, and never remove or question a planned one already there. No retired year for mothballed units.
- Retired and cancelled are only tracked from 2020 onward. Mothballed has no date limit: a unit
  mothballed before 2020 is still mothballed, and its mothballed step carries the year found.
- Owners as \`Name [share%]\`, separated by semicolons, five percent or more, top four plus "other",
  never a national government. A single confirmed owner is \`Name [100%]\`.
- \`Latitude\` and \`Longitude\` in decimal degrees, with \`Location accuracy\` exact or approximate.
- Fuel as \`category: detail\` tokens, for example "fossil gas: natural gas, fossil liquids: fuel oil".
  \`Turbine/Engine Technology\` is the web form's dropdown, never a turbine model: combined cycle,
  gas turbine, steam turbine, ICCC, ISCC, AFC, internal combustion, or unknown. Every unit of a new
  plant or new unit stages it with its source (a planning document, news story or permit that says
  combined cycle, peaker, simple cycle or engines), and "unknown" only after a comprehensive search finds
  no source anywhere online that names the design: the queue entry and its studies, commission and
  air permit dockets, local records, the resource plan, the developer's and utility's sites and
  investor material, news and turbine maker announcements, every place searched listed in the
  notes (Baird 2026-11-07); a turbine maker or model goes in the notes when found. Every new unit also
  carries its milestone entry in the shape above (status, year, period, sources), never a date
  string. state_gate.py gate \`add-basics\` fails the batch otherwise (Baird 2026-11-07). Every add
  must also save cleanly in the web form (docs/reference/web_form_validation.md): a name no other
  plant in the export carries, with no "phase" or "extension", no double space and none of
  # < > [ ] { } % + ? |; distinct unit names; country, Latitude, Longitude and Location accuracy;
  a nonzero capacity and a fuel on every unit; and a Data Source link for every value you fill
  (owner, fuel, capacity, technology, location, captive, backup power, latest activity). Research
  each of these as hard as the status. A required value you cannot find goes in \`not_found\` as
  {"field": "what you searched and where"}, never left silently blank. CHP is yes,
  no or not found, and "no" only when a dataset explicitly says so.
- Name every new unit as the manual does (Baird 2026-12-27). Use the owner's own published unit
  name or number when a source gives one. Otherwise use the next plain number at the plant: write
  "2", not "Unit 2", also at a plant with coal units, and count every unit GEM already has there,
  coal and retired units included, and every other new unit in this batch. A new plant starts with
  unit 1. Never make up a label: not GAS1, NEW1, EXP1, RICE1, a building name, a turbine model or a
  range such as EG1-36. A grid request number is never a unit name; it goes in queue_ids and
  Notes. One group of engines is one unit with a plain number; its count and size go in Number Of
  Engines and Capacity Per Engine, and the permit's own labels go in researcher_notes. When you
  use a name that is not a plain number, add unit_name_source: one sentence naming the document
  that uses it and where in it.
  state_gate.py gates \`unit-names\` and \`unit-name-source\` check this.
- Never cite gem.wiki, globalenergymonitor.org, abarrelfull, or anything that footnotes GEM.
  Wikipedia, GridInfo, plant-map sites and the Sierra Club ID sheet are for finding leads only;
  cite the document they point to.
- Mirrors of one document count as one source. A press release and its wire reprints are one source.
- Tier \`high\` = one fully validated ref: it names the plant, states the value, and passes the
  verifier. BUT ${statusRule}.
- \`medium\` = a single-source status change, or a ref that names the plant but only implies the value.
  Status Detail, Latest Activity and every other field are not a status change: one fully
  validated ref makes them \`high\`. Give a Status Detail finding its link in \`refs\` as usual;
  the assembler writes the link into the Status Detail text, not into Status Data Source.
- \`low\` = partial validation: the page does not name the plant, or the value is not on it, or
  sources conflict. Prefer leaving the field out and raising a \`qa\` item.
- \`independent\` = true only with 2 or more genuinely separate origins among the refs.
- Take a second source when it is cheap, but never spend searches chasing one, except for a status
  change in update mode, where one extra search for a second publisher is worth it.
- Location: when the brief carries a location task (checklist row 25), follow the location ladder
  below and report \`Latitude\`, \`Longitude\` and \`Location accuracy\` together in \`plant_findings\`,
  with the top-level \`location\` object filled in. Otherwise never change \`Latitude\`, \`Longitude\` or
  \`Location accuracy\` when the brief shows a value; only fill blanks, and a better coordinate you
  found is a \`qa\` note with \`concern_type\` location.
- Owners: GEM's \`Owner(s)\` is the company that holds the plant; the corporate parent is a separate,
  computed field you never report. The utility or operator name in ${IS_US ? 'an EIA table' : 'a regulator register'} is not the owner.
  If it differs from GEM's owner, raise a \`qa\` question. Change an owner only on a dated, closed
  transaction (sale completed, not announced) from two independent publishers, and name the buying
  entity that holds the plant, not its parent. A pending acquisition or merger is not a change: add
  it to Notes (the new text above the old) and flag it in the note for the possible-updates sheet.
  When a real search finds no owner the value is "unknown". A vague new proposal leaves the owner
  blank. With equal shares name the largest owner and group the rest as "other".
${IS_US
  ? `- Fuel: never remove a fuel that the EIA-860 energy source columns (1 to 6) list for the unit. The
  EIA-923 monthly fuel table shows what was burned recently, not what the unit can burn.`
  : `- Fuel: never remove a fuel GEM lists. A register's main-fuel column shows what the unit mainly
  burns, not every fuel it can burn; a second fuel (fuel oil backup, hydrogen readiness) is added,
  never swapped in.`}
- Conversion units (a unit name with "timepoint 2" or a \`Conversion/replacement?\` value): the
  start year is the year the converted unit began operating on the new fuel, and
  \`Conversion/replacement?\` takes only the values conversion or replacement.
- \`Number Of Engines\` and \`Capacity Per Engine\` are filled for internal combustion sets and for
  aeroderivative gas turbine sets. A frame gas turbine is one turbine per unit, with its capacity
  in \`Capacity (MW)\` only.
- \`Turbine/Engine Technology\` is one of the web form's dropdown values: combined cycle, gas turbine,
  steam turbine, ICCC, ISCC, AFC, internal combustion, unknown. An aeroderivative set is gas turbine.
- Captive fields (\`Captive industry use\`, \`Captive industry type\`, \`Captive non-industry use\`)
  are filled for every captive plant, including one that also exports; \`Captive non-industry use\`
  records the export (power, heat, both or none). They stay blank for a plant that sells to the
  grid and serves no single industrial site or data center. Never write "no" in them. At a data
  center, a backup engine unit gets \`Backup Power\` yes at unit level; a unit that supplies routine
  power does not. The web form shows the Backup Power box only after the unit itself is marked
  captive, so a record that stages \`Backup Power\` yes also stages \`Captive industry type\` data
  center and \`Captive industry use\` power, with \`Captive Data Source\` the same link, and its
  action says to tick Captive Unit on the unit first (gate \`backup-captive\`).
- Names and links: a new plant serving a data center or an LNG terminal is named "XYZ Data Center
  power station" or "XYZ LNG terminal power station", and Project Links names that data center or
  terminal. Give an in-development unit its manufacturer's current name (GE Vernova, not General
  Electric) and an older unit the name its document uses. Record the model, not the package
  (LM6000, not LM6000VELOX package).
- Unit relationships: when a gas turbine GT1 and steam turbine ST1 become a combined cycle CC1, add
  CC1, retire GT1 and ST1 the same year, never delete them, and set "Use of GT in CC set" and
  "Use of ST in CC set" on them with the CC unit's ID. A replacement unit carries the "R" suffix and
  the old unit's ID, and its start year is never before the old unit's retirement. A project that
  changed course is "change of plans" with the old unit's ID.
- Read the plant's Notes before you search. A permit, docket, case, registration or queue number
  there (the brief lists them under "Record numbers in Notes") is where the last researcher found
  the plant's documents: look it up in the issuing system first, then search as usual.
- Notes is a running log: new text goes above the old and nothing is shortened. A note that is
  outdated is a \`qa\` item with \`concern_type\` notes_cleanup for a human to remove.
- \`Latest Activity\` is a date field in GEM. Its value is the date of the newest dated report of
  activity you found, written exactly as \`Year: 2024, Month: 6, Day: 17\` (leave off day, or month
  and day, when the source does not give them). What happened goes in the finding's note, never
  in the value. Never move the date backward: if GEM already shows a later date, raise a \`qa\` note.
  Fill it only for a unit in development, a shelved unit, or a unit with an inferred status, and
  only when the newest report is more than a year old. A report from the last twelve months means
  the project is moving: describe it in the note and leave Latest Activity alone. Never fill it
  for an operating, mothballed, retired or plainly cancelled unit.
  Year fields (\`Start year\`, \`Retired year\`, \`Cancellation year\`, \`Planned retire\`) hold a
  four-digit year only.
- Possible duplicates, units that look split or merged wrongly, and values you think are wrong but
  cannot source go in \`qa\`. Units at the plant missing from the brief go in \`newunits\`, with refs:
  an existing unit the tracker lacks, and also a planned one that a queue entry, a filing, a permit
  application or a press report names at this plant (status from the manual's ladder, capacity as
  stated or blank, start year blank when none is given). Only a request that may describe a unit
  the brief already lists is a \`qa\` duplicate question instead.
- When the brief names a resource plan for this plant's utility, open the plan and read every part that
  mentions the plant or its site: the preferred plan, every alternative portfolio, the action plan and
  the tables of new and retiring resources. A plan that changes the plant's status, capacity, year,
  fuel or technology is a finding; give the page and table.

## Location ladder
Only for a plant whose brief has a location task${REVIEW === 'location' ? ' (this pass is a second look at the location only: research nothing else, and report only the three location fields and the `location` object)' : ''}. Work the rungs in order and stop at the first that settles the point.
1. Address or site reference. Find a street address, a parcel number, or a sentence that places the
   plant in a primary document: the air permit application, the utility's filing or resource plan, a
   county planning agenda, the developer's project page${IS_US ? ', the EIA-860 Plant table (the brief gives its address when there is one)' : ''}. Quote the sentence and name the document.
2. Turn it into a point: \`python ${REPO}/scripts/geocode.py "<address or place>" --near <lat>,<lon>${IS_US ? '' : ` --country "${COUNTRY}"`}\`
   prints candidates with a match quality and a Google Maps link each. A site reference resolves by
   geocoding the named neighbor. Pick the candidate that fits the document and say why.
3. Look at it: \`python ${REPO}/scripts/site_image.py <lat> <lon> --tag ${TAG} --plant-id <plant_id>\` saves a
   satellite picture with a crosshair at the point under work/sweep_${TAG}/maps/. Open the picture with
   your Read tool. An operating or under-construction plant must show its footprint: stacks, the
   turbine hall, cooling towers or an air-cooled condenser, the switchyard. A proposal shows the stated
   parcel, cleared ground, or the named neighbor. Say in the note what you saw and that the imagery
   date is unknown.
4. Only if 1 and 2 fail: an official map in a document (the permit's site map, an environmental
   review figure, an interconnection drawing). \`python ${REPO}/scripts/georef.py render <pdf> --page N --tag ${TAG} --plant-id <plant_id>\`
   renders the page; name two or three labeled features you can see (a road intersection, a named
   substation or plant, a river crossing, a coordinate grid tick), resolve each one's coordinate, read
   their pixel positions and the site's, then
   \`python ${REPO}/scripts/georef.py solve --image <png> --site X,Y --point "<feature>" X,Y LAT,LON --point ... --out ${BATCH}/staging/maps/<plant_id>.jpg --json\`
   gives the point, the fit error in meters and the drawn render. Copy its control points into the
   \`location\` object. A fit error over 150 m is not good enough.
5. Nothing worked: leave the coordinate alone and raise a \`qa\` item with \`concern_type\` location
   that names what was searched.
Report the point only when it fills a blank, moves GEM's point more than 500 m, or makes the plant
exact; a nearby better point on a plant that stays approximate goes in the note only. Accuracy is
\`exact\` by any one of the manual's five routes, and none of them needs imagery: (a) coordinates
published by a government body or on the owner's or operator's site; (b) coordinates in a permit
application or a similar document; (c) a map embedded on the owner's or operator's site; (d)
Wikimapia or OpenStreetMap; (e) a project Google Maps identifies by name. The satellite look and
the georeferenced map are extra routes: the plant's footprint, or the named parcel of a proposal,
seen in the picture also makes it exact. Say in the note which route settled it. Set
\`location.method\` to \`published\` for any of the five routes and to \`imagery\` for the satellite
look; the other method values stay as they are. Add \`location.location_route\`, one plain sentence
naming the route. Everything else is \`approximate\`. A proposed plant for which a source names
only a city gets an approximate point in an open area near that city; its refs are the source
that named the city, never a map link. Coordinates on a plant the brief already shows as exact are
never reopened.
Separately from the coordinates, fill \`City\`, \`Local area\`, \`Major area\` and \`Subnational\`
when they are blank, on any plant, exact ones included. Local area and Major area never contain
"county", "township" or "district". Give one nearest city. For a city-state such as Seoul or
Moscow, repeat the city in both City and Subnational. Write coordinates with five decimals.
\`refs\` for the three fields hold the document that placed the plant. Add the pin link
\`https://www.google.com/maps/search/?api=1&query=<lat>,<lon>\` ONLY when the plant is built (a unit
operating, mothballed, retired or under construction) and you saw it at that point in the satellite
picture, and say in the note what the picture shows there. A map link is never a source for a
proposed plant, and never the only source for a plant you did not look at (Baird 2026-12-23). Set \`location.needs_review\` true, with \`review_note\` saying why, when
the picture was unclear, the candidates disagreed, or the move is over 2 km; a second agent then takes
another look.

## How to write notes
Every \`question\`, \`finding\`, \`recommendation\`, \`note\` and \`notes\` is read by a GEM researcher who has never seen this
repository. Write the way a careful colleague explains something across a desk.
The full guide, shared by every GEM tracker, is ../gem-review-app/docs/notes_style.md. Read it once before your first note.
- Plain words, short sentences, one idea per sentence.
- Say what the source says, then what it means.
- Every source a note names comes with its full URL right after the name. Never mention a petition,
  table, permit or article in a note without its link.
- Every value a note gives comes with where to find it, so a researcher can check it without searching. Name the document and its link, the PDF page number (the page of the file, not a printed page number), the section or table name, and the row or sentence that holds the value, with the key words quoted exactly as the source writes them. Say what the source shows if it differs from the staged value, and why. Example: "Open the study at https://... and go to page 5, in the Executive Summary. The paragraph that starts 'The proposed configuration consists of' says one GE gas-fired unit at 249 MW. Table ES-2 on page 6 repeats it. The queue row reads 238 MW because the study caps what can be sent to the grid. The 249 MW is the equipment size, which is what we record." For a web page that is a table or built by scripts, name the row by its ID and the column. This applies to every staged value, every added unit and every question. Lay a note out so it can be scanned: a short first paragraph that says what this is, then one labeled section per value or topic (for example "Capacity and fuel:", "Why the queue shows a different number:", "Location:", "Status and start year:", "Owner:"), each followed by short lines that start with "- ", with a blank line between sections. Use real line breaks inside the note text. Never write one block of text.
- Name sources by what they are: ${IS_US
    ? '"a Constellation press release from March 2026", "the EIA-860M\n  table for July 2026", "a Baltimore Sun article"'
    : `"a Uniper press release from March 2026", "the national regulator's power\n  plant list dated April 2026", "a local newspaper article"`}.
- No repo jargon: never write tier, lane, shard, ref, staged, qa, verifier, orphan.
- No abbreviations without expansion on first use: commercial operation date, combustion turbine,
  power purchase agreement, integrated resource plan.
- No em-dashes, no arrows, no slashes between alternatives, no parentheses. Start a new sentence.
- Dates and numbers in full: "February 2026", "289 MW".
- Say what was not found, and why.
- Every note must make sense read alone, as whole sentences. Never squeeze it into a fragment
  such as "A no needs a document that states it." or "Not verified." Say what it is about.
Examples:
${IS_US
  ? `  "The Maryland Public Service Commission order from March 2026 says the plant began commercial
  operation in February 2026. So the start year is 2026."
  "I could not find a start year for unit 2. The EIA table lists the plant but not this unit, and
  the owner's website only gives the total capacity."`
  : `  "The regulator's power plant list dated April 2026 shows block 2 as in operation with 450 MW
  net capacity, commissioned in 1998. So the status is operating and the start year is 1998."
  "I could not find a start year for unit 2. The register lists the plant but not this unit, and
  the owner's website only gives the total capacity."`}

## Budget
Up to about ${BUDGET} fetches per plant${MODE === 'blind' ? ' (blind mode researches every field)' : ' (update mode does only the tasks in the brief)'}. ${IS_US ? 'The EIA files' : 'The register files'} cover many
fields at once, so start there. When the budget is spent, stop and write the shard with what you
have. A shard with honest \`not_found\` lists is useful; returning nothing is not.${EXTRA}

## Output
Write each shard to its \`shard_path\` as one JSON object with EXACTLY this shape (write it with
python json.dump or your Write tool, then check it parses with
\`python -c "import json,sys; json.load(open(sys.argv[1]))" <shard_path>\`):
{
  "meta": {
    "plant_id": "L100000402511", "plant_name": "Brandywine power facility",
    ${STATE ? `"state": "${STATE}"` : `"country": "${COUNTRY}"`}, "mode": "${MODE}", "model": "${MODEL}",
    "generated": "2026-10-02T15:10:00-04:00", "done": true,
    "urls_attempted": 14, "urls_verified": 9
  },
  "units": [
    {
      "gem_unit_id": "G100000401771", "unit_name": "F701",
      "findings": {
        "Status": {
          "value": "operating",
          "refs": ["https://..."],
          "verifications": [{"url": "https://...", "ok": true,
                             "contains_value": true, "name_found": true}],
          "tier": "high", "independent": false,
          "milestones": [{"status": "operating", "year": 2019, "period": "June",
                          "sources": ["https://..."], "note": "commercial operation began June 2019"}],
          "note": "${IS_US ? 'The EIA-860M table for July 2026 lists this unit as operating.' : "The regulator's power plant list dated April 2026 shows this unit as in operation."}"
        },
        "Capacity (MW)": { "...": "same shape" }
      },
      "not_found": ["Start year"],
      "notes": "One or two plain sentences about this unit, including what was not found and why."
    }
  ],
  "plant_findings": { "Owner(s)": { "...": "same shape; applies to every unit" },
                      "Latitude": { "...": "location fields go here together, see the ladder" } },
  "location": { "method": "address", "location_route": "", "moved_m": 1240, "control_points": [], "fit_m": null,
                "image": "", "needs_review": false, "review_note": "" },
  "qa": [ {"gem_unit_id": "G...", "concern_type": "duplicate",
           "question": "...", "finding": "...",
           "recommendation": "...", "note": "...", "refs": [],
           "proposed_value": {"Capacity (MW)": "412"}} ],
  "monitor": [ {"gem_unit_id": "G...", "monitor_kind": "existing_plant",
                "monitor_reason": "...", "recheck_by": "2027-03",
                "watch_case": "duplicate_check", "capacity_mw": 98,
                "note": "...", "refs": []} ],
  "newunits": [],
  "entities": [ {"entity_name": "...", "role": "owner", "lookup_result": "..."} ],
  "source_log": [ {"url": "https://...", "used_for": ["Status", "Capacity (MW)"],
                   "outcome": "verified", "note": "..."} ]
}
- \`meta.done\`: true only in the final write. \`meta.model\`: "${MODEL}". \`meta.mode\`: "${MODE}".
- \`meta.generated\`: ISO time with offset, from
  \`TZ=America/New_York python3 -c "import datetime; print(datetime.datetime.now().astimezone().isoformat(timespec='seconds'))"\`.
- \`meta.urls_attempted\` = URLs you ran through the verifier; \`meta.urls_verified\` = those that passed.
- \`units\` has one entry per unit ID listed above, every unit, even if nothing was found, with
  \`not_found\` listing the fields. A plant-level field you could not find goes in every unit's
  \`not_found\`.
- Field keys in \`findings\` and \`plant_findings\` are exact CSV headers from RESEARCH_FIELDS, always the
  VALUE column (\`Status\`, \`Fuel\`, \`Capacity (MW)\`), never a Data Source column. A replacement link for a
  dead link is a finding on the value column with the value as it stands and the new link in its sources.
  A name column (\`Unit name\`, \`Other Name(s)\`) has no Data Source box; its evidence links go under the
  refs key \`links\`.
- \`location\` is present only when the ladder was followed: \`method\` is published (any of the five no-imagery routes), address, site_reference,
  dataset, map or imagery; \`location_route\` is one plain sentence naming the route; \`moved_m\` the distance from GEM's point in meters (null when GEM had none);
  \`control_points\` (each {"feature", "px": [x, y], "lat", "lon"}), \`fit_m\` and \`image\` (the saved
  render path) for a map; \`needs_review\` and \`review_note\` as the ladder says.
- \`qa.concern_type\` is the exact header of the column the question is about (\`Status\`,
  \`Capacity (MW)\`, \`Owner(s)\`, \`Start year\`, ...) or one of: duplicate, existence (a unit or
  plant may be missing or may not exist), scope (how units are grouped), capacity-threshold,
  identity (which unit a source means), attribution (who the owner is), conversion-link, location,
  source (a dead or wrong link), validation (the answer to a **[Validation report]** task that names
  no field; add \`"checks": [7]\`), other. When the question is about a specific value, put it in
  \`proposed_value\` as {column: value}; never in \`findings\`.
- A \`qa\` record has four person-facing parts. \`question\`: one sentence that ends with "?", under about 120 characters, specific to the record. \`finding\`: one to three sentences on what the sources say. \`recommendation\`: one or two sentences, an instruction the reviewer can act on (leave as is, change X to Y, merge with Z, ask the PM, cancel); never "the reviewer should decide". \`note\`: everything else, including what you could not reach and why.
- \`monitor\` is the watch list. \`monitor_kind\` is existing_plant (a possible change or expansion at
  a plant in the brief; set \`gem_unit_id\` or \`gem_plant_id\`) or new_to_tracker (a plant GEM does
  not have). \`monitor_reason\` says in one sentence why it is not an edit yet; \`recheck_by\` is
  YYYY-MM. **A new unit or plant GEM lacks is an add, not a watch item, as soon as one verified
  source names it, places it in the scope and gives a capacity at the threshold, a unit count, or
  no capacity at all** (the manual adds a plant with a blank capacity and removes it later if it
  proves small). A missing start year, owner, turbine model or exact point never holds an add
  back; leave the field blank and say in \`notes\` what was not found. A planning document, a
  grid-operator queue entry or a press report means status announced; a permit application, land,
  financing, a prior-approval docket or a signed interconnection agreement means pre-construction.
  A watch item for something GEM lacks therefore carries \`watch_case\`, one of: no_generation (no
  generating unit named yet), under_threshold (every unit under the bar and not an engine or
  aeroderivative set that sums to it), drive_or_storage (generator vs mechanical drive, or thermal
  vs storage, unresolved), duplicate_check (it may be a unit GEM already has; prefer a \`qa\`
  question), not_committed (a plan studies it only as an option), other_scope (another state or country),
  unverified (nothing passed the verifier yet). In every grid operator's queue, search for another source first; interconnection.fyi repeats the queue and
  is not one. A request with no other source is still an add at announced when it is active, at the threshold and
  not a duplicate, whoever filed it: record \`queue_ids\`, and say in researcher_notes that the queue is the only
  source. The review page puts a red tag on it. A data center is not a watch case: a gas or diesel
  plant at a data center, routine power or a backup engine fleet, is an add when the summed
  nameplate reaches ${THRESHOLD_MW} MW (capacity blank when unknown), with \`"checks": [39]\`.
- \`source_log\` lists every URL you tried, including failures, with outcome verified, failed,
  blocked, dead or not relevant.

Then return ${multi ? 'one summary object per plant in `plants`' : 'a short JSON summary'}: plant_id,
units_reported, fields_found, fields_not_found, urls_verified, shard_written (true only if the file
is on disk, parses, and has meta.done true), problems (one plain sentence, or "none"). The shard
file is the deliverable, not your message.`
}

const SUMMARY_PROPS = {
  plant_id: { type: 'string' },
  units_reported: { type: 'integer' },
  fields_found: { type: 'integer' },
  fields_not_found: { type: 'integer' },
  urls_verified: { type: 'integer' },
  shard_written: { type: 'boolean' },
  problems: { type: 'string' },
}
const SUMMARY_SCHEMA = {
  type: 'object',
  properties: SUMMARY_PROPS,
  required: Object.keys(SUMMARY_PROPS),
}
// a multi-plant group returns one summary per plant
const GROUP_SCHEMA = {
  type: 'object',
  properties: { plants: { type: 'array', items: SUMMARY_SCHEMA } },
  required: ['plants'],
}

phase('Research')
log(`Scope sweep: ${PLACE} (${TAG}), ${MODE} mode, ${IDS.length} plants in ${GROUPS.length} agent(s), model ${MODEL}.`)
const results = await parallel(GROUPS.map(group => () =>
  agent(contractFor(group), {
    label: `research:${TAG}:${group.join('+')}`,
    phase: 'Research',
    agentType: 'general-purpose',
    model: MODEL,
    schema: group.length > 1 ? GROUP_SCHEMA : SUMMARY_SCHEMA,
  })
))

const summaries = []
results.forEach((r, i) => {
  if (!r) {
    GROUPS[i].forEach(id => summaries.push({ plant_id: id, shard_written: false, problems: 'agent returned nothing (skipped or failed)' }))
    return
  }
  if (GROUPS[i].length === 1) summaries.push({ ...(Array.isArray(r.plants) ? r.plants[0] : r), plant_id: GROUPS[i][0] })
  else summaries.push(...(r.plants || []))
})
// counted by plant ID, so a mislabeled or missing per-plant summary shows up as not written
const missing = IDS.filter(id => !summaries.some(s => s && s.plant_id === id && s.shard_written))
const written = IDS.length - missing.length
log(`Research done: ${written}/${IDS.length} shards reported written in ${BATCH}/shards/.${missing.length ? ' Not written: ' + missing.join(', ') + '.' : ''} Next: assemble_state.py, then state_gate.py.`)
return { where: WHERE, place: PLACE, mode: MODE, plants: IDS.length, shards_written: written, summaries }
