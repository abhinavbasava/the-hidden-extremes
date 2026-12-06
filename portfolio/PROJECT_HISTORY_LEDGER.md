# Project history and decision ledger (sanitized, v17, December 5, 2026)

This is the competition-safe record of how the project got here. It holds no private chat text, keys or
personal data. Where older notes disagree with this file, the latest verified code, data and the decisions
the partners approve take precedence. Detailed per-version notes: `CHANGELOG.md`; each audit's point-by-point
classification: `research-audits/*/NOTE.md`.

## 1. What the project was, and why it changed

| Date | State | Source |
|---|---|---|
| Oct 25, 2026 | Background analysis of the 2026–27 theme (one AI-generated climate/environment dataset) and past winners | Claude Doc "Background analysis" tab |
| Oct 31, 2026 | First plan: compare AI-generated temperatures with Raleigh urban-heat traverse routes, gated by a route-stability (noise-ceiling) check, with explicit stop-or-switch criteria | Claude Doc "Current plan" tab |
| by Nov 25, 2026 | Switched to wildfire-smoke PM2.5: EPA's regulatory monitors give a national, quality-assured, withheld truth with documented extremes, which the traverse data could not match | v7 code; `PROJECT_STATUS.md` |

Research question since then: can a general-purpose generative AI reconstruct withheld daily regulatory
PM2.5 observations during smoke-supported days without losing the extremes, compared with transparent
conventional methods?

## 2. Scientific and statistical decisions (current state)

| Decision | Current rule | When | Status |
|---|---|---|---|
| Truth | Study-defined site-day: median of POC-level 24-hour medians, EPA AQS 88101 | v7–v10 | Kept; not EPA's official combined record |
| T640 method codes | Drop original 236/238; keep aligned 636/638 and corrected 736/738 | v10 | Kept; v16.1 made unknown codes fatal (42-code map) |
| Smoke support | NOAA HMS Medium/Heavy plume overlap = "smoke-supported" (column smoke, not proof of surface smoke) | v9–v13 | Kept; wording audited again v17 |
| Hidden extreme | Site-day ≥ 35.5 µg/m³ with every eligible neighbor below 35.5 (IDW misses by construction) | v11 | Kept; the comparison metric is each method's miss rate on all highs |
| Arms | A, N, N-masked, B, B-masked; three repeats each; IDW and contextual regression as comparators | v7–v12 | Kept |
| Primary comparison | arm B vs IDW, family (episode) unit, known-frame estimator, Hoeffding frame bound | v12–v15 | Kept; direction only if bound excludes 0 and all three repeats agree (v16) |
| False-alarm price | Printed with every miss result; SEDI in the scorecard | v16 | Kept; v17 adds F1 and an always-high reference row |
| Radius | 200 km primary candidate, 150 km sensitivity; decided after reviews | v12 | Open (Dec 15) |
| Comparator features | Log IDW, max/nearest neighbor, HMS density, weather, circular wind direction | v16.1 | Rebuilt from restored data v17 |
| Memorization | Probe with permutation null, post-cutoff controls, row and header recall | v14–v15 | Ready; not yet run |
| Reviews | Two independent reviewers; kappa on 52 Western episodes only; 4 Southeast scope exclusions documented apart | v13–v16.1 | Not started (team) |

## 3. Corrections by source

| Source | Accepted (examples) | Rejected or superseded (examples) |
|---|---|---|
| ChatGPT v8–v14 audits | Population rules, bootstrap fix, method-code rebuild, known-frame estimator, probe controls | Silent estimator fallback (v15 made it a stop) |
| Gemini v15 audit | Direction rule, false-alarm price, threshold truncation guard, kappa | 391-day "cap" error, Batch API rewrite, kriging comparator |
| ChatGPT v16.1 (Dec 2) | 42-code map, target+neighbor instrument audit, wind parity, stale-comparator refusal, hash binding | "Raw data unavailable" (it was recoverable; v17 restored it) |
| ChatGPT Dec 5 analysis | F1/RMSE/bias, distance and density strata, one-row-per-target AI dataset, clarification email items | Several points already in place (see `research-audits/chatgpt_dec5/NOTE.md`) |
| ChatGPT v17 audit (Dec 6) | Shared repeat rule for the export, strict export checks, corrected sensitivity wording, clean-room restoration, 30 official placements | Subjective readiness percentages |
| Claude self-corrections | v14 equal-weighting overstatement; v15 automatic fallback; v16 semifinal-AI error; v17 e2e false start (killed process) | — |

## 4. Bugs found and fixed (major)

- v7 bootstrap multiplicity error; v9 instrument table; v10 original-T640 double counting (fixed by code rule).
- v15 duplicate memorization-probe prompts (strata reused rows); e2e read the wrong export.
- v16.1 stale comparator could reach a freeze (now refused); unknown method codes passed silently (now fatal).
- v17: none in the science code; the source-verification script initially matched the pre-v17 site-day copy.

## 5. What is a result and what is not

| Kind | Examples | Status |
|---|---|---|
| Verified development findings (historical data, no AI) | Hidden extremes are 30.3% of IDW misses; 172 of 177 frame hidden extremes rest on non-T640 instruments; comparator validation | Verified from EPA data; model-development only |
| Engineering results | 31/31 self-test, unit and e2e counts, restoration hashes | Verified Dec 5 |
| Mock and fixture outputs | e2e "fake AI" numbers, gen_mock.csv | Never results |
| AI results | none | **No AI experiment has been run** |

## 6. Task status (Dec 5)

Done by Claude: restoration, comparator rebuild, refreeze, tests, scorer metrics, AI dataset file, reports.
Requires the team: coordinator email; 52 Western reviews by each partner alone, then merge; radius and
Dec 15 decisions; approval of 20 protocol rows; API key and the smoke test, probe and pilot; portfolio,
poster and presentation in the students' own words; semifinal drills.
