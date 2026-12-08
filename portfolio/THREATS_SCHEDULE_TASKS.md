# Threats to winning, execution schedule and ownership (v18.2, Dec 8, 2026)

This is an execution register, not a prediction of placement. Statuses reflect the repository snapshot; partner tasks must be confirmed by the partners.

## 1. Current hard blockers, ranked

| Priority | Threat / blocker | Verified status | Why it matters | Smallest defensible action | Owner |
|---|---|---|---|---|---|
| P0 | No actual AI research results | No live smoke test, probe, pilot or confirmatory generation | Portfolio Results (20) and Poster Supporting Information (20) depend on real findings | Finish reviews, freeze the design, run the live checks and approved experiment | Both; Abhinav operates API |
| P0 | Independent episode reviews incomplete | Both 56-row files remain blank | Population, family membership and kappa cannot be defended without independent decisions | Each partner completes all 56 rows alone; 52 West are substantive, four Southeast are scope-only exclusions | Abhinav, Pratyush |
| P0 | Protocol not approved | 0/20 approval rows; `analysis_plan.json` remains `engineering_pilot` | Confirmatory generation before approval would violate the project's own gate | Finish adjudication, radius decision, rebuild and pilot; then both complete all 20 rows | Both |
| P0 | Export integrity patch not yet re-tested | v18.2 code and regression tests are committed; execution is pending | A code change is not verified until the new tests pass on this exact commit | Run self-test, unit tests, e2e and preflight; record exact outputs | Claude / repository operator |
| P1 | Semifinal practice has not started | 0/30; log is header-only | Semifinal is 80/230 points and requires a two-hour onsite task | Complete Drill #1 from a blank file; log per-criterion scores | Both |
| P1 | Portfolio and poster are unfinished | No final portfolio PDF or poster PDF | Portfolio is the first advancement gate; poster is a separate advancement gate | Build the portfolio skeleton in exact guide order now; create figures only from real results | Both |
| P1 | Theme interpretation unresolved | Coordinator email draft exists with blank recipient; no reply | The structured AI file and 500-row data-source clause need a clear submission interpretation | Send the questions; obtain written guidance on row counting and file delivery | Abhinav / advisor |
| P1 | Strong NC competitors | Reagan HS placed 3rd and Central Academy placed 4th nationally in 2026 | NC has only three national team slots in this event | Obtain and benchmark their actual portfolios/posters; do not assume their 2027 teams are returning | Both / advisor |
| P1 | Instrument/reference robustness incomplete | Broad sensitivity exists; final target-plus-neighbor audit awaits radius and registry | A judge can challenge whether reference extremes are instrument-dependent | Run method-class and POC sensitivities on final targets and selected neighbors | Claude computes; both review |
| P1 | Memorization objection unresolved | Probe not run | Historical EPA observations may have appeared in model training | Run positive/negative controls and report exactly what the probe can establish | Both |
| P2 | Winner materials are incomplete | No 2025/2026 national top-ten portfolio/poster fully inspected | We cannot substantiate a claim that our entry is better than unseen entries | Request Reagan/Central materials; inspect WA and accessible 2023 entries | Both / advisor |
| P2 | Washington 2026 state-winner attribution conflict | WTSA page names Bothell; CSTA report names Tesla STEM | Winner ledger should not choose one source without resolving the discrepancy | Obtain WTSA awards PDF; retain both entries until resolved | Claude researches; advisor may request |

## 2. Competition advancement gates

The 2027–2028 guide describes three scored stages, 230 points total:

| Stage | Points | Advancement |
|---|---:|---|
| Documentation portfolio | 80 | Top 24 entries advance |
| Digital poster presentation | 70 | Top 12 advance |
| Onsite semifinal | 80 | Top 10 are announced as finalists |

The portfolio is the first bottleneck. Do not defer it until after the experiment. Build its structure and required pages while the scientific gates proceed, but do not write results or conclusions before actual results exist.

## 3. Dependency-ordered schedule

Dates below are working targets, not permission to skip a scientific gate. If a prerequisite is incomplete, move the dependent task rather than bypassing it.

| Target | Task | Depends on | Owner |
|---|---|---|---|
| Dec 8 | Add the correct recipient to the existing coordinator draft and send the five rule questions | Correct advisor/coordinator address | Abhinav |
| Dec 8–11 | Independently review all 56 candidates in each partner's own file | Review packet and source access | Abhinav, Pratyush |
| Dec 11–12 | Merge reviews, calculate West-only substantive kappa, list disagreements and settle family merges/exclusions | Both review files complete | Claude runs merge; both adjudicate |
| Dec 12–13 | Decide 150 km versus 200 km from reviewed eligible families, neighbor counts and coverage; document rationale | Adjudicated review | Both decide |
| After radius decision | Rebuild registry, sample, neighbor inputs, IDW, prompts and hashes; run target-plus-neighbor instrument audit | Frozen radius | Claude; both verify |
| After rebuild | Five-call live API smoke test, one per condition | API key, live provider, frozen candidate settings | Abhinav runs; Claude audits |
| After smoke test | Memorization probe with positive and negative controls | Model/settings selected; probe controls verified | Abhinav runs; Claude scores; both interpret |
| Next | Engineering pilot; verify parsing, cost, latency, response stability and stop reasons | Smoke test and probe | Abhinav runs; Claude analyzes |
| After pilot review | Complete all 20 approval rows and refreeze | All scientific and engineering decisions settled | Both |
| Only after approval | Confirmatory AI generation, scoring, independent recomputation and figure production | Approved frozen confirmatory plan | Abhinav runs; Claude scores; both verify |
| In parallel, starting now | Portfolio skeleton, source ledger, data dictionary schema and citation audit | Official guide | Both |
| Starting now | Semifinal Drill #1; continue toward 30 total and five consecutive qualifying blind drills | Laptop and practice dataset | Both |
| Before state conference | Final portfolio PDF, structured data delivery plan, poster PDF, six-minute presentation, mock judge defense | Actual results and coordinator guidance | Both |
| Apr 15–17, 2027 | North Carolina TSA State Conference, Sheraton Greensboro at Four Seasons | State registration and completed entry | Both |

The registration window previously recorded as Dec 1, 2026–Feb 26, 2027 should be confirmed with the advisor before relying on it. Regional conferences are feedback opportunities, not qualifying rounds.

## 4. Ownership

**Abhinav**
- Complete reviewer A independently.
- Fill the recipient and send the coordinator email.
- Hold the API key in an environment variable; never commit it.
- Operate the smoke test, memorization probe, pilot and approved confirmatory run.
- Lead the scientific explanation and ensure every result can be reproduced.

**Pratyush**
- Complete reviewer B independently without seeing reviewer A's decisions.
- Lead poster layout and outsider-readability tests.
- Lead chart-choice and visual-storytelling semifinal drills.
- Independently explain the methods, limitations and results.

**Both**
- Do not view the other's episode decisions until both files are complete.
- Resolve review disagreements in writing.
- Decide the radius and all protocol choices together.
- Date and initial all 20 approval rows before confirmatory generation.
- Write and present the portfolio/poster in their own words.
- Rehearse the six-minute presentation with speaker switches.
- Complete and record the semifinal drills.
- Keep a truthful contribution log.

**Claude / code assistant**
- Maintain source restoration and code integrity.
- Run rebuilds and scoring when the required data and environment are available.
- Generate figures only from actual results.
- Draft technical materials for the students to verify and rewrite.
- Create blind practice datasets and score mock submissions.
- Never fabricate reviews, approvals, API results, placements or partner contributions.

## 5. Competition benchmark requirements

The two immediate North Carolina benchmarks are:
- Ronald Wilson Reagan High School: 2026 national 3rd.
- Central Academy of Technology and Arts: 2026 national 4th.

Their actual 2026 DSA portfolios and posters have not yet been inspected. Their prior placements establish a serious threat, not proof that the same students will return in 2027.

Obtain, where available:
1. Reagan's 2026 national DSA portfolio and poster.
2. Central Academy's 2026 national DSA portfolio and poster.
3. Washington TSA's 2026 state-winning portfolio and poster.
4. Basehor-Linwood's 2023 national second-place entry.
5. Rock Canyon's 2023 national sixth-place entry.

Score each against the actual 2027–2028 rubric. Do not claim our work is superior to materials we have not seen.

## 6. Non-negotiable scientific and presentation rules

- No confirmatory generation before the 20-row approval record and frozen plan agree.
- Do not count repeat responses as independent physical site-days.
- Do not assume the 500-row rule means 500 distinct site-days until the coordinator answers.
- Keep `generations.csv` as the proposed single AI-generated raw response dataset and describe `ai_generated_dataset.csv` as a derived summary view unless the coordinator directs otherwise.
- Do not call the study-defined POC median EPA's official combined site record.
- Do not claim a negative memorization probe proves no training-data contamination.
- Explain that IDW's inability to exceed its largest neighbor is mathematical by construction; distinguish operational and information-matched comparisons.
- Keep the contextual regression exploratory and unequal-information.
- Report missingness and false-alarm costs alongside recovery.
- Keep all four impact lenses grounded in sources and distinguish external context from outcomes measured by this project.
- No synthetic end-to-end output may be presented as an AI research result.
