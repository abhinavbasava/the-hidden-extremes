"""Engineering-only code hash refresh must not silently refreeze scientific inputs."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

FREEZE = Path(__file__).resolve().parents[1] / "13_freeze_plan.py"

IMMUTABLE = {
    "scoring_key_sha256": "scoring_key.csv",
    "inputs_sha256": "pilot_inputs.csv",
    "prompts_sha256": "prompts.jsonl",
    "analysis_plan_sha256": "analysis_plan.json",
    "comparator_predictions_sha256": "comparator_predictions.csv",
    "raw_sources_manifest_sha256": "raw_sources_manifest.csv",
}
CODE = {
    "scorer_sha256": "10_score.py",
    "bootstrap_lib_sha256": "bootstrap_lib.py",
    "protocol_lib_sha256": "protocol_lib.py",
    "validator_sha256": "validate_v5.py",
    "aggregate_lib_sha256": "aggregate_lib.py",
    "generator_sha256": "09_generate.py",
    "retry_policy_sha256": "retry_policy.py",
    "memorization_probe_sha256": "19_memorization_probe.py",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(tmp_path, mode="engineering_pilot"):
    plan = {"mode": mode, "primary": {"contrast": "arm_b - idw"}}
    (tmp_path / "analysis_plan.json").write_text(json.dumps(plan, indent=2))
    for path in (set(IMMUTABLE.values()) | set(CODE.values())) - {"analysis_plan.json"}:
        (tmp_path / path).write_text("fixture:" + path)
    manifest = {
        field: sha(tmp_path / path) for field, path in IMMUTABLE.items()
    }
    manifest.update({field: "stale-" + field for field in CODE})
    manifest["plan_frozen_utc"] = "2026-12-07T22:03:05+00:00"
    (tmp_path / "evaluation_manifest.json").write_text(json.dumps(manifest, indent=2))
    return plan, manifest


def run_refresh(tmp_path):
    return subprocess.run(
        [sys.executable, str(FREEZE), "--refresh-code-hashes-only"],
        cwd=tmp_path, capture_output=True, text=True, check=False,
    )


def test_refresh_updates_only_runtime_hashes_and_is_idempotent(tmp_path):
    plan, original = fixture(tmp_path)
    plan_before = (tmp_path / "analysis_plan.json").read_bytes()
    result = run_refresh(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "ENGINEERING CODE-HASH REFRESH ONLY" in result.stdout

    updated = json.loads((tmp_path / "evaluation_manifest.json").read_text())
    for field, path in CODE.items():
        assert updated[field] == sha(tmp_path / path)
    for field, path in IMMUTABLE.items():
        assert updated[field] == original[field]
    assert updated["plan_frozen_utc"] == original["plan_frozen_utc"]
    assert updated["code_hash_refresh"]["updated_fields"] == sorted(CODE)
    assert (tmp_path / "analysis_plan.json").read_bytes() == plan_before

    after_first = (tmp_path / "evaluation_manifest.json").read_bytes()
    second = run_refresh(tmp_path)
    assert second.returncode == 0, second.stdout + second.stderr
    assert "ALREADY CURRENT" in second.stdout
    assert (tmp_path / "evaluation_manifest.json").read_bytes() == after_first


def test_confirmatory_plan_cannot_use_hash_only_refresh(tmp_path):
    fixture(tmp_path, mode="confirmatory")
    before = (tmp_path / "evaluation_manifest.json").read_bytes()
    result = run_refresh(tmp_path)
    assert result.returncode != 0
    assert "limited to engineering_pilot" in result.stderr
    assert (tmp_path / "evaluation_manifest.json").read_bytes() == before


def test_changed_scientific_input_is_not_blessed_by_hash_refresh(tmp_path):
    fixture(tmp_path)
    (tmp_path / "prompts.jsonl").write_text("changed prompt")
    before = (tmp_path / "evaluation_manifest.json").read_bytes()
    result = run_refresh(tmp_path)
    assert result.returncode != 0
    assert "prompts.jsonl is missing or prompts_sha256 no longer matches" in result.stderr
    assert (tmp_path / "evaluation_manifest.json").read_bytes() == before
