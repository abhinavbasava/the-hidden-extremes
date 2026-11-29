# Weakness register (red team, v11, Nov 29, 2026)

Every reason this entry could fail to place first, as a demanding national
judge or a statistician would find it. Owner: A = Abhinav, P = Pratyush,
Both, or C = Claude/ChatGPT drafts for the team to check. Close an item only
with evidence. Add to this list; do not delete from it.

## Critical (blocks a credible result)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 1 | Only 17 West families have any target-eligible high day under the pilot's neighbor rule (3-5 neighbors, 10-150 km), below the 20-family guard. The primary result would print "descriptive only" | `episodes/sizing_150km/` (automated, pre-review) | Decide before Dec 15: 10-200 km keeps 3 neighbors and gives 22 families; 2 neighbors at 150 km gives 21; or accept a descriptive primary. A new radius means rebuilding the comparator and pilot inputs with the same rule | Both |
| 2 | No real AI output exists | No generations file | Run the 2020 engineering pilot once a model and budget are chosen | Both |
| 3 | No episode adjudication (0 of 56) | `episodes/review_sheet.csv` | Two independent reviews, then reconcile, blind to AI output | Both |
| 4 | Push to GitHub blocked since v9, so Pratyush cannot see v9-v11 | 403 on push | Install the Claude GitHub App, or push the bundle by hand | A |
| 5 | Rules not confirmed: real EPA reference data beside the AI-generated dataset; what counts as the 500 rows; Eastern submission deadline | Coordinator email unsent | Send it now; read the 2027 Eastern Call to Conference | Both |
| 6 | No portfolio, poster or AI Reflection draft; two figures exist | `figures/` | Start the portfolio skeleton and data dictionary now, in parallel with the experiment | Both |
| 7 | Semifinal (80 of 230 points) not practiced | None | Weekly two-hour blind drills from December (`semifinal/PRACTICE_PLAN.md`) | Both |

## High (a judge or reviewer would catch it)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 8 | The three-site screen drops mostly hidden extremes: 76% of target-eligible high days in dropped 1-2 site groups are hidden extremes, against 10% in kept episodes | `figures/fig1b_screen_removes.png` | State the population exactly ("eligible, adjudicated regional wildfire-smoke events"); pre-register a separately adjudicated, descriptive "isolated extremes" stratum, or say plainly the title's extremes are partly out of scope | Both |
| 9 | No test of a mean is valid for every distribution (Bahadur and Savage 1956). With skewed family effects the Q1 rule falsely claims a difference in 6-9% of runs, and in 20% when AI and IDW miss the same days | `pilot/rare_effect_stress.csv` | Q1 states its assumption; report the per-family dot plot, leave-one-out range and tipping point with every claim | Done in v11; Both must be able to explain it |
| 10 | Q2 (equivalence) cannot carry a claim: 12.8% false equivalence in the adversarial case, about 3% power at 5 points | Same | Q2 is a descriptive sensitivity only (v11) | Done |
| 11 | One family (F01) holds 46% of high site-days; family weighting changes the question | Episode files | Explain in one sentence why each smoke event counts once; show F01 separately | Both |
| 12 | HMS plume overhead is not proof of surface smoke (Liu et al. 2024) | Literature | Adjudicate with ground evidence: monitor trajectories, agency smoke advisories, fire perimeters | P |
| 13 | EPA values are public; a model may recall them. The masked arms help but cannot prove or rule out memorization | Design | Call it the "historical-identifier effect", never "memorization" | Both |
| 14 | Comparators are not the strongest conventional methods (no kriging, random forest, HRRR-Smoke) | Design | Name them as stronger alternatives; limit claims to the methods tested | Both |
| 15 | "Truth" is itself uncertain near 35.5: two federal monitors at one site disagree on 8-22% of smoky USG+ days | `pilot/collocated_disagreement.csv` | Report it as context; it blurs both methods' scores near the line | Both |
| 16 | The confirmatory model is not chosen; one model makes this a case study of that model | Plan `generation.status` | Pick an exact dated snapshot; state "one model" in the title or limits | Both |
| 17 | The low-day footprint rule (150 km of a same-day episode high, Medium/Heavy plume) is new and untested by anyone else | `episodes/06_build_registry.py` | Approve or change it in `PROTOCOL_APPROVAL.md`; spot-check 20 low days by hand | P |
| 18 | Ceiling stratum is thin: 141-177 high days in 13-14 families | Sizing files | Key secondary stays descriptive with denominators | Done |
| 19 | The full 26-plus-check self-test has been run only by an AI session | Logs | One partner runs it on a clean machine from `requirements.txt` | P |
| 20 | Students must explain every method in their own words (families, sign-flip, tipping point, IDW ceiling) | Judging interview risk | Each partner writes a one-paragraph explanation per method, without AI | Both |
| 21 | Rubric numbers in the ChatGPT reports disagree (one says the 2023-24 guide was 70/90/80; another says 2025-26; one calls the current guide "2027-28") | ChatGPT v9 and v10 audits | Read the official current guide PDF and record the exact page | A |

## Moderate

| # | Weakness | Fix |
|---|---|---|
| 22 | Missing AI answers count as misses on high days | Report available-only and the false-alarm bounds (v11) |
| 23 | The pilot contains one West ceiling high, so it cannot test the key secondary | Say so; it tests plumbing only |
| 24 | Temperature 1.0 is a choice, not a default; it changes repeat spread | Record why in the approval table |
| 25 | Binary USG+ calls discard information | Keep MAE, compression slope and the measured-vs-estimated figure |
| 26 | About 10,000-11,000 requests at a cap of 15 per cell | Price it per model before approval; trim caps if needed |
| 27 | Complexity creep: eleven versions, no results | Freeze by Dec 15 or narrow scope; no new arms or comparators |
| 28 | Raw EPA archives are not in the repository | Hashes and download scripts exist; keep them current |
| 29 | Poster must read in seconds; five arms, families and strata are a lot | One hero finding, the hidden-extreme figure, everything else supporting |
| 30 | Economic and health context could read as the project's own findings | Label it external context, as the poster rubric's impact criterion needs |
