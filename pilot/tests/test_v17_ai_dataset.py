"""v17: the one-row-per-target AI dataset (22_ai_dataset_summary.py). Synthetic rows; no API calls."""
import importlib.util
import os
import subprocess
import sys

import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "22_ai_dataset_summary.py")
spec = importlib.util.spec_from_file_location("ai_summary", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def gen_rows(targets=2, mock=False):
    rows = []
    for t in range(targets):
        for c in mod.CONDITIONS:
            for r in (1, 2, 3):
                rows.append({"target_id": f"T{t}", "site": "06-001-0001", "site_name": "x", "state": "CA",
                             "region": "West", "lat": 37.0, "lon": -122.0, "date": "2021-09-01",
                             "generation_condition": c, "repeat": r, "ai_pm25_ug_m3": 10.0 * r + t,
                             "parse_ok": r != 3 or c != "arm_b", "returned_model": "claude-haiku-5-5",
                             "requested_model": "claude-haiku-5-5", "prompt_sha256": f"h_{c}", "is_mock": mock})
    return pd.DataFrame(rows)


def test_one_row_per_target_and_parsed_medians():
    out = mod.summarize(gen_rows()).set_index("target_id")
    assert list(out.index) == ["T0", "T1"]
    assert out.loc["T0", "arm_a_median_ug_m3"] == 20.0      # repeats 10, 20, 30
    assert out.loc["T0", "arm_b_median_ug_m3"] == 15.0      # repeat 3 unparsed: median of 10, 20
    assert out.loc["T0", "arm_b_n_parsed"] == 2 and out.loc["T0", "arm_b_n_requested"] == 3
    assert "truth_pm25" not in out.columns and "baseline_idw" not in out.columns


def test_duplicate_and_unknown_condition_refused():
    g = gen_rows()
    with pytest.raises(ValueError):
        mod.summarize(pd.concat([g, g.iloc[[0]]]))
    g2 = g.copy()
    g2.loc[0, "generation_condition"] = "arm_z"
    with pytest.raises(ValueError):
        mod.summarize(g2)


def test_cli_refuses_mock_and_warns_below_500(tmp_path):
    p = tmp_path / "g.csv"
    gen_rows(mock=True).to_csv(p, index=False)
    r = subprocess.run([sys.executable, SCRIPT, str(p), str(tmp_path / "o.csv")], capture_output=True, text=True)
    assert r.returncode != 0 and "mock" in (r.stdout + r.stderr)
    r = subprocess.run([sys.executable, SCRIPT, str(p), str(tmp_path / "o.csv"), "--allow-mock"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "fewer than 500" in r.stdout
