# Data dictionary (draft for the portfolio, v11)

Two pages maximum in the portfolio. The AI-generated dataset is
`generations.csv` from `pilot/09_generate.py`: one row per target site-day x
information condition x repeat. Reference values from EPA live in a separate
file and are never shown to the model.

## AI-generated dataset (`generations.csv`)

| Field | Type | Units / values | Description |
|---|---|---|---|
| record_id | text | e.g. `P001_arm_b_r2` | Target, condition and repeat |
| target_id | text | `P001`... (pilot), `C00001`... (confirmatory) | The withheld site-day |
| site | text | EPA AQS code `SS-CCC-NNNN` | Monitoring site whose value was withheld |
| site_name, state, region | text | West / Southeast | Location labels (not shown to masked conditions) |
| lat, lon | number | decimal degrees | Site coordinates |
| date | date | YYYY-MM-DD | Local date of the daily mean |
| generation_condition | category | arm_a, arm_n, arm_n_masked, arm_b, arm_b_masked | Information the model received (see Methods) |
| repeat | integer | 1-3 | Independent request for the same prompt |
| request_index | integer | 0... | Position in the randomized request order |
| ai_pm25_ug_m3 | number | µg/m³ | The model's estimate of the daily mean PM2.5; blank if the answer did not parse |
| parse_ok | true/false | | Whether the answer contained a valid non-negative number |
| raw_response | text | | The model's full answer, kept unedited |
| provider, requested_model, returned_model | text | | Service and exact model snapshot |
| temperature, max_tokens | number | | Generation settings, fixed by the frozen plan |
| request_id, stop_reason | text | | Provider's request ID and why the answer ended |
| input_tokens, output_tokens | integer | tokens | Request size |
| attempts | integer | 1-3 | Network tries for this request |
| prompt_sha256 | text | 64 hex characters | Fingerprint of the exact prompt |
| generated_at_utc | timestamp | ISO 8601 | When the answer arrived |
| is_mock | true/false | | True only in code tests; never in results |

## Reference and comparison values (scoring key, kept private)

| Field | Type | Units | Description |
|---|---|---|---|
| truth_pm25 | number | µg/m³ | EPA daily mean at the withheld site (median across instruments; original T640/T640X streams excluded) |
| idw / baseline_idw | number | µg/m³ | Inverse-distance-weighted average of the same 3-5 neighbors the model saw |
| ctx_reg | number | µg/m³ | Contextual regression trained on 2018-2020 only |
| hms_plume | category | none, Light, Medium, Heavy | NOAA HMS smoke plume over the site |
| family_id, episode_id | text | | Smoke event (family) and episode, after human review |
| design_weight | number | | Rows each sampled site-day stands for (N/n in its stratum) |
| max_neighbor | number | µg/m³ | Highest neighbor reading (all below 35.5 = a hidden extreme) |

Threshold: USG+ means a daily mean of at least 35.5 µg/m³ (Unhealthy for
Sensitive Groups or worse).
