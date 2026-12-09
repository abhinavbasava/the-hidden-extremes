# Literature and novelty update (v17, Dec 5, 2026)

Adds only items not already in `research/RESEARCH_REGISTER.md`, plus the records most likely to be cited on
the poster. "Read depth" says what was actually read. Verify every claim against the full text before it
goes into the portfolio.

## Records

| Paper (read depth) | Question and data | Methods | Main result | Limits | Effect on this design |
|---|---|---|---|---|---|
| Huang, Jiang and Liu 2026, arXiv 2607.07951 (introduction and results excerpts, via research report) | Can zero-shot time-series foundation models forecast wildfire PM2.5? 79 California sites, 1,375 fires, 2013–2025 | TimesFM, Chronos-2, Moirai-2, Time-MoE (zero-shot and LoRA) vs LSTM/BiLSTM; leave-one-incident-out | BiLSTM best (MAE 5.16 µg/m³); hazardous-band exceedance F1 0.63 vs 0.47–0.54 for zero-shot models | Temporal and univariate; not spatial; not chat LLMs | **Supports** the premise that zero-shot pretrained models lose on extremes; copy its exceedance-by-threshold reporting (v17 adds F1) |
| GeoGR², arXiv 2508.04080 (excerpts) | Can LLMs do zero-shot geostatistical inference? Temperature, precipitation, GDP, mortality | Neighbor "message passing" prompts | State-of-the-art zero-shot accuracy; less geographic bias | No PM2.5, no extremes | **Closest methodological cousin**: arm N mirrors its neighbor-context design; cite to show what is new here |
| Manvi et al. 2024, arXiv 2402.02680 (abstract) | Are LLM geospatial judgments biased? | Zero-shot ratings | Spearman up to 0.89 with systematic regional bias | Ratings, not physical units | Test for regional bias (West vs Southeast strata) |
| AirGPT, Information Fusion 127A:103730 (2026) (abstract) | LLM architecture for air-quality prediction | Spatio-temporal encoder plus prompt tuning | State of the art in zero-shot and sparse settings | Custom-trained, not a general chat model | **Changes framing**: never claim "first LLM for air quality" |
| Applied Geomatics 2026, doi 10.1007/s41324-026-00674-z (abstract) | Can LLMs write GIS interpolation code? | LLM-written IDW, kriging, spline | Kriging most accurate; IDW parameter-sensitive | LLM as coder | Contrast: here the LLM is the predictor |
| McGuire et al. 2026, JGR Atmospheres 131(18), doi 10.1029/2026JD046306 (abstract; authors' 2025 slides) | How far apart can monitors be and still capture Front Range smoke? 2020 season, 88 smoke days | AQS and PurpleAir correlation vs distance; HMS plume typing (local, long-range, mixed) | Regional smoke decorrelates within kilometres; slides report about 6 km spacing for neighborhood scale | One region, one season | Already cited since v9. Defends framing the 200 km radius as a sparse-network test; v17 adds nearest-neighbor distance strata |
| AAPCA letter, Mar 12, 2026 (RFC 26002 correspondence on epa.gov) and Georgia EPD letter, Apr 15, 2026 | Is the 2024 T640/T640X correction sufficient? | Agency comparisons with FRMs | Members report a remaining high bias vs FRMs and ask EPA to act; a coalition RFC (Jan 6, 2026) asks EPA to notify states | Stakeholder submissions, not EPA findings | EPA's Sept 29, 2026 designation letters say an assessment is under way. **The non-T640 sensitivity becomes a headline robustness check** |
| Considine et al. 2023, ES&T, doi 10.1021/acs.est.2c06288 (abstract) | Do ML PM2.5 products capture smoke peaks? | Di and Reid products vs USFS temporary monitors | "Both models tend to severely under-predict PM2.5 on high-pollution days" | Temporary monitors | Already cited; supports the extremes focus |

## The gap, stated narrowly

> To our knowledge, no peer-reviewed or preprint study has asked a general-purpose, non-fine-tuned chat
> model to reconstruct withheld EPA regulatory PM2.5 readings on smoke-supported days and scored it against
> inverse-distance weighting and a contextual regression on extremes that every neighboring monitor misses,
> with paired miss and false-alarm rates and a memorization probe.

Not novel: that interpolation and ML products underestimate smoke peaks; that LLMs make zero-shot spatial
guesses; that LLMs memorize tabular data; that HMS density helps PM2.5 models.

## Where to say what

- Poster: one sentence of the gap and two citations (Considine 2023; GeoGR² or Huang 2026).
- Portfolio Introduction: the gap paragraph with four citations.
- Defense: AirGPT and the AAPCA dispute, if asked.
