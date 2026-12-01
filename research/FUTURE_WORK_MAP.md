# What the literature says is still open, and what this project answers (v15, Dec 1, 2026)

Every row was opened by Claude on Dec 1, 2026 (Firecrawl research index full text, PubMed Central, arXiv,
publisher pages); quotes are verbatim. "Answers" means the project's design tests the stated gap; it does not
mean the project closes it. The last column feeds the portfolio's Next Steps.

## 1. Papers whose stated future work this project takes up

| Paper | Their stated limitation or future work | How this project takes it up | Still open after this project |
|---|---|---|---|
| Huang, Jiang and Liu 2026, arXiv 2607.07951 (time-series foundation models, 1,375 California wildfire incidents) | "our evaluation treats each station independently, whereas smoke transport couples neighboring monitors, and graph-based or spatiotemporal architectures ... or TSFMs augmented with spatial context, could improve onset prediction"; also: foundation models "regress toward typical scales" at out-of-distribution magnitudes | A general-purpose foundation model given the neighboring monitors' same-day readings (spatial context), scored on threshold detection; the compression slope measures regression toward typical values | Forecasting (they forecast hours ahead; we reconstruct the same day); fine-tuning |
| Considine et al. 2023, ES&T (PMC10288567) | Both ML products "severely under-predict PM2.5 on high-pollution days"; recommends "more western wildfire-specific monitoring", "adding more event- and/or region-specific information", and warns about "prediction caps" | arm_b adds event-specific context (plume density, wind, weather) to the neighbors; the exceeds-max-neighbor share tests whether a model can predict above its inputs (no cap) | Exposure surfaces for epidemiology; their reference was temporary USFS smoke monitors, ours regulatory monitors |
| Xu et al. 2023, Nature (PMC10511322) | A model trained without the nearby stations "tended to substantially understate PM2.5 concentrations during some extreme PM2.5 periods" despite spatial-CV R² 0.89 | The withheld-monitor design makes that test the main event and scores misses at 35.5 rather than R² | Global scope; fire-attributed PM2.5 (we score total PM2.5) |
| Mangussi et al. 2026, arXiv 2603.22332 (LLM imputation) | LLMs beat classical imputation on public datasets but not on synthetic or private ones; future work: more models, "different data modalities" | A new modality (spatial environmental data) on public data, with the contamination risk they document handled by masked arms, a memorization probe and an optional post-cutoff set | One model only (a stated limit) |
| Manvi et al. 2024, GeoLLM (ICLR) | "Temporal data such as dates could be integrated into the prompts"; "preliminary evidence of biases towards sparsely populated or underdeveloped areas" | Named arms give place and date; masked arms remove them; the identifier effect is measured, never read as memorization | A full test of geographic bias (only a descriptive by-density look is feasible) |
| Bordt, Nori and Caruana 2024, arXiv 2403.06644 | Tests are "highly significant" but "the power of the tests is difficult to estimate"; datasets released after the cutoff serve as negatives | Probe with an Iris positive control (power check), a permutation null and post-cutoff EPA rows as negatives | True power stays unknown; a negative probe is not proof of absence |
| McGuire et al. 2026, JGR Atmospheres 131(18), doi:10.1029/2026JD046306 | In regional smoke, correlation between monitors "declines steadily once they are more than about 8 km apart"; the regulatory network looks too sparse for exposure | Our withheld monitors sit a median 27.6 km from their nearest neighbor (200 km rule), far beyond 8 km: the sparse-network case they describe | Low-cost sensors (PurpleAir) as inputs |
| Brusco and Berrocal 2026, arXiv 2610.22577 | California PM2.5 monitors are placed preferentially (30% urban, 40% suburban, 30% rural; Monte-Carlo test rejects spatial randomness, p < 0.001); ignoring this changes which areas look in exceedance | Stated as a limit: withheld monitors are preferentially placed sites, not unmonitored communities (also Diggle et al. 2010; Gelfand et al. 2012) | Performance where no monitor exists |
| Long et al. 2023, JAWMA (PMC10112149) | T640 shows "large positive and negative artifacts" in biomass smoke; T640s are ~44% of PM2.5 FEMs; artifacts can cause "false exceedances" | `21_truth_instrument_audit.py`: 5 of 177 frame hidden extremes rest on a T640 alone; truth-instrument sensitivity proposed | Correcting T640 smoke readings |

## 2. Contamination and post-cutoff evaluation

| Source | What it shows | Design consequence |
|---|---|---|
| Roberts et al. 2023, arXiv 2310.10628 | GPT pass rates tracked a problem's online presence before the training cutoff, not after ("this association disappears") | The cutoff is a natural experiment: post-cutoff EPA rows make a clean negative control |
| Zhang et al. 2025, arXiv 2509.00072 ("Test of Time") | The post-cutoff signal depends on how questions are built | Control rows use the exact same prompt format as the main probe rows |
| AQS API documentation (checked Dec 1, 2026) | Data "can take 6 months or more" to appear; one state and one year per request | July-October 2026 smoke should be largely in AQS by Feb-Mar 2027 |
| Washington Ecology blog, Aug 3, 2026 | "Unhealthy to Very Unhealthy" smoke across eastern and central Washington | Post-cutoff smoke exists in the West, so Study 2 is feasible |

## 3. What goes in the portfolio's "Next steps" (ranked by value per hour)

1. **Post-cutoff replication** (Study 2, optional, pre-registered now): the same frozen code on July-October 2026
   smoke, which the model cannot have seen. It answers the contamination question by design rather than by
   probe. Plan: `portfolio/STUDY2_POSTCUTOFF_PLAN.md`.
2. **Truth-instrument check before any case goes on the poster**: run `21_truth_instrument_audit.py`; never
   headline a T640-only reading.
3. **Low-cost sensors as inputs or truth checks** (Considine 2023, McGuire 2026, Barkjohn et al. 2022): out of
   scope for the frozen study; a natural follow-up.
4. **More models and prompt wordings** (Mangussi 2026): stated as a limit, not added (ChatGPT v14: no new arms).
5. **Places with no monitor at all**: cannot be validated with withheld monitors (preferential sampling).
