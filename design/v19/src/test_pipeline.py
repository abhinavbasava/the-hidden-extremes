"""Guards of the results pipeline. Run: python design/v19/src/test_pipeline.py"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCORES = "comparison,metric,estimate,ci95_low,ci95_high\n" + "".join(
    f"{c},{m},0.2,0.1,0.3\n" for c in ("arm_b", "idw", "ctx_reg", "PRIMARY arm_b - idw")
    for m in ("miss_usg_smoke", "false_alarm"))


def run(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "make_results_figures.py"), *args],
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as d:
    mock = os.path.join(d, "scores_mock.csv")
    real = os.path.join(d, "scores_real.csv")
    open(mock, "w").write(SCORES)
    open(real, "w").write(SCORES)
    r = run("--scores", mock)
    assert r.returncode != 0 and "REFUSED" in r.stdout + r.stderr, "mock file must be refused without --demo"
    r = run("--scores", real, "--demo")
    assert r.returncode != 0 and "REFUSED" in r.stdout + r.stderr, "--demo must be refused for a non-mock file"
    r = run("--scores", os.path.join(d, "missing.csv"))
    assert r.returncode != 0, "missing scores file must fail"
print("pipeline guards: 3/3 pass")
