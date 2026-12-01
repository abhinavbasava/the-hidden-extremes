"""v14: the memorization probe (19_memorization_probe.py) finds verbatim recall when it is there and
reports none when it is not. Synthetic EPA-shaped file; no API calls."""
import json
import os
import subprocess
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "19_memorization_probe.py")
COLS = ["State Code", "County Code", "Site Num", "Parameter Code", "POC", "Latitude", "Longitude", "Datum",
        "Parameter Name", "Sample Duration", "Pollutant Standard", "Date Local", "Units of Measure", "Event Type",
        "Observation Count", "Observation Percent", "Arithmetic Mean", "1st Max Value", "1st Max Hour", "AQI",
        "Method Code", "Method Name", "Local Site Name", "Address", "State Name", "County Name", "City Name",
        "CBSA Name", "Date of Last Change"]


def fake_file(path):
    rows = []
    for i in range(60):
        west = i % 2 == 0
        mean = f"{(40.0 if west else 8.0) + i * 0.013579:.6f}"
        rows.append(["06" if west else "37", "001", f"{i:04d}", "88101", "3", "37.1", "-120.2", "WGS84",
                     "PM2.5 - Local Conditions", "1 HOUR", "", f"2023-08-{1 + i % 28:02d}",
                     "Micrograms/cubic meter (LC)", "None", "24", "100.0", mean, "99.0", "13", "150", "170",
                     "BAM", f"Site {i}", "Somewhere", "California" if west else "North Carolina", "X", "Y", "Z",
                     "2024-05-01"])
    pd.DataFrame(rows, columns=COLS).to_csv(path, index=False)


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, check=True).stdout


def test_probe_detects_planted_recall_and_reports_none_for_guesses(tmp_path):
    f = tmp_path / "daily_88101_2023.csv"
    fake_file(f)
    out = tmp_path / "probe"
    run("build", str(f), str(out), "--per-year", "10", "--seed", "1")
    prompts = [json.loads(l) for l in open(out / "probe_prompts.jsonl")]
    key = pd.read_csv(out / "PRIVATE_probe_key.csv", dtype=str).set_index("probe_id")
    fc = [p for p in prompts if p["test"] == "feature_completion"]
    assert len(fc) == 10 and all("?" in p["prompt"] for p in fc)
    assert not any(key.loc[p["probe_id"], "answer"] in p["prompt"] for p in fc)  # no answer leaks
    # a "memorizing" model returns the exact value for 3 rows and a rounded guess for the rest
    resp = []
    for j, p in enumerate(prompts):
        if p["test"] == "feature_completion":
            v = key.loc[p["probe_id"], "answer"] if j < 4 else f"{float(key.loc[p['probe_id'], 'answer']):.1f}"
            text = json.dumps({"arithmetic_mean": v})
        else:
            text = "unknown"
        resp.append({"probe_id": p["probe_id"], "test": p["test"], "prompt_sha256": p["prompt_sha256"],
                     "requested_model": "m", "returned_model": "m", "stop_reason": "end_turn",
                     "raw_response": text, "is_mock": False})
    pd.DataFrame(resp).to_csv(out / "r.csv", index=False)
    msg = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "r.csv"), str(out / "res.csv"))
    res = pd.read_csv(out / "res.csv")
    allr = res[res.stratum == "all main feature-completion rows"].iloc[0]
    assert allr.verbatim_matches_4dp == 3 and "EVIDENCE OF VERBATIM MEMORIZATION" in msg
    run("run", str(out / "probe_prompts.jsonl"), str(out / "m.csv"), "--provider", "mock", "--model", "mock")
    msg = run("score", str(out / "PRIVATE_probe_key.csv"), str(out / "m.csv"), str(out / "res2.csv"))
    assert "0 of 10" in msg and "MOCK RUN" in msg
