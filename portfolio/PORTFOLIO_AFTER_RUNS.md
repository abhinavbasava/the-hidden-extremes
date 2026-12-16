# From live runs to the finished portfolio

Entry: the original Opus 5.5 study (`ENTRY_DECISION_DEC16.md`). The portfolio and poster are built from `design/v19/`.

## Steps once both partners have approved and the confirmatory run is scored

1. Score the run with `pilot/10_score.py` as `pilot/README.md` describes. It writes `SCORES.csv` and `SCORES_calibration.csv`.
2. `python design/v19/src/make_results_figures.py --scores SCORES.csv` writes Figures 3 to 5 and `results_numbers.json`.
3. `python design/v19/src/build_portfolio.py`, then `python design/v19/src/render.py --built`. The confirmatory page and poster box fill in from those files, and the PDFs land in `design/v19/build/`.
4. Check the headline sentence against the verdict `10_score.py` printed under the frozen plan. If they differ, the scorer wins. Edit the poster headline by hand, because it still describes the development result.

Without a results file the build keeps the reserved frames. `--demo` figures are watermarked and the build refuses them. `python design/v19/src/test_pipeline.py` checks those guards.

## What the pipeline does not do

- It does not write the Purpose, Conclusion, Next steps, References or AI reflection pages. Those are yours (questions 7 and 8 especially), and the contents page already lists their page numbers.
- Team ID and the advisor certification stay blank until you fill them.
- It does not run any API request. Live runs need both partners' approval, and keys stay in environment variables.
