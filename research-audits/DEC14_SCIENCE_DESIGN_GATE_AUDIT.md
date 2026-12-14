# The Hidden Extremes: science design gate audit
**Prepared:** 2026-12-14  
**Status:** Independent audit of the current design. No protocol choice is approved by this document.

## Executive finding

The study has a strong engineering and statistical-design foundation, but the confirmatory science is not ready. The current 150 km setting is still proposed, the 50/100 km family sizing is missing, the 150/200 km family counts are pre-review only, the 56-candidate human episode review is not complete, and the protocol approval sheet remains unsigned. No live AI research result exists.

The most important risk discovered in the source review is that the automated family graph may connect distinct fires and temporally separate smoke pulses. The AI-only evidence dossier has been source-screened across all 52 Western candidate IDs, but it is sealed until both partner review files are independently completed. No family count should be treated as final until that review and adjudication are complete.

## 1. Keep the four design layers separate

| Layer | Current source of truth | Current status |
|---|---|---|
| Development data | 2018-2020 site-days | Development-only |
| Engineering test frame | 2020 site-days | Current `analysis_plan.json` lists 2020; synthetic tests do not produce scientific findings |
| Intended confirmatory population | Western U.S., 2021-2025, adjudicated wildfire-smoke episodes | Proposed in `design_config.json` and `PROTOCOL_APPROVAL.md`; not frozen |
| Competition dataset | One AI-generated structured dataset with at least 500 unique site-day rows under the project's conservative standard | Not generated |

The 2020 year in the engineering `analysis_plan.json` is not a claim that the final study will use only 2020. The confirmatory years in `design_config.json` are 2021-2025. The two must not be conflated.

## 2. Four-radius evidence

Source: `portfolio/RADIUS_FOUR_WAY_DEV.md` on the v18.3 working branch. The comparison uses 2018-2020 data, NOAA HMS daily archives, five nearest other EPA sites, a 10 km minimum, at least three neighbors, and IDW power 2. It is IDW-only and contains no AI outputs or confirmatory-year data.

| Radius | Eligible West site-days | Coverage | Smoke-supported USG+ site-days | Region-days | IDW miss | IDW false alarm | Median nearest neighbor |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 km | 99,241 | 44.0% | 1,045 | 87 | 14.1% | 3.1% | 19.1 km |
| 100 km | 158,343 | 70.3% | 1,979 | 123 | 16.2% | 4.7% | 24.7 km |
| 150 km | 183,599 | 81.5% | 2,358 | 136 | 16.9% | 5.2% | 26.5 km |
| 200 km | 209,059 | 92.8% | 2,586 | 139 | 17.0% | 5.1% | 27.6 km |

### Interpretation

1. The radius primarily changes which target site-days become eligible. The median nearest neighbor changes only from 19.1 to 27.6 km across the four radii.
2. Moving from 50 to 100 km nearly doubles the smoke-supported USG+ site-days, from 1,045 to 1,979.
3. The extra sites added at 100 and 150 km are more difficult for IDW, but the 200 km additions do not follow a simple worsening pattern.
4. The common-support paired rows barely change across adjacent radii. This supports the interpretation that radius mainly changes sample coverage, rather than materially changing the neighbor set for already-eligible targets.
5. The median nearest neighbor is already far larger than the approximately 8 km scale discussed in McGuire et al. (2026) for regional-smoke correlation weakening in one Colorado study. That study is not a universal physical cutoff. The project must describe its estimand as sparse-network or regional reconstruction, not local interpolation.

### What remains missing

The four-radius comparison does not provide reviewed family counts for 50 or 100 km. At 150 km, current pre-review sizing gives 17 eligible West families. At 200 km, it gives 22. These are automated pre-adjudication counts, not final independent units.

The 20-family inference guard is not satisfied at 150 km. The 200 km count only exceeds it by two families before review. Because the episode families are not yet independently adjudicated, 200 km cannot yet be declared valid.

## 3. Sample size, statistical units, and request burden

The study has two separate counts:

- At least 500 unique physical target site-days in the AI-generated analysis-ready dataset, adopted as a conservative project standard.
- At least 20 independently adjudicated family-level inferential units, with at least five nonzero-net units and no zero-spread bootstrap problem, under the current proposed guard.

Five prompt conditions and three generations per condition do not create additional independent environmental observations. A 500-row dataset with repeated generations still has 500 physical site-days, not 7,500 independent observations. The inferential unit is `family_id`.

Current pre-review sizing in the engineering documentation estimates approximately 658 site-days at 150 km and 737 at 200 km under the existing five-condition, three-repeat design. These are provisional sample-size estimates, not a final sampling frame.

| Unique target site-days | Conditions | Repeats per condition | Planned raw requests |
|---:|---:|---:|---:|
| 500 | 5 | 3 | 7,500 |
| 658 | 5 | 3 | 9,870 |
| 737 | 5 | 3 | 11,055 |

A reduced-repeat design could lower cost, but it would change the existing protocol and the repeat-stability estimand. Do not change it without both partners' documented approval and a regenerated analysis plan.

The current inference plan appropriately separates the finite reviewed historical frame from generalization to future smoke events. The family-level t/sign-flip diagnostic is not a guarantee of generalization. The conservative frame-sampling bound covers only the specified design-based sampling component, not episode adjudication error, reference-measurement error, generation variability, selection, or external validity.

## 4. Episode-family adjudication is the critical path

The automated registry contains 56 candidate episodes: 52 Western and four Southeast scope-only candidates. The two human reviewer CSVs are identical blank templates. Both partners must independently review the 56 rows, with two distinct sources for every Western keep/merge, then lock and hash their files before comparison.

The sealed AI evidence dossier covers all 52 Western candidates. It does not count as either human review. It must remain sealed until both human files are complete.

The reason this matters scientifically: family IDs are the independent statistical units. If one graph-connected family combines distinct source fires or separate smoke pulses, the number of independent units can be overstated and the standard errors can be understated. If families are split incorrectly, the study can also overstate independence. This is not a cosmetic labeling issue.

After both files are locked:
1. Compare keep/merge/exclude decisions.
2. Calculate agreement on substantive Western candidates only.
3. Resolve disagreements with source-backed reasons and exact merge targets.
4. Preserve unresolved cases as unresolved rather than forcing consensus.
5. Rebuild the registry and calculate the family guard for each candidate radius.
6. Re-run the sampling-size calculations using the adjudicated families.

## 5. Reference-measurement integrity gates

Before confirmatory generation, the team still needs to complete:

- Target AND selected-neighbor EPA 88101 method-code audit.
- Exact method-code map and no unmapped code for the confirmatory years.
- Date-ranged AQS Primary Monitor Periods, if available.
- POC-level reference reconstruction: median within site/date/POC, then median across retained POCs.
- Maximum-POC and non-T640 sensitivities.
- T640/T640X method sensitivity; the 0.75/0.60/0.50 multipliers are stress scenarios, not validated corrections.
- Regenerate neighbor inputs, prompts, and AI outputs if the selected neighbor network changes.

Do not call the study-defined median across POCs the official EPA combined site record or an official NAAQS design-value input. POC 1 is not proof of primary-monitor status.

## 6. Smoke evidence and source attribution

NOAA HMS is qualitative satellite plume context. It is not surface-level PM2.5 ground truth. Liu et al. (2024) specifically cautions against treating HMS smoke as a proxy for surface smoke everywhere. The episode review therefore requires surface-monitor evidence and independent local/agency context.

The project must not treat a high PM2.5 day plus an HMS plume as sufficient causal attribution. Alternative sources such as fireworks, local dust, prescribed burning, industrial emissions, and non-wildfire events must be checked. Mixed-source episodes must be described honestly or excluded under the frozen rules.

## 7. Model contamination and generation gates

- Claude Opus 5.5 has a June 2026 training-data cutoff; the intended 2021-2025 historical frame predates that cutoff.
- The 170-case memorization probe must precede confirmatory generation.
- The 20-request configuration smoke test must verify the exact returned model, JSON parsing, truncation, and effort configuration.
- The proposed primary is Max effort with a 65,536-token starting cap. This is not yet approved.
- The four-effort 2020 sweep is operational/sensitivity calibration only, not an accuracy-based selection process.
- No live smoke test, memorization probe, development AI generation, or confirmatory generation has been completed.
- Synthetic and fixture results are engineering tests, not scientific findings.

## 8. Decision rule for the radius

The current proposal is to choose the smallest radius that satisfies the pre-specified coverage and inference requirements after adjudication.

- If 100 km clears the 20-family guard and all integrity requirements after review, it is the preferred candidate under the smallest-defensible-radius rule.
- If only 150 or 200 km clears the guard, explicitly call the estimand regional sparse-network reconstruction and report performance by nearest-neighbor distance band.
- If 200 km does not retain at least 20 valid families after review, do not lower the guard merely to make the design pass. Reconsider the population, family definition, or design with both partners before any AI output.
- Do not select a radius because it produces the most favorable AI result. Radius is a pre-generation design decision.

## 9. Current gate status

| Gate | Status | Evidence |
|---|---|---|
| Four-radius development comparison | Complete for IDW | 2018-2020 only |
| 50/100 km family sizing | Not done | Required before radius decision |
| 150/200 km family counts | Preliminary only | 17 and 22 before review |
| 56 independent human reviews | Not done | Both partner files blank |
| AI evidence retrieval | 52/52 Western source screens prepared | Sealed AI-only dossier |
| Target + neighbor instrument audit | Not complete | Method map and target/neighbor audit outstanding |
| Protocol approval | 0/20 rows complete | Status not approved |
| Model smoke test | Not run | Budget approval required |
| Memorization probe | Not run | Must precede generation |
| Confirmatory generation | Not authorized | No frozen protocol |
| Scientific AI results | None | Do not claim results |

## 10. Next actions

1. Both partners complete their independent 56-row episode reviews without opening the sealed AI dossier.
2. Lock and hash both review files.
3. Unseal and compare the AI evidence dossier, then resolve family conflicts.
4. Complete target-plus-neighbor method-code and primary-monitor audits.
5. Run the 50/100 km registry sizing and recompute 150/200 km counts on the adjudicated families.
6. Choose the radius jointly and record the rationale.
7. Complete all 20 protocol rows and both partner approvals.
8. Approve API budget, run the 20-request smoke test, then the memorization probe.
9. Freeze the confirmatory sample, prompts, model settings, hashes, and missing-output policy before any confirmatory request.

**No radius, family list, model effort, sample, or confirmatory outcome is approved by this audit.**
