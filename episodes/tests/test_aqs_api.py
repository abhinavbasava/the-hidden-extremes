"""v15: the AQS API converter reproduces the pre-generated layout. The fixture copies the shape of a real
API response (06-051-0001, Oct 23, 2020, checked against the live API on Dec 1, 2026): one 24-hour row per
pollutant standard, "Events Included" and "Concurred Events Excluded" rows. The pre-generated 2020 file
holds exactly one row per instrument-day: 295.2 (POC 26, method 738) and 297.1 (POC 6, method 238)."""
import importlib.util
import json
import os
import subprocess
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "00_aqs_api_to_csv.py")
spec = importlib.util.spec_from_file_location("aqs_api", SCRIPT)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)

STANDARDS = ["PM25 24-hour 2006", "PM25 Annual 2006", "PM25 24-hour 2012", "PM25 Annual 2012",
             "PM25 24-hour 1997", "PM25 Annual 1997", "PM25 24-hour 2024", "PM25 Annual 2024"]


def rec(poc, method, duration, standard, event, mean):
    base = {f: "x" for f in api.FIELD_MAP}
    base.update({"state_code": "06", "county_code": "051", "site_number": "0001", "parameter_code": "88101",
                 "poc": poc, "sample_duration": duration, "pollutant_standard": standard, "date_local": "2020-10-23",
                 "event_type": event, "observation_percent": 100.0, "arithmetic_mean": mean, "method_code": method,
                 "state": "California"})
    return base


def fixture():
    r = []
    for poc, method, mean, hourly in ((6, "238", 297.1, 297.1625), (26, "738", 295.2, 295.2625)):
        for ev in ("Events Included", "Concurred Events Excluded"):
            r.append(rec(poc, method, "1 HOUR", None, ev, hourly))
            for st in STANDARDS:
                r.append(rec(poc, method, "24-HR BLK AVG", st, ev, mean))
    return r


def test_one_row_per_instrument_day_like_the_file():
    out = api.convert(fixture())
    daily = out[out["Sample Duration"] == "24-HR BLK AVG"]
    assert len(out) == 4 and len(daily) == 2
    assert set(daily["Pollutant Standard"]) == {"PM25 24-hour 2012"} and set(out["Event Type"]) == {"Included"}
    assert sorted(daily["Arithmetic Mean"]) == [295.2, 297.1]
    assert list(out.columns) == list(api.FIELD_MAP.values())


def test_unknown_event_type_refused(tmp_path):
    bad = fixture()
    bad[0]["event_type"] = "Something New"
    p = tmp_path / "bad.json"
    json.dump({"Header": [{"status": "Success"}], "Data": bad}, open(p, "w"))
    r = subprocess.run([sys.executable, SCRIPT, str(p), str(tmp_path / "o.csv")], capture_output=True, text=True)
    assert r.returncode and "unknown event_type" in r.stderr


def test_end_to_end_with_site_day_rules(tmp_path):
    p = tmp_path / "ok.json"
    json.dump({"Header": [{"status": "Success"}], "Data": fixture()}, open(p, "w"))
    subprocess.run([sys.executable, SCRIPT, str(p), str(tmp_path / "daily_88101_2026.csv")], check=True,
                   capture_output=True)
    d = pd.read_csv(tmp_path / "daily_88101_2026.csv", dtype=str)
    # the 01_site_days.py rules: daily rows, not "Excluded", T640 originals 236/238 dropped
    keep = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"]) & (d["Event Type"].fillna("") != "Excluded")
             & ~d["Method Code"].isin(["236", "238"])]
    assert keep["Arithmetic Mean"].astype(float).tolist() == [295.2]
