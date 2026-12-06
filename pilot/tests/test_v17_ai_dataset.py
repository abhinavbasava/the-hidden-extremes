"""v17/v18: the theme dataset exporter (22_ai_dataset_summary.py) must reproduce the scorer's rule
and refuse incomplete, mixed or inconsistent runs. Synthetic rows; no API calls."""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = os.path.join(HERE, "..")
sys.path.insert(0, PILOT)
from aggregate_lib import repeat_estimate  # noqa: E402

SCRIPT = os.path.join(PILOT, "22_ai_dataset_summary.py")
spec = importlib.util.spec_from_file_location("ai_summary", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
MAN = {"repeats": 3, "provider": "anthropic", "model": "claude-haiku-5-5", "temperature": 1.0}


def resp(v):
    return "not json" if v is None else json.dumps({"pm25_ug_m3": v})


def run(values=None, targets=2, mock=False):
    """values[(t, condition, repeat)] -> answer (None = unparseable); default 10*repeat + t."""
    g, p = [], []
    for t in range(targets):
        for c in mod.CONDITIONS:
            p.append({"target_id": f"T{t}", "generation_condition": c, "prompt_sha256": f"h_{t}_{c}"})
            for r in (1, 2, 3):
                v = (values or {}).get((t, c, r), 10.0 * r + t)
                g.append({"target_id": f"T{t}", "site": f"06-001-000{t}", "site_name": "x", "state": "CA",
                          "region": "West", "lat": 37.0, "lon": -122.0, "date": "2021-09-01",
                          "generation_condition": c, "repeat": r, "raw_response": resp(v),
                          "ai_pm25_ug_m3": v if v is not None else np.nan, "parse_ok": v is not None,
                          "provider": "anthropic", "requested_model": "claude-haiku-5-5",
                          "returned_model": "claude-haiku-5-5", "temperature": 1.0,
                          "prompt_sha256": f"h_{t}_{c}", "is_mock": mock})
    return pd.DataFrame(g), pd.DataFrame(p)


def test_one_valid_repeat_is_unavailable_like_the_scorer():
    # ChatGPT's reproduction: 40, invalid, invalid -> scorer unavailable; v17 exported 40
    g, p = run({(0, "arm_b", 2): None, (0, "arm_b", 3): None, (0, "arm_b", 1): 40.0})
    assert mod.integrity_problems(g, p, MAN) == []
    out = mod.summarize(g).set_index("target_id")
    assert np.isnan(out.loc["T0", "arm_b_estimate_ug_m3"]) and out.loc["T0", "arm_b_n_valid_repeats"] == 1
    assert np.isnan(repeat_estimate([40.0, None, None]))


def test_two_valid_repeats_median_and_equality_with_shared_rule():
    g, p = run({(1, "arm_a", 3): None})
    out = mod.summarize(g).set_index("target_id")
    assert out.loc["T1", "arm_a_estimate_ug_m3"] == 16.0          # median(11, 21)
    assert out.loc["T0", "arm_n_estimate_ug_m3"] == 20.0          # median(10, 20, 30)
    for c in mod.CONDITIONS:                                       # exporter == shared scorer rule, every cell
        for t in ("T0", "T1"):
            vals = [mod.reparse(x) for x in g[(g.target_id == t) & (g.generation_condition == c)].raw_response]
            e, x = repeat_estimate(vals), out.loc[t, f"{c}_estimate_ug_m3"]
            assert (np.isnan(e) and np.isnan(x)) or e == x
    assert "truth_pm25" not in out.columns and "baseline_idw" not in out.columns


@pytest.mark.parametrize("break_it, phrase", [
    (lambda g, p: (g[g.generation_condition != "arm_b_masked"], p[p.generation_condition != "arm_b_masked"]), "five"),
    (lambda g, p: (g[~((g.target_id == "T0") & (g.repeat == 3))], p), "grid mismatch"),
    (lambda g, p: (g.assign(returned_model=np.where(g.index % 2, "claude-haiku-5-5", "other-model")), p), "returned model"),
    (lambda g, p: (g.assign(prompt_sha256="x"), p), "prompt hashes"),
    (lambda g, p: (g.assign(site="06-001-0000"), p), "physical (site, date)"),
    (lambda g, p: (g.assign(parse_ok=True), p), "shared parser"),
    (lambda g, p: (g.assign(is_mock=True), p), "mock"),
])
def test_integrity_refusals(break_it, phrase):
    g, p = run({(0, "arm_a", 1): None})
    g2, p2 = break_it(g, p)
    probs = mod.integrity_problems(g2.reset_index(drop=True), p2.reset_index(drop=True), MAN)
    assert any(phrase in x for x in probs), probs


def test_cli_needs_manifest_and_postflight(tmp_path):
    g, p = run()
    gp, pp = tmp_path / "gen.csv", tmp_path / "prompts.jsonl"
    g.to_csv(gp, index=False)
    pp.write_text("\n".join(json.dumps(r) for r in p.to_dict("records")))
    r = subprocess.run([sys.executable, SCRIPT, str(gp), str(pp), str(tmp_path / "o.csv")], capture_output=True, text=True)
    assert r.returncode != 0 and "manifest" in r.stdout + r.stderr
    (tmp_path / "gen.csv.manifest.json").write_text(json.dumps(MAN))
    r = subprocess.run([sys.executable, SCRIPT, str(gp), str(pp), str(tmp_path / "o.csv")], capture_output=True, text=True)
    assert r.returncode != 0 and "--pilot-dir" in r.stdout + r.stderr
    r = subprocess.run([sys.executable, SCRIPT, str(gp), str(pp), str(tmp_path / "o.csv"), "--allow-mock"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "fewer than 500" in r.stdout
