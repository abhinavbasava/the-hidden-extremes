"""v16.1 reference-measurement and method-code integrity checks."""
import os
import sys
import subprocess

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
EPISODES = os.path.abspath(os.path.join(HERE, "..", "..", "episodes"))
sys.path.insert(0, EPISODES)
from aqs_method_lib import EPA_METHODS_SNAPSHOT, classify_method_code, load_method_classes  # noqa: E402
from reference_lib import non_t640_neighbors, site_day_table, threshold_status, truth_class  # noqa: E402


def _pocs():
    return pd.DataFrame([
        {"site": "01-001-0001", "date": "2021-07-01", "POC": 1, "v": 38.0, "state": "California",
         "site_name": "Target", "lat": 42.0, "lon": -120.0, "classes": "filter", "method_codes": "118",
         "has_t640": False, "mixed_method_classes": False, "n_rows": 2},
        {"site": "01-001-0001", "date": "2021-07-01", "POC": 2, "v": 80.0, "state": "California",
         "site_name": "Target", "lat": 42.0, "lon": -120.0, "classes": "t640", "method_codes": "638",
         "has_t640": True, "mixed_method_classes": False, "n_rows": 1},
        {"site": "01-001-0001", "date": "2021-07-01", "POC": 3, "v": 30.0, "state": "California",
         "site_name": "Target", "lat": 42.0, "lon": -120.0, "classes": "bam", "method_codes": "170",
         "has_t640": False, "mixed_method_classes": False, "n_rows": 1},
        {"site": "01-001-0002", "date": "2021-07-01", "POC": 1, "v": 20.0, "state": "California",
         "site_name": "Neighbor A", "lat": 42.1, "lon": -120.0, "classes": "filter", "method_codes": "118",
         "has_t640": False, "mixed_method_classes": False, "n_rows": 1},
        {"site": "01-001-0003", "date": "2021-07-01", "POC": 1, "v": 10.0, "state": "California",
         "site_name": "Neighbor B", "lat": 42.2, "lon": -120.0, "classes": "filter", "method_codes": "118",
         "has_t640": False, "mixed_method_classes": False, "n_rows": 1},
    ])


def test_epa_method_code_map_is_fail_closed_and_distinguishes_optical_methods():
    assert EPA_METHODS_SNAPSHOT == "2026-12-01"
    d = pd.read_csv(os.path.join(EPISODES, "aqs_88101_method_classes.csv"))
    assert set(d.snapshot_date.astype(str)) == {"2026-12-01"}
    m = load_method_classes()
    assert set(m) == {116, 117, 118, 119, 120, 123, 128, 129, 135, 136, 142, 143, 144, 145,
                      153, 154, 155, 170, 177, 179, 181, 182, 183, 184, 195, 203, 204, 209,
                      219, 221, 235, 236, 238, 245, 273, 521, 545, 581, 636, 638, 736, 738}
    assert m[236] == m[238] == m[636] == m[638] == m[736] == m[738] == "t640"
    assert m[273] == "optical_other"  # Met One OPX 1025 is not T640
    assert m[195] == "optical_other"
    assert m[182] == "fdms"
    with pytest.raises(ValueError, match="unmapped AQS PM2.5 Method Code"):
        classify_method_code(9999, m)


def test_primary_poc_median_and_reference_sensitivities_are_distinct():
    sd = site_day_table(_pocs())
    target = sd[sd.site == "01-001-0001"].iloc[0]
    assert target.truth == 38.0  # median of POC medians: median(38, 80, 30)
    assert target.truth_max_poc == 80.0
    assert target.truth_non_t640 == 34.0  # median(38, 30), T640 POC excluded
    assert target.n_poc == 3 and target.n_t640_poc == 1 and target.n_non_t640_poc == 2
    assert target.truth_class == "T640 plus another method class"
    assert truth_class("t640") == "T640-only method class"
    assert truth_class("filter+bam") == "no T640 method class (filter, BAM, FDMS or optical other)"


def test_non_t640_neighbor_reselection_uses_non_t640_site_day_values():
    sd = site_day_table(_pocs())
    day = sd[sd.date == "2021-07-01"]
    # Target 0001 is excluded from its own neighbor list; both non-T640 neighbors remain.
    neighbors, idw = non_t640_neighbors(day, "01-001-0001", 42.0, -120.0, 5, 30, 2)
    assert [n["site"] for n in neighbors] == ["01-001-0002", "01-001-0003"]
    assert [n["pm25"] for n in neighbors] == [20.0, 10.0]
    assert np.isfinite(idw) and 10 <= idw <= 20


def test_method_code_parser_rejects_fractional_and_boolean_codes():
    from aqs_method_lib import classify_method_code
    with pytest.raises(ValueError, match="non-integer"):
        classify_method_code(118.5)
    with pytest.raises(ValueError, match="invalid or missing"):
        classify_method_code(True)
    assert classify_method_code("118.0") == "filter"
    assert classify_method_code(184) == "bam"
    assert classify_method_code(195) == "optical_other"
    assert classify_method_code(203) == "bam"
    assert classify_method_code(273) == "optical_other"


def test_ceiling_status_is_not_the_same_as_hidden_extreme():
    low_target = threshold_status(20.0, [10.0, 15.0, 30.0])
    assert low_target == {"high": False, "ceiling": True, "hidden_extreme": False}
    high_target = threshold_status(40.0, [10.0, 15.0, 30.0])
    assert high_target == {"high": True, "ceiling": True, "hidden_extreme": True}
    high_neighbor = threshold_status(40.0, [10.0, 36.0, 30.0])
    assert high_neighbor == {"high": True, "ceiling": False, "hidden_extreme": False}



def test_contextual_regression_receives_same_wind_direction_as_arm_b():
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
    from comparator_lib import FEATURES, FEATURE_SCHEMA_VERSION, raw_features

    assert FEATURE_SCHEMA_VERSION == "wind_direction_parity_v1"
    neighbors = [{"km": 25.0, "pm25": 20.0}, {"km": 35.0, "pm25": 18.0},
                 {"km": 45.0, "pm25": 16.0}]
    common = {"temp_mean_f": 70.0, "dewpoint_f": 45.0, "wind_mean_kt": 5.0,
              "precip_in": 0.0}
    nw = raw_features(neighbors, 18.0, 2, {**common, "wind_dir_vector_mean": "NW"},
                      "2021-07-01", "West")
    north = raw_features(neighbors, 18.0, 2, {**common, "wind_dir_vector_mean": "N"},
                         "2021-07-01", "West")
    calm = raw_features(neighbors, 18.0, 2, {**common, "wind_dir_vector_mean": "calm or variable"},
                        "2021-07-01", "West")
    assert {"wind_dir_sin", "wind_dir_cos", "wind_dir_missing"}.issubset(FEATURES)
    assert nw["wind_dir_missing"] == 0 and nw["wind_dir_sin"] < 0 and nw["wind_dir_cos"] > 0
    assert north["wind_dir_missing"] == 0 and abs(north["wind_dir_sin"]) < 1e-12 and north["wind_dir_cos"] == 1.0
    assert calm["wind_dir_missing"] == 1 and calm["wind_dir_sin"] == calm["wind_dir_cos"] == 0.0


def test_contextual_regression_marks_missing_weather_direction():
    sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
    from comparator_lib import raw_features

    neighbors = [{"km": 25.0, "pm25": 20.0}, {"km": 35.0, "pm25": 18.0},
                 {"km": 45.0, "pm25": 16.0}]
    f = raw_features(neighbors, 18.0, 2, None, "2021-07-01", "West")
    assert f["wind_dir_missing"] == 1
    assert f["wind_dir_sin"] == f["wind_dir_cos"] == 0.0



def test_comparator_sensitivity_refuses_pre_parity_training_table(tmp_path):
    training = tmp_path / "old_comparator_training.csv"
    pd.DataFrame({"year": ["2018"], "smoke_usg": [True]}).to_csv(training, index=False)
    script = os.path.join(HERE, "..", "14_comparator_sensitivity.py")
    proc = subprocess.run([sys.executable, script, str(training), str(tmp_path / "unused_targets.csv")],
                          capture_output=True, text=True)
    assert proc.returncode != 0
    assert "predates the current comparator feature schema" in proc.stderr
