# Dec 15 ET acceptance milestone: verified full release and real AQS inputs

Reconciliation head da656cb975fff5a02126c96140d5bf765c7333af, run 49689381305: fast and full both completed success, 142/142 each; full synthetic 125 targets, 25 families, 1875 fake-provider responses. 31/31 pilot selftest, review and sampler tests green; synthetic competition export refusal verified. See https://github.com/abhinavbasava/the-hidden-extremes/actions/runs/49689381305 . This is not real model performance, 500-site-day eligibility, reviewer approval, or a result of the measurement branch's new code.

AQS run 49695567495 success, all eight years printed pass, artifact ID 16953131330. Downloaded ZIP inspected, SHA256 38c3f4c88753040a2d61bce5beab648ba809ca814aa55faab51455d4d533ea1c matches Actions upload log. Report contains all 16 pinned hash matches, passed per-year quality checks. https://github.com/abhinavbasava/the-hidden-extremes/actions/runs/49695567495/artifacts/16953131330 .

| Period | National rows | Project-state rows | Screened | Unaligned 236/238 removed | Retained monitor records | Negative retained |
|---|---:|---:|---:|---:|---:|---:|
|2018–20|1914870|706820|397661|39634|358027|1563|
|2021–25|4000854|1448935|785485|68489|716996|2560|
|Total|5915724|2155755|1183146|108123|1075023|4123|

Computed from downloaded artifact, all 15 project states, not unique sites/site-days or final population; 25 distinct method codes among screened rows across years (42-code mapping is broader than observed). No missing event types in these screened source checks. 9.1386% of initial filtered rows removed, 0.3835% retained records negative. Negative readings are measurement artifacts/uncertainty at low levels, not physically negative concentration. Preserve current prespecified handling, inspect magnitude and method distribution privately; no clipping simply to force positivity. See 2023 paper https://pmc.ncbi.nlm.nih.gov/articles/PMC10497433/ (negative-reading treatment and bias), EPA aggregation https://aqs.epa.gov/aqsweb/documents/about_aqs_data.html . Daily negative values need evaluation separately from hourly validity; no universal correction. Do not change source cleaning after seeing confirmatory outputs.

New .github/workflows/reference-rebuild-acceptance.yml commit 9f7e564a5acbc17e38f29813aab5b866f163743d executes verified raw restore, site-day regeneration, development decompressed-content parity vs pinned digest and evaluation aggregate QC parity vs legacy table, then development-only reference sensitivity, episode tests and aggregate HMS screen diagnostic. No individual reference values or evaluation outcome counts uploaded. The evaluation QC parity is aggregate, not proof of row-level reproduction. The AQS sources in prior CI were ephemeral; preserve private local cache for experiment. No actual output of new workflow yet verified.

Next decision gates: real training and independent locks; authoritative historical monitor metadata optional sensitivity (unavailable); full confirmatory HMS/weather source provenance; reviewed radius and sample; live API feasibility and partner approval. Both original PRs/main unchanged. No actual AI output, new podium artifacts or approvals obtained. Semifinal practice must start in parallel; 80/230 points independent of written entry.
