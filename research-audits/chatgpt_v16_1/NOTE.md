# v16.1 implementation and red-team audit

**Date:** December 2, 2026  
**Base:** v16 project ZIP and `claude/v16-release` source snapshot  
**Scope:** incorporate the user-provided v16 audit critique, correct its technical overreach, patch implementation defects found while doing so, and record gates that cannot be closed without raw AQS archives, human review, coordinator response or real API execution.

## Executive verdict

The v16.1 patch closes several genuine engineering and documentation weaknesses. It does not establish scientific results or competition readiness. The highest-value remaining work is now execution: independent episode reviews, raw-archive method-code inventory, final-radius rebuild, target-and-neighbor method-class sensitivity, live model smoke test, memorization probe, throughput pilot, protocol approval, and actual confirmatory generation.

## Adopted from the supplied audit

| Finding | Classification | v16.1 action | Evidence / remaining gate |
|---|---|---|---|
| Prompt language implied a single monitor reading although the target is a POC-aggregated site-day | Correct and important | Prompts now call it a study-defined AQS site-day summary and state the POC-median definition | `pilot/08_prompts.py`; regenerate prompts and analysis plan through `13_freeze_plan.py` |
| Method-name substring classification misses relevant AQS methods and misses neighbor methods | Correct and important | Retain EPA 88101 method-code lookup; both site-day builders fail closed on missing, non-integer or unmapped retained codes; audit includes target and every selected neighbor | `episodes/aqs_method_lib.py`, `episodes/01_site_days.py`, `pilot/01_site_days.py`, `pilot/21_truth_instrument_audit.py`; full historical code coverage still requires raw archives |
| Neighbor method audit should validate the exact selected neighbor network | Correct and important | Recompute and compare the registry's neighbor IDs and rounded distances against the source frame; missing selected-neighbor metadata now stops the audit | `pilot/21_truth_instrument_audit.py`; requires full 15-state raw archives and final registry |
| Existing ceiling-change count conflated “all neighbors below threshold” with “target is high and all neighbors below” | Correct and important; newly caught during patch review | Separate target-high, neighbor-ceiling and hidden-extreme states; count only the change in neighbor ceiling status | `episodes/reference_lib.py::threshold_status`, `pilot/21_truth_instrument_audit.py`; regression test added |
| Kappa must exclude four Southeast scope-only exclusions | Already addressed in v16.0; retained | Separate scope checks from substantive West agreement; kappa/raw agreement/confusion and exact merge-target agreement are separate | `episodes/09_merge_reviews.py`, `episodes/review_packet/README.md`, `episodes/tests/test_merge_scope_kappa.py` |
| Require two distinct sources per partner for West keep/merge | Already addressed in v16.0; strengthened | Merge and registry gates use URL canonicalization so tracking/query/fragment variants do not count as two sources | `episodes/09_merge_reviews.py`, `episodes/06_build_registry.py` |
| Census uncertainty language must not claim “zero uncertainty” | Already addressed in v16.0; retained | Current plan says census removes only high-day design-sampling component; measurement, adjudication, generation, selection and external-generalization uncertainty remain | `pilot/13_freeze_plan.py`, `pilot/10_score.py`, `portfolio/DECISIONS_DEC15.md` |
| Missing-answer FAR bounds must bracket complete-case FAR | Already addressed in v16.0; tested | Retain scorer/e2e assertion and family-weighted low-day missingness endpoints | `pilot/10_score.py`, `pilot/tests/e2e/e2e_confirmatory.py` |
| 3-repeat direction must be descriptive, not a significance/winner claim | Already addressed in v16.0; retained | Single-repeat direction rule is explicitly descriptive; unparsed high answers count as misses | `pilot/10_score.py`, `pilot/13_freeze_plan.py`, `portfolio/DECISIONS_DEC15.md` |
| Regression has less information than arm B | Already addressed in v16.0; retained | Keep `arm_b - ctx_reg` exploratory/unequal-information; shared-input comparison remains `arm_n_masked - IDW` | `pilot/08_prompts.py`, `pilot/comparator_lib.py`, `pilot/analysis_plan.json` |
| “Anonymous” overstates masking | Already addressed in v16.0; retained | Use “identifier-masked”; state that contextual information may still reveal the event | `pilot/08_prompts.py`, `portfolio/DECISIONS_DEC15.md` |
| 750-request pilot must follow radius decision and full rebuild | Correct and important | Execution schedule now places the 750-request pilot after radius selection and rebuilding registry, inputs, comparator, prompts and manifests; only the five-request smoke test and memorization probe can run earlier | `portfolio/DECISIONS_DEC15.md` |
| Keep all four environmental, economic, social and ethical impact lenses | Correct competition-risk correction | Added a compact four-lens poster strip to the poster blueprint; claims are contextual and cited, not project findings | `portfolio/POSTER_BLUEPRINT.md` |
| Do not let literature review delay execution | Correct and important | Corrected source-status language and Bordt citation; deeper optional full-text reading is deferred until after Dec 19 | `research/FUTURE_WORK_MAP.md`, `research/RESEARCH_REGISTER.md` |
| “ICDC” is wrong for TSA | Correct but minor | This audit uses “TSA Nationals” throughout; older DECA references are not relabeled | Project notes / future drafts |

## Important correction to the supplied audit: lowest POC is NOT the primary monitor

The supplied audit recommends comparing the median with a “primary-monitor / lowest-POC rule (EPA Appendix N style).” The Appendix N primary-monitor rule is real, but **lowest POC is not a valid implementation of it**.

EPA's AQS Data Dictionary states that POC distinguishes instruments at a site and explicitly says POC 1 does not mean the primary monitor. EPA's POC technical note explains that the designated primary monitor's daily record is augmented by collocated FRM/FEM/ARM values under Appendix N. The daily AirData extract used here does not carry the designated-primary-monitor flag needed to identify that series. Therefore:

- Do not implement “lowest POC” as a primary-monitor sensitivity.
- Keep the study-defined median of POC-level daily values as the declared research reference, with maximum-POC and non-T640 sensitivities.
- Do not call the study median EPA's official combined site data record or NAAQS design-value input.
- If the team later wants a true Appendix N sensitivity, first obtain authoritative monitor-designation history for each site and date; do not infer it from POC number.

Sources: [EPA AQS Data Dictionary](https://aqs.epa.gov/aqsweb/documents/AQS_Data_Dictionary.html); [EPA AQS POC Technical Note](https://www.epa.gov/aqs/aqs-tech-note-poc-6-28-13); [40 CFR Part 50 Appendix N](https://www.law.cornell.edu/cfr/text/40/appendix-N_to_part_50). The EPA technical note states that the default PM2.5 site record uses designated primary monitor values, augmented with collocated monitor values when the primary does not produce a valid daily value. The Data Dictionary states POC 1 is not the primary designation.

## Additional code defects corrected during implementation

1. **Ceiling logic:** the previous sensitivity summary compared `target_ceiling_primary` with `target_hidden_non_t640`. Those are not the same quantity. A low target can have all neighbors below 35.5, so its ceiling flag is true while it is not a hidden extreme. The patch now computes and compares `target_ceiling_non_t640` separately, and hidden extreme is the conjunction `target_high_non_t640 AND target_ceiling_non_t640`.
2. **Neighbor universe:** the registry's `neighbors()` function selects from the complete 15-state source frame. The audit had reselected non-T640 neighbors from West-only rows. It now uses all source states, matching the registry's candidate universe.
3. **Neighbor provenance:** the audit previously counted missing neighbor metadata but proceeded. It now refuses when any selected neighbor lacks method classification and verifies stored IDs/distances reproduce from the source frame.
4. **Method-code parser:** `int(float(code))` silently converted fractional codes such as 118.5 to 118. The new parser rejects non-integer, non-finite and boolean values.
5. **Method map enforcement:** both `episodes/01_site_days.py` and `pilot/01_site_days.py` now validate every retained 88101 code before excluding 236/238. `13_freeze_plan.py` applies the same fail-closed validation when raw daily files are processed.
6. **Source URL duplication:** reviewer URLs now canonicalize host case, default ports, trailing/repeated slashes, tracking query parameters, query ordering and fragments before counting distinct sources.
7. **Fast end-to-end test:** the fast synthetic fixture can be a census in every cell, yielding a legitimate zero-width finite-frame interval. The test incorrectly required `half > 0`; it now allows zero width when the hand-computed variance is zero and still checks exact endpoints.

## EPA method-code spot verification

The official EPA criteria-method table identifies:

- 184 as Thermo 5030 SHARP, beta attenuation;
- 195 as GRIMM EDM 180, laser light scattering;
- 203 as Opsis SM200-Dust, beta attenuation;
- 273 as Met One OPX 1025, broadband spectroscopy;
- 236/238 as original T640/T640X broadband spectroscopy;
- 636/638 as aligned T640/T640X;
- 736/738 as corrected T640/T640X.

The map assigns these to `bam`, `optical_other`, `bam`, `optical_other`, and `t640` as appropriate. These are method-class labels; they do not identify a unique physical monitor serial number. The report columns now say `truth_method_classes`, not `truth_instruments`. This spot-check is not a substitute for enumerating all method codes present in the raw 2018-2025 15-state archives. The build now stops on any unmapped code; the historical coverage gate remains open until the raw files are processed.

Source: [EPA Sampling Methods for Criteria Pollutants](https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html), PM2.5 parameter 88101 rows 184, 195, 203, 273, 236, 238, 636, 638, 736 and 738.

## Test and execution status

- Self-test: **31/31 passed** after the code changes.
- Unit tests: **70 passed** (`python -m pytest -q pilot/tests episodes/tests`).
- Full end-to-end core run: **93/93 passed** with 1,875 fake-provider rows before the final FRM/FEM/ARM method-type suitability guard was added. The latest rerun after that guard passed registry, sampling, freeze and all 1,875 generation checks but timed out before scoring/terminal assertions. The helper/CLI behavior is covered by the final 70-test suite. This is synthetic software validation, not a real AI experiment.
- Raw AQS 2018-2025 method-code inventory and target/neighbor audit: not run because the raw annual AQS archives are not present in the working directory.
- Human adjudication: not done. The 56 reviews must be completed independently by both partners.
- Five-request live API smoke test, approximately 170-request memorization probe, and 750-request throughput pilot: not run.
- Confirmatory AI generation: not run; `PROTOCOL_APPROVAL.md` remains not approved.
- 150 km vs 200 km: not decided; 150 km remains the active config pending both partners' approval.

## Bundle and schedule

The v16 Git bundle passes `git bundle verify` against a repository that already has its prerequisite objects, but a fresh clone from the bundle alone fails with missing prerequisite object `2fbc9838c3a515ddaa97198abc341125669f9104` while traversing commit `6b84af8c1565b7724e2a87a7e8440f7379e942c2`. This is an incremental bundle with external prerequisites, not proof of repository corruption. After committing v16.1, regenerate a self-contained bundle with `git bundle create repo_v16.1.bundle --all` and test by cloning it into a clean directory.

The 750-request pilot must happen only after the radius choice and full dependent-input rebuild. The early five-request API smoke test and memorization probe do not depend on radius and may happen earlier. Do not begin the 83-candidate supplement until the primary 56 reviews are complete and merged.

## Remaining highest-priority gates

1. Coordinator response: structured `generations.csv` delivery, separate EPA reference/context files, exact PDF upload process, state advisor approval, and semifinal template/software rules.
2. Both partners independently adjudicate all 56 candidates with required evidence.
3. Rebuild all raw site-days under the dated EPA method map; report the complete method-code inventory and stop on unknown codes.
4. Choose 150 or 200 km and rebuild every dependent artifact.
5. Run POC aggregation sensitivity and exact target-plus-neighbor method-class audit.
6. Run the real API smoke test and memorization probe; select the pinned model/settings only after seeing the returned model and output behavior.
7. Run the 750-request throughput pilot on the rebuilt final inputs; choose high-day census/cap and cost.
8. Complete and sign every required protocol row; refreeze hashes; only then run confirmatory generation.
9. Build poster/portfolio from actual results and practice the TSA semifinal on battery power.


## Addendum, Dec 2: designated-primary metadata and outcome terminology

The earlier audit correctly rejected a lowest-POC proxy, but it understated the availability of authoritative AQS metadata. EPA's AQS Data Dictionary defines `Primary Monitor POC` as the NAAQS primary POC on the indicated date, assigned from the site Primary Monitor Periods record. The POC field itself has no primary meaning, and POC 1 does not indicate primary. The daily AirData extract used by this project does not carry the date-ranged designation; the AQS monitor profile's `Primary Indicator` is an as-of-date flag and must not be substituted for historical periods.

The v16.1 patch now includes `episodes/primary_monitor_lib.py` and an optional `--primary-periods` input to `episodes/10_reference_sensitivity.py`. It requires exactly one active primary period for every site-date in the sensitivity frame, requires each included POC-day to use an EPA method type of FRM/FEM/ARM, uses the designated POC's retained daily value when present, and averages available suitable collocated POC-day values when the primary is missing. It refuses missing or overlapping periods. This is **Appendix N-inspired**, not an official EPA combined site record, because the project's filtered POC-day inputs do not reproduce every regulatory suitability/completeness/certification rule. The primary-period export itself is not present yet, so the sensitivity is implemented but not executed.

The supplied audit's phrase "primary-monitor / lowest-POC rule" is internally contradictory: lowest POC is not the primary-monitor rule. Do not infer it. Obtain the authoritative date-ranged records from AQS and populate `episodes/primary_monitor_periods_TEMPLATE.csv`.

A related wording fix is required throughout the final entry: the primary reference is a median across POC-level site-day summaries, not the designated-primary/combined site record. Therefore call outcomes **35.5-threshold-high site-days**, not official EPA USG+ AQI days. The 35.5 value is the concentration breakpoint associated with the start of the USG band; the study-defined median itself is not an official AQI assignment.

Additional official sources verified Dec 2:
- [AQS Primary Monitor Period transaction guide](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Primary%20Monitor%20Period.html): 88101 requires a primary period; periods are date-ranged; if only one monitor exists it is primary.
- [AQS POC data dictionary](https://aqs.epa.gov/aqsweb/documents/AQS_Data_Dictionary.html): POC 1 does not identify the primary monitor; `Primary Monitor POC` is the NAAQS primary POC on the indicated date, assigned from the site Primary Monitor Periods record.
- [EPA explanation of Primary Monitor Periods](https://www.epa.gov/aqs/when-exactly-does-it-matter-what-information-has-been-added-maintain-site-primary-monitor): records matter for site-level combinations and design values.
- [40 CFR Part 50 Appendix N](https://www.govinfo.gov/content/pkg/CFR-2025-title40-vol2/xhtml/CFR-2025-title40-vol2-part50-appN.html): site-level PM2.5 data combination and collocated substitution rules.
- [40 CFR Part 58 Appendix G](https://www.law.cornell.edu/cfr/text/40/appendix-G_to_part_58): AQI calculation/truncation rules; do not cite Appendix N for truncation.

### New test status

The import-path defect in `episodes/09_merge_reviews.py` was corrected so it can be loaded by pytest as well as executed as a script. Three new primary-monitor sensitivity tests now cover designated POC selection, collocated fallback, missing-period refusal (even when only one POC reported that day), and overlapping-period refusal. The complete 70-test unit suite and 31/31 self-test pass. The v16.1-core full end-to-end passed 93/93 before the final method-type gate; the latest rerun after that gate reached generation completion but timed out before scoring. The primary-period sensitivity remains unrun because the authoritative AQS date-ranged export has not been obtained.


## Addendum, Dec 2: suitability gate restricted to the actual Appendix N candidate monitors

A final code review found that the first version of `require_naaqs_suitable_poc_days` applied the FRM/FEM/ARM method-type gate to every POC at a site. Appendix N's combined site record uses the designated primary monitor and its explicitly collocated monitors; an unrelated non-collocated research POC at the same site is not automatically part of that record. The gate is now applied only to the date-specific designated primary POC and the explicitly documented collocated POCs. Unrelated POCs do not trigger an irrelevant refusal and cannot be used as fallback values.

- `episodes/primary_monitor_lib.py::appendix_n_candidate_poc_days` builds the candidate subset from the active date-ranged primary period.
- `require_naaqs_suitable_poc_days(poc_days, primary_periods)` checks only those candidate rows.
- The unit test includes a non-collocated POC with method type OTHER (must not fail) and an explicitly collocated POC with an unsuitable method (must fail).
- CLI test's expected refusal message was updated.

This still does not establish full regulatory suitability: the method-type table is a necessary gate, not proof that the specific FEM/ARM is approved for that network and date, that the instrument met all QA criteria, or that the annual network plan supports its use. AQS/agency suitability and collocation evidence must be retained in the source ledger.

Focused verification after this final guard:
- `episodes/tests/test_primary_monitor_lib.py` plus `episodes/tests/test_reference_sensitivity_cli.py`: 9 passed.
- The complete v16.1 base suite before this final guard: 73 passed.
- The full suite was not re-completed after this final guard in the current execution environment; the final targeted tests passed. Do not report a new 73/73 post-guard run until it is rerun.


## Addendum, Dec 2: wind-direction parity in the secondary regression

The v16 audit correctly identified that the conventional contextual regression lacked the wind-direction category supplied to `arm_b`. The v16.1 follow-up now gives the regression the same eight-point compass category, encoded as circular sine/cosine features plus a missing-direction flag. This makes the treatment of north/northwest geometrically sensible and closes that specific input omission.

The comparator remains feature-compressed: it does not receive individual neighbor bearings or individual neighbor values, which `arm_b` does receive. Therefore `arm_b - ctx_reg` remains exploratory and must not be presented as a fair model-class comparison. The shared-input comparison remains `arm_n_masked - IDW`.

The checked-in comparator training table, model and predictions predate the new feature schema and are stale. The sensitivity script and freeze path now refuse the old artifacts. Rebuild the comparator from raw pre-2021 sources using the current code before freezing; then regenerate all predictions and sensitivity outputs. The freeze plan and scorer bind the model, training, prediction files and feature-building code by SHA-256.

The EPA live PM2.5 method table page is dated Dec 1, 2026. The project lookup contains 42 88101 method codes and matches the live page's code list (42 present, 0 missing, 0 extra). This validates the current lookup list against the current page, not the completeness of the raw historical 2018-2025 method-code population.
