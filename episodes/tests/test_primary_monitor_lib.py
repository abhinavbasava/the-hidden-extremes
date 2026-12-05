import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from primary_monitor_lib import load_primary_periods, appendix_n_like_values


def test_designated_primary_not_lowest_poc_and_collocated_fallback(tmp_path):
    periods = pd.DataFrame([
        {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "1;3",
         "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary-period record",
         "collocation_source": "AQS QA-collocation record"},
        {"site": "06-051-0002", "parameter_code": 88101, "primary_poc": 7, "collocated_pocs": "",
         "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary-period record",
         "collocation_source": "AQS site record reviewed; no collocated POCs"},
    ])
    path = tmp_path / "primary_periods.csv"
    periods.to_csv(path, index=False)
    loaded = load_primary_periods(path)
    pocs = pd.DataFrame([
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 1, "v": 20.0},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 2, "v": 50.0},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 3, "v": 80.0},
        {"site": "06-051-0001", "date": "2021-07-02", "POC": 1, "v": 20.0},
        {"site": "06-051-0001", "date": "2021-07-02", "POC": 3, "v": 80.0},
        {"site": "06-051-0001", "date": "2021-07-03", "POC": 1, "v": 22.0},
        {"site": "06-051-0002", "date": "2021-07-01", "POC": 7, "v": 44.0},
    ])
    out = appendix_n_like_values(pocs, loaded).set_index(["site", "date"])
    assert out.loc[("06-051-0001", "2021-07-01"), "truth_primary_appendix_n_like"] == 50.0
    assert out.loc[("06-051-0001", "2021-07-01"), "designated_primary_poc"] == 2
    assert out.loc[("06-051-0001", "2021-07-02"), "truth_primary_appendix_n_like"] == 50.0
    assert out.loc[("06-051-0001", "2021-07-02"), "daily_value_rule"].startswith("mean of available")
    assert out.loc[("06-051-0001", "2021-07-03"), "truth_primary_appendix_n_like"] == 22.0
    assert out.loc[("06-051-0001", "2021-07-03"), "daily_value_rule"].startswith("mean of available")
    assert out.loc[("06-051-0002", "2021-07-01"), "primary_selection_source"] == "AQS primary-period record"


def test_missing_primary_period_refused_even_when_only_one_poc_is_observed(tmp_path):
    empty = tmp_path / "empty.csv"
    pd.DataFrame(columns=["site", "parameter_code", "primary_poc", "collocated_pocs", "begin_date", "end_date",
                          "primary_source", "collocation_source"]).to_csv(empty, index=False)
    pocs = pd.DataFrame([
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 1, "v": 20.0},
    ])
    with pytest.raises(ValueError, match="refusing to infer"):
        appendix_n_like_values(pocs, load_primary_periods(empty))


def test_overlapping_primary_periods_refused(tmp_path):
    periods = pd.DataFrame([
        {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 1, "collocated_pocs": "",
         "begin_date": "2021-01-01", "end_date": "2021-06-30", "primary_source": "AQS", "collocation_source": "AQS"},
        {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "",
         "begin_date": "2021-06-30", "end_date": "2021-12-31", "primary_source": "AQS", "collocation_source": "AQS"},
    ])
    path = tmp_path / "overlap.csv"
    periods.to_csv(path, index=False)
    with pytest.raises(ValueError, match="overlapping"):
        load_primary_periods(path)


def test_appendix_n_suitability_gate_requires_frm_fem_or_arm():
    from primary_monitor_lib import require_naaqs_suitable_poc_days
    periods = pd.DataFrame([{
        "site": "06-051-0001", "parameter_code": 88101, "primary_poc": 1,
        "collocated_pocs_parsed": [2], "begin_date": pd.Timestamp("2021-01-01"),
        "end_date": pd.Timestamp("2021-12-31"),
    }])
    suitable = pd.DataFrame([
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 1, "v": 20.0, "method_types": "FRM"},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 2, "v": 22.0, "method_types": "FEM"},
        # POC 3 is a separate, non-collocated research stream and is not part of this rule.
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 3, "v": 90.0, "method_types": "OTHER"},
    ])
    require_naaqs_suitable_poc_days(suitable, periods)
    unsuitable = suitable.copy()
    unsuitable.loc[unsuitable.POC == 2, "method_types"] = "optical_other"
    with pytest.raises(ValueError, match="requires suitable FRM/FEM/ARM"):
        require_naaqs_suitable_poc_days(unsuitable, periods)


def test_unlisted_same_site_poc_is_not_used_as_collocated_fallback(tmp_path):
    periods = pd.DataFrame([{
        "site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "3",
        "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary period",
        "collocation_source": "AQS collocation record",
    }])
    path = tmp_path / "periods.csv"
    periods.to_csv(path, index=False)
    loaded = load_primary_periods(path)
    pocs = pd.DataFrame([
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 1, "v": 99.0},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 4, "v": 88.0},
    ])
    out = appendix_n_like_values(pocs, loaded).iloc[0]
    assert pd.isna(out.truth_primary_appendix_n_like)
    assert out.daily_value_rule.startswith("missing:")
    assert out.n_collocated_fallback_pocs == 0


def test_multiple_explicit_collocated_values_are_averaged_and_noncollocated_ignored(tmp_path):
    periods = pd.DataFrame([{
        "site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2, "collocated_pocs": "1;3",
        "begin_date": "2021-01-01", "end_date": "2021-12-31", "primary_source": "AQS primary period",
        "collocation_source": "AQS collocation record",
    }])
    path = tmp_path / "periods.csv"
    periods.to_csv(path, index=False)
    loaded = load_primary_periods(path)
    pocs = pd.DataFrame([
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 1, "v": 20.0},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 3, "v": 40.0},
        {"site": "06-051-0001", "date": "2021-07-01", "POC": 4, "v": 100.0},
    ])
    out = appendix_n_like_values(pocs, loaded).iloc[0]
    assert out.truth_primary_appendix_n_like == 30.0
    assert out.n_collocated_fallback_pocs == 2
    assert out.fallback_poc_ids == "1;3"


def test_collocated_list_requires_source_and_rejects_primary_duplicate(tmp_path):
    base = {"site": "06-051-0001", "parameter_code": 88101, "primary_poc": 2,
            "collocated_pocs": "1", "begin_date": "2021-01-01", "end_date": "2021-12-31",
            "primary_source": "AQS primary period", "collocation_source": ""}
    path = tmp_path / "periods.csv"
    pd.DataFrame([base]).to_csv(path, index=False)
    with pytest.raises(ValueError, match="collocation_source"):
        load_primary_periods(path)
    base["collocated_pocs"] = "2"
    base["collocation_source"] = "AQS collocation"
    pd.DataFrame([base]).to_csv(path, index=False)
    with pytest.raises(ValueError, match="cannot also appear"):
        load_primary_periods(path)
