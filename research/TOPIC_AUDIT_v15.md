# Topic-by-topic weakness audit, v15 additions (Dec 1, 2026)

`TOPIC_AUDIT_v14.md` still holds the v14 rows (one corrected in v15). These rows are new. "Done" means code, test
or document in v15; "Team" means only the partners can do it.

## Data and reference truth

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| A "truth" value can be an instrument artifact in smoke | The largest development hidden extreme (Mammoth Lakes, Oct 23, 2020, 295.2) rests on a T640X alone; its collocated filter read 0.54 of the T640X on smoky days. EPA: "large positive and negative" T640 artifacts in smoke (Long et al. 2023); light-scattering FEMs read 28% above filters on average (Khan et al. 2024) | `21_truth_instrument_audit.py`: 120 of 133 development hidden extremes survive the harshest correction; 172 of 177 frame hidden extremes rest on non-T640 instruments; descriptive sensitivity in the scorer | Done (PROPOSED) |
| The poster case was not checked | Same | Spanish Fork, UT, Sep 14, 2018 (filter 71.5, beta 68.6, neighbors at most 9.6) | Done (`portfolio/CASE_STUDY_VALIDATION.md`) |
| Row sets differ between figures (2,339 vs 2,358) | ChatGPT v14 | `portfolio/SOURCE_POPULATIONS.md`; `20_development_findings.py` | Done |
| Development years unbalanced | 71.7% of rows from 2020; 2019 has 7 | Say "2018-2020 observations" | Done (docs); Team (writing) |

## Design and threats to validity

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| Withheld monitors are not unmonitored places | Preferential sampling (Diggle et al. 2010; Gelfand et al. 2012); California PM2.5 monitors placed to catch extremes (Brusco and Berrocal 2026) | State the scope: reconstruction at withheld regulatory monitoring locations | Done (docs) |
| A negative probe could mean the prompt never works | Bordt et al. 2024: power unknown | Iris positive control; INCONCLUSIVE rule on parse rate and truncation | Done |
| A positive probe could be chance or format | Six-decimal means are rarely guessable, but weak matches can be | Permutation null for 4- and 2-decimal matches; post-cutoff rows as negatives | Done |
| Contamination cannot be ruled out by testing alone | Training data to June 2026 | Study 2 on July-October 2026 smoke, pre-registered now, run Feb-Mar 2027 | Team (decide) |

## Statistics and reporting

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| The scorer could swap in an unapproved estimator | v14 fallback (ChatGPT v14) | Stops; deviation only by flag, labeled | Done |
| Exported half-width did not match the exported bound | v14 line 586 (ChatGPT v14) | Exports name their estimator | Done |
| Equal weighting oversold as generalization | Claude's v14 wording | Corrected | Done |

## Results communication

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| Figure 2 led with a number that is true by construction (100%) | ChatGPT v14 | Leads with 30.3% of misses | Done |
| Figure 1b buried its finding | ChatGPT v14 | 8.5% / 37.5% / 6.4x lead; "selection effect, not a cause" | Done |
| Raster-only figures | Poster printing | PNG, PDF, SVG | Done |
