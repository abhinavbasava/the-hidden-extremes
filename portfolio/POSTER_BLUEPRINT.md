# Data Science & Analytics poster blueprint (v16.1)

**Status:** design specification only. Do not write result headlines or populate numerical results until the confirmatory AI run and all required method audits are complete.

## Three visual anchors

### 1. Small case-study inset: Spanish Fork, Utah, September 14, 2018

Use this only as a development illustration, not a confirmatory result. The target filter FRM and Thermo 5030 SHARP beta monitor read 71.5 and 68.6 µg/m³; five neighbors within 76 km read 3.7-9.6 µg/m³. The target methods agree, and the case makes the interpolation ceiling intuitive.

- Label the date as outside the confirmatory 2021-2025 period.
- Recheck the target and every selected neighbor against the completed raw-archive method-code audit before including the inset.
- Show the target as withheld from model inputs and used only for scoring.
- Do not use Mammoth Lakes, October 23, 2020, as the hero case: the high value rests on a T640X whose collocated filter was substantially lower on smoky days.
- If the neighbor-method audit is incomplete or finds a material issue, omit the inset rather than presenting it as validated.

### 2. Hero comparison: miss rate, hidden-extreme recovery and false-alarm price

Use one coordinated three-panel figure with the same three methods in each panel:

- `arm_b`: the primary AI condition.
- IDW: the primary transparent baseline.
- `ctx_reg`: contextual regression, shown as a qualified exploratory benchmark, not as an information-matched model.

Panels:
1. **Smoke-supported high-day miss rate**, the primary metric. Show the exact denominator, family weighting, and the known-frame finite-population bound for `arm_b - IDW` only.
2. **Hidden-extreme recovery**, a prespecified descriptive secondary. Define the denominator as high site-days for which every selected neighbor is below 35.5 µg/m³. IDW's inability to exceed its highest input is a mathematical property, not an empirical AI result.
3. **False-alarm rate on smoke-supported below-threshold site-days**, the price of lowering misses. Show answered-case rate, missing-low coverage, and the all-missing-quiet/all-missing-alarm bounds.

Do not apply the primary confidence bound to `ctx_reg` or to the hidden-extreme panel. Label `ctx_reg` exploratory because it receives circularly encoded wind direction but not individual neighbor bearings or values. Do not describe the figure as a contest between three equally informed models.

### 3. Mechanism and robustness

Use a measured-versus-estimated scatter plot or ceiling-stratified plot to show where IDW is constrained by its highest neighbor and whether AI outputs exceed that ceiling. Add a compact instrument/aggregation sensitivity panel only after the raw target-plus-neighbor method audit and POC sensitivity have run. Label the 0.75, 0.60 and 0.50 T640-only multipliers as illustrative stress scenarios, not corrections.

## Four required impact lenses

Keep all four lenses as a compact four-row strip, not four extra visual panels. These are external context and ethical interpretation, not findings measured by this project.

| Lens | One-sentence treatment | Source / boundary |
|---|---|---|
| Environmental | Wildfire smoke is an increasingly important PM2.5 burden in the western United States, and climate change is relevant to that burden. | Feng et al. 2025, PNAS; cite the exact verified result in the final bibliography and do not imply this study estimates climate attribution. |
| Economic | Wildfire-related PM2.5 exposure has substantial health-related economic consequences. | Law et al. 2025, *Communications Earth & Environment*; external burden estimate, not savings or economic impact calculated by this project. |
| Social | Smoke exposure can affect respiratory health and sensitive populations; monitoring gaps matter because exposure is not evenly experienced. | Aguilera et al. 2021 and relevant EPA health material; do not claim the current model estimates individual exposure or health outcomes. |
| Ethical | AI-generated pollution estimates must not be presented as validated measurements or used as stand-alone public-health guidance; disclose missingness, uncertainty, measurement limitations and human oversight. | Project's own responsible-use analysis; the experiment is not a clinical, regulatory or emergency-warning validation. |

## Required clarity and compliance

- One AI-generated dataset: `generations.csv`, one consolidated structured file. `generation_condition` and `repeat` are fields, not separate datasets.
- Cite the provider, exact returned model ID and prompts. Preserve the verbatim prompt file and prompt hashes.
- Explain that EPA/AQS and NOAA HMS data are separate reference/context sources; the withheld target reference is never shown to the AI.
- Do not call the study-defined median of POC-level values EPA's official combined site record.
- Label `arm_b - ctx_reg` as exploratory/unequal-information. The shared-input comparison is `arm_n_masked - IDW`.
- Do not claim the project detects wildfire-attributed PM2.5, predicts future concentrations, measures health outcomes, or validates public-health decisions.
- The final headline must state the actual observed result, including its direction and scope. If AI does not outperform IDW, report that accurately; do not select a favorable secondary metric as the headline.
