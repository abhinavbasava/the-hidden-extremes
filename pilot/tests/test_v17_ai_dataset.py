"""v17/v18: the theme dataset exporter (22_ai_dataset_summary.py) must reproduce the scorer's rule
and refuse incomplete, mixed or inconsistent runs. Synthetic rows; no API calls."""
import hashlib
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
RETRY_POLICY_SHA = hashlib.sha256(open(os.path.join(PILOT, "retry_policy.py"), "rb").read()).hexdigest()
GENERATOR_SHA = hashlib.sha256(open(os.path.join(PILOT, "09_generate.py"), "rb").read()).hexdigest()
from aggregate_lib import frozen_run_problems, provenance_problems, repeat_estimate, reparse  # noqa: E402

SCRIPT = os.path.join(PILOT, "22_ai_dataset_summary.py")
spec = importlib.util.spec_from_file_location("ai_summary", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
MAN = {"repeats": 3, "provider": "anthropic", "model": "claude-opus-5-5", "temperature": "omit",
       "max_tokens": 8192, "order_seed": 2026, "effort": "high", "thinking": "adaptive",
       "api_version": "2026-10-21", "max_attempts": 3, "model_training_cutoff": "2026-06",
       "retry_policy_version": "anthropic_http_retry_v1", "retry_policy_sha256": RETRY_POLICY_SHA,
       "script_sha256": GENERATOR_SHA}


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
                          "provider": "anthropic", "requested_model": "claude-opus-5-5",
                          "returned_model": "claude-opus-5-5", "temperature": "omit",
                          "api_version": "2026-10-21", "max_attempts": 3, "model_training_cutoff": "2026-06",
                          "retry_policy_version": "anthropic_http_retry_v1", "retry_policy_sha256": RETRY_POLICY_SHA,
                          "attempts": 1, "max_tokens": 8192, "effort": "high", "thinking": "adaptive",
                          "prompt_sha256": f"h_{t}_{c}", "is_mock": mock, "transport": "live_https",
                          "request_id": f"msg_{t}_{c}_{r}"})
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
    (lambda g, p: (g.assign(returned_model=np.where(g.index % 2, "claude-opus-5-5", "other-model")), p), "returned model"),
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


PLAN_CONF = {"mode": "confirmatory", "repeats": 3, "generation": {
    "provider": "anthropic", "model": "claude-opus-5-5", "temperature": "omit", "max_tokens": 8192,
    "repeats": 3, "order_seed": 2026, "effort": "high", "thinking": "adaptive",
    "api_version": "2026-10-21", "max_attempts": 3, "model_training_cutoff": "2026-06", "retry_policy_version": "anthropic_http_retry_v1",
    "retry_policy_sha256": RETRY_POLICY_SHA, "generator_sha256": GENERATOR_SHA},
    "approval": {"status": "approved", "record_sha256": None}}


def inputs_for(g):
    return g.drop_duplicates("target_id")[["target_id"] + mod.META].reset_index(drop=True)


@pytest.mark.parametrize("bad_value, col", [("06-999-0001", "site"), ("NV", "state"), (38.5, "lat"),
                                            ("2021-09-02", "date"), ("Elsewhere", "site_name")])
def test_metadata_must_match_trusted_inputs(bad_value, col):
    g, _ = run()
    inp = inputs_for(g)
    assert mod.metadata_problems(g, inp) == []
    inp.loc[inp.target_id == "T0", col] = bad_value
    assert any(col in x for x in mod.metadata_problems(g, inp))


def test_frozen_plan_repeats_model_and_approval():
    assert frozen_run_problems({"repeats": 3}, {"repeats": 2})        # two-repeat run vs frozen three
    assert frozen_run_problems({"repeats": 3}, {"repeats": 3}) == []
    assert any("model" in x for x in frozen_run_problems(PLAN_CONF, {"repeats": 3, "model": "other"}))
    eng = dict(PLAN_CONF, mode="engineering_pilot", approval={"status": "not approved"})
    probs = frozen_run_problems(eng, {"repeats": 3, "model": "claude-opus-5-5"}, None, True)
    assert any("engineering_pilot" in x for x in probs) and any("approval" in x for x in probs)



FROZEN_PLAN_ALL = {
    "mode": "engineering_pilot",
    "repeats": 3,
    "generation": {
        "provider": "anthropic",
        "model": "claude-opus-5-5",
        "temperature": "omit",
        "max_tokens": 8192,
        "repeats": 3,
        "order_seed": 2026,
        "effort": "high",
        "thinking": "adaptive",
        "api_version": "2026-10-21",
        "max_attempts": 3,
        "model_training_cutoff": "2026-06",
        "retry_policy_version": "anthropic_http_retry_v1",
        "retry_policy_sha256": RETRY_POLICY_SHA,
        "generator_sha256": "generator-sha",
    },
}
FROZEN_MANIFEST_ALL = {
    "provider": "anthropic",
    "model": "claude-opus-5-5",
    "temperature": "omit",
    "max_tokens": 8192,
    "repeats": 3,
    "order_seed": 2026,
    "effort": "high",
    "thinking": "adaptive",
    "api_version": "2026-10-21",
    "max_attempts": 3,
    "retry_policy_version": "anthropic_http_retry_v1",
    "retry_policy_sha256": RETRY_POLICY_SHA,
    "script_sha256": "generator-sha",
}


@pytest.mark.parametrize(("key", "bad"), [
    ("provider", "openai"),
    ("model", "another-model"),
    ("temperature", 0.2),
    ("max_tokens", 400),
    ("repeats", 2),
    ("order_seed", 7),
    ("effort", "max"),
    ("thinking", "disabled"),
    ("api_version", "2026-10-21-old"),
    ("max_attempts", 4),
    ("retry_policy_version", "other-retry-policy"),
    ("retry_policy_sha256", "other-retry-hash"),
    ("model_training_cutoff", "2025-06"),
])
def test_frozen_plan_checks_every_generation_setting(key, bad):
    plan = json.loads(json.dumps(FROZEN_PLAN_ALL))
    manifest = dict(FROZEN_MANIFEST_ALL)
    manifest[key] = bad
    problems = frozen_run_problems(plan, manifest)
    assert any(key in problem for problem in problems), problems


def test_frozen_plan_checks_generator_hash():
    manifest = dict(FROZEN_MANIFEST_ALL, script_sha256="changed-generator")
    problems = frozen_run_problems(FROZEN_PLAN_ALL, manifest)
    assert any("generator" in problem for problem in problems), problems


def test_confirmatory_export_requires_all_generation_settings():
    plan = {"mode": "confirmatory", "repeats": 3,
            "generation": {"repeats": 3},
            "approval": {"status": "not approved"}}
    problems = frozen_run_problems(plan, {"repeats": 3}, require_approved_confirmatory=True)
    for key in ("provider", "model", "temperature", "max_tokens", "order_seed", "effort", "thinking",
                "api_version", "max_attempts", "retry_policy_version", "retry_policy_sha256",
                "model_training_cutoff", "generator_sha256"):
        assert any(key in problem for problem in problems), (key, problems)

def test_provenance_blocks_synthetic_transport_and_fixture_ids():
    g, _ = run()
    assert provenance_problems(g) == []
    assert provenance_problems(g.assign(transport="synthetic_fixture"))
    assert provenance_problems(g.assign(request_id="fixture_7"))
    assert provenance_problems(g.drop(columns=["transport"]))
    assert provenance_problems(g.assign(is_mock="True"))


@pytest.mark.parametrize("text, expected", [('{"pm25_ug_m3": 35.5}', 35.5), ('{"pm25_ug_m3": 35.49}', 35.49),
                                            ('{"pm25_ug_m3": true}', None), ('{"pm25_ug_m3": "35"}', None),
                                            ('{"pm25_ug_m3": NaN}', None), ('{"pm25_ug_m3": Infinity}', None),
                                            ('{"pm25_ug_m3": -1}', None), ("{not json", None), ("", None)])
def test_parser_edge_cases(text, expected):
    assert reparse(text) == expected


def test_duplicate_repeat_key_refused():
    g, p = run()
    assert any("duplicate" in x for x in mod.integrity_problems(pd.concat([g, g.iloc[[0]]], ignore_index=True), p, MAN))


def write_run(tmp_path, g, p, plan, man=MAN):
    d = tmp_path / "pilot"
    d.mkdir(exist_ok=True)
    g.to_csv(d / "gen.csv", index=False)
    (d / "prompts.jsonl").write_text("\n".join(json.dumps(r) for r in p.to_dict("records")))
    (d / "gen.csv.manifest.json").write_text(json.dumps(man))
    (d / "analysis_plan.json").write_text(json.dumps(plan))
    inputs_for(g).to_csv(d / "pilot_inputs.csv", index=False)
    return d


def cli(d, *extra):
    return subprocess.run([sys.executable, SCRIPT, str(d / "gen.csv"), str(d / "prompts.jsonl"), str(d / "o.csv"),
                           "--pilot-dir", str(d), "--approval", str(d / "none.md"), *extra],
                          capture_output=True, text=True)


def test_cli_competition_refuses_engineering_plan_and_fixture_rows(tmp_path):
    g, p = run()
    eng = dict(PLAN_CONF, mode="engineering_pilot", approval={"status": "not approved"})
    d = write_run(tmp_path, g, p, eng)
    r = cli(d)
    assert r.returncode != 0 and "engineering_pilot" in r.stdout + r.stderr
    d = write_run(tmp_path, g.assign(transport="synthetic_fixture", request_id="fixture_1"), p, eng)
    r = cli(d, "--engineering")
    assert r.returncode != 0 and "non-live transport" in r.stdout + r.stderr
    r = cli(d, "--fixture")   # fixtures may export, stamped; the synthetic postflight still has to pass
    assert ("SYNTHETIC_FIXTURE_NOT_FOR_SUBMISSION" in r.stdout) or ("postflight" in r.stdout + r.stderr)


def test_cli_needs_manifest(tmp_path):
    g, p = run()
    d = write_run(tmp_path, g, p, PLAN_CONF)
    (d / "gen.csv.manifest.json").unlink()
    r = cli(d)
    assert r.returncode != 0 and "manifest" in r.stdout + r.stderr

def test_competition_export_requires_500_distinct_target_site_days():
    status = "CONFIRMATORY_COMPETITION_DATASET"
    assert "at least 500" in mod.competition_row_count_problem(499, 500, status)
    assert mod.competition_row_count_problem(500, 500, status) is None
    assert "below 500" in mod.competition_row_count_problem(500, 499, status)
    assert mod.competition_row_count_problem(50, 500, "ENGINEERING_PILOT_NOT_FOR_SUBMISSION") is None
    assert mod.competition_row_count_problem(50, 500, "SYNTHETIC_FIXTURE_NOT_FOR_SUBMISSION") is None
