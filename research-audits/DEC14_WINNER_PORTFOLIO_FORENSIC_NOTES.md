# TSA DSA — Winner portfolio and poster forensic notes

**Prepared:** December 14, 2026  
**Scope:** Original portfolio/poster artifacts currently available in the reference collection, verified national placements, and the official 2027–2028 DSA guide/rating form. This is a benchmark audit, not permission to copy text, graphics, or layouts.

## 1. What is actually verified

### 2026 National TSA results

The official 2026 National TSA results portal lists the high-school Data Science & Analytics top ten:

| Place | School | State |
|---:|---|---|
| 1 | Lambert High School | GA |
| 2 | Harmony School of Innovation – Fort Worth | TX |
| 3 | Ronald Wilson Reagan High School | NC |
| 4 | Central Academy of Technology and Arts | NC |
| 5 | Middleton High School | FL |
| 6 | Parkview High School | GA |
| 7 | State College Area High School 11/12, Team 1 | PA |
| 8 | Mountain Vista High School | CO |
| 9 | Bergen County Technical School | NJ |
| 10 | State College Area High School 11/12, Team 2 | PA |

**Critical evidence gap:** the 2025 Eastlake national third-place portfolio is now recovered and identity-matched to the official Team #1 result. The 2025 national first- and second-place portfolios (TJHSST and Palos Verdes) remain missing, as do all three 2026 national podium portfolios (Lambert, Harmony, Reagan). The 2024 Paul Duke national champion's original portfolio/poster and the 2023 national podium artifacts also remain missing. Do not claim that the team has reverse-engineered any of those unavailable projects.

## 2. Original artifacts inspected

### A. Lucas Weatherwax — 2026 national Top-24 portfolio and poster

**Classification:** National Top-24 artifact; not a national top-three/podium artifact.  
**Artifact:** 30-page portfolio plus one-page digital poster.  
**Topic:** International tourism recovery and affordability after COVID-19.

**What works**
- The portfolio follows the event's required sequence: title, contents, introduction, data dictionary, purpose, methods, results, conclusion, next steps, poster, bibliography, and appendix.
- The opening pages state the topic and research questions before diving into analysis.
- The data dictionary gives field names, types, descriptions, and sample values.
- The methods section identifies source datasets, cleaning, and analysis steps.
- The results are separated into named subsections and paired with charts, metrics, and written interpretations.
- The poster compresses the story into three columns: context/methods, results, and conclusion/next steps/references. It uses several result charts rather than a wall of prose.

**Weaknesses and lessons**
- The title page prints “Washington DC, MD,” an avoidable location/state error. Our title page now uses the verified 2027 location, Orlando, Florida, and must be proofread against the registration record.
- The conclusion repeats several results and is longer than necessary. Our conclusion should synthesize the answer, limitations, and impact without re-listing every chart.
- The appendix describes code and workflow, but the portfolio should make reproducibility easier by linking exact scripts, hashes, data versions, and validation logs.
- Do not treat a national Top-24 placement as evidence of a podium-winning method. It is a useful benchmark for completeness and communication, not a national champion.

### B. Bothell High School, Team 21361-1 — 2026 Washington state first-place portfolio and poster

**Classification:** Washington state first place; not a verified national podium artifact.  
**Artifact:** 30-page portfolio plus one-page digital poster.  
**Topic:** National park visitation, search interest, and gateway-community short-term rentals.

**What works**
- The data dictionary is detailed and includes field names, types, descriptions, and examples.
- The methods section names five data sources and gives cleaning steps and resulting row counts: annual visitation, monthly visitation, Google Trends, park attributes, and Airbnb listings.
- The analysis uses descriptive plots, correlations, regression, and a time-series model.
- Train/test metrics are reported rather than only in-sample fit.
- The poster uses a familiar three-column research structure and includes results, conclusion, next steps, and references.

**Weaknesses and lessons**
- The methods page describes monthly visitation as 2004–2023, while results refer to 2000–2024. The time windows must match across data dictionary, methods, charts, and conclusion.
- The conclusion says “three publicly available datasets,” while the data inventory lists five sources. Count and describe sources consistently.
- Some model interpretations are stronger than the reported validation supports. We must distinguish correlation, prediction, and causation.
- The poster is text-dense. Our poster should have a stronger visual hierarchy, fewer sentences, and a dominant primary-result figure.
- The portfolio reports many numbers, but the final result should be one coherent research story rather than a catalogue of separate analyses.

### C. Eastlake High School, Team 21882-1 — 2025 Washington state first-place portfolio

**Classification:** 2025 National TSA Data Science & Analytics high-school third-place portfolio, with a strong identity crosswalk to the official national Team #1 result.  
**Artifact:** 38-page portfolio; no standalone poster is present in the recovered PDF.  
**Topic:** Redlining, gentrification, housing affordability, and environmental burden.

**What works**
- The topic is socially important and connects historical maps with current demographic, housing, and environmental data.
- It uses several different source types: archival redlining maps, census/demographic data, housing data, and environmental-burden data.
- It includes geographic maps and a comparative city case study.
- It explains why a historical policy issue remains relevant to current communities.

**Weaknesses and lessons**
- The scope is very broad: Seattle, Detroit, Austin, historical redlining, gentrification, housing prices, environmental burden, and fair-housing testing. Our project should keep one primary research question and use secondary analyses only to explain it.
- Some text moves from association to causal language, such as describing observed differences as a “direct consequence” of redlining. Our conclusions must not claim causation from descriptive comparisons.
- The methods should define each derived indicator and selection rule before presenting the result. Our smoke-episode and target selection rules must be frozen before confirmatory outputs.
- A long document is not automatically stronger. Follow every page limit and make the required one-page sections genuinely one page.

### C. Eastlake High School, Team 21882-1 — 2025 national third-place portfolio

**Placement and identity verification**
- The official 2025 National TSA results portal lists Eastlake High School, Team #1, Washington, in third place for high-school Data Science & Analytics: https://tsamembership.registermychapter.com/finalplacement/ntc2025 (Data Science & Analytics HS table).
- Washington TSA's official DSA page labels the linked Google Drive artifact as “2025 State 1st Place Winner” and links the exact file `Data Sci Research Presentation.pdf`: https://www.washingtontsa.org/high-school-events/data-science-and-analytics.
- The recovered PDF title page states “2024-2025”, Team ID Number `21882-1`, and member numbers `21882077 & 21882081`. The national results identify Eastlake Team #1; the Washington artifact is Eastlake Team 21882-1, a strong chapter/team-number crosswalk. The PDF is therefore treated as the 2025 national third-place portfolio, not merely a state example.
- Library artifact: `Eastlake_HS_2025_Team_21882-1_Portfolio.pdf`, 38 pages. The title page was inspected. Pages 36-38 were inspected: page 37 contains Next Steps and page 38 Works Cited. No standalone one-page poster appears in the recovered PDF. The national poster artifact remains missing.
- File source: https://drive.google.com/file/d/1dn9ILxyVND-hia2A5OmpHKhnF54tluLw/view

**What works**
- The issue is socially significant and connects historical redlining maps with current demographic, housing, and environmental data.
- It uses multiple resource types, including archival maps, Census/demographic data, housing data, and environmental-burden data.
- It includes geographic maps and a comparative city case study.
- The conclusion/next-steps pages attempt to translate descriptive results into further research and policy questions.

**Weaknesses and lessons**
- The scope is broad: Seattle, Detroit, Austin, historical redlining, gentrification, housing prices, environmental burden, and fair-housing testing. Our project must keep one primary question and use secondary analyses only to explain it.
- Some passages move from association to causal language, including claims that observed differences are a “direct consequence” of redlining. Our conclusions must not claim causation from descriptive comparisons.
- The methods must define each derived indicator and selection rule before presenting results. Our smoke-episode and target-selection rules must be frozen before confirmatory outputs.
- The document is 38 pages. Length is not a substitute for clarity, and every current page limit must be followed.
- The poster is not present in the recovered file. Do not treat the portfolio PDF as the missing national poster.

### D. “An Elementary Treatise Regarding the Rise in Housing Prices” — 2025 National Conference artifact

**Classification:** National-conference artifact; placement not verified. Do not call it a winner.  
**Artifact:** 34-page portfolio with a digital poster.  
**Topic:** Housing prices and economic indicators.

**What works**
- It brings together several data sources and attempts to connect housing prices with macroeconomic and demographic variables.
- It includes a data dictionary, methods, results, poster, and supporting appendices.
- It shows how multiple datasets can support a larger social/economic question.

**Weaknesses and lessons**
- Several statements about the causes of housing inflation are stronger than the observational analysis can establish. Avoid causal language unless the design identifies a causal effect.
- Do not confuse a national-conference entry with a national placement. The placement remains unknown.
- Do not copy its graphics or broad explanatory claims. Our analysis must be traceable to measured PM2.5 data and a pre-specified comparison.

### E. 2021 Washington TSA examples

- **Team 2037-1:** 18-page state-level reference artifact; useful as a historical example of data documentation and a complete research narrative, but it predates the current guide and AI-reflection requirement.
- **Team 2078-1:** 39-page artifact with conflicting placement metadata in the archive. Do not use it as a verified winner until the placement is independently resolved.

## 3. What the official 2027–2028 rating form actually rewards

The 2027–2028 guide applies to the 2027 National TSA Conference. Its DSA event is scored out of 230 points:

### Tier 1 — Documentation portfolio: 80 points

| Criterion | Multiplier | Maximum |
|---|---:|---:|
| Portfolio organization/completeness | ×1 | 10 |
| Introduction, Data Overview, Data Dictionary | ×1 | 10 |
| Purpose and Methods | ×1 | 10 |
| Results | ×2 | 20 |
| Conclusions and Next Steps | ×1 | 10 |
| Quality, Effectiveness, and Mechanics | ×1 | 10 |
| Resources and AI Reflection | ×1 | 10 |
| **Total** | | **80** |

**Strategic implication:** Results is the single largest portfolio criterion. A sophisticated pipeline with no real confirmatory results cannot earn the full 20 points for Results. The AI Reflection is a full 10 points and must be specific, ethical, and evidence-based.

### Tier 2 — Digital poster presentation: 70 points

| Criterion | Multiplier | Maximum |
|---|---:|---:|
| Definition and Explanation of the Issue | ×1 | 10 |
| Explanation of Impacts | ×1 | 10 |
| Supporting Information | ×2 | 20 |
| Research, References, and Resources | ×1 | 10 |
| Creativity | ×1 | 10 |
| Aesthetics and Artisanship | ×1 | 10 |
| **Total** | | **70** |

**Strategic implication:** Supporting Information is the largest poster criterion. A large, readable, accurately labeled result figure is more valuable than decorative complexity. The poster must still include the required purpose, issue definition, impacts, supporting information, and research/references/resources.

### Semifinal — Visualization and synopsis: 80 points

| Criterion | Multiplier | Maximum |
|---|---:|---:|
| Conceptualization | ×2 | 20 |
| Creativity | ×2 | 20 |
| Aesthetics and Artisanship | ×1 | 10 |
| Graphical Representations | ×2 | 20 |
| Originality | ×1 | 10 |
| **Total** | | **80** |

**Strategic implication:** the semifinal is not merely a data-cleaning speed test. The scoring heavily rewards a clear concept, inventive visualization, and excellent graphical representation. Practice on unrelated mock datasets is appropriate; do not pre-start or pre-build an entry using the actual on-site challenge dataset, because the guide says work must be completed at the conference and pre-started entries are disqualified.

## 4. Required portfolio and poster compliance

The official guide requires this portfolio order:
1. Title page (event, conference city/state, year, team ID).
2. Table of contents.
3. Introduction and Data Overview (one page).
4. Data Dictionary (maximum two pages; only fields used in analysis; field name, type, description, example).
5. Methods (one page).
6. Results.
7. Conclusions (maximum two pages).
8. Next Steps (one page).
9. Appendix.
10. Citations for all ideas, fonts, and images.
11. Student Copyright Checklist (one page).
12. Photo/Film/Video Consent forms, if applicable.
13. Bibliography in a professional style.
14. Resources and AI Reflection (maximum four pages).

The bibliography must use a professional style; failure to do so is a 20% rules violation. At least three different types of resources are required.

The digital poster must be a one-page PDF and include visuals. Required content: purpose, definition/explanation of the issue, impacts, supporting information, and research/references/resources.

The national conference is June 23–27, 2027, at Rosen Shingle Creek, Orlando, Florida (“Forward to Fifty”). The DSA annual theme is separate: use one AI-generated dataset related to Climate and Environmental Sustainability. The North Carolina state conference is April 15–17, 2027, at the Sheraton Greensboro at Four Seasons; registration closes February 26, 2027.

## 5. What our project should do better than these accessible benchmarks

1. **One memorable question.** Can a general-purpose AI reconstruct a withheld smoke-related PM2.5 peak when nearby monitors read lower?
2. **A real, audited dataset.** At least 500 distinct target site-days as the project's conservative safeguard; one row per physical target, not inflated by repeats or prompt arms.
3. **A data dictionary that matches the final export exactly.** No example columns that are not in the submitted file; no mock schema.
4. **A one-page methods explanation plus a simple workflow diagram.** Show the withheld target, neighbor inputs, five prompt conditions, IDW baseline, and independent scoring key.
5. **A result story with uncertainty and cost.** Show missed highs, false alarms, missing answers, repeat stability, and nearest-neighbor distance. Do not cherry-pick a single favorable metric.
6. **A source-verified case study.** Show the monitor value, date, nearby monitors, HMS/weather context, AI predictions, IDW prediction, and why the case is or is not a valid wildfire-smoke episode.
7. **No causal overclaiming.** Distinguish observed association, model prediction, and actual causal impact.
8. **A complete AI Reflection.** List the tools, model versions, prompts, decisions accepted/rejected, human checks, and ethical limits.
9. **A clean one-page poster.** One dominant result chart, one method visual, one case study, one impacts panel, readable labels, and citations.
10. **A rehearsed six-minute talk and a separate two-hour visualization practice.** Keep the semifinal practice on mock datasets only.

## 6. Source records

- Official 2027–2028 DSA guide and rating form: https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf
- Official 2027 National TSA Conference: https://tsaweb.org/events/2027/06/23/default-calendar/2025-national-tsa-conference
- Official DSA annual theme: https://tsaweb.org/competitions/themes-and-problems
- Official 2026 national placements: https://tsamembership.registermychapter.com/finalplacement/ntc2026
- North Carolina TSA 2027 State Conference: https://www.nctsa.org/state-conference
