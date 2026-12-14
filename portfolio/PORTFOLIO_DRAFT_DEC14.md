# The Hidden Extremes
## Can a General-Purpose AI Estimate Withheld PM2.5 During Wildfire-Smoke Episodes?

> **Working draft — December 14, 2026.** This is the portfolio source draft, not a submission-ready portfolio. The Results and Conclusions sections are intentionally reserved until an approved confirmatory run exists. Do not insert synthetic, fixture, or development-pilot values as confirmatory findings.

## Title page

**Event:** TSA High School Data Science & Analytics  
**Annual DSA theme:** Identify and use one AI-generated dataset related to Climate and Environmental Sustainability.
**Conference theme:** Forward to Fifty  
**Project:** The Hidden Extremes  
**Research title:** Can a General-Purpose AI Estimate Withheld PM2.5 During Wildfire-Smoke Episodes?  
**Team members:** Abhinav Basava and Pratyush [insert full legal name]  
**Chapter / school:** Panther Creek High School, North Carolina TSA  
**Team ID:** [Insert official registered team ID]  
**National conference:** Rosen Shingle Creek, Orlando, Florida  
**Conference dates:** June 23–27, 2027
**Conference year:** 2027

## Table of contents

1. Introduction and Data Overview
2. Data Dictionary
3. Methods
4. Results
5. Conclusions
6. Next Steps
7. Appendix
8. Citations for ideas, images, graphics, and other borrowed material
9. Student Copyright Checklist
10. Photo/Film/Video Consent Forms, if applicable
11. Bibliography
12. Resources and AI Reflection

---

## 1. Introduction and Data Overview
*Target length: one page, as required by the event guide.*

Wildfire smoke can create sharp differences in fine-particle pollution over short distances. A regulatory air-quality monitor measures conditions at its own location; it does not directly measure every community between monitoring stations. When monitors are widely spaced, an extreme local concentration can occur while nearby monitors report much lower values. A conventional interpolation method can therefore smooth or miss a localized peak, especially where monitor spacing is large relative to the spatial scale of smoke-related variation (McGuire et al., 2026). This is an exposure-characterization problem, not simply a mapping problem.

This project tests whether a general-purpose large language model (LLM), given a controlled set of neighboring-monitor measurements and environmental context, can estimate a withheld daily PM2.5 site-day value. The study does **not** assume that AI is more accurate than established methods, and it does not pre-commit to a direction of effect. The pre-specified primary contrast is the context-rich LLM condition (`arm_b`) minus inverse-distance weighting (IDW) on the missed-high rate. The direction, uncertainty, false-alarm cost, and missing-answer consequences will all be reported. A null or unfavorable AI result is informative because the experiment is designed to measure reliability, not to guarantee AI superiority.

**Research question.** For adjudicated, smoke-supported, 35.5-threshold-high site-days in the pre-specified western U.S. study frame, how does a general-purpose LLM's estimate of a withheld site-day PM2.5 summary compare with an IDW estimate built from nearby EPA monitors?

**Study overview.** The reference measurements come from the U.S. Environmental Protection Agency's Air Quality System (AQS) daily PM2.5 parameter (88101). NOAA's Hazard Mapping System (HMS) supplies daily smoke-plume context, and NOAA Integrated Surface Database (ISD) observations supply meteorological context. HMS is used only as plume context because satellite-detected smoke can be aloft and does not by itself establish surface-level smoke at a monitor (Liu et al., 2024). Fire-incident records and agency documentation support human review of candidate smoke episodes. The intended confirmatory frame is the West region, all months, and 2021–2025; 2018–2020 are reserved for development and engineering. The frame, episode families, neighbor radius, and protocol must be finalized and approved before confirmatory generation.

For this study, the target reference is the median of retained POC-level 24-hour averages at one AQS site on one date. POC means parameter-occurrence code. This is a **study-defined site-day summary**, not a claim that it is EPA's designated-primary or combined site record. The 35.5 µg/m³ threshold is the 24-hour PM2.5 breakpoint associated with the start of the U.S. AQI “Unhealthy for Sensitive Groups” band (U.S. Environmental Protection Agency [EPA], 2024). Because the study uses a POC-level median rather than EPA's official combined site record, the outcome is called a **35.5-threshold-high site-day**, not an official EPA AQI-category day.

The national guide says the data source must include at least 500 rows (Technology Student Association [TSA], 2026); the annual theme separately requires one AI-generated dataset related to Climate and Environmental Sustainability (TSA, 2026). To avoid relying on an ambiguous interpretation, this project adopts the stricter internal standard that the single AI-generated dataset itself will contain at least 500 unique physical target site-days. This is a conservative project safeguard, not a claim that the guide explicitly defines 500 unique site-days as its requirement. Each row contains separate estimate fields for five prompt conditions. The target measurement is withheld from the model. The planned design uses three generations per target-condition cell to measure generation variability. Repeats and prompt conditions do not create additional physical site-days.

Specialized air-quality systems have used domain-specific statistical and spatiotemporal models, including rapid PM2.5 exposure estimation and newer air-quality language-model approaches (Raffuse et al., 2024; Song et al., 2025; Li et al., 2026). This study asks a narrower question: whether a general-purpose LLM can estimate a withheld numerical measurement under controlled information conditions, with a conventional baseline and independent scoring. It does not propose a new atmospheric-dispersion model. The intended contribution is a transparent, controlled evaluation under sparse-monitor conditions, not a replacement for regulatory monitors or a public-health warning. Any potential benefit for communities with sparse monitoring must be demonstrated by the results and reported with the method's limitations.

### Data sources and roles

| Source | Role in this study | Important limitation |
|---|---|---|
| EPA AQS daily PM2.5 (88101) | Reference site-day measurements and neighboring-monitor inputs (U.S. EPA, 2026) | Multiple POC records require a documented study aggregation; not every monitor is a primary monitor |
| NOAA HMS smoke product | Daily light/medium/heavy smoke-plume context (NOAA OSPO, 2026; Liu et al., 2024) | Satellite smoke aloft is not proof of surface-level PM2.5 |
| NOAA ISD | Temperature, dew point, wind, and precipitation context (NOAA NCEI, 2026) | Nearest qualifying station may be some distance from the target |
| NIFC / agency fire-incident records | Support episode identification and source review (NIFC, 2026) | Fire perimeters alone do not prove smoke reached a monitor |
| LLM-generated estimates | The single structured AI-generated dataset required by the theme | Outputs require strict parsing, provenance, contamination, repeat-stability, and error checks |

---

## 2. Data Dictionary
*Target length: no more than two pages. This describes the analysis-ready AI-generated dataset, not the raw response ledger.*

The export is one row per unique `target_id`, where each target represents one physical AQS site/date pair. The exporter verifies that no site/date appears under two target IDs. The five conditions are stored as separate column groups so the submission remains one AI-generated dataset rather than five unrelated files.

### Target metadata

| Field | Type / format | Definition | Example (working placeholder; replace from final export) |
|---|---|---|
| `target_id` | Text identifier | Unique identifier for one physical monitoring-site/date target  | `T0001` (placeholder only) |
| `site` | Text / AQS site identifier | EPA AQS site code for the target monitor  | [AQS site code from final export] |
| `site_name` | Text | Human-readable AQS monitoring-site name  | [exact AQS site name from final export] |
| `state` | Two-letter text | State containing the target site  | `CA` (format example only) |
| `region` | Text category | Project-defined geographic region; the primary population is the West  | `West` |
| `lat` | Decimal degrees | Target latitude  | [final latitude] |
| `lon` | Decimal degrees | Target longitude  | [final longitude] |
| `date` | ISO date, YYYY-MM-DD | Local-standard-time date represented by the site-day  | `YYYY-MM-DD` (format example only) |

### Five condition groups

Each condition has the same five fields. The condition prefix is one of `arm_a`, `arm_n`, `arm_n_masked`, `arm_b`, or `arm_b_masked`.

| Field pattern | Type / format | Definition | Example (working placeholder; replace from final export) |
|---|---|---|
| `{arm}_estimate_ug_m3` | Numeric, µg/m³; missing if unavailable | Official analysis estimate: median of valid repeats when at least two of three parse; otherwise unavailable  | [final model estimate, µg/m³] |
| `{arm}_n_valid_repeats` | Integer, 0–3 | Number of valid numeric responses for that target-condition cell  | `0` to `3` |
| `{arm}_valid_repeat_min_ug_m3` | Numeric, µg/m³ | Minimum of the valid repeat values; missing if none parse  | [minimum valid repeat, µg/m³] |
| `{arm}_valid_repeat_max_ug_m3` | Numeric, µg/m³ | Maximum of the valid repeat values; missing if none parse  | [maximum valid repeat, µg/m³] |
| `{arm}_prompt_sha256` | 64-character SHA-256 hash, or a delimited set if prompt versions differ | Cryptographic fingerprint of the exact prompt text used for this target-condition  | [64-character SHA-256 from final prompt] |

### Provenance and interpretation fields

| Field | Type / format | Definition | Example (working placeholder; replace from final export) |
|---|---|---|
| `dataset_status` | Text category | Labels the export as confirmatory competition data, engineering pilot, or synthetic fixture; only an approved confirmatory export is eligible for submission  | `CONFIRMATORY_COMPETITION_DATASET` (only after approval) |
| `returned_model` | Text | Model identifier returned by the provider; the pipeline requires it to match the requested model  | [exact returned model ID from run manifest] |
| `estimate_rule` | Text | States the repeat aggregation rule used for every condition  | `median of valid repeats when >= 2 parse; otherwise unavailable` |

**Condition definitions**

- `arm_a`: target site identity and date only; no neighboring measurements or environmental context.
- `arm_n`: named neighboring EPA sites, their same-day PM2.5 summaries, and distances.
- `arm_n_masked`: the same neighbor values and distances with identifying place/date labels masked.
- `arm_b`: named neighbors plus NOAA HMS smoke category and qualifying weather context.
- `arm_b_masked`: the same richer environmental information with identifying labels masked.

The separate raw-response ledger retains each individual request, repeat, response, parse outcome, and transport/provenance record. The AI-generated analysis-ready file does **not** include the withheld target reference, IDW prediction, contextual-regression prediction, scoring key, or adjudication labels. Those remain separate so they cannot leak into the model input or be mistaken for AI-generated values. All examples in this working dictionary are placeholders until replaced with literal examples from the approved final export; no mock or development values may remain in the submitted dictionary.

---

## 3. Methods
*Target length: one page. Exact settings are frozen only after partner approval.*

### Study design and reference data

The study is a blinded, paired reconstruction experiment. For each selected target site-day, the target's AQS PM2.5 reference value is withheld from the model. The reference is calculated as the median of retained POC-level 24-hour averages at the target site/date, using the same documented rule throughout. The project does not call this an official EPA combined site record. The EPA 88101 method-code inventory and target-plus-neighbor instrument audit must be complete before the confirmatory frame is frozen; unknown method codes stop the audit.

### Neighbor and environmental context

The current working neighbor design selects up to five nearest other EPA sites, excludes neighbors closer than 10 km, and requires at least three qualifying neighbors. The active candidate maximum radius is 150 km, but the final choice must be made jointly after comparing 50, 100, 150, and 200 km on development data and checking family counts. IDW uses inverse-square distance weights. A qualifying weather station must be within 50 km and provide at least 18 hours of data for the local-standard-time day. HMS medium/heavy plume categories are used as contextual evidence; they are not treated as ground truth.

### AI conditions and generation

The five conditions listed in the Data Dictionary isolate the effects of target identifiers, named versus masked neighbor context, and the addition of smoke/weather information. Each target-condition cell receives three separate generations. The exact prompt text and SHA-256 hash are preserved. The planned primary generator is Claude Opus 5.5; the exact API settings, budget, and model identity checks remain subject to the approved frozen plan. No live confirmatory Opus outputs have been generated as of this draft. The model receives no browsing, retrieval, or code-execution tools.

### Baselines, outcomes, and safeguards

The primary contrast is the context-rich `arm_b` estimate versus IDW on smoke-supported 35.5-threshold-high site-days. The shared-input comparison `arm_n_masked` versus IDW is reported separately. The contextual regression comparator is exploratory because it compresses the individual neighbor values and bearings supplied to the AI condition; it is not a fully matched information comparison.

The main outcome is the missed-high rate. The scorecard also reports false alarms on below-threshold smoke-supported days, missing-answer scenarios, low-day coverage, threshold calibration, and continuous-error measures. A site-day estimate is available only when at least two of three repeats parse; otherwise it is unavailable. An unavailable high-day answer counts as a miss. Families of related smoke episodes, not individual site-days or repeated model responses, are the confirmatory inference units. This avoids treating nested or correlated observations as independent replicates (Hurlbert, 1984; Aarts et al., 2014). The analysis must meet its pre-specified minimum-family and discordance guards before a generalization claim is made.

### Integrity and limitations

The pipeline checks the complete target × condition × repeat grid, prompt hashes, model identity, parse flags, raw response provenance, and agreement with the trusted input table. Synthetic fixtures and engineering runs are never labeled submission data. A 500-row export safeguard counts unique site-days, not repeats or conditions. HMS is a satellite plume product and can include smoke aloft; episode review therefore requires ground-level evidence and checks for alternative sources. The model's training data may include some historical study years, so a memorization probe and masked-prompt sensitivity are required. Large neighbor radii are interpreted as sparse-network reconstruction, not local interpolation.

---

## 4. Results
**Reserved.** No live confirmatory AI dataset exists as of December 14, 2026. Do not insert mock, synthetic, or development-pilot values as confirmatory results. Populate this section only after the approved generation, independent scoring, and validation are complete.

Required final exhibits:
1. Primary family-weighted missed-high comparison, AI versus IDW, with the pre-specified uncertainty bound.
2. Per-family results and leave-one-family-out sensitivity.
3. Shared-input comparison (`arm_n_masked` versus IDW).
4. False-alarm price and missing-answer bounds.
5. Repeat stability and strict-JSON / model-identity reliability.
6. Performance by nearest-neighbor distance band and AQI concentration category.
7. At least one source-verified case study, with the reference, inputs, predictions, and limitations.

## 5. Conclusions
**Reserved until real results exist.** Conclusions must answer the research question, distinguish descriptive finite-frame findings from generalization, report null or unfavorable results honestly, and state whether the pre-specified guards passed. Do not describe an estimate as a validated public-health warning.

## 6. Next Steps
*Provisional scientific next steps. Revise these after the confirmatory results are known; do not present them as findings.*

1. **Independent replication:** If the primary study identifies a reliable signal, test the frozen approach on a separate post-training-cutoff smoke period with independently quality-assured surface measurements. Treat this as a new, separately documented study, not as proof that the original model could not have memorized older data.
2. **Geographic generalization:** Evaluate whether the findings hold in additional regions and monitoring-network configurations. The current Western U.S. frame does not establish performance nationally.
3. **Monitoring-network sensitivity:** Examine how prediction error changes with actual nearest-monitor distance, neighbor count, and monitor-method composition. Identify where the approach fails rather than assuming a larger radius always improves coverage.
4. **Alternative-source discrimination:** Extend the episode review and sensitivity analysis to mixed-source days, including dust, fireworks, prescribed burns, and non-wildfire pollution. Do not label mixed events as wildfire-only without supporting evidence.
5. **Uncertainty and missingness:** Improve uncertainty communication and evaluate whether repeated AI outputs provide useful stability information. A numeric estimate without a defensible uncertainty statement should not be used for exposure decisions.
6. **Responsible application:** If future evidence supports it, investigate whether AI estimates could help prioritize temporary monitoring or data-quality review in sparse-network areas. The model must not replace regulatory monitors, issue health alerts, or provide individual medical advice.
7. **Negative-result pathway:** If the model does not improve on the baseline, document the conditions and error patterns where it fails, and recommend against deployment for those conditions.

The final Next Steps page must distinguish measured findings, proposed follow-up research, and speculative applications.

## 7. Appendix
Planned appendix contents:
- Source-data inventory, retrieval dates, file hashes, and licenses.
- AQS 88101 cleaning and POC aggregation rules.
- NOAA HMS and weather extraction rules.
- Candidate-episode review protocol and final adjudicated family registry.
- Sampling design, inclusion probabilities, and neighbor-radius sensitivity.
- Exact prompts, prompt hashes, model settings, and generation manifest.
- Raw response ledger and strict parser / validation logs.
- Statistical analysis plan, scoring definitions, missingness scenarios, and reproducibility instructions.
- API budget and model memorization-probe report.

## 8. Citations for ideas, images, graphics, and borrowed material
Every borrowed idea, data source, map layer, image, icon, font, and graphic must be cited at the point of use. Prefer original charts generated from project data. Do not reuse another team's poster graphic or portfolio text. Any externally sourced image must have a documented license and attribution.

## 9. Student Copyright Checklist
**To complete before submission.** Confirm ownership or permission for every photograph, icon, map layer, font, figure, and quotation; cite public datasets; retain license records; and remove any third-party visual whose reuse permission is unclear.

## 10. Photo/Film/Video Consent Forms
**To complete if applicable.** No identifiable person should appear in project photographs or video without the required signed consent. If no identifiable person is shown, mark the form according to the official guide rather than inventing a signature.

## 11. Bibliography
*Working APA-style bibliography. Verify final metadata and retain only sources cited in the submitted portfolio. This list deliberately includes peer-reviewed research, government datasets/technical documents, and official competition materials to satisfy the guide's requirement for at least three resource types.*

Aarts, E., Verhage, M., Veenvliet, J. V., Dolan, C. V., & van der Sluis, S. (2014). A solution to dependency: Using multilevel analysis to accommodate nested data. *Nature Neuroscience, 17*, 491-496. https://doi.org/10.1038/nn.3648

Burke, M., Childs, M. L., de la Cuesta, B., Qiu, M., Li, J., Gould, C. F., Heft-Neal, S., & Wara, M. (2023). The contribution of wildfire to PM2.5 trends in the USA. *Nature, 622*, 761-766. https://doi.org/10.1038/s41586-023-06522-6

Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. *Ecological Monographs, 54*(2), 187-211. https://doi.org/10.2307/1942661

Karimzadeh, M., Wang, Z., & Crooks, J. L. (2025). Performance and generalizability impacts of incorporating location encoders into deep learning for dynamic PM2.5 estimation. *GIScience & Remote Sensing, 62*. https://doi.org/10.1080/15481603.2025.2594797

Li, Z., Chen, T., & Xu, Y. (2026). AirGPT: Spatio-temporal large language model for air quality prediction. *Information Fusion*. https://doi.org/10.1016/j.inffus.2025.103730

Liu, T., Panday, F. M., Caine, M. C., Kelp, M., Pendergrass, D. C., Mickley, L. J., Ellicott, E. A., Marlier, M. E., Ahmadov, R., & James, E. P. (2024). Is the smoke aloft? Caveats regarding the use of the Hazard Mapping System (HMS) smoke product as a proxy for surface smoke presence across the United States. *International Journal of Wildland Fire, 33*, WF23148. https://doi.org/10.1071/WF23148

McGuire, B. A., Pierce, J. R., Ford, B., Magzamen, S., Ahmadov, R., James, E., et al. (2026). Wildfire smoke along Colorado's Front Range in 2020: An evaluation of PM2.5 monitor spacing and smoke forecasts. *Journal of Geophysical Research: Atmospheres, 131*, e2026JD046306. https://doi.org/10.1029/2026JD046306

Raffuse, S., O'Neill, S., & Schmidt, R. (2024). A model for rapid PM2.5 exposure estimates in wildfire conditions using routinely available data: rapidfire v0.1.3. *Geoscientific Model Development, 17*, 381-397. https://doi.org/10.5194/gmd-17-381-2024

Schollaert, C., Connolly, R., Cushing, L., Jerrett, M., Liu, T., & Marlier, M. (2025). Air quality impacts of the January 2025 Los Angeles wildfires: Insights from public data sources. *Environmental Science & Technology Letters, 12*(8), 911-917. https://doi.org/10.1021/acs.estlett.5c00486

Shingleton, J., & Basiri, A. (2026). Applying and adapting established frameworks for geospatial data quality to evaluate Generative AI in geographic information tasks. *Journal of Location Based Services, 20*(1-2), 3-23. https://doi.org/10.1080/17489725.2025.2594193

Song, J., Ma, C., & Ran, M. (2025). AirGPT: Pioneering the convergence of conversational AI with atmospheric science. *npj Climate and Atmospheric Science, 8*, 179. https://doi.org/10.1038/s41612-025-01070-4

U.S. Environmental Protection Agency. (2024). *Final reconsideration of the national ambient air quality standards for particulate matter*. https://www.epa.gov/system/files/documents/2024-04/2024-pm-naaqs-fr-published.pdf

U.S. Environmental Protection Agency. (2026). *Air Quality System (AQS) and AirData*. https://www.epa.gov/aqs ; https://www.epa.gov/outdoor-air-quality-data

National Oceanic and Atmospheric Administration, Office of Satellite and Product Operations. (2026). *Hazard Mapping System (HMS) fire and smoke products*. https://www.ospo.noaa.gov/products/land/hms.html

National Oceanic and Atmospheric Administration, National Centers for Environmental Information. (2026). *Integrated Surface Database (ISD)*. https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database

National Interagency Fire Center. (2026). *Wildland fire interagency geospatial services*. https://data-nifc.opendata.arcgis.com/

Technology Student Association. (2026). *High School Competitive Events Guide for the 2027 and 2028 National TSA Conferences: Data Science and Analytics* (pp. 147-153). https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf

Technology Student Association. (2026). *Themes and problems: High school Data Science and Analytics*. https://tsaweb.org/competitions/themes-and-problems

## 12. Resources and AI Reflection
*Maximum four pages under the event guide. This draft is not the final reflection.*

### Working reflection narrative (transfer into the official TSA form)

**AI systems and roles.** ChatGPT GPT-6.2 has been used as a research and writing assistant for literature discovery, source retrieval, repository inspection, research planning, and portfolio drafting. Its outputs are treated as leads or drafts, not as evidence. The team must inspect primary sources, verify numerical claims against the source data, and independently decide which methods and interpretations to accept. Claude Opus 5.5 is the planned primary generator for the numerical AI dataset; it has not produced live confirmatory estimates as of December 14, 2026.

**How AI shaped the work.** AI assistance helped organize the research question, identify relevant publications and agency records, audit repository consistency, and draft documentation. The team retained human control over the scientific question, eligibility rules, sampling design, protocol approval, episode decisions, reference-data integrity, interpretation, and final submission. The AI-only episode evidence dossier is sealed until both partner review files are independently completed; it is not counted as a human review and cannot replace either partner's judgment.

**Verification and limitations.** A general-purpose language model can produce plausible but incorrect numeric estimates, invent or misstate sources, confuse smoke aloft with surface smoke, memorize historical measurements, respond inconsistently to repeated prompts, and hide uncertainty behind precise-looking values. Planned safeguards include a withheld target measurement, separate reference/scoring files, masked and unmasked prompt conditions, three planned generations per target-condition, exact model-identity checks, strict structured-output validation, a pre-generation memorization probe, an IDW comparator, independent episode-source review, and reporting of false alarms, missing answers, repeat variability, and limitations. These safeguards must be completed and reported from actual logs; they must not be described as successful until tested.

**Ethical decisions.** The generated estimates are research outputs, not regulatory measurements, medical advice, or public-health alerts. The project will not recommend that communities ignore official air-quality guidance or replace monitoring stations with model estimates. Potential relevance to rural and sparsely monitored communities will be discussed as a possible future application only if results support it. The team will avoid claims about individual exposure or health outcomes that were not measured.

**Current factual status.** No live Opus smoke test, memorization probe, development generation, or confirmatory generation has been completed as of December 14, 2026. No AI accuracy result exists. The exact provider logs, model ID, API settings, prompts, hashes, retries, and output files must be added after the approved generation. Any other AI or non-AI tool used by either partner must be added to the official form with its actual role and dates. This narrative is a working draft, not a substitute for the official TSA Resources and AI Reflection form.
