# Smoke episode screening and confirmatory registry, v11 (Nov 29, 2026)

Screening only. These are algorithmic candidates, not confirmed independent
smoke events, and no AI data has been generated.

## Reproduce from scratch

1. Download EPA AirData daily PM2.5 (parameter 88101) for 2021, 2022, 2023,
   2024, 2025 from https://aqs.epa.gov/aqsweb/airdata/download_files.html
   (`daily_88101_<year>.zip`) and unzip.
2. `python 01_site_days.py daily_88101_2021.csv ... daily_88101_2025.csv site_days.csv.gz`
   Expected: 592,273 site-days, 430 sites (v10; also writes `site_days_qc.csv`).
3. `python 02_hms_overlay.py site_days.csv.gz hms_cache/ high_with_hms.csv.gz`
   Downloads NOAA HMS smoke polygons for the 755 high dates. Expected: 4,107 high
   site-days; plume density 0/1/2/3 = 1,478/351/572/1,706.
4. `python 03_episodes.py high_with_hms.csv.gz episodes.csv site_days_episode.csv.gz`
   Expected: 545 candidates, 56 eligible.
5. `python 04_families.py episodes.csv candidate_smoke_episodes_v2.csv family_sensitivity.csv`
   Expected: 27 families under the primary 800 km / 3 day rule.
6. `python 05_review_sheet.py candidate_smoke_episodes_v2.csv review_sheet.csv`

7. `python 06_build_registry.py site_days.csv.gz candidate_smoke_episodes_v2.csv site_days_episode.csv.gz review_sheet.csv hms_cache/ registry/ [--automated] [--max-km 150]`
   (v11, PROPOSED) Every West site-day inside a kept episode's footprint
   (within 150 km of a same-day episode high), high or below the line, with
   plume density, neighbors, and the ceiling flag. Refuses until every review
   decision is filled in, unless `--automated` (a labeled sizing run). Also
   writes the exclusion ledger. `PRIVATE_registry.csv.gz` holds reference
   values and is not committed.
8. `python 07_sample_confirmatory.py registry/ sample/ --cap 15 --seed <seed>`
   (v11, PROPOSED) Stratified sample per family x high/low x ceiling, ceiling
   highs in full, with inclusion probabilities and design weights. Adapted
   from ChatGPT's v10 scaffold. Refuses an unreviewed registry unless
   `--sizing-only`. Tests: `python -m pytest tests`.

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
  fell from USG+ to below the line. Eligible candidates went from 59 to 56 and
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
  median across instruments) need sensitivity checks before the protocol freeze.
