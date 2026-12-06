# ChatGPT, December 2–5, 2026: classification (Claude, v17)

Three inputs: (A) the v16.1 release report (Dec 2), (B) the "complete recovery and national-level rebuild"
instruction, (C) the Dec 5 analysis of Claude's report. Each point was checked against the code, the
restored data, the official guide text and primary sources. Raw chat text is not stored here.

Classes: CI correct and important · CM correct but minor · PC partially correct · AA already addressed ·
UN unsupported · IN incorrect.

## A. v16.1 report claims

| # | Claim | Class | Evidence |
|---|---|---|---|
| A1 | EPA's 42 PM2.5 method codes match the lookup | CI | The rebuilt 2018–2020 site-day table passed the fail-closed builder with no unmapped code |
| A2 | Wind-direction parity added to the regression | CI | `comparator_lib.FEATURES` has sin/cos/missing; rebuilt model uses them |
| A3 | Stale comparator blocked from a freeze | CI | `13_freeze_plan.py` refused until the v17 rebuild; scorer checks STALE |
| A4 | Plan binds comparator model, training, predictions, feature code by hash | CI | `analysis_plan.json` comparator section; refrozen v17 |
| A5 | 76/76 unit tests | CI | Rechecked Dec 5: 76 passed on v16.1 as received |
| A6 | Raw 2018–2020 AQS and HMS/ISD caches are unavailable, blocking the rebuild | PC | Missing from the ZIP, but recoverable: all 1,828 files restored and hash-verified (`portfolio/SOURCE_RESTORATION_REPORT.md`) |
| A7 | Full e2e not completed after the follow-up | CI | Confirmed; v17 reruns it (see `pilot/test_logs/e2e_v17.txt`) |

## B. Recovery instruction

| # | Point | Class | Action |
|---|---|---|---|
| B1 | Restore source data before anything else; verify hashes | CI | Done first; 1,828/1,828 match; live-server samples identical |
| B2 | Do not roll back to v8 or force-push | CI | v16.1 committed as received on its own branch; v17 on top |
| B3 | GitHub: public, main = v13, PRs #2–#4 open, #4 cumulative | CI | Verified with `gh api` and ancestry checks |
| B4 | Rebuild comparator from scratch | CI | Done; identical rows, same variant, miss 13.5% vs 13.3% |
| B5 | Instrument sensitivity: median, Appendix-N primary, max POC, non-T640, targets and neighbors | CI | Run on restored data; primary monitor uses AirData's current flag as a labelled approximation |
| B6 | 52 Western + 4 Southeast exclusions; kappa on West only | AA | v16.1 `09_merge_reviews.py` already separates them |
| B7 | Run the full test set and keep logs | CI | `pilot/test_logs/*_v17.txt` |
| B8 | Exhaustive winner research with verified attributions | CI | Done within public evidence; most 2025–26 national placements remain unverified (`portfolio/WINNERS_AND_RUBRIC_DEC5.md`) |
| B9 | Literature with per-paper records | CI | `research/LITERATURE_NOVELTY_DEC5.md` |
| B10 | No new arms, comparators or Study 2 code | CI | None added |
| B11 | "Haiku 5.5 settings from the authoritative plan" | AA | Plan pins `claude-haiku-5-5`; docs list reliable knowledge cutoff Jun 2026 |

## C. Dec 5 analysis

| # | Point | Class | Evidence / action |
|---|---|---|---|
| C1 | 230 points; Results, Supporting Information, Graphical Representations are ×2 (60 points) | AA | Guide text verified earlier; unchanged |
| C2 | The 500-row rule applies to the data source; keep ≥500 distinct target site-days, not repeats | CI | Guide: "The data source must include at least five hundred rows of data." New `pilot/22_ai_dataset_summary.py` writes one row per target and warns below 500 |
| C3 | Information-matched table of what each method sees | AA | `CURRENT_PROTOCOL.md` and the plan's comparator disclosure; regression lacks neighbor bearings, stated |
| C4 | Three concepts: high event, spatially hidden extreme, method-specific miss | AA | Already the design (hidden extremes = ceiling highs; miss rates per method on all highs) |
| C5 | Report MAE, RMSE, median error, bias, precision, F1, SEDI, by smoke density | PC | MAE, precision (success ratio), POD, POFD, CSI, Peirce, SEDI existed. v17 adds RMSE, median absolute error, mean bias, F1, density and distance strata, and an always-high reference row |
| C6 | Four memorization checks; cutoff does not prove exclusion | AA | v15 probe has row completion, header, value recall, post-cutoff controls; wording already a sensitivity analysis |
| C7 | T640 code table | AA | v10 rule; v17 QC shows both streams coexist in AQS through 2022 |
| C8 | McGuire et al. 2026 challenges the 200 km radius; stratify by nearest-neighbor distance | PC | Paper verified (JGR Atmospheres 131(18)) and already cited since v9. Distance strata added in v17. The study's spacing finding (about 6 km in the authors' slides) supports describing the design as a sparse-network test, never an optimal radius |
| C9 | HMS polygons do not prove surface smoke; say "smoke-supported" | AA | Liu et al. 2024 cited; the code says smoke-supported. v17 fixes one report phrase ("HMS-confirmed") |
| C10 | All 2018–2025 data predate the June 2026 cutoff, so no pre/post comparison inside the frame | AA | The probe's post-cutoff control rows and `STUDY2_POSTCUTOFF_PLAN.md` exist for this reason |
| C11 | AAPCA (Mar 2026) flags residual T640 bias | CI | Verified on epa.gov (RFC 26002 correspondence). EPA's Sept 29, 2026 designation letters say an assessment is under way. Raises the value of the non-T640 sensitivity |
| C12 | Reagan HS (NC) placed 3rd nationally in 2026 | CI | NCTSA press release, June 28, 2026. A same-state rival for one of three NC slots |
| C13 | Three teams of two per state | CI | Guide text |
| C14 | NC dates 2027 (regional Feb 12/19, state Apr 15–17) | PC | State dates confirmed Dec 6 on nctsa.org/state-conference (April 15–17, 2027, Greensboro); regional date still unconfirmed |
| C15 | Upload window May 17–19; Nationals June 23–27, Orlando | PC | Guide: mid-May deadline posted in January; dates unconfirmed here |
| C16 | No DSA clarification email has been sent | CI (team) | ChatGPT checked Gmail; the draft exists in `portfolio/COORDINATOR_EMAIL_DRAFT.md`, now with five questions |
| C17 | Unified AI CSV with per-condition medians; raw responses kept separately | CI | `ai_generated_dataset.csv` (derived) + `generations.csv` (raw) |
| C18 | Ask TSA whether reusable code or templates may be brought to the semifinal | CI | Added to the email; guide disqualifies entries started before the conference |
| C19 | Portfolio order and page limits; APA; 20% penalty | AA | `portfolio/` templates already follow the guide order |
| C20 | Stop expanding; execute | CI | v17 adds no arms or comparators; every addition is reporting or verification |

## Claude errors this round

1. A report phrase called HMS days "HMS-confirmed"; the correct term is smoke-supported.
2. The first v16.1 e2e rerun ran under a detached process that was killed; the result was reported only as
   incomplete, and v17 reran it under tracked execution.
