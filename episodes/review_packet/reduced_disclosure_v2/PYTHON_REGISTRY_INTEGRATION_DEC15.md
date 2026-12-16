# Python registry gate integration: December 15, 2026

Status: proposed engineering changes on draft PR13, not scientific approval. No real review, reference outcomes, model calls, or frozen protocol changes.

## Actual local execution
- Linux, Python 3.13.5, pandas 2.2.3, Node 22.16.0; local fixture files only.
- Python bridge unittest: 22/22 passed, including eight independent file-tamper subtests within one test. Invokes real Node processes with synthetic 56-row input; two tests deliberately mock child failure/output. Git blob IDs of tested bridge a6595ba2326594cea56e36ab86b8f50914e6f8b6, test suite f6a9f354af9636bf458fc60dc1a0d3959a5d8b05, hardened core 60594bd78979be67a33fb97ff02c1a208cf32f52 and existing CLI f69f4069ceab51ca34eba96d4c202e1e3d1d762d match committed blobs.
- After tightening final edge/transport support, existing real Node CLI suite rerun: 47/47 (includes documented regenerated-lock limitation test).
- Reproduce: cd episodes && python test_registry_review_gate.py ; cd review_packet/reduced_disclosure_v2 && python test_cli.py. Test dates are dynamic UTC; no real reviews loaded.
- Patched actual 06_build_registry.py by exact source replacements and inspected resulting entry and output code. The full geospatial registry entry point and 09 merge integration have NOT been executed in this session. Repository clone was unavailable from local network. Legacy release fixture still needs migration. Do not claim entire pipeline or current GitHub CI is green.

## Findings and changes
1. Original builder could enter reviewed branch when --automated accompanied a nonblank review. Now sizing requires a blank decision sheet and no review bundle; reviewed branch is selected only without --automated. Both modes retain existing labels. The optional reviewed supplement is intentionally blocked pending its own S-ID compatible gate and approval; automated supplement sizing remains available.
2. Mandatory reviewed primary entry requires both --review-bundle and --review-trust-sha256. Missing/wrong digest, schema mismatch, input tamper, invalid Node result/timeout, candidate context mismatch stop before creating a new registry. The digest must be externally retained, never blindly recomputed from a received bundle.
3. Eight role-keyed exact SHA256 hashes bind roster, independent reviews, both original locks, resolution, merged sheet, and candidate CSV. Python checks eligible candidate IDs, region, states, start/end and original family exactly. Node executes on private copies of the same immutable byte snapshots; Python consumes the validated candidate and merged snapshots, including the exclusion ledger. Child return code, exact digest marker and empty errors report required. Output manifest includes review_gate metadata. Source site-days and episode-map remain outside the eight-file boundary and rely on existing source manifest; downstream sampler does not yet enforce this new manifest. The threat model is trusted local code and independently held pins, not an adversary with code execution or control of the advisor's records.
4. Fixed final retention gap: dismissing a trim/split request cannot cure insufficient or contradicted surface/edge/transport support. Require both original reviewers' support at finalization (one-day start/end not_applicable exception only). Re-review after legitimate boundary amendments. No changes to the primary threshold, radius, family target, sample, model or outcome.
5. Registry no longer rereads the validated candidate for the exclusion ledger. New output writes are deferred until computations complete. Existing output directories are not transactional: use a fresh directory and never reuse stale outputs after refusal. OS disk failures may still leave partial output. 09_merge_reviews.py now rejects malformed review rosters before indexing and reports ground-only disagreements. These two entry-point edits are source-reviewed, not integration-tested.

## Usage and independent custody
Before exchange each reviewer/advisor preserves its original lock digest and copy. Preserve approved candidate/roster digests before reviews; verify those, then preserve the final resolution and merged digests after actual joint acknowledgement. Put six files in a private bundle: roster.csv, review_A.csv, review_B.csv, lock_A.json, lock_B.json, resolution.csv. Keep final merged and candidate CSVs separately as positional arguments. Create trust.json with exact schema:
{
  "version": 1,
  "sha256": {
    "roster.csv": "<64 lowercase hex>",
    "review_A.csv": "<64 lowercase hex>",
    "review_B.csv": "<64 lowercase hex>",
    "lock_A.json": "<64 lowercase hex>",
    "lock_B.json": "<64 lowercase hex>",
    "resolution.csv": "<64 lowercase hex>",
    "merged.csv": "<64 lowercase hex>",
    "candidates.csv": "<64 lowercase hex>"
  }
}
The placeholders are illustrative; never use as data. Verify all eight against independently retained records and preserve the trust.json SHA256 independently. No real manifest or approval created here.
python 06_build_registry.py SITE_DAYS CANDIDATES EPISODE_MAP FINAL_MERGED HMS_CACHE FRESH_OUTPUT --review-bundle PRIVATE_BUNDLE --review-trust-sha256 EXTERNALLY_RETAINED_DIGEST
The old positional review-only command now refuses. For sizing use the original blank sheet and --automated, with neither bundle option.

## Next acceptance gate
Migrate the existing e2e_confirmatory.py fixture to produce actual V2 evidence rows and independent locks, use actual Python merge, fill synthetic explicit resolution, pin the bundle; update negative cases for missing bundle, malformed roster, unresolved evidence and geometry. Keep old negative checks as direct validation tests rather than discard them. Full registry + sampling should exercise legitimate merges, excluded records, overlapping footprints, all output hashes, 20-family guard, and no output on refusal. Restore reviewed supplement only if prospectively chosen and validated (separate S roster). Require the sampler/freeze to verify registry provenance; a manually manufactured human label is not proof. Run fast and full release suite before merging PR13. Existing E2E fixture currently calls legacy reviewed path without bundle and will fail by design until migrated. No new CI success claim.

## Research support
NIST Research Data Framework 2.0: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/1500-18/NIST.SP.1500-18r2.html
Applying FAIR Principles to computational workflows (Scientific Data, 2025): https://www.nature.com/articles/s41597-025-04451-9
National Academies, Reproducibility and Replicability in Science (2019): https://www.nationalacademies.org/read/25303/chapter/7
Python subprocess documentation: https://docs.python.org/3/library/subprocess.html
These support explicit workflow inputs, traceable transformations, documented environment and reproducibility. They do not certify this implementation or scientific validity. Prior TSA benchmark comparison remains Dec14; no new national podium artifacts obtained. Competition-facing story should show traceable evidence and sample flow, not overwhelm judges with engineering internals. No claim of superiority or guaranteed placement.
