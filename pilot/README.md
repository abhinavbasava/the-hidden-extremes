# Pilot, v9 (Nov 26, 2026)

Engineering pilot on 50 site-days from **2020**, kept out of the 2021-2025
confirmatory data. Pilot numbers never enter the final analysis, and nobody
changes the hypothesis because of them. A null pilot is fine; its job is to
find code and prompt problems.

Terminology: 35.5 ug/m3 is where the 24-hour PM2.5 AQI enters "Unhealthy for
Sensitive Groups." Days at or above it are **USG+ days**. "Hazardous" is a
different AQI category (225.5 and up); never use it for this threshold.

## Run it

```
python 01_site_days.py daily_88101_2020.csv site_days_2020.csv.gz      # 102,534 site-days, 356 sites
python 06_pilot_sample.py site_days_2020.csv.gz pilot_targets.csv       # 50 targets, 28 clusters
python 07_context.py pilot_targets.csv site_days_2020.csv.gz isd-history.csv cache/ . \
       daily_88101_2020.zip daily_88101_2020.csv      # inputs, scoring key, FROZEN evaluation manifest
python 08_prompts.py pilot_inputs.csv prompts.jsonl                     # 250 prompts, 5 conditions
python 01_site_days.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv \
       site_days_2018_2020.csv.gz
python 12_contextual_comparator.py site_days_2018_2020.csv.gz isd-history.csv cache/ \
       pilot_inputs.csv . --years 2018 2019 2020 --final-train-years 2018 2019
python 14_comparator_sensitivity.py comparator_training.csv pilot_inputs.csv  # rebuild + sensitivity
python 15_inference_simulation.py ../episodes/candidate_smoke_episodes_v2.csv comparator_training.csv  # picks the interval method
python 13_freeze_plan.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv \
       --comparator comparator_predictions.csv          # bounds + analysis plan + raw hashes, FROZEN
python validate_v5.py .                                                 # preflight
python 11_selftest.py                                                   # 24/24 must pass
python 09_generate.py prompts.jsonl pilot_inputs.csv generations.csv \
       --provider anthropic --model <exact model id> --repeats 3        # 750 AI records, random order
python validate_v5.py . --run generations.csv                           # postflight
python 10_score.py scoring_key.csv generations.csv prompts.jsonl scores.csv \
       --comparator comparator_predictions.csv                          # + scores_failures.csv
```

Order matters: 12, 14 and 13 run BEFORE 09. The scorer refuses to run if the
scoring key, the analysis plan or the comparator predictions changed after
they were frozen; `raw_sources_manifest.csv` hashes the original EPA archives. `00_download_sources.py sources_manifest.csv downloads/`
re-downloads every source file and checks its SHA-256
(`comparator_sources_manifest.csv` lists the 1,826 comparator training files).
Keep API keys in environment variables (`ANTHROPIC_API_KEY` or
`OPENAI_API_KEY`), never in a file, the ZIP or a chat. Cost: 750 short
requests, roughly $1-2 on a current mid-tier model.

## Design: 2 x 2 factorial, a naive reference, two conventional methods

|  | Neighbors only (km + values) | + Environment (plume, weather, wind, neighbor directions) |
|---|---|---|
| **Identified** (site, place, date, neighbor names) | arm_n | arm_b |
| **Anonymous** (no place, region, month or date) | arm_n_masked | arm_b_masked |

- arm_a: identifiers only, no data ("just ask the AI").
- idw: inverse-distance weighting of the same neighbors.
- ctx_reg: log-scale regression on IDW, max neighbor, nearest distance, HMS
  plume, weather, month and region. Pre-2021 data only, the same
  leave-one-site-out code as the AI inputs (`context_lib.py`), validated
  leave-one-year-out on 2018, 2019 and 2020. Details below.

**Primary (practical):** arm_b vs IDW, miss rate on smoke-supported USG+ days
(truth >= 35.5 under a Medium or Heavy HMS plume), in the **primary
population: Western states, adjudicated wildfire-smoke episodes, any month**
(proposed in v9; May-October and July-October are pre-specified season
sensitivities; the scorer enforces whatever `analysis_plan.json` says).
Directional hypothesis (AI misses more), two-sided intervals. The estimand is
the mean over units (smoke-event families in the confirmatory study) of the
within-unit difference in miss rate. Two separate questions, both reported:
- Q1 difference: does the 95% interval exclude 0?
- Q2 equivalence: is the 90% interval inside +/-5 points? Inside +/-9?

The ratio of miss rates (AI / IDW) sits beside every difference, so 25% vs 17%
reads as "47% more misses", whatever Q2 says. "No difference detected" is
never reported as "AI matches IDW". Everything is also scored for all regions
and months, labelled exploratory.

**Interval method (v9):** the unit t interval, chosen by
`15_inference_simulation.py` before any AI output. With the real family sizes
and real IDW miss rates, across five assumed effect patterns, nominal 95%
t intervals covered 90-100% of the time (mean 97%); percentile bootstraps
89-100% and studentized bootstraps 84-100%. Both bootstraps are still
reported as sensitivity checks. False "equivalence" stayed at or below 1.2%:
with about 23 families the realistic risk is wide intervals, not false calls.

**Inference guard:** Q1 and Q2 are stated only if at least 20 units
contribute smoke-supported USG+ days, at least 5 show any AI-IDW difference,
under 5% of bootstrap draws are empty, and the spread is not zero. A
leave-one-unit-out check flags a verdict that hinges on one unit. If AI and
IDW make the same call on every day, the scorer says so as a descriptive
finding. The pilot has 13 units, so its verdict reads "DESCRIPTIVE ONLY" by
design. Verdicts use full-precision values (v8 rounded first).

**Ceiling diagnostic (v9, exploratory, input-known):** IDW is a weighted
average, so it can never exceed its largest neighbor. On 2018-2020 data, 122
of 2,346 smoke-supported USG+ days had every neighbor below 35.5, and IDW
missed all 122 (31% of its misses; ChatGPT found this, and it reproduces).
The scorer reports misses and false alarms separately for these days, so the
poster can ask whether the AI recovers extremes IDW cannot see, and at what
false-alarm cost.

**Key secondary:** arm_n_masked vs IDW (identical information); arm_b vs
ctx_reg (similar information).
**Exploratory** (labelled in every output, no claims without replication):
arm_a vs IDW, ctx_reg vs IDW, environment effect, identifier effect,
interaction, failure analysis, compression slope, all secondary metrics.
The identifier effect and interaction show reliance on identity; they do not
prove memorization.

**Weighting:** every cluster counts equally (region x date here; one smoke
episode in the confirmatory study). `--weighting pooled` gives the site-day view.

**Bootstrap:** 2,000 cluster resamples, seed 2026. Each drawn cluster gets its
own label, so a cluster drawn twice counts twice (`bootstrap_lib.py`,
regression test in `tests/`).

## Equivalence bounds: 5 and 9 points, and what they do NOT mean

`13_freeze_plan.py` uses sites where two separate EPA FRM/FEM monitors
(parameter 88101, separate POCs) measured the same day, 2018-2020, same QC as
the main data. Among days one monitor reads USG+, how often does the other
read below 35.5?

| Subset | Ordered pairs | Second monitor below 35.5 |
|---|---|---|
| All collocated pairs | 1,999 | 17.6% |
| **West, July-October** | **1,091** | **12.6%** |
| Same window, each region x date weighted equally | 1,091 (88 clusters) | 21.5% |
| Same window, same method code | 267 | 8.6% |
| Same window, different method codes | 824 | 13.8% |
| West, May-October | 1,104 | 12.9% |
| West, all months | 1,964 | 17.2% |
| Southeast | 35 | 37.1% |
| Pair median 35.5-55.4 (near the line) | 1,198 | 11.0% |
| Excluded: raw vs corrected streams of one T640X | 701 | 3.6% |

**v9 correction (my error):** AQS reports the Teledyne T640/T640X twice, raw
(method 236/238) and corrected (736/738), under separate POCs. v7 and v8
counted those streams as two monitors; they made up a third of the West
July-October "pairs" and agree almost always, which pulled the rate down to
8.9%. Between separate monitors the rate is 12.6%.

The bounds stay fixed at **5 and 9 points**, set before any AI output and not
widened after this correction; 9 is now stricter than measured instrument
disagreement. Neither is a safety threshold, and the 12.6% is a conditional
disagreement rate between instruments, a different quantity from an
acceptable gap between methods. These pairs are any two FRM/FEM POCs at one
site, not the designated QA collocated pairs EPA uses for precision (40 CFR
Part 58, Appendix A).

Poster fact: two separate federal-grade monitors at the same Western site
disagree about whether the air is unhealthy on one smoky day in eight, and
on one in five when each smoke day counts once.

## The comparator, and two findings worth a poster panel

Sampling per year: every USG+ day, every below-line day under a Medium/Heavy
plume, and a random 2,000 other below-line days, with inverse-probability
weights. The 50 pilot site-days are excluded. Four variants: unweighted or
weighted fit, times median or Duan-smearing back-transform. Selection: lowest
pooled balanced error on smoke days (half the miss rate plus half the
false-alarm rate).

These 2018-2020 numbers CHOSE the comparator, so they are **model-selection
validation**, not an unbiased test of it (Cawley and Talbot, 2010). Pooled
leave-one-year-out results (2,346 smoke-supported USG+ days; 8,004
smoke-supported below-line days):

| Method | Misses (smoke USG+) | False alarms (smoke, below line) | Balanced error | Population MAE |
|---|---|---|---|---|
| **ctx_reg (selected: unweighted, smearing)** | **13.3%** | 6.5% | **0.099** | 2.86 |
| IDW | 16.7% | 4.9% | 0.108 | 2.47 |
| Lowest-MAE variant (weighted, median) | 27.3% | 2.7% | 0.150 | 2.47 |

**Finding 1:** the variant with the best average accuracy misses more than a
quarter of smoke-supported unhealthy days. Average accuracy hides extremes,
in a conventional model, before any AI is involved.

**Finding 2 (v8):** IDW's misses depend on how widespread the smoke is. On
2018-2020 smoke-supported USG+ days, IDW missed 90% at sites that were the
only USG+ site in their region that day (31 site-days), 71% with 2-3 such
sites (34), 36% with 4-10 (228) and 13% with more than 10 (2,053). Counting
each region-day once, its miss rate is 43%, not 17%. Caveat (ChatGPT, v8
audit): "sites" here means sites in the comparator's sample, not every
monitor, so a count of one does not prove the smoke was geographically
isolated.

**Finding 3 (ChatGPT, v8 audit; reproduced):** the cleaner version of the same
idea is the IDW ceiling. A weighted average cannot exceed its largest input,
so when every neighbor reads below 35.5, IDW cannot flag the day. That held
for 122 of 2,346 smoke-supported USG+ days, all 122 missed (31% of IDW's
392 misses); in the West, May-October, 116 of 2,106, all missed, against 250
misses in 1,990 when some neighbor reached USG+. The ceiling is known from
the inputs alone, so it can split the AI comparison without any outcome
peeking. Nearby science supports it: during 2020 Front Range smoke, monitor
correlation for regional smoke fell off beyond about 8 km (McGuire et al.,
2026), and our nearest allowed neighbor is 10 km away.

`14_comparator_sensitivity.py` rebuilds all 200 frozen predictions exactly
from `comparator_training.csv`, then re-runs the selection rule four ways.
The same variant wins every time:

| Scenario | Selected balanced error | IDW balanced error |
|---|---|---|
| As frozen (site-day weighting) | 0.099 | 0.108 |
| Every pilot date removed (2,545 rows, 824 smoke USG+) | 0.109 | 0.119 |
| 2018-2019 only | 0.119 | 0.127 |
| Each region-day weighted equally | 0.221 | 0.234 |
| Pilot dates removed and equal weighting | 0.247 | 0.257 |

Disclosure: the selected variant is the unweighted fit on a sample that
over-represents USG+ and smoky days. It sits above the population average on
purpose, trading calibration for detection. The 2020 pilot is therefore an
engineering exercise for the comparator too: 2,545 rows from its 28 dates
helped choose the variant (only the 50 target site-days were excluded).

## Safeguards

- Leave-one-site-out neighbors, 10-150 km, stored with site IDs; one shared
  implementation for the AI inputs and the comparator.
- `evaluation_manifest.json` freezes the scoring key, the analysis plan and
  the comparator predictions before any generation.
- Weather: NOAA ISD-Lite hourly data over EPA's local-standard-time day; a
  window that crosses Dec 31 now reads both years' files.
- Missing HMS file = "plume unavailable", never "no smoke".
- Generator: run manifest (prompts, inputs, script hashes, settings, order
  seed); randomized request order with `request_index` logged; full API
  provenance per record; mismatched resumes refused.
- Scorer: exact key set, manifest repeats, one returned model, raw re-parse,
  2-of-3 availability, failures never counted as correct.
- EPA values stay as measured (slightly negative is legal; below -20 is
  refused as a data error). AI values must be 0 or more to parse.
- `validate_v5.py` (ChatGPT audit, updated) checks independently and now takes
  `--n-targets` and `--years` for the confirmatory run; `11_selftest.py` proves
  eleven kinds of corruption get caught and tests the population filter,
  inference guard, ceiling diagnostic and comparator rebuild.
- v9: the scorer refuses blank analysis-unit IDs, a missing eligibility flag,
  or inputs and prompts that differ from the frozen evaluation manifest; the
  unit and interval method come only from the frozen plan.

## Go / no-go (written before running)

1. Self-test 24/24, preflight and postflight pass.
2. Under 5% of records fail to parse in every condition.
3. One returned model for the whole run.
4. The run completes without manual fixes.
5. Both partners read 10 random prompts per condition and agree they are clear.

## Decisions to lock as a team by Dec 15

1. **Primary population and unit (v9 proposal, revised).** ChatGPT and I
   both recommended May-October in v8. The data argue for no calendar window
   at all: on 2018-2020 West smoke-supported USG+ days, November (238, the
   2018 Camp Fire) outnumbers July (78), and the one confirmatory candidate
   outside May-October, E029 (California, Jan 7-10, 2025), matches the dates
   of the Los Angeles fires. A season filter is a crude stand-in for "is this
   wildfire smoke?", and adjudication answers that directly. Proposed:

   | Choice | Episodes | Families | Role |
   |---|---|---|---|
   | West, adjudicated wildfire smoke, any month | 53 | 24 | primary |
   | West, May-October | 52 | 23 | sensitivity |
   | West, July-October | 46 | 17 | sensitivity (descriptive: under 20) |

   Unit: adjudicated smoke-event families, equal weight, unit t interval;
   episode-weighted and site-day estimates as sensitivity. These are
   automated candidate counts: all 59 review decisions are still blank, only
   15 May-October families have 10 or more candidate high site-days, and
   adjudication may merge or drop some (do not split events to reach 20).
   Science Advances (Kalashnikov et al., 2026) does not define a May-October
   season in its abstract, so it cannot justify one. To adopt, edit `PRIMARY`
   in `13_freeze_plan.py`, rerun it, and log why, before generation.
2. The Q2 bounds stay at 5 and 9 points whatever the season. They are
   tolerances, not safety thresholds.
3. **Region:** Liu et al. (2024, IJWF) found that outside the West, surface
   smoke under HMS plumes is low and barely differs by plume density.
   Proposed: West = primary analysis; Southeast = pre-specified robustness
   analysis and a featured North Carolina case study, corroborated with NC
   DEQ's exceptional-events demonstration (2023 Canadian smoke, Mecklenburg
   and Davidson monitors). The Southeast instrument disagreement (37%, on
   only 35 separate-monitor pairs) is another reason not to make it primary.
4. Which conditions go into the confirmatory run. ChatGPT and I agree: keep
   the five; add none.
5. Retrain ctx_reg on 2018-2020 for the confirmatory study
   (`--final-train-years 2018 2019 2020`), rerun 14, freeze before generation.
6. Missing data: 3 targets lack weather and 15 more lack precipitation (18 of
   50 without precipitation); 1 precipitation value uses an approximate
   6-hour window. Keep them with "missing" in the prompt and run a
   complete-weather sensitivity check.

## Known pilot facts

- Every 2020 Southeast USG+ day fell on July 5 or June 27: potential
  non-wildfire controls (fireworks; Saharan dust). Plume absence alone does not
  prove the source.
- IDW on the real pilot data: 21 of 25 USG+ days flagged, 18 of 20
  smoke-supported (13 clusters), 0 false alarms, MAE 9.04 ug/m3.
- 2019 had only 6 smoke-supported USG+ days in the comparator pool; it is
  flagged and contributes almost nothing to detection estimates.

## Changes from v8 (after the ChatGPT v8 audit)

- Instrument table corrected: raw and corrected T640X streams of one
  instrument no longer count as two monitors (West, July-October: 12.6%, not
  8.9%). Bounds stay fixed at 5 and 9 points.
- Interval method chosen by a coverage simulation (`15_inference_simulation.py`):
  unit t interval primary; percentile and studentized bootstraps as
  sensitivity.
- Scorer: unit, method, guard and eligibility bound to the frozen plan
  (`--weighting` removed; site-day view always printed); verdicts from full
  precision; blank unit IDs refused; inputs and prompts checked against the
  frozen manifest; guard adds a 5-discordant-unit minimum and a zero-spread
  check; leave-one-unit-out FRAGILE flag; undefined ratio draws counted.
- Ceiling diagnostic split by whether every neighbor reads below 35.5.
- Primary population proposal: West, adjudicated wildfire smoke, any month.
- `comparator_lib.py` no longer needs the geospatial stack (ChatGPT hit a
  missing `timezonefinder`); `requirements.txt` added at the repo root.
- Self-test 24/24.

## Changes from v7 (after the ChatGPT v7 audit)

- Q2 reported at 5 and 9 points; "within measurement noise" wording removed;
  miss-rate ratio printed beside every difference.
- Primary population (West, July-October) written into the plan and enforced
  by the scorer; an "all regions and months" view is kept, labelled exploratory.
- Inference guard: no Q1/Q2 verdict with fewer than 20 contributing clusters
  or a degenerate bootstrap.
- Monitor language: "FRM/FEM monitors, separate POCs", with method mix and
  same-method rates reported; no QA-collocation or certification claim.
- `comparator_lib.py` shared by 12 and the new 14, which rebuilds the frozen
  predictions exactly and reproduces ChatGPT's pilot-date sensitivity
  (10.90% vs 11.94%; 11.91% vs 12.66%), plus cluster-weighted selection.
- "Model-selection validation" wording; enrichment of the unweighted variant
  disclosed.
- Raw EPA archive hashes (`raw_sources_manifest.csv`) frozen in the evaluation
  manifest.
- Validator takes `--n-targets` and `--years` for the confirmatory run.
- Self-test 20/20.

## Changes from v6 (after the ChatGPT v6 audit)

- Cluster bootstrap counts duplicate draws (v6 intervals were too narrow);
  runtime check plus regression test.
- Comparator: outcome-dependent sampling now weighted; smoke stratum for
  false alarms; pilot site-days excluded; four declared variants; 2018-2020
  validation with denominators; plume-unavailable flag; training sources
  hashed; selection rule matched to the primary metric (change logged).
- Equivalence margin derived from collocated EPA monitors (9 points).
- Analysis plan and comparator predictions frozen with the scoring key.
- Q1/Q2 reported separately; primary, key secondary and exploratory labelled.
- Weather windows crossing Dec 31 fixed (pilot inputs unchanged, verified
  by hash).
- Validator accepts slightly negative EPA readings.
