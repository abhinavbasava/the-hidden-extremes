# December 15 continuation: reference acquisition, competition benchmark, and decision gates

Status: research-only addition. No model calls, approval, human adjudication, or changes to frozen settings. Sources checked December 15, 2026.

## P0: authoritative primary-monitor periods acquisition

EPA explicitly documents a route to historical assignments, rather than inferring from the POC:
- AQS User Guide (2022 issue 6), AMP500 Extract Site/Monitor Data, Report Options includes PRIMARY MONITOR PERIODS: https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1018NIR.txt (search for AMP500 and PRIMARY MONITOR PERIODS).
- EPA Data Reports lists AMP500 with parameter and geography selection: https://www.epa.gov/aqs/data-reports
- EPA transaction format MO: https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Primary%20Monitor%20Period.html (site, parameter, POC and begin/end dates). POC 1 is not a primary indicator.
- Public AQS API documentation https://aqs.epa.gov/aqsweb/documents/data_api.html does not establish a dedicated date-ranged MO export endpoint. Do not substitute its monitor-level primary indicator for historical periods.
- EPA contact form: https://www.epa.gov/aqs/forms/aqs-contact-us

Request text (not sent):
We are conducting a student research study evaluating reconstruction of withheld daily PM2.5 measurements. Could you provide, or direct us to a public export of, AQS AMP500 Primary Monitor Periods (MO records) for parameter 88101, for U.S. sites with periods overlapping 2018-01-01 through 2025-12-31? We need site identifiers (state/county/site or tribal equivalent), POC, begin date, end date (including open-ended periods), and any applicable record status, preferably as CSV or the original pipe-delimited MO extract. An extract for the western study states is sufficient if nationwide is impractical. Please indicate extraction date and whether dates are inclusive. We also welcome guidance on obtaining a historical combined-site PM2.5 daily record (AMP355 or equivalent) for independent validation. No personal data are needed.

Acceptance test before using the export:
1. Preserve original file, extraction date, selection parameters, source and SHA-256; normalize identifiers without losing leading zeros or tribal codes.
2. Restrict to parameter 88101; validate POC integer and begin/end dates, handling null end dates explicitly. Reject contradictory overlapping periods; report gaps and duplicate rows, never infer an absent primary from POC order.
3. Join on exact site and historical date; distinguish covered with primary measurement, covered without measurement, unknown assignment, and conflicting assignment. For each target and selected neighbor report the fraction with an unambiguous assignment.
4. Implement a sensitivity consistent with the existing proposed primary-period policy; do not claim an official combined record unless the EPA rules and substitution handling are validated. AMP355 is an independent cross-check possibility, not yet retrieved.
5. Compare median-POC reference and primary-period sensitivity on the same common support, then report missing-support counts separately. Rebuild selected neighbors and prompts for a true changed-input sensitivity; do not simply rescore old outputs as if new prompts had been generated.

## P0: method code confirmation and data drift

EPA's August 26, 2024 advisory recommends using codes 636/638 (alignment enabled) and 736/738 (retroactively corrected) rather than original 236/238. Source: https://aqs.epa.gov/aqsweb/airdata/Data_Advisory_PM25_88101_Pregen_Files.pdf ; current code table https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html . This confirms existing project exclusions; it does not establish that the corrected instruments are bias-free.

The EPA About AQS page explains that historical values and metadata can change and that the data mart does not freeze snapshots: https://aqs.epa.gov/aqsweb/documents/about_aqs_data.html . Retain archived bytes and hashes; compare changed rows separately, not just download timestamps.

Required target-and-neighbor audit table: by year and role, counts of candidate/retained/dropped rows per method code; unique site-days; proportion of T640-family measurements; missing/mixed methods; threshold-class flips on common support; missing support; number of affected families; selected-neighbor set changes. Report separate denominators for target rows, neighbor appearances and unique neighbor site-days. Zero unmapped retained codes is a gate. No audit counts were calculated today.

## P0: radius decision, before confirmatory results

December 14 four-radius table is development-only. From 50 to 100 km, eligible coverage rises 26.3 percentage points and smoke-supported USG+ site-days rise from 1045 to 1979 (+934, +89.4%). 100 to 150 km adds 11.2 percentage points and 379 high site-days; 150 to 200 adds 11.3 percentage points and 228 high site-days. These are changes in eligibility, not evidence that a larger radius improves accuracy. Compare on common support and separately characterize added cases. The automated 17/22 family counts at 150/200 remain provisional; 50/100 family sizing must be completed after independent episode adjudication. The 20-family guard is a minimum, not proof of adequate power. Preserve the existing 150 km setting until partners approve an amendment.

500 distinct site-days x five conditions x three repeats = at least 7500 requests. At provisional 658 and 737 targets, 9870 and 11055 requests respectively. Budget approval should be based on measured input/output/thinking tokens from development smoke/throughput runs, not guessed costs. Cap maximum authorized spend and verify restart safety. Do not select model effort or radius on confirmatory AI accuracy.

## New national benchmark leads

TSA Community Exchange archives two 2023 national DSA projects by rank:
https://www.tsace.org/state-conferences-projects/national-tsa-conferences-projects
- Basehor-Linwood (Kansas), second place, Erick Jons and Lane Lamping: https://drive.google.com/drive/folders/16HJShauTarUMWv3CkBWQk2_tuuadrA3X?usp=sharing
- Rock Canyon (Colorado), sixth place, Hana Lee: https://drive.google.com/drive/folders/1TezMpw75BFlWYK_qvdMLs5m4-P2q846S?usp=sharing
The archive is not affiliated with national TSA; verify placements independently. Web opens did not expose files and connected folder listing returned no files. Do not claim recovered or inspected originals. Contact archive or chapters for access; log actual file hashes, page counts, title team IDs, and national result crosswalk if retrieved. Recent podium searches yielded no original 2026 top-three artifacts. NC TSA confirms Reagan third: https://www.nctsa.org/2026-national-conference-press-release.

## Rubric and artifact gate

Checked official TSA updates https://tsaweb.org/Competitions/Competition-Updates and theme https://tsaweb.org/competitions/themes-and-problems; DSA update August 20 points to the current single AI-generated structured dataset requirement. Guide copy https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf pp.147,152,153 confirms 500 rows, top 24 portfolio, six-minute poster, top 12 semifinal, 230 total points. No public clarification of uniqueness or dataset delivery found; maintain stricter 500 distinct site-days pending coordinator reply.

Portfolio results (20), poster supporting info (20), and semifinal conceptualization/creativity/graphical representations (60) total 100/230, or 43.5% of all possible points. These are rubric weights, not predicted scores. Proposed poster visual sequence: single withheld monitor schematic; primary result with interval and denominator; false-alarm and abstention tradeoff; decision implications and limitations. If no evidence of superiority, report that result explicitly and avoid operational health advice based on synthetic estimates. Semifinal practice only with unrelated datasets: 10 minutes inspect, 25 clean, 25 analyze, 35 visualize, 15 write, 10 export/QC = 120 minutes. No pre-starting actual event entry.

## Status integrity

Root PROJECT_STATUS.md retrieved on the Dec14 branch still reports Dec11 state and PR9. Dec14 progress note associates PR11 with v18.3 CI; open PR listing describes PR11 research/portfolio work and PR10/other integration work separately. Reconcile exact head SHA and PR number before asserting current CI or merging. This note leaves root status and protocol untouched. Human reviews, source acquisition, radius approval, live Opus experiment, and final deliverables remain open. 
