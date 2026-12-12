# The Hidden Extremes | PROJECT_STATUS

**Snapshot:** December 12, 2026 (Eastern Time). **Main:** PR #9 is merged at `5dee74d0238489939a9dde0e2b20db12d789f6f0` (merge time 2026-12-12 00:53:51 UTC). The December 11 snapshot below was stale. **PR #9:** closed/merged. **PR #7:** remains an open draft; do not merge until it is rebased and its review-packet integration is verified. This branch contains documentation-only Step 1 updates; no scientific protocol or generation code is changed.

**Latest verified v18.2 release gate before the Opus migration:** run [#48667559156](https://github.com/abhinavbasava/the-hidden-extremes/actions/runs/48667559156) passed 149 unit tests, 31/31 pipeline self-tests, 117/117 fast synthetic E2E checks, 117/117 full synthetic E2E checks and independent preflight. These are software checks, not AI research results. Preserve the artifact before its December 24 retention expiry.

**PR #9 migration CI:** GitHub Actions run [#48703955389](https://github.com/abhinavbasava/the-hidden-extremes/actions/runs/48703955389) now reports its `validate` job as completed successfully. PR #9 is merged. This verifies the reported engineering validation job only; it does not establish live Opus performance, scientific validity, or completion of the AI experiment. No live Opus smoke test, memorization probe, development generation, or confirmatory generation has been completed.

**Actual AI research results: none.** No live Opus smoke test, memorization probe, development AI generation, or confirmatory AI generation has been completed. No claim that AI can reconstruct PM2.5 extremes is currently supported by model results.

## Opus 5.5 model decision and migration

- Primary model: Claude Opus 5.5, API ID `claude-opus-5-5`; Haiku outputs will not be mixed into the primary study.
- API version: `2026-10-21`; temperature omitted; adaptive thinking; every live returned model must exactly match the requested pinned ID.
- **Generation configuration is not frozen.** PR #9's description lists `max_tokens=8192` as provisional and explicitly leaves effort unfrozen. `PROTOCOL_APPROVAL.md` also lists 8,192 provisional, while `analysis_plan.json` has `max_tokens:null` and `effort:null` even though its explanatory settings note describes Max/65,536 as intended. Reconcile the plan, generator, probe, and dated partner approval before any live generation. Do not describe Max/65,536 as an approved setting.
- The 20-request live configuration smoke is five conditions × four effort levels. It has not been run.
- The 170-case memorization probe is required before confirmatory generation and must use the exact model/effort/token settings that are reconciled across the generator, plan, probe, and dated partner approval. It has not been run; do not assume Max/65,536 is frozen.
- The 2020 engineering frame contains 50 distinct target site-days and 250 unique prompts. Three repeats × five conditions = 750 response rows per effort; four efforts = 3,000 rows but still only 50 environmental site-days.
- The four-effort development sweep occurs only after the radius decision and rebuild. It is a sensitivity/operational analysis, **not** an accuracy-based effort-selection exercise: all 2020 targets predate Opus's June 2026 training-data cutoff and may have appeared in training. Max remains the team's intended/requested primary setting, but it is not frozen or approved; any change to that intended choice requires a documented partner-approved amendment.
- Reliability gates: exact returned-model match, at least 99% strict-JSON parsing in every condition, zero max-token stops, and at least two valid responses out of three per target-condition.
- The 750 Max responses inside the 3,000-request sweep also serve as the throughput pilot. Do not run a duplicate 750-request pilot.

## Competition and scientific status

- **Coordinator clarification:** the seven-part email to `events@nctsa.org` was sent December 9 and a follow-up was sent December 12. No reply was found in Gmail as of December 12, 10:33 a.m. ET. A separate narrow rules-clarification request was sent to National TSA at `general@tsaweb.org` on December 12. No written interpretation has been received; the 500-row artifact, row-identity, supporting-data, and file-delivery questions remain open.
- **500-row safeguard:** the confirmatory competition exporter hard-fails below 500 distinct target site-days and cannot lower that floor. This is a conservative project standard, not an official TSA definition. The 2027–2028 guide (p. 147) requires a data source with at least 500 rows; the official annual theme separately requires one AI-generated climate/environmental dataset. The identical 500-row sentence appears in the 2023–2024 guide (p. 133) and 2025–2026 guide (p. 135), both before the current AI-generated-dataset theme. This establishes that the row-count clause is longstanding, but does not define a row as a unique site-day or specify which submitted artifact must contain the 500 rows. The current pilot has 50 physical target site-days, 250 target-condition records, and 750 raw model responses; repeats and prompt conditions do not create new physical site-days. Conservative project policy: build at least 500 unique target site-days into the analysis-ready AI-estimate dataset, keep the raw response ledger as provenance, and never count repeats as extra site-days. This row-count safeguard is separate from statistical independence: the primary analysis still uses smoke-event-family clustering.
- **Episode review:** 56 candidates total: 52 substantive Western candidates and four Southeast scope-only exclusions. Both reviewers must independently review all 56 (112 individual reviews); the latest records remain 0 complete. PR #7 proposes chronological reduced-disclosure packets that hide peak values and proposed families. They contain 56 blank rows each, but both partners must agree before use and the merge workflow still needs an integration test.
- **Radius:** 150 km remains active, not finally approved. New literature makes the 150/200-only comparison insufficient. Evaluate 50, 100, 150 and 200 km using development-year data, with distance-stratified performance. McGuire et al. (2026, [DOI 10.1029/2026JD046306](https://doi.org/10.1029/2026JD046306)) reports strong smoke-type dependence in Colorado: regional-smoke correlations weakened beyond roughly 8 km, while long-range transport retained stronger correspondence up to roughly 50 km. This does not dictate our radius, but 150-200 km must be framed as regional sparse-network reconstruction, not local interpolation.
- **Reference integrity:** the target-plus-neighbor T640/T640X audit, full method-code inventory and date-ranged EPA Primary Monitor Periods export remain outstanding.
- **Additional baseline under evaluation:** ordinary kriging is a possible exploratory third conventional comparator, motivated by a 2026 PM2.5 imputation study ([Scientific Reports, DOI 10.1038/s41598-026-55848-4](https://doi.org/10.1038/s41598-026-55848-4)). It must be fitted on development data only and omitted if sparse-neighbor estimates are unstable. IDW remains the primary comparator.
- **Protocol approval:** 0/20 rows complete. `PROTOCOL_APPROVAL.md` remains not approved.
- **Winner benchmarking:** the official [2026 national results portal](https://tsamembership.registermychapter.com/finalplacement/ntc2026) confirms the Data Science & Analytics HS top ten: 1) Lambert High School (GA), 2) Harmony School of Innovation - Fort Worth (TX), 3) Ronald Wilson Reagan High School (NC), 4) Central Academy of Technology and Arts (NC), 5) Middleton High School (FL), 6) Parkview High School (GA), 7) State College Area High School 11/12 Team 1 (PA), 8) Mountain Vista High School (CO), 9) Bergen County Technical School (NJ), 10) State College Area High School 11/12 Team 2 (PA). The actual top-three national project files/posters are not in the collection, so placements are verified but the top-three work has not been forensically audited. Accessible full portfolio audits include Lucas Weatherwax (2026, national Top 24) and Bothell High School (Washington state first, not national first). Reagan is the strongest local placement benchmark.
- **Deliverables:** no final portfolio PDF, one-page poster PDF or six-minute poster talk exists. The guide requires an oral poster presentation for the top 24; the top 12 advance to a two-hour onsite semifinal challenge with a 250-word synopsis and visualization.

## Competition calendar and immediate next steps

- North Carolina State Conference: **April 15-17, 2027**; registration deadline **February 26, 2027**. Confirm any earlier event-specific project submission deadline with the advisor.
- National TSA Conference: **June 23-27, 2027**. The official preconference component upload window is **May 17-19, 2027**; the upload is online only and late/email submissions are not accepted. Prepare and verify the PDFs before the window opens.

1. Preserve PR #9's successful validation artifact and reconcile the provisional 8,192-token / unfrozen-effort description with the analysis plan, generator, probe, and partner approval record before any live API call. PR #9 is already merged; do not attempt to merge it again.
2. Decide with both partners whether to use PR #7's reduced-disclosure packets; test the merge script with synthetic completed reviews before starting. Then each reviewer independently completes all 56 rows with two distinct sources for each Western keep/merge.
3. After the API budget and exact model/effort/token settings are reconciled and approved, run the 20-request Opus configuration smoke and 170-case memorization probe at the approved settings. No confirmatory data are involved.
4. Run the 50/100/150/200 km radius sensitivity on 2018-2020 development data; complete the target-plus-neighbor instrument audit and obtain the primary-monitor-period export. Choose the radius jointly and rebuild every dependent artifact.
5. Run the 3,000-request four-effort development sensitivity sweep after the radius rebuild. Max is the intended primary; do not select effort by lowest 2020 error.
6. Obtain the coordinator's written 500-row/file-delivery clarification, complete all 20 approval rows, finalize a reviewed 2021-2025 frame with at least 500 distinct site-days under the conservative project standard, and refreeze every hash.
7. Only after approval, run confirmatory generation and analysis. Then complete the portfolio, poster, six-minute oral presentation and timed onsite semifinal drills.

## Historical v18.2 snapshot (December 8, 2026; superseded by the current status above)

**1. Verified repository state.** The v18.1 release on PR #6 has 282 project files in its ZIP matching the v18 Git release. The v18.1 logs report self-test 31/31, 110 unit tests, end-to-end 107/107 (31 refusal checks), preflight PASS and clean-room restoration 1,838/1,838. The end-to-end suite uses a synthetic provider; these are software checks, not AI research findings. GitHub reports PR #6 open, unmerged and targeting `main`.

**2. v18.2 code changes in this branch.**
- `aggregate_lib.frozen_run_problems` now checks provider, exact model, temperature, max tokens, repeats, order seed, effort, thinking and the generator script hash against the frozen plan. Confirmatory plans fail closed if any required setting is absent.
- Added regression tests for each frozen-setting mismatch and missing confirmatory settings.
- The design-weighted smoke-density and nearest-neighbor strata now report answered-low false-alarm rates plus all-missing-low-quiet and all-missing-low-alarm endpoints.
- Added end-to-end assertions for the stratum formulas.

**Validation status:** these v18.2 changes have been committed to the PR branch, but the new tests have not yet been executed in a Python-capable environment. Do not describe v18.2 as test-passing until the self-test, unit suite, end-to-end suite and preflight are run against this exact commit.

**3. Outstanding human tasks.**
- Coordinator email: Gmail draft exists, but its recipient is blank and it has not been sent.
- Independent review: 0 of 56 rows completed by either reviewer. The packet contains 52 substantive Western candidates and four Southeast scope-only exclusions.
- Radius: 150 km is still the current design configuration; neither partner has approved the final radius.
- Protocol approval: 0 of 20 rows complete; status remains not approved.
- Live API smoke test, memorization probe and engineering pilot: not run.
- Semifinal drills: 0 of 30 completed; `semifinal/DRILL_LOG.csv` contains only its header.
- National-winning portfolios/posters: Reagan and Central Academy's actual 2026 national entries have not been obtained and inspected.

**4. Unresolved scientific questions.**
- Target-plus-neighbor T640/T640X and reference sensitivity on the final reviewed registry.
- Episode adjudication, reviewer agreement and family merges.
- Radius choice and the rebuilt neighbor registry.
- Memorization-probe result and its limited interpretation.
- The coordinator's interpretation of the 500-row data-source requirement and structured-file delivery.

**5. Competition deliverables not yet produced.** No final portfolio PDF, poster PDF or six-minute presentation exists. The portfolio is the first advancement gate, selecting the top 24; the poster stage selects 12 semifinalists; the onsite semifinal identifies the top 10 finalists. Start the portfolio skeleton and semifinal practice now, in parallel with the research gates.

**6. Current analysis plan.** `pilot/analysis_plan.json` remains in `engineering_pilot` mode, with the 2020 development period and generation settings not yet frozen. `PROTOCOL_APPROVAL.md` remains not approved. Do not run confirmatory generation until both partners complete and approve the exact frozen protocol.

### Immediate next steps

1. Fill the correct recipient on the existing coordinator Gmail draft and send the rule questions.
2. Abhinav and Pratyush independently complete all 56 review rows without viewing the other's decisions.
3. Merge and adjudicate the reviews; then decide the radius and rebuild all dependent inputs.
4. Complete the target-plus-neighbor instrument audit, five-call live smoke test and memorization probe.
5. Run and review the engineering pilot.
6. Complete all 20 approval rows and refreeze before confirmatory generation.
7. Start semifinal Drill #1 and build the portfolio in the official guide's order.

## v18: ChatGPT v17 audit fixes (Dec 6, 2026)

- **Theme dataset now reproduces the analysis.** One shared parser and repeat rule (`pilot/aggregate_lib.py`,
  hash-bound in the plan): an estimate needs at least two valid repeats. The exporter refuses incomplete
  grids, mixed models, prompt-hash or parser disagreements, duplicate site-dates, mock rows and runs without
  a validator postflight. The e2e test checks that the exported file equals the scorer's estimates cell for cell.
- **Instrument sensitivity wording corrected.** Flips are rare among comparable site-days in the broad
  population; the non-T640 scenario drops 19.4% of 2021–2025 site-days, and robustness for the hidden
  extremes and families waits for the target-plus-neighbor audit.
- **Missing answers:** quiet/alarm scenarios for success ratio, CSI, F1 and frequency bias; coverage and
  weighted denominators in the strata.
- **Reproducibility:** `pilot/23_verify_sources.py --download-missing` rebuilds everything from an empty folder
  (download, extract, rebuild, content-hash check, environment record). The 2021–2025 archives match fresh
  EPA downloads. Clean-room result: `pilot/test_logs/cleanroom_v18.txt`.
- **Winners:** all 30 official 2024–2026 national placements retrieved (public pages); NC took 3rd (Reagan)
  and 4th (Central Academy) in 2026. NC State Conference: April 15–17, 2027, Greensboro.
- **Competition prep:** readiness matrix with acceptance tests (no speculative scores), 30-drill semifinal
  program with a drill log, 22 defense questions, responsible-use framework skeleton.

## v17: restored sources, rebuilt comparator, ChatGPT Dec 2–5 audit (Dec 5–6, 2026)

- **Sources restored and verified.** All 1,828 raw files named in the project's manifests (AQS daily PM2.5
  2018–2020, 1,096 HMS smoke days, 724 ISD-Lite station-years, the ISD station list, the site-day table)
  match their recorded SHA-256. Fresh downloads of the AQS archives and random HMS/ISD samples were identical
  to the live EPA and NOAA servers. Raw data stay outside GitHub; `pilot/23_verify_sources.py` re-verifies or
  re-downloads them. Report: `portfolio/SOURCE_RESTORATION_REPORT.md`.
- **Comparator rebuilt** under the wind-direction schema from the restored inputs: identical training rows
  (16,520), same selected variant, pooled leave-one-year-out miss 13.5% (v10 13.3%), false alarm 6.5%.
  Sensitivity reproduced exactly; plan refrozen; self-test 31/31.
- **Scorer:** adds RMSE, median absolute error, mean bias, F1, an always-high reference row and descriptive
  strata by HMS density and nearest-neighbor distance.
- **Theme file:** `pilot/22_ai_dataset_summary.py` writes `ai_generated_dataset.csv`, one row per distinct
  target site-day as a derived summary; which submitted artifact the 500-row rule applies to remains unresolved pending coordinator guidance.
- **Reference sensitivity on real data** (`portfolio/REFERENCE_SENSITIVITY_V17.md`): across 592,273
  site-days (2021–2025), switching truth from the POC median to the maximum POC, the non-T640 median or the
  approximate designated primary monitor flips high/low status on 167, 31 and 119 site-days. 2018–2020:
  146, 16 and 87 of 299,008. These counts cover comparable site-days in the broad 15-state population only;
  the non-T640 scenario drops 19.4% of 2021–2025 site-days, and robustness for the smoke, hidden-extreme and
  family populations is not yet established (corrected in v18).
- **Reports:** `portfolio/PROJECT_HISTORY_LEDGER.md`, `portfolio/WINNERS_AND_RUBRIC_DEC5.md` (verified placements and a readiness matrix; no speculative current or projected score), `research/LITERATURE_NOVELTY_DEC5.md`,
  `portfolio/THREATS_SCHEDULE_TASKS.md`, `portfolio/EXPERT_REVIEW_LEADS.md`,
  `research-audits/chatgpt_dec5/NOTE.md`.
- **New facts that matter:** Reagan HS (NC) placed 3rd nationally in 2026, so one of NC's three slots is
  contested by a podium team. AAPCA and Georgia EPD told EPA in 2026 that aligned T640 data still run high;
  EPA says an assessment is under way.

### Team gates, in order (unchanged by v17)

1. Send the coordinator email (an unsent draft is in Abhinav's Gmail).
2. Each partner reviews all 56 candidates alone (52 Western substantive candidates plus four Southeast scope-only exclusions); then merge (West-only substantive kappa).
3. Radius decision from reviewed family counts; rebuild registry, sample and prompts.
4. Five-request smoke test, memorization probe, 750-request pilot.
5. Date and initial the 20 approval rows; refreeze; only then confirmatory generation.

## v16.1: reference, review and scoring integrity (Dec 2, 2026)

The v16.1 working tree now contains the code and documentation changes described in
`research-audits/chatgpt_v16_1/NOTE.md`. A patch was generated against the exact PR #4 tree and passes `git apply --check` on a clean clone; the patch and full source ZIP are release artifacts. No GitHub branch or PR was created from this environment. This is an engineering patch, not protocol approval or a confirmatory-data release.

- **Reference wording corrected:** named and identifier-masked prompts describe a study-defined AQS site-day summary (median of retained POC-level 24-hour averages). They explicitly do not claim the study median is EPA's designated-primary or official combined site record. The current reference aggregation is not changed.
- **Important POC correction:** the supplied audit proposed a lowest-POC sensitivity as an Appendix N primary-monitor proxy. That is incorrect: EPA's Data Dictionary states POC 1 does not mean primary. No lowest-POC proxy is implemented. A true Appendix N-inspired sensitivity requires authoritative, date-ranged primary-monitor-period records covering every site/date; the code now accepts that export and refuses to infer missing periods.
- **Fail-closed method map:** both raw site-day builders and the raw-data branch of `13_freeze_plan.py` validate all retained 88101 method codes against the dated EPA map; fractional, missing and unmapped codes stop the build. Map completeness across the historical 2018-2025 source population remains unverified until all raw archives are processed.
- **Target AND neighbor audit corrected:** audit now uses the same 15-state neighbor universe as registry construction, validates the stored selected IDs/distances, refuses missing neighbor method metadata, and distinguishes neighbor ceiling status from the conjunction that defines a hidden extreme. It reselects the non-T640 neighbor network for the descriptive sensitivity.
- **Review gate strengthened:** merge and registry checks canonicalize URLs so tracking/query/fragment variants cannot be counted as two distinct sources. Existing West-only substantive kappa, four separate Southeast scope exclusions, exact merge-target agreement and two-source-per-reviewer rules remain.
- **Protocol and poster docs:** added `CURRENT_PROTOCOL.md`, `portfolio/POSTER_BLUEPRINT.md` (keeps environmental, economic, social and ethical impact lenses), and `research-audits/chatgpt_v16_1/NOTE.md`. Corrected the Bordt citation to the peer-reviewed COLM version. Updated the schedule so the 750-request pilot follows radius selection and a complete rebuild.
- **Plan and prompts:** regenerated `pilot/prompts.jsonl` from the corrected prompt code and reran `13_freeze_plan.py --reuse-collocated` to refresh `analysis_plan.json` and the evaluation manifest. The active radius remains 150 km; no protocol choice or model setting was approved.
- **Tests:** self-test **31/31**; final unit suite **70 passed**. A complete synthetic v16.1-core end-to-end run passed **93/93** with 1,875 fake-provider rows before the final FRM/FEM/ARM method-type suitability guard was added. The latest end-to-end rerun after that addition passed all registry, sampling, freeze and 1,875 generation checks, but its 20-minute execution window expired before scoring and terminal assertions; no failing assertion was recorded. The new sensitivity path is covered by the final helper/CLI tests. These are software fixtures, not real AI results. Logs: `pilot/test_logs/selftest_v16_1.txt`, `unit_v16_1.txt`, `e2e_v16_1_core_93_93.txt`, `e2e_v16_1_final_attempt_partial.txt`.
- **Human/data gates remain:** no partner reviews, coordinator reply, primary-monitor-period export, full raw 2018-2025 method-code inventory, target/neighbor audit on real archives, live API smoke test, memorization probe, 750-request pilot, signed approval or confirmatory AI generation has been completed. Current `design_config.json` remains 150 km; 200 km is a proposed alternative pending both partners' decision and a full rebuild.

**Bundle caveat (independently reproduced Dec 2):** `git bundle verify` succeeds against the existing working repository because its prerequisite objects are present, but a fresh clone from the bundle alone fails at prerequisite object `2fbc9838c3a515ddaa97198abc341125669f9104` while traversing commit `6b84af8c1565b7724e2a87a7e8440f7379e942c2`. This is an incremental bundle with external prerequisites, not proof of repository corruption. Regenerate a self-contained bundle from a complete clone with `git bundle create repo_v16.1.bundle --all` after the branch is committed.

## Dec 2 follow-up: contextual comparator parity and EPA reference snapshot

A second v16.1 code-review pass identified a real feature mismatch in the secondary contextual regression. The regression previously omitted the eight-point wind-direction category supplied to `arm_b`. The code now gives the regression that same categorical information using circular sine/cosine features plus an explicit missing-direction flag. North and northwest therefore remain adjacent in feature space. This partially closes the mismatch, but the comparator still does not receive individual neighbor bearings or values; `arm_b - ctx_reg` remains exploratory and is not a fair model-class comparison.

**Important: the checked-in comparator model, training table and predictions are now explicitly stale.** They were generated under the previous feature schema. The updated sensitivity and freeze scripts refuse those artifacts; rebuild the comparator from raw pre-2021 sources before any new freeze. The new plan/scorer also hash-bind the comparator model, training table, prediction tables and feature-building code. The shared-input secondary remains `arm_n_masked - IDW`.

The EPA live criteria-method table page date was refreshed to Dec 1, 2026. The checked-in 88101 lookup contains 42 codes, and all 42 match the current page's code list (no missing or extra codes). This is a snapshot refresh, not a completed inventory of every method code in the historical raw 2018-2025 archives.

The poster blueprint is revised to show a validated development case only as a clearly labeled inset, keep the primary miss-rate/false-alarm trade-off central, distinguish the exploratory regression, and retain the environmental, economic, social and ethical impact lenses.

Targeted validation after these changes is in progress. Do not treat the old comparator artifacts as valid, do not report the final release test suite as complete until the new end-to-end checks finish, and do not infer protocol approval. All scientific gates listed above remain open.

## Read first: v16 (Claude, Dec 1), after a Gemini audit

- **Gemini audited without the files** (it says so), so many points were already done. Claude checked all 36 against the code, data, official TSA pages, the CFR and the papers (`research-audits/gemini_v15/NOTE.md`): 6 correct and important, 9 correct but minor, 9 partially correct, 10 already addressed, 1 unsupported, 1 incorrect.
- **Built from it:** a direction is stated only when all three single repeats agree (a census removes only the high-day design-sampling component; measurement, adjudication, generation, selection and external-generalization uncertainties remain); every miss result prints both methods' false-alarm rates; SEDI in the scorecard; the sampler refuses IDW values where 3-decimal rounding and EPA's one-decimal truncation disagree (none exist); Cohen's kappa in the review merge; look-alike rules (inversion, dust, fireworks, single optical monitor) in the review packet.
- **Rules verified today:** the theme asks for "one AI-generated dataset" in a structured file, citing tool, model and prompts; `generations.csv` already does this (`portfolio/THEME_COMPLIANCE.md`). The guide: Methods 1 page, Results x2, AI Reflection up to 4 pages; semifinal x2 on Conceptualization, Creativity and Graphical Representations; AI allowed, **no internet or electricity provided** (hotspot allowed). Semifinal plan corrected.
- **Claude's own errors (v16, superseded where noted in v16.1):** the semifinal plan told the team to practice without AI and assumed shaky internet; the register cited only the workshop version of Bordt et al.; the comparator's missing wind-direction inputs were not stated. v16.1 also corrects the site-day target description, false-alarm weighting/missingness interpretation and target-only method-class audit limitations.
- **Gemini's errors:** "391 highs exceed 22 x 15" (the cap is per cell; ceiling highs are a census: 177 + 214); the PurpleAir paper it credits to "Wallace et al." is Barkjohn et al. 2022; "certified" post-cutoff data in Jan-Feb 2027 (submitted, yes; certified by May 1); semifinal weights partly wrong.
- **Tests (logs in `pilot/test_logs/`):** self-test 31/31 on a fresh copy; end-to-end 92/92 with 28 refusals (v15: 88/88), including the kappa, direction-rule, false-alarm-price and SEDI checks; 54 unit tests (42 pilot, 12 episode); validator preflight. The synthetic fixture shows why the price matters: its fake AI 'wins' on misses (-0.647) while flagging 97.3% of low days against IDW's 29.6% (SEDI -0.17). Synthetic data only; no real AI results.

## Read first: v15 (Claude, Dec 1), after ChatGPT's v14 audit and a future-work reading of the literature

- **ChatGPT's numbers all reproduce** (`research-audits/chatgpt_v14/NOTE.md`; one command: `python pilot/20_development_findings.py`). Its three code findings were right and are fixed: the scorer no longer switches estimators by itself (it stops; `--accept-estimator-deviation` reports a labeled PROTOCOL DEVIATION), exports name the estimator they describe, and the plan's outdated wording is corrected and refrozen. The memorization probe now has a positive control (Iris), a permutation null, optional post-cutoff controls, a confirmatory-frame stratum and integrity refusals.
- **The case ChatGPT proposed for the poster fails validation.** Mammoth Lakes, Oct 23, 2020 (295.2 µg/m³, neighbors at most 24.9) rests on one Teledyne T640X; on 11 smoky sampling days that autumn the site's collocated filter read 0.47-0.78 of it (median 0.54). EPA reports large T640 artifacts in smoke. The figures now annotate **Spanish Fork, UT, Sep 14, 2018**: filter 71.5 and beta monitor 68.6 agree; five neighbors within 76 km all read 9.6 or less. The earlier target-only method-class sensitivity was preliminary: its 0.5 multiplier is a stress scenario, not a validated correction, and it did not audit neighbor methods. v16.1 replaces it with a method-code-based target-and-neighbor audit; rerun before using any frame count in the portfolio (`pilot/21_truth_instrument_audit.py`, `portfolio/CASE_STUDY_VALIDATION.md`).
- **Literature, read for future work** (`research/FUTURE_WORK_MAP.md`): Huang et al. (2026) end by calling for foundation models "augmented with spatial context", which is this project's design; Xu et al. (2023, *Nature*) found a model trained without nearby stations understated extreme periods; McGuire et al. (2026) found monitor correlation falls beyond about 8 km in regional smoke; Brusco and Berrocal (2026) show California monitors are placed preferentially, so results describe withheld monitor sites, not every unmonitored place.
- **A contamination-free option:** smoke after Haiku 5.5's June 2026 cutoff (e.g. Washington, Aug 3, 2026) can be a probe control now and an optional Study 2 in Feb-Mar 2027 (`portfolio/STUDY2_POSTCUTOFF_PLAN.md`; converter `episodes/00_aqs_api_to_csv.py`).
- **Claude's own errors, now fixed:** v14 said equal family weighting means the claim "generalizes over events" (it does not); the v13 note said the "recorded answers" wording was fixed in the plan, but the plan kept it through v14; v14 built the automatic fallback and the mixed export; v14's probe could draw one row twice.
- **Decisions for Dec 15** (`portfolio/DECISIONS_DEC15.md`): radius 200 km is recommended but not approved; the active config remains 150 km until both partners decide and a full rebuild is done. Also decide the POC aggregation sensitivity, target-and-neighbor method audit, known-frame estimator, high-day cap, supplement checkpoint, probe consequence, Study 2 scope and poster case.
- **Only the team can:** send the coordinator email; review the 56 candidates alone and merge; run the smoke test, the probe and the 750-request pilot; date and initial the 20 approval rows; create tags v9-v15 on GitHub.
- **Tests (logs in `pilot/test_logs/`):** self-test 31/31 on a fresh copy; end-to-end 88/88 with 28 refusals (v14: 82/82, 26), including the new no-fallback refusal, the labeled deviation run and the truth-classes sensitivity; 51 unit tests (42 pilot, 9 episode; v14: 34); validator preflight; the probe built from real 2023-2024 EPA files and scored on a mock run. Two v15 bugs caught by the e2e before release: the deviation check read the wrong output table, and the engineering plan had to be refrozen after the approval-row change (the self-test refused the stale hash, as designed).

## Read first: v14 (Claude, Nov 30, historical; v15 above supersedes it)

- **What changed.** ChatGPT's v13 numbers reproduce exactly (`research-audits/chatgpt_v13/NOTE.md`). Its main proposal, the **known-frame estimator**, is built: the registry knows IDW for every frame site-day, so only the AI miss rate is sampled and the conservative bound halves (about ±4.65 points at 200 km and cap 15; ±2.62 at open-high cap 30; zero under a census of highs). The scorer refuses it if any frame count disagrees with the sampled IDW calls. New: an open-high cap (`all` = census), single-repeat estimates for generation variability, no bound or verdict when the domain cuts sampling cells, a design-weighted forecaster's scorecard (POD, FAR, CSI, Peirce), the share of AI answers above the highest neighbor, a performance-diagram figure, a data dictionary built from the data, and a **contamination probe** (`pilot/19_memorization_probe.py`).
- **Why the probe matters.** Claude Haiku 5.5's training data run to June 2026, so every 2021-2025 reading predates it. Mangussi et al. (2026) found zero-shot LLM imputation beats classical methods on public datasets and loses on unseen ones. The probe applies Bordt et al.'s (2024) memorization tests to EPA daily files: about 170 requests, under $0.10. Run it before the main generation and report it whatever it shows.
- **Literature (topic audit in `research/TOPIC_AUDIT_v14.md`).** No study found that evaluates a general-purpose LLM reconstructing withheld regulatory PM2.5 during smoke (Firecrawl research index, Consensus, web, through Nov 30). Strongest new motivation: Considine et al. (2023) found the ML products health studies rely on "severely under-predict PM2.5 on high-pollution days". Closest neighbors to name: Mangussi et al. 2026 (LLM imputation), Huang et al. 2026 (foundation models for California wildfire PM2.5), GeoLLM (Manvi et al. 2024).
- **Claude's own errors, now fixed:** v13's bound text said it conditioned "on the recorded AI answers" (correct: fixed potential answers under the frozen settings); v13 printed a direction verdict even when the domain cut cells.
- **Decisions for Dec 15 (rows in `PROTOCOL_APPROVAL.md`):** radius (200 km recommended); primary interpretation (finite frame); **estimator (known-frame recommended)**; **open-high cap (census if the pilot's throughput allows, else 30)**; supplement adopt or defer; detection benchmark; model and settings after the five-request smoke test.
- **Only the team can:** review the 56 candidates alone and merge; send the coordinator email; date and initial the approval rows; run the smoke test, the probe and the 750-request pilot; create tags v9-v14 on GitHub.
- **Tests (logs in `pilot/test_logs/`):** self-test 31/31; end-to-end 82/82 with 26 refusals (v13: 75/75); 28 pilot and 6 episode unit tests; validator preflight. The first e2e run failed one stale v13 check (it expected the printed bound around the paired estimate); fixed and rerun.

## Read first: v13 (Claude, Nov 29, historical; v14 above supersedes it)

- **What changed.** ChatGPT's ten audit points were checked one by one (`research-audits/chatgpt_v12/NOTE.md`); eight were correct and are fixed and tested, one was already done, one needed correcting. The review gate now needs `ground_consistent = yes` and real links for every kept episode, and `episodes/09_merge_reviews.py` merges two independent review files. The approval gate needs all 19 rows, once each, with real dates and two different sets of initials. The sampler refuses before writing. A reviewed supplement must exclude every site-day already in the primary. The scorer leads with a **FRAME RESULT** and ChatGPT's conservative frame bound (±9.3 points at 200 km, cap 15; ±10.4 at 150 km), counts degenerate cells, and reports how often the three arm_b answers straddle 35.5.
- **Claude's own errors, now fixed:** (1) v12 said the detector's edge over the regression "disappears when both train on the same rows"; false: trained on West smoke rows it still wins (9.67% vs 10.21%), trained on all rows it loses (10.32% vs 10.14%); (2) v12 called the family Hoeffding interval "assumption-free"; it assumes independent families; (3) the v12 generator always sent `temperature` and allowed 200 output tokens, which current Claude models refuse or can spend on thinking; (4) while building v13, one radius run used a pre-v10 site-day file; caught against v12's table and rerun.
- **Model recommendation (verified on Anthropic's docs today):** `claude-haiku-5-5`. It is a pinned snapshot, retires no sooner than Oct 7, 2027, and costs about $2.50 for the whole primary run even if every answer used 400 tokens. Proposed settings: temperature omitted (Claude 4.7+ accepts only the default), effort low, thinking disabled (allowed at effort high or below), max tokens 400, three repeats. ChatGPT's suggestion, Haiku 4.5, still works, but its "not sooner than Oct 15, 2026" retirement date has passed. **First real step:** five requests, one per arm, with those settings; check text answers, stop reasons and the returned model ID.
- **Decisions for the Dec 15 meeting (each has a row in `PROTOCOL_APPROVAL.md`):**
  1. *Radius:* 200 km recommended (sparse-network stress design). Figures at 200 km are in `figures/radius_200km/`. The full rebuild (comparator, inputs, prompts) must run on a networked machine in a new folder after the decision.
  2. *Primary interpretation (new):* the finite frame (these reviewed families), with Q1 as a generalization diagnostic. ChatGPT's stress test showed Q1 false claims up to 31% under skew; the frame bound does not depend on that assumption.
  3. *Localized-extremes supplement:* adopt (83 more candidates to review, about 4,600-6,200 requests) or defer before any AI output.
  4. *Detection benchmark:* flags-only secondary, or drop.
  5. *Cap 15 and the model above.*
- **Human work that only the team can do:** both partners review all 56 candidates alone (`episodes/review_packet/`, about 20 minutes each), merge, settle disagreements in writing; send `portfolio/COORDINATOR_EMAIL_DRAFT.md`; install the GitHub App or push the bundle; run the self-test and the e2e test on your own machine.
- **Tests (logs in `pilot/test_logs/`):** self-test 31/31; end-to-end 75/75 with 25 refusals (v12: 58/58, 17); 23 pilot and 4 episode unit tests; validator preflight. Two v13 bugs caught by the e2e before release: a shadowed variable in Claude's new fake-provider check, and a refusal message that printed `nan` for a blank decision.

## Read first: v12 (Claude, Nov 29, historical; v13 above supersedes it)

- **The confirmatory pipeline now runs end to end, on synthetic data.** `python pilot/tests/e2e/e2e_confirmatory.py` builds an offline fixture and runs the real code: review sheet, reviewed registry (with a merge, an exclusion and overlapping footprints), sampler, confirmatory inputs, prompts, comparator, detector, signed freeze, generation through a fake HTTP endpoint, validator and scorer. It recomputes the primary estimate with its own code, hand-checks one family and the finite-frame interval, and runs 17 negative cases that must be refused (bad review, wrong radius, sizing sample, tampered IDW, unsigned or stale approval, engineering inputs, mock provider, substituted model, edited approval, changed config, missing comparator or detector, --allow-mock). This was ChatGPT's mandatory v12 release gate.
- **ChatGPT's four P0 defects are fixed and tested:** confirmatory mode activates `family_id` and `adjudicated_wildfire`; the sample enters `07_context.py` through a bridge that keeps family, strata and weights in the key only; one `pilot/design_config.json` sets the radius, footprint and thresholds for every stage; the approval gate needs dated rows from both partners that match the frozen hashes and settings.
- **Claude's own errors, now fixed:** (1) v11's registry kept only rows marked "include", a word the review grammar never uses, so a correct review would have dropped every episode; (2) v11 flagged ChatGPT's "2027-28 guide" label as wrong; it was right (current guide 80/70/80 = 230); (3) v11 called Hoeffding's ±57 points the necessary width, and cited Bahadur and Savage as if it covered bounded variables; it does not, so distribution-free intervals exist and the scorer now prints one (v13: it still assumes independent families); (4) a refused confirmatory freeze used to overwrite `analysis_plan.json` first.
- **Decisions for the Dec 15 meeting, with v12 evidence:**
  1. *Radius.* At 150 km only 17 families qualify and the guard blocks every verdict. `pilot/radius_validation.csv`: on 2018-2020 targets eligible at both radii, IDW misses 16.9% (150 km) vs 17.0% (200 km); 200 km adds 228 smoke-supported USG+ days whose nearest neighbor is a median 91 km away. Claude recommends 200 km, framed as a sparse-network stress design, with the 150 km common-target sensitivity (coded) and a rebuild of every stage.
  2. *Localized-extremes supplement.* `episodes/08_supplement_candidates.py`: 83 strong-plume small groups in 59 families; 34 families with an eligible high day at 150 km, 47 at 200 km (automated); about 4,600-6,200 more requests; scored separately, descriptive only.
  3. *Secondary detection benchmark.* `pilot/17_detection_benchmark.py` reproduces ChatGPT's logistic exactly (21 of 119 hidden highs, 117 false alarms). Its balanced-error edge depends on the training population (v13 correction: trained on West smoke rows it beats the regression, 9.67% vs 10.21%; trained on all rows it loses, 10.32% vs 10.14%), and 85% of its hidden-day flags are false. Adopt as flags-only secondary, or drop; either way disclose it.
  4. *Caps, budget and model.* Cap 15 at 200 km: 737 targets, 11,055 requests (primary only). Test the chosen snapshot with one real request per arm first.
- **Statistics (v12 stress test on the real sampled structure):** false Q1 claims 3-14% for skewed mean-zero mixtures, 31% when a big AI benefit sits only in IDW-blind families (every one of those false claims says AI misses more); false "AI misses fewer days" claims at most 5.8%; Q2 false equivalence 0.2-5.3%. The scorer now prints, beside the t interval, the distribution-free Hoeffding interval (about ±58 points with 22 families; it assumes independent families) and a finite-frame design interval for this set of families.
- **Footprint sensitivity** (`episodes/footprint_sensitivity.csv`, 200 km neighbors): the footprint never changes the 1,724 eligible high days; it changes the low-day comparison set (1,321 lows at 100 km, 2,333 at 150, 3,417 at 200), so false-alarm rates depend on it. Low days are a conditional comparison set near an event, not ordinary clean days.
- **Figures** follow ChatGPT's wording: "IDW cannot exceed the highest neighboring reading" (100%, 120 of 120, vs 12.5%, 277 of 2,219) and "Hidden extremes are disproportionately excluded by regional screening" (9.9% vs 76.3%, partial-plume group shown apart). Regenerate after the radius decision.
- **Tests (v12, historical):** self-test 31/31; end-to-end 58/58 (17 refusals); 21 pilot and 4 episode unit tests; validator preflight. The self-test caught one v12 regression (the scorer crashed instead of refusing when a frozen helper file was missing), fixed before release.
- **Still not done:** adjudication (0 of 56), the four decisions above, model choice, real pilot, approval, push, portfolio, semifinal drills.

## ChatGPT's November 29 handoff (historical; v12 above answers each point)

Read first: independent v11 audit, Nov 28-29, 2026. Proposed changes only. See `research-audits/chatgpt_v11/V12_RELEASE_GATES.md` and `audit_v11.py`. Preflight and 20 standalone tests passed. New blockers: active confirmatory mode fields and registry-to-context bridge are not implemented; radius consistency, approval completeness and sampling-weighted false alarms require tests. Provisionally favor 200 km after historical validation, with independently reviewed localized-extremes supplement. Keep Q2 descriptive. Main result should describe the finite adjudicated frame; no AI results yet.

## v11 notes (Claude, Nov 29; historical, superseded by v12 above)

- **Decision needed before anything else: the neighbor rule.** With the pilot's rule (3-5 neighbors, 10-150 km), only **17** West families have any target-eligible smoky high day (automated, before review), below the 20-family guard, so the primary result would print "descriptive only". 3 neighbors within 200 km gives 22 families; 2 within 150 km gives 21. Claude recommends 200 km (keeps IDW a real average; closer to the sparse-network problem). It requires rebuilding the comparator, pilot inputs and prompts with the same rule. Decide on scientific grounds before any AI output. Evidence: `episodes/sizing_150km/`, `episodes/sizing_200km/`.
- **The screen drops mostly hidden extremes.** Among target-eligible smoky high days, 58 of 76 (76%) in the 1-2 site groups the three-site rule drops are hidden extremes, against 141 of 1,419 (10%) in kept episodes. State the population precisely, or add a separately adjudicated, descriptive "isolated extremes" stratum. Figure: `figures/fig1b_screen_removes.png`.
- **Statistics, after ChatGPT's counterexamples (reproduced exactly):** no test of a mean holds its error rate for every distribution (Bahadur and Savage 1956). `pilot/16_rare_effect_stress.py` reran the mixtures with real family sizes and day-level noise. Q1 false claims reached 6-9% with independent misses and 20% when AI and IDW miss the same days (3% for a symmetric control). Q2 false equivalence reached 12.8%. Some of ChatGPT's scenarios (±9 points, -5 points with a 10% rare share) cannot occur once miss rates cap at 0 and 1. v11: Q1 keeps its rule, states its assumption, and prints a tipping point and per-family table; Q2 is a descriptive sensitivity only. The distribution-free alternative (Hoeffding, which still assumes independent families) would be ±57 points with 23 families.
- **Key secondary:** ceiling recovery for every arm, unit-weighted, with false-alarm bounds, unit counts and missing answers. Descriptive.
- **Enforcement:** the plan fixes provider, exact model snapshot, temperature, max tokens, repeats, order seed, the generator hash and the approval-record hash. In confirmatory mode the freeze step, the generator (before any request) and the scorer refuse unless all are fixed and `PROTOCOL_APPROVAL.md` says approved; the scorer requires the comparator.
- **Registry and sampler (proposed):** `episodes/06_build_registry.py` (footprint rule: a site-day within 150 km of a same-day episode high, Medium/Heavy plume, 3-5 neighbors) and `episodes/07_sample_confirmatory.py` (four strata per family, ceiling highs in full, design weights; adapted from ChatGPT's scaffold with random target IDs and a refusal for unreviewed registries). A cap of 15 per cell gives about 658-737 site-days and 10,000-11,000 requests.
- **Competition deliverables started:** `figures/fig2_hidden_extremes.png` (120 of 120 hidden extremes missed by IDW, 2018-2020) and `fig1b`, both regenerated by `figures/make_figures.py` with a number ledger; `research/RESEARCH_REGISTER.md` with who verified each source; `WEAKNESSES.md` (30 items); `semifinal/PRACTICE_PLAN.md`; `portfolio/DATA_DICTIONARY_DRAFT.md`.
- **Verified this round:** Burke et al. 2023 (smoke erased about a quarter of air-quality gains since 2000; 35 states); Law et al. 2025 ($160 billion, 15,000 deaths, 2006-2020); Vu et al. 2022 (SMOTE to reduce high-PM2.5 underestimation); 2024 national champion Paul Duke STEM (microplastics in yeast, on-site analysis); Eastern Regionals Feb 12, 2027 at ECU (no deadline on the page); arXiv 2603.22332, 2607.07951, 2510.20351 exist.
- **Not accepted from ChatGPT as written:** its rubric labels conflict ("2027-28 guide"; 70/90/80 given for 2025-26 here and for 2023-24 in its v9 audit). Check the official guide. *(v12 correction: this doubt was Claude's error; the 2027 & 2028 guide is current, 80/70/80 = 230.)*
- **Still not done:** adjudication, the neighbor-rule decision, model choice, real pilot, approval, push, portfolio, semifinal drills.

## ChatGPT's November 28 handoff (historical; v11 above answers each point)

**Read first:** v10 is the latest engineering pipeline. The v11 proposals are NOT approved or integrated. No real AI output, no adjudication and no final sample.

Independent verification: preflight passed; all 13 pytest tests passed; all 200 comparator predictions and five sensitivity scenarios reproduced; corrected episode and family grouping reproduced; new rare-effect simulations and two synthetic tests for proposed stratified sampling passed. Original government archives and full 26-check suite not independently rerun.

Critical next decisions: adjudicate 56 candidates, build complete high/low site-day registry, quantify ceiling subgroup and sampling weights, select exact model and budget, run engineering pilot, then approve the final design before generation. Keep West all months and five AI arms. Make ceiling analysis a predefined key secondary with false alarms and availability; do not make equivalence a major claim. New stress tests show no uniform Q1/Q2 guarantee. See PROPOSED_V11_PROTOCOL.md and RESEARCH_REGISTER.md. No GitHub changes made.

---

---

## v10 notes (Claude, Nov 28; historical)

- **EPA source data rebuilt (ChatGPT's P0, confirmed in the raw files).** `01_site_days.py` now drops the original T640/T640X streams (method 236/238), refuses rows without a method code, gives each instrument one vote and writes a QC count file. 2018-2020: 38,560 site-days changed value (median 0.45 ug/m3, max 174), 17 fell from USG+ to below and 1 rose. 2021-2025: 64,444 changed, 1,576 site-days disappeared (only the original stream existed), 32 fell from USG+. Example: Mammoth Lakes, CA, Oct 9, 2020: filter 43.0, corrected T640X 66.4, raw T640X 68.3; v9 site-day 66.4, v10 54.7. Every dependent file was rerun: pilot targets (39 of 50 new), inputs, key, prompts, comparator, episodes, plan. Source: EPA's May 13, 2024 T640/T640X quick reference (both versions stay in AQS; identify them by method code). Claude could not open the Aug 26, 2024 advisory PDF itself (the permission prompt timed out twice); ChatGPT's link is https://aqs.epa.gov/aqsweb/airdata/Data_Advisory_PM25_88101_Pregen_Files.pdf. Abhinav: open it and confirm the 236/238 wording before it goes in the portfolio.
- **Ceiling finding survives the rebuild.** On 2018-2020 smoke-supported 35.5-threshold-high site-days with every neighbor below 35.5: IDW misses 120/120 and the selected regression 120/120 (West 119/119). On the 6,739 smoke-supported below-line days in that stratum: IDW 0 false alarms, regression 1. With a USG+ neighbor: IDW misses 277/2,219, regression 191/2,219; false alarms 384 vs 518 of 1,269. Model-selection evidence, not AI results.
- **Episodes after the rebuild:** 545 candidates, 56 eligible, 27 families (800 km / 3 days). West all months 52 episodes, 23 families, 2,036 high site-days, 15 families with 10+; May-October 51/22; July-October 46/17. Episode IDs renumbered (Los Angeles Jan 2025 is now E028). Adjudicate on the v10 `review_sheet.csv` only, and match by region and dates if the data ever change again.
- **Instrument disagreement, rebuilt:** West July-October 11.6% (v9 said 12.6%), 8.3% on smoke-supported days, 8.1% for West all months smoke-supported, 21.5% when each region x date counts once. v10 withdraws the v9 claim that 9 points is stricter than instrument disagreement; it is not, on smoke-supported days.
- **Q1 rule:** 95% family t interval excludes 0 AND exact sign-flip p < 0.05 (ChatGPT's 5-family counterexample: t p = 0.022, sign-flip p = 0.0625). Simulated worst false-positive rate with no true difference: 4.0%.
- **Q2 rule changed, and the reason is Claude's v9 error.** v9's simulation reported false equivalence at or below 1.2%, but its "+5 points" scenario was really a 3.6-point gap (miss rates cap at 100%). Calibrated so the gap sits exactly at the bound, the v9 rule (90% t) falsely showed equivalence in up to 17.6% of runs (5 points) and 18.6% (9 points), all in cells where AI misses on IDW's missed days plus a few more. Of nine rules tested, only the 98% studentized bootstrap held both at or below 5% (2.4%, 3.2%). Frozen as the Q2 rule. Price, stated in advance: with no true difference it shows equivalence in 2.8% of runs at 5 points and 17.3% at 9 points. Expect "not shown"; that is not evidence of a gap. This change makes a favorable claim harder and was made before any AI output, so it is not outcome-driven redesign.
- **Coverage, both estimands (ChatGPT's point, adopted):** t-interval coverage of the realized difference 0.79-1.00; of a population of possible smoke families down to 0.74 (all months) when effects are rare and large. The confirmatory claim is about these events.
- **Scorer:** recovery matrix (both detect / AI recovers / AI loses / both miss, plus false-alarm cells); zero-net message separates identical calls from cancelling swaps; primary CSV row shows the plan's interval with the bootstrap in separate columns; Q1 and Q2 fragility flags; ceiling table adds smoke-supported below-line days and unavailable predictions; self-hash check; plan-repeats check; refuses a confirmatory plan without approval. `PROTOCOL_APPROVAL.md` added for dated, itemized sign-off by both partners. Self-test 26/26; 13 unit tests pass.
- **Correction to Claude's own earlier statement:** Claude said 81 instrument-days got two votes from duplicate rows. After the duration, event and completeness filters, 0 POC-days have two rows. The one-vote-per-instrument rule stays as a guard.
- **Still not done:** confirmatory sampler and family registry (needs adjudication first; ChatGPT's "critical" item stands); episode-weighted sensitivity is coded but untested on a real key; model ID and temperature are not yet enforced by the plan; no real AI pilot; no adjudication; no approval; no push.
- **Literature checked this round (PubMed / publisher pages):** Orr et al. 2025, Environ Health Perspect 133(6):066001, systematic review of wildfire-specific PM2.5 data sources, https://doi.org/10.1289/EHP15672; Johnson and Garcia-Menendez 2022, GeoHealth 6(1):e2021GH000526, uncertainty in health impacts of the 2016 Southeastern wildfires in North Carolina (PMC8724531), https://doi.org/10.1029/2021GH000526; Raffuse, O'Neill and Schmidt 2024, Geosci Model Dev 17:381-397, rapidfire v0.1.3, which reports that its model "sometimes underestimates the highest concentrations", https://doi.org/10.5194/gmd-17-381-2024.

## ChatGPT's November 27 audit (historical; v10 above resolves or updates each point)

- EPA's official 2024-08-26 data advisory recommends excluding original T640/T640X codes 236/238. Neither main 01_site_days.py script loads Method Code. Rebuild 2018–2025 source data before final sampling/freeze; rerun all dependent counts, comparator, prompts and manifests. The existing 12.6% instrument statistic is ordered pairs conditional on A >=35.5, not smoky days, and remaining raw-stream pairs may bias it.
- New historical finding: both IDW and selected contextual regression miss all 122/122 high smoke observations where all supplied neighbors are below threshold. For 6738 smoke-supported below-line controls in this stratum, IDW false alarms 0 and regression 3. Western only: 121/121 misses for both. Model-selection validation, provisional until EPA QC correction; not AI evidence.
- Propose all-month Western adjudicated episodes as primary (53 automated candidates, 24 families, 2052 high site-days, 16 families >=10; zero decisions complete). May–Oct and Jul–Oct sensitivities. Do not force 20 families. E029 LA winter case supports all-month scope; still adjudicate.
- Statistical stress test (20,000 per scenario) adds negative dependence and shared within-family blocks; v9 simulation estimates realized conditional effect rather than fixed population effect. Family t interval provisional; 5 nonzero net-family differences is a caution threshold, not sufficient. Sparse/cancellation checks, primary CSV interval consistency, actual family eligibility, fixed plan and paired rescue/harm counts need implementation. No extra AI arms.
- Preflight, 3 bootstrap and 6 guard standalone tests passed, comparator 200 predictions and 5 selection scenarios reproduced, source-QC fixture passed. Full 24-check self-test not independently certified. See AUDIT_README.md and scripts in Nov 27 audit add-on.
- Winner update: recovered 2023–24 guide (70/90/80; 100-word semifinal synopsis); 2025 school district confirms Eastlake state winner team and official results confirm Eastlake Team 1 third nationally, exact file equivalence unknown. No full first-place national portfolio recovered.
- Immediate parallel work: EPA QC rebuild and source-based episode review; coordinator email on AI/reference dataset, repeated rows, permitted semifinal assets and exact regional deadline; isolated 2020 engineering pilot; mid-January submission contingency; weekly semifinal drills. No confirmatory generation before approved dated protocol and corrected inputs.

---

---

## Standing project record (updated for v12)

**Snapshot:** November 26, 2026 (Eastern Time)  
**Team:** Abhinav Basava and Pratyush  
**Chapter:** Panther Creek High School, NC TSA  
**Event:** 2026–27 High School Data Science and Analytics  
**Goal:** Develop a first-place-caliber national entry; qualify at states. No placement or score is guaranteed.  
**Current phase:** Engineering pilot and pre-confirmatory protocol validation.  
**Working code:** v12 (see the snapshot line at the top). v11 and earlier are superseded for execution.

> Read this file first when starting a new AI session. The latest approved protocol and verified repository files supersede old chat suggestions. Distinguish confirmed facts, proposed decisions and completed findings. Update this file after each meaningful change, using a dated entry and a pull request. Do not assume that either partner's AI can access the other's private chats.

## 1. Project definition

**Title:** The Hidden Extremes: Evaluating the Reliability of AI-Generated Environmental Data During Wildfire-Smoke Events.

**Question:** Can a general-purpose generative AI reconstruct withheld daily regulatory PM2.5 observations during wildfire-smoke events without losing important pollution extremes, and how does it compare with transparent conventional estimation methods?

**Contribution:** A controlled zero-shot reconstruction experiment, paired evaluation against EPA measurements, information-matched comparisons, and an extreme-event reliability assessment. AirGPT and related specialized LLM air-quality methods already exist. Do not claim a world first or that AI underestimates pollution before observing results. The outcome is total measured PM2.5 during smoke-supported periods, not isolated wildfire-derived PM2.5 or individual exposure.

**Theme:** One AI-generated climate/environmental sustainability dataset, at least 500 rows, with tool, model and prompts documented. Written coordinator confirmation that real reference data may be used alongside it is still pending. Keep generated outputs and measured reference data clearly distinguished. Aim for at least 500 distinct target records if feasible, not merely repeated outputs to meet the minimum; confirm the interpretation with TSA.

**Threshold terminology:** 35.5 µg/m³ is the PM2.5 24-hour AQI concentration breakpoint associated with the start of the Unhealthy for Sensitive Groups band. Because this study's primary reference is a median across POC-level site-day summaries rather than the designated-primary/combined site record, the study outcome is a **35.5-threshold-high site-day**, not an official EPA AQI category assignment. Do not label the study median as an official USG+ AQI day. It is not the Hazardous category.

## 2. Experiment and analysis plan (proposed until freeze)

| Method | Inputs |
| --- | --- |
| Arm A | Location/date only |
| Arm N | Identified location/date and neighboring values/distances |
| Arm N masked | Neighbor values/distances only; strictly information-matched to IDW |
| Arm B | Identifiers, neighbors, weather, smoke and directions |
| Arm B masked | Anonymous neighbors and environmental context |
| IDW | Distance-weighted arithmetic using the same eligible neighbor values/distances |
| Contextual regression | Pre-2021 training, neighbors and environmental features; similar rather than necessarily identical inputs to Arm B |

- Primary practical comparison: Arm B minus IDW miss-rate difference on smoke-supported 35.5-threshold-high site-days in independently adjudicated Western episodes; proposed equal family weighting (not yet approved or implemented in the confirmatory pipeline). Proposed directional hypothesis: AI misses more; report a two-sided 95% interval regardless of direction.
- Key secondary comparisons: masked N vs IDW; B vs contextual regression; environment and identifier effects plus interaction `(B − N) − (B_masked − N_masked)`. Identifier effects do not prove memorization. Predefine multiplicity treatment and distinguish exploratory analysis.
- Secondary reliability dimensions: valid-output coverage, numerical error, extreme-value fidelity/compression, miss/false-alarm rates, run-to-run variability; predefined failure diagnostics by severity, monitor distance, neighbor disagreement and region.
- Use 2020 exclusively for engineering development; 2021–2025 confirmatory period. Pre-2021 conventional training only; freeze sampling, comparator, model, prompts, thresholds and evaluation key before confirmatory generation. Repeats characterize model variability, not independent samples. Target three repeats, median aggregation, minimum two valid responses; finalize missing-output estimands and sensitivity checks.
- Hold out every instrument at the target site; use eligible neighbors 10–150 km away with exact site IDs. No tools/browsing or target observations in generation prompts. Public training-data exposure cannot be excluded completely.
- Proposed region split (two proposals for the team to decide): ChatGPT (v8 audit) proposed West May–October primary with July–October as sensitivity. Claude (v9) proposes West adjudicated wildfire-smoke episodes in any month as primary, with May–October and July–October as pre-specified sensitivities, because November (238, the 2018 Camp Fire) outnumbers July (78) among 2018–2020 West smoke-supported 35.5-threshold-high site-days and the only confirmatory candidate outside May–October (E029 before v10, now E028, Jan 7–10, 2025, California) matches the dates of the Los Angeles fires. The v9 engineering plan uses any month (the pilot's West targets all fall in August–October, so pilot results are unaffected). Southeast robustness analysis and a predefined NC June/July 2023 case corroborated by NC DEQ remain. Do not select the local case based on AI performance.
- v9 correction (Claude's error in v7–v8): the instrument rate behind the 9-point bound counted raw and corrected streams of one Teledyne T640X as two monitors. v10 (after ChatGPT's v9 audit) drops the original streams everywhere: West July–October 11.6%, smoke-supported subsets 8.1–8.3%, cluster-weighted 21.5%, all-region 16.6%, Southeast 27.3% on only 22 pairs. The bounds stay fixed at 5 and 9 points; they are tolerances, not derived from these rates.
- V8 reports equivalence at 5 and 9 percentage points as sensitivity tolerances. Neither is a public-health standard or proof of measurement noise. Do not automatically increase a tolerance when expanding season. Primary difference (v10): 95% family t interval excludes 0 and exact sign-flip p < 0.05; equivalence (v10): 98% studentized bootstrap interval within each predeclared bound, chosen by simulation to hold false equivalence at or below 5%. Nonsignificance is not equivalence. Report risk ratio only when IDW denominator is nonzero and disclose undefined bootstrap ratios.
- Family weighting and resampling are distinct choices: equal family weight means average site-day miss difference within each family, then average across families. Equal episode weighting with family-level resampling is a different estimand. Lock the former as recommendation, compare episode-weighted and pooled estimates as sensitivity; preserve both IDs. Treat 20 clusters as an operational caution threshold, not a proven guarantee. Use family-level paired effects and a t interval plus studentized/bootstrap sensitivity; report influence and sparse/degenerate cases without a definitive verdict.

## 3. Current evidence and readiness

| Item | State | Evidence / caveat |
| --- | --- | --- |
| Topic and direction | Selected | Raleigh heat retained only as fallback; flooding dropped |
| Historical screen | Rebuilt from raw EPA files in v10 | 592,273 site-days, 430 sites, 15 states; 545 candidates, 56 eligible |
| Episode independence | BLOCKED | 27 automated families under the 800 km/3-day rule; sensitivity 20–55. West all months 52 candidates/23 families; May–October 51/22; July–October 46/17. All 56 review decisions blank. 15 families (14 May–October) have at least 10 candidate high site-days. F01 holds 943 of 2,036 West high site-days (46%). |
| Pilot | Prepared, NOT run on real AI | 50 site-days from 2020, 250 prompts, 750 planned requests (5 conditions × 3 repeats) |
| Software integrity | Partially verified | v11: Claude reports 31/31 full self-test, 16 pilot unit tests and 4 sampler tests. ChatGPT (Nov 28) reproduced v10's preflight, 13 unit tests, 200 comparator predictions and episode grouping, not the full suite. |
| Conventional IDW | Pilot evidence (v10 targets) | 21/25 35.5-threshold-high detected; 18/20 smoke-supported highs detected (15 clusters); 0/25 false alarms; MAE 6.35 µg/m³; selected sample only |
| Contextual comparator | Prototype | 16,520 development observations after the v10 rebuild; four variants. Selected unweighted smearing by balanced classification error (same winner as v9); final pilot fit 2018–2019. 2020 development includes 3,269 other observations on the 31 pilot dates. |
| Uncertainty code | v11 implemented (Q2 descriptive; Q1 assumption + tipping point; design weights; clustered episode intervals) | Plan-bound unit, methods, guard and eligibility; Q1 = t interval + exact sign-flip; Q2 = 98% studentized bootstrap (simulation-calibrated); recovery matrix; Q1/Q2 fragility flags; self-hash and approval gate. Confirmatory key still needs `family_id`, `episode_id` and `adjudicated_wildfire` columns from adjudication. |
| Confirmatory AI dataset/results | NOT STARTED | No real AI performance claim is supported |
| Portfolio/poster | Planning only | No completed competition-ready artifacts or earned scores |
| Semifinal | Not started | Practice in December; one laptop, 120 minutes, max 250-word synopsis |
| Rule clarification | Pending | Reference data, semifinal prewritten materials, state/regional requirements |

Automated families (v10): 250 km/1 day = 55; 500 km/2 days = 43; 800 km/3 days = 27; 1,200 km/5 days = 20. Human adjudication must determine regional exposure periods, not merely source-fire counts. Both partners independently review `episodes/review_sheet.csv`, using full daily monitor trajectories, plume evidence and agency records; reconcile and document disagreements blinded to AI results.

### Conventional comparator evidence (NOT AI results)

v10 pooled leave-one-year-out model-selection validation (2018–2020, rebuilt data): 2,339 smoke-supported 35.5-threshold-high and 8,008 below-threshold smoky observations. IDW missed 397/2,339 (17.0%), false-alarm rate 4.8%, balanced error 10.9%. Selected unweighted-smearing regression missed 311/2,339 (13.3%), false alarms 6.5%, balanced error 9.9%. Lowest-MAE regression (weighted, median) missed 24.9%, false alarms 3.0%, balanced error 13.9%. (v8/v9 figures on the old data: IDW 392/2,346, selected 311/2,346, lowest-MAE 27.3%.) These figures independently reproduced from the packaged training table; selection-validation, not external testing or AI results. The selected model is intentionally outcome-enriched, not IPW-weighted; report both variants and their tradeoffs. The 2019 smoke-positive denominator is five. The historical pooled rates are site-day weighted, not equal-episode weighted.

Independent sensitivity (v10): no exact target site-date labels overlap, but 3,269 rows on 31 pilot dates remain, including 997 smoke-positive highs. Removing all pilot dates retains the same selected variant (balanced error 10.75% vs IDW 11.72%). Restricting development to 2018–2019 also retains it (11.38% vs 12.71%). These are sensitivity diagnostics, not new final results. Pilot is engineering/development; confirmatory years remain separate.

### V8 independent evidence (Nov 26, 2026)

Historical comparator sample (v10 rebuild), all 2,339 smoke-supported 35.5-threshold-high site-days: IDW misses 88.9% of 18 with one eligible high site per broad region-date, 83.3% of 24 with 2–3, 41.3% of 208 with 4–10, 13.2% of 2,089 with >10. Region-date-weighted miss rate 43.7%, not 17.0% site-day-weighted. Counts reflect the comparator-eligible sample, not every monitor, and are outcome-defined. Independently, 120/2,339 highs (v10) had every eligible neighbor below 35.5; IDW missed all 120, 30.2% of its 397 misses. West May–October subset: 114/2,099, all missed; 257/1,985 missed when a neighbor reached the 35.5 threshold. A positive-weight average cannot exceed its largest input. Predefine input-known maximum-neighbor strata and false alarms on low days as secondary diagnostics; do not claim actual wildfire source isolation or AI results.

Correction (Claude, v9): the 2026 Science Advances heatwave study (https://doi.org/10.1126/sciadv.aea1277) is real, but its abstract defines no May–October season, so it does not by itself justify one; choose the population on scientific grounds, not to pass the guard. 23 automated families may shrink after adjudication and neighbor eligibility. F01 contains 943 of 2,036 West candidate high site-days (46.3%, v10); equal weighting avoids pooled domination but changes the estimand. Five May–June candidates add 70 high site-days; three have only 3–7. No family independence is confirmed. Historical IDW figures are model-development results, not independent AI results. Relevant new literature (metadata verified by Claude via Crossref/PubMed): McGuire et al. 2026, JGR Atmospheres, Colorado monitor spacing during smoke (regional-smoke correlation declines beyond about 8 km) https://doi.org/10.1029/2026JD046306; Illson and Barkjohn 2026, AMT 19:7359, sensor outlier detection during smoke, including valley trapping; MacKinnon, Nielsen and Webb 2023, J Econometrics 232:272–299 https://doi.org/10.1016/j.jeconom.2022.04.001 and J Applied Econometrics 38:671–694 https://doi.org/10.1002/jae.2969; Yu et al. 2026, ES&T 60(34):24136–24154 https://doi.org/10.1021/acs.est.6c04403 (its abstract describes a spatiotemporal Bayesian neural field, not modified IDW). Zafeirelli et al. 2026, Atmospheric Environment: X 30:100474 exists; no abstract was available to confirm its content.

(v8 state, fixed in v9:) The v8 code used rounded values for verdicts and only guarded against empty resamples, not constant contrast bootstrap draws. A synthetic rare-family counterexample demonstrates why 23 clusters do not guarantee valid equivalence inference. See `audit_v8.py` and `audit_output.txt`. No real AI output, human episode adjudication, protocol approval, or GitHub upload performed.

## 4. Blocking work and decisions

- [ ] **P0 / both:** Obtain written TSA clarification on one generated dataset plus EPA reference data; confirm regional/state submission dates, semifinal materials and device rules. Do not assume permission.
- [x] **P0 / technical (v10):** EPA source rebuild without method 236/238; every dependent file rerun.
- [ ] **P0 / technical:** Independently rerun the full v10 self-test (26 checks) in the pinned environment. Implement adjudicated family mapping and primary sample eligibility in scorer; validate nonmissing family/episode IDs, input and prompt hashes, exact frozen estimand, finite variance/intervals, sparse discordance, no silent weighting overrides. Do not treat 20 clusters as proof of adequate inference.
- [ ] **P0 / both:** Review 10 random prompts per condition individually; approve engineering pilot. Run real 2020 pilot with one exact model ID and three repeats, log request order, validate outputs and score with corrected scorer. Never commit API credentials; cost estimate $1–2 is model-dependent and unverified.
- [ ] **P0 / both (v11):** Decide the neighbor rule (150 km gives 17 families, below the guard; 200 km gives 22) and the isolated-extremes question before any AI output. See `pilot/README.md`, decisions 8-10.
- [ ] **P0 / both (v12):** Decide the four v12 items (radius, supplement, detector benchmark, caps and model) and fill every row of `PROTOCOL_APPROVAL.md`; then rebuild every stage under the final `pilot/design_config.json` and rerun `pilot/tests/e2e/e2e_confirmatory.py`.
- [x] **P0 / technical (v12):** End-to-end synthetic confirmatory run with negative cases (ChatGPT's release gate).
- [ ] **P0 / both:** Independently adjudicate all 56 v10 candidates (use the v10 review sheet; IDs renumbered), prioritizing coverage across families; preserve reviewer decisions and source evidence. Do not invent event independence or split events to reach a desired count.
- [ ] **P1 / technical:** Lock the four-variant selection rule on pre-2021 data; keep outcome-enriched unweighted regression as a classification-focused comparator and disclose its calibration tradeoff. Region-date weighted sensitivity independently reproduced (22.11% vs IDW 23.41% balanced error); it is not family-weighted validation. Align Western family-weighted selection/validation sensitivity with final estimand if feasible. Train the final selected specification using approved 2018–2020 data and freeze it.
- [ ] **P1 / technical:** V8 provides raw EPA archive hashes and separate manifests; verify against actual raw downloads when reproducing. Preserve reproducible end-to-end acquisition manifest. Distinguish missing HMS from confirmed no plume; handle cross-year weather windows, negative measured concentrations, and missing precipitation. Pilot: 18/50 lack precipitation, including 3 without weather; one approximate six-hour aggregation.
- [ ] **P1 / both:** Fill in and date `PROTOCOL_APPROVAL.md`, item by item, separately.
- [ ] **P1 / both:** Freeze protocol by Dec 15 only if the data and rules support it. Lock final episode list, sample size and selection, weighting/estimands, comparator and model, margins, missing-output policy, multiplicity, scoring key hash, and exact prompts. Date both partners' approval. If infeasible, narrow scope rather than force a result.
- [ ] **P1 / both:** Begin timed semifinal practice in December, independent of the research pipeline.

## 5. Competition strategy and schedule

Current national rubric: portfolio 80 (Results 20, AI Reflection 10), poster 70 (Supporting Information 20), semifinal 80, total 230. Portfolio determines Top 24; poster round determines Top 12; top 10 announced after semifinal. Goal: exemplary performance on every criterion, not an estimated or guaranteed perfect score. Presentation still matters even though the standalone Communication criterion was removed. Official guide controls.

| Milestone | Date / status |
| --- | --- |
| Pilot, episode review and rule clarification | Immediate |
| Protocol freeze | Dec 15, 2026, internal target |
| Full generated dataset | Jan 5 internal stretch; Jan 10 working plan |
| Core analysis/figures | Jan 17 internal target |
| First complete portfolio | Jan 24 internal target |
| Regional-ready portfolio | Mid-January contingency; Jan 31/Feb 4 old targets may be too late. Confirm exact Eastern upload deadline now. |
| Eastern Regionals | Feb 12, 2027 (ECU; exact submission requirements pending confirmation) |
| State-ready package | Mar 14 internal target, earlier if required |
| NC state conference | Apr 15–17, 2027 (Greensboro) |
| Nationals upload | May 17–19, 2027 previously reported; reconfirm official event-specific dates |
| Nationals, if qualified | Jun 23–27, 2027 (Orlando, previously verified; reconfirm) |

State registration window previously verified as Dec 1–Feb 26; registration is not the portfolio deadline. Current NCTSA calls: [Regional](https://www.nctsa.org/regional-conferences), [State](https://www.nctsa.org/state-conference), [National dates](https://tsaweb.org/conferences/2027-national-tsa-conference/dates-and-deadlines_2027). Keep the earliest applicable confirmed deadline.

Portfolio: official section order; intro 1 page, data dictionary max 2, methods 1, conclusions max 2, next steps 1, AI Reflection max 4. Results/appendix as needed. Professional citation style and at least three source types. Separate one-page digital poster. Use readable original figures and trace every number to code. Poster: central practical effect and interval as hero; factorial grid secondary; measured-vs-generated diagnostic, NC example, environmental/economic/social/ethical implications. No invented findings or decorative charts masquerading as data. Test comprehension with unfamiliar viewers. Semifinal: rotate dataset types, practice offline on one laptop; confirm permission before bringing prepared code/templates. Target biweekly drills starting December and weekly by February if feasible.

## 6. Historical benchmarks and research register

Verified/accessible evidence: 2025 and 2026 WA state first-place portfolios (housing segregation and park tourism); Eastlake chapter 2025 national third reported by ChatGPT from the official results page (Data Science and Analytics HS, Team 1; Claude could not open that page with its tools); exact state/national submission identity unconfirmed; 2026 tourism economics national Top 24 per competitor documentation. Other housing and digital divide projects, poster and repositories have uncertain placements. The 2024 national champion (microplastics in yeast) is known from a school district story, not a full portfolio. No full 2025/2026 national champion portfolios recovered. Avoid attributing unverified motives, fabrication or judge behavior to competitors. Compare old portfolios using shared 70-point criteria, not penalizing them for the new AI Reflection. Retain clear quantitative questions, logical chart progression, observation/interpretation captions, readable maps, limitations and practical next steps. See `TSA Data Science 2027 Winner Analysis and Project Plan (2).docx` (Nov 25 winner-audit section; historical sections contain superseded heat plans and some claims needing correction).

Starting sources (verify full texts and exact claims before citation in final student work):

- [EPA AirData](https://aqs.epa.gov/aqsweb/airdata/download_files.html), [NOAA HMS archive](https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/), [NOAA ISD](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database), [NC DEQ exceptional events](https://www.deq.nc.gov/PM2.5ExceptionalEventsDemonstration).
- Burke et al. (2023), wildfire smoke and US air-quality progress: https://doi.org/10.1038/s41586-023-06522-6
- Feng et al. (2025), climate attribution of western smoke PM2.5: https://doi.org/10.1073/pnas.2421903122
- Considine et al. (2023), extreme-smoke estimation error: https://doi.org/10.1021/acs.est.2c06288
- Liu et al. (2024), surface vs aloft HMS smoke: https://doi.org/10.1071/WF23148
- AirGPT (2026), specialized instruction-tuned air-quality framework: https://doi.org/10.1016/j.inffus.2025.103730
- GeoLLM (2024), geospatial contextual prompting: https://arxiv.org/abs/2310.06213
- Roberts et al. (2017), spatial/temporal dependence in validation: https://doi.org/10.1111/ecog.02881
- Outcome-dependent sampling: https://pmc.ncbi.nlm.nih.gov/articles/PMC3664946/ ; Duan smearing: https://doi.org/10.1080/01621459.1983.10478017
- Climate-attributable wildfire mortality economic burden: https://doi.org/10.1038/s43247-025-02314-0
- [WA TSA winner archive](https://www.washingtontsa.org/high-school-events/data-science-and-analytics), [2025 national results](https://tsamembership.registermychapter.com/finalplacement/ntc2025), [2026 national results](https://tsamembership.registermychapter.com/finalplacement/ntc2026).

## 7. Repository and collaboration

Recommended layout: root `PROJECT_STATUS.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`; retain v8's `episodes/` and `pilot/` relative paths to avoid breaking scripts; add `research/`, `winner-analysis/`, `guidelines/`, `portfolio/`, `poster/`, `semifinal/` and `results/` as needed. Archive v6/v6.1 as superseded history. Store raw large downloads outside Git, with hashes/download scripts; keep evaluation truth inaccessible to generation processes and AI sessions generating experimental values. Private repository and separate branches; review pull requests together. Do not commit `.env`, keys, raw private chats or restricted competition files without checking permissions. Keep student ownership and comply with current TSA AI rules. Separate pilot, mock and confirmatory outputs conspicuously.

Proposed division (confirm with partner): Abhinav leads code/statistics; Pratyush leads episode/source documentation and visual communication; both independently review episodes, understand all methods, approve changes, write reflections, present and practice. No partner approval has been assumed.

## 8. Next-session handoff

1. Read this status and `pilot/README.md` (v12 section first); review the open blockers above.
2. Use the existing pipeline, not a new project. Use v12: rerun the self-test and `pilot/tests/e2e/e2e_confirmatory.py`, then run the engineering pilot only when credentials and team approval are available.
3. Do not claim that the pilot, episode adjudication or confirmatory experiment has already succeeded. Report actual test outcomes and blockers.
4. For each substantive revision, verify primary literature, compare the applicable historical winning examples under their own year's guidelines, and audit against the current rubric. Prioritize meaningful scientific and communication improvements, not extra complexity. No guarantee of winning and no invented evidence.

### Change log

- **2026-11-25:** Consolidated current v6 state, separate bootstrap correction, winner-audit findings, deadline plan and outstanding decisions for shared GitHub use. No new API calls, protocol approval, episode adjudication or GitHub upload performed by this document.

- **2026-11-25 (v7 update):** Independently checked v7 preflight, three bootstrap tests, historical regression variant selection and pilot-date overlap. Full 16-check suite reported by Claude, not independently repeated. No real AI requests, new episode adjudication, protocol approval or GitHub upload. Washington example PDFs available; retain evidence limits. Regional submission may precede Jan 31; Western Jan 18–22 is reported by Claude, not evidence of an Eastern deadline. Ask advisor now; prioritize a mid-January portfolio contingency.

- **2026-11-26 (v8 update):** Independently verified preflight, bootstrap regression tests, comparator arithmetic and sensitivity using packaged data (dependency workaround), family counts and new IDW structural ceiling diagnostics. Recommend broader warm season and family-level inference subject to review and both partners' approval. No complete 20-check rerun, raw source rebuild or paid AI generation; no remote push.

- **2026-11-26 (v9 update, Claude):** Reproduced every number in `audit_v8.py` (family counts, region-day bands, IDW ceiling 122/122 and West May–October 116/116, small-family counterexample). Implemented the v8-audit fixes in the scorer and plan; chose the unit t interval by a pre-AI coverage simulation; found and corrected the T640X raw-vs-corrected pairing error in the instrument table (12.6%, bounds unchanged); revised the primary-population proposal to adjudicated wildfire smoke in any month; added repo-root files and ChatGPT's audit under `research-audits/`. No real AI requests, adjudication, protocol approval or remote push.

- **2026-11-27 (ChatGPT v9 audit):** found that the original T640/T640X streams entered the site-day values (EPA advisory: exclude 236/238); reproduced the comparator and found the regression also misses every all-neighbors-below high; proposed realized vs population coverage, opposite-day pairing and within-family blocks in the simulation; a 5-family sign counterexample; the zero-net wording bug; recovery matrix; interval consistency; approval records. No AI requests, rebuild, adjudication or push.

- **2026-11-28 (v10 update, Claude):** Rebuilt all EPA-derived data without method 236/238 and reran the pipeline; confirmed the ceiling finding on rebuilt data (120/120 both methods); implemented the sign-flip Q1 rule, the recovery matrix, interval consistency, self-hash, approval gate and `PROTOCOL_APPROVAL.md`; found and fixed Claude's own v9 simulation error (uncalibrated bound scenario) and froze a 98% studentized bootstrap Q2 rule that holds its error rate; withdrew the "9 is stricter than instrument disagreement" claim; verified Orr 2025, Johnson and Garcia-Menendez 2022 and rapidfire 2024. Self-test 26/26. No real AI requests, adjudication, protocol approval or remote push.

- **2026-11-28 (ChatGPT v10 audit):** read the EPA advisory; reproduced preflight, 13 unit tests, all 200 comparator predictions and five sensitivity scenarios, the episode grouping and the ceiling table; rare-family counterexamples for Q1 and Q2; quantified the three-site exclusion (189 of 2,101, 170 in 1-2 site groups); one hidden extreme in the pilot; proposed v11 protocol, register, sampler scaffold. No AI requests, adjudication or push.

- **2026-11-30 (v14 update, Claude):** verified ChatGPT's v13 audit (reproduced its frame bounds and figure numbers); built the known-frame estimator, open-high census option, single-repeat generation range, no-verdict rule for domain-cut cells, design-weighted forecaster's scorecard and above-neighbor share, performance diagram, data dictionary generator and the Bordt-style memorization probe; topic-by-topic literature audit. No AI requests, adjudication or approval.
- **2026-11-29 (v13 update, Claude):** verified ChatGPT's v12 audit (eight points correct and fixed, one already done, one partly outdated on model settings); review gate, approval roster, refusal order, population overlap, frame result and conservative frame bound, degenerate-cell count, repeat straddle share; generator ready for Claude Haiku 5.5 (temperature omitted, effort and thinking settings, API version recorded); 200 km figure set; independent review packet and merge script; datasheet and coordinator email drafts; corrected Claude's v12 detector and Hoeffding wording. Self-test 31/31, e2e 75/75, 27 unit tests. No AI requests, adjudication, approval or remote push.
- **2026-11-29 (v11 update, Claude):** reproduced ChatGPT's stress results and exclusion counts exactly; reran its mixtures with real family sizes and noise (Q1 false claims up to 20% and Q2 false equivalence up to 12.8% when AI and IDW miss the same days); Q2 made descriptive, Q1 given a stated assumption and tipping point; ceiling recovery key secondary; design weights, clustered episode intervals, false-alarm bounds; generation settings and approval hash enforced at freeze, generation and scoring; registry builder, exclusion ledger and stratified sampler with tests; found that only 17 families qualify under the 150 km neighbor rule (22 at 200 km) and that dropped small groups are 76% hidden extremes; two portfolio figures, research register, weakness register, semifinal plan, data dictionary draft. Self-test 31/31. No AI requests, adjudication, approval or remote push.

- **2026-11-29 (ChatGPT v11 audit):** confirmed that confirmatory mode never activated the family unit or adjudication filter, that the sample could not enter the context step, that the radius lived in one script, and that the approval gate read only the status line; reproduced the 9.9% vs 76.3% screening finding; sized 150 vs 200 km budgets; trained an exploratory logistic (21 of 119 hidden highs); corrected Claude's Hoeffding and "unreachable" claims; confirmed the 2027 & 2028 rubric (80/70/80 = 230); proposed v12 release gates including an end-to-end synthetic run. No AI requests or push.

- **2026-11-29 (v12 update, Claude):** fixed all four P0 defects and the strict parser, review validation, weighted bounds and labels; built the end-to-end synthetic confirmatory test with negative cases; reproduced the classifier and showed its edge depends on the training population; recalibrated the stress test on the real sampled structure; corrected Claude's own errors (include/keep, rubric label, Bahadur-Savage scope, refused freeze writing files); added the Hoeffding and finite-frame intervals, a radius validation, a footprint sensitivity, a supplement path and a proposed detection benchmark; redrew both figures. No AI requests, adjudication, approval or remote push.

### Follow-up verification record, Dec 2, 2026

- The complete combined unit suite after the comparator-parity patch passed **76/76** (`pilot/tests` plus `episodes/tests`). This includes the new wind-direction encoding, EPA snapshot-date, stale sensitivity-input refusal and existing method/reference checks.
- The fast synthetic end-to-end run passed all registry, review, sampling, context, comparator-build, approval/freeze, comparator-schema/hash-binding and 735 fake-provider generation checks. The run was resumed manually after the generation stage: the scorer passed its four negative controls (changed comparator model hash, missing comparator, missing detector and mock scoring refusal), produced a successful primary result, and matched an independent recomputation of the primary estimate. The family-unit table and known-frame estimator checks also passed. The extended sensitivity sequence did not complete within the execution window, so this is **not** reported as a full end-to-end pass.
- The current source tree's old comparator model/training/prediction files correctly trigger the new fail-closed freeze refusal. The ZIP does not include the full raw 2018-2020 AQS site-day files or the corresponding HMS cache required to rebuild them; `site_days_2018_2020_qc.csv` is only a QC summary. Do not fabricate or backfill the missing wind-direction columns. Rebuild after the raw source archives and cache are restored.
- The production self-test was not run to completion because the checked-in plan and comparator are intentionally marked stale. It must be rerun only after the comparator is rebuilt and the plan is frozen again. No protocol approval, human review, live API call, or confirmatory AI generation is implied by these software tests.
