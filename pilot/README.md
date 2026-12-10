# Engineering pilot and confirmatory pipeline, v17 (Dec 5, 2026)

Engineering pilot on 50 site-days from **2020**, kept out of the 2021-2025
confirmatory data. Pilot numbers never enter the final analysis, and nobody
changes the hypothesis because of them. A null pilot is fine; its job is to
find code and prompt problems.

Terminology: 35.5 ug/m3 is the 24-hour PM2.5 AQI concentration breakpoint associated with the
start of "Unhealthy for Sensitive Groups." Because this study scores a median across POC-level
site-day summaries rather than the designated-primary/combined site record, call outcomes
**35.5-threshold-high site-days**, not official EPA AQI-category days. "Hazardous" is a
different AQI category (225.5 and up); never use it for this threshold.

## v17 steps (Dec 5, 2026)

Raw sources live outside the repository (here: `../source_data`). Verify or re-download them first:

```
python 23_verify_sources.py --data-dir ../../source_data [--download-missing]   # 1,828 files, all must match
python 01_site_days.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv site_days_2018_2020.csv.gz
python 12_contextual_comparator.py site_days_2018_2020.csv.gz isd-history.csv cache/ pilot_inputs.csv . \
       --years 2018 2019 2020 --final-train-years 2018 2019      # cache/ holds the HMS zips and ISD-Lite files
python 14_comparator_sensitivity.py comparator_training.csv pilot_inputs.csv
python 13_freeze_plan.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv \
       --comparator comparator_predictions.csv --reuse-collocated
python 11_selftest.py                                               # 31/31
python 22_ai_dataset_summary.py generations.csv prompts.jsonl ai_generated_dataset.csv --pilot-dir .   # v18: after a complete real run
```

The scorer now also writes `<out>_strata.csv` (HMS density and nearest-neighbor distance bands) and adds
F1, RMSE, median absolute error, mean bias and an `always_usg_reference` row to its tables.

## Run it

```
python 01_site_days.py daily_88101_2020.csv site_days_2020.csv.gz      # 102,531 site-days (+ _qc.csv)
python 06_pilot_sample.py site_days_2020.csv.gz pilot_targets.csv       # 50 targets, 31 clusters
python 07_context.py pilot_targets.csv site_days_2020.csv.gz isd-history.csv cache/ . \
       daily_88101_2020.zip daily_88101_2020.csv      # inputs, scoring key, FROZEN evaluation manifest
python 08_prompts.py pilot_inputs.csv prompts.jsonl                     # 250 prompts, 5 conditions
python 01_site_days.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv \
       site_days_2018_2020.csv.gz
python 12_contextual_comparator.py site_days_2018_2020.csv.gz isd-history.csv cache/ \
       pilot_inputs.csv . --years 2018 2019 2020 --final-train-years 2018 2019
python 14_comparator_sensitivity.py comparator_training.csv pilot_inputs.csv  # rebuild + sensitivity
python 15_inference_simulation.py ../episodes/candidate_smoke_episodes_v2.csv comparator_training.csv  # picks the Q1/Q2 rules
python 16_rare_effect_stress.py --sample 200km=<SIZING_sample.csv> --sample 150km=<...>   # v12 stress, sampled structure
python 16_rare_effect_stress.py --structure stress_family_structure.csv                # rerun from the saved table
python 17_detection_benchmark.py comparator_training.csv pilot_inputs.csv .            # v12 PROPOSED secondary benchmark
python 18_radius_validation.py site_days_2018_2020.csv.gz <HMS zips>                  # v12 150 vs 200 km, IDW only
python 13_freeze_plan.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv \
       --comparator comparator_predictions.csv --hms-cache <HMS zips>  # plan + raw hashes, FROZEN
python validate_v5.py .                                                 # preflight
python 11_selftest.py                                                   # 31/31 must pass
python -m pytest -q tests ../episodes/tests                             # 28 + 6 unit tests (v14)
python tests/e2e/e2e_confirmatory.py   # from the repo root: 75/75 synthetic end-to-end checks (v13)
python tests/e2e/e2e_confirmatory.py                                    # v12 release gate, about 7 minutes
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
(`comparator_sources_manifest.csv` lists the 1,822 comparator training files).
Both `pilot/01_site_days.py` and `episodes/01_site_days.py` now fail closed on any retained
88101 method code absent from the dated EPA map `episodes/aqs_88101_method_classes.csv`.
The map hash and snapshot date are recorded by `13_freeze_plan.py`. A successful code-map
lookup does not prove the map covers every historical code until all 2018-2025 raw archives
have been processed. The research-defined median of POC-level values is not represented as
EPA's designated-primary or combined site record; POC 1 is not a primary-monitor flag.

Keep API keys in environment variables (`ANTHROPIC_API_KEY` or
`OPENAI_API_KEY`), never in a file, the ZIP or a chat. The old Haiku-based
cost estimate is superseded. Claude Opus 5.5 is priced at $4 per million input
tokens and $20 per million output tokens. Estimate the actual run from returned
token usage and the final frozen request count; do not budget from the old Haiku
estimate or from max_tokens ceilings.

## Design: 2 x 2 factorial, a naive reference, two conventional methods

|  | Neighbors only (km + values) | + Environment (plume, weather, wind, neighbor directions) |
|---|---|---|
| **Identified** (site, place, date, neighbor names) | arm_n | arm_b |
| **Identifier-masked** (no explicit place, region, month or date) | arm_n_masked | arm_b_masked |

- arm_a: identifiers only, no data ("just ask the AI").
- idw: inverse-distance weighting of the same neighbors.
- ctx_reg: log-scale regression on IDW, max neighbor, nearest distance, HMS
  plume, weather, month and region. Pre-2021 data only, the same
  leave-one-site-out code as the AI inputs (`context_lib.py`), validated
  leave-one-year-out on 2018, 2019 and 2020. Details below.

**Primary (finite-frame):** arm_b minus IDW in the family-weighted miss rate on smoke-supported 35.5-threshold-high site-days
(truth >= 35.5 under a Medium or Heavy HMS plume), within the **primary population: Western states,
adjudicated wildfire-smoke episodes, any month** (the scorer enforces `analysis_plan.json`). The known-frame
estimator subtracts the exact IDW frame miss rate from the design-weighted AI miss-rate estimate. Its bound covers
the design-based high-day sampling component only, conditional on selected reference values and realized outputs.
The directional hypothesis is AI misses more, but the finite-frame result is descriptive and is not a
significance test or a claim about future fires.

The primary site-day AI estimate is the median of three repeats when at least two parse; fewer than two valid
repeats is unavailable. Each single-repeat estimate and the repeat-straddle share are reported separately as a
generation-stability diagnostic. Measurement, episode-adjudication, generation, selection and external-
generalization uncertainties remain.

**Generalization/diagnostic questions (not the primary finite-frame claim):**
- Q1: does the 95% unit t interval exclude 0 AND does the sign-flip test give p < 0.05? Its 5% error guarantee
  depends on the family-difference assumptions described in the analysis plan; it is a diagnostic, not a
  finite-frame winner test.
- Q2: does the 98% studentized bootstrap interval sit inside +/-5 or +/-9 points? Descriptive sensitivity only;
  no equivalence or safety claim.

The ratio of miss rates (AI / IDW) sits beside every difference. "No difference detected" is never reported as
"AI matches IDW". Everything is also scored for all regions and months, labelled exploratory.

**Interval rules (v10), chosen by `15_inference_simulation.py` before any AI
output.** The simulation uses the real family sizes (22 May-October, 23 all
months) and the real per-region-day IDW miss rates, with three ways AI and
IDW errors can line up (same days, independent, opposite days) and days
either independent or in blocks of 5 that share one draw.

**v10 correction (my error in v9):** v9 reported false "equivalence" at or
below 1.2%. Its "+5 points" scenario was really a 3.6-point gap, because miss
rates cap at 100% and about a quarter of real West region-days already have
IDW missing 95% or more. So the check never put the true gap at the bound.
With the scenarios calibrated so the gap sits exactly at the bound:

| Q2 rule | False equivalence, gap at 5 pts | Gap at 9 pts | Shows equivalence when no gap: 5 pts | 9 pts |
|---|---|---|---|---|
| 90% t (the v9 rule) | 17.6% | 18.6% | 11.1% | 40.4% |
| 98% t | 8.8% | 10.0% | 3.5% | 24.4% |
| 95% bootstrap-t | 5.4% | 6.4% | 4.6% | 23.4% |
| **98% bootstrap-t (v10 rule)** | **2.4%** | **3.2%** | **2.8%** | **17.3%** |

The failures come from the cells where AI misses on IDW's missed days plus a
few more, which the ceiling diagnostic suggests is the realistic case. Only
the 98% bootstrap-t kept both bounds at or below 5%, so it is frozen as the
Q2 rule. The cost is stated in advance: with 23 families, Q2 will usually
read "not shown" even if AI and IDW perform alike. That outcome is not
evidence of a gap, and the poster leads with the estimate and Q1.

Q1's worst false-positive rate with no true difference: 4.0%. The published
95% interval is the unit t interval, labeled "nominal 95%": its simulated
coverage of the realized difference runs from 0.79 (same-day errors, blocked
days) to 1.00, and coverage of a wider population of smoke families falls to
0.74 when effects are rare and large. The confirmatory claim is about these
events.

**Inference guard:** Q1 and Q2 are stated only if at least 20 units
contribute smoke-supported USG+ days, at least 5 show any AI-IDW difference,
under 5% of bootstrap draws are empty, and the spread is not zero. A
leave-one-unit-out check flags a verdict that hinges on one unit. If AI and
IDW make the same call on every day, the scorer says so as a descriptive
finding. The pilot has 13 units, so its verdict reads "DESCRIPTIVE ONLY" by
design. Verdicts use full-precision values (v8 rounded first).

**Recovery matrix (v10, after the ChatGPT v9 audit):** a net difference can
hide swaps. The scorer now writes `<out>_recovery.csv`: on smoke-supported
USG+ days, both detect / AI recovers a day IDW missed / AI loses a day IDW
caught / both miss; on below-line days, both quiet / AI-only false alarm /
IDW-only false alarm / both false alarm. When the guard blocks a verdict it
also says whether AI and IDW made the same call everywhere or whether
recoveries and losses cancelled.

**Ceiling diagnostic (v9, exploratory, input-known):** IDW is a weighted
average, so it can never exceed its largest neighbor. On 2018-2020 data
(200 km development sizing, v10 rebuild), 120 of 2,339 smoke-supported USG+ days had every neighbor
below 35.5, and IDW missed all 120 (30% of its misses; ChatGPT found this in
v8, and it reproduces). The selected regression missed all 120 too. Recompute
this denominator for the jointly approved frozen radius and adjudicated frame.
The scorer reports misses and false alarms separately for these days, so the
poster can ask whether the AI recovers extremes IDW cannot see, and at what
false-alarm cost.

**Key secondary:** arm_n_masked vs IDW (the same neighbor values and distances are supplied to both methods).
**Exploratory:** arm_b vs ctx_reg is an unequal-information comparison. Arm B receives wind direction and neighbor
bearings; the regression does not, and it compresses neighbor-level values into IDW/max/nearest-distance summaries.
Do not describe it as a fair model-class comparison. Other exploratory analyses: arm_a vs IDW, ctx_reg vs IDW,
environment effect, identifier effect, interaction, failure analysis, compression slope and other secondary metrics.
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
| All collocated pairs | 1,914 | 16.6% |
| West, July-October | 1,034 | 11.6% |
| Same window, each region x date weighted equally | 1,034 (88 clusters) | 21.5% |
| Same window, same method code | 267 | 8.6% |
| Same window, different method codes | 767 | 12.6% |
| Same window, smoke-supported (Medium/Heavy plume over the site) | 851 | 8.3% |
| West, May-October | 1,047 | 11.9% |
| West, all months | 1,892 | 16.5% |
| **West, all months, smoke-supported (closest to the primary population)** | **942** | **8.1%** |
| Southeast | 22 | 27.3% |
| Pair median 35.5-55.4 (near the line) | 1,174 | 10.1% |

**v10 correction (found by the ChatGPT v9 audit):** v9 stopped pairing the
raw (method 236/238) and corrected (736/738) streams of one Teledyne T640X
with each other, but both streams still entered the site-day values and
could still pair with other monitors. EPA's guidance says both versions stay
in AQS and users should pick by method code; v10 drops 236/238 in
`01_site_days.py` and here. The West July-October rate moves from 12.6% to
11.6%.

v10 also withdraws a v9 sentence: "9 is now stricter than measured
instrument disagreement." On smoke-supported days, the subset closest to the
primary population, the rate is 8.1%, so 9 is looser there. The measured
rate runs from 8% to 22% depending on subset and weighting, which is why it
cannot justify any one bound. The bounds stay fixed at **5 and 9 points**,
set before any AI output; they are tolerances, neither is a safety
threshold, and instrument disagreement is a different quantity from an
acceptable gap between methods. These pairs are any two FRM/FEM POCs at one
site, not the designated QA collocated pairs EPA uses for precision (40 CFR
Part 58, Appendix A).

Poster fact: two separate federal-grade monitors at the same Western site
disagree about whether the air is unhealthy on about one smoke-covered day
in twelve (West, all months), and on one July-October day in five when each
region-day counts once.
Example from the pilot's own neighbors: on Oct 9, 2020 at Mammoth Lakes, CA,
the filter sampler read 43.0 and the corrected T640X 66.4 ug/m3 (the raw
T640X stream, now excluded, 68.3). v9 took the median of three rows (66.4);
v10 gives each instrument one vote (54.7).

## The comparator, and two findings worth a poster panel

Sampling per year: every USG+ day, every below-line day under a Medium/Heavy
plume, and a random 2,000 other below-line days, with inverse-probability
weights. The 50 pilot site-days are excluded. Four variants: unweighted or
weighted fit, times median or Duan-smearing back-transform. Selection: lowest
pooled balanced error on smoke days (half the miss rate plus half the
false-alarm rate).

These 2018-2020 numbers CHOSE the comparator, so they are **model-selection
validation**, not an unbiased test of it (Cawley and Talbot, 2010). Pooled
leave-one-year-out results on the v10 rebuild (2,339 smoke-supported USG+
days; 8,008 smoke-supported below-line days):

| Method | Misses (smoke USG+) | False alarms (smoke, below line) | Balanced error | Population MAE |
|---|---|---|---|---|
| **ctx_reg (selected: unweighted, smearing)** | **13.3%** | 6.5% | **0.099** | 2.79 |
| IDW | 17.0% | 4.8% | 0.109 | 2.43 |
| Lowest-MAE variant (weighted, median) | 24.9% | 3.0% | 0.139 | 2.41 |

**Finding 1:** the variant with the best average accuracy misses about a
quarter of smoke-supported unhealthy days. Average accuracy hides extremes,
in a conventional model, before any AI is involved.

**Finding 2 (v8):** IDW's misses depend on how widespread the smoke is. On
2018-2020 smoke-supported USG+ days (v10), IDW missed 89% at sites that were
the only USG+ site in their region that day (18 site-days), 83% with 2-3 such
sites (24), 41% with 4-10 (208) and 13% with more than 10 (2,089). Counting
each region-day once, its miss rate is 44%, not 17%. Caveat (ChatGPT, v8
audit): "sites" here means sites in the comparator's sample, not every
monitor, so a count of one does not prove the smoke was geographically
isolated.

**Finding 3 (ChatGPT, v8 audit; reproduced):** the cleaner version of the same
idea is the IDW ceiling. A weighted average cannot exceed its largest input,
so when every neighbor reads below 35.5, IDW cannot flag the day. That held
for 120 of 2,339 smoke-supported USG+ days, all 120 missed (30% of IDW's
397 misses); in the West, May-October, 114 of 2,099, all missed, against 257
misses in 1,985 when some neighbor reached USG+ (v10 rebuild). The ceiling is known from
the inputs alone, so it can split the AI comparison without any outcome
peeking. Nearby science supports it: during 2020 Front Range smoke, monitor
correlation for regional smoke fell off beyond about 8 km (McGuire et al.,
2026), and our nearest allowed neighbor is 10 km away.

`14_comparator_sensitivity.py` rebuilds all 200 frozen predictions exactly
from `comparator_training.csv`, then re-runs the selection rule four ways.
The same variant wins every time:

| Scenario | Selected balanced error | IDW balanced error |
|---|---|---|
| As frozen (site-day weighting) | 0.099 | 0.109 |
| Every pilot date removed (3,269 rows, 997 smoke USG+) | 0.108 | 0.117 |
| 2018-2019 only | 0.114 | 0.127 |
| Each region-day weighted equally | 0.224 | 0.238 |
| Pilot dates removed and equal weighting | 0.254 | 0.263 |

Disclosure: the selected variant is the unweighted fit on a sample that
over-represents USG+ and smoky days. It sits above the population average on
purpose, trading calibration for detection. The 2020 pilot is therefore an
engineering exercise for the comparator too: 3,269 rows from its 31 dates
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
- v10: the scorer checks its own hash and `bootstrap_lib.py` against the
  frozen manifest (an edited scorer refuses to score), checks the run's
  repeats against the plan, and refuses a confirmatory plan unless
  `PROTOCOL_APPROVAL.md` status is "approved". A hash proves a file did not
  change; only the dated approval record shows who agreed to it.

## Go / no-go (written before running)

1. Self-test 26/26, preflight and postflight pass.
2. Under 5% of records fail to parse in every condition.
3. One returned model for the whole run.
4. The run completes without manual fixes.
5. Both partners read 10 random prompts per condition and agree they are clear.

## Decisions to lock as a team by Dec 15

1. **Primary population and unit (v9 proposal, revised).** ChatGPT and I
   both recommended May-October in v8. The data argue for no calendar window
   at all: on 2018-2020 West smoke-supported USG+ days, November (238, the
   2018 Camp Fire) outnumbers July (78), and the one confirmatory candidate
   outside May-October, E028 (California, Jan 7-10, 2025; E029 before v10), matches the dates
   of the Los Angeles fires. A season filter is a crude stand-in for "is this
   wildfire smoke?", and adjudication answers that directly. Proposed:

   | Choice | Episodes | Families | Role |
   |---|---|---|---|
   | West, adjudicated wildfire smoke, any month | 52 | 23 | primary |
   | West, May-October | 51 | 22 | sensitivity |
   | West, July-October | 46 | 17 | sensitivity (descriptive: under 20) |

   Unit: adjudicated smoke-event families, equal weight, unit t interval;
   episode-weighted and site-day estimates as sensitivity. These are
   automated candidate counts after the v10 EPA rebuild: all 56 review
   decisions are still blank, only 15 families (14 May-October) have 10 or
   more candidate high site-days, and adjudication may merge or drop some (do
   not split events to reach 20). The v10 rebuild renumbered episodes; the Los
   Angeles January 2025 candidate is now E028.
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
   and Davidson monitors). The Southeast instrument disagreement (27%, on
   only 22 separate-monitor pairs) is another reason not to make it primary.
   **v13 status (ChatGPT v12 audit, correct):** the v12-v13 registry builder
   and sampler keep West rows only, so no Southeast analysis exists. The NC
   2023 smoke is contextual motivation for the poster and the introduction.
   Never call it validation of the method unless the team approves a separate
   design, runs it and reports it as its own analysis.
4. Which conditions go into the confirmatory run. ChatGPT and I agree: keep
   the five; add none.
5. Retrain ctx_reg on 2018-2020 for the confirmatory study
   (`--final-train-years 2018 2019 2020`), rerun 14, freeze before generation.
6. Missing data (v10 pilot): 2 targets lack weather and 17 more lack
   precipitation (19 of 50 without precipitation); every reported
   precipitation value comes from 1-hour reports. Keep them with "missing" in
   the prompt and run a complete-weather sensitivity check.
7. **Sign `PROTOCOL_APPROVAL.md`** (v10): both partners, separately, dated,
   item by item, before any confirmatory generation.
8. **Neighbor rule (v11, decides whether the primary test can run).** Under
   the pilot's rule (3-5 neighbors, 10-150 km) only 17 West families have any
   target-eligible high day, below the 20-family guard. Automated counts,
   before review (`../episodes/sizing_150km`, `sizing_200km`):

   | Rule | Families with an eligible high day | Hidden-extreme high days (families) |
   |---|---|---|
   | 3 neighbors, 10-150 km (pilot) | 17 | 141 (13) |
   | 3 neighbors, 10-200 km | 22 | 177 (14) |
   | 2 neighbors, 10-150 km | 21 | 178 (16) |
   | 1 neighbor, 10-150 km | 23 | 219 (19) |

   My recommendation: 3 neighbors within 200 km. It keeps IDW a real average
   of several monitors and restores 22 families. A wider radius is closer to
   the sparse-network problem the project is about. Cost: rebuild the
   comparator, the pilot inputs and the prompts with the same rule. Decide
   on these grounds, before any AI output; do not pick the rule that gives a
   preferred result.
9. **Isolated extremes (v11).** Among target-eligible smoky high days, 76% of
   those in the 1-2 site groups the screen drops are hidden extremes, against
   10% in kept episodes (`../figures/fig1b_screen_removes.png`). Either state
   the population as "eligible, adjudicated regional wildfire-smoke events"
   and say the screen leaves most isolated extremes out, or add a separately
   adjudicated, descriptive "isolated extremes" stratum, decided before any
   AI output.
10. **Sampling caps and budget (v11).** A cap of 15 rows per family x
   high/low x ceiling cell (ceiling highs in full) gives about 658 site-days
   at 150 km or 737 at 200 km: about 10,000-11,000 requests for five arms x
   three repeats. Price it for the chosen model before approval.

## Known pilot facts

- The five 2020 Southeast USG+ pilot targets fall on June 27 (four) and
  July 4 (one), all with no HMS plume: potential non-wildfire controls
  (Saharan dust; fireworks). Plume absence alone does not prove the source.
- IDW on the rebuilt v10 pilot (50 targets, 39 new after resampling): 21 of
  25 USG+ days flagged, 18 of 20 smoke-supported (15 clusters), 0 false
  alarms in 25 below-line days, MAE 6.35 ug/m3.
- 2019 had only 5 smoke-supported USG+ days in the comparator pool (v10); it
  is flagged and contributes almost nothing to detection estimates.
- Only one West smoke-supported pilot target is a hidden extreme (every
  neighbor below 35.5), so the pilot cannot test the ceiling key secondary.
  It tests plumbing (ChatGPT v10 audit).

## v16.1: reference, review and scoring integrity fixes

**Reference target.** The prompt now asks for the site-day summary actually used as truth: the median of retained
POC-level 24-hour averages at that site/date. POC is an AQS parameter-occurrence code, not proof of a distinct
physical instrument. `episodes/10_reference_sensitivity.py` compares the primary median with maximum-POC and
non-T640 alternatives. A designated-primary-monitor sensitivity is not claimed because the daily input has no such
flag.

**Method-code audit.** `episodes/aqs_88101_method_classes.csv` is a dated EPA method-code map. Unknown codes stop
the audit. The target AND every selected neighbor are classified; a non-T640 sensitivity reselects the neighbor
network as well as the target reference. The 0.75/0.60/0.50 T640-only multipliers are illustrative stress scenarios,
not validated correction factors. A full AI sensitivity under changed neighbor inputs would require new prompts and
AI outputs.

**Direction is descriptive.** The frame bound covers the design-based high-day sampling component, conditional on
the chosen reference values and realized model outputs. A direction is described only when the bound excludes zero
and all three single-repeat estimates agree. It is not a significance test or winner declaration. Measurement,
adjudication, generation, selection and external-generalization uncertainties remain.

**False-alarm price and SEDI.** The miss result is paired with family-weighted answered-case false alarms, the
family-weighted all-missing-quiet/all-missing-alarm scenarios, and design-weighted answered-case scorecard rates.
SEDI is design-weighted and conditional on answered low days; low-day coverage and missingness scenarios are
reported separately. These are descriptive metrics, not extra hypothesis tests.

**Comparator fairness.** `arm_b - ctx_reg` is exploratory and unequal-information: arm B receives wind direction
and neighbor bearings that the regression does not. The shared-input secondary is `arm_n_masked - idw`.

**Review agreement.** `09_merge_reviews.py` calculates kappa on substantive West candidates only; Southeast scope
exclusions are reported separately. Exact merge-target agreement and confusion matrices are also written. Every
West keep/merge needs two distinct source URLs from each reviewer, rechecked by the registry builder.

**Identifier masking.** The masked prompts omit explicit identifiers but are not guaranteed unidentifiable;
neighbor and weather context can still permit location or event inference.

## v16: after the Gemini audit

**Direction needs repeat agreement (v16; wording superseded by v16.1).** The frame result requires all three
single-repeat estimates to agree with the bound's direction. v16.1 now calls this a descriptive stability screen,
not a significance test or winner declaration.

**False-alarm price (v16; weighting and missingness disclosure superseded by v16.1).** The scorecard adds SEDI;
v16.1 distinguishes family-weighted primary false-alarm rates from design-weighted scorecard rates and exposes
missing-low-answer scenarios.

**Threshold rule.** EPA's AQI rules truncate PM2.5 to one decimal before comparing (40 CFR 58 App. G). On the 0.1
grid that equals comparing the raw value, which the code does. The sampler refuses an IDW value in [35.4995, 35.5),
the only place 3-decimal rounding could disagree; none exists in 2018-2025.

**Checked and already in place:** prompts never mention 35.5, USG+ or severity, and list neighbors by distance; the
regression comparator fits log(PM2.5 + 1); the compression slope is on the log scale; effort and thinking are frozen;
unparsed answers count as misses; the 391 high targets are 177 censused ceiling highs plus 214 capped open highs.
**New limitation stated:** the regression does not see wind direction or neighbor bearings, which arm B does.

## v15: no silent estimator switch, probe controls, the truth instrument, and post-cutoff data

**No silent substitution (ChatGPT v14 audit, P0).** `bootstrap_lib.choose_frame_estimator`: when the plan
approves the known-frame estimator and it fails its integrity checks, `10_score.py` stops. Only
`--accept-estimator-deviation` lets it report the paired estimator, and then the verdict and the inference table
carry the words PROTOCOL DEVIATION with the reasons. Exports now name what they describe: `frame_estimate`,
`frame_bound` and `frame_bound_half_width` describe the estimator used; `paired_frame_*` and `known_frame_*`
always describe those two (v14 exported the used bound beside the paired half-width).

**Probe controls (P0).** `19_memorization_probe.py` adds an Iris positive control (if the model cannot continue
Iris, the prompt format cannot elicit recall), a permutation null (the matches chance and formatting alone
produce), optional post-cutoff control rows (`--control`, rows dated after `--cutoff 2026-06`), an optional
confirmatory-frame stratum (`--frame-pairs`, site and date only), prompt hashes in the key, and refusals for a
missing, extra, duplicated or re-prompted answer or mixed returned models. A parse rate under 90% or more than 5%
`max_tokens` stops makes the result INCONCLUSIVE. Weak (2-decimal) matches are reported beside verbatim
(4-decimal) ones. Fixed a v14 defect: one row could be drawn into two strata. Run it with the frozen settings.

**Truth instrument (v16.1 replaces the v15 target-only audit).** `episodes/aqs_88101_method_classes.csv` classifies
88101 methods by numeric EPA Method Code and fails closed on unknown codes. `21_truth_instrument_audit.py` audits
targets AND selected neighbors, reselects the non-T640 neighbor network and reports aggregate frame sensitivity.
Run it on every raw 2018-2025 archive and a rebuilt private registry before reporting any instrument counts. The
0.75/0.60/0.50 T640-only multipliers are illustrative stress scenarios, not calibrated corrections. A full AI
comparison under a changed neighbor network requires regenerated prompts and outputs. Spanish Fork, UT (filter
71.5, beta 68.6; neighbors at most 9.6) remains a development case candidate, pending neighbor method audit.

**Development findings in one command.** `20_development_findings.py` writes `development_findings.csv`:
severity of hidden extremes, the year imbalance (71.7% from 2020), the common-target radius comparison (398 vs
402 misses), the screening prevalence ratio (6.41), the top cases and the 2,339 vs 2,358 reconciliation.

**Post-cutoff data.** `../episodes/00_aqs_api_to_csv.py` converts AQS API JSON (2026 data, before the published
files exist) to the file layout; it keeps the one pollutant standard the files keep and maps the API's event
labels. Uses: probe controls now, and the optional Study 2 (`../portfolio/STUDY2_POSTCUTOFF_PLAN.md`).

**Figures.** Figure 2 leads with "Hidden extremes are 30.3% of all IDW misses", drops "USG+" from labels and
annotates the validated case; figure 1b leads with 8.5% / 37.5% / 6.4x and calls the pattern a selection effect.
PNG, PDF and SVG.

## v14: the known-frame estimator, the contamination probe and a forecaster's scorecard

**Known-frame estimator (ChatGPT v13 audit, PROPOSED primary).** `06_build_registry.py` computes IDW for
every frame site-day, so the frame's IDW miss rate is known exactly. `07_sample_confirmatory.py` now records
each cell's frame count (`idw_miss_N`, IDW rounded to 3 decimals as the key rounds it) and gives every
sampled row `cell_idw_miss_rate`. The scorer estimates only the AI side: design-weighted arm_b miss rate
minus the exact frame IDW rate, per family, averaged over families. The sampled outcome is in [0, 1], so
the conservative bound is half the paired one: about ±4.65 points at 200 km and cap 15, ±2.62 at open-high
cap 30, zero under a census of highs (`--open-high-cap all`, 31,050 requests at 200 km). If a cell's frame
count disagrees with the sampled IDW calls or a census cell does not reproduce its rate, the scorer stops
(v15; v14 fell back to the paired estimator, see below). The paired estimate stays as support.

**Why equal family weight.** Each reviewed smoke event counts once, so one enormous event cannot carry the
answer. (v15 correction: v14 added that "the claim matches the unit it generalizes over". Weighting decides
how the reviewed events count; it does not make the result transfer to future fires. That question is the
assumption-dependent Q1 diagnostic, and the primary claim stays inside the reviewed historical frame.)

**What the bound covers.** The bound covers the design-based high-day sampling component, conditional on the
selected reference values and realized outputs under frozen settings. The primary site-day estimate is the median
of three repeats when at least two parse; fewer than two is unavailable. The three single-repeat estimates and
repeat-straddle share describe generation variability. Measurement, episode-adjudication, generation, selection and
external-generalization uncertainty remain. Generalization to other fires: the assumption-dependent Q1 diagnostic.
When the domain cuts through sampling cells, the scorer states no bound and no direction.

**Forecaster's scorecard.** `<scores>_contingency.csv`: design-weighted POD, FAR, success ratio, CSI,
frequency bias, answered-low POFD and Peirce skill score per method, plus SEDI. The SEDI/POFD answered-low
values are conditional on answered low days; low-day answer coverage and SEDI/POFD missing-quiet versus
missing-alarm scenarios are shown separately (not confidence intervals); and
`exceeds_max_neighbor_*`, the share of answers above the highest neighbor reading (the only way to catch a
hidden extreme; IDW is zero by construction, and the scorer refuses the run otherwise).
`figures/make_figures.py --contingency <file>` draws Roebber's (2009) performance diagram from it.

**Contamination probe.** `19_memorization_probe.py build|run|score` applies two black-box memorization
tests from Bordt, Nori and Caruana (2024) to EPA daily files: complete a blanked six-decimal "Arithmetic
Mean", and continue a file's first rows. Any four-decimal match is evidence of verbatim recall; none is
not proof of absence. About 170 requests. Run it with the frozen model before the main generation and
report it in the AI Reflection whatever it shows.

## v18.3: Claude Opus 5.5 primary-model migration

**Primary model decision.** Use `claude-opus-5-5` for every primary experimental
condition. Do not mix Haiku and Opus outputs. Opus 5.5's documented training
cutoff is June 2026, so the 2021-2025 historical observations still require the
memorization probe; a negative probe is not proof of no exposure.

**API configuration.** The project pins Anthropic API version `2026-10-21`.
Omit temperature, explicitly send `thinking: {"type":"adaptive"}`, and set
`output_config.effort` explicitly. Opus 5.5 thinking is always on; do not send
`thinking: disabled` or `between_tools`. The project guardrail module
`model_config.py` enforces these settings and records its SHA-256 in the run
manifest, each response row, the frozen plan and the validator. The API supports
a 128,000-token output ceiling. Project minimum `max_tokens` budgets are 2,048
(medium), 4,096 (high), 8,192 (xhigh) and 16,384 (max); these are conservative
project guardrails, not vendor requirements, and must be increased if the smoke
test or calibration records any material truncation.

**Effort calibration (proposed, development only).** Use the existing 50-target
2020 engineering dataset, primary `arm_b` condition, three repeats, and four
effort levels (medium/high/xhigh/max): 600 requests. Interleave the effort
blocks using a recorded schedule so service-time drift does not align with one
effort. Report MAE, RMSE, high-day miss rate, low-day false-alarm rate, parse
coverage, max-token stops and repeat variability for every level. Select and
freeze one effort using a predeclared development-only rule before any
confirmatory output. The calibration is model selection, not independent
evidence for the scientific hypothesis.

**Before confirmatory generation:** complete the five-request live smoke test
(one prompt per condition); verify the returned model ID, text answer, request
ID, token usage, stop reason, no unexpected truncation and exact API version.
Then complete the memorization probe using the exact selected effort and token
cap. Keep the probe's private answer key separate from model-visible files.

**Cost.** Opus 5.5 is priced at $4 per million input tokens and $20 per million
output tokens. Calculate cost from actual API usage and the final sample size.
The old Haiku estimate (including the 11,055-request planning scenario) is not a
valid Opus budget. No paid generation is authorized by this documentation.


**The frame result (PROPOSED primary interpretation).** The verdict line now
starts `FRAME RESULT`: the family-weighted arm_b minus IDW miss-rate
difference across the reviewed families, with the conservative frame bound
`sqrt(2 log 40 sum a_h^2 / n_h)` over sampled cells (Hoeffding 1963, Thm 4;
derived by ChatGPT, checked by a unit test and the e2e). It holds whatever
the miss pattern, including a sampled cell with no spread, but only for these
families and realized outputs under the frozen settings. Q1 prints after it as a GENERALIZATION
DIAGNOSTIC (assumption-dependent). The Taylor interval stays, labeled
approximate, with a count of degenerate cells. The scorer also prints the
share of primary site-days whose three arm_b answers straddle 35.5.

**Radius figures.** `18_radius_validation.py --rows radius_rows_smoke_usg.csv`
writes the 2018-2020 smoke-supported USG+ rows at each radius, and
`figures/make_figures.py ... --dev-rows ... --radius 200 --out figures/radius_200km`
draws both figures at 200 km (133 of 133 hidden extremes missed by IDW;
106 of 283 hidden extremes in excluded groups, before review).

## v12: the confirmatory path, start to finish

**One design configuration.** `design_config.json` holds the neighbor radius
(10-150 km now; the team decides 150 or 200), the minimum of 3 and maximum of
5 neighbors, the footprint, the weather rule, the 35.5 threshold and the
years. `protocol_lib.load_config()` is the only way any stage reads them;
`validate_v5.py` reads the file directly so the validator stays independent.
The inputs, the sample, the comparator and the detector record the config's
SHA-256, and the freeze, generator and scorer refuse a config that changed.
To change the radius: edit the file, then rebuild the registry, sample,
inputs, prompts, comparator and detector, and rerun the end-to-end test.

**Confirmatory run, in order** (every step refuses on the wrong input):

```
cd episodes
python 05_review_sheet.py candidates.csv review_sheet.csv          # roster; each partner fills a review_packet/ file alone
python 09_merge_reviews.py review_sheet.csv review_packet/primary_reviewer_A.csv \
       review_packet/primary_reviewer_B.csv merged_review_sheet.csv   # v13; settle disagreements in writing
python 06_build_registry.py site_days.csv.gz candidates.csv site_days_episode.csv.gz \
       merged_review_sheet.csv <HMS zips> reg/                     # refuses an invalid or incomplete review
python 07_sample_confirmatory.py reg/ sample/ --cap 15 --seed <seed>   # PRIVATE_sample.csv + manifest
cd ../pilot
python 07_context.py ../episodes/sample/PRIVATE_sample.csv site_days.csv.gz isd-history.csv cache/ .
python 08_prompts.py pilot_inputs.csv prompts.jsonl
python 12_contextual_comparator.py site_days_2018_2020.csv.gz isd-history.csv cache/ pilot_inputs.csv . \
       --years 2018 2019 2020 --final-train-years 2018 2019 2020
python 17_detection_benchmark.py comparator_training.csv pilot_inputs.csv .     # only if adopted
python 13_freeze_plan.py <daily csvs> --comparator comparator_predictions.csv --reuse-collocated \
       --mode confirmatory --provider anthropic --model claude-opus-5-5 --temperature omit \
       --effort <calibrated-level> --thinking adaptive --max-tokens <frozen-token-cap> --api-version 2026-10-21 --order-seed <seed> \
       --sample-manifest ../episodes/sample/PRIVATE_manifest.json \
       [--detector detector_predictions.csv]    # prints the values PROTOCOL_APPROVAL.md must contain
python 09_generate.py prompts.jsonl pilot_inputs.csv generations.csv --provider anthropic \
       --model claude-opus-5-5 --repeats 3 --temperature omit --effort <calibrated-level> --thinking adaptive \
       --max_tokens <frozen-token-cap> --api-version 2026-10-21 --order-seed <seed>      # settings shown are the v13 PROPOSAL, after the smoke test
python validate_v5.py . --run generations.csv --n-targets <n> --years 2021 2022 2023 2024 2025
python 10_score.py scoring_key.csv generations.csv prompts.jsonl scores.csv \
       --comparator comparator_predictions.csv [--detector detector_predictions.csv]
```

**The bridge.** When the targets file is a sampler output, `07_context.py`
puts family, episode, eligibility, strata and design weights in the scoring key
and never in the inputs, needs at least 3 neighbors per target, recomputes
each target's neighbor maximum and IDW and refuses any difference from the
registry, and refuses a SIZING sample. The manifest records `kind:
confirmatory`, the population, the sample hash and the config hash.

**The approval gate.** `13_freeze_plan.py --mode confirmatory` refuses unless
every row of `../PROTOCOL_APPROVAL.md` has a frozen value and a dated entry
from both partners, and the rows for the design configuration, prompts,
comparator predictions, model snapshot, registry, seed, detector and radius
contain exactly what is being frozen. Every refusal happens before any file is
written. It also checks the chain: the inputs' targets hash must equal the
sample manifest's sample hash, and the sample, inputs, comparator and detector
must share the current config.

**Scoring additions.** Strict JSON-number parsing everywhere; an
unavailable category in the recovery matrix; design-weighted false-alarm
bounds beside labeled raw proportions; paired common-family detection and
false-alarm rates; weighted coverage and slope; a count of answers above
1,000 ug/m3 (kept as given); a 150 km common-target sensitivity when the
frozen radius is wider; the optional detector rows (flags only); and two new
intervals beside the t interval for the primary estimate:
- **Hoeffding** (distribution-free for bounded family differences, but it assumes the
  families are independent draws from the population the claim is about;
  conservative: about ±58 points with 22 families).
- **Finite-frame design interval** (this set of families only; counts the
  sampling of days within strata, with the finite population correction;
  leaves out repeat-to-repeat AI variation).

The confirmatory scorer fails closed when any of 15 manifest hashes is absent.

**Populations.** `--population supplement` (registry, sampler, inputs,
freeze) marks the localized-extremes supplement. It is frozen and scored as
its own run; the scorer prints no Q1 or Q2 verdict for it and never pools it
with the primary.

**Evidence added for the team's decisions (no AI output used):**
`radius_validation.csv` (2018-2020 IDW at 150 vs 200 km),
`rare_effect_stress.csv` with `stress_family_structure.csv` (real sampled
weights and IDW outcomes; no site, date or PM2.5 value),
`../episodes/footprint_sensitivity.csv`, `../episodes/supplement_sizing_*`,
and `detection_validation.csv` from `17_detection_benchmark.py`.

**End-to-end test.** `tests/e2e/e2e_confirmatory.py` builds an offline
synthetic world (13 monitors 25 km apart plus an isolated one, HMS-style
shapefiles, one ISD-Lite station, candidate episodes) and runs every command
above through the real scripts. Generation uses the real `09_generate.py`
with its HTTP call replaced by `tests/e2e/fake_provider.py`; production code
still refuses the mock provider in confirmatory mode. The test recomputes the
primary estimate with its own parser and weights, hand-checks one family and
the finite-frame interval, and runs the negative cases listed in its output.

## Changes from v10 (after the ChatGPT v10 audit)

- **Q1** keeps its rule but states its assumption. No test of a mean holds its
  error rate for every distribution (Bahadur and Savage 1956).
  `16_rare_effect_stress.py` runs ChatGPT's rare-family mixtures with real
  family sizes and day-level noise. False Q1 claims were 6-9% with independent
  misses, 20% when AI and IDW miss the same days, and 3% for a symmetric
  control. The verdict now prints a **tipping point**: how many unseen
  opposite-sign families would erase the claim. The scorer also writes
  `<out>_units.csv` for the per-family dot plot.
- **Q2** is a descriptive sensitivity only: 12.8% false equivalence in the
  realistic adversarial case.
- **Key secondary: ceiling recovery** for every arm, unit-weighted, with
  false-alarm bounds, unit counts and missing answers.
- **Design weights** (N/n per sampling cell) enter every within-unit rate.
- **Episode-level sensitivity** intervals cluster on families.
- **False-alarm bounds** when answers are missing on below-line days.
- **The frozen plan now fixes generation:** provider, exact model snapshot,
  temperature, max tokens, repeats, order seed, generator hash, and the hash
  of `PROTOCOL_APPROVAL.md`. In confirmatory mode the freeze step, the
  generator and the scorer all refuse unless everything is fixed and
  approved. The generator checks before any request and stops if the
  returned model differs. The scorer requires the comparator.
- Plan basis corrected: IDW's historical miss rate is 17.0% (v10), not 16.7%.
- Self-test 31/31; 16 unit tests in `tests/`, 4 sampler tests in `../episodes/tests/`.

## Changes from v9 (after the ChatGPT v9 audit)

- **EPA source data rebuilt.** `01_site_days.py` drops the original T640/T640X
  streams (method 236/238), requires a method code on every row, gives each
  instrument one vote, and writes a QC count file. 2018-2020: 38,560
  site-days changed value (median 0.45 ug/m3), 17 fell from USG+ to below.
  2021-2025: 64,444 changed, 1,576 removed, 32 fell from USG+. Everything
  downstream was rerun: pilot sample (39 of 50 targets new), inputs, scoring
  key, prompts, comparator (1,691 training truths changed, 15 class
  switches), episodes (59 to 56 eligible, 29 to 27 families) and the plan.
- Instrument table rebuilt without raw T640X streams, with smoke-supported
  subsets; the "9 is stricter than instrument disagreement" claim withdrawn.
- **Q1 rule:** interval excludes 0 AND exact sign-flip p < 0.05 (ChatGPT's
  5-family counterexample passes a t test with p = 0.022 but has sign-flip
  p = 2/32 = 0.0625).
- **Q2 rule:** 98% studentized bootstrap, replacing the 90% t interval, after
  the corrected simulation found false equivalence up to 18% (my v9 error,
  above).
- Simulation: calibrated bound scenarios, opposite-day pairing, blocks of
  correlated days, realized vs population estimands, a minimum of 50
  verdicts before reporting conditional coverage, and a Q2 rule search.
- Scorer: recovery matrix; zero-net message separates "same call everywhere"
  from cancelling recoveries and losses; Q1 and Q2 fragility flags; the
  published primary interval is the plan's method, with the bootstrap in
  separate columns; self-hash check; plan-repeats check; approval gate.
  Monte Carlo sign-flip p-values now count the observed pattern.
- `PROTOCOL_APPROVAL.md` added; self-test 26/26.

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
