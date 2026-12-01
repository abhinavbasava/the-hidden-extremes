# Research register (v12, Nov 29, 2026)

Started from ChatGPT's Nov 28 register. The **Checked** column says who verified
what and how. "Exists" means the record and title were confirmed, not that the
full text was read. Read the full paper before citing a specific number in the
portfolio, and cite only what the check supports.

## Data and agencies

| Source | Use | Checked |
|---|---|---|
| [EPA PM2.5 data advisory (Aug 26, 2024)](https://aqs.epa.gov/aqsweb/airdata/Data_Advisory_PM25_88101_Pregen_Files.pdf) | Exclude T640/T640X method codes 236/238 | ChatGPT read the PDF (Nov 28). Claude's tools could not open it; consistent with EPA's May 13, 2024 T640 quick reference, which Claude read |
| [EPA AirData files](https://aqs.epa.gov/aqsweb/airdata/download_files.html) | Regulatory source | Used directly; raw archive hashes in `pilot/raw_sources_manifest.csv` |
| [NC DEQ exceptional-events demonstration](https://www.deq.nc.gov/about/divisions/air-quality/air-quality-planning/attainment/2024-pm25-annual-standard/exceptional-events-demonstration-support-attainment-designation-recommendations-2024-annual-pm25) | NC June-July 2023 Canadian smoke case | ChatGPT (final submission Feb 6, 2025); not rechecked by Claude this round |

## Wildfire smoke and conventional estimation

| Source | Use | Checked |
|---|---|---|
| Burke et al. 2023, *Nature*, [10.1038/s41586-023-06522-6](https://doi.org/10.1038/s41586-023-06522-6) | Motivation | Claude: Stanford's release says smoke erased "about a quarter of the average air quality improvement" since 2000 and slowed or reversed trends in 35 states |
| Law et al. 2025, *Communications Earth & Environment*, [10.1038/s43247-025-02314-0](https://doi.org/10.1038/s43247-025-02314-0) | Economic context only | Claude: OSU release gives 15,000 climate-attributable wildfire-PM2.5 deaths, a $160 billion burden, 2006-2020. External context; the project calculates no savings |
| Vu et al. 2022, *Remote Sensing of Environment* 271:112890, [10.1016/j.rse.2022.112890](https://doi.org/10.1016/j.rse.2022.112890) | Underestimation at high PM2.5 is a known problem | Claude (PubMed abstract): Camp Fire random forest used SMOTE oversampling "to reduce model underestimation at high PM2.5 levels"; cites sparse monitors near plumes |
| Raffuse, O'Neill and Schmidt 2024, *GMD* 17:381-397, [10.5194/gmd-17-381-2024](https://doi.org/10.5194/gmd-17-381-2024) | Conventional smoke estimation | Claude (v10): "sometimes underestimates the highest concentrations" |
| Orr et al. 2025, *EHP* 133(6):066001, [10.1289/EHP15672](https://doi.org/10.1289/EHP15672) | Total vs smoke-specific PM2.5 | Claude (v10, PubMed) |
| Johnson and Garcia-Menendez 2022, *GeoHealth* 6(1), [10.1029/2021GH000526](https://doi.org/10.1029/2021GH000526) | NC 2016 smoke uncertainty | Claude (v10, PubMed); abstract does not name IDW or kriging |
| Yu et al. 2026, *ES&T* 60(34), [10.1021/acs.est.6c04403](https://doi.org/10.1021/acs.est.6c04403) | Co-occurring PM2.5/ozone extremes | Claude (v9): abstract describes a Bayesian neural field, not modified IDW |
| Considine et al. 2023, [10.1021/acs.est.2c06288](https://doi.org/10.1021/acs.est.2c06288) | Model error during smoke | ChatGPT; not rechecked by Claude |
| Liu et al. 2024, [10.1071/WF23148](https://doi.org/10.1071/WF23148) | HMS overhead does not prove surface smoke | ChatGPT; not rechecked by Claude. Central to adjudication: read in full |
| McGuire et al. 2026, *JGR Atmospheres*, [10.1029/2026JD046306](https://doi.org/10.1029/2026JD046306) | Monitor spacing during smoke | Claude (v9) |

## AI, imputation and contamination (closest competitors)

| Source | Use | Checked |
|---|---|---|
| [arXiv 2603.22332](https://arxiv.org/abs/2603.22332) | Closest: general-purpose LLM imputation | Claude: exists ("Large Language Models for Missing Data Imputation: Understanding Behavior, Hallucination Effects, and Control Mechanisms"); findings not yet read |
| [arXiv 2607.07951](https://arxiv.org/abs/2607.07951) | Foundation models, California wildfire PM2.5 forecasting | Claude: exists (title matches); forecasting, not same-day reconstruction |
| [arXiv 2510.20351](https://arxiv.org/abs/2510.20351) | Latent knowledge of public tables (contamination) | Claude: exists ("Evaluating Latent Knowledge of Public Tabular Datasets in Large Language Models") |
| [arXiv 2510.02625](https://arxiv.org/abs/2510.02625) (TabImpute) | Specialized imputation; future work | ChatGPT; not rechecked |
| [Bordt et al., arXiv 2403.06644](https://arxiv.org/abs/2403.06644) | Tabular memorization tests | ChatGPT; not rechecked |
| [TabPFN, *Nature* 2025](https://doi.org/10.1038/s41586-024-08328-6) | Specialized tabular model; future work | ChatGPT; not rechecked |
| [Location encoders for PM2.5, 2025](https://doi.org/10.1080/15481603.2025.2594797) | Identifier ablation context | ChatGPT; not rechecked |
| [PM2.5 imputation, *Sci Rep* 2026](https://www.nature.com/articles/s41598-026-55848-4) | Sensor imputation, different task | ChatGPT; not rechecked |
| [Sparse monitoring imputation](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697988/) | Specialized methods exist | ChatGPT; not rechecked |
| AirGPT (Li, Chen and Xu 2026), [10.1016/j.inffus.2025.103730](https://doi.org/10.1016/j.inffus.2025.103730) | Specialized trained framework | Claude (v8) |

## Statistics

| Source | Use | Checked |
|---|---|---|
| Bahadur and Savage 1956, *Ann. Math. Statist.* 27(4):1115-1122, [Project Euclid](https://www.projecteuclid.org/euclid.aoms/1177729795) | No test of a mean holds its level for every distribution with UNBOUNDED support. v12 correction: our family differences are bounded in [-1, 1], so the theorem does not forbid distribution-free intervals here; it explains why the t rule needs an assumption only in the unbounded case | Claude: title and venue confirmed; scope corrected v12 via Romano and Wolf 2000 |
| Romano and Wolf 2000, *Ann. Statist.* 28(3):756-778, "Finite sample nonparametric inference and large sample efficiency", [PDF](https://www.econ.uzh.ch/dam/jcr:ffffffff-935a-b0d6-0000-00003463ae9d/annalsRomano.pdf) | With support on a known compact set, finite-sample valid, bounded intervals for a mean exist (the restriction Bahadur and Savage require) | Claude (v12): read the abstract and introduction |
| Hoeffding 1963, *J. Amer. Statist. Assoc.* 58(301):13-30 | (1) The conservative distribution-free family interval the scorer prints (half-width 2 sqrt(log(40)/2n): ±0.579 for 22 families); it still assumes independent families (v13 wording). (2) Theorem 4 extends the bound to sampling without replacement: the basis of the v13 conservative frame bound, sqrt(2 log 40 sum a²/n) over sampled cells (±9.3 points at 200 km, cap 15) | Standard result; both formulas checked by unit tests and an e2e hand check |
| Waudby-Smith and Ramdas 2024, *J. R. Statist. Soc. B* 86(1), "Estimating means of bounded random variables by betting", [NSF PAR](https://par.nsf.gov/biblio/10379214) | Narrower distribution-free intervals exist (so Hoeffding is sufficient, not necessary) | Claude (v12): record and title confirmed; method not implemented |
| Waudby-Smith and Ramdas 2020, "Confidence sequences for sampling without replacement", NeurIPS 33, [arXiv:2006.04347](https://arxiv.org/abs/2006.04347) | Finite-population uncertainty without claiming generalization to other fires: tighter than the Hoeffding frame bound, which v13 uses for simplicity | ChatGPT (v12 audit); Claude (v13): title and venue confirmed; not implemented |
| Romano 2004, *Scand. J. Statist.* 31(4):567-584 | Non-uniform behavior of the t-test | Claude: title confirmed |
| Lakens 2017, [10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177) | Equivalence bounds; absence of evidence | ChatGPT; not rechecked |
| MacKinnon, Nielsen and Webb 2023, [10.1016/j.jeconom.2022.04.001](https://doi.org/10.1016/j.jeconom.2022.04.001) | Cluster-robust inference, few clusters | Claude (v9) |
| Cameron and Miller 2015, *J. Human Resources* 50(2) | Few-cluster bootstraps | Claude (v9) |
| Roberts et al. 2017, [10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881) | Blocked validation | Earlier versions; not rechecked |

## Competition

| Source | Use | Checked |
|---|---|---|
| [TSA themes](https://tsaweb.org/competitions/themes-and-problems), [updates](https://tsaweb.org/Competitions/Competition-Updates) | 2026-27 theme | ChatGPT; re-read the official guide PDF before submission |
| [Official guide, 2027 & 2028 national conferences, Data Science and Analytics](https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf) | Current rubric: printed pp. 151-153, 80/70/80 = 230 points | ChatGPT (v11 audit, page-cited). Claude's v11 doubt about the "2027-28" label was wrong (v12). The 2025 & 2026 guide had 70/90/80 = 240 (pp. 139-141). Abhinav: open the PDF and confirm the pages before quoting |
| [2025 national results](https://tsamembership.registermychapter.com/finalplacement/ntc2025) | TJHSST 1st, Palos Verdes Peninsula 2nd, Eastlake 3rd | ChatGPT; Claude cannot open this page |
| [LWSD, June 3, 2025](https://eas.lwsd.org/students-and-families/school-news/news-details/~board/students-and-schools/post/lwsd-students-excel-at-state-technology-conference-2025) | Eastlake state 1st (Sharma, Singitham) | Claude (v10) |
| [GCPS, Sep 25, 2024](https://www.gcpsk12.org/news-details/~board/news-releases/post/two-paul-duke-stem-high-students-win-national-tsa-competition) | 2024 national 1st: Paul Duke STEM (Meagan Harris, Rohan Kumar), microplastics in yeast, on-site analysis | Claude (v11) |
| [WA TSA archive](https://www.washingtontsa.org/high-school-events/data-science-and-analytics) | 2025 and 2026 state 1st portfolios | Claude (v9) |
| [NCTSA regionals](https://www.nctsa.org/regional-conferences) | Eastern Region, Feb 12, 2027, ECU | Claude (v11). The page lists no submission deadline; read the linked 2027 Call to Conference |
| [NCTSA state](https://www.nctsa.org/state-conference) | Apr 15-17, 2027, Greensboro | ChatGPT; not rechecked this round |
| [TSA CE archive](https://www.tsace.org/state-conferences-projects/national-tsa-conferences-projects), [2026 Top 24 competitor](https://www.lucasweatherwax.com/tsa) | Examples | ChatGPT; not rechecked |

## Added in v13 (ChatGPT v12 audit and Claude's checks)

| Source | Use | Checked |
|---|---|---|
| Gebru et al. 2021, "Datasheets for Datasets", *Commun. ACM* 64(12):86-92, [10.1145/3458723](https://doi.org/10.1145/3458723) | Structure of `portfolio/DATASHEET_DRAFT.md` | ChatGPT (v12); Claude (v13): CACM December 2021 record and DOI page confirmed ([CACM](https://cacm.acm.org/research/datasheets-for-datasets)) |
| NIST AI 600-1, *AI RMF: Generative AI Profile*, July 2024, [10.6028/NIST.AI.600-1](https://doi.org/10.6028/NIST.AI.600-1) | Risk vocabulary (confabulation, information integrity, provenance) for the AI Reflection | ChatGPT (v12); Claude (v13): [NIST record](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) and [PDF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) confirmed |
| [EPA exceptional-events analysis tools](https://www.epa.gov/air-quality-analysis/exceptional-events-analysis-and-visualization-tools) | Review evidence; HYSPLIT trajectory layer covers 2023-2025 only | ChatGPT (v12); Claude (v13): coverage limit confirmed |
| [EPA PM2.5 tiering tool](https://www.epa.gov/air-quality-analysis/pm25-tiering-tool-exceptional-events-analysis) | A flagged record is a lead, not proof of smoke | ChatGPT (v12); Claude (v13) |
| [EPA EMBER](https://www.epa.gov/air-quality-analysis/expedited-modeling-burn-events-results-ember) | Modeled burn-event results; published runs cover ozone (2021-2025), so not PM2.5 evidence | ChatGPT (v12); Claude (v13) |
| Schollaert et al. 2025, "Air Quality Impacts of the January 2025 Los Angeles Wildfires: Insights from Public Data Sources", *Environ. Sci. Technol. Lett.* 12(8):911, [ACS](https://pubs.acs.org/estlcu/article/12/8/911/3677352/Air-Quality-Impacts-of-the-January-2025-Los), [author PDF](https://nwfirescience.org/sites/default/files/publications/schollaert-et-al-2025-air-quality-impacts-of-the-january-2025-los-angeles-wildfires-insights-from-public-data-sources.pdf) | Evidence lead for episode E028 | ChatGPT (v12); Claude (v13): title and venue confirmed |
| [Claude Haiku 5.5 overview](https://platform.claude.com/docs/en/models/haiku-5-5/overview), [effort](https://platform.claude.com/docs/en/build-with-claude/effort), [model IDs](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions), [deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations), [API 2026-10-21 migration](https://platform.claude.com/docs/en/api/migration-2026-10-21) | Model choice and generation settings: `claude-haiku-5-5` is a pinned snapshot; adaptive thinking on by default, default effort medium, thinking counts toward max_tokens; thinking can be disabled at effort high or below; omit temperature, top_p, top_k; retirement not before Oct 7, 2027; $0.10/$0.50 per million tokens for prompts under 100K. Haiku 4.5's "not sooner than Oct 15, 2026" date has passed | Claude (v13), read Nov 29, 2026 |
