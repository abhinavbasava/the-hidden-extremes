# Changelog

**December 16 local development study (separate exploratory work).** See research-audits/local_dec16/METHODS.md. Generated 6,665 chronological site-day reconstructions with three local Gaussian mixture conditions and 59,985 stochastic values. Weather median recovered 1/68 hidden highs, with 302 misses and 260 false alarms overall versus IDW 262 and 288. This is development-only, with no paid calls, final model change, approvals, or confirmatory generation. Candidate-level source reviews remain outside this branch to preserve independence.


Each version replaces the previous one on `main`; tags keep every version.
Details live in `pilot/README.md` ("Changes from ...").

- **v18.3 (Dec 12, 2026), main repair after PR #9, ChatGPT Dec 12 audit.** PR #9 merged with a failing release gate (run 48877368129). Fixed its three defects: the Dec 11 Opus settings now come from `13_freeze_plan.py` (new `--max-tokens unfrozen`) instead of hand edits, and the plan is regenerated so its manifest hash matches; `test_v15_probe.py` expects the probe's max/65,536 defaults; the validator's zero-truncation and 99% parse gates refuse engineering runs but only report on confirmatory runs, where the frozen missing-value rules apply (needs both partners' approval). The release gate now runs on every PR into main. New `test_v18_3_plan_integrity.py`. Approval sheet Generation and Neighbor radius rows reconciled with the Dec 11 decisions before any signature. Scorer writes `<out>_calibration.csv` (error by official EPA 2024 AQI category, breakpoints fixed in advance), checked independently in e2e. Four-radius development comparison (`portfolio/RADIUS_FOUR_WAY_DEV.md`). Opus cost scenarios, direction memo (`portfolio/DIRECTION_DEC12.md`), audit classification (`research-audits/chatgpt_dec12/NOTE.md`), preserved CI artifacts.
- **v18.2 (Dec 8, 2026), follow-up source audit and competition execution update.** `aggregate_lib.frozen_run_problems` now checks provider, model, temperature, max tokens, repeats, order seed, effort, thinking and the frozen generator hash; confirmatory plans fail closed when any required setting is absent. Added regression tests for each setting and generator-hash mismatch. The scorer's smoke-density and nearest-neighbor strata now report weighted answered-low false-alarm rates and all-missing-low-quiet/all-missing-low-alarm endpoints, with e2e formula assertions. Updated the current status, threat register, 30-drill semifinal plan, advancement-gate rubric, theme dataset/500-row interpretation and defense questions. **Validation pending:** v18.2 tests have not yet been executed in a Python-capable environment; v18.1 test logs are not v18.2 results.
- **v18.1 (Dec 7, 2026), consolidated audit of v18.** Shared `frozen_run_problems` (repeats, model, temperature, max_tokens from the frozen plan) used by scorer and exporter; exporter rebuilds metadata from `pilot_inputs.csv` and checks it, requires an approved confirmatory plan by default, stamps `--engineering` and `--fixture` exports NOT_FOR_SUBMISSION, and refuses synthetic, patched or mock transport; generator records `transport`; fake provider labels its rows synthetic. FAR and Peirce missing-low scenarios; strata labelled not family-weighted. `23_verify_sources.py --check-live` source-drift policy. Docs: six-part status, per-criterion semifinal thresholds, Washington winner conflict, bundle checkout.
- **v18 (Dec 6, 2026), ChatGPT v17 audit.** Shared repeat rule and parser (`pilot/aggregate_lib.py`) used by the scorer and the theme-dataset exporter, hash-bound in the plan; the exporter refuses incomplete, mixed-model, inconsistent or mock runs and requires a validator postflight; the scorer writes `_estimates.csv` and the e2e test proves the export equals it. Missing-low quiet/alarm scenarios for success ratio, CSI, F1 and frequency bias; strata gain weighted denominators and coverage. Source restoration rebuilds from an empty folder (extract, rebuild, content hash, environment); evaluation-period manifest; 2021–2025 archives re-verified against EPA. Instrument-sensitivity overstatement corrected. All 30 official national placements 2024–2026; readiness matrix replaces speculative scores (v17 range was mis-added); 30-drill semifinal program; defense questions; responsible-use framework skeleton.
- **v17 (Dec 5, 2026), restored sources, rebuilt comparator, ChatGPT Dec 2–5 audit.** Restored every raw EPA and NOAA file the project depends on and verified all 1,828 against their recorded SHA-256 (random samples identical to the live servers); `pilot/23_verify_sources.py` re-checks or re-downloads them, and writes an AQS QC table showing original and aligned T640 streams side by side through 2022. Rebuilt the 2018–2020 site-day table (values identical to v10) and the contextual comparator under the wind-direction schema (same 16,520 rows, same variant; pooled miss 13.5% vs 13.3%); reran the comparator sensitivity and refroze the plan (self-test 31/31). Scorer adds RMSE, median absolute error, mean bias, F1, an always-high reference row and descriptive strata by HMS density and nearest-neighbor distance. New `pilot/22_ai_dataset_summary.py` writes the theme dataset as one row per target site-day. New `episodes/11_primary_periods_from_airdata.py` builds a labelled current-flag approximation of primary-monitor periods; vectorized primary-monitor functions (tested equal to the loop versions) and `--partial-primary-coverage` make the four-way reference sensitivity run on real data. Reports: source restoration, history ledger, winners and rubric matrix, literature and novelty, threats and schedule, expert leads, ChatGPT classification. No arms, comparators or Study 2 code added; no AI generation run.
- **v16.1 follow-up (Dec 2, 2026), comparator parity and freeze integrity.** Added circular sine/cosine encoding of the same eight-point wind-direction category supplied to `arm_b`, plus a missing-direction flag, to the secondary contextual regression. The regression remains feature-compressed and its comparison with `arm_b` remains exploratory. Versioned the feature schema; old comparator training/model/prediction artifacts are stale and now fail closed in sensitivity and freeze workflows. The analysis plan/scorer bind comparator model, training, predictions and feature-building code with SHA-256. Refreshed the 88101 method-map snapshot to EPA's Dec 1, 2026 page date (42 codes matched; historical raw-archive completeness remains open). Tightened the poster blueprint and added targeted tests. This does not approve the protocol or authorize confirmatory generation.
- **v16.1 (Dec 2, 2026), reference, review and scoring integrity patch.** Prompts identify the reference as a study-defined AQS site-day summary, not EPA's official combined site record. Both site-day builders and the raw-data freeze path fail closed on missing, fractional or unmapped retained 88101 method codes. Target-plus-neighbor audit validates exact selected neighbor IDs/distances, uses the same 15-state source universe as registry construction, refuses missing neighbor method metadata, and separately measures ceiling-status changes and hidden-extreme status. The supplied audit's proposed lowest-POC/primary-monitor proxy was rejected: EPA explicitly says POC 1 does not mean primary. Reviewer source URLs are canonicalized before distinct-source checks. Added `CURRENT_PROTOCOL.md`, `portfolio/POSTER_BLUEPRINT.md` (retains all four impact lenses), and a detailed audit note. Corrected the execution schedule so the 750-request pilot follows radius selection and the complete rebuild. Regenerated prompts and refreshed the plan/manifest through `13_freeze_plan.py --reuse-collocated`. Initial validation: self-test 31/31; unit tests 63 passed; fast synthetic e2e 93/93. Final validation and the later method-type guard are recorded in the v16.1 validation entry at the end of this file. No raw 2018-2025 method-class audit, human review, live API test, approval or confirmatory generation is completed.
- **v16 (Dec 1, 2026), after the Gemini audit.** The frame result states a direction only when the three single
  repeats agree; a zero-width (census) bound is labeled with the generation range beside it. Every miss result
  carries both methods' false-alarm rates; SEDI joins the scorecard. Sampler refuses IDW values where rounding and
  EPA truncation would disagree. Cohen's kappa in the review merge. Review packet look-alike rules; semifinal plan
  corrected (AI allowed, no internet or electricity provided, hotspot allowed); coordinator email narrowed;
  `portfolio/THEME_COMPLIANCE.md`; comparator asymmetry stated. Gemini's 36 points classified in
  `research-audits/gemini_v15/NOTE.md`.
- **v15 (Dec 1, 2026), after the ChatGPT v14 audit and a future-work reading of the literature.** v16.1 supersedes the target-only method-name instrument counts and the earlier 0.5 "harshest correction" phrasing; rerun the target-and-neighbor method-code audit before reporting instrument robustness.
  No silent estimator substitution: the scorer stops when the approved known-frame estimator fails;
  `--accept-estimator-deviation` reports the paired estimator labeled PROTOCOL DEVIATION. Exports name their
  estimator (`frame_*` = used, `paired_frame_*`, `known_frame_*`). Plan wording corrected and refrozen; new
  approval row "Integrity rules". Memorization probe: Iris positive control, permutation null, post-cutoff
  controls, frame stratum, prompt hashes, integrity refusals, INCONCLUSIVE rule; fixed a duplicate-row defect.
  New `20_development_findings.py` (severity, year imbalance, common-target radius comparison, 6.41x ratio,
  population reconciliation) and `21_truth_instrument_audit.py` (which instrument made each truth value; the
  largest development case rests on a T640X reading about twice its collocated filter). Scorer
  `--truth-classes` sensitivity. `episodes/00_aqs_api_to_csv.py` for post-cutoff 2026 data. Figures lead with
  30.3% and 8.5% / 37.5% / 6.4x, annotate the validated Spanish Fork case, export PDF and SVG. Docs:
  `research/FUTURE_WORK_MAP.md`, `research/TOPIC_AUDIT_v15.md`, `portfolio/SOURCE_POPULATIONS.md`,
  `CASE_STUDY_VALIDATION.md`, `STUDY2_POSTCUTOFF_PLAN.md`, `DECISIONS_DEC15.md`. Corrected Claude's v14
  equal-weighting wording.
- **v14 (Nov 30, 2026), after the ChatGPT v13 audit and a topic-by-topic literature search.**
  Known-frame estimator (PROPOSED primary): the sampler records each cell's exact frame IDW miss count;
  the scorer subtracts the exact frame IDW rate from the design-weighted AI rate, halving the conservative
  bound, and refuses the estimator when a frame count disagrees with the sampled IDW calls. Open-high cap
  (`all` = census of highs). Single-repeat estimates (generation variability). No bound or verdict when
  the domain cuts sampling cells; bound wording conditions on fixed potential AI answers. Design-weighted
  forecaster's scorecard (POD, FAR, CSI, Peirce) and the share of answers above the highest neighbor;
  performance-diagram figure. `19_memorization_probe.py` (Bordt et al. 2024 memorization tests on EPA
  daily files). `portfolio/make_data_dictionary.py` (examples read from the data). Figure 2: IDW spelled
  out, ceiling miniature, 30.3% of misses are hidden extremes; figure 1b: why the screen exists.
  `research/TOPIC_AUDIT_v14.md`; register additions (Considine 2023, Mangussi 2026, Bordt 2024, GeoLLM,
  anchoring, Roebber 2009 and others). Self-test 31/31, end-to-end 82/82 (26 refusals), 34 unit tests.
- **v13 (Nov 29, 2026), after the ChatGPT v12 audit.** Review gate: kept or
  merged episodes need `ground_consistent = yes` from both partners and
  http(s) sources; signed reviewer columns; new `episodes/09_merge_reviews.py`
  merges two independent review files (ChatGPT's packet in
  `episodes/review_packet/`). Approval gate: all 19 rows exactly once, real
  non-future dates, two different sets of initials. The sampler refuses
  before writing; a reviewed supplement must exclude the primary's
  site-days (`--exclude-registry`). Scorer: FRAME RESULT first, with
  ChatGPT's conservative frame bound, degenerate-cell count and the arm_b
  repeat-straddle share; Q1 relabeled a generalization diagnostic; the
  finite frame PROPOSED as the primary interpretation. Generator and freeze:
  `--temperature omit`, `--effort`, `--thinking` (including
  `between_tools`), API version recorded, pinned-model check that accepts
  dateless IDs from the 4.6 generation on; fake provider checks the request
  body and sends a thinking block the generator must ignore; postflight
  refuses 1% or more `max_tokens` stops. 200 km figure set via
  `18_radius_validation.py --rows`. Datasheet and coordinator email drafts.
  Corrected Claude's v12 detector wording and "assumption-free" Hoeffding
  label. Self-test 31/31, end-to-end 75/75 with 25 refusals, 27 unit tests.
- **v12 (Nov 29, 2026), after the ChatGPT v11 audit.** The confirmatory
  path runs end to end on synthetic data (`pilot/tests/e2e/`), with negative
  cases for every gate. Fixed ChatGPT's four P0 defects: confirmatory mode
  activates the family unit and adjudication filter; the sampler output
  enters `07_context.py` through a bridge; one `design_config.json` drives
  every stage; the approval gate needs dated, matching rows from both
  partners. Strict review validation (Claude's v11 "include" bug), strict
  JSON-number parsing, weighted and labeled false-alarm bounds, an
  unavailable category, hash chain from registry to key, fail-closed
  scoring, refusals before any file write. Stress test rebuilt on the real
  sampled structure with a calibrated control and risk-dependent effects.
  New: Hoeffding and finite-frame intervals, radius validation, footprint
  sensitivity, a localized-extremes supplement path, a proposed
  class-balanced logistic detection benchmark, figures redrawn. Corrected
  Claude's v11 claims about the rubric label, Hoeffding and Bahadur-Savage.
  Self-test 31/31 (it caught a v12 scorer crash, fixed); end-to-end 58/58
  with 17 refusals; 25 unit tests. Logs in `pilot/test_logs/`.
- **v11 (Nov 29, 2026), after the ChatGPT v10 audit.** Q1 states its
  assumption and prints a tipping point; Q2 becomes a descriptive sensitivity;
  `16_rare_effect_stress.py` tests rare-family mixtures with real family sizes
  and noise. Ceiling recovery is a key secondary. Design weights,
  family-clustered episode intervals and false-alarm bounds are in the
  scorer. The plan fixes generation settings and the approval hash, and the
  freeze step, generator and scorer enforce them in confirmatory mode.
  Proposed registry builder, exclusion ledger and stratified sampler (from
  ChatGPT's scaffold) with tests. Sizing runs show only 17 families eligible
  under the 150 km rule (22 at 200 km): a team decision. Added a regenerable
  hidden-extreme figure and screen figure, a research register with
  verification status, a weakness register, a semifinal practice plan and a
  data dictionary draft. Self-test 31/31.
- **v10 (Nov 28, 2026), after the ChatGPT v9 audit.** EPA source data
  rebuilt without the original T640/T640X streams (method 236/238), one vote
  per instrument, QC count files; every dependent file rerun (pilot 39 of 50
  targets new, comparator, episodes 56 eligible / 27 families, plan). Q1 now
  needs the exact sign-flip test as well as the t interval. Q2 now uses a 98%
  studentized bootstrap: the corrected simulation (calibrated so the true gap
  sits at the bound) showed the v9 90% t rule falsely claiming equivalence in
  up to 18% of runs. Recovery matrix, self-hash and approval gate in the
  scorer; `PROTOCOL_APPROVAL.md`; instrument table with smoke-supported
  subsets; the v9 claim that 9 points is stricter than instrument
  disagreement withdrawn. Self-test 26/26.
- **v9 (Nov 26, 2026), after the ChatGPT v8 audit.** Instrument table
  corrected (raw and corrected T640X streams are one instrument: 12.6%, not
  8.9%); unit t interval chosen by a coverage simulation; scorer bound to the
  frozen plan (unit, method, guard, eligibility), full-precision verdicts,
  blank-unit and prompt/input hash refusals, discordance and zero-spread
  guard, leave-one-unit-out flag; IDW ceiling diagnostic; primary population
  proposal revised to West, adjudicated wildfire smoke, any month; repo-root
  files added.
- **v8 (Nov 26).** Primary population enforced; Q2 at 5 and 9 points;
  inference guard; comparator sensitivity script; raw EPA hashes.
- **v7 (Nov 25).** Bootstrap multiplicity fix; reworked comparator;
  analysis plan frozen.
- v3-v6: earlier pilot builds (superseded).


## v16.1 (December 2, 2026)

- Tightened reference truth language: the median across retained POC-level site-day summaries is a study-defined research reference, not EPA's designated-primary or official combined site record. Results use "35.5-threshold-high" rather than claiming official site AQI categories.
- Added optional date-ranged AQS Primary Monitor Period sensitivity input. It requires exactly one active designated-primary period for every site-date, uses the primary POC when available, and averages retained collocated POC-day values only when the primary value is missing. It refuses to infer primary status from POC order or a single observed POC.
- Added tests for designated primary selection, collocated fallback, missing periods and overlapping periods.
- Corrected documentation and approval language for the four impact lenses, execution order, data-delivery question, and remaining team-only gates.
- No new AI arms, no new ML comparator, no change to the primary estimator or active 150 km design. No confirmatory AI output or protocol approval.

- Validation: 70 unit tests passed and self-test 31/31. The v16.1-core synthetic end-to-end passed 93/93 (1,875 fake-provider rows) before the final FRM/FEM/ARM method-type suitability gate; the latest rerun after that gate passed through all 1,875 generation checks but timed out before scoring/terminal assertions. The new helper/CLI path is covered by the 69 unit tests. Patch application checked on a clean clone of the exact PR #4 tree. No real API calls or confirmatory AI results.
