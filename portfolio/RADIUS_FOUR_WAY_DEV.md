# Four-radius development comparison (Dec 12, 2026, v18.3)

**Status:** development-only evidence for the team's radius decision. No AI output, no confirmatory year
(2021-2025) and no human-reviewed family counts are involved. The radius decision belongs to both partners.

## What ran

`pilot/18_radius_validation.py` on the restored 2018-2020 site-day table
(`derived_v17/site_days_2018_2020.csv.gz`) and the 1,096 NOAA HMS daily archives, three pairwise runs:
50 vs 100 km, 100 vs 150 km and 150 vs 200 km. The script compares only its first two radii, so the
four-way picture needs these three runs (DECISIONS_DEC15.md, Issue B of the Dec 12 ChatGPT audit).
Same neighbor rule as `context_lib.neighbors` (5 nearest other EPA sites, 10 km minimum, at least 3
neighbors, IDW power 2); each run cross-checks a random 400 site-days against `context_lib` and stops on
any mismatch. All three exited 0. Combined table: `pilot/radius_four_way_dev_2018_2020.csv`.

## Results (West site-days, 2018-2020, IDW only)

| Radius | West site-days eligible | Coverage | Smoke-supported USG+ site-days | Region-days | IDW miss (smoke USG+) | IDW false alarm (smoke, below 35.5) | Median nearest neighbor (smoke USG+) |
|---|---|---|---|---|---|---|---|
| 50 km | 99,241 | 44.0% | 1,045 | 87 | 14.1% | 3.1% | 19.1 km |
| 100 km | 158,343 | 70.3% | 1,979 | 123 | 16.2% | 4.7% | 24.7 km |
| 150 km | 183,599 | 81.5% | 2,358 | 136 | 16.9% | 5.2% | 26.5 km |
| 200 km | 209,059 | 92.8% | 2,586 | 139 | 17.0% | 5.1% | 27.6 km |

Site-days added by each wider radius (eligible only at the wider one):

| Added at | Smoke USG+ site-days | Region-days | IDW miss | IDW false alarm | Median nearest neighbor |
|---|---|---|---|---|---|
| 100 km (vs 50) | 934 | 119 | 18.5% | 7.3% | 33.3 km |
| 150 km (vs 100) | 379 | 108 | 19.5% | 8.8% | 64.4 km |
| 200 km (vs 150) | 228 | 50 | 16.2% | 4.5% | 90.7 km |

Paired rows (site-days eligible at both radii of a pair) barely move: IDW miss 14.07% vs 14.16%
(50/100), 16.22% vs 16.37% (100/150), 16.88% vs 17.05% (150/200).

## What this shows, and what it does not

1. The radius mostly decides **which sparse sites enter**. A typical target's neighbors stay about as
   close: the median nearest neighbor for smoke-supported USG+ targets stays between 19 and 28 km at every radius.
2. 50 to 100 km nearly doubles the smoke-supported USG+ site-days (1,045 to 1,979) at a modest cost in
   IDW difficulty. 100 to 150 km adds 19% more; 150 to 200 km adds 10% more.
3. The sites a wider radius adds are harder for IDW at 100 and 150 km (miss 18.5% and 19.5%), but the 200 km
   additions are not (16.2%), so "wider radius means worse IDW" is not a clean rule here.
4. Even at 50 km the typical nearest neighbor (19 km) is beyond the roughly 8 km scale at which the repo's
   decision record reports regional-smoke correlations weakening in McGuire et al. (2026, Colorado Front
   Range, hourly data). Verify that paper before quoting it on the poster. Under any radius this study is a
   sparse-network reconstruction test, and the poster should say so.
5. **Missing:** reviewed family counts at 50 and 100 km. The guard needs 20 families; current sizing gives
   17 at 150 km and 22 at 200 km before human review. Run the confirmatory sizing at 50 and 100 km
   (`episodes/06_build_registry.py` and `07_sample_confirmatory.py`) before choosing, and never choose a
   radius only to clear the family guard.

## Suggested decision path (for both partners)

- If 100 km clears the 20-family guard after review, it keeps 84% of the 150 km smoke USG+ site-days with
  closer neighbors for the added sites; prefer it under the "smallest defensible radius" rule.
- If only 150 or 200 km clears the guard, name the estimand "regional sparse-network reconstruction" and
  report every result by nearest-neighbor distance band (the scorer's `_strata.csv` already does).
- Record the choice and its reason in `PROTOCOL_APPROVAL.md` (Neighbor radius row).
