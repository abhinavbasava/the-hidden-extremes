# ChatGPT v14 audit (Dec 1, 2026): Claude's verification

The chat text is not stored (AGENTS.md: no raw chats). Every number below was recomputed by Claude from the
committed files; `pilot/20_development_findings.py` now reproduces them in one command and a unit test
(`pilot/tests/test_v15_lib.py`) pins them.

## Classification

| # | ChatGPT claim | Verdict | v15 action |
|---|---|---|---|
| 1 | Figure 2: 2,586 eligible; 439 IDW misses; 133/133 hidden extremes missed; 2,453 others, 306 missed; 30.3%; no ceiling violations; no duplicate site-days | Correct (reproduced) | Pinned in the unit test |
| 2 | The 100% follows from IDW's construction; the empirical finding is how often the limitation occurs (30.3% of misses) | Correct and important | Figure 2 now leads with "Hidden extremes are 30.3% of all IDW misses" |
| 3 | Figure 1b: 10.3%, 67.6%, 52.6%; 8.5% of eligible highs excluded, 37.5% of hidden extremes excluded | Correct (reproduced) | Figure 1b leads with the three numbers |
| 4 | Prevalence ratio (106/161)/(177/1724) = 6.41; not causal, related by construction | Correct and important | On the figure, with "a selection effect, not a cause" |
| 5 | Severity: 83 hidden extremes at 40 or more, 55 at 45, 36 at 50, 28 at 55.5, 10 at 75, 4 at 100 | Correct (reproduced) | `development_findings.csv`; Claude adds the median, 41.9 µg/m³: half lie within 6.4 of the line, so state both |
| 6 | Strongest case: 06-051-0001, Oct 23, 2020, truth 295.2, IDW 18.8, highest neighbor 24.9 (93.6%, 11.9x); validate before use | Numbers correct; the caution was right, and the validation fails it as a poster case | Claude's check of the raw AQS rows: that day's only reading is a Teledyne T640X (method 738). On 11 smoky sampling days that autumn, the collocated filter FRM (method 145) read 0.47-0.78 of the T640X (median 0.54). EPA found large T640 artifacts in smoke (Long et al. 2023). The figure now annotates Spanish Fork, UT, Sep 14, 2018 instead: filter 71.5 and beta monitor 68.6 agree; five neighbors 23-76 km away all read 9.6 or less; both days carry AQS exceptional-event flags ("Included") |
| 7 | Radius table: 183,599 vs 209,059 West site-days; 81.5% vs 92.8% coverage; 16.88% vs 16.98% miss; 5.18% vs 5.08% false positives; common 2,358: 398 vs 402 misses, 4 detected-to-missed, 0 the other way; added highs' median nearest neighbor 90.7 km | Correct (reproduced from `pilot/radius_validation.csv` and the radius rows) | Keep 200 km as a coverage stress test, never as an accuracy gain (the v12 framing); table in `development_findings.csv` |
| 8 | `design_config.json` still says 150 km, so the 200 km figures are proposed | Correct; already stated | Team decision Dec 15 |
| 9 | 71.7% of development site-days come from 2020; 2019 tiny | Correct (0.7166; 2019 has 7) | Documented; describe the data as 2018-2020 observations, not three balanced years |
| 10 | The two largest hidden extremes share one monitor | Correct | Also both rest on the same disputed instrument (row 6) |
| 11 | Withheld monitors are not unmonitored communities; preferential sampling (Gelfand et al. 2012) | Correct and important | Limitation added; Claude adds Diggle et al. 2010 and Brusco and Berrocal (2026, arXiv 2610.22577): California PM2.5 monitors are placed preferentially, often to catch extremes, and ignoring it changes exceedance maps |
| 12 | Equal family weighting does not justify generalizing to future fires | Correct; Claude's v14 text overstated it | Fixed in `research/TOPIC_AUDIT_v14.md`, `pilot/README.md` and the plan text |
| 13 | Considine 2023, Xu 2023 Nature, McGuire 2026 JGR, Liu 2024 IJWF, Gelfand 2012 | Correct (each opened) | Nuance: Considine's reference monitors were USFS AirFire temporary smoke monitors, not EPA's; Xu's "substantially understate ... during some extreme PM2.5 periods" comes from a model trained without the nearby stations, the closest published analog of our withheld design; McGuire finds correlation between monitors falls steadily beyond about 8 km in regional smoke |
| 14 | Figure fixes: lead with 30.3%, less empty space, less "USG+", annotate a verified case, vector export; restructure 1b | Correct, minor-to-moderate | All done; PNG, PDF and SVG |
| 15 | 28/28 unit tests | Partially correct | That is the `pilot/tests` suite; the full v14 suite was 34 (6 in `episodes/tests`). v15: 51 (42 pilot, 9 episode) |
| 16 | Inconsistent estimator export (`10_score.py` line 586): `frame_bound` from the used estimator, `frame_bound_half_width` from the paired one | Correct and important | `frame_estimate`, `frame_bound`, `frame_bound_half_width` now all describe the estimator used; `paired_frame_*` and `known_frame_*` name theirs; e2e checks consistency |
| 17 | Automatic fallback substitutes an unapproved estimator | Correct and important | `bootstrap_lib.choose_frame_estimator`: the scorer stops; `--accept-estimator-deviation` reports the paired estimator labeled PROTOCOL DEVIATION; unit tests and two e2e checks |
| 18 | Outdated wording in `13_freeze_plan.py` (location not given) | Correct | Claude found it: the primary-interpretation text still said ±9.3 points, outcomes in [-1, 1] and "recorded AI answers"; the estimator text described the fallback; a key was still named `assumption_free_reference`. The same "recorded answers" phrase sat in a `bootstrap_lib` docstring and two README paragraphs. All fixed; plan refrozen |
| 19 | "The previous six code-audit concerns remain relevant" | Unsupported as delivered | The attachment names three; the other three are not stated, so they cannot be checked |
| 20 | 2,339 vs 2,358: training excludes 20 engineering-pilot targets and includes one Southeast row | Correct (reproduced: 13-303-0001, 2019-12-05) | `portfolio/SOURCE_POPULATIONS.md` |
| 21 | P0: probe controls and integrity | Correct and important | Iris positive control, permutation null, optional post-cutoff control rows, a confirmatory-frame stratum, prompt hashes in the key, refusals for missing, extra, duplicated or re-prompted answers and mixed models, INCONCLUSIVE on low parse rate or truncation. Claude found a real v14 defect: one row could be drawn into two strata, making identical prompts |
| 22 | P0: written TSA clarification on the reference dataset; P0: independent reviews | Correct | Team (`portfolio/COORDINATOR_EMAIL_DRAFT.md`; `episodes/review_packet/`) |
| 23 | P1: radius comparison, severity, case validation, headlines; P2: annual imbalance, monitoring-location limits | Correct | Done (rows 5-11) |
| 24 | Supplement: 278 reviews in total | Correct arithmetic ((56 + 83) x 2) | Claude's recommendation in `portfolio/DECISIONS_DEC15.md`: primary first; a Dec 8 checkpoint for the supplement |
| 25 | Readiness scores (96, 94, 91, 93, 84, 0, 0, 0) | Subjective | Agreed message: stop building methodology, run the experiment |
| 26 | Do not add models, arms or statistical complexity | Correct | v15 adds no arm, model or estimator; only integrity checks, one descriptive sensitivity and a data converter |

## Claude's own errors this round

1. v14 wrote that equal family weighting means "the claim generalizes over events" (topic audit) and "the claim
   matches the unit it generalizes over" (pilot README). Weighting decides how events count, not whether
   results transfer to future fires.
2. The v13 note (row 12) said the bound wording was fixed "in scorer, plan and README". The plan text and a
   library docstring still said "recorded AI answers" through v14.
3. v14 designed the automatic fallback and the mixed export that ChatGPT caught (rows 16-17).
4. v14's probe could draw one EPA row into two strata (duplicate prompts that would count one recall twice).

## New findings beyond the audit

- **Truth instrument.** Of the 133 development hidden extremes, 114 rest on filter, beta or other non-T640
  instruments, 15 on a T640 alone, 4 on a T640 plus another instrument. Under the harshest rule (T640-only
  readings halved; mixed days take the non-T640 reading) 120 of 133 remain hidden extremes. In the 2021-2025
  automated frame, 172 of 177 hidden extremes rest on non-T640 instruments. The concept survives instrument
  doubt; single cases need checking (`pilot/21_truth_instrument_audit.py`).
- **AQS API differs from the published files.** It returns one 24-hour row per pollutant standard (eight for
  one instrument-day) and spells event types differently. `episodes/00_aqs_api_to_csv.py` converts it,
  checked against the live API and the 2020 file.
- **A contamination-free test is possible.** Washington's Department of Ecology reported "Unhealthy to Very
  Unhealthy" smoke across eastern and central Washington on Aug 3, 2026, after Haiku 5.5's June 2026 cutoff. AQS posts data "6 months or more" after
  collection, so those days can serve as probe controls and as an optional post-cutoff replication in early
  2027 (`portfolio/STUDY2_POSTCUTOFF_PLAN.md`).
- **The literature asks for this project.** Huang et al. (2026, arXiv 2607.07951) close by calling for
  foundation models "augmented with spatial context" because their stations were treated independently.
  Full map in `research/FUTURE_WORK_MAP.md`.
