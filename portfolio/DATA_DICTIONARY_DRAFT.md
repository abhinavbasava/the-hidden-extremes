# Data dictionary (draft for the portfolio, v13)

Two pages maximum in the portfolio. The AI-generated dataset is
`generations.csv` from `pilot/09_generate.py`: one row per target site-day x
information condition x repeat. EPA reference values live in a separate
scoring key and are never shown to the model. v12 trims this to the fields the
analysis reads; provenance fields are grouped in one row.

## AI-generated dataset (`generations.csv`)

| Field | Type | Units / values | Description |
|---|---|---|---|
| record_id | text | e.g. `C00017_arm_b_r2` | Target, condition and repeat |
| target_id | text | `P001`... (pilot), `C00001`... (confirmatory, random order) | The withheld site-day |
| site, site_name, state, region, lat, lon | text, number | EPA AQS code; decimal degrees | Where the withheld monitor is (masked conditions never see name, state, region or date) |
| date | date | YYYY-MM-DD | Local date of the daily mean |
| generation_condition | category | arm_a, arm_n, arm_n_masked, arm_b, arm_b_masked | Information the model received (see Methods) |
| repeat | integer | 1-3 | Independent request for the same prompt; the analysis uses the median of at least 2 valid repeats |
| ai_pm25_ug_m3 | number | µg/m³ | The model's estimate of the daily mean; blank if the answer did not parse |
| parse_ok | true/false | | True only for a JSON number at or above 0 (v12: "35" as text, true/false and prose do not count) |
| raw_response | text | | The model's full text answer, unedited (thinking blocks are not stored or parsed) |
| requested_model, returned_model | text | exact snapshot ID | The run stops if they differ (confirmatory) |
| Provenance | various | | provider, temperature (`omit` when the model accepts only its default), max_tokens, effort and thinking (v13: Anthropic `output_config.effort` and thinking mode, or `default` when not sent), request_index (randomized order), request_id, stop_reason (`max_tokens` on 1% or more of answers stops the postflight), input/output tokens (output includes any thinking), attempts, prompt_sha256, generated_at_utc, is_mock (true only in code tests). The run manifest also records the API version (`2023-06-01`) |

## Scoring key and comparisons (kept private)

| Field | Type | Units | Description |
|---|---|---|---|
| truth_pm25 | number | µg/m³ | Study-defined site-day summary: median of retained POC-level 24-hour averages at the withheld site; original unaligned T640/T640X methods excluded |
| baseline_idw | number | µg/m³ | Inverse-distance-weighted average of the same 3-5 neighbors the model saw |
| ctx_reg | number | µg/m³ | Contextual regression trained on 2018-2020 only (separate file) |
| det_flag | true/false | | Proposed secondary detector: does a class-balanced classifier call the day USG+? (separate file; only if adopted) |
| hms_plume | category | none, Light, Medium, Heavy | NOAA HMS smoke plume over the site; Medium or Heavy = smoke-supported |
| stratum | category | high/low x ceiling/open | Sampling cell; "ceiling" = every neighbor below 35.5 (a hidden extreme when the day is high) |
| family_id, episode_id | text | | Reviewed smoke event (family, the unit of analysis) and episode |
| population | category | primary, supplement | Never pooled; a site-day sits in one population only (v13) |
| adjudicated_wildfire | true/false | | Kept by both partners' review |
| N_cell, n_cell, design_weight | integer, number | | Site-days in the cell, site-days sampled, and N/n |
| n_neighbors, nearest_neighbor_km, weather_missing | integer, number, true/false | km | Context available that day |

Threshold: a 35.5-threshold-high site-day has a study-defined median of retained POC-level daily values at or above 35.5 µg/m³. This is the PM2.5 AQI concentration breakpoint associated with the start of the USG band, but this study median is not an official EPA site AQI classification or combined site data record.
