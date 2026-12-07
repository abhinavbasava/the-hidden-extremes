# Semifinal practice plan (v12 draft)

The on-site semifinal is worth 80 of 230 points: an unfamiliar dataset, two
hours. Criteria to self-score each drill: Conceptualization 20, Creativity 20,
Aesthetics and artisanship 10, Graphical representations 20, Originality 10
(confirm against the current official guide before relying on these).

## Rules for every drill

- v12 (ChatGPT v11 audit, from the 2027 & 2028 guide; confirm the exact
  wording on the official PDF): the submission is a PDF with a synopsis of at
  most 250 words that includes snapshots of the work; nothing may be built in
  advance. Every drill ends with a valid PDF at least ten minutes before time,
  and a word count of the synopsis.
- Internal target: at least 75 of 80 on a demanding mock rating, every
  drill, by March (a training goal, not a prediction).

- Two hours on a timer, one laptop, starting from a blank file. Prebuilt
  templates or code may be against the rules; ask the coordinator first.
- v16, checked on the 2027 & 2028 guide (Dec 1, 2026): generative AI is
  permitted in the semifinal; TSA provides **no internet and no electricity**
  (teams may bring a hotspot; an extra battery and a power bank are optional);
  the dataset comes on a TSA USB drive or a URL; one laptop. So: run every
  drill on battery power, and once a month with the hotspot off, so the team
  can still finish if the hotspot fails. Install the tools you need offline
  before the trip.
- Rubric weights (verified): Conceptualization, Creativity and Graphical
  representations x2 (20 each); Aesthetics and artisanship, Originality x1
  (10 each).
- Partner switch: the one who did not drive scores the result on the rubric
  form, then both write down the single biggest fix.
- Keep each drill's dataset, output and score in `semifinal/drills/` with the
  date, so improvement is visible in the AI Reflection.

## Twelve drills (one per week from mid-December)

| # | Dataset (open data) | Skill |
|---|---|---|
| 1 | [OWID CO2 and greenhouse gas data](https://github.com/owid/co2-data) | Trends over time, per-capita vs total |
| 2 | [OWID energy data](https://github.com/owid/energy-data) | Comparing countries, shares that add to 100% |
| 3 | [NOAA Climate at a Glance](https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/) | Anomalies and baselines |
| 4 | [CDC open data](https://data.cdc.gov/) (pick one table) | Rates and denominators |
| 5 | [U.S. Census data](https://data.census.gov/) (one county-level table) | Maps and normalization |
| 6 | A housing or tourism table (the last two years' themes) | Multi-source joins |
| 7 | A deliberately messy file (a partner corrupts one) | Cleaning and documenting fixes |
| 8 | Two tables that must be joined | Keys, duplicates, reconciliation |
| 9 | Survey-style categorical data | Categorical comparisons |
| 10 | Transportation or energy time series | Outliers and seasonality |
| 11 | Fully blind: a partner picks any dataset | Story under pressure |
| 12 | Full offline simulation with the official rating form | Competition readiness |

Progression target: December, a complete valid submission in two hours;
January, accurate and clean every time; February-March, strong mock scores
blind; April, state-ready; May-June, national-level visuals and speed.

## v18: the 30-drill program (replaces the twelve-drill minimum)

Twelve drills cannot show mastery. The semifinal is 80 of 230 points, and a team that drops to 60/80 there
loses to a team with a weaker project. Plan: 30 timed drills from Dec 6 to the national upload in May,
at least two a week from February.

| Category | Drills | Example public datasets (pick unfamiliar ones; never reuse) |
|---|---|---|
| Messy data cleaning | 4 | City 311 requests, restaurant inspections, Kaggle "dirty" sets |
| Time series | 4 | NOAA daily weather, BTS airline delays, Census retail sales |
| Geographic | 4 | EPA AQS annual, county health rankings, USGS earthquakes |
| Multivariate relationships | 4 | College Scorecard, World Bank indicators, OWID energy |
| Business and economics | 4 | BLS employment, Yelp open dataset, FRED series |
| Public health and environment | 4 | CDC PLACES, EIA emissions, NOAA storm events |
| Fully blind simulations | 6 | A third person picks the dataset and writes the prompt |

**The clock, every time (120 minutes):** inspect prompt and data 10 · clean and validate 15 · find the one
defensible insight 20 · build visuals 35 · refine design and interpretation 15 · write the synopsis
(≤250 words) 10 · verify, export, submit 15.

**Conditions:** one laptop on battery, no wall power. Alternate drills with and without a hotspot. AI tools
are allowed at the semifinal; practise both an AI-assisted and a fully offline workflow. Bring nothing built
for a specific prompt: work started before the conference can disqualify the entry. Ask TSA in writing
whether generic templates or style files are allowed (question 4 of the coordinator email).

**Grading:** someone other than the author scores each drill on the five semifinal criteria with the
exemplary descriptions from the rating form. Log date, dataset, score per criterion, minutes used, and one
fix in `semifinal/DRILL_LOG.csv`.

**Readiness threshold (v18.1, per criterion):** five consecutive blind drills, each with Conceptualization ≥18/20,
Creativity ≥18/20, Aesthetics ≥9/10, Graphical representations ≥18/20, Originality ≥9/10 and total ≥76/80, with no
format violation (multi-page PDF with visualization snapshots; synopsis ≤250 words) and no submission
failure. Our own targets, not TSA cutoffs. Until then, semifinal readiness is "not met", whatever the project's state.
