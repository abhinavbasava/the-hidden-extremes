# National readiness and V2 release migration, Dec 15, 2026 (ET)

## Executive judgment
Internal evidence-based development readiness 45/100: design 18/20, engineering 15/20, actual dataset/results 5/25, portfolio/poster 5/20, semifinal preparation 2/15. Research design alone 90/100 (18/20 scaled). These are subjective management ratings, not predicted judge points, percentiles, or verified standings. A missing submitted portfolio/poster fails the national go/no-go. No final artifact inspected here; no actual AI dataset, independently adjudicated episodes, or full release pass verified. Do not claim a winning score.

Official sources: https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf printed pp151-153, all three rubric screenshots inspected; https://tsaweb.org/Competitions/Themes-and-Problems ; https://tsaweb.org/Competitions/Competition-Updates (Aug20 data science update refers to theme). Current 80+70+80=230. Five double-weighted categories (results, supporting information, semifinal conceptualization/creativity/graphical representations) account for 100/230. At least 500 rows specified; team conservatively targets >=500 distinct site-days, not repeated answers alone. Coordinator clarification unresolved. Six-minute poster presentation; two-hour new on-site dataset, synopsis <=250 words and snapshots; all actual semifinal work on site. No precompleted challenge. AI allowed subject to General Rules and honest reflection. Reverify state submission constraints and final deadlines.

## Rubric-to-evidence acceptance checklist (aspirational target, not score)
Portfolio 76/80 target:
- Organization (10): all required components, order, page limits, anonymous team ID, PDFs verified visually; no missing forms.
- Introduction/dictionary (10): one-page introduction, <=2-page used-field dictionary with type/example, target vs predictors vs AI output, units and scope, why 35.5 threshold is not official site AQI.
- Purpose/methods (10): one-page diagram with reproducible observation -> eligible frame -> withheld measurements -> five AI arms -> comparisons; explicit confounding, censoring/missingness, and source types.
- Results (20): real generated dataset only; paired miss/false-alarm tradeoff, hidden-extreme IDW ceiling, uncertainty, coverage and sensitivity; independently recompute every chart; no favorable outcome required.
- Conclusions/next steps (10): <=2/1 pages, limits, decision relevance, falsifiability; no causal health benefits or wildfire-specific attribution.
- Mechanics (10): PDF rendering audit, numerical consistency and legible captions, all units and denominators.
- Resources/AI reflection (10): actual model/prompt/settings and human contribution, limitations and ethical risks; <=4 pages; distinguish AI used for research from AI used for writing/code.

Poster 67/70 target:
- Definition (10): one clear question and intended population.
- Impacts (10): environmental, social, economic and ethical implications with evidence, without implying health advice or measured cost savings.
- Supporting information (20): 3-4 real, readable figures; a threshold misses/false alarms panel plus IDW ceiling and uncertainty; no fabricated values.
- Research/references (10): short, traceable credible sources, full references in portfolio.
- Creativity (10): compelling single hidden-extremes mechanism, not ornamental chart count.
- Aesthetics (10): one page, strong hierarchy, accessible colors and laptop readability; test offline six-minute delivery.

Semifinal 77/80 target:
- Conceptualization (20): identify dataset grain, question, denominator and takeaway, verify against raw data.
- Creativity (20): meaningful visual encoding tailored to unseen task.
- Aesthetics (10): clear hierarchy, contrast and labeled units.
- Graphical representation (20): accurate comparisons, scales, relevant uncertainty, no misleading axes.
- Originality (10): data-specific framing and useful conclusion. Complete multiple unrelated timed mocks independently under event constraints; no score credit until actual student drills are assessed. Target total 220/230=95.65%, not a guaranteed first place or winner cutoff.

Prior benchmark archive (Eastlake 2025 national third, WA archived state examples, Weatherwax 2026 Top24) supports clarity, data inventory and dedicated answers to research questions; verified national podium artifacts remain incomplete. No new podium original retrieved today, no blanket superiority claim. Research: FAIR workflows https://www.nature.com/articles/s41597-025-04451-9 ; computational reproducibility framework https://doi.org/10.1016/j.future.2025.107924 ; reusable data https://www.nature.com/articles/s41597-025-04565-0 . Use traceable run manifests, consistent schema, verified outputs; not extra software complexity for its own sake.

## Implementation in draft PR13
- Builder writes private_registry_sha256 and refuses nonempty output directories.
- Sampler verifies actual compressed input bytes, source/population, registry manifest hash, eight review provenance hashes and design configuration; human sampling requires independent --registry-manifest-sha256; output manifest carries review trust and registry manifest digests. Automated sizing remains labeled and cannot be promoted. Existing freeze binds approved registry hash and sample hashes; no new freeze enforcement added in pilot.
- Extracted exact verify_registry_manifest logic from blob 93add5c9127d65ec98f14b26c86a45d85bcf8eae into an isolated local probe with fixture config/hash dependencies: 20/20 unittest methods passed, including eight missing-role subtests. This is not actual sampler CLI or pipeline execution. Committed equivalent direct-module tests for CI; not yet verified on full repository.
- v2_release_fixture.py creates complete synthetic rows, actual locks, uses original merge, resolves the synthetic disagreement and pins eight files. run_v2_release.py verifies original legacy Git blob f7ef974de9210647cb35f9993b2746ed31ec5eea before applying exact test-only transformations in a temporary script. It keeps original geospatial, context, prompt, comparator, freeze, fake-provider and scorer stages. Adds missing/wrong trust pins, inconsistent reviewed fixture and automated-vs-reviewed rejection. Fast fixture re-pinning is synthetic-only. Old reviewed supplement positive check is replaced by explicit refusal because current V2 only supports primary; do not claim supplement regression coverage. No production pilot source modified; existing AGENTS.md selftest-before-pilot-commit rule preserved.
- New branch-targeted CI workflow includes pinned requirements, Node22, migration syntax check, Node core/CLI, Python bridge/sampler tests, existing pilot selftest, fast and full E2E matrix. No real API key; fake provider only. GitHub returned no run at initial query; do not infer it ran. Local clone failed DNS, so actual full code unavailable in container. No complete new E2E run, no green CI, no real registry.
- User authorization to implement is not partner/advisor signature. No actual review or approval populated. Continue independent custody and keep AI-only dossier sealed.

## Critical path, in order
1. Resolve PR11/main engineering alignment and run actual CI for exact PR13 head; fix failures, including direct legacy fixture migration after required selftest. Do not merge draft. Verify downstream freeze's new provenance checks with signed protocol amendment if needed; avoid unnecessary additional security scope.
2. Finalize coordinator interpretation, reviewer codebook/training and genuine 112 review slots (104 substantive, eight scope); lock and adjudicate before radius choice.
3. Rebuild reviewed registry, inspect independent families (>=20 target, not guaranteed), measurement code audits and authoritative primary-monitor sensitivity. Smallest scientifically justified radius, not chosen to force an effect.
4. Complete prospective approvals, model smoke/probe/development, then actual confirmatory runs and AI export. No data fabricated and no scoring key given to generation.
5. Build final evidence-backed PDFs and present, conduct timed independent semifinal mocks in parallel now. Prioritize results and communication over more nonessential engineering. No guaranteed placement.
