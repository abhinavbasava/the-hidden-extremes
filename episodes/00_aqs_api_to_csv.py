"""Step 0 (v15, optional): turn EPA AQS API daily-data JSON into the pre-generated CSV layout that
01_site_days.py and 19_memorization_probe.py read.

Why: the pre-generated daily_88101_<year>.csv files for 2026 will not exist until 2027, but the AQS API
already serves submitted 2026 data. Data collected after the model's training cutoff (Haiku 5.5: June
2026) cannot be in its training set, so they serve two purposes: a post-cutoff control for the
memorization probe (19_memorization_probe.py --control) and an optional post-cutoff replication
(portfolio/STUDY2_POSTCUTOFF_PLAN.md). The API page says data can take "6 months or more" to appear
after collection, so July-October 2026 smoke should be largely in AQS by early 2027.

Checked on Dec 1, 2026 against the live API (test account) and the 2020 and 2025 pre-generated files:
  - the API returns one 24-hour row per pollutant standard (1997, 2006, 2012 and 2024, 24-hour and annual;
    same value). The pre-generated files keep only "PM25 24-hour 2012". This script keeps the same one.
  - event_type: the API says "No Events", "Events Included", "Events Excluded" or "Concurred Events
    Excluded"; the files say blank, "Included" or "Excluded" and carry no concurred rows. Mapped below;
    any other value stops the script.
  - field names come from the API's metaData/fieldsByService (31 fields for dailyData).

Get the JSON yourself (your own AQS key; one state and one year per request; never commit the key):
  https://aqs.epa.gov/data/api/dailyData/byState?email=YOU&key=KEY&param=88101&bdate=20260701&edate=20261031&state=53
Usage:
  python episodes/00_aqs_api_to_csv.py api_wa_2026.json api_or_2026.json ... daily_88101_2026_api.csv
"""
import json
import sys

import pandas as pd

FIELD_MAP = {  # AQS API field -> pre-generated CSV column
    "state_code": "State Code", "county_code": "County Code", "site_number": "Site Num",
    "parameter_code": "Parameter Code", "poc": "POC", "latitude": "Latitude", "longitude": "Longitude",
    "datum": "Datum", "parameter": "Parameter Name", "sample_duration": "Sample Duration",
    "pollutant_standard": "Pollutant Standard", "date_local": "Date Local", "units_of_measure": "Units of Measure",
    "event_type": "Event Type", "observation_count": "Observation Count",
    "observation_percent": "Observation Percent", "arithmetic_mean": "Arithmetic Mean",
    "first_max_value": "1st Max Value", "first_max_hour": "1st Max Hour", "aqi": "AQI",
    "method_code": "Method Code", "method": "Method Name", "local_site_name": "Local Site Name",
    "site_address": "Address", "state": "State Name", "county": "County Name", "city": "City Name",
    "cbsa": "CBSA Name", "date_of_last_change": "Date of Last Change"}
EVENT_MAP = {"No Events": "", "Events Included": "Included", "Events Excluded": "Excluded"}
DROP_EVENT = {"Concurred Events Excluded"}
KEEP_STANDARD = "PM25 24-hour 2012"
DAILY = {"24 HOUR", "24-HR BLK AVG"}


def convert(records):
    d = pd.DataFrame(records)
    missing = set(FIELD_MAP) - set(d.columns)
    if missing:
        sys.exit(f"REFUSED: API records lack fields {sorted(missing)}")
    unknown_ev = set(d.event_type.fillna("No Events")) - set(EVENT_MAP) - DROP_EVENT
    if unknown_ev:
        sys.exit(f"REFUSED: unknown event_type values {sorted(unknown_ev)}; check the AQS documentation")
    unknown_dur = set(d.sample_duration) - DAILY - {"1 HOUR"}
    if unknown_dur:
        sys.exit(f"REFUSED: unknown sample_duration values {sorted(unknown_dur)}")
    d = d[~d.event_type.isin(DROP_EVENT)]
    hourly = d.sample_duration == "1 HOUR"
    d = d[(hourly & d.pollutant_standard.isna()) | (d.sample_duration.isin(DAILY) & (d.pollutant_standard == KEEP_STANDARD))]
    d = d.assign(event_type=d.event_type.fillna("No Events").map(EVENT_MAP))
    keys = ["state_code", "county_code", "site_number", "poc", "date_local", "sample_duration", "event_type"]
    dup = d.duplicated(keys)
    if dup.any():
        sys.exit(f"REFUSED: {int(dup.sum())} duplicate instrument-day rows remain after filtering")
    out = d[list(FIELD_MAP)].rename(columns=FIELD_MAP)
    for c in ("State Code", "County Code", "Site Num"):
        width = {"State Code": 2, "County Code": 3, "Site Num": 4}[c]
        out[c] = out[c].astype(str).str.zfill(width)
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    recs = []
    for p in sys.argv[1:-1]:
        j = json.load(open(p))
        head = j.get("Header", [{}])
        head = head[0] if isinstance(head, list) and head else head
        if str(head.get("status", "")).lower() not in ("success", "no data matched your selection"):
            sys.exit(f"REFUSED: {p} is not a successful AQS response (status {head.get('status')!r})")
        recs += j.get("Data", [])
    out = convert(recs)
    out.to_csv(sys.argv[-1], index=False)
    print(f"{len(recs)} API rows -> {len(out)} rows in the pre-generated layout ({sys.argv[-1]})")


if __name__ == "__main__":
    main()
