"""Opus 5.5 API guardrails and contamination-probe fail-closed behavior."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

PILOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT))
from model_config import (ANTHROPIC_API_VERSION, OPUS_55_MAX_OUTPUT_TOKENS,
                          OPUS_55_MIN_MAX_TOKENS, OPUS_55_MODEL_ID,
                          opus_55_setting_problems)

PROBE = PILOT / "19_memorization_probe.py"


def valid(**overrides):
    settings = {
        "model": OPUS_55_MODEL_ID,
        "api_version": ANTHROPIC_API_VERSION,
        "temperature": "omit",
        "effort": "max",
        "thinking": "adaptive",
        "max_tokens": OPUS_55_MIN_MAX_TOKENS["max"],
    }
    settings.update(overrides)
    return opus_55_setting_problems(**settings)


def test_opus_55_max_configuration_is_accepted():
    assert valid() == []


@pytest.mark.parametrize("effort", ["medium", "high", "xhigh", "max"])
def test_all_calibration_efforts_have_explicit_token_floors(effort):
    assert opus_55_setting_problems(
        model=OPUS_55_MODEL_ID,
        api_version=ANTHROPIC_API_VERSION,
        temperature="omit",
        effort=effort,
        thinking="adaptive",
        max_tokens=OPUS_55_MIN_MAX_TOKENS[effort],
    ) == []


@pytest.mark.parametrize("thinking", ["default", "disabled", "between_tools"])
def test_opus_requires_adaptive_thinking(thinking):
    assert any("thinking='adaptive'" in p for p in valid(thinking=thinking))


@pytest.mark.parametrize("effort", ["default", "low"])
def test_opus_requires_explicit_calibrated_effort(effort):
    assert any("explicit effort" in p for p in valid(effort=effort))


def test_opus_requires_current_api_and_omitted_temperature():
    assert any("API version" in p for p in valid(api_version="2023-06-01"))
    assert any("omit temperature" in p for p in valid(temperature=1.0))


@pytest.mark.parametrize("effort", ["medium", "high", "xhigh", "max"])
def test_opus_rejects_too_small_reasoning_budget(effort):
    floor = OPUS_55_MIN_MAX_TOKENS[effort]
    assert any("max_tokens floor" in p for p in valid(effort=effort, max_tokens=floor - 1))


def test_opus_rejects_api_output_limit_overflow():
    assert OPUS_55_MAX_OUTPUT_TOKENS == 128_000
    assert any("cannot exceed" in p for p in valid(max_tokens=128_001))


def test_other_model_is_not_changed_by_opus_guardrails():
    assert opus_55_setting_problems(
        model="claude-haiku-5-5",
        api_version="2023-06-01",
        temperature=1.0,
        effort="low",
        thinking="disabled",
        max_tokens=300,
    ) == []


def test_memorization_probe_refuses_disabled_thinking_before_network(tmp_path):
    prompt = "Return a numeric estimate."
    prompts = tmp_path / "probe_prompts.jsonl"
    prompts.write_text(json.dumps({
        "probe_id": "P001",
        "test": "feature_completion",
        "prompt": prompt,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
    }) + "\n")
    env = os.environ.copy()
    env["ANTHROPIC_API_KEY"] = "test-key-not-used"
    result = subprocess.run(
        [
            sys.executable, str(PROBE), "run", str(prompts), str(tmp_path / "responses.csv"),
            "--provider", "anthropic", "--model", OPUS_55_MODEL_ID,
            "--effort", "high", "--thinking", "disabled", "--max-tokens", "4096",
        ],
        capture_output=True, text=True, env=env,
    )
    assert result.returncode != 0
    assert "thinking='adaptive'" in result.stderr
    assert not (tmp_path / "responses.csv").exists()
