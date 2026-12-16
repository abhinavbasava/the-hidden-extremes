"""Quantify sensitivity to POC aggregation and T640 inclusion (v16.1).

Primary reference: this study-defined median of POC-level 24-hour medians, matching
01_site_days.py. It is not asserted to be EPA's official combined site data record
or NAAQS design-value input. Alternatives are diagnostics, not replacement truth:
maximum POC value and median of non-T640 POC-days. The daily AQS extract does not
carry date-ranged primary designations; the optional --primary-periods input must
supply authoritative AQS Primary Monitor Periods records for every site-date.
POC number is not a primary-monitor flag, so lowest-POC is NOT a valid proxy.

The method map is dated to the live EPA criteria-method table snapshot recorded
in episodes/aqs_88101_method_classes.csv. Unknown method codes stop the run.

Usage:
  python 10_reference_sensitivity.py daily_88101_2021.csv daily_88101_2022.csv \
      --out reference_sensitivity [--method-map aqs_88101_method_classes.csv]
      [--primary-periods primary_monitor_periods.csv]
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aqs_method_lib import DEFAULT_MAP, EPA_METHODS_SNAPSHOT, EPA_METHODS_URL, load_method_classes  # noqa: E402
from reference_lib import ALL_STATES, WEST, read_poc_days, site_day_table  # noqa: E402
from primary_monitor_lib import (load_primary_periods, appendix_n_like_values_fast,  # noqa: E402
                                 require_naaqs_suitable_poc_days_fast, active_periods)

USG = 35.5


def summarize(d, name, values, available=None):
    x = d[values]
    m = x.notna() if available is None else available & x.notna()
    high = x[m] >= USG
    return {"scenario": name, "site_days_available": int(m.sum()), "high_site_days": int(high.sum()),
            "high_share": float(high.mean()) if m.any() else np.nan, "site_days_affected": np.nan}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("daily", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--method-map", default=DEFAULT_MAP)
    ap.add_argument("--primary-periods", default=None,
                    help="optional authoritative, date-ranged AQS primary-monitor-period CSV; never use POC order as a proxy")
    ap.add_argument("--partial-primary-coverage", action="store_true",
                    help="v17: allow a primary-period file that does not cover every site-date (for example "
                         "11_primary_periods_from_airdata.py's current-flag approximation); uncovered site-dates "
                         "are left out of the primary scenario and counted, never filled from POC order")
    ap.add_argument("--states", choices=["West", "all"], default="all",
                    help="all 15 project states (default) or West only")
    a = ap.parse_args()
    method_classes = load_method_classes(a.method_map)
    states = WEST if a.states == "West" else ALL_STATES
    frames = [read_poc_days(path, states, method_classes, method_map_path=a.method_map) for path in a.daily]
    pocs = pd.concat(frames, ignore_index=True)
    sd = site_day_table(pocs)
    if sd.duplicated(["site", "date"]).any():
        raise SystemExit("REFUSED: duplicate site/date after combining AQS archives; check input files")
    rows = [summarize(sd, "primary: median across POC-day medians", "truth"),
            summarize(sd, "alternative: maximum POC-day median", "truth_max_poc"),
            summarize(sd, "sensitivity: median across non-T640 POC-days", "truth_non_t640")]
    primary_high = sd.truth >= USG
    max_high = sd.truth_max_poc >= USG
    non_high = sd.truth_non_t640 >= USG
    primary = None
    if a.primary_periods:
        # Appendix N's combined site record uses suitable FRM/FEM/ARM monitors.
        # The main study's retained POC population is separately defined; fail closed
        # rather than silently treating an unsuitable method as regulatory truth.
        periods = load_primary_periods(a.primary_periods)
        partial = a.partial_primary_coverage
        approximate = periods.primary_source.str.contains(r'approximation|current designation', case=False, regex=True, na=False)
        if approximate.any() and not partial:
            raise SystemExit('REFUSED: current-flag approximation requires --partial-primary-coverage; not authoritative history')
        if (approximate & periods.collocated_pocs.str.strip().ne('')).any():
            raise SystemExit('REFUSED: current-flag approximation must not infer collocated fallback; use documented dated metadata')
        cov = active_periods(pocs, periods)
        n_uncovered = int((cov.n_active != 1).sum())
        require_naaqs_suitable_poc_days_fast(pocs, periods, allow_partial=partial)
        primary = appendix_n_like_values_fast(pocs, periods, allow_partial=partial)
        rows.append({"scenario": "primary-period coverage: site-days with no single active period (left out)",
                     "site_days_available": int((cov.n_active == 1).sum()), "high_site_days": np.nan,
                     "high_share": np.nan, "site_days_affected": n_uncovered})
        sd = sd.merge(primary, on=["site", "date"], how="left", validate="one_to_one")
        # A site-day with neither a valid primary value nor an explicitly
        # collocated valid value is missing under the Appendix N-like rule.
        # Preserve it as missing and report coverage rather than silently
        # borrowing an arbitrary same-site POC or dropping it without a count.
        rows.append(summarize(sd, "sensitivity: designated primary POC with collocated fallback (Appendix N-inspired)",
                              "truth_primary_appendix_n_like"))
        primary_available = sd.truth_primary_appendix_n_like.notna()
        rows.append({"scenario": "median vs designated-primary sensitivity: classification changes among available site-days",
                     "site_days_available": int(primary_available.sum()), "high_site_days": np.nan, "high_share": np.nan,
                     "site_days_affected": int(((sd.loc[primary_available, "truth"] >= USG) !=
                                                (sd.loc[primary_available, "truth_primary_appendix_n_like"] >= USG)).sum())})
        rows.append({"scenario": "designated-primary site-days without primary or documented collocated value",
                     "site_days_available": len(sd), "high_site_days": np.nan, "high_share": np.nan,
                     "site_days_affected": int((~primary_available).sum())})
        rows.append({"scenario": "designated primary POC missing; collocated fallback used",
                     "site_days_available": len(sd), "high_site_days": np.nan, "high_share": np.nan,
                     "site_days_affected": int(primary.n_collocated_fallback_pocs.gt(0).sum())})
        primary[["site", "date", "designated_primary_poc", "collocated_pocs",
                 "truth_primary_appendix_n_like", "primary_selection_source", "collocation_source",
                 "daily_value_rule", "n_collocated_fallback_pocs", "fallback_poc_ids",
                 "n_available_pocs"]].to_csv(f"{a.out}_primary_monitor_site_days.csv", index=False)
    summary = pd.DataFrame(rows)
    extra = [
        {"scenario": "median vs maximum POC: classification changes", "site_days_available": len(sd),
         "high_site_days": np.nan, "high_share": np.nan, "site_days_affected": int((primary_high != max_high).sum())},
        {"scenario": "median vs non-T640: classification changes among non-T640-available days",
         "site_days_available": int(sd.truth_non_t640.notna().sum()), "high_site_days": np.nan,
         "high_share": np.nan,
         "site_days_affected": int(((primary_high != non_high) & sd.truth_non_t640.notna()).sum())},
        {"scenario": "site-days with 2+ POCs", "site_days_available": len(sd), "high_site_days": np.nan,
         "high_share": np.nan, "site_days_affected": int((sd.n_poc > 1).sum())},
        {"scenario": "site-days with any T640 POC-day", "site_days_available": len(sd), "high_site_days": np.nan,
         "high_share": np.nan, "site_days_affected": int((sd.n_t640_poc > 0).sum())},
        {"scenario": "site-days with mixed method classes within a POC-day", "site_days_available": len(sd),
         "high_site_days": np.nan, "high_share": np.nan,
         "site_days_affected": int((sd.n_mixed_method_poc > 0).sum())},
    ]
    summary = pd.concat([summary, pd.DataFrame(extra)], ignore_index=True)
    summary.to_csv(f"{a.out}_summary.csv", index=False)
    by_year = sd.assign(year=sd.date.str[:4]).groupby("year").agg(
        site_days=("site", "size"), multi_poc_site_days=("n_poc", lambda s: int((s > 1).sum())),
        primary_high=("truth", lambda s: int((s >= USG).sum())),
        max_poc_high=("truth_max_poc", lambda s: int((s >= USG).sum())),
        non_t640_available=("truth_non_t640", "count"),
        non_t640_high=("truth_non_t640", lambda s: int((s >= USG).sum()))).reset_index()
    by_year.to_csv(f"{a.out}_by_year.csv", index=False)
    classes = (sd.groupby("truth_class").size().rename("site_days").reset_index())
    classes.to_csv(f"{a.out}_instrument_classes.csv", index=False)
    print(f"EPA method table snapshot: {EPA_METHODS_SNAPSHOT} ({EPA_METHODS_URL})")
    print(f"{len(sd):,} site-days from {len(a.daily)} archive(s); primary median reproduced from POC-level medians")
    print(summary.to_string(index=False))
    if a.primary_periods:
        n_missing = int(primary.truth_primary_appendix_n_like.isna().sum())
        if a.partial_primary_coverage:
            print("Designated-primary sensitivity uses a PARTIAL-coverage period file (see primary_source). "
                  "The AirData current-flag approximation, if used, is a historical extrapolation with no inferred fallback. "
                  "This is not an official regulatory site record; uncovered site-days are left out and counted above.")
        else:
            print("Designated-primary sensitivity uses date-ranged AQS primary-monitor periods and explicit collocation metadata; it is Appendix N-inspired, not an official regulatory site record.")
        print(f"Primary/collocated-value coverage: {len(primary) - n_missing:,}/{len(primary):,} site-days; {n_missing:,} remain missing because neither the primary nor a documented collocated POC had a valid value.")
    else:
        print("Designated-primary sensitivity not run: supply an authoritative date-ranged AQS primary-monitor-period export with --primary-periods.")
    print("Do not substitute lowest POC: EPA states that POC 1 does not identify the primary monitor.")
    if a.primary_periods:
        print(f"Detailed site/date/value audit written to {a.out}_primary_monitor_site_days.csv; keep this file private and out of the public repository.")
    print("Aggregated summary outputs contain no site identifiers or individual concentrations.")


if __name__ == "__main__":
    main()
