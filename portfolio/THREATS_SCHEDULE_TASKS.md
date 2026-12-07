# Threats to winning, execution schedule and who does what (v17, Dec 5, 2026)

## 1. Ranked threats (most damaging first)

| # | Threat | Why it costs points or the entry | Smallest fix | Owner |
|---|---|---|---|---|
| 1 | No AI results yet | Results ×2, Supporting information ×2 need them: about 40 points | Reviews → freeze → run; nothing else until then | Both |
| 2 | Losing an NC slot to Reagan HS (2026 national 3rd) or Central Academy of Technology and Arts (2026 national 4th) | Only three teams of two per state reach Nationals | Treat the state conference as the final; finished results and poster by early March | Both |
| 3 | Semifinal unpractised | 80 points; independent of the project | Weekly two-hour drills from Dec 6; battery-only; new dataset each time | Both |
| 4 | Theme challenge: "this is an AI audit, not an AI dataset" | A strict judge could deduct under Definition or Completeness | Written coordinator answer; `ai_generated_dataset.csv` (≥500 distinct target site-days) cited with model and prompts | Abhinav sends; both sign |
| 5 | Students cannot explain the statistics | Judges question both partners | Each partner explains the frame bound, SEDI, false-alarm price and the probe from memory, recorded | Both |
| 6 | Reviews not independent or not done | Population and kappa become indefensible | Each partner reviews the 52 Western episodes alone; merge only after both finish | Abhinav, Pratyush |
| 7 | Methods overflow one page; jargon on poster | Completeness and Aesthetics deductions | One-page flow diagram; jargon moves to Appendix | Both (Claude drafts) |
| 8 | Reference-data challenge (T640 bias dispute is live at EPA) | "Your truth is biased" | Broad check done: flips are rare among comparable site-days, but non-T640 drops 19.4% of site-days. Finish the target-plus-neighbor audit on the hidden extremes and families before claiming robustness | Claude computes after the radius decision; both present |
| 9 | Memorization objection | "It just remembered EPA data" | Run the probe before the pilot; report it on the poster in one line | Both run; Claude scores |
| 10 | Format penalty (professional citation style, 20%) | Rules violation | APA throughout; three resource types | Both |
| 11 | Hidden extremes look rigged against IDW | Fairness | Say it first: IDW cannot flag them by construction; the question is whether anything can; show the always-high reference row | Both |
| 12 | Tool or API failure in the run window | Delays results | Smoke test now; key in an environment variable; pilot before confirmatory | Abhinav |

## 2. Schedule (dependencies in order)

| Dates | Step | Depends on | Owner |
|---|---|---|---|
| Dec 7 | Add the advisor's address to the Gmail draft and send the five questions | — | Abhinav |
| by Feb 26, 2027 (confirm) | NC conference registration window, reported as Dec 1 – Feb 26 | Advisor | Advisor |
| Dec 6 | First two-hour semifinal drill | — | Both |
| Dec 6–8 | 52 Western reviews, each partner alone; 4 Southeast scope notes | — | Abhinav, Pratyush |
| Dec 9 | Merge reviews; kappa; settle disagreements | Both reviews done | Both (Claude runs the merge) |
| Dec 9–10 | Radius decision (200 vs 150 km) from reviewed family counts; rebuild registry (v16.1 neighbor provenance), sample, prompts; run the target-plus-neighbor instrument audit | Merge | Both decide; Claude rebuilds |
| Dec 10 | Five-request smoke test; memorization probe (~170 requests) | API key; rebuild | Abhinav runs; Claude scores |
| Dec 11–12 | 750-request pilot on the rebuilt pipeline; parse, cost, latency, repeat stability | Smoke test | Abhinav runs; Claude analyses |
| Dec 13–15 | Date and initial the 20 approval rows; refreeze | Pilot reviewed | Both |
| Dec 16–Jan 10 | Confirmatory generation (about 11,000 requests; under $2 at listed Haiku 5.5 prices); scoring; figures | Approval | Abhinav runs; Claude scores |
| by Dec 20 | Portfolio skeleton in the guide's order, student-written | — | Both |
| by Jan 10 | Poster draft one; five-outsider test | Results | Both |
| January | TSA posts the national submission details under Competition Updates | — | Advisor |
| Feb (date TBC) | Regional: get judge feedback | Draft materials | Both |
| April 15–17, 2027 | NC State Conference, Sheraton Greensboro at Four Seasons: qualify | Final materials | Both |
| mid-May | National upload (deadline posted in January) | Qualification | Both |
| June 2027 | Nationals | — | Both |

## 3. Who does what

**A. Claude can do alone:** restoration and verification (done), rebuilds after each decision, scoring,
figures from real outputs, drafts of the dictionary and Methods diagram for the students to rewrite, citation
checks, semifinal practice datasets, mock judge questions.

**B. Abhinav:** send the coordinator email; hold the API key (environment variable only); run the smoke test,
probe, pilot and confirmatory jobs; review the 52 Western episodes alone.

**C. Pratyush:** review the 52 Western episodes alone (without seeing Abhinav's sheet); own the poster
layout and the five-outsider test; lead the semifinal chart-choice drills.

**D. Both:** Dec 15 decisions and the 20 approval rows (dated, initialled); write the portfolio and poster in
their own words; rehearse the six-minute talk with speaker switches; weekly semifinal drills; honest
contribution log.

Not delegable to Claude: the reviews, the approvals, the coordinator correspondence, the presentation, and
anything a judge will ask the students to explain.
