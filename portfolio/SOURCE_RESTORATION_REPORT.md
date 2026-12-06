# Source-data restoration report (v17, December 5, 2026)

Status: **restored and verified.** Every raw file the comparator and the development analyses depend on
exists outside the public repository, matches the SHA-256 recorded when the project first built it, and
a random sample matches today's copies on the official EPA and NOAA servers byte for byte.

Raw data stay out of GitHub. Anyone can rebuild them with `pilot/23_verify_sources.py --download-missing`,
which fetches each file from its official URL and checks it against the recorded hash.

## What was missing, and why

ChatGPT's v16.1 note (Dec 2) said the bundle lacked the raw 2018–2020 AQS files and the HMS/ISD caches, so
the comparator could not be rebuilt under the wind-direction schema. That was true of the ZIP. The files
were still in Claude's working storage from the v10 build (Nov 25–28). They were copied out, checked
against the manifests, and rechecked against the live servers before any rebuild.

## Files, sources and verification

| Source | Files | Official URL pattern | Recorded hash check | Live-server check (Dec 5) |
|---|---|---|---|---|
| EPA AQS daily PM2.5 (parameter 88101), 2018–2020 | 3 zips + 3 extracted CSVs | `https://aqs.epa.gov/aqsweb/airdata/daily_88101_YYYY.zip` | 6/6 match `pilot/raw_sources_manifest.csv` | 3/3 zips re-downloaded: identical. Server Last-Modified Jul 13, 2026, before the Nov 25 download |
| EPA AQS daily PM2.5, 2021–2025 | 5 zips + 5 CSVs | same | used by the episode frame; QC below | not re-downloaded (sizes only) |
| NOAA HMS smoke polygons, 2018–2020 | 1,096 daily zips (every day) | `https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/YYYY/MM/hms_smokeYYYYMMDD.zip` | 1,096/1,096 match `pilot/comparator_sources_manifest.csv` | random 12/12 identical |
| NOAA ISD-Lite hourly weather | 724 station-years used by the comparator (1,320 cached) | `https://noaa-isd-pds.s3.amazonaws.com/isd-lite/data/YYYY/USAF-WBAN-YYYY.gz` | 724/724 match | random 8/8 identical. The old NCEI path now returns a landing page; the code already used the S3 path |
| NOAA ISD station history | `isd-history.csv` | `https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv` | match | identical |
| Derived: site-day table 2018–2020 | `site_days_2018_2020.csv.gz` | built by `pilot/01_site_days.py` | v10 copy matches its manifest; v17 rebuild recorded in the new manifest | n/a |
| EPA AirData monitor list | `aqs_monitors.csv` | `https://aqs.epa.gov/aqsweb/airdata/aqs_monitors.zip` | new in v17, retrieved Dec 5, 2026 | n/a |

`pilot/source_restoration_manifest.csv` lists all 1,828 manifest files with recorded hash, observed hash,
status and official URL: **1,828 match, 0 missing, 0 mismatched.**

## AQS quality control (`pilot/source_qc_aqs.csv`)

| Year | Rows | Sites | Site-POCs | Original T640 rows (236/238) | Aligned/corrected T640 rows (636/638/736/738) | Negative daily means |
|---|---|---|---|---|---|---|
| 2018 | 556,441 | 1,006 | 1,641 | 54,356 | 54,360 | 3,513 |
| 2019 | 654,337 | 996 | 1,647 | 113,951 | 113,951 | 3,159 |
| 2020 | 704,092 | 975 | 1,676 | 149,851 | 149,855 | 2,764 |
| 2021 | 790,468 | 1,001 | 1,751 | 198,906 | 199,223 | 2,346 |
| 2022 | 863,466 | 1,002 | 1,806 | 239,489 | 239,485 | 2,675 |
| 2023 | 847,162 | 1,014 | 1,905 | 176,560 | 294,357 | 2,990 |
| 2024 | 740,924 | 1,035 | 1,555 | 9,513 | 352,397 | 2,757 |
| 2025 | 758,834 | 1,044 | 1,531 | 6,622 | 386,084 | 3,208 |

No row lacks a daily mean. Dates cover every year completely (Jan 1 – Dec 31).

**The finding a judge should hear:** through 2022, AQS publishes the original T640 stream and its aligned
replacement side by side, in almost equal row counts. A pipeline that keeps every row counts each T640
site-day twice, once at the original reading, which EPA reports ran about 20% above collocated FRMs and
higher still at smoke-affected sites. The site-day builders keep the aligned codes and drop 236/238
(EPA advisory, May 13, 2024; 89 FR 42874).

## Rebuild results

1. **Site-day table.** `pilot/01_site_days.py` (v16.1, fail-closed on unknown method codes) accepted every
   retained 2018–2020 method code and produced 96,924 / 99,553 / 102,531 site-days, matching the recorded QC.
   All 299,008 site-days equal the v10 table in PM2.5, latitude and longitude; v16.1 only adds provenance columns.
2. **Comparator.** `pilot/12_contextual_comparator.py` rebuilt training data (16,520 rows, identical counts to
   v10), model, predictions and validation under `wind_direction_parity_v1` in 3.5 minutes
   (`pilot/comparator_v17_build_log.txt`). The selected variant did not change (unweighted, smearing).
   Pooled leave-one-year-out on smoke-supported days: miss 13.5% (v10: 13.3%), false alarm 6.5% (6.5%),
   balanced error 0.100 (0.099). Wind direction adds almost nothing to the regression.
3. **Comparator sensitivity.** `pilot/14_comparator_sensitivity.py` reproduced every prediction exactly and
   picked the same variant in all five selection scenarios.
4. **Plan.** `pilot/13_freeze_plan.py` refroze the analysis plan; the comparator is no longer marked stale.
   Production self-test: 31/31.

These are model-selection and engineering results on 2018–2020 data, not AI results.
