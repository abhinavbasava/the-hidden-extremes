# Data Science & Analytics semifinal practice plan (v18.2, Dec 8, 2026)

## 1. Verified event format

The onsite semifinal is worth 80 of the 230 total points. Teams receive an unfamiliar dataset and have two hours to produce a multi-page PDF containing visualizations and a synopsis of no more than 250 words, including snapshots of the work.

The official 2027–2028 guide permits generative AI tools in the semifinal. TSA does not provide internet access or electricity. A team may bring a hotspot, but its availability is not guaranteed. Bring one laptop and plan to finish without internet or wall power. Do not begin work on the specific competition prompt before the event; all challenge work must be completed onsite.

Before the conference, install and test any software needed for offline work. Ask the advisor/coordinator if uncertain whether a generic template or style file is permitted. Do not bring a prebuilt solution, prompt-specific chart or prepared analysis for the challenge dataset.

## 2. Official scoring criteria and internal readiness targets

| Criterion | Official points | Internal minimum per qualifying blind drill |
|---|---:|---:|
| Conceptualization | 20 | 18 |
| Creativity | 20 | 18 |
| Aesthetics and Artisanship | 10 | 9 |
| Graphical Representations | 20 | 18 |
| Originality | 10 | 9 |
| **Total** | **80** | **76** |

These are team-created readiness thresholds, not TSA cutoffs or a prediction of the judges' scores.

**Readiness gate:** five consecutive fully blind drills must meet every per-criterion minimum, total at least 76/80, finish within 120 minutes, produce a valid PDF with visualization snapshots and a synopsis of no more than 250 words, and have no submission failure or rule violation.

A high total does not compensate for a weak individual criterion.

## 3. Thirty-drill program

Complete 30 distinct timed drills. Use unfamiliar datasets. Do not reuse a dataset for a blind simulation after its prompt has been seen.

| Category | Number | Example datasets / skills |
|---|---:|---|
| Messy data cleaning | 4 | City 311 requests, restaurant inspections, inconsistent public CSVs; missingness, duplicates, types, audit trail |
| Time series | 4 | NOAA daily weather, BTS airline delays, Census retail sales; trends, seasonality, anomalies, baselines |
| Geographic analysis | 4 | EPA AQS, county health rankings, USGS earthquakes; joins, choropleths, rates, spatial scale |
| Multivariate relationships | 4 | College Scorecard, World Bank indicators, OWID energy; confounding, correlation, normalization |
| Business and economics | 4 | BLS employment, FRED, public business datasets; segments, rates, comparison groups |
| Public health and environment | 4 | CDC PLACES, EIA emissions, NOAA storm events; denominators, uncertainty, impact framing |
| Fully blind simulations | 6 | A third person selects an unfamiliar dataset and writes the prompt; neither competitor sees the data beforehand |
| **Total** | **30** | |

Possible public sources:
- Our World in Data: https://github.com/owid/co2-data
- NOAA Climate at a Glance: https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/
- CDC Open Data: https://data.cdc.gov/
- U.S. Census: https://data.census.gov/
- EPA AirData: https://www.epa.gov/outdoor-air-quality-data
- USGS Earthquake Catalog: https://earthquake.usgs.gov/earthquakes/search/
- FRED: https://fred.stlouisfed.org/

## 4. The 120-minute clock

| Minutes | Task | Required output |
|---:|---|---|
| 0–10 | Inspect prompt and dataset | Identify the decision/question, unit of analysis and data limitations |
| 10–25 | Clean and validate | Document types, missingness, duplicates and exclusions |
| 25–45 | Find the strongest defensible insight | One clear claim supported by a denominator and comparison |
| 45–80 | Build visualizations | A small set of readable charts that prove the claim |
| 80–95 | Refine design and interpretation | Titles, units, labels, annotations, uncertainty and source notes |
| 95–105 | Write synopsis | 250 words maximum; answer the prompt and state the evidence |
| 105–120 | Verify and submit | Multi-page PDF, visualization snapshots, synopsis word count and final file check |

Finish with at least five minutes to spare whenever possible. Never trade a valid submission for one more decorative chart.

## 5. Conditions for every drill

- Start from a blank working file.
- Use one laptop on battery power; no wall power.
- Alternate between hotspot-enabled and fully offline drills.
- AI assistance is allowed in the actual semifinal, but practice both AI-assisted and offline workflows.
- Do not rely on an internet lookup to understand a dataset.
- Keep a copy of the dataset, prompt, output PDF and score in `semifinal/drills/`.
- The partner who did not lead the drill scores it using the five official criteria and exemplary descriptions.
- Rotate who leads cleaning, analysis, visualization and synopsis writing.
- Record one specific improvement, not just an overall score.

## 6. Drill log and current status

`semifinal/DRILL_LOG.csv` is currently header-only: **0 of 30 drills completed** as of Dec 8, 2026.

For every drill, record:
- Date and drill number.
- Category and dataset.
- Whether it was blind.
- Whether AI and hotspot were used.
- Grader.
- Score for each of the five criteria.
- Total score and minutes used.
- Whether the format was correct.
- One concrete fix for the next drill.

Do not backfill imagined scores or mark a drill complete without its output and independent grading.

## 7. Preparation cadence

- **Immediately:** complete Drill #1 and save the output and rubric.
- **December–January:** establish a reliable two-hour workflow and correct data-handling errors.
- **February onward:** at least two drills per week, including regular blind simulations.
- **March:** begin requiring five consecutive qualifying blind drills; continue until achieved.
- **April:** repeat full state-level simulations with a third-party grader.
- **After state qualification:** continue unfamiliar-dataset drills, improve speed and practice the exact national submission format.

The project itself does not establish semifinal readiness. Only completed, independently graded drills do.
