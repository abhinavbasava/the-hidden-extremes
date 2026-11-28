# Protocol approval record

A file hash proves that a file did not change. It does not show who agreed to
it or when. This record does. Both partners fill it in, separately and in
their own words, before any confirmatory generation. `pilot/13_freeze_plan.py`
copies the status into `analysis_plan.json`, and the scorer refuses a
confirmatory plan whose status is not "approved".

**Status:** not approved (engineering pilot only)

| Item | Frozen value (fill in) | Abhinav (date, initials) | Pratyush (date, initials) |
|---|---|---|---|
| Primary population (region, months, adjudicated eligibility) | | | |
| Analysis unit and weighting (family, equal weight) | | | |
| Primary contrast and metric (arm_b minus IDW, smoke-supported USG+ miss rate) | | | |
| Q1 rule (unit t interval and exact sign-flip test) | | | |
| Q2 bounds (5 and 9 points) | | | |
| Guard (20 units, 5 nonzero-net units, no zero spread) | | | |
| Episode list and family registry (file name and SHA-256) | | | |
| Sampling design and seed | | | |
| Model ID, temperature, repeats | | | |
| Prompts (file SHA-256) | | | |
| Comparator predictions (file SHA-256) | | | |
| Missing-output policy | | | |

## Notes on disagreements and how they were settled

(Write here, dated. Do not edit earlier entries; add new ones.)
