
# The Hidden Extremes

**2026-27 TSA High School Data Science and Analytics**  
Abhinav Basava and Pratyush Hesi, Panther Creek High School, NC

## About the Project

During a wildfire smoke event, one air quality monitor can record a high concentration of fine particulate matter (PM2.5) even when nearby monitors report much lower levels. If that reading is missing, estimating it from surrounding monitors can hide the spike.

We're studying whether generative AI can recover these missing readings using nearby observations, smoke data, and weather information. We're comparing its estimates with conventional statistical methods to see how often each method misses high concentrations or raises false alarms.

Our research focuses on wildfire smoke episodes in the western United States from 2021 to 2025.

## How It Works

1. Collect daily PM2.5 measurements from the EPA and smoke and weather data from NOAA.
2. Identify and independently review candidate wildfire smoke episodes.
3. Withhold the PM2.5 reading at a target site and use surrounding observations to estimate it.
4. Compare the AI estimates with the withheld measurements and two conventional methods: inverse-distance weighting (IDW) and contextual regression.
5. Measure how often each method misses high readings, falsely flags lower readings, or fails to produce an estimate.

We define a **hidden extreme** as a site-day with a PM2.5 concentration of at least 35.5 µg/m³ when all selected neighboring sites are below that threshold.

Since IDW calculates a weighted average of nearby readings, it cannot estimate a concentration above the highest neighboring measurement. We want to find out whether additional environmental context helps AI overcome this limitation without introducing too many false alarms.

The 35.5 µg/m³ threshold is used for this study. Our site-day reference is not an official EPA site AQI value. The contextual regression comparison is exploratory because it does not use exactly the same inputs as the AI.

## Current Progress

The data processing and evaluation pipeline is currently in development. We have a separate engineering pilot using 2020 data and synthetic tests for the confirmatory workflow.

The episode reviews and final research protocol are still pending approval. We have not completed the confirmatory study or generated live AI estimates.

For more information, see the [project status](PROJECT_STATUS.md) and [current research protocol](CURRENT_PROTOCOL.md).

## Repository Structure

| Directory | Description |
| --- | --- |
| [episodes/](episodes/) | Wildfire smoke episode screening, review materials, and sampling |
| [pilot/](pilot/) | Data processing, AI prompts, statistical models, scoring, and testing |
| [research/](research/) | Literature review and research sources |
| [research-audits/](research-audits/) | AI-assisted research audits and supporting analyses |
| [figures/](figures/) | Figures and visualizations generated from project data |
| [portfolio/](portfolio/) | TSA portfolio drafts and project documentation |
| [semifinal/](semifinal/) | Semifinal preparation and practice |

### Additional Documentation

- [Project Status](PROJECT_STATUS.md)
- [Current Research Protocol](CURRENT_PROTOCOL.md)
- [Known Limitations](WEAKNESSES.md)
- [Research Register](research/RESEARCH_REGISTER.md)
- [Source Restoration Report](portfolio/SOURCE_RESTORATION_REPORT.md)
- [Protocol Approval](PROTOCOL_APPROVAL.md)
- [Changelog](CHANGELOG.md)

## Getting Started

Clone the repository:

```bash
git clone https://github.com/abhinavbasava/the-hidden-extremes.git
cd the-hidden-extremes
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Running Tests

```bash
python pilot/11_selftest.py
python pilot/tests/e2e/e2e_confirmatory.py
python -m pytest
```

### Reproducing Development Findings

```bash
python pilot/20_development_findings.py
```

See the [pilot guide](pilot/README.md) and [episode screening guide](episodes/README.md) for the full workflow and data requirements.

Do not run the confirmatory study until both partners have approved and frozen the research protocol.

### Restoring from a Git Bundle

If using the release bundle instead of cloning from GitHub, check out the release branch explicitly:

```bash
git clone the-hidden-extremes_v18_complete.bundle repo
cd repo
git checkout claude/v18-release
```
