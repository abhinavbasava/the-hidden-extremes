# Protocol approval record

A file hash proves that a file did not change. It does not show who agreed to
it or when. This record does. Both partners fill it in, separately and in
their own words, before any confirmatory generation. `pilot/13_freeze_plan.py`
copies the status and this file's SHA-256 into `analysis_plan.json`. In
confirmatory mode the freeze step, the generator and the scorer all refuse
unless the status is "approved" and this file still has the frozen hash, so
edit it only before the confirmatory freeze (v11).

v13: the table must hold every required row exactly once (v15: 20 rows, adding "Integrity rules") (`protocol_lib.REQUIRED_ROWS`), each
dated with a real calendar date and followed by that partner's initials (for example
`2026-12-14 AB`), with different initials for the two partners and no date in the future.
A date and initials show agreement inside this team's workflow; they are not a signature or
authentication.

v12: the status line alone no longer passes. `pilot/protocol_lib.py`
(`check_approval`) reads every row of the table below and refuses the
confirmatory freeze unless each row has a frozen value and a dated entry
(YYYY-MM-DD) from both partners, and unless the rows that name a file or a
setting contain what is actually being frozen: the design-config SHA-256, the
prompt-file SHA-256, the comparator-prediction SHA-256, the exact model
snapshot, the registry SHA-256 and the sampling seed. Paste the values that
`13_freeze_plan.py --mode confirmatory` prints when it refuses.

**Status:** not approved (engineering pilot only)

| Item | Frozen value (fill in) | Abhinav (date, initials) | Pratyush (date, initials) |
|---|---|---|---|
| Design configuration (file SHA-256 of pilot/design_config.json: neighbor radius, footprint, thresholds, years) | | | |
| Primary interpretation (PROPOSED v13: the reviewed historical frame of families is the primary claim, with the conservative frame bound; the Q1 t and sign-flip rule is a generalization diagnostic) | | | |
| Primary population (region, months, adjudicated eligibility; "eligible, adjudicated regional wildfire-smoke events", not all isolated extremes) | | | |
| Analysis unit and weighting (family, equal weight; design-weighted within family if strata are oversampled) | | | |
| Primary contrast and metric (arm_b minus IDW, smoke-supported 35.5-threshold-high site-day miss rate (study-defined POC median, not official AQI category)). Estimator, PROPOSED v14: write "known-frame" (design-weighted AI miss rate minus the exact frame IDW miss rate; paired estimator as support) or "paired" | | | |
| Q1 rule, now a generalization diagnostic (unit t interval and sign-flip test: exact enumeration up to 20 nonzero units, 200,000 Monte Carlo draws above), its stated assumption, and the tipping-point report | | | |
| Q2 (5 and 9 points): descriptive sensitivity only, no claim | | | |
| Key secondary: ceiling recovery with false alarms, unit counts and missing answers (descriptive) | | | |
| Guard (20 units, 5 nonzero-net units, no zero spread) | | | |
| Episode list, low-day footprint rule and family registry (file names and SHA-256) | | | |
| Localized-extremes supplement: adopt (separate review, excludes primary site-days) or defer, decided before any AI output | | | |
| Sampling design: strata, caps (low cap; open-high cap or "all" for a census of highs, PROPOSED v14; ceiling highs always census), seed, inclusion probabilities | | | |
| Generation (reconciled v18.3 with the Dec 11 decisions): Anthropic; Claude Opus 5.5 (claude-opus-5-5, pinned dateless model ID); API 2026-10-21; temperature omitted; adaptive thinking (always on); 3 repeats; June 2026 training-data cutoff. PROPOSED: effort **max** preselected as the intended primary, with a 65,536-token starting cap; the four-effort 2020 sweep (medium/high/xhigh/max) is sensitivity and operational calibration only and never selects effort by accuracy; engineering gates before approval: exact returned model, at least 99% strict-JSON parsing in every condition, zero max-token stops; fall back to xhigh only through a documented amendment if max fails those gates after an adequate cap and a complete rerun. Write the final effort and max_tokens here. | | | |
| Budget (number of requests, estimated cost) | | | |
| Prompts (file SHA-256) | | | |
| Comparator predictions (file SHA-256) | | | |
| Missing-output policy (high day: miss; low day: bounds) | | | |
| Secondary detection benchmark: adopt or drop (if adopted: detector predictions SHA-256 from 17_detection_benchmark.py) | | | |
| Neighbor radius decision (reconciled v18.3: choose from 50, 100, 150 or 200 km after the development-only pairwise comparisons 50/100, 100/150 and 150/200 on 2018-2020 data from 18_radius_validation.py; prefer the smallest radius that keeps defensible coverage; if 150 or 200 km, name the estimand regional sparse-network reconstruction and report performance by nearest-neighbor distance band) | | | |
| Integrity rules (PROPOSED v16.1): (a) known-frame estimator stops on integrity failure; paired estimate only with --accept-estimator-deviation and labeled PROTOCOL DEVIATION; (b) freeze the dated EPA 88101 method-code map SHA in analysis_plan.json and stop on any unmapped 2018-2025 code; (c) primary site-day truth is median of retained POC-level 24-hour averages (median within site/date/POC, then median across POCs), with maximum-POC and non-T640 sensitivities; if authoritative date-ranged AQS Primary Monitor Periods are obtained, also run the Appendix N-inspired primary-POC/collocated-fallback sensitivity; (d) audit target AND selected-neighbor methods; any changed neighbor network requires regenerated inputs/prompts/AI outputs for a full AI comparison; 0.75/0.60/0.50 are stress scenarios, not corrections; (e) each reviewer supplies two distinct sources for every West keep/merge; kappa on substantive West candidates only, scope exclusions separate, exact merge targets reported; (f) arm_b - ctx_reg is exploratory/unequal-information; arm_n_masked - IDW is the shared-input comparison; (g) repeat-consistent direction is descriptive, not a significance test or winner declaration; bound covers high-day design sampling only; (h) pair family-weighted miss with family-weighted false-alarm price/missingness scenarios and show design-weighted SEDI with answered-low coverage; (i) memorization probe before generation and narrow interpretation; (j) Study 2 is optional out-of-time replication, not proof of no contamination; (k) masked prompts are identifier-masked, not guaranteed unidentifiable | | | |

## Record of edits to unsigned rows

- 2026-12-12 (v18.3, before any signature): the Generation and Neighbor radius rows were rewritten to match
  the Dec 11 decisions in `portfolio/DECISIONS_DEC15.md` and `portfolio/OPUS_55_MIGRATION_AND_CALIBRATION.md`
  (Max intended, 65,536-token starting cap, four radii). No row had a date or initials. The old text proposed
  8,192 tokens, effort chosen from 2020 error, and only 150 or 200 km (ChatGPT Dec 12 audit, Issue A).

## Notes on disagreements and how they were settled

(Write here, dated. Do not edit earlier entries; add new ones.)
