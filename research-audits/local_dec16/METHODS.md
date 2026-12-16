# The Hidden Extremes | December 16 local study

**Research question.** In historical western U.S. site-days with medium or heavy smoke mapped overhead, does adding plume and weather information to a generative model help recover high concentrations without creating more false alarms? A practical motivation is climate resilience when air monitors are sparse. There is no climate-trend, exposure, regulatory, forecasting or causal attribution claim.

**Status.** Free, exploratory local experiment. No language model generated these measurements. The AI tool is a conditional Gaussian mixture implemented with scikit-learn 1.8.0, Python, NumPy and SciPy. It learns a probability distribution and generates numerical samples from it. No natural language queries are sent. The full program and configuration are the generation instructions. The separate proposed language-model protocol remains unsigned and unchanged. Do not represent this as its result. Confirm local-model eligibility with competition leadership before designating any final entry. The chapter progress deadline is December 16 at 11:59 PM ET. The NC regional preliminary upload window is January 18 at 9 AM to January 22 at 9 PM. The Eastern conference is February 12.

## Recreate the analysis

The reference checkout is abhinavbasava/the-hidden-extremes at f55edc47253755d68c5aa2cbdbc7268babae504a. Local v18 tables were checked against GitHub blob IDs for the development analysis. The historical screening file uses the v18 bundle blob pinned in hms_check.py. The annual NOAA snapshot hashes are in evidence/annual_hms_schema_audit.json. The script reads the historical screening file for location, date, region and the original satellite flag only. Never expose the scoring key to the generator.

Run in order from this directory. Replace REPO with a trusted checkout path. Use Python 3.12, numpy 2.3.5, scipy 1.17.0 or the exact version in model_record.json, pandas 2.2.3 and scikit-learn 1.8.0. Run the spatial scripts with a Python installation containing GDAL/OGR with GEOS support. Annual archives are named hms_smoke2021.zip through hms_smoke2025.zip. Point SNAPSHOT at their parent folder.

    python evidence/development.py REPO
    python evidence/generate.py REPO
    python evidence/score.py
    python evidence/equal_budget.py
    /usr/bin/python3 evidence/hms_check.py REPO SNAPSHOT

The generator was run twice. Both runs gave SHA-256 84851623a421e307e2ae20e232e1952767e458c776ed838907731f94a75de182. Exact floating-point values can vary with numerical libraries. Validate the software environment before comparing checksums. No outcome values enter the prediction features. The development table itself contains historical labels. Logical separation and chronological checks are implemented in code, not an independent blinded data enclave. This is historical reconstruction at a withheld location using other stations on the same day. Past project work already examined development results. These are not untouched confirmation years.

## One generated dataset

evidence/Hidden_Extremes_Local_Generated.csv is the only generated entry candidate. There are 6,665 unique site and date pairs. Inputs are western development records from comparator_training.csv with density 2 or 3, excluding the original pilot targets. The network requires at least three and at most five other reporting sites 10–150 km away. The selected neighbor maximum and distance-weighted estimate use rounded concentrations. A high means at least 35.5 micrograms per cubic meter in the project median of retained instrument summaries, not an agency-designated site record.

| Field | Type | Meaning |
|---|---|---|
| site_code | string | First 12 hexadecimal characters of the SHA-256 of the source site string. Pseudonym, not anonymization. |
| date | ISO date | Local monitoring date in 2019 or 2020. |
| trained_through | integer | Last year used in fitting. Always earlier than date. |
| neighbors_* | numeric | Conditional on log(1 + nonnegative IDW), log(1 + nonnegative peak), log nearest distance. All rows come from smoke-screened days. |
| plume_* | numeric | Same inputs with a distinct fit for medium or heavy smoke. |
| weather_* | numeric | Plume-specific models adding mean temperature, dew point in Fahrenheit and mean wind speed in knots. Training medians replace missing values. |
| *_draw1, *_draw2, *_draw3 | float | Three seeded conditional simulations, in µg/m³. Draws are repeated values for the same site-day, not independent sites. |
| *_p05, *_median, *_p95 | float | Conditional 5th, 50th and 95th percentiles in µg/m³ from the fitted distribution, not the three draws. |
| *_prob_high | float | Conditional probability of reaching 35.5, from zero to one. |

The joint model includes asinh(reference / 10). Standardize training values, compare one through six full-covariance mixtures by training BIC, then derive conditional normals using the covariance partition. Reweight by input likelihood, sample one component and one conditional residual per draw, and invert the transform. The median is a deterministic point estimate. No stochastic draw was selected based on agreement with observations. Seeds, selected component counts, imputation values, and all BIC scores are in model_record.json.

The model generates the distribution of measurement summaries. The evaluation table has one negative measured summary. Raw outputs include negative draws and 3, 5 and 10 negative medians across the three conditions. They are scientifically implausible as physical mass and retained for audit. Setting negatives to zero would leave every threshold classification unchanged, but changes absolute errors. Check nonnegative alternatives separately before any new evaluation. Conditional intervals are not confidence intervals on method performance.

## Scoring and interpretation

forward_estimates.csv is the paired validation table. Join on site_code, date and trained_through. truth is the measured development summary. idw and peak are the inverse-square distance weighted average and largest selected neighbor value. regression uses the repository's unweighted log regression with smearing. trees_* are histogram gradient boosting models using earlier records, inverse selection weights and different feature sets. Comparator models use a broader training population than the local mixture. Treat those contrasts as comparisons of complete workflows. They do not isolate the causal effect of one algorithm. The 150 km development radius was retained without making a final evaluation-radius choice.

local_scores.csv gives point estimates, coverage and paired transitions. Compare miss rate among highs and false alarms among lows separately. A hidden high has every selected neighbor below threshold. The probability-based area under the ROC curve can rank cases well even if the 0.5 decision threshold misses a high. matched_budget.csv matches retrospective false counts using scores strictly above the next negative observation. This uses test labels to describe discrimination and is unsuitable as a deployment threshold. draw_checks.csv reports each draw and the median of three for comparison. calibration.csv records bin counts, mean predicted probability and observed frequency. forward_scores.csv and omit_month.csv describe additional baselines and month deletion checks with fixed predictions, without refitting.

all_development_counts.csv covers a separate 9,770-day comparison. The comparator records contain 9,739 matched western smoke days. Thirty-one western smoke pilot inputs supply aggregate flags only. The count of true positives is independently recovered from the 2,358 eligible highs in the radius table. Total flags less true positives gives the false alarm count. The IDW miss and false alarm rates reproduce the original radius table. No pilot scoring key is read.

Do not treat the 6,665 rows as independent experiments. Storms, plumes and shared neighbors create dependence. The 2019 test set contains only four highs. Removing September 2020 changes some retrospective model rankings. Future tests should use the independently reviewed event families and the agreed family weighting before estimating uncertainty. Under the existing plan, 150 km and 200 km pre-review counts of 17 and 22 high families cannot establish post-review eligibility. Do not choose a radius by comparing evaluation performance.

## Sources

- US EPA. AirData daily PM2.5, parameter 88101. https://aqs.epa.gov/aqsweb/airdata/download_files.html
- NOAA. Hazard Mapping System. https://www.ospo.noaa.gov/products/land/hms.html
- NOAA. Annual smoke shapefiles. https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/Annual_Bundles/
- NOAA NCEI. Integrated Surface Database. https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database
- Liu, T., et al. (2024). Is the smoke aloft? International Journal of Wildland Fire, 33, WF23148. https://doi.org/10.1071/WF23148
- Scikit-learn developers. Gaussian mixture model selection. https://scikit-learn.org/stable/auto_examples/mixture/plot_gmm_selection.html
- Iowa Environmental Mesonet. ASOS/AWOS/METAR records. https://mesonet.agron.iastate.edu/request/download.phtml
- National Weather Service. Surface weather observations. https://www.weather.gov/media/surface/SFCTraining.pdf
- National TSA. Themes and problems. https://tsaweb.org/competitions/themes-and-problems
- North Carolina TSA. Regional conferences. https://www.nctsa.org/regional-conferences

ChatGPT assisted with software, analysis, evidence review, documentation and figures. No student decisions, signatures, agreement statistics or research approvals were generated.
