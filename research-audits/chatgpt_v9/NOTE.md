# ChatGPT v9 independent audit (Nov 27, 2026)

ChatGPT's scripts and outputs, unchanged. Its updated status file is folded
into the root `PROJECT_STATUS.md` (section "ChatGPT's November 27 audit").
Its numbers come from the v9 data, before the EPA rebuild it asked for.

What v10 did with each finding:

| ChatGPT finding | v10 status |
|---|---|
| Original T640/T640X streams (236/238) enter the site-days | Confirmed in the raw files and fixed in `01_site_days.py`; all dependent files rebuilt |
| Collocation still pairs raw streams with third instruments; 12.6% is not a smoky-day rate | Fixed: 236/238 dropped before pairing; smoke-supported subsets added (8.1-8.3%) |
| Regression also misses every all-neighbors-below high (122/122) | Reproduced on rebuilt data: 120/120 for both methods; false alarms 0 (IDW) vs 1 (regression) of 6,739 |
| Simulation conflates realized and population coverage | Both estimands now reported |
| Pairings omit negative dependence; days independent within family | Countermonotone pairing and blocks of 5 added |
| 5 nonzero families do not guarantee a valid claim | Q1 now also needs exact sign-flip p < 0.05 |
| Zero net difference reported as identical calls | Fixed; recovery matrix added |
| `scores.csv` shows percentile intervals beside a t verdict | Fixed; method labelled, bootstrap in separate columns |
| Ceiling false alarms use all below-line rows; no unavailable counts | Smoke-supported denominators and unavailable counts added |
| Confirmatory sampler and family registry missing | Still open: needs adjudication first |
| Episode-weighted sensitivity not implemented | Coded (`sensitivity_units`); untested until a real key has `episode_id` |
| Hashes are not approval | `PROTOCOL_APPROVAL.md` and a scorer gate added |

What this audit missed, found while implementing it: `stress_inference.py`
and Claude's own v9 simulation both label a scenario "+5 points" whose true
population gap is 3.65 points (miss rates cap at 100%), and neither measured
false equivalence with the gap at the bound. Calibrated, the v9 Q2 rule
falsely showed equivalence in up to 18% of runs. See `pilot/README.md`,
"Interval rules (v10)".
