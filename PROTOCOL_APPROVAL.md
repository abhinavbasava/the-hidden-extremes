# Protocol approval record

A file hash proves that a file did not change. It does not show who agreed to
it or when. This record does. Both partners fill it in, separately and in
their own words, before any confirmatory generation. `pilot/13_freeze_plan.py`
copies the status and this file's SHA-256 into `analysis_plan.json`. In
confirmatory mode the freeze step, the generator and the scorer all refuse
unless the status is "approved" and this file still has the frozen hash, so
edit it only before the confirmatory freeze (v11).

**Status:** not approved (engineering pilot only)

| Item | Frozen value (fill in) | Abhinav (date, initials) | Pratyush (date, initials) |
|---|---|---|---|
| Primary population (region, months, adjudicated eligibility; "eligible, adjudicated regional wildfire-smoke events", not all isolated extremes) | | | |
| Analysis unit and weighting (family, equal weight; design-weighted within family if strata are oversampled) | | | |
| Primary contrast and metric (arm_b minus IDW, smoke-supported USG+ miss rate) | | | |
| Q1 rule (unit t interval and exact sign-flip test), its stated assumption, and the tipping-point report | | | |
| Q2 (5 and 9 points): descriptive sensitivity only, no claim | | | |
| Key secondary: ceiling recovery with false alarms, unit counts and missing answers (descriptive) | | | |
| Guard (20 units, 5 nonzero-net units, no zero spread) | | | |
| Episode list, low-day footprint rule and family registry (file names and SHA-256) | | | |
| Sampling design: strata, caps, seed, inclusion probabilities | | | |
| Generation: provider, exact dated model snapshot, temperature, max tokens, repeats, order seed | | | |
| Budget (number of requests, estimated cost) | | | |
| Prompts (file SHA-256) | | | |
| Comparator predictions (file SHA-256) | | | |
| Missing-output policy (high day: miss; low day: bounds) | | | |

## Notes on disagreements and how they were settled

(Write here, dated. Do not edit earlier entries; add new ones.)
