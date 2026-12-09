"""POC-level aggregation contract for episodes/01_site_days.py."""
import os
import subprocess
import sys

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT = os.path.join(ROOT, "episodes", "01_site_days.py")


def test_site_day_is_median_of_poc_day_medians_and_qc_names_the_unit(tmp_path):
    rows = []
    base = {"State Code": 6, "County Code": 51, "Site Num": 1, "Latitude": 37.0, "Longitude": -119.0,
            "Sample Duration": "24 HOUR", "Date Local": "2021-07-01", "Event Type": "None",
            "Observation Percent": 100, "State Name": "California", "Local Site Name": "Fixture"}
    for poc, value, method in [(1, 20.0, 118), (1, 30.0, 118), (2, 50.0, 170), (3, 200.0, 236)]:
        rows.append({**base, "POC": poc, "Arithmetic Mean": value, "Method Code": method})
    source = tmp_path / "daily_88101_2021.csv"
    output = tmp_path / "site_days.csv.gz"
    pd.DataFrame(rows).to_csv(source, index=False)
    subprocess.run([sys.executable, SCRIPT, str(source), str(output)], check=True, cwd=tmp_path)
    result = pd.read_csv(output)
    qc = pd.read_csv(tmp_path / "site_days_qc.csv").iloc[0]
    assert len(result) == 1
    assert result.loc[0, "pm25"] == 37.5  # median of POC medians 25 and 50
    assert result.loc[0, "n_pocs"] == 2
    assert result.loc[0, "n_instruments"] == 2  # backward-compatible alias only
    assert qc.rows_dropped_t640_original_236_238 == 1
    assert qc.poc_days_with_2plus_rows == 1
    assert qc.poc_days_with_multiple_method_codes == 0
    assert qc.site_days_with_2plus_pocs == 1


def test_site_day_builder_fails_closed_on_unmapped_method_code(tmp_path):
    rows = [{"State Code": 6, "County Code": 51, "Site Num": 1, "POC": 1, "Latitude": 37.0,
             "Longitude": -119.0, "Sample Duration": "24 HOUR", "Date Local": "2021-07-01",
             "Event Type": "None", "Observation Percent": 100, "Arithmetic Mean": 20.0,
             "State Name": "California", "Local Site Name": "Fixture", "Method Code": 9999}]
    source = tmp_path / "daily_88101_2021.csv"
    output = tmp_path / "site_days.csv.gz"
    pd.DataFrame(rows).to_csv(source, index=False)
    result = subprocess.run([sys.executable, SCRIPT, str(source), str(output)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert "unmapped AQS PM2.5 Method Code" in result.stdout + result.stderr
