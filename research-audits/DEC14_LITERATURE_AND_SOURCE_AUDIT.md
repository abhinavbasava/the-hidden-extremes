# The Hidden Extremes — December 14 research and evidence update

**Status:** Research synthesis and portfolio support. No protocol changes are authorized by this document. No live AI estimates are reported here.

## Executive findings

1. **Do not claim this is the first LLM application to air quality.** AirGPT (2025, 2026), Neuro-Air (2026), and a 2026 transformer/kriging/LLM pipeline are already published. The defensible contribution is narrower: a controlled, pre-specified evaluation of a general-purpose LLM estimating withheld daily PM2.5 site-day values under five information conditions, compared with IDW, with masking, repeat stability, a memorization probe, and family-level inference.
2. **HMS is contextual evidence, not ground truth.** Liu et al. (2024) found that light-plume inclusion can substantially overstate smoke days; medium/heavy plumes align more closely with near-surface smoke in the Pacific and Mountain regions. The current medium/heavy rule is defensible, but it does not remove the need for monitor-level episode review.
3. **The radius decision is now a scientific question, not a code setting.** McGuire et al. (2026) found that for regional-fire smoke along Colorado's Front Range, monitor correlation declined beyond roughly 8 km. Our four-radius development analysis has median nearest-neighbor distances of about 19–28 km, so the project must be described as sparse-network reconstruction, not local interpolation.
4. **A 500-row table is not 500 independent observations.** The current safeguard counts 500 distinct physical site-days. Statistical inference remains at the adjudicated smoke-family level, and repeated model responses are nested observations.
5. **Portfolio and poster completeness are the largest competition gaps.** Existing benchmark work provides useful state-winner and national Top-24 examples, but the actual 2026 national top-three portfolio PDFs have not been recovered. Do not label state winners or Top-24 projects as national podium winners.

## 1. Competition rules and winning-work benchmark

### Official 2027–2028 event requirements

The National TSA 2027–2028 High School Competitive Events Guide, Data Science & Analytics, requires:
- A topic connected to the annual theme.
- Collection or compilation of data from various sources.
- A data source with at least 500 rows.
- One AI-generated dataset related to Climate and Environmental Sustainability, provided in a structured format such as CSV, XLSX, or JSON, with the AI tool, model (if available), and prompts/queries cited.
- A Resources and AI Reflection form (maximum four pages).

The 500-row sentence is unchanged in the 2023–2024 and 2025–2026 DSA guides, both of which predate the current AI-generated-dataset theme. The exact file to which the 500-row threshold applies and whether rows must be unique remain undefined in the text reviewed. National TSA and NCTSA clarification requests are outstanding. The project's conservative rule remains 500 **distinct physical target site-days**, not 500 prompts or repeat outputs.

### Competition scoring and delivery

The current guide's DSA scoring is:
- Portfolio: 80 points, used in the top-24 advancement stage.
- Digital poster: 70 points, used in the top-12 advancement stage.
- On-site semifinal: 80 points, a two-hour challenge.
- Total: 230 points.

The poster stage includes a six-minute oral presentation, with setup/removal time controlled by the guide. The semifinal requires a 250-word synopsis and visualization. A separate slide deck is not a substitute for the scored one-page digital poster.

### National placement evidence

The official 2026 results portal records the high-school DSA top ten as:
1. Lambert High School (Georgia)
2. Harmony School of Innovation – Fort Worth (Texas)
3. Ronald Wilson Reagan High School (North Carolina)
4. Central Academy of Technology and Arts (North Carolina)
5. Middleton High School (Florida)
6. Parkview High School (Georgia)
7. State College Area High School 11/12 Team 1 (Pennsylvania)
8. Mountain Vista High School (Colorado)
9. Bergen County Technical School (New Jersey)
10. State College Area High School 11/12 Team 2 (Pennsylvania)

The actual national top-three portfolio PDFs/posters are not in the current reference collection. Accessible full-artifact benchmarks include a 2026 national Top-24 portfolio (Lucas Weatherwax), a 2026 Washington state first-place portfolio/poster (Bothell), a 2025 Washington state first-place portfolio (Eastlake), and earlier state-level examples. These are valuable design references, but they must not be represented as the national podium submissions.

### What to learn from the accessible portfolios

- **Data overview first:** Bothell's portfolio explicitly inventories data sources and explains how the sources connect to the research question. Our opening page should make the research question, target measurement, and source roles understandable without reading the code.
- **Data dictionary as a real audit tool:** the strongest examples explain fields, units, formats, and how derived fields are calculated. Our dictionary must match the exact final CSV schema, not a mock or an earlier schema.
- **Methods should be reproducible:** state the filtering, joins, missing-value rules, and validation checks. Use a single diagram to show the target being withheld, the five prompt conditions, and the scoring comparison.
- **Do not copy dense poster layouts:** the Bothell poster is organized in columns but has dense text. Our poster should use one dominant result figure, a small method diagram, readable labels, and a short limitations/impact panel.
- **A long portfolio is not automatically a better portfolio:** the 2025 Eastlake artifact is lengthy. Follow the official page limits and use appendices only where the guide permits them.
- **Real results and a coherent story matter more than another large code feature:** a polished framework without confirmatory results cannot earn the results/supporting-information credit.
- **Semifinal practice is not optional:** the 80-point semifinal is approximately 35% of all DSA points. Start timed practice before the portfolio is perfect.

## 2. Literature review: what changes the design

### A. Smoke detection and ground truth

**Liu et al. (2024), “Is the smoke aloft? Caveats regarding the use of the Hazard Mapping System (HMS) smoke product as a proxy for surface smoke presence across the United States.”** The authors compare HMS with airport observations, EPA monitors, and near-surface estimates for 2010–2021. They find that including light smoke plumes can overstate smoke days; medium/heavy plumes better reflect surface smoke in the Pacific and Mountain regions and Alaska.  
**Design implication:** retain the medium/heavy rule, but do not let an HMS polygon alone decide an episode. Human review must verify surface-level evidence and competing sources.

### B. Monitor spacing and spatial heterogeneity

**McGuire et al. (2026), “Wildfire Smoke Along Colorado's Front Range in 2020: An Evaluation of PM2.5 Monitor Spacing and Smoke Forecasts.”** The study uses regulatory and PurpleAir observations and HRRR-Smoke. It reports that concentrations can differ significantly from the nearest regulatory monitor during smoke; correlation for regional-fire smoke declines when monitors are more than approximately 8 km apart, while long-range transported smoke is more predictable.  
**Design implication:** our 50/100/150/200 km radius experiment is not a search for the optimal local interpolation radius. It evaluates a sparse-network reconstruction problem. Report nearest-neighbor distance bands and be explicit about the limitation. Do not imply that a 150–200 km neighbor can represent a localized plume without uncertainty.

### C. Established exposure-estimation methods

**Raffuse, O'Neill, and Schmidt (2024), rapidfire v0.1.3.** This peer-reviewed workflow combines official air-quality monitoring, satellite observations, meteorological modeling, operational smoke modeling, and low-cost sensor networks using random-forest regression. It produces ground-level 24-hour particulate estimates for California wildfire events and compares them with independent filter-based measurements.  
**Design implication:** cite rapidfire as a relevant multi-source exposure-estimation benchmark. It shows that strong wildfire PM2.5 reconstruction normally depends on multiple measured inputs and independent validation. Our study is narrower and should not claim to outperform this specialized pipeline.

**Karimzadeh, Wang, and Crooks (2025), “Performance and generalizability impacts of incorporating location encoders into deep learning for dynamic PM2.5 estimation.”** The study compares no geolocation, raw coordinates, and pretrained location encoders for daily PM2.5 estimation. Raw coordinates can improve within-region performance but may hurt out-of-region generalization; pretrained location encoders can improve both.  
**Design implication:** the named-versus-masked prompt conditions are relevant to geographic-identifier sensitivity, but they are not equivalent to trained location encoders. Avoid conflating them.

### D. LLMs and air-quality research

**Song, Ma, and Ran (2025), “AirGPT: pioneering the convergence of conversational AI with atmospheric science.”** AirGPT combines a conversational model with curated atmospheric-science literature and specialized data-analysis capabilities. The paper highlights limitations of standard LLMs in domain-specific environmental analysis.  
**Design implication:** do not claim that this project is the first to combine an LLM and air quality. Our task is a controlled numerical reconstruction benchmark, not a conversational air-quality assistant.

**Li, Chen, and Xu (2026), “AirGPT: Spatio-temporal large language model for air quality prediction.”** This framework adds a specialized spatiotemporal encoder and instruction-tuning for air-quality prediction. It is not a plain general-purpose LLM receiving a fixed prompt and returning one numeric site-day estimate.  
**Design implication:** position it as adjacent LLM forecasting work. Clearly distinguish our controlled general-purpose-model evaluation from a custom spatiotemporal architecture.

**Ma et al. (2026), “Multi-agent AI for end-to-end air quality analysis and decision support.”** Neuro-Air uses specialized agents, data retrieval, and code execution across 317 real-world cases; the paper reports 88.4% pooled accuracy on a 90-task programmatically verified subset and explicitly identifies tasks requiring human judgment.  
**Design implication:** the value of AI should be tied to verifiable intermediate data and human oversight. Our model is intentionally not given browsing or code tools, so its information boundary is explicit.

**Kow and Kow (2026), “An energy-efficient regional PM2.5 early-warning pipeline integrating transformer forecasting, residual Kriging, and LLM-based health advisory.”** This recent paper combines a transformer forecasting model, residual kriging, and an LLM advisory layer.  
**Design implication:** it is an adjacent integrated forecasting/communication pipeline, not a direct benchmark for a general-purpose LLM's point estimate. It reinforces the need to distinguish numeric prediction from language-based explanation.

**Shingleton and Basiri (2026), “Applying and adapting established frameworks for geospatial data quality to evaluate Generative AI in geographic information tasks.”** The authors assess LLM-generated geospatial information for completeness, accuracy, precision, and consistency, and discuss hallucination and spatial-representation limits.  
**Design implication:** evaluate the AI output as data, not as prose. Record numeric accuracy, repeat consistency, missingness, calibration, provenance, and geographic/identifier sensitivity.

### E. Why the problem matters

**Burke et al. (2023), “The contribution of wildfire to PM2.5 trends in the USA.”** The authors estimate that wildfire smoke has influenced annual PM2.5 trends in nearly three-quarters of contiguous U.S. states since at least 2016 and eroded a portion of prior air-quality progress.  
**Design implication:** the environmental and public-health relevance is real, but our project does not estimate health outcomes or claim to quantify exposure for an individual.

**Schollaert et al. (2025), “Air Quality Impacts of the January 2025 Los Angeles Wildfires: Insights from Public Data Sources.”** This study triangulates regulatory monitors, PurpleAir, satellite products, HMS, and meteorology. It documents that the first Palisades plume detections on January 7 were over the Pacific and did not impact regulatory stations, while January 8–9 had the strongest ground-level PM2.5 impacts.  
**Design implication:** it is an excellent example of why plume overlap alone is insufficient and why episode boundaries must be checked against ground measurements.

### F. Statistical design

**Hurlbert (1984)** explains pseudoreplication in ecological field experiments. **Aarts et al. (2014)** explain multilevel methods for nested observations.  
**Design implication:** 500 rows, 3 repeats, and 5 conditions do not mean 500 independent events. The study must report physical site-days, target-condition cells, raw responses, and adjudicated smoke families separately.

## 3. Source-data inventory and audit rules

| Dataset / source | Intended use | Required audit |
|---|---|---|
| EPA AQS daily PM2.5 parameter 88101 | Reference target and same-day neighbor measurements | Parameter/method codes, POC aggregation, missingness, units, site identity, date |
| NOAA HMS daily smoke polygons | Medium/heavy plume context | Density class, date, spatial overlap, cloud/data gaps; never equate plume with surface PM2.5 |
| NOAA ISD hourly weather | Temperature, dew point, wind direction/speed, precipitation | Station distance, hourly coverage, local-standard-time alignment |
| NIFC WFIGS / agency fire records | Candidate fire-source and incident context | Incident dates, locations, perimeters, source overlap; perimeters alone do not prove surface smoke |
| Human episode-review sources | Determine keep/exclude/merge and family assignment | Two distinct sources for every retained/merged Western candidate; alternative sources; boundary checks |

**Reference aggregation.** The study-defined target is the median of retained POC-level 24-hour averages at one AQS site/date. POC 1 is not assumed to be the primary monitor. This is not claimed to be EPA's official combined site record. Target and selected-neighbor instrument methods must both be audited; unknown historical method codes stop the audit.

**Missingness and repeat rule.** Each target-condition cell has three generations. The estimate is the median of valid numeric repeats if at least two parse; otherwise it is unavailable. An unavailable high-day answer counts as a miss. Low-day missingness is reported with explicit quiet/alarm bounds rather than hidden by deletion.

**IDW ceiling.** With nonnegative inverse-distance weights normalized to sum to one, IDW is a weighted average of neighbor values and cannot exceed the maximum neighbor value. The project therefore reports a ceiling diagnostic separating target days where every neighbor is below 35.5 µg/m³ from days where at least one neighbor is at or above the threshold. This is a mathematical property of the baseline, not a performance result.

## 4. Four-radius development evidence

The 2018–2020 development-only comparison uses the same neighbor rule (five nearest other sites, 10 km minimum, at least three neighbors, IDW power 2). The three pairwise runs (50/100, 100/150, 150/200 km) all exited successfully and were cross-checked against the context builder on random site-days.

| Maximum radius | West site-days eligible | Coverage | Smoke-supported 35.5-threshold-high site-days | IDW miss rate | IDW false-alarm rate | Median nearest neighbor on smoke-high targets |
|---:|---:|---:|---:|---:|---:|---:|
| 50 km | 99,241 | 44.0% | 1,045 | 14.1% | 3.1% | 19.1 km |
| 100 km | 158,343 | 70.3% | 1,979 | 16.2% | 4.7% | 24.7 km |
| 150 km | 183,599 | 81.5% | 2,358 | 16.9% | 5.2% | 26.5 km |
| 200 km | 209,059 | 92.8% | 2,586 | 17.0% | 5.1% | 27.6 km |

Interpretation:
- 50 to 100 km nearly doubles the number of smoke-supported high site-days.
- Wider radii add more eligible site-days, but they also admit harder sites; the IDW miss rate changes only modestly across the full frame.
- The median nearest-neighbor distance barely changes with the maximum radius. The radius mostly determines which sparse sites enter, not how close the typical nearest monitor is.
- At 150 km, the pre-review sizing estimate was 17 families; at 200 km it was 22. Both are preliminary and require updated sizing at 50/100 km and final human review.
- Do not choose a radius only to clear the minimum-family guard. Choose the smallest defensible radius that matches the research question, preserves coverage, and has sufficient adjudicated families.

## 5. Competitive differentiation and what to emphasize

**Do not sell “AI beats IDW” before results.** The strongest story is: a general-purpose LLM is tested under controlled information conditions against a transparent interpolation baseline, with the target withheld and the output audited as data.

The poster's one-sentence hook should be: **“When a monitor records a dangerous local PM2.5 peak but nearby monitors read lower, can a general-purpose AI reconstruct the missing value—and how often does it fail?”**

The poster should show:
1. A simple map/diagram of a withheld target and its five nearest monitors.
2. The five prompt conditions, with one clear visual explanation of what information changes.
3. The primary AI-versus-IDW result and its uncertainty, once available.
4. The false-alarm price and ceiling diagnostic, not only missed-high rate.
5. One source-verified case study showing target, neighbors, smoke/weather context, and model estimates.
6. A compact limitations/ethics panel explaining HMS, sparse-network distance, training-data contamination, and why the result is not a health warning.

Avoid adding kriging, extra models, or an optional supplement to the main poster unless the confirmatory result requires it. The existing code and design are already complex; the competition advantage now comes from real evidence, clear visuals, and a practiced explanation.

## 6. Current execution status as of December 14

- PR #11 (v18.3 main repair) has a successful complete release-gate run, including unit tests, self-tests, and full synthetic end-to-end checks. It remains subject to both partners' approval of the confirmatory-mode reliability-gate change; do not merge without that approval.
- PR #10 is an open draft containing the 500-row rules audit. It changes documentation only.
- PR #7 is an open draft containing reduced-disclosure reviewer packets. Both partners must agree to the packet format; the packets must be tested with synthetic completed reviews before real review begins.
- The candidate review roster contains 56 candidates: 52 substantive Western candidates and four Southeast scope-only exclusions. Both partner review files remain blank.
- An AI-only first-pass review is being kept separate from the partner review files. Do not reveal or merge it into either partner's file until both independent reviews are locked.
- The four-radius development table exists. Family counts at 50/100 km, the target-plus-neighbor method audit, and authoritative date-ranged primary-monitor periods remain open.
- The protocol remains not approved. There are no live Opus smoke-test results, memorization-probe results, development AI outputs, or confirmatory AI results.
- There is no final portfolio PDF, one-page poster PDF, or completed six-minute talk.

## 7. Bibliography and research links

### Peer-reviewed research
1. Liu, T., Panday, F. M., Caine, M. C., Kelp, M., Pendergrass, D. C., Mickley, L. J., Ellicott, E. A., Marlier, M. E., Ahmadov, R., & James, E. P. (2024). Is the smoke aloft? Caveats regarding the use of the Hazard Mapping System (HMS) smoke product as a proxy for surface smoke presence across the United States. *International Journal of Wildland Fire, 33*, WF23148. https://doi.org/10.1071/WF23148
2. McGuire, B. A., Pierce, J. R., Ford, B., Magzamen, S., Ahmadov, R., James, E., et al. (2026). Wildfire smoke along Colorado's Front Range in 2020: An evaluation of PM2.5 monitor spacing and smoke forecasts. *Journal of Geophysical Research: Atmospheres, 131*, e2026JD046306. https://doi.org/10.1029/2026JD046306
3. Raffuse, S., O'Neill, S., & Schmidt, R. (2024). A model for rapid PM2.5 exposure estimates in wildfire conditions using routinely available data: rapidfire v0.1.3. *Geoscientific Model Development, 17*, 381–397. https://doi.org/10.5194/gmd-17-381-2024
4. Burke, M., Childs, M. L., de la Cuesta, B., Qiu, M., Li, J., Gould, C. F., Heft-Neal, S., & Wara, M. (2023). The contribution of wildfire to PM2.5 trends in the USA. *Nature, 622*, 761–766. https://doi.org/10.1038/s41586-023-06522-6
5. Karimzadeh, M., Wang, Z., & Crooks, J. L. (2025). Performance and generalizability impacts of incorporating location encoders into deep learning for dynamic PM2.5 estimation. *GIScience & Remote Sensing, 62*. https://doi.org/10.1080/15481603.2025.2594797
6. Song, J., Ma, C., & Ran, M. (2025). AirGPT: Pioneering the convergence of conversational AI with atmospheric science. *npj Climate and Atmospheric Science, 8*, 179. https://doi.org/10.1038/s41612-025-01070-4
7. Li, Z., Chen, T., & Xu, Y. (2026). AirGPT: Spatio-temporal large language model for air quality prediction. *Information Fusion*. https://doi.org/10.1016/j.inffus.2025.103730
8. Ma, C., Ran, M., Song, J., et al. (2026). Multi-agent AI for end-to-end air quality analysis and decision support. *npj Clean Air, 2*, 59. https://doi.org/10.1038/s44407-026-00102-4
9. Shingleton, J., & Basiri, A. (2026). Applying and adapting established frameworks for geospatial data quality to evaluate Generative AI in geographic information tasks. *Journal of Location Based Services, 20*(1–2), 3–23. https://doi.org/10.1080/17489725.2025.2594193
10. Kow, P. E., & Kow, P. Y. (2026). An energy-efficient regional PM2.5 early-warning pipeline integrating transformer forecasting, residual Kriging, and LLM-based health advisory. *Results in Engineering, 32*, 112663. https://doi.org/10.1016/j.rineng.2026.112663
11. Schollaert, C., Connolly, R., Cushing, L., Jerrett, M., Liu, T., & Marlier, M. (2025). Air quality impacts of the January 2025 Los Angeles wildfires: Insights from public data sources. *Environmental Science & Technology Letters, 12*(8), 911–917. https://doi.org/10.1021/acs.estlett.5c00486
12. Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. *Ecological Monographs, 54*(2), 187–211. https://doi.org/10.2307/1942661
13. Aarts, E., Verhage, M., Veenvliet, J. V., Dolan, C. V., & van der Sluis, S. (2014). A solution to dependency: Using multilevel analysis to accommodate nested data. *Nature Neuroscience, 17*, 491–496. https://doi.org/10.1038/nn.3648

### Official data and rules
- National TSA, 2027–2028 High School Competitive Events Guide, Data Science & Analytics, pp. 147–152: https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf
- National TSA Themes and Problems: https://tsaweb.org/competitions/themes-and-problems
- EPA Air Quality System / AirData: https://www.epa.gov/aqs and https://www.epa.gov/outdoor-air-quality-data
- NOAA Hazard Mapping System: https://www.ospo.noaa.gov/products/land/hms.html
- NOAA Integrated Surface Database: https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database
- NIFC Wildland Fire Interagency Geospatial Services: https://data-nifc.opendata.arcgis.com/
- Washington Ecology Publication 25-02-002, 2021 wildfire smoke-flagged PM2.5 days: https://apps.ecology.wa.gov/publications/documents/2502002.pdf
- Idaho DEQ, 2021 Days Flagged as Exceptional Events for Wildfire Smoke Impacts: https://www2.deq.idaho.gov/admin/LEIA/api/document/download/23088
- Montana DEQ, July 11, 2021 wildfire smoke air-quality release: https://news.mt.gov/Department-of-Environmental-Quality/Air-Quality-in-Mineral%2C-Missoula%2C-Ravalli-and-Sanders-Counties-Expected-to-Reach-Unhealthy-Levels
- Great Basin Unified APCD, September 16, 2021 wildfire smoke impacts board packet: https://www.gbuapcd.org/Docs/District/GoverningBoard/BoardMeetings/2021/09_16_2021/20210916_BoardPacketUpdateItem4.pdf
- Northern Nevada Public Health, August 2021 Board of Health agenda packet: https://www.nnph.org/about-us/board-committees/district-board-of-health/2021/files/August-DBOH-Agenda-Packet.pdf
- Washington Smoke Blog, July 5, 2023 fireworks and wildfire smoke: https://wasmoke.blogspot.com/2023/07/fireworks-wildfire-smoke-and-hot-weather.html
- National Park Service, KNP Complex updates: https://www.nps.gov/seki/learn/news/knp-complex-update-9-14-2021.htm ; https://www.nps.gov/seki/learn/news/knp-complex-update-september-15-2021.htm ; https://www.nps.gov/seki/learn/news/knp-complex-update-september-28-2021.htm
- Official 2026 TSA placement portal: https://tsamembership.registermychapter.com/finalplacement/ntc2026
