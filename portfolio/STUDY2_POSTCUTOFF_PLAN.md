# Study 2 (optional, PROPOSED v15): a post-cutoff replication

**The problem it solves.** Claude Haiku 5.5's training data run to June 2026, so every 2021-2025 reading in
the main study predates the cutoff. Masked arms and the memorization probe reduce the risk; they cannot remove
it, because a probe can miss memorized data (Bordt et al. 2024: the tests' power is unknown). Smoke days after
June 2026 cannot be in the training data at all. Roberts et al. (2023) used exactly this natural experiment to
detect contamination in GPT models.

**Feasibility (checked Dec 1, 2026).**
- Smoke: Washington Ecology reported "Unhealthy to Very Unhealthy" smoke across eastern and central Washington on
  Aug 3, 2026; NIFC published daily smoke briefs through late August and September 2026.
- Data: the pre-generated `daily_88101_2026.csv` will not exist until 2027, but the AQS API serves submitted data.
  Its documentation says data "can take 6 months or more" to appear, so July-October 2026 should be largely in
  AQS by February-March 2027. `episodes/00_aqs_api_to_csv.py` turns API JSON into the file layout the pipeline
  reads (checked against the live API and the 2020 file).
- Cost: same per-request cost as the main study (cents).

**What stays frozen.** Model ID and settings, prompts template, scoring rules, neighbor radius, footprint, the
estimator and the analysis unit: the Study 1 plan, applied to new families. Nothing about Study 1 changes.

**What is new.** A 2026 family registry (same `03`-`06` steps), reviewed by both partners alone with the same
review rules, before any Study 2 AI output. Expect few families (one season), so Study 2 is **descriptive**:
the same tables and per-family results, no confirmatory test.

**How to report it.** Beside Study 1, as "the same test on smoke the model cannot have seen". If Study 2 looks
like Study 1, contamination is an unlikely explanation for Study 1. If it differs, say so first.

**Timeline.** Decide now (a row in `PROTOCOL_APPROVAL.md` is optional; this is a team decision). Pull the API
data in February 2027; review in February; run and score in March, before the state conference.

**Probe controls in the meantime.** Even a partial 2026 pull gives post-cutoff rows for
`19_memorization_probe.py --control`, the probe's negative control.
