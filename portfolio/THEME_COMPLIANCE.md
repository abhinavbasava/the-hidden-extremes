# How the project meets the 2026-27 theme (v16)

**Theme (TSA Themes & Problems page, checked Dec 1, 2026):** "Identify and use one AI-generated dataset related to
Climate and Environmental Sustainability for analysis and research. Competitors may use an artificial intelligence
tool to create the dataset" ... "provide the resulting data file in a structured format (such as CSV, XLSX, or
JSON)" ... "and cite the artificial intelligence tool, model (if available), and prompts or queries used to generate
the dataset."

National TSA states it "is not responsible for interpreting, advising, or suggesting ways that a member might develop
a viable response" to a theme, so the state coordinator email (`COORDINATOR_EMAIL_DRAFT.md`) still matters.

| Theme clause | What we submit | Where it comes from |
|---|---|---|
| One AI-generated dataset | `generations.csv`: one file, one row per AI answer (target x information condition x repeat) | `pilot/09_generate.py` |
| Related to climate and environmental sustainability | Daily PM2.5 during wildfire smoke, a climate-driven hazard (Feng et al. 2025: climate change drove 58% of the 2010-2020 rise in western smoke PM2.5) | Portfolio introduction |
| Structured format | CSV with a data dictionary built from the file (`make_data_dictionary.py`) | `portfolio/DATA_DICTIONARY_GENERATED.md` |
| Cite the tool | Anthropic Claude API | Portfolio, AI Reflection |
| Cite the model | The exact pinned ID in every row (`requested_model`, `returned_model`), e.g. `claude-haiku-5-5` | `generations.csv` |
| Cite the prompts | Every prompt verbatim in `prompts.jsonl`, linked to each row by `prompt_sha256`; the five templates shown in the appendix | `pilot/08_prompts.py` |

**What the EPA and NOAA files are.** Reference data used to judge the AI dataset (the "answer key"), plus the inputs
shown to the model. Write this sentence in the Data Overview: "Our AI-generated dataset is `generations.csv`; EPA
monitor readings serve only as the reference we score it against." Ask the coordinator whether to submit the
reference file (question 1 of the email).

**Wording to avoid.** Do not call the five conditions or three repeats "15 datasets". They are columns of one
dataset (`generation_condition`, `repeat`).
