# Entry decision, Dec 16: original Opus 5.5 study

The regional entry is the original project: can Claude Opus 5.5 reconstruct withheld EPA PM2.5 readings on smoke days, compared with IDW and a contextual regression. The portfolio and poster base is `design/v19/` (PR #18). V21 (`submissions/regional_v21/`) is reference and fallback only.

## Why the original has the better chance

- **Theme fit.** The 2027-28 guide asks for an AI-generated climate or environment dataset. The Opus study uses a general-purpose generative AI model. V21 uses a Gaussian mixture fitted locally, and nobody has confirmed that counts.
- **Verifiability.** The repo has the plan, the freeze, the tests and the held-back 2021-2025 data. V21's numbers come from a ZIP we do not have.
- **Validation.** The weakness both versions share is independent validation. Only the original design has it built in.

## What V21 does better today

- It has finished results. The original has development results only, and its confirmatory pages are empty until the live runs happen.

## Risk and fallback

- The original needs both partners' approval and the live runs before the portfolio has AI results. Cost scenarios are in `portfolio/opus55_cost_scenarios.csv`.
- If the runs are not done by about Jan 15, 2027, reassess. Enter V21 only after the coordinator confirms the dataset question, and only with its numbers reproduced from source.
- Neither version has been scored by an independent judge.
