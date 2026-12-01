# Which rows each number comes from (v15)

ChatGPT's v14 audit found that two figures describe slightly different sets of 2018-2020 rows (2,339 and
2,358). Both are right; they answer different questions. Every number in the portfolio should name its row
set from this table. All of it is development data; none of it is an AI result.

| Row set | Rows | Where | Who built it | What it is for |
|---|---|---|---|---|
| West site-days, 2018-2020, 150 km rule | 183,599 | `pilot/radius_validation.csv` | `18_radius_validation.py` on `site_days_2018_2020_v10.csv.gz` | Coverage: 81.5% of West site-days have 3+ neighbors |
| West site-days, 200 km rule | 209,059 | same | same | Coverage 92.8% |
| West smoke-supported site-days at 35.5 or more, 150 km | 2,358 | `pilot/radius_rows_smoke_usg.csv` (`n_150 >= 3`) | same | Radius comparison; figure 2 at 150 km |
| Same, 200 km | 2,586 | same (`n_200 >= 3`) | same | Figure 2 at 200 km; severity table |
| Comparator training, smoke-supported at 35.5 or more | 2,339 | `pilot/comparator_training.csv` | `12_contextual_comparator.py` | Trains the contextual regression |
| Engineering pilot targets | 50 | `pilot/pilot_targets.csv` | `05_select_targets.py` | Plumbing test only |
| 2021-2025 automated frame (before review), 200 km | 1,885 eligible highs in screened groups (1,724 kept, 161 excluded) | `episodes/sizing_200km/exclusion_ledger.csv` | `06_build_registry.py` (automated decisions) | Figure 1b; sizing |

**Why 2,339 is not 2,358.** The comparator's training rows leave out the 20 West engineering-pilot targets
(they are held out so the comparator never trains on a site-day it is later scored on) and include one
Southeast row (13-303-0001, Dec 5, 2019), because the comparator trains on both regions. 2,358 - 20 + 1 =
2,339. `pilot/20_development_findings.py` recomputes this.

**Years are not balanced.** 1,853 of the 2,586 rows at 200 km (71.7%) are from 2020; 2019 has 7. Write
"2018-2020 observations", never "three years of evidence".

**One monitor can dominate the extremes.** The two largest hidden extremes (295.2 and 208.75 µg/m³) are the
same monitor (Mammoth Lakes, CA) in October 2020, and both rest on a T640X that read about twice its
collocated filter on smoky days (`portfolio/CASE_STUDY_VALIDATION.md`). Site-days are not independent events,
which is why families are the analysis unit.

**What the validation covers.** Withholding an existing regulatory monitor simulates a gap in the network.
Monitor sites are not a random sample of places (Diggle et al. 2010; Gelfand et al. 2012; Brusco and Berrocal
2026), so results describe reconstruction at withheld regulatory monitoring locations, not every unmonitored
community.
