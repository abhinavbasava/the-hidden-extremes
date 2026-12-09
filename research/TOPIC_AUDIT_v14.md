# Topic-by-topic weakness audit (v14, Nov 30, 2026)

Each row names a weakness a demanding national judge or a scientist could raise, the evidence, and what
fixes it. "Done" means code, test or document in v14; "Team" means only the partners can do it.

## 1. Research question and originality

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| A judge asks "hasn't this been done?" | Our searches (Firecrawl research index, Consensus, web, through Nov 30, 2026) found no study of a general-purpose LLM reconstructing withheld regulatory PM2.5 during smoke. Closest: zero-shot LLM imputation (Mangussi et al. 2026), time-series foundation models for California wildfire PM2.5 (Huang et al. 2026), GeoLLM (Manvi et al. 2024) | Say "in our searches of these databases", name the three neighbors, and state what differs: same-day spatial reconstruction, threshold extremes, an identifier and context factorial | Done (register) |
| The problem looks like an IDW quirk | Considine et al. 2023: the ML products health studies use "severely under-predict PM2.5 on high-pollution days"; Wang et al. 2025: limited precision on high days; IDW sits inside XIS-PM2.5 (Just et al. 2025) | Open the introduction with these, then show IDW's ceiling as the cleanest case | Done (register); Team (writing) |
| Motivation numbers are generic | Childs et al. 2022: 27-fold rise in people with a smoke day above 100 µg/m³; Zhang et al. 2023: smoke above 25% of daily PM2.5 at about 40% of monitors | Use two numbers, each with its source, on the poster | Team |

## 2. Data and reference truth

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| Why trust monitors as truth? | Smoke PM2.5 products vary several-fold across six California fires (Connolly et al. 2026) | Regulatory FRM/FEM readings are the only measured reference; T640 originals excluded since v10 | Done |
| Overhead plume does not prove surface smoke | Liu et al. 2024 | Review rule 4 asks for ground readings; corrected PurpleAir data (Barkjohn et al. 2022) on the AirNow Fire and Smoke Map can serve as extra surface evidence | Done (packet README) |
| The 200 km design is not built | Config still says 150 km | Decide Dec 15, rebuild on a networked machine | Team |

## 3. Design and threats to validity

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| The model may remember the EPA files | Haiku 5.5's training data run to June 2026; every 2021-2025 reading predates it; LLM imputation wins on public data and loses on unseen data (Mangussi et al. 2026) | `19_memorization_probe.py`: Bordt et al. (2024) feature-completion and header tests on six-decimal EPA daily means, about 170 requests, run before the main study; masked arms; arm_a shows the prior alone | Done (code, test); Team (run) |
| The AI may simply copy its neighbors | Anchoring in LLM numeric estimates (Lou and Sun 2024; AnchorBench 2026); faithfulness vs recall (Perez 2026) | New metric: share of answers above the highest neighbor, on hidden extremes and on ceiling lows. Only an answer above the highest neighbor can catch a hidden extreme; IDW scores zero by construction (the scorer refuses otherwise) | Done |
| Named arms may help for reasons other than memory | GeoLLM: place names unlock geographic knowledge (3.3x r²) | Describe the identifier effect as "the effect of telling the model where and when", never as proof of memorization | Done (wording) |
| One model, one prompt wording | LLM imputation is sensitive to prompt structure (Mangussi et al. 2026) | State "one model, one wording" in the limits; no new arms | Team (writing) |

## 4. Statistics

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| ±9.3-point frame bound is wide | Paired outcome in [-1, 1] | Known-frame estimator (ChatGPT v13): ±4.65 at cap 15; ±2.62 at open-high cap 30; zero sampling error under a census of highs | Done (PROPOSED) |
| A bound stated where it does not apply | v13 printed a direction for domain-cut cells | No bound and no direction when the domain cuts cells | Done |
| Sampling, generation and generalization blur together | Three different uncertainties | Frame bound (sampling), single-repeat range and straddle share (generation), Q1 diagnostic (generalization) | Done |
| Precision from an enriched sample is inflated | Saito and Rehmsmeier 2015 | Design-weighted verification table (POD, FAR, CSI, Peirce) | Done |
| Equal family weighting looks arbitrary | Families differ in size | Each smoke event counts once, so one huge event cannot carry the answer. (v15 correction, ChatGPT v14 audit: v14 added "and the claim generalizes over events"; weighting does not justify generalizing to future fires, which stays an assumption-dependent diagnostic) | Done (README, corrected v15) |

## 5. Results communication and figures

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| Judges outside atmospheric science need a familiar scorecard | NOAA scores PM2.5 forecasts on Roebber's performance diagram | `make_figures.py --contingency` draws it from the scorer's table | Done (tested on made-up numbers only) |
| Extremes get squeezed toward ordinary values | Ting 2024; central compression in LLM scoring | Report the compression slope with its meaning in plain words | Done (existing metric) |
| Figure 2 assumed the reader knew "IDW" | ChatGPT v13 | Name spelled out, ceiling miniature, 30.3% of misses are hidden extremes | Done |

## 6. Portfolio, poster and semifinal

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| Topic headings | Wolfe, Reineke and Lott 2025: assertion headings improve recall; no abstract preferred | Every results heading states a finding; no abstract box on the poster | Team |
| Dictionary examples can drift | A state champion's dictionary disagreed with NPS data (ChatGPT v13) | `portfolio/make_data_dictionary.py` reads examples from the files | Done |
| Semifinal skill untested | 80 of 230 points | One timed blind two-hour drill a week, one laptop | Team |

## 7. Process and compliance

| Weakness | Evidence | Fix | Status |
|---|---|---|---|
| No human review yet | 56 candidates waiting | Both partners, alone, by Dec 15 | Team |
| Rules on a separate answer key unconfirmed | Coordinator email unsent | Send `portfolio/COORDINATOR_EMAIL_DRAFT.md` | Team |
| Version tags missing on GitHub | Session cannot push tags | Create tags v9-v14 on GitHub Releases | Team |
