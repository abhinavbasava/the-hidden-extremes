"""v12 unit tests: the approval-record gate, the assumption-free reference interval and the
finite-frame design interval. Run: python -m pytest -q pilot/tests"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bootstrap_lib import finite_frame_interval, hoeffding_interval  # noqa: E402
from protocol_lib import check_approval, parse_approval  # noqa: E402

TABLE = """# x

**Status:** {status}

| Item | Frozen value (fill in) | Abhinav (date, initials) | Pratyush (date, initials) |
|---|---|---|---|
| Prompts (file SHA-256) | {prompts} | {a} | {b} |
| Generation: provider, model | anthropic model-20261128 | 2026-11-28 AB | 2026-11-28 PS |
"""


def write(tmp_path, **kw):
    p = tmp_path / "PROTOCOL_APPROVAL.md"
    v = {"status": "approved", "prompts": "f" * 64, "a": "2026-11-28 AB", "b": "2026-11-28 PS"}
    v.update(kw)
    p.write_text(TABLE.format(**v))
    return str(p)


def test_approval_passes_when_signed_and_matching(tmp_path):
    p = write(tmp_path)
    assert parse_approval(p)[0] == "approved"
    assert check_approval(p, {"Prompts": "f" * 64, "Generation": "model-20261128"}) == []


def test_approval_refuses_status_missing_date_and_wrong_hash(tmp_path):
    assert any("status" in x for x in check_approval(write(tmp_path, status="not approved"), {}))
    assert any("Pratyush" in x for x in check_approval(write(tmp_path, b="PS"), {}))
    assert any("must contain" in x for x in check_approval(write(tmp_path), {"Prompts": "0" * 64}))
    assert any("no row starting" in x for x in check_approval(write(tmp_path), {"Design configuration": "x"}))


def test_hoeffding_half_width():
    lo, hi = hoeffding_interval(np.zeros(22), 0.95)
    assert math.isclose(hi, 2 * math.sqrt(math.log(40) / 44), rel_tol=1e-12)
    assert math.isclose(hi, 0.5791, abs_tol=1e-4) and math.isclose(lo, -hi)
    assert hoeffding_interval(np.full(3, 0.9), 0.95)[1] == 1.0  # clipped to the possible range


def _frame():
    # family A: a census cell (N = n = 2) and a sampled cell (N = 6, n = 3); family B: census only
    rows = [("A", "high_ceiling", 2, 2, 1.0), ("A", "high_ceiling", 2, 2, 0.0),
            ("A", "high_open", 6, 3, 1.0), ("A", "high_open", 6, 3, 0.0), ("A", "high_open", 6, 3, 0.0),
            ("B", "high_ceiling", 3, 3, -1.0), ("B", "high_ceiling", 3, 3, 0.0), ("B", "high_ceiling", 3, 3, 0.0)]
    d = pd.DataFrame(rows, columns=["cluster", "stratum", "N_cell", "n_cell", "y"])
    d["design_weight"] = d.N_cell / d.n_cell
    return d


def test_finite_frame_matches_stratified_formula():
    d = _frame()
    lo, hi, single = finite_frame_interval(d, pd.Series(True, index=d.index), d.y.values, "cluster", "stratum")
    # family A: R = (2 * 0.5 + 6 * 1/3) / 8 = 0.375; Var = (6/8)^2 (1 - 3/6) s^2 / 3, s^2 = 1/3
    # family B: census, R = -1/3, Var = 0
    mean = (0.375 - 1 / 3) / 2
    se = math.sqrt((6 / 8) ** 2 * 0.5 * (1 / 3) / 3) / 2
    assert single == 0
    assert math.isclose((lo + hi) / 2, mean, abs_tol=1e-12)
    assert math.isclose((hi - lo) / 2, 1.959963984540054 * se, rel_tol=1e-9)


def test_finite_frame_census_has_zero_width():
    d = _frame()
    d["n_cell"] = d.N_cell
    d["design_weight"] = 1.0
    lo, hi, _ = finite_frame_interval(d, pd.Series(True, index=d.index), d.y.values, "cluster", "stratum")
    assert math.isclose(lo, hi, abs_tol=1e-12)
