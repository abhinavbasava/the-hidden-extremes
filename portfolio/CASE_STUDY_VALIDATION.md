# Validating a poster case before using it (v15)

ChatGPT's v14 audit suggested the largest development hidden extreme as the poster's opening case and said to
validate it first. Claude did, from the raw EPA AQS daily file (`daily_88101_2020.csv`) and the AQS API.

## The largest case fails as a poster case: Mammoth Lakes, CA (06-051-0001), Oct 23, 2020

| Check | Finding |
|---|---|
| Reading | 295.2 µg/m³; IDW 18.8; highest of 5 neighbors 24.9 (Bishop Tribe EMO, 58 km); nearest neighbor Lee Vining, 38 km, 17.3 |
| Instrument | One instrument that day: Teledyne T640X, corrected (method 738, POC 26). The original T640X stream (method 238, 297.1) is excluded by design |
| Collocated filter | The site also runs a filter FRM (method 145, POC 5) every third day. On 11 sampling days from Sep 6 to Oct 24, 2020 with the T640X at 100 or more, the filter read 0.47-0.78 of the T640X (median 0.54). In clean August air they agreed (0.89-1.13) |
| Smoke | AQS flags exceptional events on the day (event type "Events Included" in the API, "Included" in the file). The Creek Fire burned west of the Sierra crest that autumn |
| Verdict | Very likely a real smoke spike, but its size is uncertain by up to a factor of two. Scaled by 0.54 it would still be a hidden extreme (about 160), but a poster headline cannot rest on it |

Why this matters: EPA's chamber studies found "large positive and negative artifacts" in T640 readings of
biomass smoke and warned they can produce "false exceedances" (Long et al. 2023, J. Air Waste Manag. Assoc.,
PMC10112149); a national comparison found light-scattering FEMs read 28% above collocated filters on average
(Khan et al. 2024, Atmosphere). Filters can read low in smoke too, because semi-volatile organics evaporate
(Holder et al. 2020, Sensors, PMC7506753). Neither instrument is perfect; two that agree are much stronger.

## The case the figure now shows: Spanish Fork, UT (49-049-5010), Sep 14, 2018

| Check | Finding |
|---|---|
| Reading | Filter FRM (method 145) 71.5 and Thermo 5030 SHARP beta monitor (method 184) 68.6 µg/m³: two instrument types within 4%; site-day value 70.05 |
| Neighbors | Lindon 23 km: 9.1; Herriman 51 km: 3.7; Copper View 55 km: 7.4; Hawthorne 69 km: 8.2; Rose Park 76 km: 9.6. IDW 8.2 (88% below the truth); highest neighbor 9.6 |
| Smoke | AQS event flags ("Included") on Sep 14-15 and 17-18 at both instruments; the day before, both read under 11 (filter 10.5, beta 5.6). The Pole Creek and Bald Mountain fires were burning in southern Utah County that week (local news coverage, e.g. BYU Daily Universe, Sep 14, 2018) |
| Verdict | The strongest validated development case: two instruments agree, five neighbors within 76 km all read under 10 |

Before the confirmatory results go on the poster, run the same checks on any case you plan to name:
`python pilot/21_truth_instrument_audit.py ...` gives the instrument mix, and the case table it writes shows the
filter-to-T640 ratio for a site.

## How much does instrument doubt change the hidden-extreme finding?

From `pilot/truth_instrument_dev_sensitivity.csv` (200 km, 2018-2020): 114 of 133 hidden extremes rest on
filter, beta or other non-T640 instruments; 15 on a T640 alone; 4 on a T640 plus another instrument. Halving
every T640-only reading and taking the non-T640 value on mixed days leaves **120 of 133** hidden extremes. In
the 2021-2025 automated frame, 172 of 177 hidden extremes rest on non-T640 instruments. The concept is robust;
individual cases need checking.
