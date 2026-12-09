# v16.1 follow-up validation record, December 2, 2026

## Changes under test

- Refreshed the EPA 88101 method-map snapshot metadata to the live table page date, December 1, 2026. The checked-in map contains 42 codes and matches the current page's 42-code list. This does not certify completeness of the historical raw 2018-2025 archive population.
- Added circular sine/cosine encoding of the same eight-point wind-direction category supplied to `arm_b` to the secondary contextual regression, plus an explicit missing-direction flag.
- Kept the regression comparison exploratory because it still lacks individual neighbor bearings and values.
- Marked the checked-in comparator training/model/predictions stale; added schema-version checks, fail-closed rebuild requirements, and SHA-256 binding of model/training/predictions/feature-building code in the freeze plan and scorer.
- Tightened poster layout and scientific-claim boundaries.

## Completed validation

- `python -m pytest -q pilot/tests episodes/tests`: **76 passed**.
- `python pilot/tests/e2e/e2e_confirmatory.py --fast`: synthetic fixture built 49 targets across 25 families. All displayed review/registry, sampler, context, comparator, freeze and schema/hash-binding checks passed. The generator produced all **735/735** fake-provider rows. The 5-minute execution window expired after the generation stage, before the script's scoring stage.
- Resumed the retained synthetic fixture manually. Scorer refusals passed for: comparator model modified after freeze, missing comparator, missing detector, and `--allow-mock` in confirmatory mode. The actual scorer completed successfully and printed a primary frame result. Its primary estimate matched independent recomputation; the family-unit table and known-frame estimator checks passed.
- A second resumed extended sensitivity run passed the hand calculations for finite-frame intervals, paired conservative bounds, frame export consistency, fail-closed broken known-frame behavior, and refusal of a truth-classes file containing measurement values. It timed out during the next full truth-class sensitivity scoring run, so the remaining extended checks are not claimed as passed.
- Direct production freeze attempt with the checked-in comparator correctly refused the old `comparator_model.json` feature schema.

## Not completed / blockers

- The full post-follow-up end-to-end script did not finish all terminal checks. Do not cite the historical 93/93 result as a post-follow-up pass.
- The production comparator cannot be rebuilt from this ZIP: the full raw 2018-2020 AQS site-day source files and matching HMS cache are absent. The included `site_days_2018_2020_qc.csv` is only a summary. Do not invent wind-direction values or retrofit the old training table.
- Production self-test must wait until the comparator is rebuilt and the plan is refrozen. Human review, primary-monitor-period evidence, full raw historical method inventory, live API smoke test, memorization probe, 750-request pilot, approval signatures and confirmatory AI generation remain open.
