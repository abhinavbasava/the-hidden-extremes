# Consolidated Dec 7 audit of v18 (ChatGPT plus a forensic audit): classification (Claude, v18.1)

Classes: CI correct and important · CM correct but minor · PC partially correct · AA already addressed ·
UN unsupported · IN incorrect. Raw chat text is not stored.

| # | Point | Class | Evidence / action |
|---|---|---|---|
| 1 | Reviewer files are identical; 56 rows (52 West + 4 Southeast); zero decisions, reasons, dates, initials | CI | `cmp` identical; counts confirmed Dec 7. They are blank templates by design; the human reviews have not started |
| 2 | Zero semifinal drills; no portfolio or poster PDFs | CI | `semifinal/DRILL_LOG.csv` holds only its header; no PDFs |
| 3 | P0 exporter checks repeats against the run manifest, not the frozen plan | CI | Confirmed (`integrity_problems` used `man["repeats"]`). New `aggregate_lib.frozen_run_problems` takes repeats, model, temperature and max_tokens from the plan; the scorer and the exporter both call it |
| 4 | P0 exported site metadata not checked against `pilot_inputs.csv` | CI | Confirmed. `metadata_problems` compares site, name, state, region, lat, lon, date; exported metadata is rebuilt from the inputs; 5 negative tests |
| 5 | P0 an engineering-pilot run could be exported as the competition dataset | CI | Confirmed. Default mode now requires plan mode `confirmatory`, approval status `approved` and the approval record hash; `--engineering` and `--fixture` stamp every row NOT_FOR_SUBMISSION |
| 6 | P0 fake-provider rows were `is_mock=False` with `fixture_` IDs | CI | Confirmed. The generator records `transport` (live_https only when urllib's own urlopen is in place); the fake provider labels its rows `synthetic_fixture`; the export refuses non-live transport, fixture IDs, mock rows and rows without provenance; the e2e test proves fixture rows cannot pass |
| 7 | Do not impose 500 distinct site-days before the coordinator answers | CI | Kept as a warning; output now reports physical site-days, target x condition cells, raw responses and repeats separately |
| 8 | P1 FAR and Peirce need missing-low scenarios | CI | Added quiet/alarm FAR and Peirce; e2e checks the formulas |
| 9 | Strata are pooled, design-weighted, descriptive, not family-weighted | AA | Already labelled descriptive; note now says "NOT family-weighted" explicitly |
| 10 | Source-drift policy for EPA republishing | CI | `23_verify_sources.py --check-live N` reports SOURCE_REVISED separately from local corruption and never replaces pinned files. Dec 7 run: all 8 AQS archives and 10 random NOAA files identical |
| 11 | Portfolio picks the top 24; poster the top 12; semifinal the top 10 | AA | In the guide notes since v13; restated in status and threats |
| 12 | Per-criterion semifinal thresholds (18/18/9/18/9, ≥76, five in a row) | CI | Added to `semifinal/PRACTICE_PLAN.md` |
| 13 | Washington 2026: Bothell (WTSA page) vs Tesla STEM (CSTA report) | CI | Recorded as unresolved in the winner file; needs WTSA's awards PDF |
| 14 | Reagan's advisor named NC HS Advisor of the Year | UN (not checked) | Not re-verified Dec 7; not used |
| 15 | NC registration Dec 1, 2026 – Feb 26, 2027 | UN (not checked) | Reported by ChatGPT; added to the schedule marked "confirm" |
| 16 | Gmail draft has no recipient | CI | Correct by design: the advisor's address must be added before sending |
| 17 | Bundle has no default HEAD; document checkout | CM | README now gives the checkout command |
| 18 | "Freeze v18; no further release" (forensic audit) | IN | Four confirmed P0 gaps required this patch |
| 19 | "Engineering is done"; "cannot lose on rigor"; "10x more reproducible" | UN | No AI results exist; comparisons unsupported |
| 20 | Three visuals maximum on the poster | AA/CM | Blueprint already uses three anchors as a design choice, not a rule |

## Claude errors this round

The v18 export closed the one-answer gap but left four others open (plan repeats, metadata, mode, provenance).
