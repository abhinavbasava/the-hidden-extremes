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
| [EPA AQS Technical Note: Guidance on the Use of Parameter Occurrence Codes](https://www.epa.gov/aqs/aqs-tech-note-poc-6-28-13) | Explains that POCs identify individual monitors/samplers but POC number is not a primary-monitor designation; Appendix N site records use a designated primary monitor augmented by collocated values | Claude (Dec 2, 2026, full EPA page): read §§ Summary and PM2.5 data calculations |
| [EPA AQS Data Dictionary](https://aqs.epa.gov/aqsweb/documents/AQS_Data_Dictionary.html) | Defines POC and explicitly says POC 1 does not mean the primary monitor | Claude (Dec 2, 2026, official dictionary page) |
| [40 CFR Part 50, Appendix N](https://www.law.cornell.edu/cfr/text/40/appendix-N_to_part_50) | Defines the designated-primary-monitor and collocated-monitor augmentation rule for PM2.5 site records | Claude (Dec 2, 2026, current CFR text via search result; re-open before quoting details in final portfolio) |
| [EPA Sampling Methods for Criteria Pollutants](https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html) | Dated 2026-12-01 PM2.5 88101 method-code lookup; codes 184, 195, 203, 273 and T640 variants checked against official analysis descriptions | Claude (Dec 2, 2026, official table) |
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
| Considine et al. 2023, *ES&T* 57(8), [10.1021/acs.est.2c06288](https://doi.org/10.1021/acs.est.2c06288), [PMC10288567](https://pmc.ncbi.nlm.nih.gov/articles/PMC10288567/) | Motivation: the specialized ML products health studies use also fail on extremes | Claude (v14, abstract): two ML PM2.5 products "tend to severely under-predict PM2.5 on high-pollution days"; calls for error quantification "with special attention to extreme events" |
| Liu et al. 2024, [10.1071/WF23148](https://doi.org/10.1071/WF23148) | HMS overhead does not prove surface smoke | ChatGPT; not rechecked by Claude. Central to adjudication: read in full |
| McGuire et al. 2026, *JGR Atmospheres*, [10.1029/2026JD046306](https://doi.org/10.1029/2026JD046306) | Monitor spacing during smoke | Claude (v9) |

## AI, imputation and contamination (closest competitors)

| Source | Use | Checked |
|---|---|---|
| Mangussi, Pereira, Lorena and Abreu 2026, [arXiv 2603.22332](https://arxiv.org/abs/2603.22332) (journal: AI Open) | Closest: zero-shot LLM imputation across 29 datasets | Claude (v14, full text): Gemini 3.0 Flash and Claude 4.5 Sonnet beat MICE and missForest on public real datasets but lose on synthetic ones; "LLM effectiveness is driven by semantic context rather than purely statistical reconstruction"; hallucinations rise when context is unfamiliar. Predicts our identifier effect and makes the masked arms essential |
| [arXiv 2607.07951](https://arxiv.org/abs/2607.07951) | Foundation models, California wildfire PM2.5 forecasting | Claude: exists (title matches); forecasting, not same-day reconstruction |
| [arXiv 2510.20351](https://arxiv.org/abs/2510.20351) | Latent knowledge of public tables (contamination) | Claude: exists ("Evaluating Latent Knowledge of Public Tabular Datasets in Large Language Models") |
| [arXiv 2510.02625](https://arxiv.org/abs/2510.02625) (TabImpute) | Specialized imputation; future work | ChatGPT; not rechecked |
| Bordt, Nori, Rodrigues, Nushi and Caruana 2024, "Elephants Never Forget: Testing the Limits of LLM Memorization", COLM 2024, [peer-reviewed arXiv 2404.06209](https://arxiv.org/abs/2404.06209) | Method of `pilot/19_memorization_probe.py`; prefer the peer-reviewed COLM version over the earlier workshop/preprint record | Claude (v14/v16, full text): header, row-completion, feature-completion and first-token tests; test power is difficult to estimate; positive evidence and negative evidence must be interpreted asymmetrically |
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

## Added in v14 (Claude's topic-by-topic search, Nov 30, 2026)

Searched: Firecrawl research index (arXiv, PubMed, PMC), Consensus (400M papers), web. No study found that
evaluates a general-purpose LLM reconstructing withheld regulatory PM2.5 readings during wildfire smoke. Say
"in our searches of <databases> through Nov 30, 2026", never "first".

| Source | Use | Checked |
|---|---|---|
| Manvi et al. 2024, "GeoLLM", ICLR, [arXiv 2310.06213](https://arxiv.org/abs/2310.06213) | Why named arms may help: LLMs hold geographic knowledge that bare coordinates cannot unlock | Claude (full text): nearby place names improved GPT-3.5 by 3.3x in Pearson r² over coordinates alone |
| Perez 2026, [arXiv 2609.39437](https://arxiv.org/abs/2609.39437) | Faithfulness to supplied context vs parametric recall: the question behind our new exceeds-max-neighbor metric | Claude (full text): "once the right context is supplied, does the model reason from it, or override it with its own parametric recall?" |
| Tang et al. 2026, GeoGR², [arXiv 2508.04080](https://arxiv.org/abs/2508.04080) | Instance-wise LLM prompting ignores spatial dependence and favors populous regions | Claude (abstract) |
| Lou and Sun 2024, [arXiv 2412.06593](https://arxiv.org/abs/2412.06593); Huang et al. 2025, [arXiv 2505.15392](https://arxiv.org/abs/2505.15392); AnchorBench 2026, [arXiv 2608.14320](https://arxiv.org/abs/2608.14320) | Numbers in a prompt pull LLM estimates toward them: the AI may anchor on neighbor readings and inherit IDW's ceiling | Claude (abstracts) |
| Vacareanu et al. 2024, [arXiv 2404.07544](https://arxiv.org/abs/2404.07544) | LLMs (including Claude 3) can regress from in-context examples | Claude (abstract) |
| Ting 2024, [arXiv 2412.05806](https://arxiv.org/abs/2412.05806) | Why ML predictions compress extremes (input error); grounds the compression slope | Claude (abstract) |
| Huang et al. 2026, Research Square, [Consensus record](https://consensus.app/papers/details/w:01cef578-1e68-4498-969b-8d6053e004fa/) | Closest wildfire competitor: time-series foundation models, zero-shot and fine-tuned, never beat a trained BiLSTM on California wildfire PM2.5; exceedance F1 at AQI thresholds; leave-one-incident-out (our family unit's analog) | Claude (abstract; probably the same work as arXiv 2607.07951 above) |
| Just et al. 2025, XIS-PM2.5, [PMC12498301](https://pmc.ncbi.nlm.nih.gov/articles/PMC12498301/) | IDW is a component of a current US daily PM2.5 model (XGBoost-IDW Synthesis), so the IDW baseline is not a straw man | Claude (abstract) |
| Wang et al. 2025, *Remote Sensing*, [PMC12889882](https://pmc.ncbi.nlm.nih.gov/articles/PMC12889882/) | Existing daily PM2.5 products "have limited precision, especially on high-concentration days" | Claude (abstract) |
| Childs et al. 2022, *ES&T*, daily smoke PM2.5 | Motivation: people with at least one smoke day above 100 µg/m³ per year rose 27-fold in a decade | Claude (abstract via Consensus) |
| Zhang et al. 2023, [PMC10702504](https://pmc.ncbi.nlm.nih.gov/articles/PMC10702504/) | Motivation: fire smoke gave over 25% of daily PM2.5 at about 40% of regulatory monitors, 2007-2018 | Claude (abstract) |
| Connolly et al. 2026, *GeoHealth* | No gold standard for smoke PM2.5: products varied several-fold in six fire case studies; supports regulatory monitors as truth | Claude (abstract via Consensus) |
| Michael, Mirabelli and Vaidyanathan 2023, [PMC11296727](https://pmc.ncbi.nlm.nih.gov/articles/PMC11296727/) | Permanent monitors miss smoke exposure, especially outside metro counties | Claude (passage) |
| Barkjohn et al. 2022, [PMC9784900](https://pmc.ncbi.nlm.nih.gov/articles/PMC9784900/) | Corrected PurpleAir data (AirNow Fire and Smoke Map) as optional surface evidence in the review | Claude (abstract) |
| Roebber 2009, *Weather and Forecasting* 24:601-608, [CAWCR summary](https://cawcr.gov.au/projects/verification/Roebber/PerformanceDiagram.html) | Performance diagram (POD, success ratio, CSI, bias) for `figures/make_figures.py --contingency`; NOAA EMC uses it for [PM2.5 forecasts](https://emc.ncep.noaa.gov/users/verification/headlines/air_quality/pm25_perfdiag/base.php) | Claude (summary pages) |
| Wolfe, Reineke and Lott 2025, [IEEE ProComm](https://procomm.ieee.org/wp-content/uploads/2025/11/Wolfe-et-al.pdf) | Poster: complete assertion headings improved recall over topic headings; the study also favored no abstract | Claude (PDF) |
| [Anthropic models overview](https://platform.claude.com/docs/en/about-claude/models/overview) | Haiku 5.5 reliable knowledge and training-data cutoff: June 2026 | Claude (v14) |

## Added in v15 (Claude, Dec 1, 2026: future-work reading, truth instruments, contamination controls)

Searched: Firecrawl research index (full text where licensed), Consensus, web, PubMed Central, arXiv, the AQS
API itself. Novelty sweep repeated for 2026 (LLM or foundation-model PM2.5 imputation; LLM spatial
interpolation): still no study of a general-purpose LLM reconstructing withheld regulatory PM2.5 during smoke
in our searches through Dec 1, 2026. Closest new neighbor: Air Quality Arena (Bharadwaj et al. 2026, arXiv
2607.19381), a forecasting benchmark for time-series foundation models, not spatial reconstruction.

| Source | Use | Checked |
|---|---|---|
| Huang, Jiang and Liu 2026, [arXiv 2607.07951](https://arxiv.org/abs/2607.07951) | Future work names our design: "TSFMs augmented with spatial context"; foundation models "regress toward typical scales" at extreme magnitudes; no foundation model beat a trained BiLSTM | Claude (full text: discussion and limitations) |
| Considine et al. 2023, ES&T, [PMC10288567](https://pmc.ncbi.nlm.nih.gov/articles/PMC10288567/) | Limitations and recommendations: more western wildfire monitoring, event-specific information, prediction caps. Reference monitors were USFS AirFire temporary smoke monitors; "High" = 24-h PM2.5 at or above 35.5 | Claude (full page) |
| Xu et al. 2023, *Nature* 621:521-529, [PMC10511322](https://pmc.ncbi.nlm.nih.gov/articles/PMC10511322/) | Spatial CV R² 0.89, yet a model trained without nearby stations "tended to substantially understate PM2.5 concentrations during some extreme PM2.5 periods" | Claude (full text) |
| McGuire et al. 2026, *JGR Atmospheres* 131(18), doi:10.1029/2026JD046306, [NOAA repository](https://repository.library.noaa.gov/view/noaa/76516) | Monitor spacing in Colorado's 2020 smoke: correlation falls steadily beyond about 8 km for regional smoke; the network is too sparse for exposure | Claude (record and abstract) |
| Brusco and Berrocal 2026, [arXiv 2610.22577](https://arxiv.org/abs/2610.22577) | Preferential sampling of PM2.5 extremes in California: monitors cluster (CSR rejected, p < 0.001) and ignoring it alters exceedance regions | Claude (full text) |
| Gelfand, Sahu and Holland 2012, *Environmetrics* 23(4), [PMC3783356](https://pmc.ncbi.nlm.nih.gov/articles/PMC3783356/); Diggle, Menezes and Su 2010, *JRSS C* 59(2) | Preferential sampling biases spatial prediction | Claude (index record; Diggle via citing papers) |
| Long et al. 2023, *J. Air Waste Manag. Assoc.*, [PMC10112149](https://pmc.ncbi.nlm.nih.gov/articles/PMC10112149/) | T640 "large positive and negative" artifacts in biomass smoke; ~44% of PM2.5 FEMs are T640s; FRM and BAM-1022 better in smoke | Claude (abstract) |
| [EPA, Wildland Fire Research: Smoke Measurement](https://www.epa.gov/node/173635) (updated Sep 29, 2026) | "the T640 had large positive and negative measurement artifacts and should be used with caution"; BAM comparable to FRM in smoke | Claude (page) |
| Khan et al. 2024, *Atmosphere* | Collocated FEM/FRM at 276 stations: light-scatter FEMs mean bias 28% (beta 12%) | Claude (abstract via Consensus) |
| Hagler et al. 2022, [PMC9907456](https://pmc.ncbi.nlm.nih.gov/articles/PMC9907456/) | T640 read higher than BAM-1020 above 80 µg/m³ | Claude (abstract) |
| Holder et al. 2020, *Sensors*, [PMC7506753](https://pmc.ncbi.nlm.nih.gov/articles/PMC7506753/) | FRM filters can read low in smoke (semi-volatile organics evaporate) | Claude (passage) |
| Roberts et al. 2023, [arXiv 2310.10628](https://arxiv.org/abs/2310.10628) | The training cutoff as a natural experiment for contamination | Claude (full text) |
| Zhang et al. 2025, "Test of Time", [arXiv 2509.00072](https://arxiv.org/abs/2509.00072) | Post-cutoff signals depend on question construction: controls must use the same prompt format | Claude (abstract) |
| Bordt, Nori and Caruana 2024 (re-read) | Tests "highly significant" but power unknown; post-cutoff datasets (Spaceship Titanic) as negatives; Iris memorized by GPT-3.5 and GPT-4 | Claude (full text) |
| Mangussi et al. 2026 (re-read) | Future work: more models, other data modalities | Claude (full text: conclusions) |
| GeoLLM (re-read) | Future work: add dates; bias toward dense, developed places | Claude (full text: discussion, A.6) |
| [AQS API documentation](https://aqs.epa.gov/aqsweb/documents/data_api.html) and live test calls (Dec 1, 2026) | 31 dailyData fields; data "can take 6 months or more" to appear; one 24-hour row per pollutant standard; event labels "No Events", "Events Included", "Concurred Events Excluded" | Claude (documentation and live responses) |
| [Washington Ecology, Aug 3, 2026](https://ecology.wa.gov/blog/august-2026/explosive-wildfire-activity-spreads-smoke-across-washington) | Post-cutoff West smoke ("Unhealthy to Very Unhealthy") exists for Study 2 | Claude (page) |
| [BYU Daily Universe, Sep 14, 2018](https://universe.byu.edu/2018/09/14/pole-creek-bald-mountain-fires-burn-over-68000-acres-smoke-creeps-into-provo/) | Context for the Spanish Fork case (Pole Creek and Bald Mountain fires) | Claude (search result title only; partners should read it) |

## Added in v16 (Claude, Dec 1, 2026: checking the Gemini audit)

| Source | Use | Checked |
|---|---|---|
| [TSA Themes & Problems](https://tsaweb.org/competitions/themes-and-problems?hspage=1) | Exact 2026-27 theme: one AI-generated dataset, structured file, cite tool, model and prompts; National TSA does not interpret themes | Claude (page) |
| [2027 & 2028 Data Science and Analytics guide](https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf) | Page limits; Results x2; semifinal x2 criteria; AI permitted; no internet or electricity at the semifinal | Claude (PDF) |
| [40 CFR 58 Appendix G](https://www.law.cornell.edu/cfr/text/40/appendix-G_to_part_58) | "PM2.5 - truncate to 1 decimal place"; 2024 breakpoints (USG 35.5-55.4; Hazardous 225.5+) | Claude (text) |
| [EPA: when complete-year data are available](https://epa.gov/outdoor-air-quality-data/when-will-outdoor-air-monitoring-data-entire-year-be-available) | 90 days after each quarter to submit; May 1 to certify | Claude (page) |
| Ferro and Stephenson 2011, *Weather and Forecasting* 26:699-713, [Exeter repository](https://ore.exeter.ac.uk/repository/handle/10871/8521) | SEDI: non-degenerating, base-rate independent verification of rare binary events | Claude (record and abstract) |
| Liu et al. 2024, *IJWF* 33(10), doi:10.1071/WF23148 (re-read) | HMS best reflects surface smoke in the Pacific and Mountain regions with Medium and Heavy plumes only: supports our plume rule | Claude (Crossref abstract) |
| Feng et al. 2025, *PNAS*, [PMC12704757](https://pmc.ncbi.nlm.nih.gov/articles/PMC12704757/) | Climate change drove 58% of the 2010-2020 rise in western smoke PM2.5; smoke was 62% of western PM2.5 in 2020 (GEOS-Chem) | Claude (full text) |
| Aguilera et al. 2021, *Nat. Commun.* 12:1493, [PMC7935892](https://pmc.ncbi.nlm.nih.gov/articles/PMC7935892/) | Impact: 10.0% (95% CI 3.5-16.5) more respiratory admissions per 10 µg/m³ of wildfire PM2.5 vs 0.76% for all PM2.5 (Southern California, non-summer) | Claude (full text) |
| Bordt, Nori, Rodrigues, Nushi and Caruana 2024, COLM, [arXiv 2404.06209](https://arxiv.org/abs/2404.06209) | Peer-reviewed version of the memorization tests (earlier workshop version: arXiv 2403.06644) | Claude (arXiv listing) |
| Cleland et al. 2021, *GeoHealth*, [PMC8247531](https://pmc.ncbi.nlm.nih.gov/articles/PMC8247531/) | Fire PM2.5 inputs change acute health-impact estimates (2017 California fires) | Claude (title and record) |
| Barkjohn, Holder, Frederick and Clements 2022, *Sensors* 22(24):9669 | The PurpleAir extreme-smoke correction Gemini attributed to "Wallace et al." | Claude (Crossref) |
| Childs et al. 2022, *ES&T* 56(19):13607-13621; Considine et al. 2023, *ES&T* 57(5):2031-2041 | Citation details confirmed | Claude (Crossref) |
| Orr et al. 2025, *EHP*, [PMC12156208](https://pmc.ncbi.nlm.nih.gov/articles/PMC12156208/) | Review of wildfire-specific PM2.5 methods | Claude (record; Gemini's specific claim not checked in full text) |


## Additional EPA reference metadata verified Dec 2, 2026

- **EPA AQS POC definition:** POC distinguishes multiple instruments at one site; POC 1 does not mean primary. https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/POC.html
- **EPA AQS Primary Monitor Period transaction:** PM2.5 (88101) requires a date-ranged primary-monitor period; records specify the primary POC and begin/end dates. https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Primary%20Monitor%20Period.html
- **EPA AQS API profile/monitor output:** the monitor profile includes an as-of-date Primary Indicator, which is not a historical primary-period series. https://aqs.epa.gov/aqsweb/documents/ramltohtml.html
- **40 CFR Part 50 Appendix N:** describes designated primary monitor values and collocated fallback for the combined site data record. https://www.govinfo.gov/content/pkg/CFR-2025-title40-vol2/xhtml/CFR-2025-title40-vol2-part50-appN.html


## Added Dec 2, 2026

| Source | Access actually checked | Relevant details / use | Limitations on use |
|---|---|---|---|
| Jaffe, D., Lee, H., Magzamen, S., Goldberg, D. L., & O'Dell, K. (2026). "Health and Regulatory Impacts of PM2.5 From Wildland Fires for 2019-2024 in the US." *GeoHealth*, 10(5), e2025GH001576. https://doi.org/10.1029/2025GH001576 | Publisher full text inspected, including Methods and Discussion/Limitations. | AQS+HMS analysis of 1,455 monitors, 50 states + DC, 2019-2024; site/month HMS=0 median + 0.5 MAD and +1 MAD thresholds; identifies HMS/cloud limitations and ambient exposure limitations. | Different estimand from this project. Its smoke-attribution algorithm must not be presented as our method or used to relabel our confirmatory frame without a predeclared separate analysis. |
| Garnelo, M., & Czarnecki, W. M. (2026). "Why Large Language Models Fail at Tabular Prediction." arXiv:2608.02412. https://arxiv.org/abs/2608.02412 | Full arXiv text inspected, including experimental setup, memorization screening, limitations and conclusion. | Controlled experiments on generic LLM in-context tabular prediction; dimensionality was the dominant factor in their tested setup; study acknowledges single main model and toy-scale dataset limitations. | Not the same task as our single-target spatial PM2.5 reconstruction. Use as motivation for model/task-specific claims and transparent input dimensionality, not as a direct performance prediction. |
| Ruan, Y., Lan, X., Ma, J., Dong, Y., He, K., et al. (2026). "Language modeling on tabular data: a survey of foundations, techniques and evolution." *Artificial Intelligence Review*. https://doi.org/10.1007/s10462-026-11726-z | Publisher page inspected; abstract, publication details and metric appendix accessible. Full future-work section not available in the retrieved page. | Systematic survey of tabular data structures, datasets, methods, architectures, tasks and evaluation. Appendix discusses task-aligned metrics and limitations of generic text metrics for structured outputs. | Do not attribute detailed future-work claims to this survey until the complete article is read. |


## EPA method-table refresh, Dec 2, 2026

The live EPA [Sampling Methods for Criteria Pollutants](https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html) page is dated **December 1, 2026**. Its 88101 PM2.5 section lists 42 method codes. The project's `aqs_88101_method_classes.csv` was compared against that list: 42 present, 0 missing, 0 extra. The file's snapshot metadata and `EPA_METHODS_SNAPSHOT` code constant are dated 2026-12-01. This does **not** establish that every historical method code appearing in the raw 2018-2025 project archives has been inventoried; that raw-population check remains a pre-freeze gate.
