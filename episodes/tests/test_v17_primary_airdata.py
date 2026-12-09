"""v17: approximate primary-monitor periods from AirData's monitor list (current flag only)."""
import importlib.util
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
spec = importlib.util.spec_from_file_location("pp", os.path.join(HERE, "..", "11_primary_periods_from_airdata.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from primary_monitor_lib import load_primary_periods  # noqa: E402


def monitors():
    base = {"State Code": "06", "County Code": "001", "Parameter Code": "88101",
            "First_Year_of_Data": "2015", "Last_Sample_Date": "2026-03-31"}
    rows = [dict(base, **{"Site Number": "0001", "POC": "1", "NAAQS Primary Monitor": "Y"}),
            dict(base, **{"Site Number": "0001", "POC": "3", "NAAQS Primary Monitor": None}),
            dict(base, **{"Site Number": "0002", "POC": "1", "NAAQS Primary Monitor": "Y"}),   # two flags:
            dict(base, **{"Site Number": "0002", "POC": "2", "NAAQS Primary Monitor": "Y"}),   # left out
            dict(base, **{"Site Number": "0003", "POC": "1", "NAAQS Primary Monitor": "Y", "First_Year_of_Data": None}),
            dict(base, **{"Site Number": "0004", "POC": "1", "NAAQS Primary Monitor": None}),  # no flag
            dict(base, **{"Site Number": "0005", "POC": "1", "NAAQS Primary Monitor": "Y", "Parameter Code": "88502"})]
    return pd.DataFrame(rows)


def test_only_unambiguous_flagged_pm25_monitors(tmp_path):
    out, ambiguous = mod.build(monitors())
    assert list(out.site) == ["06-001-0001"] and ambiguous == 1
    r = out.iloc[0]
    assert r.primary_poc == 1 and r.collocated_pocs == "3" and r.begin_date == "2015-01-01"
    assert "approximation" in r.primary_source
    p = tmp_path / "p.csv"
    out.to_csv(p, index=False)
    assert len(load_primary_periods(str(p))) == 1   # passes the v16.1 validator
