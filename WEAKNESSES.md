# Limits of the evidence

## Where the estimates fail

- **Rare events.** The weather median missed 67 of 68 hidden highs. Even the model’s 95th percentile fell short in 43 cases. An estimate below the cutoff cannot rule out a local spike.
- **Concentration in time and place.** Of the 68 cases, 67 occurred in 2020 and 51 were in California. Dropping September 2020 left the neighbor ranking tied with distance weighting at 17 highs in 261 requests.
- **Measurement differences.** The three largest hidden readings came from a single site. Without it, the weather median still missed 61 of 62 hidden highs. Comparing instruments matters before interpreting any one reading.
- **Model range.** Ten weather medians were negative. They remain in the error calculations. A future comparison should test a model constrained to nonnegative concentrations.

## What a ranking can support

In the [retrieval comparison](progress/results/state_check.csv), excluding the target state from training eliminated the three-case lead over the highest-neighbor rule. The model found only four of the 15 hidden readings at or above 55.5 µg/m³ in its original 408 requests. Its [expected count](progress/results/calibration_by_review.csv) also exceeded the observed count by 14.3. The current evidence does not justify replacing the simpler rule.

A held-back year, independent episode review and a fixed workload would test whether the ranking transfers. No 2021–2025 results are reported here.

## Earlier issues

The [numbered issue register, items 1–127](https://github.com/abhinavbasava/the-hidden-extremes/blob/ca12122384f38093f3c79bea4c9e5531eac10f3a/WEAKNESSES.md) preserves the original owners, findings, fixes and open questions. The new paper and poster address the missing drafts in item 126. The review, approval and rehearsal tasks remain separate.
