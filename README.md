# The Hidden Extremes

TSA High School Data Science and Analytics, 2026-27. Abhinav Basava and
Pratyush, Panther Creek High School (NC).

**Question:** can a general-purpose generative AI reconstruct withheld daily
EPA PM2.5 readings during wildfire-smoke events without losing the extremes,
and how does it compare with transparent conventional methods (inverse-distance
weighting and a contextual regression)?

| Folder | What is in it |
|---|---|
| `episodes/` | Screening of candidate smoke episodes (2021-2025), the human review sheet and independent review packet (`review_packet/`), the registry and stratified sampler, the proposed localized-extremes supplement |
| `pilot/` | The 2020 engineering pilot and the confirmatory pipeline: one design config, inputs, prompts, generator, scorer, comparator, frozen plan, self-test and the end-to-end synthetic test. Start with `pilot/README.md` |
| `research-audits/` | Independent audits (ChatGPT) with their scripts and outputs |
| `research/` | Research register (every source, its use, who verified it how), topic audits, and `FUTURE_WORK_MAP.md` (what the literature says is open and what this project answers) |
| `figures/` | Portfolio figures regenerated from repo files, with a ledger of every number drawn; `radius_200km/` holds the same figures at 200 km for the radius decision |
| `portfolio/` | Portfolio drafts: data dictionary (built from the data by `make_data_dictionary.py`), datasheet scaffold, coordinator email; v15: which rows each number comes from, the validated poster case, the Dec 15 decisions and the optional post-cutoff Study 2 |
| `semifinal/` | Semifinal practice plan and drill records |
| `WEAKNESSES.md` | Red-team register: every known reason this entry could fall short |
| `PROJECT_STATUS.md` | Current state, blockers and decisions. Read first |
| `portfolio/SOURCE_RESTORATION_REPORT.md` | v17: raw EPA/NOAA sources restored and hash-verified; comparator rebuild |
| `portfolio/THREATS_SCHEDULE_TASKS.md` | v17: ranked threats, dated schedule, who does what |
| `portfolio/WINNERS_AND_RUBRIC_DEC5.md` | v17: verified national placements and the 230-point scoring matrix |
| `CURRENT_PROTOCOL.md` | Consolidated v16.1 engineering protocol draft; not approved for confirmatory generation |
| `V16_1_APPLY.md` | Instructions for applying the v16.1 patch to the exact PR #4 base tree |
| `AGENTS.md` | Rules for any AI session in this repo |
| `PROTOCOL_APPROVAL.md` | Dated, itemized sign-off by both partners (20 rows); in confirmatory mode the freeze refuses unless every row is dated by both and matches what is frozen |

Quick check: `pip install -r requirements.txt`, then `python pilot/11_selftest.py` and
`python pilot/tests/e2e/e2e_confirmatory.py` (the confirmatory pipeline on synthetic data), and
`python -m pytest` (pilot and episode unit tests). `python pilot/20_development_findings.py` reprints every
development number the portfolio quotes.
No AI results exist yet; everything here is pilot engineering or historical
model-selection evidence.

## Restoring from the git bundle

The bundle carries branches and tags but no default HEAD, so `git clone` warns and checks nothing out.
Check out a release explicitly: `git clone the-hidden-extremes_v18_complete.bundle repo && cd repo &&
git checkout claude/v18-release` (or a tag such as `v18.1`).
