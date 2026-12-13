# Where we stand against national placers, and what to do next (Dec 12, 2026)

Proposed by Claude for both partners to decide. Nothing here is approved.

## 1. Honest gap check against 2024-2026 placers

The 2026 national top three were Lambert (GA), Harmony School of Innovation Fort Worth (TX) and Ronald
Wilson Reagan (NC); Central Academy of Technology and Arts (NC) was 4th. Two of the top four came from our
state, so NC States is not a soft first step.

| Rubric stage (points) | Typical placer | Us today | Gap |
|---|---|---|---|
| Portfolio, scored alone for top 24 (80; Results and Supporting Information x2) | Finished PDF with real results and clean charts | No portfolio PDF, no real AI result | **Largest gap.** No result means the x2 sections score near zero. |
| Poster, scored for top 12 (70) | One-page PDF, one clear story | Blueprint only | Large |
| Semifinal, onsite 2 hours (80) | Teams that practice timed drills | 0 of 30 drills | **Large and ignored.** 35% of all points and it decides the podium. |
| Method rigor | Usually one dataset, a regression or dashboard, little validation | Pre-registered, blinded, baselines, frozen hashes, synthetic e2e gate | **Our clear edge**, but judges only reward what they understand in minutes. |
| Theme compliance | Usually obvious | Strong design, coordinator answer still pending | Medium risk |

Benchmarks audited in depth (Lucas Weatherwax 2026 TX 3rd and national top 24; Bothell 2026 WA 1st)
won with clear framing, data dictionaries and integrated sources, not with statistics. They lost points on
validation and inconsistent numbers. Our rigor beats theirs; our communication and completeness do not yet.

## 2. Should we freeze?

- **Freeze the engineering now.** After the v18.3 PR shows a green gate and you merge it, add no pipeline
  feature unless a scientific gate needs it. More code is no longer the bottleneck.
- **Do not freeze the science yet.** The approval sheet cannot be signed while 0 of 56 episode reviews, the
  radius decision, the target+neighbor audit and the coordinator's 500-row answer are open. Target a
  science freeze in **late January 2027**, which leaves February for confirmatory generation and scoring
  before state registration closes Feb 26 and the state conference on April 15-17. Ask the advisor today
  whether NC requires an earlier upload.

## 3. Portfolio first, poster second, no slideshow

**Portfolio first.** It alone decides the top 24, and about half of its pages need no results. Start now,
in your own words, in this order:

1. Introduction and data overview (1 page): smoke, monitor gaps, why hidden extremes matter.
2. Data dictionary (max 2 pages): `portfolio/DATA_DICTIONARY_GENERATED.md` has the fields; trim to fields used.
3. Methods (1 page): the five arms, IDW, blinding, repeats, the 35.5 rule. One diagram.
4. Resources and AI reflection (max 4 pages), citations, copyright checklist, consent forms.
5. Leave Results, Conclusions and Next Steps as headings only until confirmatory data exist. Never fill
   them with mock or development numbers.

**Poster second**, once a real result exists. Build its layout and hero-figure template now with
2018-2020 development data labeled as development data.

**No slideshow.** The guide says you present "their digital poster", a one-page PDF, on your own
battery-powered device for six minutes, and the 70 points score the poster itself. Slides would put
judges' attention on something that is not scored and could draw a rules question. Instead, give the
one-page PDF bookmarks that zoom to each panel, and rehearse a six-minute walk through those panels.
Test the bookmarks in the exact viewer on the exact device you will bring.

## 4. How to make the idea stronger

1. **One question judges remember:** "When wildfire smoke makes one monitor's air dangerous and every
   neighbor reads safe, can a general AI tell?" Lead with hidden extremes; everything else supports it.
2. **Post-cutoff Study 2:** Opus's training data end in June 2026. Testing on July 2026 onward smoke days
   is the most convincing answer to "it just memorized EPA data". Keep it separate from the 2021-2025 frame.
3. **Extreme-value calibration** (now in the scorer): show by AQI category whether AI answers drift into a
   safer category as real air gets worse. That is a public-health finding, not just an error metric.
4. **Distance honesty:** the four-radius run shows the median nearest neighbor sits at 19-28 km whatever
   the radius. Say on the poster that this is a sparse-network test.
5. **Impacts row:** the poster rubric scores environmental, economic, social and ethical impact. Write the
   equity angle (rural and tribal areas with sparse monitors) and the ethical risk (false reassurance).
6. **Cut scope:** keep detection benchmark, kriging and the supplement out of the poster.

## 5. Budget (API cost, Opus 5.5 at $4/$20 per MTok)

Scenarios in `portfolio/opus55_cost_scenarios.csv` (about 370 input tokens per request; output tokens per
request are unknown until the smoke test measures them):

| Stage | Requests | 1k output/request | 5k | 15k | Cap ceiling |
|---|---|---|---|---|---|
| Smoke test | 20 | $0.43 | $2.03 | $4.67 | $14.78 |
| Memorization probe | 170 | $3.65 | $17.25 | $51.25 | $223.07 |
| Development sweep (4 efforts) | 3,000 | $64.44 | $304.44 | $700.20 | $2,216.28 |
| Confirmatory, 500 site-days at max | 7,500 | $161.10 | $761.10 | $2,261.10 | $9,841.50 |
| Confirmatory, 740 site-days at max | 11,100 | $238.43 | $1,126.43 | $3,346.43 | $14,565.42 |

The Batch API halves these rates; check that its ordering and retry behavior fit the frozen retry policy
before using it. Run the 20-request smoke first and replace these scenarios with measured tokens.

**Recommendation:** use 65,536 as the cap at every effort level, not 8,192 for medium/high. Anthropic's
docs say thinking counts toward max_tokens and advise a large cap at high and above; a cap is a ceiling,
not a charge, and the zero-truncation gate would otherwise fail more often at high than at max.

## 6. The next ten days, in order

1. Merge the v18.3 PR once its gate is green and both partners accept the confirmatory-mode gate change.
2. Both partners: all 56 episode reviews, independently (the critical path only you can do).
3. Approve a budget; run the 20-request smoke, then the probe.
4. Run sizing at 50 and 100 km, then choose the radius together.
5. Draft portfolio pages 1-4 above.
6. First timed two-hour semifinal drill; log it in `semifinal/DRILL_LOG.csv`.
