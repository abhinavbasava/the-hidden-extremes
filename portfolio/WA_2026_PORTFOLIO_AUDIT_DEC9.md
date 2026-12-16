# Washington TSA 2026 example: forensic benchmark (December 9, 2026)

Source: Washington TSA official HS event archive, https://washingtontsa.squarespace.com/high-school-events/data-science-and-analytics, links the 2026 first-place example https://drive.google.com/file/d/1qfg4_tRbSCJKFq8F-MkGhVveU90oQTOP/view?usp=drive_link. Uploaded PDF has matching filename and team ID 21361-1, title page "Washington TSA Regional Conference", Spokane, 2026. The event page labels Bothell HS Team 1 first place, while a separate report names Tesla STEM; preserve the placement conflict until the official award roster resolves it. This is an archived state-level benchmark, not a verified national-winning submission. All 30 pages were available as extracted text, but the poster and embedded screenshot details were not visually inspected. No independent replication of its numeric results was performed.

## What to adopt

1. Concrete research questions and motivation (pp. 3–4); each question gets a dedicated result.
2. Data dictionary with field names, data types, meaning, example and cleaned sample counts (pp. 5–6).
3. Traceable cleaning, joins and feature construction (p. 7); do the same with AQS, HMS, ISD, prompts, generation and scoring.
4. Interpretable numerical comparison and metric tables (pp. 10–18); show the miss/false-alarm trade-off, paired estimates, denominators, actual vs predicted and coverage together.
5. Explicit limitations and short-/medium-/long-term next steps (pp. 19, 21); ours should explain decision boundaries and operational limitations with no causal or health-benefit claims.
6. Reproducibility appendix with analysis environment, dataset names and notebook references (pp. 23–28); ours should contain actual commands, manifests, software version and a verified release ID.

## Internal discrepancies to avoid, not accusations

- Annual cleaned dataset is 40 rows for 2004–2023 (pp. 5,7), yet annual Results describe 2000–2024 (p. 8); reconcile source population and dates before displaying figures.
- Yellowstone July/August text confuses peak-season vs annual denominators (p. 9), and North Cascades 40% contrasts with the summary's combined 50–60% (p. 18); display explicit denominators and recompute.
- Bozeman vs Seattle mean prices show a 31% unadjusted difference (p. 13); the conclusion calls this a one-mile adjusted premium (p. 19), even though methods do not describe that one-mile restriction or distance predictor and limitations acknowledge gateway-level geography. Do not convert associations into controlled or causal effects.
- Log-price regression in Methods (p. 7) and dollar-scale coefficients/results (pp. 14–15) require an explanation of transformation/back-transformation; our contextual comparator states its smearing rule.
- Contemporaneous Google Trends and actual lagged observations can support retrospective/conditional predictions; the 6–18 month forward forecast claim (p. 19) needs a genuine multistep out-of-time validation and future predictor availability. Our study is retrospective reconstruction, not forecasting.
- Reported numbers are the entrants' claims; without their code/data we cannot label them false or fabricated. We also cannot judge poster quality from text extraction.

## Current rubric implications (2027–28 official guide printed pp. 147–153)

Verified from https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf (Dec 9, screenshots of rubric pp. 151–153 inspected). Documentation 80, poster 70, semifinal 80, total 230. Results and poster supporting information each 20; onsite conceptualization, creativity and graphical representations each 20. New AI reflection 10. First gate is top 24 on documentation, next gate top 12 on poster, finalists from semifinal. Old portfolio sequence is not today's rule. Current sequence: title, contents, one-page intro/overview, max two-page dictionary, one-page methods, results, max two-page conclusions, one-page next steps, appendix, asset citations, copyright checklist, consent as applicable, bibliography, max four-page Resources and AI Reflection. Poster separate one-page PDF. Guide says at least 500 rows; theme says structured AI dataset and provenance; state delivery and interpretation still need coordinator confirmation.

## Implementation acceptance checks

- One canonical population/denominator ledger for every table, figure and narrative; compare counts from code before final export.
- Every chart uses actual observed/generated results, with explicit synthetic/development labels when applicable. No fabricated values, no speculative national score.
- One figure identifies IDW's mathematical ceiling; one pairs recovered highs with false alarms; one shows measurement agreement and distance/coverage, with sample/uncertainty labels.
- Distinguish actual generated estimates from the development dataset, reference observations, derived scorecard and fixture outputs.
- Keep the portfolio concise enough to pass page limits; do not confuse technical volume with rubric performance.
- Prioritize finishing independent episode review and coordinator clarification, approved protocol, live smoke test/probe/pilot, actual confirmatory results, then poster and timed blind semifinal practice. Do not extend scope simply to exceed an old example's length.
