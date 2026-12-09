import os
import subprocess
import sys

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT = os.path.join(ROOT, "episodes", "10_reference_sensitivity.py")


def test_reference_sensitivity_primary_periods_cli(tmp_path):
    daily = pd.DataFrame([
        # Site 1: POC 2 is designated primary; POC 1 is the lower POC.
        {"State Code": 6, "County Code": 51, "Site Num": 1, "POC": 1, "Latitude": 34.0,
         "Longitude": -118.0, "Sample Duration": "24 HOUR", "Date Local": "2021-07-01",
         "Event Type": "No Events", "Observation Percent": 100, "Arithmetic Mean": 20.0,
         "State Name": "California", "Local Site Name": "Fixture A", "Method Code": 116,
         "Method Name": "Filter"},
        {"State Code": 6, "County Code": 51, "Site Num": 1, "POC": 2, "Latitude": 34.0,
         "Longitude": -118.0, "Sample Duration": "24 HOUR", "Date Local": "2021-07-01",
         "Event Type": "No Events", "Observation Percent": 100, "Arithmetic Mean": 50.0,
         "State Name": "California", "Local Site Name": "Fixture A", "Method Code": 170,
         "Method Name": "BAM"},
        # On day 2 the designated primary POC 2 is missing; POC 1 is the collocated fallback.
        {"State Code": 6, "County Code": 51, "Site Num": 1, "POC": 1, "Latitude": 34.0,
         "Longitude": -118.0, "Sample Duration": "24 HOUR", "Date Local": "2021-07-02",
         "Event Type": "No Events", "Observation Percent": 100, "Arithmetic Mean": 30.0,
         "State Name": "California", "Local Site Name": "Fixture A", "Method Code": 116,
         "Method Name": "Filter"},
        {"State Code": 6, "County Code": 51, "Site Num": 2, "POC": 1, "Latitude": 34.1,
         "Longitude": -118.1, "Sample Duration": "24 HOUR", "Date Local": "2021-07-01",
         "Event Type": "No Events", "Observation Percent": 100, "Arithmetic Mean": 40.0,
         "State Name": "California", "Local Site Name": "Fixture B", "Method Code": 116,
         "Method Name": "Filter"},
    ])
    daily_path = tmp_path / "daily_88101_2021.csv"
    daily.to_csv(daily_path, index=False)
    periods = pd.DataFrame([
        {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "1",
         "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary period",
         "collocation_source": "AQS QA-collocation record"},
        {"site": "06-051-0002", "parameter_code": 88101, "primary_poc": 1, "collocated_pocs": "",
         "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary period",
         "collocation_source": "AQS site record reviewed; none"},
    ])
    periods_path = tmp_path / "primary_monitor_periods.csv"
    periods.to_csv(periods_path, index=False)
    out = tmp_path / "sensitivity"
    result = subprocess.run([
        sys.executable, SCRIPT, str(daily_path), "--out", str(out),
        "--primary-periods", str(periods_path)
    ], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    summary = pd.read_csv(f"{out}_summary.csv")
    assert "sensitivity: designated primary POC with collocated fallback (Appendix N-inspired)" in set(summary.scenario)
    fallback = summary[summary.scenario == "designated primary POC missing; collocated fallback used"]
    assert len(fallback) == 1 and fallback.site_days_affected.iloc[0] == 1
    detail = pd.read_csv(f"{out}_primary_monitor_site_days.csv")
    day1 = detail[(detail.site == "06-051-0001") & (detail.date == "2021-07-01")].iloc[0]
    day2 = detail[(detail.site == "06-051-0001") & (detail.date == "2021-07-02")].iloc[0]
    assert day1.designated_primary_poc == 2 and day1.truth_primary_appendix_n_like == 50.0
    assert day2.truth_primary_appendix_n_like == 30.0 and day2.n_collocated_fallback_pocs == 1
    assert "keep this file private" in result.stdout
    assert "Primary/collocated-value coverage" in result.stdout


def test_reference_sensitivity_cli_uses_custom_method_map_for_suitability(tmp_path):
    daily = pd.DataFrame([
        {"State Code": 6, "County Code": 51, "Site Num": 1, "POC": 1, "Latitude": 34.0,
         "Longitude": -118.0, "Sample Duration": "24 HOUR", "Date Local": "2021-07-01",
         "Event Type": "No Events", "Observation Percent": 100, "Arithmetic Mean": 20.0,
         "State Name": "California", "Local Site Name": "Fixture A", "Method Code": 116,
         "Method Name": "Filter"},
    ])
    daily_path = tmp_path / "daily.csv"
    daily.to_csv(daily_path, index=False)
    periods = pd.DataFrame([
        {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 1, "collocated_pocs": "",
         "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary period",
         "collocation_source": "AQS site record reviewed; none"},
    ])
    periods_path = tmp_path / "periods.csv"
    periods.to_csv(periods_path, index=False)
    method_map = pd.read_csv(os.path.join(ROOT, "episodes", "aqs_88101_method_classes.csv"))
    method_map.loc[method_map.method_code == 116, "epa_method_type"] = "OTHER"
    method_map_path = tmp_path / "custom_method_map.csv"
    method_map.to_csv(method_map_path, index=False)
    result = subprocess.run([
        sys.executable, SCRIPT, str(daily_path), "--out", str(tmp_path / "custom"),
        "--primary-periods", str(periods_path), "--method-map", str(method_map_path)
    ], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode != 0
    assert "requires suitable FRM/FEM/ARM primary/collocated POC-days" in result.stderr
