# Datasheet for the AI-generated dataset (draft scaffold, v13)

Structure: Gebru et al., "Datasheets for Datasets", *Communications of the ACM*
64(12):86-92, 2021 (doi:10.1145/3458723). Risk vocabulary: NIST AI 600-1,
*Generative AI Profile* of the AI Risk Management Framework, July 2024
(doi:10.6028/NIST.AI.600-1). ChatGPT suggested both in its v12 audit.

This file lists the facts the code can vouch for. The portfolio text must be
written by Abhinav and Pratyush in their own words. Items marked PENDING do
not exist yet; never fill them with expected values.

## Motivation

- Purpose: test whether a general-purpose generative model can reconstruct
  withheld study-defined EPA AQS PM2.5 site-day summaries during wildfire smoke, above all the
  "hidden extremes" (35.5-threshold-high site-day medians where every selected neighboring
  site-day summary reads below 35.5 µg/m³, so positive-weight IDW cannot reach the threshold).
- Creators: Abhinav Basava and Pratyush, Panther Creek High School, for TSA
  Data Science and Analytics 2026-27. No funding.

## Composition

- One row per withheld site-day x information condition x repeat
  (`generations.csv`). Pilot: 50 targets x 5 conditions x 3 repeats = 750 rows.
  Confirmatory: PENDING (sizing before review: 737 targets and 11,055 requests
  at 200 km with cap 15; 658 and 9,870 at 150 km).
- Each row holds the model's estimate (`ai_pm25_ug_m3`), the unedited text
  answer and provenance (see `DATA_DICTIONARY_DRAFT.md`).
- The study-defined EPA AQS reference summaries sit in a separate scoring key the model never sees.
- Population: West, 2021-2025, site-days inside human-reviewed wildfire-smoke
  episodes under a Medium or Heavy NOAA HMS plume, with 3-5 neighboring
  monitors. Stratified by high/low and ceiling/open; ceiling highs in full.
- Not included: other regions (the Southeast rows in the review are out of
  scope), Light-plume days, monitors with fewer than 3 neighbors, the
  original T640/T640X streams (EPA methods 236/238).

## Collection process

- Inputs: EPA AQS daily PM2.5 (parameter 88101), NOAA HMS smoke polygons,
  NOAA ISD-Lite hourly weather. Each source file's SHA-256 is in
  `pilot/raw_sources_manifest.csv` and `pilot/sources_manifest.csv`.
- Generation: one exact model ID, fixed settings, no tools or browsing,
  random request order, three repeats. Model, settings and dates: PENDING
  (proposed: `claude-haiku-5-5`, temperature omitted, after a five-request
  smoke test).
- Who decided what was a smoke event: both partners, independently, then
  reconciled in writing (`episodes/review_packet/`).

## Preprocessing

- An answer counts only if it is a JSON number at or above 0. Text such as
  "35", true/false and prose are kept as non-parsing answers, never repaired
  or retried. The analysis uses the median of at least two valid repeats.
- Missing answers are reported per condition, never silently dropped.

## Uses

- Intended: a measured comparison of AI estimates with EPA readings,
  inverse-distance weighting and a contextual regression, for this reviewed
  set of smoke events.
- Not intended: public health alerts, regulatory decisions, replacement of
  monitors, or claims about future fires or other regions.

## NIST AI 600-1 risks to discuss in the AI Reflection

- Confabulation: a fluent number can still be invented. The study measures
  how often, against EPA readings.
- Information integrity and provenance: every input, prompt and answer is
  hashed; the answer key is never shown to the model.
- Validity and limits: results describe these events, this model version
  and these settings only.

## Distribution and maintenance

- Code and non-private outputs: the team's GitHub repository. EPA reference
  values and the sampled registry stay private until the results are final.
- Contact: the two authors. Errata go in `CHANGELOG.md`.
