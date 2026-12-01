# Decisions before the Dec 15 freeze (v15)

Each decision belongs to both partners. Claude's recommendation and the reason follow; disagree in writing in
`PROTOCOL_APPROVAL.md` if you do.

| Decision | Options | Claude's recommendation | Why |
|---|---|---|---|
| Neighbor radius | 150 or 200 km | 200 km, as a coverage stress test | 150 km leaves 17 families (below the 20-family guard). On the 2,358 site-days eligible at both radii, IDW misses 398 vs 402: 200 km buys coverage (92.8% vs 81.5% of West site-days), not accuracy. The 228 added site-days have a median nearest neighbor 90.7 km away |
| Estimator | known-frame or paired | known-frame | Same estimand, half the bound. v15: if it fails its checks, the scorer stops instead of switching |
| Open-high cap | 15, 30 or all | all (census) if the 750-request pilot shows the throughput; else 30 | Census removes high-day sampling error for under $7 at Haiku 5.5 prices |
| Localized-extremes supplement | adopt or defer | **Primary first; checkpoint Dec 8.** Adopt only if both partners have finished all 56 primary reviews, alone and with sources, by Dec 8. Otherwise defer, report the screening finding (6.4x) as development evidence, and list the supplement as future work | Adoption means 278 independent reviews in two weeks ((56 + 83) x 2). A rushed review weakens the primary claim, which a judge will test first; the supplement is descriptive only |
| Detection benchmark | adopt as flags-only secondary or drop | drop from the poster, keep in the appendix if adopted | 85% of its hidden-day flags are false (v12); it adds a third method judges must learn |
| Truth-instrument sensitivity (new) | adopt as descriptive or not | adopt | 5 of 177 frame hidden extremes rest on a T640 alone; reporting the contrast without them costs nothing and answers "was the truth right?" |
| Probe consequence (new) | as proposed or edited | as proposed | Decide now what a positive probe means, so no one decides after seeing it |
| Study 2, post-cutoff replication (new, optional) | plan now or skip | plan now, run Feb-Mar 2027 | The only design that rules out memorization rather than testing for it (`STUDY2_POSTCUTOFF_PLAN.md`) |
| Poster case | Mammoth Lakes 2020 or Spanish Fork 2018 | Spanish Fork | Two instruments agree; Mammoth Lakes rests on a T640X reading about twice its collocated filter (`CASE_STUDY_VALIDATION.md`) |
| Comparator fairness (new, v16) | add an upwind-neighbor feature at the post-decision rebuild, or state the asymmetry | state it; add the feature only if the rebuild happens anyway and the partners can explain it | The regression sees neighbors, distances, plume, weather and season on a log scale, but not wind direction or neighbor bearings, which arm B sees. A judge will ask whether the comparison was fair |
| Direction rule and false-alarm price (new, v16) | as proposed or edited | as proposed | A census removes sampling error, so the three repeats must agree before a direction is stated; every miss result shows its false-alarm price |
| Model and settings | after the five-request smoke test | claude-haiku-5-5, temperature omitted, effort low, thinking disabled, max tokens 400, 3 repeats | Pinned snapshot; cheapest; settings checked on Anthropic's docs (v13) |

**Only the team can do these, in this order:** send the coordinator email; both review all 56 candidates alone;
merge and settle disagreements in writing; run the five-request smoke test; run the probe; run the 750-request
pilot; date and initial every approval row; freeze; create tags v9-v16 on GitHub Releases.
