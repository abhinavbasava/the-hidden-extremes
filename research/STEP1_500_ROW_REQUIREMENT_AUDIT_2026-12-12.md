# Step 1 audit: TSA 500-row requirement and AI-generated dataset

**Date:** December 12, 2026  
**Project:** The Hidden Extremes  
**Status:** Rules research and documentation only. No scientific protocol change and no confirmatory generation.

## Executive decision

Keep the competition-exporter safeguard at **at least 500 distinct physical target site-days**. This is the safest conservative project standard, not an official TSA definition of a row.

The national guide requires a data source with at least 500 rows. The 2027–2028 theme separately requires one AI-generated climate/environmental dataset. The guide does not expressly state whether the AI-generated file itself must have 500 rows, whether rows must be unique site-days, or whether repeated model responses count. The same 500-row language appears in the 2025–2026 guide, before the new AI-generated-dataset theme, which supports the interpretation that it is a longstanding general dataset-size rule.

A written clarification request has been sent to National TSA. NCTSA was contacted earlier and followed up with. No written answer had been received at the time of this audit.

## 1. Exact competition language

### 2027–2028 annual theme

The National TSA [Themes and Problems page](https://tsaweb.org/competitions/themes-and-problems) requires competitors to:

- Identify and use **one AI-generated dataset** related to Climate and Environmental Sustainability.
- Provide the resulting data file in a structured format such as CSV, XLSX, or JSON.
- Cite the AI tool, model (if available), and prompts or queries used to generate the dataset.

The DSA-specific section of the 2027–2028 guide states that GenAI is permitted for this event. It also requires a Resources and AI Reflection form (maximum four pages).

### 2027–2028 guide

The High School Competitive Events Guide for the 2027 and 2028 National TSA Conferences, Data Science & Analytics, p. 147, says:

> Participants will identify a topic as it relates to the annual theme and collect or compile data from various sources. The data source must include at least five hundred rows of data.

### Historical comparison

The 2023–2024 High School Competitive Events Guide, Data Science & Analytics, p. 133, contains the same 500-row sentence. The 2025–2026 guide, p. 135, repeats it. Both predate the 2027 AI-generated-dataset theme. The wording is identical in all three guide editions examined: 2023–2024, 2025–2026, and 2027–2028.

**Interpretation:** the 500-row requirement was already part of the DSA event before the current AI theme and has persisted across three guide editions. This is strong evidence that the row threshold is a general dataset-size rule carried forward, not a newly written definition of AI response counts. It does not settle which file must contain the 500 rows in 2027–2028.

## 2. What is explicit versus ambiguous

| Question | Status |
|---|---|
| One AI-generated dataset required | Explicit |
| Climate/environmental sustainability relevance | Explicit |
| Structured output file | Explicit |
| AI tool/model/prompts cited | Explicit |
| A data source has at least 500 rows | Explicit |
| AI-generated dataset itself must have 500 rows | Not explicit |
| Rows must be unique environmental observations | Not explicit |
| Repeated model outputs count as separate rows | Not explicit |
| EPA/NOAA support data can satisfy the 500-row clause | Not explicit |
| Structured-file delivery method alongside PDFs | Not yet confirmed |

The official theme page notes that National TSA is not responsible for advising members how to develop a viable response to a theme. Our requests are narrowly about applying the written row-count and file-delivery rules, not seeking project-design advice.

## 3. Current pilot: correct row accounting

The current engineering pilot contains 50 physical target site-days. Each target receives five prompt conditions, with three generations per condition.

| Unit | Count | What it represents |
|---|---:|---|
| Physical target site-days | 50 | Unique monitoring site/date pairs |
| Target-condition prompt records | 250 | 50 targets × five conditions |
| Raw AI responses | 750 | 250 records × three repeats |
| Analysis-ready dataset rows | 50 | One row per unique target site-day |

The raw 750 rows are real response records, but they are not 750 distinct environmental observations. Three repeats measure model stochasticity. Five prompt conditions measure the effect of information supplied to the model. Neither adds new physical site-days.

The existing exporter in `pilot/22_ai_dataset_summary.py` hard-fails competition exports below 500 distinct target site-days and will not permit the minimum to be lowered. This is a conservative safeguard implemented by the project, not a formal TSA definition.

## 4. Recommended competition dataset architecture

The safest design is one primary, analysis-ready AI-estimate dataset with at least 500 unique target site-days:

- One row per unique monitoring site/date.
- Five separate estimate fields for the five experimental conditions.
- Repeat aggregation follows the frozen analysis rule (median of valid repeats when at least two of three parse).
- Include the model, prompt-hash, condition/repeat provenance and necessary target metadata.
- Do not include the withheld target reference value, IDW value, regression value, or scoring key in the AI-generated dataset.

Keep supporting provenance separately:

- `generations.csv`: immutable raw response ledger, including all repeats, failures, malformed outputs, returned-model information, request IDs, timestamps, and parse status.
- `prompts.jsonl`: exact prompt text and hashes.
- EPA/AQS and NOAA HMS/weather files: reference and contextual sources, kept separate from AI outputs and withheld from the generation process where appropriate.

Do not describe the raw response ledger and the analysis-ready summary as two unrelated AI-generated datasets. The final primary-file/delivery decision remains subject to written clarification.

## 5. Statistical independence is separate from row-count compliance

A 500-row table does not mean the study has 500 independent statistical units.

The confirmatory analysis uses smoke-event-family clustering. Site-days within a smoke episode may share the same underlying event and should not be treated as independent for inference. Repeated generations are nested within target-condition records. The project must keep the row-count table separate from its inferential sample-size statement.

This follows the experimental-design literature:

- Hurlbert (1984), *Ecological Monographs*, on pseudoreplication and inappropriate treatment of repeated samples as independent replicates.
- Aarts et al. (2014), *Nature Neuroscience*, on nested observations and the need for multilevel methods or genuinely independent units.

The analysis plan's family-level unit and minimum-unit guard remain separate requirements. A 500-site-day frame cannot compensate for too few smoke-event families.

## 6. Clarification sent

- NCTSA: initial request sent December 9, 2026; follow-up sent December 12. No reply found in Gmail as of December 12, 10:33 a.m. ET.
- National TSA: sent a narrow request to `general@tsaweb.org` on December 12, asking for the appropriate rules contact and written clarification on:
  1. Whether the 500-row minimum applies to the AI-generated dataset, supporting source data, or combined project data.
  2. Whether rows must be unique environmental targets or whether repeated AI responses count.
  3. Whether one structured AI-generated file with 500 unique target site-days and condition columns satisfies the requirement.
  4. Whether EPA reference and NOAA context data may accompany the AI dataset and count toward the threshold.
  5. How the structured file and prompts should be delivered alongside the required PDFs.

No written answer has been received yet.

## 7. Repository and approval controls

- PR #9 is merged into `main` at `5dee74d0238489939a9dde0e2b20db12d789f6f0`.
- GitHub Actions run #48703955389 reports its `validate` job completed successfully. This is engineering verification, not evidence of live model performance.
- The exporter still requires 500 distinct target site-days for a competition export.
- `analysis_plan.json` remains in engineering-pilot mode; `PROTOCOL_APPROVAL.md` remains not approved.
- PR #9's description lists 8,192 output tokens as provisional and leaves effort unfrozen. The approval record and analysis plan contain unresolved settings inconsistencies. Do not treat Max/65,536 as approved until all records are reconciled.
- No confirmatory generation is authorized.

No code, sampling frame, analysis plan, approval record, or generation setting was changed in this Step 1 audit.

## 8. Decision and next gate

**Decision for now:** preserve the 500-distinct-site-day project floor. Do not count repeats or conditions as extra site-days. Do not claim that TSA explicitly defines a row as a unique site-day. Wait for written clarification, then build and audit a candidate 500+ site-day frame while separately verifying the number of eligible smoke-event families.

## Sources

1. National TSA, [2027–2028 Themes and Problems](https://tsaweb.org/competitions/themes-and-problems), Data Science & Analytics.
2. National TSA, *High School Competitive Events Guide for the 2027 and 2028 National TSA Conferences*, Data Science & Analytics, pp. 147–152. Public copy: [PCA-TSA PDF](https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf).
3. National TSA, *High School Competitive Events Guide for the 2023 and 2024 National TSA Conferences*, Data Science & Analytics, p. 133. Public copy: [2023–2024 guide PDF](https://www.madison-schools.com/cms/lib/MS01001041/Centricity/Domain/2045/2023-2024%20HS%20Competitve%20Events%20Guide.pdf).
4. National TSA, *High School Competitive Events Guide for the 2025 and 2026 National TSA Conferences*, Data Science & Analytics, p. 135. Public copy: [2025–2026 guide PDF](https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/5892/Central/cbc86636-1edd-4fe6-9464-1221579ec76b/2025-2026-Competitve-Events-Guide.pdf).
5. Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. *Ecological Monographs*, 54(2), 187–211. https://doi.org/10.2307/1942661
6. Aarts, E., Verhage, M., Veenvliet, J. V., Dolan, C. V., & van der Sluis, S. (2014). A solution to dependency: using multilevel analysis to accommodate nested data. *Nature Neuroscience*, 17, 491–496. https://doi.org/10.1038/nn.3648
