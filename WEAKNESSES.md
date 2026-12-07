# Weakness register (red team, v14, Nov 30, 2026)

Every reason this entry could fail to place first, as a demanding national
judge or a statistician would find it. Owner: A = Abhinav, P = Pratyush,
Both, or C = Claude/ChatGPT drafts for the team to check. Close an item only
with evidence. Add to this list; do not delete from it.

## Critical (blocks a credible result)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 1 | Only 17 West families have any target-eligible high day under the pilot's neighbor rule (3-5 neighbors, 10-150 km), below the 20-family guard. v12 stress test: at 150 km the guard blocks every Q1 and Q2 verdict | `episodes/sizing_150km/`, `pilot/rare_effect_stress.csv` | Decide before Dec 15. v12 evidence for 200 km (`pilot/radius_validation.csv`, 2018-2020): on targets eligible at both radii IDW misses 16.9% vs 17.0% of smoke-supported USG+ days; 200 km adds 228 such days whose nearest neighbor sits a median 91 km away. Call it a sparse-network stress design and keep the 150 km common-target sensitivity (coded). Change `pilot/design_config.json`, then rebuild comparator, inputs, prompts and registry | Both |
| 2 | No real AI output exists | No generations file | Run the 2020 engineering pilot once a model and budget are chosen | Both |
| 3 | No episode adjudication (0 of 56) | `episodes/review_sheet.csv` | Two independent reviews, then reconcile, blind to AI output | Both |
| 4 | Push to GitHub blocked since v9, so Pratyush cannot see v9-v11 | 403 on push | Install the Claude GitHub App, or push the bundle by hand | A |
| 5 | Rules not confirmed: real EPA reference data beside the AI-generated dataset; what counts as the 500 rows; Eastern submission deadline | Coordinator email unsent | Send it now; read the 2027 Eastern Call to Conference | Both |
| 6 | No portfolio, poster or AI Reflection draft; two figures exist | `figures/` | Start the portfolio skeleton and data dictionary now, in parallel with the experiment | Both |
| 7 | Semifinal (80 of 230 points) not practiced | None | Weekly two-hour blind drills from December (`semifinal/PRACTICE_PLAN.md`) | Both |

## High (a judge or reviewer would catch it)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 8 | Hidden extremes are disproportionately excluded by regional screening: 76% of target-eligible high days in dropped 1-2 site groups are hidden extremes, against 10% in kept episodes | `figures/fig1b_screen_removes.png` | v12 built the supplement path (`episodes/08_supplement_candidates.py`, population label through every stage, scorer descriptive-only): 83 strong-plume small groups in 59 families; after footprint and neighbor rules 34 families with a high day at 150 km, 47 at 200 km; about 4,600-6,200 more requests. Decide: adjudicate it (single-site review is harder) or state the scope plainly | Both |
| 9 | The Q1 t rule assumes rare extreme families do not dominate. v12 stress test (real sampled weights and IDW outcomes, 22 families): false claims 3-14% for skewed mean-zero mixtures, 31% when a large AI benefit sits only in the families IDW never catches (all of those false claims say AI misses MORE); false claims that AI misses FEWER days at most 5.8%. (v11 cited Bahadur and Savage too broadly: our differences are bounded, so distribution-free intervals exist; the scorer prints Hoeffding's, about ±58 points, which still assumes independent families). v13 PROPOSED: Q1 becomes a generalization diagnostic and the finite frame the primary interpretation | `pilot/rare_effect_stress.csv` | Report the per-family dot plot, leave-one-out range, tipping point, Hoeffding and finite-frame intervals with every claim; say which direction a false claim would take | Both must be able to explain it |
| 10 | Q2 (equivalence) cannot carry a claim: v12 false equivalence 0.2-5.3% across structures at the bound, about 3% power at 5 points with no difference | Same | Q2 is a descriptive sensitivity only (v11) | Done |
| 11 | One family (F01) holds 46% of high site-days; family weighting changes the question | Episode files | Explain in one sentence why each smoke event counts once; show F01 separately | Both |
| 12 | HMS plume overhead is not proof of surface smoke (Liu et al. 2024) | Literature | Adjudicate with ground evidence: monitor trajectories, agency smoke advisories, fire perimeters | P |
| 13 | EPA values are public; a model may recall them. The masked arms help but cannot prove or rule out memorization | Design | Call it the "historical-identifier effect", never "memorization" | Both |
| 14 | Comparators are not the strongest conventional methods (no kriging, random forest, HRRR-Smoke) | Design | Name them as stronger alternatives; limit claims to the methods tested | Both |
| 15 | "Truth" is itself uncertain near 35.5: two federal monitors at one site disagree on 8-22% of smoky USG+ days | `pilot/collocated_disagreement.csv` | Report it as context; it blurs both methods' scores near the line | Both |
| 16 | The confirmatory model is not chosen; one model makes this a case study of that model | Plan `generation.status` | v13 recommendation: `claude-haiku-5-5` (a pinned snapshot; retirement not before Oct 7, 2027; about $2.50 for the whole primary run even if every answer used 400 tokens). Smoke-test it, then state "one model" in the title or limits | Both |
| 17 | The low-day footprint rule (150 km of a same-day episode high, Medium/Heavy plume) is new and untested by anyone else | `episodes/06_build_registry.py` | Approve or change it in `PROTOCOL_APPROVAL.md`; spot-check 20 low days by hand | P |
| 18 | Ceiling stratum is thin: 141-177 high days in 13-14 families | Sizing files | Key secondary stays descriptive with denominators | Done |
| 19 | The full 26-plus-check self-test has been run only by an AI session | Logs | One partner runs it on a clean machine from `requirements.txt` | P |
| 20 | Students must explain every method in their own words (families, sign-flip, tipping point, IDW ceiling) | Judging interview risk | Each partner writes a one-paragraph explanation per method, without AI | Both |
| 21 | Rubric numbers: v12 settled. The current guide covers the 2027 and 2028 conferences (pp. 151-153: 80/70/80 = 230); 70/90/80 = 240 was the 2025 & 2026 guide. Claude's v11 doubt about the "2027-28" label was wrong | `research/RESEARCH_REGISTER.md` | Abhinav opens the PDF and confirms the page numbers before quoting | A |

## Moderate

| # | Weakness | Fix |
|---|---|---|
| 22 | Missing AI answers count as misses on high days | Report available-only and the false-alarm bounds (v11) |
| 23 | The pilot contains one West ceiling high, so it cannot test the key secondary | Say so; it tests plumbing only |
| 24 | Temperature 1.0 is a choice, not a default; it changes repeat spread | v13: on Claude 4.7+ models (Haiku 5.5 included) 1.0 is the only accepted value, so the parameter is omitted; record that, and report the repeat straddle share the scorer now prints |
| 25 | Binary USG+ calls discard information | Keep MAE, compression slope and the measured-vs-estimated figure |
| 26 | About 10,000-11,000 requests at a cap of 15 per cell | Price it per model before approval; trim caps if needed |
| 27 | Complexity creep: eleven versions, no results | Freeze by Dec 15 or narrow scope; no new arms or comparators |
| 28 | Raw EPA archives are not in the repository | Hashes and download scripts exist; keep them current |
| 29 | Poster must read in seconds; five arms, families and strata are a lot | One hero finding, the hidden-extreme figure, everything else supporting |
| 30 | Economic and health context could read as the project's own findings | Label it external context, as the poster rubric's impact criterion needs |

## Added in v12 (ChatGPT v11 audit, each verified; plus Claude's own findings)

| # | Weakness | Status and evidence |
|---|---|---|
| 31 | Confirmatory mode did not activate the family unit or the adjudication filter | Closed v12: freeze, generator and scorer enforce it; `pilot/tests/e2e/e2e_confirmatory.py` |
| 32 | The sampler's output could not enter the context step | Closed v12: confirmatory bridge in `07_context.py`; end-to-end test, tampered-sample refusal |
| 33 | The radius changed in one script only | Closed v12: `pilot/design_config.json` read by every stage and hashed |
| 34 | The approval gate read only the status line | Closed v12: dated rows from both partners, bound to the frozen hashes and settings |
| 35 | Review decisions were not validated; Claude's v11 code would have dropped every correctly reviewed episode ("include" vs "keep") | Closed v12: strict review validation; end-to-end negative test |
| 36 | Sample, inputs and key were not bound by hash | Closed v12: sample manifest hashes; the freeze checks the chain |
| 37 | Weighted recovery beside raw false-alarm bounds; unavailable lows counted as "both quiet" | Closed v12 |
| 38 | Three high-day families have no low days; two have one high day (200 km) | Open: reported (unit counts, common-family rates); a judge may still ask why a one-day family counts as much as F01 |
| 39 | The tipping point covers the t interval only; sign-flip wording said "exact" for Monte Carlo runs | Closed v12: labeled |
| 40 | The parser accepted "35" and true | Closed v12: JSON numbers only (generator, scorer, validator) |
| 41 | The chosen model's support for temperature 1.0 and 200 tokens is untested | Partly closed v13: the generator can omit temperature and send effort and thinking settings; the fake provider checks the request body and adds a thinking block the generator must ignore; postflight refuses 1% or more `max_tokens` stops. Still open: one real request per arm |
| 42 | A conventional classifier recovers 21 of 119 historical hidden extremes, so "IDW misses 120 of 120" does not speak for every conventional method | Open, team decision: `pilot/17_detection_benchmark.py` proposes it as a secondary, flags-only benchmark. Disclose its post hoc origin, its training-population sensitivity (trained on West smoke rows it beats the regression, 9.67% vs 10.21% balanced error; trained on all rows it loses, 10.32% vs 10.14%; v12 text claiming the edge vanishes on matched rows was wrong) and its 15% hidden-day precision |
| 43 | Q1 is a family-level (generalizing) claim; the finite frame is a different, narrower question | Partly closed: the scorer prints a finite-frame design interval beside the t interval. Explain the difference in one sentence |
| 44 | A refused confirmatory freeze used to overwrite `analysis_plan.json` before refusing (Claude, v12) | Closed v12: every refusal comes first; end-to-end check |
| 45 | The scorer accepted a confirmatory manifest with hashes missing (Claude, v12) | Closed v12: fails closed on 15 required hashes |
| 46 | AI answers far above any plausible reading had no stated policy | Closed v12: kept as given, counted above 1,000 ug/m3 |
| 47 | Twelve versions and still no AI output; v12 added a benchmark, a supplement path, two intervals and a radius study | Open: these exist to make one decision meeting possible. Freeze by Dec 15; no new arms, comparators or populations after that |
| 48 | The supplement doubles the review burden: single-site extremes can come from dust, construction, residential burning, an industrial upset or a monitor fault | Open: review rules in `episodes/08_supplement_candidates.py`; P leads |

## Added in v13 (ChatGPT v12 audit, each verified; plus Claude's own findings)

| # | Weakness | Status and evidence |
|---|---|---|
| 49 | The review gate kept an episode with `ground_consistent = no` and a non-link source | Closed v13: keep or merge needs `yes` and http(s) links; `09_merge_reviews.py` merges two independent files; e2e negatives. A link check cannot prove a source is true |
| 50 | The approval gate accepted a partial table, 2026-02-31 and no initials | Closed v13: 19 required rows, each once; real, non-future dates; two different sets of initials. Still a workflow check, not authentication |
| 51 | The sampler wrote files before refusing a mixed-population registry | Closed v13: refuses first; e2e checks no folder appears |
| 52 | A site-day could sit in both the primary and the supplement | Closed v13: `--exclude-registry`; the current overlap is zero (automated) |
| 53 | The finite-frame Taylor interval collapses to zero width when a sampled cell shows no spread | Closed v13: degenerate cells counted; conservative frame bound printed (±9.3 points at 200 km, cap 15; ±10.4 at 150 km), conditional on these families and the recorded answers (v15 wording: fixed potential AI answers under the frozen settings) |
| 54 | "Assumption-free" was the wrong word for the family Hoeffding interval | Closed v13: "distribution-free, assumes independent families" |
| 55 | Q1's 5% error rate does not hold under plausible skew (up to 31% false claims) | Open, team decision: v13 PROPOSES the finite frame as the primary interpretation and Q1 as a diagnostic (`PROTOCOL_APPROVAL.md`) |
| 56 | The generator would send `temperature` to models that refuse it, and 200 output tokens can be eaten by thinking | Closed in code v13 (`--temperature omit`, `--effort`, `--thinking`, API version recorded); open until the real smoke test |
| 57 | Haiku 4.5's "not sooner than" retirement date (Oct 15, 2026) has passed; it can be deprecated with 60 days' notice | Open: prefer Haiku 5.5, or finish the run well inside any notice period |
| 58 | Three of ChatGPT's seven review leads and four review rows are Southeast, outside the West primary | Documented in `episodes/review_packet/README.md`: a scope exclusion, not a smoke finding |
| 59 | The 200 km rebuild was not finished in Claude's sandbox: targets added at 200 km may need NOAA weather files it cannot download, and a run with missing weather would not match a networked rebuild | Open: figures, frame bound and radius check at 200 km are ready; after the decision, rebuild comparator, inputs and prompts on a networked machine in a new folder, then check hashes with `00_download_sources.py` |
| 60 | No real person has run the e2e test or the self-test | Open: one partner runs both from `requirements.txt` and commits the logs |

## Added in v14 (ChatGPT v13 audit and Claude's topic search; full table in `research/TOPIC_AUDIT_v14.md`)

| # | Weakness | Status and evidence |
|---|---|---|
| 61 | The paired frame bound (±9.3 points) is wide | Closed in code v14, PROPOSED: known-frame estimator halves it (±4.65 at cap 15); a census of highs removes high-day sampling error. Team approves the estimator and the cap |
| 62 | v13 printed a direction verdict for domain-cut cells | Closed v14: no bound, no direction |
| 63 | Generation variability had only a straddle share | Closed v14: frame estimate from each single repeat, reported as a range |
| 64 | The model's training data (to June 2026) cover every study year | Partly closed v14: `19_memorization_probe.py` (Bordt et al. 2024); masked arms. Open until the probe runs; a negative probe is not proof of absence |
| 65 | The AI may anchor on neighbor readings and share IDW's ceiling | Closed as a measurement v14: exceeds-max-neighbor rate by stratum |
| 66 | Precision from the outcome-enriched sample would be inflated | Closed v14: design-weighted POD, FAR, CSI and Peirce score |
| 67 | Identifier effect described as training-data knowledge | Closed v14: reworded in `08_prompts.py` |
| 68 | Dictionary examples typed by hand | Closed v14: generated from the data |
| 69 | Novelty could be overstated | Open, writing: "in our searches", three closest neighbors named |
| 70 | Census of highs (31,050 requests) not yet tested for throughput | Open: the 750-request pilot measures it |

## Added in v15 (ChatGPT v14 audit and Claude's checks; table in `research/TOPIC_AUDIT_v15.md`)

| # | Weakness | Status and evidence |
|---|---|---|
| 71 | The scorer switched to the paired estimator by itself when the approved one failed | Closed v15: it stops; `--accept-estimator-deviation` reports a labeled PROTOCOL DEVIATION; unit and e2e tests |
| 72 | Exported half-width belonged to a different estimator than the exported bound | Closed v15: exports name their estimator; e2e consistency check |
| 73 | Plan text still said ±9.3 points and "recorded AI answers" | Closed v15: plan, library docstring and README corrected; plan refrozen |
| 74 | Probe: no positive control, no null, no integrity checks; one row could appear twice | Closed in code v15; open until the probe runs with the frozen settings |
| 75 | A truth value can be a T640 artifact in smoke | v15 target-only name-based counts are preliminary and superseded; v16.1 requires method-code audit of targets and selected neighbors. 0.5 is a stress scenario, not a correction. Raw archive/registry rerun pending |
| 76 | The proposed poster case rests on a disputed instrument | Closed v15: Spanish Fork 2018 (two instruments agree) annotated instead |
| 77 | Withheld monitors are not unmonitored communities | Stated v15 (preferential sampling); scope written into the portfolio sources table |
| 78 | Development years unbalanced (71.7% from 2020) | Stated v15 |
| 79 | Equal weighting was presented as a reason to generalize | Closed v15 (Claude's v14 wording) |
| 80 | Contamination can be tested, not excluded, on 2021-2025 data | Open, team decision: Study 2 on post-cutoff 2026 smoke (`portfolio/STUDY2_POSTCUTOFF_PLAN.md`); converter ready |
| 81 | Supplement workload (278 reviews) competes with the primary review | Open, team decision: Dec 8 checkpoint (`portfolio/DECISIONS_DEC15.md`) |

## Added in v16 (Gemini audit; classification in `research-audits/gemini_v15/NOTE.md`)

| # | Weakness | Status and evidence |
|---|---|---|
| 82 | A census of highs makes the frame bound zero-width; a direction could rest on one realization of a stochastic model | Closed in code v16, PROPOSED: direction needs all three single repeats to agree; zero width labeled |
| 83 | A method that over-predicts wins on misses alone | Closed v16, PROPOSED: false-alarm price printed with every miss result; SEDI in the scorecard |
| 84 | Threshold rule not tied to EPA's truncation convention | Closed v16: equivalence documented, ambiguous IDW refused, golden test |
| 85 | Inter-rater agreement not reported | Closed v16: Cohen's kappa in the merge output (team still has to review) |
| 86 | Regression comparator had less directional information than arm B | Partially closed in v16.1 Dec 2: it now receives the same eight-point wind-direction category using circular sine/cosine features; it still lacks individual neighbor bearings and values, so the contrast remains exploratory and the model must be rebuilt before freeze |
| 87 | Semifinal plan assumed no AI and unreliable internet | Closed v16: AI allowed; no internet or electricity provided; hotspot allowed; drills on battery |
| 88 | Theme compliance not written down | Closed v16: `portfolio/THEME_COMPLIANCE.md` (exact theme text, file, model, prompts) |

## Added in v16.1 (red-team fixes; execution gates remain open)

| # | Weakness | Status and evidence |
|---|---|---|
| 89 | The prompt described a single EPA monitor reading while the scored truth is a median of POC-level 24-hour values | Closed in prompt code: `08_prompts.py` now states the site-day aggregation; confirm prompt hashes are regenerated before any real API call |
| 90 | `Method Name` substring classification could misclassify non-T640 optical methods and FDMS | Closed in code: dated EPA 88101 method-code map; unknown codes fail closed. **Run pending** on all 2018-2025 raw archives across the 15-state source population; map completeness is not yet established historically |
| 91 | The target-only instrument audit did not establish the method classes of IDW neighbors | Closed in code: private registry records neighbor IDs/distances; v16.1 reselects non-T640 neighbors. **Run pending** on rebuilt private registry and raw AQS archives; a full AI sensitivity requires regenerated inputs/prompts/outputs |
| 92 | The v16 reviewer kappa could include four Southeast scope exclusions and collapsed different merge targets | Closed in code: kappa only on substantive West rows; scope agreement separate; exact merge-target agreement and confusion matrices added. **Human reviews pending** |
| 93 | A kept event could pass with one combined source link rather than two independently reviewed sources from each partner | Closed in code: each reviewer must supply two distinct valid source URLs for every West keep/merge; registry builder rechecks. **Human reviews and source reading pending** |
| 94 | `arm_b - ctx_reg` was described as similar-information/fair despite regression missing wind direction and neighbor bearings | Closed in interpretation: exploratory unequal-information contrast; `arm_n_masked - idw` remains the shared-input comparison |
| 95 | False-alarm rates used different weights from the primary miss estimand without sufficient distinction | Closed in reporting: family-weighted answered-case price + family-weighted missing-answer scenarios; design-weighted scorecard separately |
| 96 | SEDI was conditional on answered low days without displaying low-day coverage and missingness sensitivity | Closed in reporting: coverage, POFD and SEDI with missing-low-answers-quiet/alarm scenarios; descriptive only, not another test |
| 97 | A zero-width high-day sampling bound was described as leaving generation variability as the only uncertainty | Closed in wording: bound covers design-based high-day sampling only; measurement, adjudication, generation, selection and external-generalization uncertainties remain |
| 98 | Three-repeat sign agreement could be mistaken for a significance test or practical superiority | Closed in wording: repeat-consistent direction is explicitly descriptive; no winner declaration or significance claim |
| 99 | Identifier-masked prompts were described as anonymous despite possible contextual re-identification | Closed in wording: all documentation says identifier-masked, not anonymous or guaranteed unidentifiable |
| 100 | The required structured CSV dataset's delivery path is not clear from the PDF-only portal instructions | Open, coordinator clarification: ask how `generations.csv` and exact prompts should be submitted; draft updated, not sent |
| 101 | The future-work map overstated full-text access and used the earlier Bordt workshop version | Closed in documentation: access levels governed by `RESEARCH_REGISTER.md`; COLM 2024 version cited; exact numerical claims from abstract-only sources flagged for verification |
| 102 | Active radius and 200 km sizing artifacts could be mistaken for one frozen design | Open, both partners: `design_config.json` remains 150 km; 200 km is only recommended. No confirmatory rebuild until joint decision |
| 103 | The supplied Git bundle had external prerequisites and could not restore from a clean clone | Closed v17: the local clone was shallow; after `git fetch --unshallow` the v17 bundle (branches and tags) clones from scratch with full history |

| 104 | Study-defined POC median was described too loosely as a USG+ AQI day; the official site-level record uses date-ranged primary-monitor designation and collocated fallback | Corrected in v16.1 docs and scorer terminology: use "35.5-threshold-high site-day" and explicitly say it is not an official EPA AQI-category assignment. Optional Appendix N-inspired sensitivity is implemented but blocked until authoritative date-ranged AQS Primary Monitor Periods are obtained for every site-date. Do not use lowest POC, POC 1, current-only flags, or observed single-POC counts as proxies. | `CURRENT_PROTOCOL.md`, `episodes/PRIMARY_MONITOR_PERIODS.md`, `episodes/primary_monitor_lib.py`; EPA AQS POC and Primary Monitor Period documentation | Team: obtain and verify primary-period export; rerun sensitivity before protocol freeze |
| 105 | Raw sources were absent from the v16.1 bundle, so the comparator could not be rebuilt | Closed v17: all 1,828 manifest files restored and hash-verified; comparator rebuilt; `portfolio/SOURCE_RESTORATION_REPORT.md` |
| 106 | Primary-monitor sensitivity had no real period data | Partly closed v17: AirData's current "NAAQS Primary Monitor" flag as a labelled approximation; date-ranged AQS periods still needed for an authoritative version (team/advisor request to the state agency) |
| 107 | The regulatory reference itself is disputed (AAPCA, Georgia EPD and a coalition RFC say aligned T640 data stay biased high; EPA assessment under way, Sept 2026) | Open, presentation: lead with the non-T640 and primary-monitor sensitivity; never call EPA values error-free |
| 108 | Same-state rival with a verified national podium (Reagan HS, 3rd in 2026) | Open, both: finish results and poster before the state conference |
| 109 | No results by distance from the nearest monitor | Closed v17: strata by nearest-neighbor distance and HMS density in the scorer (descriptive) |
| 110 | The theme dataset counted repeats as rows | Closed v17: `ai_generated_dataset.csv` counts distinct target site-days |
| 111 | Most 2025–26 national placements are unverified | Closed v18: the official pages are public; all 30 placements 2024–2026 retrieved |
| 112 | Theme-dataset exporter used a different repeat rule from the scorer (one valid answer gave a value) | Closed v18: shared `aggregate_lib.py`; e2e proves cell-for-cell equality |
| 113 | Exporter accepted partial grids, mixed models and unverified site-dates | Closed v18: strict integrity checks plus validator postflight |
| 114 | Broad instrument sensitivity was presented as robustness of the conclusions | Closed v18 (wording); open (science) until the target-plus-neighbor audit on hidden extremes and families |
| 115 | Restoration could not run from an empty folder; 2021–2025 archives not re-verified | Closed v18: clean-room run; evaluation manifest |
| 116 | Contingency metrics other than POFD/SEDI lacked missing-answer scenarios | Closed v18 |
| 117 | Two NC teams finished 3rd and 4th nationally in 2026 | Open, both: State Conference April 15–17, 2027 is a national-level round |
| 118 | No winning national portfolio has been read in full | Open, both: WA archive, 2023 folders, advisor request to NCTSA |
| 119 | Semifinal readiness undocumented | Open, both: 30-drill log; threshold five blind drills ≥76/80 |
| 120 | Exporter took repeats from the run manifest, not the frozen plan | Closed v18.1: shared frozen-plan check |
| 121 | Exported metadata not checked against the trusted input table | Closed v18.1 |
| 122 | Engineering-pilot runs could be exported as the competition dataset | Closed v18.1: approved confirmatory plan required; other modes stamped NOT_FOR_SUBMISSION |
| 123 | Fake-provider rows looked like live rows (is_mock False) | Closed v18.1: transport provenance; export refuses non-live rows |
| 124 | FAR and Peirce lacked missing-low scenarios | Closed v18.1 |
| 125 | No policy for EPA/NOAA republishing a pinned archive | Closed v18.1: live drift check, pinned files never replaced |
| 126 | Human reviews 0 of 56, approvals 0 of 20, drills 0 of 30, no portfolio or poster | Open, both: the largest current risk |
| 127 | Washington 2026 state winner conflict (Bothell vs Tesla STEM) | Open: obtain WTSA awards PDF |
