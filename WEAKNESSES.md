# Weakness register (red team, v12, Nov 29, 2026)

Every reason this entry could fail to place first, as a demanding national
judge or a statistician would find it. Owner: A = Abhinav, P = Pratyush,
Both, or C = Claude/ChatGPT drafts for the team to check. Close an item only
with evidence. Add to this list; do not delete from it.

## Critical (blocks a credible result)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 1 | Only 17 West families have any target-eligible high day under the pilot's neighbor rule (3-5 neighbors, 10-150 km), below the 20-family guard. v12 stress test: at 150 km the guard blocks every Q1 and Q2 verdict | `episodes/sizing_150km/`, `pilot/rare_effect_stress.csv` | Decide before Dec 15. v12 evidence for 200 km (`pilot/radius_validation.csv`, 2018-2020): on targets eligible at both radii IDW misses 16.9% vs 17.0% of smoke-supported USG+ days; 200 km adds 228 such days whose nearest neighbor sits a median 91 km away. Call it a sparse-network stress design and keep the 150 km common-target sensitivity (coded). Change `pilot/design_config.json`, then rebuild comparator, inputs, prompts and registry | Both |
| 2 | No real AI output exists | No generations file | Run the 2020 engineering pilot once a model and budget are chosen | Both |
| 3 | No episode adjudication (0 of 56) | `episodes/review_sheet.csv` | Two independent reviews, then reconcile, blind to AI output | Both |
| 4 | Push to GitHub blocked since v9, so Pratyush cannot see v9-v11 | 403 on push | Install the Claude GitHub App, or push the bundle by hand | A |
| 5 | Rules not confirmed: real EPA reference data beside the AI-generated dataset; what counts as the 500 rows; Eastern submission deadline | Coordinator email unsent | Send it now; read the 2027 Eastern Call to Conference | Both |
| 6 | No portfolio, poster or AI Reflection draft; two figures exist | `figures/` | Start the portfolio skeleton and data dictionary now, in parallel with the experiment | Both |
| 7 | Semifinal (80 of 230 points) not practiced | None | Weekly two-hour blind drills from December (`semifinal/PRACTICE_PLAN.md`) | Both |

## High (a judge or reviewer would catch it)

| # | Weakness | Evidence | Fix | Owner |
|---|---|---|---|---|
| 8 | Hidden extremes are disproportionately excluded by regional screening: 76% of target-eligible high days in dropped 1-2 site groups are hidden extremes, against 10% in kept episodes | `figures/fig1b_screen_removes.png` | v12 built the supplement path (`episodes/08_supplement_candidates.py`, population label through every stage, scorer descriptive-only): 83 strong-plume small groups in 59 families; after footprint and neighbor rules 34 families with a high day at 150 km, 47 at 200 km; about 4,600-6,200 more requests. Decide: adjudicate it (single-site review is harder) or state the scope plainly | Both |
| 9 | The Q1 t rule assumes rare extreme families do not dominate. v12 stress test (real sampled weights and IDW outcomes, 22 families): false claims 3-14% for skewed mean-zero mixtures, 31% when a large AI benefit sits only in the families IDW never catches (all of those false claims say AI misses MORE); false claims that AI misses FEWER days at most 5.8%. (v11 cited Bahadur and Savage too broadly: our differences are bounded, so assumption-free intervals exist; the scorer now prints Hoeffding's, about ±58 points) | `pilot/rare_effect_stress.csv` | Report the per-family dot plot, leave-one-out range, tipping point, Hoeffding and finite-frame intervals with every claim; say which direction a false claim would take | Both must be able to explain it |
| 10 | Q2 (equivalence) cannot carry a claim: v12 false equivalence 0.2-5.3% across structures at the bound, about 3% power at 5 points with no difference | Same | Q2 is a descriptive sensitivity only (v11) | Done |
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
| 21 | Rubric numbers: v12 settled. The current guide covers the 2027 and 2028 conferences (pp. 151-153: 80/70/80 = 230); 70/90/80 = 240 was the 2025 & 2026 guide. Claude's v11 doubt about the "2027-28" label was wrong | `research/RESEARCH_REGISTER.md` | Abhinav opens the PDF and confirms the page numbers before quoting | A |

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

## Added in v12 (ChatGPT v11 audit, each verified; plus Claude's own findings)

| # | Weakness | Status and evidence |
|---|---|---|
| 31 | Confirmatory mode did not activate the family unit or the adjudication filter | Closed v12: freeze, generator and scorer enforce it; `pilot/tests/e2e/e2e_confirmatory.py` |
| 32 | The sampler's output could not enter the context step | Closed v12: confirmatory bridge in `07_context.py`; end-to-end test, tampered-sample refusal |
| 33 | The radius changed in one script only | Closed v12: `pilot/design_config.json` read by every stage and hashed |
| 34 | The approval gate read only the status line | Closed v12: dated rows from both partners, bound to the frozen hashes and settings |
| 35 | Review decisions were not validated; Claude's v11 code would have dropped every correctly reviewed episode ("include" vs "keep") | Closed v12: strict review validation; end-to-end negative test |
| 36 | Sample, inputs and key were not bound by hash | Closed v12: sample manifest hashes; the freeze checks the chain |
| 37 | Weighted recovery beside raw false-alarm bounds; unavailable lows counted as "both quiet" | Closed v12 |
| 38 | Three high-day families have no low days; two have one high day (200 km) | Open: reported (unit counts, common-family rates); a judge may still ask why a one-day family counts as much as F01 |
| 39 | The tipping point covers the t interval only; sign-flip wording said "exact" for Monte Carlo runs | Closed v12: labeled |
| 40 | The parser accepted "35" and true | Closed v12: JSON numbers only (generator, scorer, validator) |
| 41 | The chosen model's support for temperature 1.0 and 200 tokens is untested | Open: one real engineering request per arm before the freeze |
| 42 | A conventional classifier recovers 21 of 119 historical hidden extremes, so "IDW misses 120 of 120" does not speak for every conventional method | Open, team decision: `pilot/17_detection_benchmark.py` proposes it as a secondary, flags-only benchmark. Disclose its post hoc origin, its training-population sensitivity and its 15% hidden-day precision |
| 43 | Q1 is a family-level (generalizing) claim; the finite frame is a different, narrower question | Partly closed: the scorer prints a finite-frame design interval beside the t interval. Explain the difference in one sentence |
| 44 | A refused confirmatory freeze used to overwrite `analysis_plan.json` before refusing (Claude, v12) | Closed v12: every refusal comes first; end-to-end check |
| 45 | The scorer accepted a confirmatory manifest with hashes missing (Claude, v12) | Closed v12: fails closed on 15 required hashes |
| 46 | AI answers far above any plausible reading had no stated policy | Closed v12: kept as given, counted above 1,000 ug/m3 |
| 47 | Twelve versions and still no AI output; v12 added a benchmark, a supplement path, two intervals and a radius study | Open: these exist to make one decision meeting possible. Freeze by Dec 15; no new arms, comparators or populations after that |
| 48 | The supplement doubles the review burden: single-site extremes can come from dust, construction, residential burning, an industrial upset or a monitor fault | Open: review rules in `episodes/08_supplement_candidates.py`; P leads |
