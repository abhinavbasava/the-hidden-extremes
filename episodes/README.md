# Smoke episode screening and confirmatory registry, v16.1 (Dec 2, 2026)

Screening only. These are algorithmic candidates, not confirmed independent
smoke events, and no AI data has been generated.

## Reproduce from scratch

1. Download EPA AirData daily PM2.5 (parameter 88101) for 2018-2025 from
   https://aqs.epa.gov/aqsweb/airdata/download_files.html (`daily_88101_<year>.zip`) and unzip.
2. `python 01_site_days.py daily_88101_2018.csv ... daily_88101_2025.csv site_days.csv.gz`
   writes POC-day median aggregation, `n_pocs` (and legacy `n_instruments` alias), and `site_days_qc.csv`.
3. **Reference aggregation sensitivity (before protocol freeze)** --
   `python 10_reference_sensitivity.py daily_88101_2018.csv ... daily_88101_2025.csv --out reference_sensitivity`.
   Runs across all 15 project states; compares median-of-POC medians with maximum-POC and non-T640 alternatives,
   counts threshold flips and reports method-class composition. For a designated-primary sensitivity, obtain the
   date-ranged AQS Primary Monitor Periods export and pass `--primary-periods primary_monitor_periods.csv`.
   The script uses the primary POC when present and averages available collocated POC-day values when it is missing.
   See `PRIMARY_MONITOR_PERIODS.md`; do not use lowest POC or POC 1 as a proxy. This is Appendix N-inspired, not
   an official regulatory site record.
4. `python 02_hms_overlay.py site_days.csv.gz hms_cache/ high_with_hms.csv.gz`
   downloads NOAA HMS smoke polygons for the high dates.
5. `python 03_episodes.py high_with_hms.csv.gz episodes.csv site_days_episode.csv.gz`
   builds candidate smoke episodes.
6. `python 04_families.py episodes.csv candidate_smoke_episodes_v2.csv family_sensitivity.csv`
   assigns episode families.
7. `python 05_review_sheet.py candidate_smoke_episodes_v2.csv review_sheet.csv`
   creates the review roster. Each partner fills their own copy in `review_packet/` alone, then runs:
   `python 09_merge_reviews.py review_sheet.csv review_packet/primary_reviewer_A.csv review_packet/primary_reviewer_B.csv merged_review_sheet.csv`.
   This writes the merged sheet, disagreements, category-level kappa for the 52 substantive West candidates,
   separate scope agreement for the four Southeast exclusions, exact merge-target agreement and confusion matrices.
   For each West keep/merge, both reviewers must each supply two distinct source URLs they actually read.
8. `python 06_build_registry.py site_days.csv.gz candidate_smoke_episodes_v2.csv site_days_episode.csv.gz merged_review_sheet.csv hms_cache/ registry/ [--automated] [--max-km 150]`
   builds the reviewed West site-day frame, footprints, neighbors and ceiling flags. It refuses until every review
   decision is filled in, unless `--automated` (a labeled sizing run). The private registry stores exact selected
   neighbor site IDs/distances for target-and-neighbor method auditing; reference values are not committed.
9. `python 07_sample_confirmatory.py registry/ sample/ --cap 15 --seed <seed>`
   creates the stratified sample with inclusion probabilities and design weights. It refuses an unreviewed
   registry unless `--sizing-only`.

Shortcut: `high_with_hms.csv.gz` and `site_days_episode.csv.gz` are included,
so steps 4-6 run without any downloads.

## Sizing runs (v11, automated, BEFORE human review)

`sizing_150km/` and `sizing_200km/` hold the non-private outputs of steps 7-8
on the automated candidates. Under the pilot's neighbor rule (150 km), 17 West
families have a target-eligible high day; at 200 km, 22. Eligible rows at
150 km: 1,278 high non-ceiling, 141 high ceiling (13 families), 1,061 low
non-ceiling, 1,087 low ceiling. Ledger: of 76 target-eligible high days in
dropped 1-2 site groups, 58 (76%) are hidden extremes; of 1,419 in kept
episodes, 141 (10%). These numbers size the decision and the budget; they
are not the confirmatory sample.

## v16.1 (reference and review integrity)

- `01_site_days.py` explicitly calls the grouping unit a POC-day, records POC counts (with `n_instruments` retained
  as a legacy alias), multi-POC site-days and POC-days with multiple method codes.
- `aqs_88101_method_classes.csv` is a dated, fail-closed method-code lookup. Unknown method codes stop the audit;
  273 (Met One OPX 1025) is not grouped with T640, and FDMS is not collapsed into generic "other". The old v15
  target-only CSVs are archived under `pilot/archive/v15_target_only/` and must not be used as v16.1 evidence.
- `10_reference_sensitivity.py` compares median-of-POC medians with maximum-POC and non-T640 alternatives. It now
  also accepts authoritative date-ranged AQS Primary Monitor Periods metadata through `--primary-periods`; the
  normalized input schema and limitations are in `PRIMARY_MONITOR_PERIODS.md`. The daily AirData file alone does
  not include those historical designations. No lowest-POC proxy is permitted.
- `06_build_registry.py` writes private `neighbor_site_ids` and `neighbor_distances_km`. `21_truth_instrument_audit.py`
  classifies targets AND selected neighbors, then reselects a non-T640 neighbor set for an aggregate frame
  sensitivity. 0.75/0.60/0.50 multipliers are stress scenarios, not validated corrections.
- `09_merge_reviews.py` computes kappa only on substantive West candidates; scope-only Southeast exclusions are
  reported separately. It adds exact merge-target agreement and confusion matrices. Each reviewer needs two
  distinct source URLs for every West keep/merge; `06_build_registry.py` rechecks the merged output.
- `08_prompts.py` asks for the actual site-day median of POC-level 24-hour values, and calls masked prompts
  identifier-masked rather than anonymous.
- The regression comparison `arm_b - ctx_reg` is exploratory/unequal-information, not a fair model-class test.
- The scorer reports family-weighted and design-weighted false-alarm prices, low-answer missingness scenarios,
  and SEDI's answered-low denominator explicitly. A repeat-consistent frame direction is descriptive, not a
  significance test or winner declaration.

## v16 (after the Gemini audit)

- `09_merge_reviews.py` writes `<out>_agreement.csv`: observed agreement and Cohen's kappa for the decision (keep,
  exclude, merge) and for surface smoke evidence, computed before disagreements are settled. v16.1 restricts this
  kappa to the 52 substantive West candidates and reports scope exclusions separately. Test:
  `tests/test_merge_kappa.py`; the e2e checks it.
- `07_sample_confirmatory.py` refuses an IDW value in [35.4995, 35.5), where 3-decimal rounding and EPA's one-decimal
  truncation would disagree (none in 2018-2025).
- `review_packet/README.md` lists look-alikes to rule out (winter inversion, dust, fireworks, a single optical
  monitor).

## v15 (after the ChatGPT v14 audit)

- `00_aqs_api_to_csv.py`: converts AQS API daily-data JSON (for 2026, before the published files exist) into
  the `daily_88101_<year>.csv` layout. The API returns one 24-hour row per pollutant standard and spells event
  types differently; the script keeps "PM25 24-hour 2012" (the standard the published files keep), maps
  "No Events" / "Events Included" / "Events Excluded", drops "Concurred Events Excluded" rows and stops on
  anything unknown. Checked against the live API (test account) and the 2020 file on Dec 1, 2026. Test:
  `tests/test_aqs_api.py`. Uses: post-cutoff probe controls and the optional Study 2.
- The v16 target-only audit found 172 of 177 hidden extremes on non-T640 target streams. v16.1 supersedes that
  limited check with method-code-based target AND neighbor classification; run it on the rebuilt registry before
  using the old count as a portfolio claim.

## v14 (after the ChatGPT v13 audit)

- **Frame IDW counts.** `07_sample_confirmatory.py` refuses an eligible row without IDW, writes
  `idw_miss_N` per cell and `cell_idw_miss_rate` per sampled row (IDW rounded to 3 decimals, as in the
  scoring key). The scorer's known-frame estimator uses them.
- **Open-high cap.** `--open-high-cap K` caps high cells that are not ceiling cells separately from
  `--cap`; `--open-high-cap all` takes every eligible high site-day (a census). Ceiling highs are always
  a census. The manifest records the choice.

## v13 (after the ChatGPT v12 audit)

- **Review gate.** `06_build_registry.py` refuses a kept or merged episode
  unless `ground_consistent = yes` (both reviewers) and each reviewer supplies
  two distinct http(s) source links, and needs `reviewer_A_signed` and `reviewer_B_signed`
  ("YYYY-MM-DD INITIALS", a real date, different initials). A link check
  cannot prove a source is true; both partners still read every source.
- **Independent reviews.** `09_merge_reviews.py` (new) merges the two files,
  blanks the decision where the partners disagree, sets `ground_consistent`
  to yes only when both say yes, and refuses a bad row, an impossible date or
  shared initials.
- **Populations never overlap.** A reviewed supplement needs
  `--exclude-registry <primary registry folder>`; site-dates already in the
  primary are dropped, counted in `registry_exclusions.csv` and hash-bound in
  the manifest. The automated overlap is zero at both radii.
- **The sampler refuses before writing** (mixed populations, unreviewed
  registry).
- **Southeast rows.** Four of the 56 review rows (E007, E011, E021, E037) are
  Southeast; the builder keeps West only, so they never enter the registry.

## v12 (after the ChatGPT v11 audit)

- **Review validation (06).** v11 kept only rows marked "include", a word the
  review grammar never uses: a correct review would have dropped every episode
  (Claude's bug; ChatGPT found that typos became exclusions). Now the registry
  refuses the sheet unless the roster equals the eligible candidates exactly;
  every decision is `keep`, `exclude` or `merge_with:<id>` (a `split` is done
  by editing the candidates and rerunning steps 3-5); `reviewer_A` and
  `reviewer_B` each hold a partner's own decision; `agreement` matches them;
  a disagreement has a dated `resolved_note`; every row has a reason and
  `ground_consistent`; kept and merged rows cite `source_urls`; a merge target
  is kept; a changed family has a written reason. Merged episodes take the
  target's ID and family; the manifest lists merges.
- **One config.** Radius, footprint, neighbor minimum, threshold and years come
  from `../pilot/design_config.json`. Overrides (`--max-km`, `--foot-km`,
  `--min-neighbors`) are allowed only with `--automated` (labeled sizing runs).
- **Sampler manifest** records the registry, sample, cells and config hashes
  and the population; the freeze checks this chain.
- **Footprint sensitivity** (`footprint_sensitivity.csv`, 200 km neighbors,
  automated): the footprint leaves the 1,724 eligible high days alone and
  changes the low-day set: 1,321 at 100 km, 2,333 at 150, 3,417 at 200
  (ceiling lows 362, 1,087, 1,891). Low days are a conditional comparison set
  near an event, so false-alarm rates depend on this choice.
- **Localized-extremes supplement (PROPOSED).** `08_supplement_candidates.py`
  lists the West groups the three-site screen dropped for having 1-2 high
  sites with strong plume evidence: 83 candidates (58 single-site) in 59
  families (same 800 km / 3 day rule, IDs S01...). Run 05, 06 (`--population
  supplement`), 07 and the pilot steps on it as a separate run; the scorer
  prints no verdict for it and never pools it with the primary. Automated
  sizing (`supplement_sizing_150km/`, `supplement_sizing_200km/`): 73 and 139
  eligible high days (55 and 93 hidden extremes), 34 and 47 families with a
  high day, 309 and 411 sampled site-days at cap 15 (4,635 and 6,165
  requests). Reviewing a single-site extreme is harder: a local source can
  mimic smoke, so keep one only with independent evidence of wildfire smoke.
- **End-to-end test:** `../pilot/tests/e2e/e2e_confirmatory.py` runs 05-07
  with a merge, an exclusion, an overlapping footprint and the refusals.

## Changes in the v10 rebuild (Nov 28, 2026)

- `01_site_days.py` now drops the original Teledyne T640/T640X streams (method
  codes 236 and 238). AQS keeps both those and their corrected versions
  (736/738) or aligned-at-collection data (636/638) as separate monitor
  records, so before v10 one instrument voted twice in the site-day median
  (found in the ChatGPT v9 audit). It also gives each instrument one vote.
- Rows dropped as original T640/T640X streams: 21,207 (2021), 25,865 (2022),
  17,274 (2023), 2,402 (2024), 1,741 (2025); the fall after 2023 is
  consistent with networks switching to aligned-at-collection codes (636/638). No POC-day had
  two rows after the duration, event and completeness filters. Counts per
  file: `site_days_2021_2025_qc.csv`.
- Effect on 2021-2025: 64,444 site-days changed value (median 0.5 ug/m3),
  1,576 disappeared (mostly 2025 days with only the original stream), and 32
  fell from 35.5-threshold-high to below the line. Eligible candidates went from 59 to 56 and
  families from 29 to 27. Lost: E046 (New Mexico, Jun 8-9, 2021), two July 2021
  Southeast candidates; E043 (Colorado, Aug 2021) shrank to one day. The
  January 2025 Los Angeles candidate is now E028.
- **Episode IDs renumber whenever the data change** (they are assigned by rank).
  The review sheet was regenerated; no review decisions existed yet, so none
  were lost. Treat this version's IDs as frozen for adjudication; if the data
  ever change again, match by region and dates, never by ID.

## Changes from v1

- Eligibility now requires strong plume evidence (at least half of site-days
  under a Medium or Heavy HMS plume) and 3+ sites. Light plumes never qualify
  a candidate on their own. Eligible candidates fell from 70 to 59.
- Winter (any day Nov-Feb) and fireworks (any day Jul 3-6 or Dec 30-Jan 2) are
  review flags, not automatic exclusions.
- The family step is now a script (04) with a sensitivity table, so `family_id`
  is reproducible.
- Added the human review sheet (05).

## Known limits

- HMS plumes can sit aloft, and the densest plume of the day may not cover a
  monitor for its whole 24-hour average. Plume overlap supports smoke; it does
  not prove ground exposure. Each final episode needs written corroboration.
- Several fires feeding one plume over the same region and days count as ONE
  exposure episode.
- QC choices (sample durations kept, exceptional-event rows, 75% completeness,
  median across POC-day summaries) need the maximum-POC and non-T640 sensitivities
  before the protocol freeze. POC is not assumed to be a unique physical instrument.
