# The Hidden Extremes

TSA High School Data Science and Analytics, 2026-27. Abhinav Basava and
Pratyush, Panther Creek High School (NC).

**Question:** can a general-purpose generative AI reconstruct withheld daily
EPA PM2.5 readings during wildfire-smoke events without losing the extremes,
and how does it compare with transparent conventional methods (inverse-distance
weighting and a contextual regression)?

| Folder | What is in it |
|---|---|
| `episodes/` | Screening of candidate smoke episodes (2021-2025), the human review sheet, the proposed registry and stratified sampler |
| `pilot/` | The 2020 engineering pilot: inputs, prompts, generator, scorer, comparator, frozen plan, self-test. Start with `pilot/README.md` |
| `research-audits/` | Independent audits (ChatGPT) with their scripts and outputs |
| `research/` | Research register: every source, its use, and who verified it how |
| `figures/` | Portfolio figures regenerated from repo files, with a ledger of every number drawn |
| `portfolio/` | Portfolio drafts (data dictionary first) |
| `semifinal/` | Semifinal practice plan and drill records |
| `WEAKNESSES.md` | Red-team register: every known reason this entry could fall short |
| `PROJECT_STATUS.md` | Current state, blockers and decisions. Read first |
| `AGENTS.md` | Rules for any AI session in this repo |
| `PROTOCOL_APPROVAL.md` | Dated, itemized sign-off by both partners; in confirmatory mode the freeze step, generator and scorer refuse until it reads "approved" |

Quick check: `pip install -r requirements.txt`, then `python pilot/11_selftest.py`.
No AI results exist yet; everything here is pilot engineering or historical
model-selection evidence.
