# ChatGPT v11 independent audit (Nov 28-29, 2026)

ChatGPT's files, unchanged: `audit_v11.py`, `V12_RELEASE_GATES.md`,
`budget_precision.csv`, `exploratory_classifier.csv`. Its status note is folded
into the root `PROJECT_STATUS.md`; the chat text is not stored (AGENTS.md: no
raw chats). Each claim below was checked in code or data by Claude before v12
acted on it.

| ChatGPT claim | Verdict | v12 action and evidence |
|---|---|---|
| Confirmatory mode never activates `family_id` and `adjudicated_wildfire` | Correct, important (confirmed in `13_freeze_plan.py` and `10_score.py`) | The freeze switches the active fields; the generator and scorer refuse a confirmatory plan without them. End-to-end test |
| `07_context.py` cannot take the sampler's output | Correct, important | Confirmatory bridge: family, episode, eligibility, strata and weights go to the key only; neighbor maximum and IDW must equal the registry's. End-to-end test, with a tampered-sample refusal |
| The radius changes only in the registry builder | Correct, important | `pilot/design_config.json`, read by every stage through `protocol_lib.py`; hashed into the manifests; the generator and scorer refuse a changed config |
| The approval gate reads only the status line | Correct, important | `check_approval()`: every row needs a frozen value and dated entries from both partners; hash and setting rows must match what is frozen |
| A typo in a review decision silently becomes an exclusion | Correct, and worse than stated: v11 kept only rows marked "include", a word the review grammar never uses, so a correct review would have dropped every episode (Claude's v11 bug) | Strict validation of roster, grammar, both reviewers, agreement, reasons, sources, merges and family changes |
| Sampler, inputs and key are not bound together | Correct | Sample manifest records registry, sample, cells and config hashes; the freeze refuses inputs whose targets hash differs from the sample's |
| Missing comparator predictions could break pairing | Correct | Exactly one finite prediction per target, or the confirmatory scorer refuses |
| Recovery is weighted, false-alarm bounds are raw | Correct | Weighted bounds beside labeled raw proportions; paired common-family rates |
| Unavailable low days counted as "both quiet" | Correct | Own category on high and low days |
| Some families have no low days | Correct (F16, F21, F25 at 200 km; F23 and F25 have one high, F21 two) | Unit counts in the recovery matrix; common-family view |
| Tipping point covers only the t interval | Correct, minor | Labeled "illustration, t interval only" |
| Sign-flip p called exact even when Monte Carlo | Correct, minor | Labeled per run |
| Obsolete Q2 "<= 5%" text in the plan | Correct, minor | Removed |
| Parser accepts "35" and true | Correct, moderate | JSON numbers only in generator, scorer and validator; the end-to-end test feeds 70 such answers and all fail to parse |
| Coverage and slope use other weights | Correct, minor | Coverage now unit- and design-weighted; slope design-weighted least squares |
| Dependencies incomplete | Correct, minor | matplotlib, scikit-learn, pytest pinned |
| Model compatibility with the settings is untested | Correct | Not possible without a key: one engineering request per arm before the freeze (pending) |
| Symmetric stress control sits at -0.24 points | Correct: Claude reproduced -0.002409 exactly | Recalibrated to a mean of exactly 0 |
| Stress test uses pre-eligibility sizes | Correct | Real sampled weights and IDW outcomes of the 200 km sizing sample |
| "Unreachable" scenarios hold only under one model | Correct | With the effect concentrated where it has room, ±9 at 10% becomes reachable (false equivalence 1.9-5.3%) |
| Hoeffding ±57 is not a necessary width | Correct | Fixed. Claude found a deeper error of its own: Bahadur and Savage (1956) covers unbounded variables; these differences are bounded, so assumption-free intervals exist (Romano and Wolf 2000). The scorer now prints the Hoeffding interval |
| 9.9% vs 76.3% hidden-extreme share | Correct (Claude's v11 finding, reproduced by ChatGPT) | Figure headline changed as advised; partial-plume group shown separately |
| A separately adjudicated localized-extremes supplement | Sound, pending a team decision | `episodes/08_supplement_candidates.py`, a population label through every stage, scorer gated to descriptive. Sizing: 34 families with a high day at 150 km, 47 at 200 km (automated) |
| 200 km is a sparse-network stress design | Supported | `pilot/18_radius_validation.py` on 2018-2020: on targets eligible at both radii, IDW miss 16.9% vs 17.0%; added targets have a median nearest neighbor of 91 km. 150 km common-target sensitivity coded |
| A class-balanced logistic recovers 21 of 119 hidden highs | Reproduced exactly, but partly: its balanced-error win depends on the training population (trained on all rows it loses to the regression, 0.1032 vs 0.1014), it was chosen after it won, and 117 of its 138 hidden-day flags are false (precision 15%, base rate 1.9%) | `pilot/17_detection_benchmark.py`, a proposed secondary benchmark, flags only |
| Describe the finite adjudicated frame | Partly adopted | Finite-frame design interval (day sampling with FPC) printed beside the t interval; Q1 stays a family-level claim |
| Current guide is the 2027 & 2028 edition, 80/70/80 = 230 | Correct; Claude's v11 flag of the "2027-28" label was wrong | Corrected in `WEAKNESSES.md`, `PROJECT_STATUS.md`, the register and the v10 note |
| McGuire et al. 2026 does not justify 200 km as optimal | Agreed | Wording: "sparse-network stress design" |
