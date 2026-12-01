# ChatGPT v10 independent audit (Nov 28, 2026)

ChatGPT's files, unchanged: `stress_v10.py` and its results, the proposed
sampler, its proposed v11 protocol and its research register. Its status file
is folded into the root `PROJECT_STATUS.md`; the chat text is not stored
(AGENTS.md: no raw chats).

| ChatGPT finding | v11 status |
|---|---|
| EPA advisory read: exclude 236/238 | Accepted; v10 already did this |
| Rare-family mixtures defeat Q2 (8.6-9.5%) | Reproduced exactly. With real family sizes and day-level noise (`pilot/16_rare_effect_stress.py`) it is 1.4% (independent misses) to 12.8% (same-day misses). Its ±9 and -5 scenarios cannot occur with a 10% rare share once miss rates cap at 0 and 1. Q2 is now a descriptive sensitivity only |
| Skewed mean-zero mixture defeats Q1 (8.86%) | Reproduced with our frozen functions (8.0%). Realistic version: 6-9%, and 20% when AI and IDW miss the same days. This follows from a theorem (Bahadur and Savage 1956). Q1 now states its assumption and prints a tipping point |
| Three-site rule excludes 189 of 2,101 smoky West highs, 170 in 1-2 site groups | Reproduced exactly. New: among target-eligible days, 76% of the dropped small-group highs are hidden extremes vs 10% of kept ones (`episodes/sizing_150km/exclusion_ledger.csv`) |
| Pilot has one West smoke-supported hidden extreme | Accepted; the pilot tests plumbing only |
| Build the registry and a four-stratum sampler before generation | Built: `episodes/06_build_registry.py`, `episodes/07_sample_confirmatory.py` (from ChatGPT's scaffold: random target IDs, refuses unreviewed registries, manifest), 4 tests |
| Promote ceiling recovery to a key secondary | Done, descriptive, with false-alarm bounds and unit counts |
| Enforce approval and settings at generation, not only scoring | Done in `pilot/09_generate.py`, `13_freeze_plan.py` and `10_score.py`, with self-test checks |
| Episode-weighted sensitivity must respect families | Interval now clustered on families |
| Missing low outputs: report bounds | Done |
| Comparator optional in scoring | Required in confirmatory mode |

Found while implementing, and missed by both audits: under the pilot's
neighbor rule only 17 West families have any target-eligible high day, below
the 20-family guard (`episodes/sizing_150km/`). A 200 km radius gives 22.
This is a team decision.

Not accepted as written: the audit calls the current guide "2027-28" and
gives 70/90/80 for 2025-26, while its previous audit gave 70/90/80 for
2023-24. Check the official guide before quoting either.

**v12 corrections (Nov 29, 2026), kept beside the original text above:**
the "Not accepted as written" paragraph was Claude's error. The current
official guide covers the 2027 and 2028 national conferences, so "2027-28" was
a fair label; its Data Science and Analytics rubric (printed pp. 151-153)
totals 230 (80/70/80), and the 70/90/80 = 240 split belongs to the 2025 & 2026
guide. Guide: https://www.pca-tsa.org/HS/HS%20-%20Data%20Science%20and%20Analytics.pdf.
The Bahadur and Savage line above also overreaches: their theorem concerns
variables with unbounded support. Family differences in miss rates are bounded,
so assumption-free intervals exist (Hoeffding 1963; Romano and Wolf 2000); they
are wide with about 22 families. See `research-audits/chatgpt_v11/NOTE.md`.
