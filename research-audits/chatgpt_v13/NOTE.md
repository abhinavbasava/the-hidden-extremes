# ChatGPT v13 audit (Nov 30, 2026): Claude's verification

ChatGPT's files, unchanged: `PRODUCTION_BRIEF.md`, `audit_frame_v13.py`, `audit_frame_results.txt`. The
chat text is not stored (AGENTS.md: no raw chats). Claude reran `audit_frame_v13.py` on the v13 tree:
the output matches `audit_frame_results.txt` byte for byte.

## Classification

| # | ChatGPT claim | Verdict | v14 action |
|---|---|---|---|
| 1 | 27/27 unit tests, preflight 50/250, bundle holds main and v9-v13 | Correct | Now 34 unit tests (v14 adds 7) |
| 2 | Known-frame estimator: subtract the exact frame IDW miss rate from the design-weighted AI miss rate; the sampled outcome is in [0, 1], so the conservative bound halves (±4.65 points at 200 km, cap 15; ±5.20 at 150 km) | Correct and important (reproduced) | Implemented, PROPOSED as the primary estimator (`--frame-estimator known_frame_idw`, approval row "Primary contrast and metric" must say "known-frame"). The sampler records each cell's exact frame IDW count, rounded as the key rounds it; the scorer refuses the estimator, and falls back to the paired one with the reason printed, if a frame count disagrees with the sampled IDW calls. Unit tests; the e2e recomputes the estimate from the full registry |
| 2b | Conditions: full cells, identical registry and scoring IDW, approval before results, narrower bound is not lower variance, generation variability separate | Correct | Full-cell check (no bound stated when the domain cuts cells); `07_context.py` already refused any neighbor or IDW mismatch; single-repeat estimates now reported |
| 3 | Cheaper model, so raise the open-high cap: cap 30 gives ±2.62 points (13,095 calls); a census of highs gives zero high-day sampling error (31,050 calls) | Correct (reproduced); cost figure depends on token assumptions | `--open-high-cap K` or `all` in the sampler. Claude's cost: about $0.20 per 1,000 requests at 400 output tokens, far less with thinking off, so even the census is under $7. Decide after the 750-request pilot measures throughput |
| 4 | Haiku 5.5 training cutoff June 2026; all 2021-2025 data predate it; contamination is a serious limitation | Correct and important (verified on Anthropic's models page: reliable knowledge and training data cutoff both Jun 2026) | Beyond ChatGPT: `19_memorization_probe.py`, Bordt et al. (2024) black-box memorization tests on EPA daily rows (about 170 requests). Prompt docstring reworded |
| 5 | Make masked basic vs IDW prominent | Already in place (KEY FAIR since v6) | Poster and results order |
| 6 | Winner portfolios: adopt Eastlake's identity, Bothell's questions and chronological tests, the Top 24 observation/interpretation pattern, Texas headings; do not infer judge reasoning | Sound; individual facts (Yellowstone visits, PPP use) not rechecked by Claude this round | Production brief kept as the layout reference |
| 7 | Literature register | Mostly correct | Claude checked Considine et al. 2023 (abstract: both ML products "severely under-predict PM2.5 on high-pollution days"), Wolfe, Reineke and Lott (assertion headings improve recall; the same study also favors posters with no abstract, which ChatGPT left out), Saito and Rehmsmeier, Kapoor and Narayanan. Not rechecked: Feng 2025 PNAS, the 2025 Nature mortality paper, BetterPoster RCT, 2026 eye-tracking study |
| 8 | All 200 km figure values reproduce; 30.3% of IDW misses are hidden extremes | Correct (reproduced: 133 of 439) | Added to figure 2 and the ledger |
| 9 | Figure fixes: spell out IDW, smaller legend, a miniature of the ceiling, explain the screen | Correct, minor | Done |
| 10 | Field-level data dictionary with real examples | Correct | `portfolio/make_data_dictionary.py` reads every example from the data at build time; the e2e checks every field has one |
| 11 | No formal bound claim for domain-cut cells | Correct; v13 printed "approximate" and still gave a direction | Fixed: the scorer states no bound and no direction when the mask cuts cells |
| 12 | Interpret the bound conditional on fixed potential AI outcomes, not only the recorded answers | Correct; Claude's v13 wording was loose | Reworded in scorer, plan and README |
| 13 | `08_prompts.py` called the identifier effect "event knowledge from training data" | Correct | Reworded: the comparison measures the effect of identifiers, not memorization |
| 14 | Explain equal family weighting | Correct | `pilot/README.md` v14 section |
| 15 | Move stress tests, sign-flip details, hashes and version history to the appendix | Sound | Production brief; portfolio drafting |
| 16 | Reframe: how extremes disappear during dataset construction, conventional reconstruction and AI generation | Sound, with a caution | The selection finding (106 of 283) is pre-adjudication and descriptive; keep it that way |
| 17 | Full e2e blocked by a missing `timezonefinder` | Environment only | Pinned in `requirements.txt` since v9 |

## Claude's own errors this round

1. v13's frame text said the bound conditions "on the recorded AI answers". The correct statement:
   it conditions on fixed potential AI answers under the frozen settings (one realization per site-day).
2. v13 still printed a direction verdict when the domain cut through cells, labeled "approximate". A
   bound that does not describe the domain supports no verdict. v14 states none.
