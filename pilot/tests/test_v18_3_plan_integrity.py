"""v18.3: the committed engineering plan must match its manifest and the code it binds.

PR #9 hand-edited analysis_plan.json (max_tokens, settings_note, returned_model_policy) after the
freeze, so analysis_plan_sha256 in evaluation_manifest.json no longer matched and CI stopped at
"--refresh-code-hashes-only". Main then carried a failing release gate. These tests catch the same
drift locally, on every branch, before a merge.
"""
import hashlib
import json
import pathlib

PILOT = pathlib.Path(__file__).resolve().parents[1]


def _sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def _manifest():
    return json.loads((PILOT / "evaluation_manifest.json").read_text())


def _plan():
    return json.loads((PILOT / "analysis_plan.json").read_text())


def test_manifest_binds_the_committed_plan():
    assert _manifest()["analysis_plan_sha256"] == _sha(PILOT / "analysis_plan.json"), (
        "analysis_plan.json was edited by hand; change 13_freeze_plan.py and regenerate instead")


def test_plan_binds_current_generator_and_probe():
    plan, man = _plan(), _manifest()
    assert plan["generation"]["generator_sha256"] == _sha(PILOT / "09_generate.py")
    assert man["generator_sha256"] == _sha(PILOT / "09_generate.py")
    assert plan["memorization_probe"]["script_sha256"] == _sha(PILOT / "19_memorization_probe.py")


def test_dec11_settings_come_from_the_freeze_script():
    src = (PILOT / "13_freeze_plan.py").read_text()
    g = _plan()["generation"]
    assert g["max_tokens"] is None, "engineering plan keeps effort-specific caps unfrozen"
    assert "65,536-token starting cap" in g["settings_note"]
    assert "65,536-token starting cap" in src
    assert "any mismatch stops engineering calibration and confirmatory runs" in src
    assert g["returned_model_policy"].startswith("all live Anthropic requests")


def test_max_tokens_parser_accepts_unfrozen_and_integers():
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location("_fz_src", PILOT / "13_freeze_plan.py")
    text = (PILOT / "13_freeze_plan.py").read_text()
    start = text.index("def _max_tokens(v):")
    end = text.index("\n\n\n", start)
    ns = {}
    exec(text[start:end], ns)  # the helper alone; importing the script would run the freeze
    assert ns["_max_tokens"]("unfrozen") is None
    assert ns["_max_tokens"]("UNFROZEN") is None
    assert ns["_max_tokens"]("8192") == 8192
    assert spec is not None and "pytest" in sys.modules
