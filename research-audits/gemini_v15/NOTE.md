# Gemini audit (received Dec 1, 2026, after v15): Claude's verification

Gemini audited from the project description only: it says the zip, bundle and documents were not attached, and it
marks claims VERIFIED, REPORTED or BLOCKED. Claude checked every claim against the v15 code and data, the official
TSA guide and themes page, the CFR, EPA pages and the cited papers. The chat text is not stored (AGENTS.md).

## Classification

Totals: 6 correct and important, 9 correct but minor, 9 partially correct, 10 already addressed, 1 unsupported,
1 incorrect (36 points).

| # | Gemini claim | Verdict | Evidence and v16 action |
|---|---|---|---|
| 1 | IDW ceiling: a convex combination never exceeds its largest input | Already addressed (the core idea) | — |
| 2 | Figure arithmetic: 30.3%, 12.5%, 10.3%, 67.6%, 52.6%, 37.5%, 8.5%, 6.4x; plus "4.4x share enrichment" (37.5 / 8.5) | Correct but minor | Already in v15; 4.4x is the same fact as a ratio of shares |
| 3 | 2021-2025 data predate the June 2026 cutoff; a probe cannot prove absence; no post-cutoff holdout | Correct and important (holdout already planned in v15) | `portfolio/STUDY2_POSTCUTOFF_PLAN.md`; probe controls |
| 4 | Q3 2026 AQS data are due Dec 31, 2026 (40 CFR 58.16), so "certified" post-cutoff data arrive Jan-Feb 2027 | Partially correct | EPA: agencies have 90 days after each quarter to submit, and until May 1 to certify (epa.gov). Jan-Feb 2027 data will be submitted, not certified; the AQS API page says data can take 6 months or more. Study 2 plan says so |
| 5 | Unfrozen effort and default adaptive thinking would break reproducibility | Already addressed (v13; the concern is right) | The plan, generator and approval row fix effort and thinking; postflight refuses 1% or more max_tokens stops |
| 6 | Theme says "one AI-generated dataset"; package all outputs as one structured file | Correct and important (theme text verified) | Already true (`generations.csv` holds every answer, with model and prompt hash); v16 adds `portfolio/THEME_COMPLIANCE.md` with the exact theme text and wording to use |
| 7 | National TSA will not interpret themes | Correct but minor | Coordinator email already asks; question 4 narrowed after reading the guide |
| 8 | 150 km config vs 200 km figures | Already addressed | Labeled proposed since v13; team decides Dec 15 |
| 9 | Figure 1b is partly mechanical (screen definition) | Already addressed (v15; the point is right) | Figure says "a selection effect, not a cause" |
| 10 | IDW is a straw man; the regression must get the same features as arm B on a log scale | Partially correct | The regression already fits log(PM2.5 + 1) with neighbors, distance, plume, weather and season (`comparator_lib.py`). New: it lacks wind direction and neighbor bearings, which arm B sees. Stated as an asymmetry in the decisions memo; optional upwind feature at the post-decision rebuild |
| 11 | Miss rate is gameable by over-prediction; add a false-alarm guardrail and SEDI | Correct and important | v16: the verdict prints both methods' false-alarm rates with every miss result; SEDI added to the scorecard (formula checked by the e2e). Kept as reported, not a second test, so the plan gains no new hypothesis test |
| 12 | EPA truncates daily PM2.5 to one decimal before comparing with 35.5 (40 CFR 58 App. G) | Partially correct (rule right; no case flips) | App. G 3.4: "PM2.5 - truncate to 1 decimal place". On the 0.1 grid, truncate-then-compare equals comparing the raw value, which the code does; the only possible disagreement is 3-decimal rounding of IDW in [35.4995, 35.5): none in 2018-2025. v16: the sampler refuses such a value; golden test added |
| 13 | Averaging collocated POCs can flip borderline days | Partially correct | Median across instruments is a documented v10 choice; EPA's NAAQS uses a primary-monitor rule. The v15 truth-instrument sensitivity covers the case that matters (T640 vs filter) |
| 14 | Episodes not adjudicated; HMS can show smoke aloft (Liu et al. 2024) | Correct and important (the team's P0) | Liu et al. also found Medium/Heavy plumes match surface smoke best in the West, which supports our rule; review packet gains look-alike rules (winter inversion, dust, fireworks, single optical monitor) |
| 15 | Spatial and temporal autocorrelation; about 22 families | Already addressed | Family unit, frame bound, Q1 as an assumption-dependent diagnostic |
| 16 | Silent estimator fallback; zero-error intervals under a census | Correct and important (the fallback half was fixed in v15) | v16: a direction needs all three single-repeat estimates on the same side; a zero-width bound is labeled as such, with the generation range beside it |
| 17 | One small model; Haiku 5.5 scores 98.9% on OTIS Mock AIME and 23.8% on SimpleQA Verified (67th of 76) | Partially correct | DataLearner lists SimpleQA Verified 23.80 (rank 62 of 69, not 67 of 76); no AIME figure found. Irrelevant to the design |
| 18 | Right-skewed PM2.5: a linear compression slope is dominated by outliers | Already addressed | The slope is fit on log(PM2.5 + 1), design-weighted |
| 19 | Prompts must not mention 35.5, USG+, "extreme" or order neighbors by value | Already addressed | Checked every template: no threshold or severity words; neighbors listed by distance |
| 20 | PurpleAir: use the EPA extreme-smoke extension, "Wallace et al. (2022), Sensors 10.3390/s22249669" | Partially correct (content right, citation wrong) | That DOI is Barkjohn, Holder, Frederick and Clements (2022), already cited in the review packet |
| 21 | 391 highs exceed 22 x 15 = 330, a documentation contradiction | Incorrect | The cap applies per cell and ceiling highs are a census: 177 ceiling highs + 214 capped open highs = 391 (`registry_cells.csv`) |
| 22 | Missing or non-numeric outputs must count, not be dropped | Already addressed | Unparsed answers count as misses on high days; bounds on low days; missingness reported |
| 23 | Mammoth Lakes case: verify it is 88101 PM2.5, not PM10; an EE demonstration exists | Partially correct (Claude went further in v15) | It is 88101, from a T640X alone, reading about twice its collocated filter; the district lists a Sept-Oct 2020 EE demonstration for Mammoth Lakes (file too large to open; Mammoth Lakes' plans concern PM10). Spanish Fork replaces it |
| 24 | Page limits: Methods 1 page, Introduction/Data Overview 1, Conclusions 2; Results x2 | Correct but minor | Also: Data Dictionary 2, Next Steps 1, AI Reflection up to 4 |
| 25 | Semifinal: Communication of Concept x2, Creativity x2, Layout x1, Graphical Originality x1 | Partially correct | Guide: Conceptualization, Creativity and Graphical Representations x2; Aesthetics/Artisanship and Originality x1. Gemini missed that TSA provides no internet and no electricity (hotspot allowed); semifinal plan updated |
| 26 | Poster impacts: environmental, economic, social, ethical | Correct but minor | Poster rubric verified ("environmental, economic, social, and/or ... ethical") |
| 27 | Dates: NC registration Dec 1-Feb 26; Eastern Regionals Feb 12; State Apr 15-17; national upload May 17-19; Nationals Jun 23-27, Orlando | Unsupported as of today | Feb 12 at ECU verified earlier; the others could not be confirmed from official pages today. Partners confirm with the advisor |
| 28 | "Identical 120 hidden extremes at 150 and 200 km because the neighbor sets are identical" | Partially correct | The sets change for 138 of the 2,358 common targets (`radius_validation.csv`). A wider radius only adds farther neighbors, so a target cannot become hidden; none of the 120 hidden extremes gained a neighbor at 35.5 or more, so the count stays 120 |
| 29 | Report inter-rater Cohen's kappa | Correct but minor | v16: `09_merge_reviews.py` writes observed agreement and kappa before anything is settled; unit test and e2e check |
| 30 | Log usage tokens and request IDs; freeze temperature | Already addressed | The generator records message ID, input and output tokens, returned model; temperature omitted by design (Haiku 5.5 accepts only the default) |
| 31 | Use the Batch API (50% cheaper) | Correct but minor (not adopted) | Saves about $1; would change the frozen generator's order, retry and resume logic |
| 32 | Never mention "35.5" in prompts; ask only for a number | Already addressed | Row 19 |
| 33 | New sources: Ferro and Stephenson 2011; Childs 2022; Cleland 2020/2021; Aguilera 2021; Barkjohn 2021/2022; EPA 2024 AQI | Correct but minor | All exist (Cleland 2021 GeoHealth opened; the 2020 ES&T paper not opened). Aguilera: Gemini's ranges mix methods; the paper's headline is 10.0% (95% CI 3.5-16.5) more respiratory admissions per 10 µg/m³ of wildfire PM2.5 vs 0.76% for all PM2.5, Southern California, non-summer months. 2024 AQI breakpoints verified in App. G |
| 34 | Bordt et al. 2024 is the COLM paper, arXiv 2404.06209 | Correct but minor | We cited the earlier workshop version (2403.06644); both now listed, COLM first |
| 35 | Feng et al. 2025: climate change drove 58% of the 2010-2020 smoke PM2.5 increase; smoke was 62% of PM2.5 in 2020 | Correct but minor | PMC12704757; the 62% is the western-US annual mean, a GEOS-Chem estimate |
| 36 | Biggest danger: sophistication mistaken for readiness | Correct and important | Same as Claude's v15 warning: the reviews and the first real requests matter most |

## Claude's own errors found this round

1. The semifinal plan said internet access "is not guaranteed" and told the team to practice without AI help. The
   guide says AI tools are permitted, internet is not provided (a hotspot is allowed) and electricity is not provided.
2. The register cited only the workshop version of Bordt et al.; the peer-reviewed version is COLM 2024.
3. v14-v15 never stated that the regression comparator lacks the wind direction and neighbor bearings that arm B
   sees. A judge asking "was the comparison fair?" deserved that sentence.
