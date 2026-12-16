# The Hidden Extremes

**2026-27 TSA High School Data Science and Analytics**  
Abhinav Basava and Pratyush, Panther Creek High School, NC

## About the project

During a wildfire smoke event, one air quality monitor can record a high concentration of fine particulate matter (PM2.5) even when nearby monitors report much lower levels. If that reading is missing, estimating it from surrounding monitors can hide the spike.

We're studying whether generative AI can recover these missing readings using nearby observations, smoke data and weather information. We're comparing its estimates with conventional statistical methods to see how often each method misses high concentrations or raises false alarms.

Our research focuses on wildfire smoke episodes in the western United States from 2021 to 2025.

## How it works

1. Collect daily PM2.5 measurements from the EPA and smoke and weather data from NOAA.
2. Identify and independently review candidate wildfire smoke episodes.
3. Withhold the PM2.5 reading at a target site and use the surrounding observations to estimate it.
4. Compare the AI estimates with the withheld measurements and two conventional methods: inverse-distance weighting (IDW) and contextual regression.
5. Measure how often the methods miss high readings, falsely flag lower readings or fail to produce an estimate.

We define a **hidden extreme** as a site-day with a PM2.5 concentration of at least 35.5 µg/m³ when all selected neighboring sites are below that threshold. IDW uses a weighted average of nearby readings, so it cannot recover an above-threshold value in this situation. We want to find out whether additional context helps AI overcome that limitation without introducing too many false alarms.

The 35.5 µg/m³ threshold is used for this study. Our site-day reference is not an official EPA site AQI value. The contextual regression comparison is exploratory because it does not use exactly the same inputs as the AI.

## Current progress

The data processing and evaluation pipeline is in development. We have a separate engineering pilot using 2020 data and synthetic tests for the confirmatory workflow.

The episode reviews and final research protocol have not been approved yet. We have not generated live AI estimates or completed the confirmatory study, so there are no AI performance results to report.

For the latest updates, see [project status](PROJECT_STATUS.md) and the [current protocol draft](CURRENT_PROTOCOL.md).

## Repository guide

| Location | Contents |
| --- | --- |
| [episodes/](episodes/) | Smoke episode screening, review materials and sampling |
| [pilot/](pilot/) | Data processing, prompts, baselines, scoring and tests |
| [research/](research/) | Literature review and research sources |
| [research-audits/](research-audits/) | AI-assisted research audits, scripts and outputs |
| [figures/](figures/) | Figures generated from project data, including radius comparisons |
| [portfolio/](portfolio/) | TSA portfolio drafts, data documentation and planning |
| [semifinal/](semifinal/) | Semifinal practice and drill records |

Other useful documents:

- [Known limitations](WEAKNESSES.md)
- [Source restoration report](portfolio/SOURCE_RESTORATION_REPORT.md)
- [Research register](research/RESEARCH_REGISTER.md)
- [Protocol approval](PROTOCOL_APPROVAL.md)
- [Changelog](CHANGELOG.md)

## Running the project

From the repository root, install the Python dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline self-test, synthetic end-to-end test and unit tests:

```bash
python pilot/11_selftest.py
python pilot/tests/e2e/e2e_confirmatory.py
python -m pytest
```

To reproduce the recorded development findings:

```bash
python pilot/20_development_findings.py
```

See the [pilot guide](pilot/README.md) and [episode screening guide](episodes/README.md) for the full workflow and data requirements. Do not run the confirmatory study until both partners have approved and frozen the protocol.

### Restoring from a Git bundle

The release bundle does not have a default HEAD. If cloning it, check out a release branch or tag explicitly:

```bash
git clone the-hidden-extremes_v18_complete.bundle repo
cd repo
git checkout claude/v18-release
```

A release tag such as `v18.1` can also be used. For older release details, see the [v16.1 application instructions](V16_1_APPLY.md).
