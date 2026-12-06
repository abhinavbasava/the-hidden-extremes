"""v17: the vectorized primary-monitor functions return exactly what the loop versions return."""
import os
import random
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from primary_monitor_lib import (appendix_n_like_values, appendix_n_like_values_fast,  # noqa: E402
                                 load_primary_periods, require_naaqs_suitable_poc_days_fast)


def fixture(tmp_path, seed=7):
    rng = random.Random(seed)
    periods = [
        {"site": "06-001-0001", "parameter_code": 88101, "primary_poc": 3, "collocated_pocs": "1;2",
         "begin_date": "2021-01-01", "end_date": "2021-06-30", "primary_source": "s", "collocation_source": "c"},
        {"site": "06-001-0001", "parameter_code": 88101, "primary_poc": 1, "collocated_pocs": "",
         "begin_date": "2021-07-01", "end_date": "", "primary_source": "s", "collocation_source": ""},
        {"site": "06-001-0002", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "4",
         "begin_date": "2020-01-01", "end_date": "", "primary_source": "s", "collocation_source": "c"}]
    p = tmp_path / "periods.csv"
    pd.DataFrame(periods).to_csv(p, index=False)
    rows = []
    for site in ("06-001-0001", "06-001-0002"):
        for day in pd.date_range("2021-06-25", "2021-07-05"):
            for poc in (1, 2, 3, 4, 5):
                if rng.random() < 0.6:
                    rows.append({"site": site, "date": day.strftime("%Y-%m-%d"), "POC": poc,
                                 "v": round(rng.uniform(2, 90), 1), "method_types": "FEM"})
    return pd.DataFrame(rows), load_primary_periods(str(p))


@pytest.mark.parametrize("seed", [1, 7, 42])
def test_fast_equals_loop(tmp_path, seed):
    pocs, periods = fixture(tmp_path, seed)
    slow = appendix_n_like_values(pocs, periods).sort_values(["site", "date"]).reset_index(drop=True)
    fast = appendix_n_like_values_fast(pocs, periods).sort_values(["site", "date"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(slow, fast, check_dtype=False)


def test_strict_refuses_uncovered_partial_drops(tmp_path):
    pocs, periods = fixture(tmp_path)
    extra = pd.DataFrame([{"site": "06-001-0009", "date": "2021-07-01", "POC": 1, "v": 5.0, "method_types": "FEM"}])
    both = pd.concat([pocs, extra], ignore_index=True)
    with pytest.raises(ValueError):
        appendix_n_like_values_fast(both, periods)
    out = appendix_n_like_values_fast(both, periods, allow_partial=True)
    assert "06-001-0009" not in set(out.site)


def test_fast_suitability_gate(tmp_path):
    pocs, periods = fixture(tmp_path)
    require_naaqs_suitable_poc_days_fast(pocs, periods)
    bad = pocs.copy()
    bad.loc[(bad.site == "06-001-0002") & (bad.POC == 2), "method_types"] = "SPM"
    with pytest.raises(ValueError):
        require_naaqs_suitable_poc_days_fast(bad, periods)
    nonc = pocs.copy()
    nonc.loc[nonc.POC == 5, "method_types"] = "SPM"   # POC 5 is neither primary nor listed: not gated
    require_naaqs_suitable_poc_days_fast(nonc, periods)
