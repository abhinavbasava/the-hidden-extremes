# Validating a poster case before using it (v16.1 update pending method audit)

ChatGPT's v14 audit suggested the largest development hidden extreme as the poster's opening case and said to
validate it first. Claude did, from the raw EPA AQS daily file (`daily_88101_2020.csv`) and the AQS API.

## The largest case fails as a poster case: Mammoth Lakes, CA (06-051-0001), Oct 23, 2020

| Check | Finding |
|---|---|
| Reading | 295.2 µg/m³; IDW 18.8; highest of 5 neighbors 24.9 (Bishop Tribe EMO, 58 km); nearest neighbor Lee Vining, 38 km, 17.3 |
| Instrument | The recorded target stream is Teledyne T640X, corrected (method 738, POC 26). The original T640X stream (method 238, 297.1) is excluded by design; v16.1 still requires the method-code audit for every target and selected neighbor |
| Collocated filter | The site also runs a filter FRM (method 145, POC 5) every third day. On 11 sampling days from Sep 6 to Oct 24, 2020 with the T640X at 100 or more, the filter read 0.47-0.78 of the T640X (median 0.54). In clean August air they agreed (0.89-1.13). This is a small site/time-specific comparison, not a universal calibration factor |
| Smoke | AQS flags exceptional events on the day (event type "Events Included" in the API, "Included" in the file). The Creek Fire burned west of the Sierra crest that autumn |
| Verdict | Very likely a real smoke spike, but its size is uncertain by up to a factor of two. A 0.54 scaling is an illustrative site-specific scenario, not a validated correction; a poster headline cannot rest on it |

Why this matters: the literature identifies method-dependent comparability and possible optical-monitor artifacts
under biomass smoke. The source-access ledger currently records abstract-level access for some instrument papers;
verify full text and supplements before quoting detailed mechanisms or national bias percentages. Filters can also
read low in smoke when semi-volatile organics evaporate (Holder et al. 2020). No single method is treated as
perfect ground truth; independent agreement is stronger, but not a substitute for auditing the full neighbor network.

## The development case candidate: Spanish Fork, UT (49-049-5010), Sep 14, 2018

| Check | Finding |
|---|---|
| Reading | Filter FRM (method 145) 71.5 and Thermo 5030 SHARP beta monitor (method 184) 68.6 µg/m³: two instrument types within 4%; site-day value 70.05 |
| Neighbors | Lindon 23 km: 9.1; Herriman 51 km: 3.7; Copper View 55 km: 7.4; Hawthorne 69 km: 8.2; Rose Park 76 km: 9.6. IDW 8.2 (88% below the truth); highest neighbor 9.6 |
| Smoke | AQS event flags ("Included") on Sep 14-15 and 17-18 at both instruments; the day before, both read under 11 (filter 10.5, beta 5.6). The Pole Creek and Bald Mountain fires were burning in southern Utah County that week (local news coverage, e.g. BYU Daily Universe, Sep 14, 2018) |
| Verdict | A strong development case: two target measurement methods agree, and five neighbors within 76 km read under 10. Recheck neighbor method classes before final poster use |

Before any case goes on the poster, run the v16.1 method-code audit on all raw source archives and verify the
selected neighbor methods as well as the target methods. `pilot/21_truth_instrument_audit.py` now classifies both
ends of the interpolation network. A target-only case validation is not enough.

## How much does instrument doubt change the hidden-extreme finding?

The earlier development and 2021-2025 counts were based on target-only name-based classification and did not
include the selected neighbors. They are superseded for final reporting by the v16.1 method-code audit and non-T640
neighbor re-selection. The 0.5 multiplier is an illustrative stress scenario, not a calibrated correction. Do not
quote the earlier 114/133, 120/133 or 172/177 counts as validated robustness results until the raw archives and
rebuilt private registry have been processed with v16.1. A full AI comparison under changed neighbor inputs would
require regenerated prompts and outputs.
