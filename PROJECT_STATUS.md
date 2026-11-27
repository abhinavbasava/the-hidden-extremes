# The Hidden Extremes | PROJECT_STATUS

**Snapshot:** November 26, 2026 (Eastern Time)  
**Team:** Abhinav Basava and Pratyush  
**Chapter:** Panther Creek High School, NC TSA  
**Event:** 2026–27 High School Data Science and Analytics  
**Goal:** Develop a first-place-caliber national entry; qualify at states. No placement or score is guaranteed.  
**Current phase:** Engineering pilot and pre-confirmatory protocol validation.  
**Working code:** v9 (`smoke_project_v9.zip`, tag `v9`; engineering pilot only; confirmatory protocol not approved). v8 and earlier are superseded for execution. Claude's GitHub access to `abhinavbasava/the-hidden-extremes` was still blocked on Nov 26; v9 is committed and tagged locally, ready to push.

> Read this file first when starting a new AI session. The latest approved protocol and verified repository files supersede old chat suggestions. Distinguish confirmed facts, proposed decisions and completed findings. Update this file after each meaningful change, using a dated entry and a pull request. Do not assume that either partner's AI can access the other's private chats.

## 1. Project definition

**Title:** The Hidden Extremes: Evaluating the Reliability of AI-Generated Environmental Data During Wildfire-Smoke Events.

**Question:** Can a general-purpose generative AI reconstruct withheld daily regulatory PM2.5 observations during wildfire-smoke events without losing important pollution extremes, and how does it compare with transparent conventional estimation methods?

**Contribution:** A controlled zero-shot reconstruction experiment, paired evaluation against EPA measurements, information-matched comparisons, and an extreme-event reliability assessment. AirGPT and related specialized LLM air-quality methods already exist. Do not claim a world first or that AI underestimates pollution before observing results. The outcome is total measured PM2.5 during smoke-supported periods, not isolated wildfire-derived PM2.5 or individual exposure.

**Theme:** One AI-generated climate/environmental sustainability dataset, at least 500 rows, with tool, model and prompts documented. Written coordinator confirmation that real reference data may be used alongside it is still pending. Keep generated outputs and measured reference data clearly distinguished. Aim for at least 500 distinct target records if feasible, not merely repeated outputs to meet the minimum; confirm the interpretation with TSA.

**Threshold:** USG+ = daily PM2.5 at least 35.5 µg/m³ (Unhealthy for Sensitive Groups or worse). Not the formal AQI Hazardous category. Use appropriate EPA concentration truncation for classification and document the rule.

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

- Primary practical comparison: Arm B minus IDW miss-rate difference on smoke-supported USG+ site-days in independently adjudicated Western episodes; proposed equal family weighting (not yet approved or implemented in the confirmatory pipeline). Proposed directional hypothesis: AI misses more; report a two-sided 95% interval regardless of direction.
- Key secondary comparisons: masked N vs IDW; B vs contextual regression; environment and identifier effects plus interaction `(B − N) − (B_masked − N_masked)`. Identifier effects do not prove memorization. Predefine multiplicity treatment and distinguish exploratory analysis.
- Secondary reliability dimensions: valid-output coverage, numerical error, extreme-value fidelity/compression, miss/false-alarm rates, run-to-run variability; predefined failure diagnostics by severity, monitor distance, neighbor disagreement and region.
- Use 2020 exclusively for engineering development; 2021–2025 confirmatory period. Pre-2021 conventional training only; freeze sampling, comparator, model, prompts, thresholds and evaluation key before confirmatory generation. Repeats characterize model variability, not independent samples. Target three repeats, median aggregation, minimum two valid responses; finalize missing-output estimands and sensitivity checks.
- Hold out every instrument at the target site; use eligible neighbors 10–150 km away with exact site IDs. No tools/browsing or target observations in generation prompts. Public training-data exposure cannot be excluded completely.
- Proposed region split (two proposals for the team to decide): ChatGPT (v8 audit) proposed West May–October primary with July–October as sensitivity. Claude (v9) proposes West adjudicated wildfire-smoke episodes in any month as primary, with May–October and July–October as pre-specified sensitivities, because November (238, the 2018 Camp Fire) outnumbers July (78) among 2018–2020 West smoke-supported USG+ site-days and the only confirmatory candidate outside May–October (E029, Jan 7–10, 2025, California) matches the dates of the Los Angeles fires. The v9 engineering plan uses any month (the pilot's West targets all fall in August–October, so pilot results are unaffected). Southeast robustness analysis and a predefined NC June/July 2023 case corroborated by NC DEQ remain. Do not select the local case based on AI performance.
- v9 correction (Claude's error in v7–v8): the instrument rate behind the 9-point bound counted raw and corrected streams of one Teledyne T640X as two monitors. Between separate FRM/FEM monitors, West July–October disagreement is 12.6% (not 8.9%); all-region 17.6%, Southeast 37.1% on only 35 pairs. The bounds stay fixed at 5 and 9 points and were not widened.
- V8 reports equivalence at 5 and 9 percentage points as sensitivity tolerances. Neither is a public-health standard or proof of measurement noise. Do not automatically increase a tolerance when expanding season. Primary difference: report two-sided 95% interval; equivalence: 90% interval within each predeclared bound, if inference is supportable. Nonsignificance is not equivalence. Report risk ratio only when IDW denominator is nonzero and disclose undefined bootstrap ratios.
- Family weighting and resampling are distinct choices: equal family weight means average site-day miss difference within each family, then average across families. Equal episode weighting with family-level resampling is a different estimand. Lock the former as recommendation, compare episode-weighted and pooled estimates as sensitivity; preserve both IDs. Treat 20 clusters as an operational caution threshold, not a proven guarantee. Use family-level paired effects and a t interval plus studentized/bootstrap sensitivity; report influence and sparse/degenerate cases without a definitive verdict.

## 3. Current evidence and readiness

| Item | State | Evidence / caveat |
| --- | --- | --- |
| Topic and direction | Selected | Raleigh heat retained only as fallback; flooding dropped |
| Historical screen | Reproduced from supplied intermediates | 593,849 site-days, 431 sites, 15 states; 59 eligible candidate groups |
| Episode independence | BLOCKED | 29 automated families under 800 km/3-day rule; sensitivity 22–58. West July–October 46 candidates/17 families; June–October 49/20; May–October 52/23. All 59 review decisions blank. Only 15 May–October families have at least 10 candidate high site-days; post-QC count unknown. |
| Pilot | Prepared, NOT run on real AI | 50 site-days from 2020, 250 prompts, 750 planned requests (5 conditions × 3 repeats) |
| Software integrity | Partially verified | v8 independently checked by ChatGPT. v9: Claude reports 24/24 full self-test; `comparator_lib.py` no longer imports the geospatial stack, so 14 runs without timezonefinder; `requirements.txt` pins tested versions. Full suite not yet independently rerun. |
| Conventional IDW | Pilot evidence | 21/25 USG+ detected; 18/20 smoke-supported highs detected; 0/25 false alarms; MAE 9.04 µg/m³; selected sample only |
| Contextual comparator | Prototype | 16,580 development observations; four variants independently refitted. Selected unweighted smearing by balanced classification error; final pilot fit 2018–2019. 2020 development includes other observations on pilot dates. |
| Uncertainty code | v9 implemented | Unit, interval method, guard and eligibility column read only from the frozen plan; full-precision verdicts; blank unit IDs refused; guard adds 5-discordant-unit minimum and zero-spread check; leave-one-unit-out FRAGILE flag; undefined ratio draws counted. Unit t interval chosen by `15_inference_simulation.py` (worst-case coverage 0.90–0.92 vs 0.84–0.89 for bootstrap variants). Confirmatory key still needs `family_id`, `episode_id` and `adjudicated_wildfire` columns from adjudication. |
| Confirmatory AI dataset/results | NOT STARTED | No real AI performance claim is supported |
| Portfolio/poster | Planning only | No completed competition-ready artifacts or earned scores |
| Semifinal | Not started | Practice in December; one laptop, 120 minutes, max 250-word synopsis |
| Rule clarification | Pending | Reference data, semifinal prewritten materials, state/regional requirements |

Automated families: 250 km/1 day = 58; 500 km/2 days = 46; 800 km/3 days = 29; 1,200 km/5 days = 22. Human adjudication must determine regional exposure periods, not merely source-fire counts. Both partners independently review `episodes/review_sheet.csv`, using full daily monitor trajectories, plume evidence and agency records; reconcile and document disagreements blinded to AI results.

### Conventional comparator evidence (NOT AI results)

V8 (same as v7) pooled leave-one-year-out model-selection validation (2018–2020): 2,346 smoke-supported USG+ and 8,004 below-threshold smoky observations. IDW missed 392/2,346 (16.71%), false alarms 390/8,004 (4.87%), balanced error 10.79%. Selected unweighted-smearing regression missed 311/2,346 (13.26%), false alarms 522/8,004 (6.52%), balanced error 9.89%. Lowest-MAE regression missed 641/2,346 (27.32%), false alarms 217/8,004 (2.71%), balanced error 15.02%. These figures independently reproduced from the packaged training table; selection-validation, not external testing or AI results. The selected model is intentionally outcome-enriched, not IPW-weighted; report both variants and their tradeoffs. The 2019 smoke-positive denominator is six. The historical pooled rates are site-day weighted, not equal-episode weighted.

Independent sensitivity: no exact target site-date labels overlap, but 2,545 rows on 28 pilot dates remain, including 824 smoke-positive highs. Removing all pilot dates from both fitting and selection validation retains the same selected variant (balanced error 10.90% vs IDW 11.94%). Restricting development to 2018–2019 also retains it (11.91% vs 12.66%). These are sensitivity diagnostics, not new final results. Pilot is engineering/development; confirmatory years remain separate.

### V8 independent evidence (Nov 26, 2026)

Historical comparator sample, all 2,346 smoke-supported USG+ site-days: IDW misses 28/31 (90.3%) with one eligible high site per broad region-date, 24/34 (70.6%) with 2–3, 81/228 (35.5%) with 4–10, 259/2,053 (12.6%) with >10. Region-date-weighted miss rate 43.14%, not 16.71% site-day-weighted. Counts reflect the comparator-eligible sample, not every monitor, and are outcome-defined. Independently, 122/2,346 highs had every eligible neighbor below 35.5; IDW missed all 122, accounting for 31.1% of 392 misses. West May–October subset: 116/2,106, all missed; 250/1,990 missed when a neighbor reached USG+. A positive-weight average cannot exceed its largest input. Predefine input-known maximum-neighbor strata and false alarms on low days as secondary diagnostics; do not claim actual wildfire source isolation or AI results.

Correction (Claude, v9): the 2026 Science Advances heatwave study (https://doi.org/10.1126/sciadv.aea1277) is real, but its abstract defines no May–October season, so it does not by itself justify one; choose the population on scientific grounds, not to pass the guard. 23 automated families may shrink after adjudication and neighbor eligibility. F01 contains 946 of 2,040 candidate high site-days (46.4%); equal weighting avoids pooled domination but changes the estimand. Six May–June candidates add 74 high site-days; four have only 3–7. No family independence is confirmed. Historical IDW figures are model-development results, not independent AI results. Relevant new literature (metadata verified by Claude via Crossref/PubMed): McGuire et al. 2026, JGR Atmospheres, Colorado monitor spacing during smoke (regional-smoke correlation declines beyond about 8 km) https://doi.org/10.1029/2026JD046306; Illson and Barkjohn 2026, AMT 19:7359, sensor outlier detection during smoke, including valley trapping; MacKinnon, Nielsen and Webb 2023, J Econometrics 232:272–299 https://doi.org/10.1016/j.jeconom.2022.04.001 and J Applied Econometrics 38:671–694 https://doi.org/10.1002/jae.2969; Yu et al. 2026, ES&T 60(34):24136–24154 https://doi.org/10.1021/acs.est.6c04403 (its abstract describes a spatiotemporal Bayesian neural field, not modified IDW). Zafeirelli et al. 2026, Atmospheric Environment: X 30:100474 exists; no abstract was available to confirm its content.

(v8 state, fixed in v9:) The v8 code used rounded values for verdicts and only guarded against empty resamples, not constant contrast bootstrap draws. A synthetic rare-family counterexample demonstrates why 23 clusters do not guarantee valid equivalence inference. See `audit_v8.py` and `audit_output.txt`. No real AI output, human episode adjudication, protocol approval, or GitHub upload performed.

## 4. Blocking work and decisions

- [ ] **P0 / both:** Obtain written TSA clarification on one generated dataset plus EPA reference data; confirm regional/state submission dates, semifinal materials and device rules. Do not assume permission.
- [ ] **P0 / technical:** Rerun full v8 self-test in the required dependency environment. Implement adjudicated family mapping and primary sample eligibility in scorer; validate nonmissing family/episode IDs, input and prompt hashes, exact frozen estimand, finite variance/intervals, sparse discordance, no silent weighting overrides. Do not treat 20 clusters as proof of adequate inference.
- [ ] **P0 / both:** Review 10 random prompts per condition individually; approve engineering pilot. Run real 2020 pilot with one exact model ID and three repeats, log request order, validate outputs and score with corrected scorer. Never commit API credentials; cost estimate $1–2 is model-dependent and unverified.
- [ ] **P0 / both:** Independently adjudicate all 59 candidates, prioritizing coverage across families; preserve reviewer decisions and source evidence. Do not invent event independence or split events to reach a desired count.
- [ ] **P1 / technical:** Lock the four-variant selection rule on pre-2021 data; keep outcome-enriched unweighted regression as a classification-focused comparator and disclose its calibration tradeoff. Region-date weighted sensitivity independently reproduced (22.11% vs IDW 23.41% balanced error); it is not family-weighted validation. Align Western family-weighted selection/validation sensitivity with final estimand if feasible. Train the final selected specification using approved 2018–2020 data and freeze it.
- [ ] **P1 / technical:** V8 provides raw EPA archive hashes and separate manifests; verify against actual raw downloads when reproducing. Preserve reproducible end-to-end acquisition manifest. Distinguish missing HMS from confirmed no plume; handle cross-year weather windows, negative measured concentrations, and missing precipitation. Pilot: 18/50 lack precipitation, including 3 without weather; one approximate six-hour aggregation.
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

1. Read this status and v8 `pilot/README.md`; review the open blockers above.
2. Use the existing pipeline, not a new project. Use v8, rerun the full self-test, then run the engineering pilot only when credentials and team approval are available.
3. Do not claim that the pilot, episode adjudication or confirmatory experiment has already succeeded. Report actual test outcomes and blockers.
4. For each substantive revision, verify primary literature, compare the applicable historical winning examples under their own year's guidelines, and audit against the current rubric. Prioritize meaningful scientific and communication improvements, not extra complexity. No guarantee of winning and no invented evidence.

### Change log

- **2026-11-25:** Consolidated current v6 state, separate bootstrap correction, winner-audit findings, deadline plan and outstanding decisions for shared GitHub use. No new API calls, protocol approval, episode adjudication or GitHub upload performed by this document.

- **2026-11-25 (v7 update):** Independently checked v7 preflight, three bootstrap tests, historical regression variant selection and pilot-date overlap. Full 16-check suite reported by Claude, not independently repeated. No real AI requests, new episode adjudication, protocol approval or GitHub upload. Washington example PDFs available; retain evidence limits. Regional submission may precede Jan 31; Western Jan 18–22 is reported by Claude, not evidence of an Eastern deadline. Ask advisor now; prioritize a mid-January portfolio contingency.

- **2026-11-26 (v8 update):** Independently verified preflight, bootstrap regression tests, comparator arithmetic and sensitivity using packaged data (dependency workaround), family counts and new IDW structural ceiling diagnostics. Recommend broader warm season and family-level inference subject to review and both partners' approval. No complete 20-check rerun, raw source rebuild or paid AI generation; no remote push.

- **2026-11-26 (v9 update, Claude):** Reproduced every number in `audit_v8.py` (family counts, region-day bands, IDW ceiling 122/122 and West May–October 116/116, small-family counterexample). Implemented the v8-audit fixes in the scorer and plan; chose the unit t interval by a pre-AI coverage simulation; found and corrected the T640X raw-vs-corrected pairing error in the instrument table (12.6%, bounds unchanged); revised the primary-population proposal to adjudicated wildfire smoke in any month; added repo-root files and ChatGPT's audit under `research-audits/`. No real AI requests, adjudication, protocol approval or remote push.
