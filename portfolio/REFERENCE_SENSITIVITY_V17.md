# Does the definition of "truth" change which days are high? (v17 data, interpretation corrected in v18)

Development data only (no AI). 15 project states. A "high" site-day reaches 35.5 µg/m³ under the study's
site-day definition. Source: `episodes/10_reference_sensitivity.py` on the restored AQS archives;
aggregate tables `episodes/reference_sensitivity_*_summary.csv` (no site identifiers or concentrations).

| Truth definition | 2018–2020 site-days | High | Status changes vs primary | 2021–2025 site-days | High | Status changes vs primary |
|---|---|---|---|---|---|---|
| **Primary: median of POC-level medians** | 299,008 | 4,014 | — | 592,273 | 4,107 | — |
| Maximum POC (upper-bound stress test) | 299,008 | 4,160 | 146 | 592,273 | 4,274 | 167 |
| Non-T640 POCs only | 269,002 | 3,717 | 16 | 477,234 | 3,707 | 31 |
| Designated primary monitor, collocated fallback (approximation*) | 240,114 | 3,418 | 87 | 557,803 | 3,850 | 119 |

\* EPA AirData's current "NAAQS Primary Monitor" flag applied to each flagged monitor's whole record
(`episodes/11_primary_periods_from_airdata.py`). Not date-ranged AQS periods. Site-days without a single
active flagged period are left out (58,894 in 2018–2020; 34,470 in 2021–2025), never filled from POC order.
"Status changes" count site-days whose high/low status differs, among days both definitions cover.

**What this does and does not show (corrected v18).** Among site-days that both definitions cover,
switching the truth definition flips high/low status rarely: at most 167 of 592,273 (2021–2025). That is a
statement about comparable site-days in the whole 15-state source population, and it has two limits a judge
will spot:

- **Coverage.** The non-T640 scenario keeps 477,234 of 592,273 site-days (80.6%) and drops 115,039 (19.4%)
  in 2021–2025; 269,002 of 299,008 (90.0%) and 30,006 dropped (10.0%) in 2018–2020. The dropped T640-only
  site-days could differ systematically, and dropping them changes which neighbors exist, which changes IDW
  values and which days count as hidden extremes. The 31 and 16 flips say nothing about those days.
- **Denominator.** Almost all site-days are far from 35.5 µg/m³, so an all-site-day denominator makes any
  flip count look small. The relevant denominators are the reviewed smoke-supported days, the high days,
  the hidden extremes and the families.
- **Direction.** Maximum-POC flips can only go low to high (the maximum is never below the median). The
  direction of the non-T640 and primary-monitor flips is not in these aggregate tables.

Correct claim today: **reclassification is uncommon among comparable site-days in the broad source
population.** Whether that holds for the reviewed smoke population, the hidden extremes and the families is
not yet established. The target-plus-neighbor audit after the radius decision must report, for each of those
populations: retained and excluded observations, low-to-high and high-to-low transitions, coverage changes,
family changes and hidden-extreme status changes. If an alternative neighbor network is used for an AI
sensitivity comparison, its prompts must be regenerated.

**Instrument mix.** Site-days with any T640 POC: 38,994 of 299,008 (13%) in 2018–2020; 149,200 of 592,273
(25%) in 2021–2025. T640-only site-days: 30,006 and 115,039. No POC-day mixes method classes.

**Limits.** These counts cover all site-days in the 15 states, not only the reviewed smoke episodes; the
hidden-extreme-specific audit (targets and neighbors) is `pilot/21_truth_instrument_audit.py`. On Dec 6 it
passed its self-check on the restored data (the POC-median rule reproduces all 2,586 development rows exactly),
then refused as designed: the private registry was built at 200 km with v12/v13 code, `design_config.json`
still says 150 km, and v16.1 requires stored neighbor IDs and distances. It runs after the radius decision and
the registry rebuild (`pilot/test_logs/truth_instrument_audit_v17_refusal.txt`). The primary-
monitor row is approximate until date-ranged periods are obtained from the state agencies or AQS.
