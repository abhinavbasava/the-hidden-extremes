# The Hidden Extremes

When nearby air monitors all read low, can a model recover a local spike in fine particles?

[Paper and poster](progress/Hidden_Extremes_Progress_Check.pdf) · [Paper](progress/Hidden_Extremes_Paper.pdf) · [Poster](progress/Hidden_Extremes_Poster.pdf) · [Generated data](progress/evidence/Hidden_Extremes_Local_Generated.csv)

The weather model missed 67 of 68 hidden highs. A hidden high is a daily PM2.5 reading of at least 35.5 µg/m³ when all three to five selected neighbors read below that cutoff. An average with positive weights cannot cross that line. A conditional model can, but rarely did in this test.

## What the data show

The first screen covered 2018–2020. It included 120 hidden highs. We used 2018 to train the first model and restricted evaluation to western sites. That removed 51 cases in 2018 and one in Georgia, leaving 68 hidden highs among 6,665 test records from 2019–2020.

We also asked which records an analyst should retrieve if readings were delayed. In 408 requests the neighbor model found 35 highs, the highest-neighbor rule found 32 and a distance-weighted average found 28. After excluding each target state's earlier measurements from training, the neighbor model tied the highest-neighbor rule at 32. The model's original probabilities implied about 49 highs in the first 408 records. Treat the ranking as exploratory.

## Reproduce the study

The [analysis notes](progress/README.md) describe the inputs, software, model settings and checks. The [calibration table](progress/results/calibration_by_review.csv) compares expected and measured counts. The [state comparison](progress/results/state_check.csv) records the geographic test.

## Separate follow-up study

The [later-season plan](CURRENT_PROTOCOL.md) covers a different question about a language model. Its confirmatory run is pending. The results above come from locally fitted Gaussian mixtures. No language model supplied the PM2.5 values in the CSV.

- [Project status](PROJECT_STATUS.md) records completed work and open decisions.
- [Research limits](WEAKNESSES.md) describes where the current evidence stops.
- [Sources](research/RESEARCH_REGISTER.md) and [restoration notes](portfolio/SOURCE_RESTORATION_REPORT.md) trace the inputs.
- [Change history](CHANGELOG.md) links earlier methods and development records.

## Working with the repository

The paper uses 35.5 µg/m³ as a daily comparison threshold. A site-day in these files is not an official EPA site AQI. A smoke polygon overhead does not establish the cause of pollution at ground level.

For the underlying workflows, see the [pilot guide](pilot/README.md), [episode screening guide](episodes/README.md) and [protocol approvals](PROTOCOL_APPROVAL.md). Both partners must approve and freeze the plan before the later study runs.

Project by Abhinav Basava and Pratyush Hesi. The [analysis notes](progress/README.md) describe the software and assistance used.
