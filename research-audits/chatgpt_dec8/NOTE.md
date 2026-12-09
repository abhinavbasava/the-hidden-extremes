# Independent Dec 8 follow-up audit of v18.1 and v18.2

**Repository:** `abhinavbasava/the-hidden-extremes`  
**Branch:** `claude/v18-release`  
**PR:** #6, open and unmerged; base `main`.

## Confirmed current status

- Reviewer A and B files are byte-identical blank templates with 56 candidate rows each: 52 Western substantive candidates and four Southeast scope-only exclusions.
- `semifinal/DRILL_LOG.csv` contains only its header: zero completed drills.
- `analysis_plan.json` remains in `engineering_pilot` mode; confirmatory settings are not frozen.
- `PROTOCOL_APPROVAL.md` remains not approved.
- No live AI smoke test, memorization probe, engineering AI pilot or confirmatory generation is recorded.

## v18.2 code findings and changes

1. **Frozen-plan symmetry:** v18.1's shared `frozen_run_problems` checked repeats, model, temperature and max tokens, but did not itself compare provider, order seed, effort, thinking or generator hash. The scorer had additional checks that the exporter did not share. v18.2 now checks all those settings and requires every setting in confirmatory mode. Regression tests cover mismatches and missing settings.
2. **Stratum missingness:** v18.1 reported answered-low false-alarm rates and coverage by smoke-density/distance stratum, but not the all-missing-low-quiet and all-missing-low-alarm endpoints. v18.2 adds weighted false-alarm counts, weighted missing-low counts and both endpoints. The strata remain pooled, design-weighted and descriptive, not family-weighted. E2E formula assertions were added.

## Documentation updated

- Project status now reflects Dec 8 and separates v18.1 test logs from unexecuted v18.2 changes.
- Threat register now records current blockers, owners and dependency order.
- Semifinal plan is one coherent 30-drill plan.
- Winner/rubric document highlights the Top 24 portfolio, Top 12 poster and Top 10 finalist gates.
- Theme compliance distinguishes the raw AI dataset from its derived summary and leaves the 500-row interpretation open pending coordinator guidance.
- Defense questions no longer assume the IDW comparison is fair or that a specific model has been approved.

## Validation status

The v18.1 logs report self-test 31/31, 110 unit tests, end-to-end 107/107 (31 refusal checks), preflight PASS and clean-room restoration 1,838/1,838. The end-to-end suite uses synthetic responses. These are not v18.2 test results and are not live AI research findings.

The v18.2 changes have not yet been executed in a Python-capable environment. Run self-test, `pytest -q pilot/tests episodes/tests`, end-to-end, preflight and clean-room restoration against the exact current PR head before describing v18.2 as test-passing.

## Bottom line

The remaining competition blockers are human and scientific: independent episode reviews, radius selection, final target-plus-neighbor instrument audit, live smoke test, memorization probe, engineering pilot, 20-row protocol approval, confirmatory AI results, portfolio/poster production and semifinal practice. No confirmatory generation is authorized before both partners approve the frozen protocol.
