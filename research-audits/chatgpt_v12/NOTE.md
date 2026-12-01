# ChatGPT v12 independent audit (Nov 29, 2026)

ChatGPT's files, unchanged: `AUDIT_NOTES.md`, `START_HERE.md`,
`sizing_recheck.csv`. Its two reviewer files live in `episodes/review_packet/`.
The chat text is not stored (AGENTS.md: no raw chats). Claude checked each
claim in code or data before v13 acted on it.

## AUDIT_NOTES.md

| # | ChatGPT claim | Verdict | v13 action and evidence |
|---|---|---|---|
| 1 | `validate_review` accepts keep + `ground_consistent = no` + "not a URL" | Correct, important | Keep or merge needs `ground_consistent = yes`; every source must be an http(s) link; signed reviewer columns with different initials. New `episodes/09_merge_reviews.py` takes each partner's independent file and refuses bad rows. A URL check cannot prove a source is true; both partners still read every source. e2e: weak evidence, non-link, shared initials and an impossible date all refused |
| 2 | `check_approval` accepts 8 rows, 2026-02-31 and no initials | Correct, important (reproduced) | `REQUIRED_ROWS`: 19 rows, each exactly once; a real calendar date, not in the future; initials; different initials for the two partners. The approval file says it is a workflow check, not authentication. Unit tests and four e2e refusals |
| 3 | Mixed-population refusal writes files first | Correct | Every refusal now runs before any write; the e2e checks the refused run created no folder |
| 3b | Separate family IDs do not prove the two populations are disjoint | Correct as a rule; the current overlap is zero at both radii (automated, before review) | `06_build_registry.py --exclude-registry`: a reviewed supplement must name the primary registry; shared site-dates are dropped from the supplement, counted in the exclusion ledger and hash-bound in its manifest. e2e: 2 planted overlaps dropped |
| 4 | Zero sample spread is not zero uncertainty; nominal 95% is not exact | Correct | The scorer counts degenerate cells and prints ChatGPT's conservative frame bound, sqrt(2 log 40 sum a²/n) over sampled cells (Hoeffding 1963, Thm 4, sampling without replacement). Claude reproduced 9.30 points (200 km, cap 15) and 10.39 (150 km). Unit test and an e2e hand-formula check. It is conditional on the families and on the recorded AI answers |
| 4b | Do not call the family Hoeffding interval assumption-free | Correct; Claude's v12 wording | "Distribution-free, but assumes independent families" in code, plan text, README, WEAKNESSES and STATUS |
| 5 | The detector's edge does not vanish on matched rows | Correct; Claude's v12 text was wrong | West smoke-supported training: logistic 9.67% vs regression 10.21% balanced error; all-rows training: regression 10.14% vs logistic 10.32%. Corrected in `17_detection_benchmark.py`, STATUS, WEAKNESSES, the Claude Doc |
| 6 | The 150 km sensitivity is a common-support subset | Correct | Relabeled in the scorer and the plan ("not a 150 km re-estimation") |
| 7 | Figures: 69/210 = 32.9% at 150 km; 106/283 = 37.5% at 200 km; site-day labels; full USG+ definition | Correct (both reproduced) | Labels fixed; the 200 km set is now built (`figures/radius_200km/`), with figure 2 drawn from `18_radius_validation.py --rows` (133 of 133 hidden extremes missed; 306 of 2,453 = 12.5% otherwise). The hero figure waits for real AI results |
| 8 | The NC case is not external validation | Correct | `pilot/README.md` says so: West-only code, NC is motivation |
| 9 | Make the finite frame the primary interpretation; Q1 a diagnostic | Sound; adopted as PROPOSED | `primary_interpretation = finite_frame` in the plan; the verdict line leads with "FRAME RESULT"; Q1 prints as "GENERALIZATION DIAGNOSTIC (assumption-dependent)". New approval row; the team decides |
| 10 | No new research branches | Agreed | None added |
| - | Independent e2e blocked by a missing `timezonefinder` | Already addressed | `requirements.txt` pins `timezonefinder==9.2.0`; ChatGPT's environment lacked it |

## START_HERE.md

| Point | Verdict | Action |
|---|---|---|
| 3-5 neighbors within 10-200 km | Matches Claude's recommendation; the team decides | 200 km figures and frame bound ready; full rebuild needs a networked machine (new weather and HMS files) |
| Arm N masked vs IDW as the key supporting comparison | Already in place since v6 | `KEY FAIR arm_n_masked - idw` in the scorer and plan |
| Report both detector training populations | Already in place (v12) | `detection_validation.csv` has both blocks |
| Report repeat variability separately | Partly new | The scorer now prints the share of primary site-days whose three arm_b answers straddle 35.5 |
| "Select one exact dated model ... with working temperature controls" | Partly incorrect, outdated | Claude 4.7 and later models (Haiku 5.5 included) accept only the default temperature, and API version 2026-10-21 rejects the parameter. Dateless IDs from the 4.6 generation on are pinned snapshots, so `claude-haiku-5-5` is exact. Haiku 4.5 still accepts temperature but its "not sooner than" retirement date (Oct 15, 2026) has passed |
| Five real requests, then the 750-request pilot | Agreed | Smoke test is step 1 of the model plan |
| Both partners review all 56 | Agreed | Packet README, merge script |
| "Seven initial public evidence leads (regional only)" | Partly correct | Three of the seven are Southeast episodes, outside the West primary; four Southeast rows in all |
| EPA HYSPLIT, tiering tool, EMBER | Correct with limits | HYSPLIT layer covers 2023-2025; tiering flags are leads; EMBER runs are ozone. In the packet README |
| Coordinator email now | Agreed | `portfolio/COORDINATOR_EMAIL_DRAFT.md` |
| NIST AI 600-1, Gebru datasheets, Waudby-Smith and Ramdas | Useful | `portfolio/DATASHEET_DRAFT.md`; register entries |
| Regional Feb 12, state Apr 15-17 | Consistent with the dates already in STATUS; reconfirm | In the email |

## Claude's own errors this round

1. v12 said the detector's edge "disappears when both train on the same rows". False (item 5).
2. v12 called the family Hoeffding interval "assumption-free". It assumes independent families (item 4b).
3. v12 accepted weak review evidence and a loose approval table (items 1-2).
4. v12's sampler wrote files before refusing (item 3).
5. The v12 generator always sent `temperature` and used `max_tokens` 200. On Claude 4.7+ models a
   non-default temperature is refused, and on Haiku 5.5 adaptive thinking counts toward `max_tokens`.
   v13: `--temperature omit`, `--effort`, `--thinking`, a thinking block in the fake provider that the
   generator must ignore, and a postflight refusal when 1% or more answers stop at `max_tokens`.
6. While building v13, Claude ran `18_radius_validation.py` on a pre-v10 site-day file by mistake
   (it gave 2,365 instead of 2,358 smoke-supported days); caught by comparing against v12's table and
   rerun on the T640-corrected file, which reproduces v12 exactly.
