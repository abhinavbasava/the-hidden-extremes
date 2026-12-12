# Theme compliance and 500-row requirement audit (December 12, 2026)

## Official 2027–2028 theme

The National TSA [Themes and Problems page](https://tsaweb.org/competitions/themes-and-problems) states:

> Identify and use one AI-generated dataset related to Climate and Environmental Sustainability for analysis and research. Competitors may use an artificial intelligence tool to create the dataset, provide the resulting data file in a structured format (such as CSV, XLSX, or JSON), and cite the artificial intelligence tool, model (if available), and prompts or queries used to generate the dataset.

The 2027–2028 High School Competitive Events Guide, Data Science & Analytics, p. 147, says:

> Participants will identify a topic as it relates to the annual theme and collect or compile data from various sources. The data source must include at least five hundred rows of data.

The DSA-specific guide (p. 150) states that GenAI is permitted for this event. The guide also requires a Resources and AI Reflection form (maximum four pages) and the official rating form evaluates whether that reflection demonstrates specific, critical, and ethical understanding of how AI shaped the work.

## Critical historical comparison

The same 500-row wording appears in the 2023–2024 High School Competitive Events Guide, Data Science & Analytics, p. 133, and again in the 2025–2026 guide, p. 135. Both editions predate the current AI-generated-dataset theme. The sentence is identical across all three guide editions examined (2023–2024, 2025–2026, and 2027–2028).

This is strong evidence that the 500-row clause is a longstanding general dataset-size requirement, not a newly introduced definition of how many AI responses must be generated. It does **not** conclusively establish which file must contain 500 rows under the new theme.

## What is explicit and what remains undefined

| Question | Evidence-based status |
|---|---|
| Must the project use one AI-generated dataset? | Yes, explicit in the 2027–2028 annual theme. |
| Must the AI dataset concern climate/environmental sustainability? | Yes, explicit. |
| Must the resulting file be structured (CSV/XLSX/JSON)? | Yes, explicit. |
| Must the AI tool, model and prompts be cited? | Yes, explicit. |
| Must a data source have at least 500 rows? | Yes, explicit in the national event guide. |
| Must the AI-generated file itself have 500 rows? | Not explicitly stated. |
| Must rows be unique physical observations? | Not explicitly stated. |
| Can repeated model responses for one target count as separate rows? | Not explicitly stated. |
| Can supporting EPA/NOAA data satisfy the 500-row rule? | Not explicitly stated. |
| How must the structured data file be delivered alongside PDF submissions? | Not yet confirmed. |

National TSA's theme page says it is not responsible for interpreting or advising how a member should develop a viable response to a theme. Our requests are therefore narrowly framed as questions about applying the written rule, not requests for project-design advice. National TSA directs members to Competition Updates for formal corrections or clarifications.

## Current project row accounting

The current engineering pilot contains:

| Unit | Count | Meaning |
|---|---:|---|
| Physical target site-days | 50 | Unique monitoring site/date pairs |
| Target-condition prompt records | 250 | 50 targets × five information conditions |
| Raw AI response rows | 750 | 250 target-condition records × three repeats |
| Analysis-ready site-day rows | 50 | One row per physical target in `ai_generated_dataset.csv` |

The 750 response rows are repeated model outputs clustered on 50 physical targets. They are not 750 independent environmental observations. Repeats estimate model-generation variability; five conditions estimate the effect of changing the information supplied to the model. Neither creates new physical site-days.

## Conservative compliance policy

Until written clarification arrives, retain the existing competition-export guard requiring at least **500 distinct physical target site-days**. This is a conservative project safeguard, not a claim that TSA has formally defined a row as a unique site-day.

The safest proposed submission architecture is:

1. A single primary structured AI-estimate dataset with at least 500 unique target site-days, one row per unique monitoring site/date, and separate estimate fields for the five experimental conditions.
2. An immutable raw-response ledger (`generations.csv`) retaining every response, repeat, prompt hash, returned model, timestamp, parse result, and transport provenance.
3. A prompt manifest (`prompts.jsonl`) preserving the exact prompt text and hashes.
4. Separate EPA/AQS reference and NOAA smoke/weather context files. The withheld target-site reference measurement remains excluded from all model prompts and from the AI-generated dataset.
5. A data dictionary that explains every submitted field and explicitly distinguishes physical targets, conditions, repeats, raw responses, and derived estimates.

The analysis-ready site-day file is the strongest candidate for the primary competition dataset because its rows represent unique environmental targets. The raw response ledger remains essential provenance. Do not present these as two unrelated AI-generated datasets. The final primary-file and delivery decision remains pending written clarification.

## Statistical independence is a separate question

The 500-row compliance target must not be described as 500 independent statistical units. The primary inference is clustered at the adjudicated smoke-event-family level. Multiple site-days from one smoke event can be correlated, and repeated model outputs are nested within target-condition pairs.

This follows standard experimental-design guidance on pseudoreplication and nested data (Hurlbert, 1984; Aarts et al., 2014). The analysis plan's family-level unit and minimum-unit guard remain in force. A larger site-day table does not by itself fix an inadequate number of independent smoke-event families.

## Clarification requests

- NCTSA: initial seven-part request sent December 9, 2026; follow-up sent December 12. No reply was found in Gmail as of December 12, 10:33 a.m. ET.
- National TSA: a narrow request was sent to `general@tsaweb.org` on December 12, asking for the appropriate event-rules contact and written clarification on (1) which data file must have 500 rows, (2) whether rows must be unique targets, (3) whether repeated AI responses count, (4) whether supporting reference/context data can count, and (5) how structured files and prompts should be delivered.

## No protocol change authorized

- Keep the exporter floor at 500 distinct target site-days.
- Do not lower the floor or count repeats as additional site-days.
- Do not alter `analysis_plan.json`, `PROTOCOL_APPROVAL.md`, the sampling design, or the generation plan on the basis of an inference about the rules.
- No confirmatory generation is authorized. The protocol remains unapproved until both partners complete the dated approval record and all scientific gates are satisfied.

## Sources

1. National TSA, [2027–2028 High School Themes and Problems](https://tsaweb.org/competitions/themes-and-problems), Data Science & Analytics.
2. National TSA, *High School Competitive Events Guide for the 2027 and 2028 National TSA Conferences*, Data Science & Analytics, pp. 147–152. Public copy: [PCA-TSA PDF](https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf).
3. National TSA, *High School Competitive Events Guide for the 2023 and 2024 National TSA Conferences*, Data Science & Analytics, p. 133. Public copy: [2023–2024 guide PDF](https://www.madison-schools.com/cms/lib/MS01001041/Centricity/Domain/2045/2023-2024%20HS%20Competitve%20Events%20Guide.pdf).
4. National TSA, *High School Competitive Events Guide for the 2025 and 2026 National TSA Conferences*, Data Science & Analytics, p. 135. Public copy: [2025–2026 guide PDF](https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/5892/Central/cbc86636-1edd-4fe6-9464-1221579ec76b/2025-2026-Competitve-Events-Guide.pdf).
5. Hurlbert, S. H. (1984). Pseudoreplication and the design of ecological field experiments. *Ecological Monographs*, 54(2), 187–211. https://doi.org/10.2307/1942661
6. Aarts, E., Verhage, M., Veenvliet, J. V., Dolan, C. V., & van der Sluis, S. (2014). A solution to dependency: using multilevel analysis to accommodate nested data. *Nature Neuroscience*, 17, 491–496. https://doi.org/10.1038/nn.3648
