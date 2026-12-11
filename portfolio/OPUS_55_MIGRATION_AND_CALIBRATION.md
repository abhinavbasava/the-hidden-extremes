# Claude Opus 5.5 migration and calibration record

**Status:** selected primary model; engineering migration in progress; effort not frozen; protocol not approved.
**Date:** December 11, 2026.

## 1. Model decision

Use Claude Opus 5.5 for every primary-study AI condition. Do not mix Haiku or another model into the confirmatory estimate.

- Anthropic API model ID: claude-opus-5-5.
- Model ID semantics: Anthropic documents dateless IDs from the 4.6 generation onward as pinned model snapshots, not moving aliases.
- Training-data cutoff: June 2026.
- Adaptive thinking: always on; cannot be disabled.
- Default effort: medium.
- Supported effort levels: low, medium, high, xhigh, max.
- Context window: 1 million tokens; maximum output: 128,000 tokens.
- Base API pricing: $4 per million input tokens and $20 per million output tokens. Actual cost must be computed from returned usage fields; thinking tokens count toward output usage.
- API version: 2026-10-21.
- Temperature: omit.
- Starting max_tokens caps: 8,192 for medium/high and 65,536 for xhigh/max. The latter follows Anthropic's recommendation because thinking and visible output share the hard token cap. These remain starting caps until an effort-specific smoke test confirms zero truncation.

Official references:
- https://platform.claude.com/docs/en/models/opus-5-5/overview
- https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions
- https://platform.claude.com/docs/en/models/overview

## 2. Why the cutoff matters

The primary historical study period is 2021-2025, entirely before Opus 5.5's June 2026 training-data cutoff. Public EPA AQS observations from these years may have appeared in training material. This creates a real memorization risk.

A negative black-box memorization probe is not proof that the model never saw the data. The probe measures whether recall can be elicited with the chosen tests. The report must distinguish direct recall of named site/date records, performance with identifiers masked, and post-cutoff temporal validation if sufficiently complete 2026 EPA records become available.

Post-cutoff records remain a separate temporal validation and must never be mixed into the 2021-2025 primary population.

## 3. Effort calibration on development data only

The 2020 engineering sample has 50 target site-days and 250 unique prompts across the five fixed conditions. Use the exact same 50 targets, prompts, baselines and reference observations for each effort level. The current 2020 prompts were built under the 150 km neighbor configuration; do not run the 3,000-request calibration until the radius decision is made and the 2020 prompts, baselines and manifests are rebuilt under the chosen configuration.

| Effort | Requests | Response rows |
|---|---:|---:|
| Medium | 750 | 750 |
| High | 750 | 750 |
| Xhigh | 750 | 750 |
| Max | 750 | 750 |
| **Total** | **3,000** | **3,000** |

Each effort level consists of 50 targets × 5 conditions × 3 independent repeats. These 3,000 response rows represent only 50 distinct environmental target site-days. Repeated generations are not independent observations.

Use separate output files and manifests for each effort. Use predeclared distinct order seeds (2027, 2028, 2029, 2030) so the randomized request order is not identical across effort runs. No confirmatory 2021-2025 outcomes may be inspected or used to select effort.

### Report for every effort

- Parse-valid response rate.
- Max-token stop rate.
- Returned-model mismatch count.
- Missing request/repeat count.
- Input and output tokens per request.
- Actual API cost.
- PM2.5 MAE, RMSE and mean bias.
- 35.5-threshold high-day miss rate.
- Below-threshold false-alarm rate.
- Coverage and unavailable-answer rate.
- Repeat range, standard deviation and threshold-straddle share.
- arm_b versus IDW and arm_n_masked versus IDW, labeled development-only.

### Effort selection rule

Preselect Opus 5.5 Max as the intended confirmatory configuration because the research objective is to evaluate the strongest available Opus setting. The four-effort 2020 sweep is a sensitivity and operational-calibration analysis only; it must not select the confirmatory effort based on accuracy. Every 2020 target predates the June 2026 training cutoff and may have appeared in training data, so using its lowest error to choose effort could select for memorization rather than reconstruction. Report MAE, RMSE, bias, availability, repeat spread, tokens, latency and estimated cost for medium, high, xhigh and max. If Max fails technical reliability gates after an adequate token cap and a complete rerun, document a protocol amendment and fall back to xhigh; do not fall back to high or medium merely because their development error is lower. Do not tune prompts or thresholds or use 2021-2025 outcomes to select settings.

These are engineering/calibration results, not confirmatory findings.

## 4. Twenty-request live configuration smoke test

Before the full calibration, send one request for each of five conditions at each of the four effort levels: 20 requests total. Use 8,192 for medium/high and 65,536 for xhigh/max. This can test the API contract before the radius decision, but because the current prompts use the 150 km context, it does not validate the final rebuilt prompts. Confirm API acceptance, adaptive thinking and effort, absent temperature, exact returned model, request IDs, usage metadata, strict JSON parsing, zero max_tokens stops, and recorded retry attempts. These 20 smoke-test requests are excluded from all research datasets and results.

## 5. Memorization probe

After the 20-request API smoke, run 19_memorization_probe.py at Opus Max with a 65,536-token cap, before the radius decision and before the 3,000-request development sweep. The probe uses site/date recall prompts and does not depend on neighbor radius. Record exact matches, near matches, permutation-null comparisons, positive-control behavior, parse rate and truncation. A negative probe is not proof of no training-data contamination; any direct-recall evidence must be disclosed when interpreting the 2020 effort sweep.

The probe includes EPA feature-completion prompts with withheld exact values, historical header continuation, an Iris positive control, permutation-null expectations, optional post-cutoff EPA rows dated after June 2026, and optional site/date pairs from the final reviewed frame without target values.

A failed Iris positive control or inadequate parse/truncation performance makes the probe inconclusive. Verbatim matches above the permutation null are evidence consistent with recall and must be disclosed. No verbatim matches mean only that the test did not elicit exact recall.

## 6. Dataset-count discipline

The engineering sample has 50 distinct site-days. Three repeats across five conditions yield 750 AI response rows at one effort, but those are repeated model outputs, not 750 independent environmental observations. Four effort levels yield 3,000 response rows but still only 50 distinct site-days.

The official 2027-2028 guide requires a data source with at least 500 rows, while the annual theme separately asks for one AI-generated dataset. The coordinator email was sent December 9 and has not yet received a reply on exactly which artifact the row threshold applies to. The competition exporter now applies a conservative project floor of 500 distinct target site-days; this is stricter than claiming the guide explicitly requires 500 unique site-days. Never inflate counts by treating repeats or conditions as independent environmental observations. The final confirmatory sample must produce at least 500 unique target site-days unless the coordinator provides a different written interpretation.

## 7. Confirmatory hold

The current plan remains engineering_pilot. Claude Opus 5.5 is selected; Max is the intended primary effort, but it is not frozen until the final protocol and both partners' approvals are complete. Human episode reviews, radius decision, target/neighbor instrument audit, source/registry rebuild, coordinator clarification and both partners' 20-row approval record remain outstanding.

No confirmatory AI generation is authorized by this migration.