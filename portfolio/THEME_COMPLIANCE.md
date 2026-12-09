# Theme compliance and open coordinator questions (v18.2, Dec 8, 2026)

**Theme (TSA Themes & Problems page, checked Dec 1, 2026):** "Identify and use one AI-generated dataset related to
Climate and Environmental Sustainability for analysis and research. Competitors may use an artificial intelligence
tool to create the dataset" ... "provide the resulting data file in a structured format (such as CSV, XLSX, or
JSON)" ... "and cite the artificial intelligence tool, model (if available), and prompts or queries used to generate
the dataset."

National TSA states it "is not responsible for interpreting, advising, or suggesting ways that a member might develop
a viable response" to a theme, so the state coordinator email (`COORDINATOR_EMAIL_DRAFT.md`) still matters. As of Dec 8, the Gmail draft exists but its recipient is blank and it has not been sent.

| Theme clause | What we submit | Where it comes from |
|---|---|---|
| One AI-generated dataset | `generations.csv`: one file, one row per AI answer (target x information condition x repeat) | `pilot/09_generate.py` |
| 500-row data-source clause | Unresolved interpretation. The guide requires a source dataset with at least 500 rows; it does not explicitly settle whether that means raw AI responses, distinct physical site-days, or another submitted source artifact. Do not claim that 500 distinct site-days are required until the coordinator answers. Never count repeated predictions as independent physical observations. | Coordinator clarification required |
| Related to climate and environmental sustainability | Daily PM2.5 during wildfire smoke, a climate-driven hazard (Feng et al. 2025: climate change drove 58% of the 2010-2020 rise in western smoke PM2.5) | Portfolio introduction |
| Structured format | CSV with a data dictionary built from the file (`make_data_dictionary.py`) | `portfolio/DATA_DICTIONARY_GENERATED.md` |
| Cite the tool | Anthropic Claude API | Portfolio, AI Reflection |
| Cite the model | The exact pinned ID in every row (`requested_model`, `returned_model`), e.g. `claude-haiku-5-5` | `generations.csv` |
| Cite the prompts | Every prompt verbatim in `prompts.jsonl`, linked to each row by `prompt_sha256`; the five templates shown in the appendix | `pilot/08_prompts.py` |

**What the EPA and NOAA files are.** `generations.csv` is the one AI-generated dataset. Separate EPA/AQS and
NOAA HMS files supply environmental context and reference observations; the withheld target site's reference value
is never shown to the AI. Write this sentence in the Data Overview:

> Our single AI-generated dataset is `generations.csv`, a structured collection of model-generated PM2.5 site-day
> estimates. Separate EPA/AQS and NOAA HMS datasets supply the environmental context and reference observations
> used in the experiment, while the withheld target site's measurement is never provided to the AI.

**Delivery remains unconfirmed.** The preconference instructions list PDF uploads while the theme asks for a
structured CSV/XLSX/JSON data file. Ask the coordinator whether the actual CSV and exact prompts should be linked
from the portfolio, submitted separately, or provided through another approved method. Do not assume a PDF
screenshot of the CSV satisfies the structured-file clause.

**Wording to avoid.** Do not call the five conditions or three repeats "15 datasets". They are columns of one
dataset (`generation_condition`, `repeat`).

## v18.2: dataset identity and row-count discipline

Keep four things apart in every sentence and table: **physical target site-days** (one per row of
`ai_generated_dataset.csv`), **target x condition estimates** (five per site-day), **raw AI responses**
(three per estimate, in `generations.csv`), and **repeats** (a measurement of the model's own variability,
never extra physical observations).

For the current project design, `generations.csv` is the proposed single AI-generated dataset: the structured raw record of model-generated responses. `ai_generated_dataset.csv` is a derived analysis-ready summary view, one row per physical target site-day. Do not describe both as separate AI-generated datasets. The coordinator must confirm which file or source artifact satisfies the 500-row clause and how the structured file should be delivered alongside the preconference PDF upload.

Only an export stamped `CONFIRMATORY_COMPETITION_DATASET` may be submitted as the confirmatory dataset. Engineering and fixture exports are explicitly not for submission.
