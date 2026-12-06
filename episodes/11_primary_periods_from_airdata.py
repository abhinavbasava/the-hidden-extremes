"""Step 11 (v17): an APPROXIMATE primary-monitor period file from EPA AirData's monitor list.

EPA AirData's aqs_monitors.csv (https://aqs.epa.gov/aqsweb/airdata/aqs_monitors.zip) carries a
"NAAQS Primary Monitor" flag for each monitor. That flag is the monitor's CURRENT designation; the
file has no date-ranged AQS Primary Monitor Periods. This script writes the flag as one period per
flagged PM2.5 (88101) monitor, from January 1 of its first year of data to its last sample date, and
lists the site's other 88101 POCs as collocated fallbacks. Every row says so in primary_source.

Use: a labelled sensitivity input for 10_reference_sensitivity.py --primary-periods. It is not the
authoritative date-ranged record; if a site changed its primary monitor during 2018-2025, this file
assigns today's designation to the whole period. Sites with no flagged monitor are left out, so
their site-days drop out of the primary-monitor scenario (they are not filled from POC order).

Usage: python 11_primary_periods_from_airdata.py aqs_monitors.csv primary_monitor_periods_airdata.csv
"""
import sys

import pandas as pd

SOURCE = ("EPA AirData aqs_monitors.csv 'NAAQS Primary Monitor' = Y (current designation, applied to the "
          "monitor's whole period; approximation, not date-ranged AQS Primary Monitor Periods)")
COLLOCATION = "EPA AirData aqs_monitors.csv: other parameter-88101 POCs at the same AQS site"


def build(m):
    m = m[m["Parameter Code"].astype(str) == "88101"].copy()
    m["site"] = (m["State Code"].astype(str).str.zfill(2) + "-" + m["County Code"].astype(str).str.zfill(3)
                 + "-" + m["Site Number"].astype(str).str.zfill(4))
    m["POC"] = pd.to_numeric(m["POC"], errors="coerce").astype("Int64")
    flagged = m[m["NAAQS Primary Monitor"].astype(str).str.upper() == "Y"]
    # one designation per site: a site with two flagged monitors is ambiguous and is left out
    counts = flagged.groupby("site").size()
    flagged = flagged[flagged.site.isin(counts[counts == 1].index)]
    rows, no_start = [], 0
    for r in flagged.itertuples():
        if pd.isna(r.First_Year_of_Data):
            no_start += 1  # no first year of data: no period can be stated, so the site is left out
            continue
        others = sorted(int(p) for p in m.loc[(m.site == r.site) & (m.POC != r.POC), "POC"].dropna().unique())
        rows.append({"site": r.site, "parameter_code": 88101, "primary_poc": int(r.POC),
                     "collocated_pocs": ";".join(str(p) for p in others),
                     "begin_date": f"{int(r.First_Year_of_Data)}-01-01",
                     "end_date": "" if pd.isna(r.Last_Sample_Date) else str(r.Last_Sample_Date),
                     "primary_source": SOURCE, "collocation_source": COLLOCATION if others else ""})
    if no_start:
        print(f"{no_start} flagged monitor(s) without a first year of data left out")
    return pd.DataFrame(rows), int((counts > 1).sum())


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    m = pd.read_csv(sys.argv[1], dtype=str)
    m.columns = [c.strip() for c in m.columns]
    m = m.rename(columns={"First Year of Data": "First_Year_of_Data", "Last Sample Date": "Last_Sample_Date"})
    out, ambiguous = build(m)
    out.to_csv(sys.argv[2], index=False)
    print(f"{len(out)} sites with one flagged PM2.5 primary monitor -> {sys.argv[2]}; "
          f"{ambiguous} site(s) with more than one flag left out")


if __name__ == "__main__":
    main()
