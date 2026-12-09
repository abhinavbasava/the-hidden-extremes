# ChatGPT v17 audit (Dec 6, 2026): classification (Claude, v18)

Classes: CI correct and important · CM correct but minor · PC partially correct · AA already addressed ·
UN unsupported · IN incorrect. Raw chat text is not stored.

| # | Point | Class | Evidence / action in v18 |
|---|---|---|---|
| 1 | Official 2024–2026 national top-10 lists are public; all 30 placements as listed | CI | Retrieved Dec 6 from `tsamembership.registermychapter.com/finalplacement/ntc2024–2026`; all 30 match. Saved to `portfolio/national_dsa_placements_2024_2026.csv`. v17's "login required" was Claude's error |
| 2 | NC placed 3rd (Reagan) and 4th (Central Academy) in 2026 | CI | Official page. Threat list and schedule updated |
| 3 | 2023 Basehor-Linwood (2nd) and Rock Canyon (6th) folders; WA archive; Bothell 2026 state portfolio | PC | Basehor-Linwood folder exists (TSACE official account, title names place and team); contents not listable here, so not inspected. Bothell PDF exists (WA TSA). Neither 2023 placement checked against an official list |
| 4 | P0: exporter makes a median from one valid repeat; scorer requires two | CI | Confirmed (scorer `collapse`, exporter `summarize`). New `pilot/aggregate_lib.py` holds the one parser and repeat rule; both scripts use it; plan binds its hash; e2e checks every cell |
| 5 | P0: exporter accepts partial grids, mixed models, unverified site-dates | CI | Exporter now requires the run manifest, exact five-condition grid, all repeats, one model, matching prompt hashes, parser agreement, unique site-dates, no mock rows, and a validator postflight; 7 refusal tests |
| 6 | P0: "conclusions do not depend on T640 or the POC rule" overstates | CI | Corrected in the report, status and threats: non-T640 drops 19.4% of 2021–2025 site-days; flips are among comparable days; robustness for smoke, hidden-extreme and family populations not yet established |
| 7 | P1: restore script cannot rebuild from an empty folder; 2021–2025 not re-verified | CI | Script now downloads, extracts, rebuilds the site-day table (checked by decompressed-content hash), writes the environment; evaluation manifest added; 2021–2025 archives identical to fresh EPA downloads; clean-room run from an empty folder (see test logs) |
| 8 | P1: F1 and related metrics need missing-low scenarios; strata need denominators and coverage | CI | Quiet/alarm scenarios for success ratio, CSI, F1, frequency bias; high-answer coverage; strata add weighted denominators and coverage. Primary endpoint unchanged |
| 9 | P1: current primary flag is not historical truth | AA | Already labelled approximate in v17; wording kept exploratory, no Appendix N claim |
| 10 | P2: rubric range mis-added (186–222, not 196–222) | CI | Claude's error. Replaced by a readiness matrix with acceptance tests |
| 11 | Stop scoring an unfinished repository; Go/No-Go risk | CI | Matrix now shows status, not points |
| 12 | NC State Conference April 15–17, 2027, Sheraton Greensboro at Four Seasons | CI | nctsa.org/state-conference, checked Dec 6 |
| 13 | Interpolation ceiling as the central hook | AA | Figure 2 and the poster blueprint already lead with it; kept |
| 14 | Responsible-use framework from results | CM | Skeleton added; every cell waits for results |
| 15 | 30-drill semifinal program, 6 blind, readiness threshold | CI | Added to `semifinal/PRACTICE_PLAN.md` with `DRILL_LOG.csv` |
| 16 | Questions both partners must answer | CI | `portfolio/DEFENSE_QUESTIONS.md` (22 questions, recorded weekly) |
| 17 | Visual system (navy, teal EPA, amber AI, gray IDW, vermilion misses) | CM | Recorded for the poster; not applied until real figures exist |
| 18 | Readiness percentages (94% concept, 0% results...) | UN | Subjective; not adopted as numbers |

## Claude errors this round

1. Relayed "official results need a login" from a research report without testing the URL.
2. Exported the theme dataset with a different repeat rule from the scorer (v17).
3. Overstated the broad instrument sensitivity as robustness of the conclusions.
4. Mis-added the rubric range (196 vs 186).
