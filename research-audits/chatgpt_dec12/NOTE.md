# ChatGPT Dec 12 notes (Opus 5.5 migration, PR #9, benchmarks, Issues A-D): classification

Checked against the live repo, GitHub Actions and Anthropic's documentation on Dec 12, 2026. No raw chat is
stored here.

| # | Point | Verdict | Evidence and action |
|---|---|---|---|
| 1 | Opus 5.5 facts: `claude-opus-5-5`, 1M context, 128K output, $4/$20 per MTok, adaptive thinking always on, default effort medium, June 2026 training cutoff; API 2026-10-21 removes temperature, top_p, top_k | Correct and important | Verified on Anthropic's model page, effort page and API release notes. Batch API is 50% off ($2/$10). |
| 2 | Calibrate high/xhigh/max and freeze whichever performs best on development data; do not automatically choose max | Incorrect, superseded | All 2020 development targets predate the June 2026 cutoff, so picking the lowest-error effort can select for recall. PR #9 preselects max and treats the sweep as sensitivity only; ChatGPT's own section 14 agrees. Kept as is. |
| 3 | Probe defaults to disabled thinking, low effort and API 2023-06-01 | Already addressed (PR #9) | Probe now defaults to max, adaptive, 65,536, 2026-10-21. PR #9 left `test_v15_probe.py` expecting high/8,192, so main's unit suite failed; fixed in v18.3. |
| 4 | Start output cap at 8,192 | Partially correct | Anthropic's docs say thinking counts toward max_tokens and recommend at least 64k for xhigh/max; they also advise a large cap at high. The repo uses 65,536 for xhigh/max and 8,192 for medium/high. Recommendation below: use 65,536 for all four efforts (a cap is a ceiling, not a charge). |
| 5 | Three contamination tests: direct recall, masked reconstruction, post-cutoff validation | Correct and important | Already designed: `19_memorization_probe.py`, the masked arms, `portfolio/STUDY2_POSTCUTOFF_PLAN.md`. |
| 6 | "Engineering gate has now passed" and "PR #9 is a draft, not merged" | Outdated | PR #9 merged to main at 2026-12-12 00:53 UTC. The release gate on its head (run 48877368129) **failed**. |
| 7 | Latest PR #9 head has no green run; keep it unmerged | Correct and important | The run failed at "Verify and regenerate unapproved engineering plan": `analysis_plan.json` had been hand-edited (commits 13a9bf2, 79dc92d), breaking its manifest hash. Two more defects sat behind that step (stale probe test; the new 99% parse gate refused the e2e fixture). The gate ran only on pushes to `claude/v18-release`, so nothing stopped the merge. All fixed in v18.3; the gate now runs on every PR into main. |
| 8 | 2026 national top ten | Correct | Matches `portfolio/national_dsa_placements_2024_2026.csv` row for row. Two NC schools placed 3rd and 4th nationally. |
| 9 | Library doc "(7)" still describes the older heat project | Correct but minor | Not in the repo; treat GitHub as the source of truth. |
| 10 | One consolidated AI dataset plus supporting datasets | Already addressed | `portfolio/THEME_COMPLIANCE.md`, exporter modes. |
| 11 | Sizing: 658 targets/9,870 requests at 150 km; 737/11,055 at 200 km | Correct | Matches `pilot/README.md` and `portfolio/DATASHEET_DRAFT.md`. Pre-review numbers. |
| 12 | Defer the localized-extremes supplement | Already addressed | DECISIONS_DEC15.md. |
| 13 | Issue A: approval sheet still says 8,192 tokens, effort chosen after calibration, radius 150 or 200 | Correct and important | Fixed: both rows rewritten before any signature, edit logged in the sheet, plan regenerated to bind its new hash. |
| 14 | Issue B: four-radius development comparison | Correct and important | Ran 50/100, 100/150, 150/200 on 2018-2020 data: `portfolio/RADIUS_FOUR_WAY_DEV.md`. Family counts at 50 and 100 km are still missing. |
| 15 | Issue C: `arm_n_masked` vs IDW as shared-input comparison; kriging optional | Already addressed | Both in DECISIONS_DEC15.md; kriging not implemented (optional, development-only). |
| 16 | Issue D: reference audit, target and neighbor methods, primary-monitor periods | Partially addressed | v17 sensitivity done (flips 167/31/119 of 592,273). Target+neighbor audit waits for the radius; authoritative primary-monitor periods still missing. |
| 17 | Six gates | Correct | Gate 1 closes when the v18.3 PR shows a green run and is merged. |
| 18 | Extreme-value calibration | Correct and important | Implemented as `<out>_calibration.csv` in the scorer with official EPA 2024 AQI breakpoints fixed in advance (left-closed at 9.1, 35.5, 55.5, 125.5, 225.5 so they match EPA truncation and the 35.5 rule). Descriptive only, with an independent e2e check. |
| 19 | Preserve CI artifacts before they expire | Correct but minor | Saved dba15ab, b3c4b85 and d519369 artifacts to `research-audits/ci_artifacts/`. |
| 20 | "Not yet ahead of national winners" | Correct | No real AI result, portfolio, poster or semifinal drill exists yet. |

## My own findings this round

- The Dec 11 gate (zero truncation, at least 99% strict parsing) was written into the shared validator,
  so it would also refuse a **confirmatory** run. The frozen plan already says how unavailable answers count;
  a refusal after approval invites an unregistered full rerun. v18.3 keeps the gate as a hard refusal for
  engineering plans and turns it into a printed report for confirmatory plans. **Both partners must approve
  this before merge.**
- Main's release gate had no PR trigger, which is how a failing head reached main. Fixed.

## Message to ChatGPT

Your CI caution was right, and it was worse than "no green run": PR #9 merged with a failing gate. Three
defects: a hand-edited `analysis_plan.json` (manifest hash mismatch), a probe test still expecting
high/8,192, and the new 99% parse gate refusing the e2e fixture's deliberate unavailable targets. Your first
effort recommendation (select by development performance) conflicts with the June 2026 cutoff; your own
section 14 corrects it. Please review three things: (1) the confirmatory-mode change to the go/no-go gate;
(2) whether 65,536 should be the cap at every effort level so truncation never differs by effort;
(3) the four-radius table, especially that median nearest-neighbor distance barely moves with radius.
