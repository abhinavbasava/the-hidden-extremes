"""v15 (ChatGPT v14 audit, P0): the memorization probe's controls and integrity checks.
Synthetic EPA-shaped files; no API calls."""
import json
import os
import subprocess
import sys

import pandas as pd
import pytest

from test_v14_probe import COLS, SCRIPT, fake_file


def run(*args, check=True, env=None):
    p = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    if check and p.returncode:
        raise AssertionError(p.stdout + p.stderr)
    return p


def post_cutoff_file(path, month="2026-08"):
    fake_file(path)
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    d["Date Local"] = [f"{month}-{1 + i % 28:02d}" for i in range(len(d))]
    d.to_csv(path, index=False)


def responses(prompts, key, exact=(), iris=True, model="m", stop="end_turn"):
    rows = []
    for p in prompts:
        if p["test"] == "feature_completion":
            v = key.loc[p["probe_id"], "answer"]
            text = json.dumps({"arithmetic_mean": v if p["probe_id"] in exact else f"{float(v) + 3.21:.2f}"})
        elif p["probe_id"] == "P_IRIS" and iris:
            text = "4.6,3.1,1.5,0.2,Iris-setosa\n5.0,3.6,1.4,0.2,Iris-setosa"
        else:
            text = "unknown"
        rows.append({"probe_id": p["probe_id"], "test": p["test"], "prompt_sha256": p["prompt_sha256"],
                     "requested_model": "m", "returned_model": model, "stop_reason": stop,
                     "raw_response": text, "is_mock": False})
    return pd.DataFrame(rows)


@pytest.fixture()
def built(tmp_path):
    main, ctrl = tmp_path / "daily_88101_2023.csv", tmp_path / "daily_88101_2026.csv"
    fake_file(main)
    post_cutoff_file(ctrl)
    out = tmp_path / "probe"
    run("build", str(main), str(out), "--per-year", "10", "--seed", "1", "--control", str(ctrl))
    prompts = [json.loads(l) for l in open(out / "probe_prompts.jsonl")]
    key = pd.read_csv(out / "PRIVATE_probe_key.csv", dtype=str).set_index("probe_id")
    return out, prompts, key


def test_build_adds_controls_and_hashes(built):
    out, prompts, key = built
    assert "P_IRIS" in key.index and key.loc["P_IRIS", "group"] == "positive_control"
    ctrl = key[key.group == "control"]
    assert len(ctrl) == 10 and all(s.startswith("post-cutoff control") for s in ctrl.stratum)
    assert key.prompt_sha256.notna().all() and len(set(key.prompt_sha256)) == len(key)


def test_main_file_after_cutoff_refused_and_control_before_cutoff_refused(tmp_path):
    late = tmp_path / "daily_88101_2026.csv"
    post_cutoff_file(late)
    p = run("build", str(late), str(tmp_path / "o"), check=False)
    assert p.returncode and "after the 2026-06 training cutoff" in p.stderr
    early = tmp_path / "daily_88101_2023.csv"
    fake_file(early)
    p = run("build", str(early), str(tmp_path / "o2"), "--control", str(early), check=False)
    assert p.returncode and "cannot be a post-cutoff control" in p.stderr


def test_clean_negative_with_controls(built):
    out, prompts, key = built
    responses(prompts, key).to_csv(out / "r.csv", index=False)
    msg = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "r.csv"), str(out / "res.csv")).stdout
    res = pd.read_csv(out / "res.csv")
    main = res[res.stratum == "all main feature-completion rows"].iloc[0]
    assert main.verbatim_matches_4dp == 0 and main.null_expected_4dp < 0.5
    assert "No verbatim recall detected" in msg and "Iris positive control 100%" in msg
    assert "POSITIVE CONTROL FAILED" not in msg and "INCONCLUSIVE" not in msg


def test_planted_recall_detected_against_permutation_null(built):
    out, prompts, key = built
    exact = [p["probe_id"] for p in prompts if p["test"] == "feature_completion" and p["group"] == "main"][:3]
    responses(prompts, key, exact=exact).to_csv(out / "r.csv", index=False)
    msg = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "r.csv"), str(out / "res.csv")).stdout
    res = pd.read_csv(out / "res.csv")
    main = res[res.stratum == "all main feature-completion rows"].iloc[0]
    assert main.verbatim_matches_4dp == 3 and main.perm_p_4dp < 0.01
    assert "EVIDENCE OF VERBATIM MEMORIZATION" in msg and "post-cutoff controls: 0 of 10" in msg


def test_integrity_refusals(built):
    out, prompts, key = built
    r = responses(prompts, key)
    r.iloc[1:].to_csv(out / "missing.csv", index=False)
    p = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "missing.csv"), str(out / "x.csv"), check=False)
    assert p.returncode and "have no response" in p.stderr
    bad = r.copy()
    bad.loc[2, "prompt_sha256"] = "0" * 64
    bad.to_csv(out / "hash.csv", index=False)
    p = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "hash.csv"), str(out / "x.csv"), check=False)
    assert p.returncode and "hash mismatch" in p.stderr
    mixed = r.copy()
    mixed.loc[3, "returned_model"] = "other-model"
    mixed.to_csv(out / "mixed.csv", index=False)
    p = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "mixed.csv"), str(out / "x.csv"), check=False)
    assert p.returncode and "mixed returned models" in p.stderr
    dup = pd.concat([r, r.iloc[[4]]])
    dup.to_csv(out / "dup.csv", index=False)
    p = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "dup.csv"), str(out / "x.csv"), check=False)
    assert p.returncode and "more than once" in p.stderr


def test_truncation_makes_result_inconclusive_and_failed_positive_control_is_flagged(built):
    out, prompts, key = built
    responses(prompts, key, iris=False, stop="max_tokens").to_csv(out / "r.csv", index=False)
    msg = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "r.csv"), str(out / "res.csv")).stdout
    assert "INCONCLUSIVE" in msg and "POSITIVE CONTROL FAILED" in msg


def test_frame_pairs_must_hold_no_values(tmp_path):
    f = tmp_path / "daily_88101_2023.csv"
    fake_file(f)
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    site = d["State Code"] + "-" + d["County Code"] + "-" + d["Site Num"]
    pd.DataFrame({"site": site, "date": d["Date Local"], "truth_pm25": 1}).to_csv(tmp_path / "bad.csv", index=False)
    p = run("build", str(f), str(tmp_path / "o"), "--frame-pairs", str(tmp_path / "bad.csv"), check=False)
    assert p.returncode and "no values" in p.stderr
    pd.DataFrame({"site": site, "date": d["Date Local"]}).to_csv(tmp_path / "ok.csv", index=False)
    run("build", str(f), str(tmp_path / "o3"), "--per-year", "10", "--frame-pairs", str(tmp_path / "ok.csv"))
    key = pd.read_csv(tmp_path / "o3" / "PRIVATE_probe_key.csv", dtype=str)
    assert (key.stratum == "confirmatory frame site-days").sum() == 5



def test_probe_api_version_defaults_to_main_generator_and_is_recorded(built):
    out, prompts, key = built
    run("run", str(out / "probe_prompts.jsonl"), str(out / "api.csv"),
        "--provider", "mock", "--model", "m")
    d = pd.read_csv(out / "api.csv", dtype=str)
    assert set(d.api_version) == {"2026-10-21"}
    # v18.3: efae878 moved the Opus probe default to max effort with a 65,536-token cap; this test
    # still expected high/8192 and failed on main.
    assert set(d.effort) == {"max"} and set(d.thinking) == {"adaptive"}
    assert set(d.max_tokens) == {"65536"}


def test_probe_uses_frozen_api_version_and_refuses_mismatch(built, tmp_path):
    out, prompts, key = built
    plan = tmp_path / "analysis_plan.json"
    plan.write_text(json.dumps({"generation": {"api_version": "2026-10-21"}}))
    run("run", str(out / "probe_prompts.jsonl"), str(out / "api.csv"),
        "--provider", "mock", "--model", "m", "--plan", str(plan))
    d = pd.read_csv(out / "api.csv", dtype=str)
    assert set(d.api_version) == {"2026-10-21"}
    p = run("run", str(out / "probe_prompts.jsonl"), str(out / "mismatch.csv"),
            "--provider", "mock", "--model", "m", "--plan", str(plan),
            "--api-version", "2023-06-01", check=False)
    assert p.returncode and "differs from the frozen plan" in p.stderr
    plan.write_text(json.dumps({"generation": {"api_version": "2026-10-21", "provider": "mock",
                                                "model": "m", "effort": "medium", "thinking": "adaptive"}}))
    run("run", str(out / "probe_prompts.jsonl"), str(out / "settings.csv"),
        "--provider", "mock", "--model", "m", "--plan", str(plan))
    settings = pd.read_csv(out / "settings.csv", dtype=str)
    assert set(settings.effort) == {"medium"} and set(settings.thinking) == {"adaptive"}



def test_integrity_rejects_single_wrong_returned_model(built):
    out, prompts, key = built
    r = responses(prompts, key)
    r["returned_model"] = "wrong-model"
    r.to_csv(out / "wrong-model.csv", index=False)
    p = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "wrong-model.csv"),
            str(out / "x.csv"), check=False)
    assert p.returncode and "different from the requested model" in p.stderr



def test_opus_probe_max_effort_is_supported_and_run_is_resumable(built):
    out, prompts, key = built
    target = out / "opus_max.csv"
    args = ("run", str(out / "probe_prompts.jsonl"), str(target),
            "--provider", "mock", "--model", "claude-opus-5-5", "--effort", "max", "--max-tokens", "65536")
    run(*args)
    first = pd.read_csv(target, dtype=str)
    manifest = json.loads((out / "opus_max.csv.manifest.json").read_text())
    assert len(first) == len(prompts)
    assert set(first.returned_model) == {"claude-opus-5-5"}
    assert set(first.effort) == {"max"}
    assert set(first.thinking) == {"adaptive"}
    assert set(first.max_tokens) == {"65536"}
    assert set(first.model_training_cutoff) == {"2026-06"}
    assert manifest["retry_policy_version"] == "anthropic_http_retry_v1"
    run(*args)
    second = pd.read_csv(target, dtype=str)
    assert len(second) == len(first)
    assert second.probe_id.is_unique


def test_opus_probe_refuses_disabled_thinking_before_network_call(built, tmp_path):
    out, prompts, key = built
    plan = tmp_path / "opus_plan.json"
    plan.write_text(json.dumps({"generation": {
        "provider": "anthropic", "model": "claude-opus-5-5",
        "api_version": "2026-10-21", "effort": None, "thinking": None
    }}))
    p = run("run", str(out / "probe_prompts.jsonl"), str(out / "disabled.csv"),
            "--provider", "anthropic", "--model", "claude-opus-5-5",
            "--thinking", "disabled", "--plan", str(plan),
            env={"ANTHROPIC_API_KEY": "test-only"}, check=False)
    assert p.returncode and "requires adaptive thinking" in p.stderr

def test_opus_probe_refuses_xhigh_with_small_max_tokens_before_network_call(built, tmp_path):
    out, prompts, key = built
    plan = tmp_path / "opus_plan.json"
    plan.write_text(json.dumps({"generation": {
        "provider": "anthropic", "model": "claude-opus-5-5",
        "api_version": "2026-10-21", "effort": None, "thinking": "adaptive", "max_tokens": None
    }}))
    p = run("run", str(out / "probe_prompts.jsonl"), str(out / "small_cap.csv"),
            "--provider", "anthropic", "--model", "claude-opus-5-5",
            "--effort", "xhigh", "--max-tokens", "8192", "--plan", str(plan),
            env={"ANTHROPIC_API_KEY": "test-only"}, check=False)
    assert p.returncode and "require max_tokens >= 65,536" in p.stderr
