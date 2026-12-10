# The Hidden Extremes: Current Confirmatory Protocol

**Version:** v18.3 engineering draft  
**Last reconciled:** December 10, 2026  
**Status:** NOT APPROVED. Claude Opus 5.5 is the selected proposed primary model, but effort calibration and joint protocol approval remain outstanding. No confirmatory AI generation has been authorized or completed.  
**Source of truth:** `pilot/design_config.json`, `pilot/analysis_plan.json`, `pilot/model_config.py`, `PROTOCOL_APPROVAL.md`, and the frozen registry/sample manifests. This document explains the design; it does not override those files.

## 1. Research question and scope

**Question.** When a PM2.5 observation at an EPA monitoring site is withheld, can a general-purpose language model estimate a smoke-supported high-concentration site-day using nearby monitoring observations and environmental context, and how does its threshold-detection performance compare with inverse-distance weighting (IDW)?

The project studies a historical, reviewed frame of eligible Western U.S. wildfire-smoke episodes during 2021-2025. It does not claim to represent every wildfire, every U.S. region, communities without monitors, wildfire-attributed PM2.5 alone, or public-health decision performance. The measured outcome is total PM2.5 on a day with Medium or Heavy NOAA Hazard Mapping System (HMS) smoke over the target location. HMS overhead is not by itself proof of surface smoke; human adjudication must assess whether smoke reached the ground.

The confirmatory population is proposed, not yet approved: West region, all months, 2021-2025, eligible site-days in human-adjudicated wildfire-smoke episode families. May-October and July-October are predeclared seasonal sensitivities, not alternative primary populations.

## 2. Reference observations and eligibility

The source pollutant is EPA Air Quality System (AQS) parameter 88101, PM2.5 local conditions. The outcome label is **35.5-threshold-high**, not an official EPA AQI-category assignment, because the primary study reference is a median across POC-level site-day summaries rather than the designated-primary/combined site record. The site-day builder retains 24 HOUR and 24-HR BLK AVG records, excludes Event Type `Excluded`, requires Observation Percent of at least 75, and excludes original unaligned Teledyne T640/T640X method codes 236 and 238. All retained method codes must be present in the dated EPA 88101 method map. Unknown, missing, or non-integer codes stop the build.

**Study-defined reference.** First take the median of retained daily values within each site/date/POC; then take the median across POCs at that site/date. This is the project's reproducible research summary. It is not asserted to be EPA's designated-primary-monitor value, official combined site data record, or NAAQS design-value input. POC distinguishes monitor series; POC 1 does not mean primary. Do not use lowest POC as a proxy for the designated primary monitor.

Before confirmatory generation, run maximum-POC and non-T640 reference sensitivities, obtain authoritative date-ranged AQS primary-monitor-period records for every site/date in the sensitivity frame, run the optional Appendix N-inspired primary-POC/collocated-fallback sensitivity using only the designated primary POC and explicitly documented collocated POCs, each with an EPA method type of FRM, FEM, or ARM, and run the target-plus-neighbor method-class audit. The daily AirData file alone does not contain the date-ranged primary designation. Do not use POC 1, the lowest POC, or a current-only primary flag as a historical proxy. The 0.75, 0.60, and 0.50 T640-only multipliers are illustrative stress scenarios, not validated corrections.

An eligible target site-day must:

- fall within the selected same-day episode footprint (currently 150 km from a same-day episode high site);
- have Medium or Heavy HMS plume density over the target;
- have a finite study-defined reference value;
- have at least three and at most five selected other EPA sites, 10 km to the frozen maximum radius away, with same-day values; and
- fall in the confirmatory years 2021-2025.

The current `design_config.json` uses a 150 km neighbor maximum, five nearest neighbors, at least three neighbors, and a 150 km episode footprint. A 200 km alternative is being evaluated. The team must choose the radius before confirmatory AI output. Any radius change requires rebuilding the registry, neighbors, IDW, contexts, comparator, prompts, sample, manifest, hashes and figures. Do not mix 150 km and 200 km artifacts.

A **threshold-high** target is a study-defined site-day median of at least 35.5 µg/m³. This is the AQI breakpoint used for a consistent research threshold, but the median across POCs is not itself an official EPA site AQI value. A **hidden extreme** is a threshold-high target for which every selected neighbor is below 35.5 µg/m³. The threshold rule compares raw values with 35.5; the EPA one-decimal truncation gives the same classification on this 0.1 breakpoint grid. The sampler refuses IDW values in the narrow rounding-ambiguity interval it identifies.

## 3. Neighbor methods and AI conditions

Every target site's records are withheld from the target prediction. The five nearest eligible other sites are selected from the frozen same-day source frame. IDW uses inverse-square distance weights on the same rounded neighbor distances and values that are supplied to the model.

Five conditions are fixed; no sixth arm is proposed:

1. `arm_a`: target identifiers only, no measurements or environmental context.
2. `arm_n`: identified target plus neighboring site-day values and distances.
3. `arm_n_masked`: same neighbor values and distances without explicit target place/date identifiers.
4. `arm_b`: identified target, neighbors, HMS plume density, weather, wind direction and neighbor bearings.
5. `arm_b_masked`: the same environmental context without explicit target place/date identifiers.

`arm_n_masked` versus IDW is the shared-input comparison. `arm_b` versus contextual regression (`ctx_reg`) is exploratory and remains unequal-information. The regression receives the same eight-point wind-direction category as `arm_b`, encoded as circular sine/cosine features, but it does not receive individual neighbor bearings or individual neighbor values. Do not present that contrast as a fair model-class comparison.

Identifier-masked does not mean anonymous or guaranteed unidentifiable. Context can reveal location or event. An identifier effect may be consistent with recalled event knowledge but does not prove memorization.

## 4. Generation and missing-output rules

Each target-condition combination receives three independent fresh requests with no chat history. The exact provider, pinned model ID, temperature handling, effort/thinking mode, maximum tokens, order seed, prompt hashes, input hashes and returned model IDs must be frozen before confirmatory generation. API keys remain environment variables and are never stored in project files.

### 4.1 Primary model and API configuration (v18.3 proposal)

The selected primary model is Claude Opus 5.5 (`claude-opus-5-5`) for all five AI conditions. Haiku and Opus responses must never be mixed in a primary estimate. The API version is pinned to `2026-10-21`; temperature is omitted; adaptive thinking is explicitly sent as `thinking={"type":"adaptive"}`. Opus 5.5 thinking is always on. The generator and memorization probe must not send `thinking=disabled` or `thinking=between_tools`.

The model's documented training-data cutoff is June 2026. Every 2021-2025 confirmatory observation predates that cutoff, so the memorization probe remains mandatory. A negative probe does not prove absence of training exposure.

Effort is not yet frozen. A development-only calibration is proposed on the existing 50-target 2020 engineering dataset, primary `arm_b` condition, three repeats at medium, high, xhigh and max (600 requests total). All four settings will be reported on MAE, RMSE, high-day miss rate, low-day false-alarm rate, parse coverage, max-token stops and repeat variability. One setting will be selected using a predeclared rule and frozen before any confirmatory output. The calibration is model selection, not independent scientific evidence.

Project `max_tokens` floors are 2,048 (medium), 4,096 (high), 8,192 (xhigh) and 16,384 (max). These are conservative project guardrails, not Anthropic API requirements; increase them if the five-request smoke test or calibration reveals truncation. The five-request smoke test must verify returned model, request ID, token usage, stop reason, parseable text and API version. The model configuration code hash is frozen alongside the generator and retry-policy hashes.

A response is parsed only from valid text output matching the strict JSON-number schema. An answer is available for a target-condition only when at least two of three repeats parse; the value is their median. An unparsable response is retained as a result and is not silently retried. Network failures may be retried under the generator's fixed retry policy; a run with missing request rows is incomplete and must resume before scoring.

On a high site-day, an unavailable model estimate counts as a miss under the predeclared policy. On a below-threshold site-day, missing answers are not silently treated as quiet: report all-missing-quiet and all-missing-alarm bounds, plus answered-case rates and coverage.

## 5. Sampling and estimands

The sampler stratifies within each reviewed family by high/low and ceiling/non-ceiling status. Ceiling highs are a census by default because IDW cannot cross its highest-neighbor ceiling. Other cells are simple random samples without replacement under the predeclared cap and seed. Non-ceiling high cells may be sampled or censused using the predeclared open-high cap. The sample manifest records cell population counts, sample counts, inclusion probabilities, design weights, IDW frame miss counts, seed, radius/config hash and registry hash.

**Primary contrast:** `arm_b` minus IDW on the smoke-supported high-day miss rate. The proposed known-frame estimator is the design-weighted AI miss rate minus the exact IDW miss rate over the eligible frame. The finite-frame design bound covers the high-day design-sampling component only, conditional on selected reference values and realized AI outputs. It does not remove measurement, adjudication, generation, selection, or external-generalization uncertainty. A census of highs removes only the high-day sampling component.

**Analysis unit:** reviewed smoke-event family, equal weight per family. Site-day pooled and episode-level estimates are sensitivities. The Q1 t/sign-flip result is a generalization diagnostic with stated assumptions, not the primary finite-frame claim and not a guarantee against rare extreme families. Q2 equivalence at ±5 and ±9 percentage points is descriptive sensitivity only.

The single-repeat estimates are reported separately. A repeat-consistent direction is described only if the finite-frame bound excludes zero and all three single-repeat estimates have the same sign. This is not a significance test, practical-effect threshold, or declaration that the project will win.

## 6. Secondary performance and integrity checks

Pair the family-weighted miss result with family-weighted false-alarm rates on answered smoke-supported below-threshold days. Also report family-weighted missing-answer scenarios and design-weighted scorecard rates. SEDI is design-weighted and conditional on answered low days; report low-day coverage and missingness scenarios. These are descriptive, not additional hypothesis tests.

The contextual regression is secondary/exploratory and information-asymmetric. A detection-only benchmark, if retained, is flags-only and belongs in the appendix. Memorization probing occurs before confirmatory generation with the exact frozen model settings; a positive result is evidence of possible recall, while a negative result does not prove no exposure.

Two reviewers independently adjudicate all 56 candidate episodes without seeing each other's decisions or any AI outputs. The four Southeast candidates are scope exclusions, not smoke adjudications, and are reported separately. For each West keep/merge, each reviewer must provide two distinct source URLs actually read and mark surface-smoke evidence yes. Alternative explanations (inversion, dust, fireworks/local burning, industrial sources, faulty monitor) must be considered. Cohen's kappa and raw agreement are computed on substantive West candidates only; exact merge-target agreement and surface-smoke agreement are separate. Disagreements are resolved in writing before registry creation.

## 7. Current gates and non-claims

- `PROTOCOL_APPROVAL.md` is not approved; no row may be pre-filled as if both partners agreed.
- The 150 km versus 200 km choice is pending actual reviewed family counts and both partners' decision.
- The full 2018-2025 raw AQS archive method-code inventory has not yet been rerun in this environment. The fail-closed map is in place, but historical code coverage is not certified until those raw archives are processed.
- Target-plus-neighbor method-class sensitivity requires the raw 2018-2025 AQS archives and the rebuilt final-radius registry. No result is claimed here. The date-ranged primary-monitor-period export is also outstanding; the optional Appendix N-inspired sensitivity cannot run until it is supplied.
- No Opus 5.5 five-request live API smoke test, effort calibration, memorization probe, throughput pilot, or confirmatory generation is completed by this document. No paid API requests have been made under the Opus configuration.
- The coordinator's structured CSV delivery and state-advisor approval questions remain unanswered.
- Study 2 using post-cutoff 2026 observations is optional future work, not a prerequisite for Study 1 and not proof that historical contamination is absent.
- No portfolio, poster, or semifinal performance result is yet established by the engineering tests.

**Freeze rule:** both partners must approve every required row in `PROTOCOL_APPROVAL.md` with actual dates and distinct initials. The freeze script must verify all file hashes and exact settings. Only then may confirmatory generation begin.

## Export rule (v18.3)

Only `pilot/22_ai_dataset_summary.py` in its default mode produces the competition dataset, and only from an
approved confirmatory plan, live-transport rows and a passing validator postflight. Engineering-pilot and
fixture exports are stamped NOT_FOR_SUBMISSION on every row.
