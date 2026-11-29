"""v12-v13 unit tests: the approval-record gate, the distribution-free family Hoeffding interval
(it still assumes independent families), the finite-frame Taylor interval and the v13 conservative
frame bound. Run: python -m pytest -q pilot/tests"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from bootstrap_lib import finite_frame_interval, frame_hoeffding_halfwidth, hoeffding_interval  # noqa: E402
from protocol_lib import check_approval, parse_approval  # noqa: E402

from protocol_lib import REQUIRED_ROWS  # noqa: E402


def write(tmp_path, status="approved", prompts="f" * 64, a="2026-11-28 AB", b="2026-11-28 PS", drop=None, extra=None):
    rows = []
    for item in REQUIRED_ROWS:
        if item == drop:
            continue
        frozen = {"Prompts": prompts, "Generation": "anthropic claude-haiku-5-5"}.get(item, "as in the plan")
        rows.append(f"| {item} (detail) | {frozen} | {a} | {b} |")
    rows += extra or []
    p = tmp_path / "PROTOCOL_APPROVAL.md"
    p.write_text(f"# x\n\n**Status:** {status}\n\n| Item | Frozen value | Abhinav | Pratyush |\n|---|---|---|---|\n"
                 + "\n".join(rows) + "\n")
    return str(p)


def test_approval_passes_when_complete_signed_and_matching(tmp_path):
    p = write(tmp_path)
    assert parse_approval(p)[0] == "approved"
    assert check_approval(p, {"Prompts": "f" * 64, "Generation": "claude-haiku-5-5"}) == []


def test_approval_refuses_status_date_initials_roster_and_hash(tmp_path):
    assert any("status" in x for x in check_approval(write(tmp_path, status="not approved"), {}))
    assert any("not a real calendar date" in x for x in check_approval(write(tmp_path, b="2026-02-31 PS"), {}))
    assert any("INITIALS" in x for x in check_approval(write(tmp_path, b="2026-11-28"), {}))
    assert any("in the future" in x for x in check_approval(write(tmp_path, a="2099-01-01 AB"), {}))
    assert any("same initials" in x for x in check_approval(write(tmp_path, b="2026-11-28 AB"), {}))
    assert any("'Budget' (needs exactly 1)" in x for x in check_approval(write(tmp_path, drop="Budget"), {}))
    dup = write(tmp_path, extra=["| Budget again | x | 2026-11-28 AB | 2026-11-28 PS |"])
    assert any("2 rows starting 'Budget'" in x for x in check_approval(dup, {}))
    assert any("must contain" in x for x in check_approval(write(tmp_path), {"Prompts": "0" * 64}))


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
    lo, hi, single, degen = finite_frame_interval(d, pd.Series(True, index=d.index), d.y.values, "cluster", "stratum")
    # family A: R = (2 * 0.5 + 6 * 1/3) / 8 = 0.375; Var = (6/8)^2 (1 - 3/6) s^2 / 3, s^2 = 1/3
    # family B: census, R = -1/3, Var = 0
    mean = (0.375 - 1 / 3) / 2
    se = math.sqrt((6 / 8) ** 2 * 0.5 * (1 / 3) / 3) / 2
    assert single == 0 and degen == 0
    assert math.isclose((lo + hi) / 2, mean, abs_tol=1e-12)
    assert math.isclose((hi - lo) / 2, 1.959963984540054 * se, rel_tol=1e-9)


def test_finite_frame_census_has_zero_width():
    d = _frame()
    d["n_cell"] = d.N_cell
    d["design_weight"] = 1.0
    lo, hi, _, _ = finite_frame_interval(d, pd.Series(True, index=d.index), d.y.values, "cluster", "stratum")
    assert math.isclose(lo, hi, abs_tol=1e-12)
    c = _frame()
    c = c[c.stratum == "high_ceiling"]  # census cells only, every drawn row present
    hw, exact = frame_hoeffding_halfwidth(c, pd.Series(True, index=c.index), "cluster", "stratum")
    assert hw == 0.0 and exact  # a full census has no sampling error at all


def test_zero_spread_sample_is_flagged_degenerate():
    # ChatGPT v12: a sampled cell whose draws all agree has zero sample variance, not zero uncertainty
    d = _frame()
    d.loc[d.stratum == "high_open", "y"] = 0.0
    lo, hi, single, degen = finite_frame_interval(d, pd.Series(True, index=d.index), d.y.values, "cluster", "stratum")
    assert degen == 1 and math.isclose(lo, hi, abs_tol=1e-12)
    hw, _ = frame_hoeffding_halfwidth(d, pd.Series(True, index=d.index), "cluster", "stratum")
    assert hw > 0.2  # the conservative bound stays wide where the Taylor interval collapses


def test_frame_hoeffding_matches_hand_formula():
    # a_h = (N_h / N_family) / U over sampled (non-census) cells; bound = (b - a) sqrt(log(2/alpha)/2 sum a^2/n)
    d = _frame()
    hw, exact = frame_hoeffding_halfwidth(d, pd.Series(True, index=d.index), "cluster", "stratum")
    a_open = (6 / 8) / 2
    assert exact and math.isclose(hw, 2 * math.sqrt(math.log(40) / 2 * a_open ** 2 / 3), rel_tol=1e-12)
    assert math.isclose(hw, math.sqrt(2 * math.log(40) * a_open ** 2 / 3), rel_tol=1e-12)  # ChatGPT's form
    part = pd.Series(d.index != 2, index=d.index)  # drop one row from family A's census cell
    assert not frame_hoeffding_halfwidth(d, part, "cluster", "stratum")[1]  # a mask that cuts a cell is flagged
