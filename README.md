# Antumbra

[![CI](https://github.com/MartinBlomqvistDev/antumbra/actions/workflows/ci.yml/badge.svg)](https://github.com/MartinBlomqvistDev/antumbra/actions/workflows/ci.yml)
[![License: AGPL v3](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)

*Making supervision measurable.*

The antumbra is the outer zone of a half-shadow: the place you stand when
something blocks the light source, far enough back to see a ring around the
edge of what is in the way. That is the project's method. The direct view is
obstructed, so the measurement happens around the edge.

## The question

The Swedish state imposes detailed conditions on large livestock
installations and publishes those conditions freely. The outcome of its own
inspections it discloses in redacted form, to varying degrees depending on
which county administrative board answers.

The responsible agency reports, at the same time, a spread of **51
percentage points** between the county with the lowest and the county with
the highest share of inspections finding deficiencies, and writes in its
own report that the difference cannot be read out of the statistics.

Nobody has measured the gap, and nobody has tested an explanation for it.

## Three layers

**The conditions layer.** 235 environmental permit decisions for large pig
and poultry installations, 2013 to 2026, published by the Swedish Board of
Agriculture, harvested as 236 files under 237 links. 2,359 individual
conditions have been read out of the 180 files whose conditions section can be
located, and every one of the 160 permits that carries conditions is among
them. That is the whole population, and no sample was drawn.

**The openness layer.** Three freedom-of-information requests sent the same
morning, A and B identically worded to all 21 county administrative boards
and C to the Board of Agriculture, each handled under a protocol written in
advance: the same narrowing when a fee is raised, the same request for an
appealable decision, the same deadlines.
A concerns free-standing inspection reports, where appellate case law has
accepted redaction. B concerns injunction decisions with annexes, where the
secrecy provision does not apply to decisions. The contrast between A and B
is the measurement. C is a register question to the Board of Agriculture
about the split between announced and unannounced inspections, which has
never been published. Every event is logged with a verified timestamp in
`data/protokoll_logg.jsonl`, and every received file is recorded with its
sha256 in an append-only manifest; the documents themselves contain
personal data and are never committed.

**The comparison layer.** 4,690 audit reports from the European
Commission's directorate for health and food audits, 1998 to 2026, 165
countries. The same auditor, the same legal basis, the same report template
for every member state, so comparable by construction. Parsed into 11,999
recommendations with a citation graph resolved to the verbatim paragraph in
95.7 per cent of edges, a dimensional model tested in dbt on BigQuery, and
an 81,292-paragraph corpus. Sweden has 98 reports, 8 of them on animal
welfare.

The corpus was harvested in August 2026 and is a dated snapshot. A scheduled
workflow watches the Commission's index and opens an issue when new reports
appear; 48 had appeared by 2 December 2026, and they are outside every figure above. The
retrieval layer over the corpus was measured on 26 October 2026 and came third
of three behind plain BM25, so the search box it answered is gone and the
service is deleted. The six example answers on /uppslag stay, and the figures
that removed the box are published beside them.

## What the measurement found

Every authority received its own figures on 2 October 2026 and had three weeks
to reply before anything was published. None disputed a figure. The register
table on the Sweden page was added after that and was not in those packets,
which the method page states.

**Three pre-registered conditions fell, and the failures stand first.** The
field half of the redaction measure cannot be computed over running prose, and
ADR-0017 replaced it on 17 August 2026 with a measure of covered content. That
measure returned a null result. The within-county half of the pre-registered
hypothesis needs the notice field crossed with the deficiency field. That
extract was not released. The pre-written null-result text asserts the outcome
of a test that was never run, so it is struck. The test across counties does
not separate a weak positive correlation from none. A replacement for the
within-county half, pre-registered in the twelfth application note, is
reported below.

**Inspection reports are redacted nearly three times as often as decisions.**
109 of the 170 documents released as inspection reports with annexes carry
at least one redaction, 64.1 per cent, across 17 authorities. In class B, 32 of
140 documents released as injunction decisions with annexes carry one, 22.9 per
cent, across 18 authorities. The direction is the expected one:
case law has accepted redaction in free-standing inspection reports, and the
secrecy provision does not reach decisions. No claim about lawfulness follows
from the class B figure, for the reason given under the unsettled law below.

**Within the same authority the two classes come apart.** For the 17 counties
that delivered in both, the median difference is 55.9 percentage points in the
share of redacted documents and 1.95 percentage points in redacted area. Two
counties, Blekinge and Dalarna, redact a larger share of their class B
documents than of their class A documents, and no county redacts a larger area
in class B. Both exceptions are named beside the median.

**In one county the same cases sit in both classes.** Six counties put their
own case numbers in the file names in both classes, and in one of them,
Västernorrland, 20 cases appear in both. All 20 inspection reports are
redacted. None of the 20 class B documents from those same cases carries one. The
authority, the period and the cases are the same there, and what differs is the
legal status of the document. The comparison cannot be repeated elsewhere,
because 177 of the 310 files carry no case number in the name.

**The order between counties mostly does not hold.** Ranked by share of
redacted documents, the measure separates 39 of 136 county pairs in class A and
28 of 153 in class B. Everywhere else the Wilson intervals overlap, and the
measurement does not say which county redacts more. That is why the ranking on
the site carries an interval on every row.

**No fee was paid anywhere in the collection.** Where a fee remained after the
protocol's narrowing, the copies were declined. Three counties ended there.
They carry response time and fee data, and no redaction figures. The site
names that reason on every panel where their figures are missing.

**The cross-tabulation in the register question was refused.** Request C asked
the Board of Agriculture for inspections per county, year and species, split by
notice status, by inspection type and by whether a deficiency was found. The
split by notice status, which had never been published, was delivered as 336
reports after the Board had first said it could not be produced per county. The
cross between notice status and deficiency was refused as beyond routine
measures, and the Administrative Court of Appeal in Jönköping rejected the
appeal on 19 November 2026, case 3339-26. What was released is published on
the site as a
table per county, species and year, with the pre-registered test beside it.

**The unannounced share mostly tracks the mix of inspections.** Across the 21
counties the share of unannounced cattle inspections follows the share of
inspections outside routine, at a rank correlation of 0.796 in 2024 and 0.865
in 2025. Every report in the first extract covers all inspection types, so the
share cannot be read
as how often a county chooses to arrive unannounced, and the pre-registered
test across counties says little about what an unannounced routine inspection finds. The
share among routine inspections could at first only be given as a range. This
reading was not pre-registered and is reported as exploratory.

**The routine share is now an exact count.** In 84 reports the Board released
on 8 December 2026, after a request pre-registered on 26 November, 11.7 per
cent of 1,494 routine cattle inspections were unannounced in 2024 and 14.0 per
cent of 2,002 in 2025. Across all inspection types the shares were 35.6 and
33.0 per cent. The share lies inside the range calculated before the delivery
in 40 of 42 counties and years. Article 9(4) of Regulation (EU) 2017/625 reads:
"Official controls shall be performed without prior notice, except where such
notice is necessary and duly justified for the official control to be carried
out." The reports do not show the reasons for any notice. The share therefore
does not measure whether notice was justified.

**The within-county comparison gave support for the unannounced hypothesis.**
For routine inspections of cattle in 2024 and 2025, the share of No answers
among assessed checkpoints was on average higher at unannounced inspections
than at pre-announced inspections in the same county and year. The difference
was 4.77 percentage points. The share of No answers at pre-announced
inspections was 3.43 percent. The basis was 370 unannounced and 2,436
pre-announced inspections in 17 of 21 counties. The one-sided p-value was
0.0000 (2 of 131,072 patterns).

The comparison does not show what notice status itself does. Whether an
inspection is announced is decided per inspection. The reasons are not visible
in the reports. The measure counts answers per checkpoint. It replaces the
measure pre-registered in August 2026: the share of inspections with
deficiencies. That share cannot be computed from the reports. The group
Normalkontroll covers seven inspection types, which the reports do not
separate.

Both levels are weighted. Each county and year is weighted by the product of
its pre-announced and unannounced inspection counts, divided by their sum.
With those weights, the share of No answers among assessed checkpoints at
unannounced inspections was 8.20 percent. The test flips the sign of a
county's whole contribution, both years together. It counts through every
pattern of signs. The p-value is the share of patterns that reach at least the
observed value. The smallest difference that would have given support was
2.46 percentage points. The difference was positive in 16 of the 17 counties.

The twelfth application note in `docs/BEGARANMALL.md` pre-registered the
comparison before the answers in the reports were read. Stockholm's two tables
for pre-announced inspections are the exception. They were printed in full on
10 December 2026, as the note records. Stockholm is not part of the main test.
The comparison cannot separate notice status from other explanations. The note
listed them in advance:

- how inspections are selected within the group
- earlier deficiencies, which can lead to unannounced visits
- the mix of inspection types within the group
- the make-up of the herd
- a keeper or records missing at an unannounced visit
- the practice of individual inspectors
- the season
- how far in advance notice was given
- deficiencies recorded only under Övrigt
- an inspection with many No answers weighing as much as many inspections
  with one

The answers per checkpoint and the difference per county and year are in the
dataset. The secondary tests, the sensitivity checks and the gates are in
`docs/VERIFIERAT.md`.

## From figure to source

Every number the project publishes carries its chain: aggregate to rows,
rows to verbatim paragraphs, paragraphs to documents with checksums. The
website under `web/` renders that chain as the interface, the HTTP service
in `src/webapi.py` enforced it while it ran, and the export step
refuses to write anything the cloud model and a local recomputation do not
agree on.

## Method

- **The subject is the state.** Neither the animals nor the keeper is. The
  project contains no evaluative sentence about animal husbandry.
- **Never characterise, always quote.** The authority's own words, verbatim.
- **Baseline first.** The trivial explanation runs before the interesting
  one.
- **Pre-registration.** Hypotheses and the analysis plan are timestamped in
  the repository before the data is read. For the 43 requests that was before
  collection. An application note written after a delivery lists what had
  been seen.
- **Null results are published on top.** If the hypothesis fails, that is
  the result.
- **Compare conditions only within Sweden**, where the system is one.
  Compare control regimes between countries through DG SANTE, which is
  built to be compared.
- **No personal data is published.** Aggregated by county and legal person.
- **AI assistance is declared, dated, in ADR-0014.** A language model is an
  instrument here and is cited as a source nowhere; every published figure
  traces to a
  source document.

## What the measurement cannot show

Stated here in the running text, because it governs how the results may be
read.

**The conditions layer is not national.** Five of twelve permit divisions
carry 208 of the 237 links. Two have zero. Conclusions about
conditions hold for the pig and poultry belt, and stop at its edge.

**72 of the 236 permit files carried no text layer** and were read with OCR
in Swedish. OCR text segments worse than a text layer, so the two sources are
reported apart and never pooled into a headline; the difference is measured
against the documents that have a text layer, and nothing about it is
assumed.

**Validity dates are partly proxies.** A permit is replaced only when the
new one is taken into use, and that date sits with the supervisory
authority, which is where the decisions do not record it. Decision dates are
used as proxies, the
error always points the same way, and every row carries its own date
source.

**The register extract counts animal keepers.** A control is what it does not
count. The row level
extract behind the recomputed deficiency spread carries one row per animal
keeper at a control, so a control with two keepers appears twice. The authority
stated this on 24 August 2026, and the file carries four columns and no
identifier, so the duplicates cannot be located and the rows cannot be collapsed.
Every figure taken from it is a figure over keeper rows, and the share over rows
equals the share over controls only where duplicated keepers carry the same
deficiency flag.

**The deficiency flag is not split by species.** Documents are assigned to an
animal by counting terms, and that assignment was checked against eighteen
hand-read documents on 25 August 2026 without a single wrong animal. The
deficiency field, however, sits on the control. The animal is not where it
sits, and one of
the eighteen records its faults in the horse facilities of a holding that also
keeps birds. A deficiency share computed per species can therefore carry a fault
found in an animal outside the three the project measures.

**The pre-registered field measure could not be computed.** Redaction was
pre-registered as masked area plus masked fields. The documents are running
prose and carry no fields, so the field half was replaced on 17 August 2026 by
a measure of covered content, decided in ADR-0017. Its outcome is a null: no
document hides body text under a light covering. Of the 494 hidden
characters, 236 are a page header under the authority's own white box. The
other 258 sit in the OCR layer of three Norrbotten documents, beneath the page
image, so the measure counts them as hidden. One of the three is flagged for
that reason, though nothing in it is masked.

**The area measure points the wrong way for one redaction technique.** Where
the text under the blacking has been removed, the area measures how the boxes
were drawn, and says nothing about how much is held back; for that technique
the character
count is the better measure. The limit belongs to the pre-registered area
figure and is to be read beside it.

**Within counties, the deficiency share cannot be split by notice status.** The
plan asks both for the correlation across counties and for the difference in
deficiency share between unannounced and announced inspections within county,
species and inspection type. Across counties, the test does not separate a
weak positive correlation from none. Within counties, the difference needs the
notice field crossed with the deficiency field. That extract was not released.
A null-result text written in advance asserts the outcome of a test that was
never made. It was struck in August 2026 and is not reproduced. On 8 December
2026 the Board delivered reports that sum the answers per checkpoint without
tying any answer to an inspection. A comparison within counties was therefore
made with the share of No answers, for routine inspections of cattle and
without a split by inspection type. Its outcome is reported above.

**The law on redaction is unsettled.** The appellate courts have ruled in
different directions and the Supreme Administrative Court has not decided
the question. Differences between authorities are therefore not in
themselves evidence of misapplied law.

**Observational data cannot separate all explanations.** Risk-based
selection, species mix, inspection-type mix and registration practice can
each produce the same pattern as the tested hypothesis. They are reported
as unresolved confounding.

**Installations below the threshold are not in the conditions layer.** The
IED boundary sits at 40,000 poultry, 2,000 fattening pigs or 750 sows, and
smaller installations have no published permits to compare against.

## Reproduce

Requires Python 3.12. The DG SANTE harvest uses only the standard library;
`pydantic` carries the data contracts.

```bash
pip install -e ".[dev]"
python pipeline/01_harvest_index.py        # one search per year, 1998 to 2027
python pipeline/02_harvest_details.py      # one detail page per audit
python pipeline/03_download_reports.py     # EU-27, English reports and annexes
python pipeline/04_build_manifest.py       # sha256 and source link per file
python pipeline/05_classify_annexes.py     # annexes classed on their own words
python pipeline/06_ocr_annexes.py          # OCR where scanned
python pipeline/07_parse_recommendations.py  # recommendations and citation edges
python pipeline/08_parse_paragraphs.py     # the cited paragraphs, graph nodes
python pipeline/09_link_action_plans.py    # member state commitments linked back
python pipeline/10_build_warehouse.py      # the star schema in Parquet
python pipeline/11_build_dashboard.py      # docs/dashboard.html
python pipeline/12_load_bigquery.py --dry-run  # shows what would be loaded
python pipeline/13_hash_deliveries.py      # sha256 over received Swedish documents
python pipeline/14_embed_paragraphs.py     # local embeddings for retrieval
python pipeline/15_export_web_data.py      # the site's data, verified twice
python pipeline/16_bake_examples.py        # example answers via the live code path
python pipeline/17_package_hf_dataset.py   # the corpus packaged for Hugging Face
python pipeline/18_analyse_masking.py      # redaction kind per received document
python pipeline/19_ocr_deliveries.py       # Swedish OCR over the scanned deliveries
python pipeline/20_extract_species.py      # which animals each document concerns
python pipeline/21_contrast_within_species.py  # class A against B, within species
python pipeline/22_deficiency_gap.py       # the spread between counties, recomputed
python pipeline/23_download_permits.py     # the permit decisions, named by hash
python pipeline/24_condition_baseline.py   # are the conditions standard text?
python pipeline/25_ocr_permits.py          # Swedish OCR over the scanned permits
python pipeline/26_hidden_text.py          # text covered by something that is not black
python pipeline/27_parse_announced.py      # announced or not, per county and year
python pipeline/28_unannounced_hypothesis.py  # the pre-registered hypothesis
python pipeline/54_inspection_mix.py       # the mix behind the unannounced share
python pipeline/55_routine_notice.py       # the routine reports against the range
python pipeline/56_within_county_notice.py # notice within county, registered before it runs
python pipeline/29_check_grounds.py        # is the register of cited grounds closed?
python pipeline/30_draw_species_sample.py  # the blind sample the species rule is checked against
python pipeline/31_permit_decision_types.py   # what the publisher calls each permit decision
python pipeline/32_check_condition_coverage.py # does every decision carry the conditions it should?
python pipeline/33_condition_register.py      # the conditions themselves, verbatim, with their headings
python pipeline/34_verify_conditions.py       # check 3: read the register back against a second extractor
python pipeline/35_condition_types.py         # every heading placed by hand against the schema's typology
python pipeline/36_build_p12_packets.py       # P12: one packet per authority, out of the registers
python pipeline/37_build_day40_letters.py     # P10's last reminder and P11's question, prepared for day 40
python pipeline/38_condition_type_facit.py    # blind hand-read facit: condition heading against substance
python pipeline/39_verify_broken_text_layer.py  # decisions whose text layer is not a reading of the page, read by OCR
python pipeline/40_build_p12_letters.py       # P12: the packets rendered as the letters that are sent
python pipeline/41_export_sweden_web_data.py  # the Swedish layer for the site, out of the packet functions
python pipeline/42_fee_track_and_release_rate.py  # the fee measure, and P11's release rate as the gap it is
python pipeline/43_annexes_and_pairs.py       # annexes withheld, and the same case in both classes
python pipeline/44_build_correspondence.py    # the correspondence register: Swedish time, the letter's own words, a manifest
python pipeline/45_append_correspondence.py   # a row is screened before it is written: no name, no personal address
python pipeline/46_build_correspondence_row.py  # one row's payload out of a saved raw reply
python pipeline/47_append_standing_autoreply.py  # a repeat of a standing autoreply, as an occurrence on its carrier
python pipeline/48_write_register_progress.py  # the register's figures written into the docs out of the files
python pipeline/49_build_retrieval_eval.py    # the retrieval evaluation set, out of the citation graph
python pipeline/50_measure_retrieval.py       # the retrieval layer measured against that set
python pipeline/51_rerank_retrieval.py        # BM25's candidates reranked by a cross-encoder, and measured
python pipeline/52_build_outgoing_row.py      # one row of the outgoing register out of a sent message
python pipeline/53_check_outgoing.py          # the outgoing register reconciled against the log
```

Two reports are not pipeline steps, because they derive nothing and write
nothing. The first reads the protocol log and prints what each of the 43
requests is waiting for, which side owes the next move, and when it falls due.
The second re-runs the check that the redaction measure's image method rests
on, by pointing it at the born-digital documents where the text method already
holds an answer:

```bash
python src/open_items.py
python src/validate_image_method.py
```

The steps write to `data/`. The slow ones are resumable and skip what is
already fetched. Step 03 downloads 2.2 GB to `pdf/`, which is never
committed. Step 06 needs the Tesseract binary plus `pip install -e
".[ocr]"`, step 10 needs `".[warehouse]"`, steps 14 to 16 need
`".[retrieval]"`, and the HTTP service in `src/webapi.py`, which is no
longer deployed, needs `".[api]"`. The website is a
static Next.js export:

```bash
cd web && npm ci && npm run build
```

Quality gates, the same three CI runs on every push:

```bash
ruff check . && ruff format --check .
pytest
```

The 281 tests carry guarantees beyond ordinary unit testing: the generated
schema module must match its design document, the figures in the
documentation must hold against the data files, no personal data may exist
in the repository, the retrieval layer must refuse paraphrases, false
citations and stale embeddings, and the web export must refuse to write
numbers the cloud marts and a local recomputation disagree on.

## Structure

```
docs/VERIFIERAT.md     verified facts with date and source
docs/BEGARANMALL.md    the three request templates, legal grounds, protocol
docs/VILLKORSSCHEMA.md data contract with rationale and checks
docs/DGSANTE.md        the comparison corpus, structure and volume
docs/WEBB.md           the website plan, in decision form
docs/adr/              dated decisions on scope and method
docs/DATASET.md        the Swedish aggregates as a dataset: files, grain, limits
docs/HF_DATASET.md     the same for the European comparison corpus
dbt/                   staging and marts on top of the star schema
data/                  derived datasets and the public event log
src/                   data contracts, retrieval, the HTTP service
pipeline/              numbered steps, run in order
web/                   the site: Swedish first, an English mirror
tests/                 unit tests and repository invariants
CONTRIBUTING.md        code standard and what is never committed
```

Swedish project prose lives in `docs/`; code, comments and this file are in
English.

## Status

Published 26 October 2026. The Swedish collection is closed: all 43 requests
went out on 3 August 2026 and all 43 reached a final status under the
protocol. Day 40 fell on 28 September, the last two deliveries arrived on day
41, and no fee was paid. Redaction is measured over 310 documents in the two
classes, 170 in class A and 140 in class B. Eighteen of the twenty-one county
administrative boards released documents into the measurement; three declined
the copies once a fee remained after the protocol's narrowing, and they carry
response time and fee data but no redaction figures.

Each of the 22 authorities received its own figures on 2 October with three
weeks to reply, which point P12 of the protocol requires, and the reply period
ended on 23 October. Two authorities replied in substance and their replies
are published verbatim beside their figures; no authority disputed a figure.
Opening this repository is itself publication, which the protocol settles in
its eighth application note, so nothing opened before the period had run.

Four decisions were appealed to the administrative courts of appeal, and the
courts' own letters, with case numbers, stand on the documents page. Three are
decided. The Administrative Court of Appeal in Stockholm
rejected the appeal against Gotland's decision on 23 October 2026 and found no
reason to depart from the county's own assessment. The Administrative Court of
Appeal in Jönköping rejected the appeal against the Board of Agriculture's
refusal in request C on 19 November 2026 and found no reason to question the
Board's statement that the figures cannot be produced with routine measures.
On 7 December 2026 the same court set aside the decision of the County
Administrative Board of Kalmar and referred the case back to the board for a new
examination. The court named information on how animals had been grouped, when
they were let out to pasture, that they had had enough space and that they were
in normal body condition. It wrote that such and similar information must on
average be regarded as harmless. One is undecided. A
pending case does not postpone publication, and no authority is described as
breaking the law: the Supreme Administrative Court has not ruled on the
question.

## License and citation

Code is AGPL-3.0 (see `LICENSE`). Derived datasets in `data/` are CC BY
4.0. Received authority documents are not redistributed at all. To cite the
project, see `CITATION.cff`.

The three surfaces the measurement was published on are this repository, the
site at [antumbraprojektet.se](https://antumbraprojektet.se), and the Swedish
aggregates as a dataset at [MartinBlomqvist/djurskyddstillsyn](https://huggingface.co/datasets/MartinBlomqvist/djurskyddstillsyn), whose card
carries the schema per file and the declared gaps.
