# The Hidden Extremes

[December report and poster](Hidden_Extremes_Progress_Check.pdf) · [Paper](Hidden_Extremes_Paper.pdf) · [Poster](Hidden_Extremes_Poster.pdf)

The weather model missed 67 of 68 local spikes when nearby monitors stayed below 35.5 µg/m³. The experiment withheld one daily measurement at a time at 220 western U.S. sites. The 6,665 records span 215 dates in 2019 and 2020. Several sites share the same smoke events.

## Reading the data

Each [generated row](evidence/Hidden_Extremes_Local_Generated.csv) contains a coded site, date, last training year and seven estimates for each of three models. The paper defines the 24 columns on pages 4 and 5. Join the file to [the measured values and comparison estimates](evidence/forward_estimates.csv) on all three keys, `site_code`, `date` and `trained_through`.

The [year and region counts](results/scope.csv) explain the different denominators in the paper. The initial screen found 120 hidden highs. Of these, 51 were in the training year and one was outside the West. Only one of the 68 remaining cases came from 2019.

| Question | File | Result |
| --- | --- | --- |
| Which measurements were missed? | [68 pairs](hidden_pairs.csv) | One weather median reached the cutoff. |
| How often did the methods flag and miss highs across all records? | [Comparison](results/full_comparison.csv) | Weather missed 302 highs. Inverse-distance weighting missed 262. |
| Can staff prioritize records for retrieval? | [Ranking](results/state_check.csv) | The neighbor model found 35 highs in 408 requests. It found 32 after excluding target-state training data. |
| Were its probabilities accurate? | [Calibration](results/calibration_by_review.csv) | The probabilities for the 408 selected records added to 49.3 expected highs. Staff would find 35. |

The retrieval exercise assumes staff can obtain a delayed measurement. An instrument that failed may have recorded nothing. The study cutoff is a comparison rule for daily particle concentrations. These estimates do not establish individual exposure or wildfire attribution.

## Rebuild from the repository root

Use Python 3.12 in a separate environment with Bash and GNU sha256sum. The scripts need the existing [pilot inputs](../pilot/) in the same checkout. The first step in [development.py](evidence/development.py) verifies the Git hashes of all five dependencies. No API account or network access is needed after installing the dependencies.

```bash
python -m venv .venv-progress
source .venv-progress/bin/activate
cd progress
python -m pip install -r requirements.txt
bash reproduce.sh
python build.py
python verify.py
```

To inspect the saved results without fitting the models again, run `sha256sum -c results.sha256` and `python verify.py` inside this directory. The manifest covers 12 CSV files. Additional checks cover row counts, year order, paired measurements, errors, interval coverage, ranking, calibration and PDF navigation. Numerical libraries can give different last digits on different platforms.

## How the estimates were made

[generate.py](evidence/generate.py) fits conditional Gaussian mixtures using earlier years. The 2019 estimates use 2018 training records. The 2020 estimates use 2018 and 2019. The models use neighbor summaries, then plume and weather information. The script calculates quantiles and exceedance probabilities and draws three simulated readings per model. The [model record](evidence/model_record.json) lists seeds, inputs, training counts and fitted components. No text prompt generated these values.

The bibliography on page 17 links the EPA and NOAA data sources, methods papers and PublicaMundi boundary data. Font licenses accompany the typefaces under [fonts](fonts/). ChatGPT and Claude assisted with research, writing, code and layout. The [separate protocol](../CURRENT_PROTOCOL.md) concerns a later evaluation. These files contain no later-season scores.
