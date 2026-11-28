# The Hidden Extremes

TSA High School Data Science and Analytics, 2026-27. Abhinav Basava and
Pratyush, Panther Creek High School (NC).

**Question:** can a general-purpose generative AI reconstruct withheld daily
EPA PM2.5 readings during wildfire-smoke events without losing the extremes,
and how does it compare with transparent conventional methods (inverse-distance
weighting and a contextual regression)?

| Folder | What is in it |
|---|---|
| `episodes/` | Historical screening of candidate smoke episodes (2021-2025) and the human review sheet |
| `pilot/` | The 2020 engineering pilot: inputs, prompts, generator, scorer, comparator, frozen plan, self-test. Start with `pilot/README.md` |
| `research-audits/` | Independent audits (ChatGPT) with their scripts and outputs |
| `PROJECT_STATUS.md` | Current state, blockers and decisions. Read first |
| `AGENTS.md` | Rules for any AI session in this repo |
| `PROTOCOL_APPROVAL.md` | Dated, itemized sign-off by both partners; the scorer refuses a confirmatory plan until it reads "approved" |

Quick check: `pip install -r requirements.txt`, then `python pilot/11_selftest.py`.
No AI results exist yet; everything here is pilot engineering or historical
model-selection evidence.
