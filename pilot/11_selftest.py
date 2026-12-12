"""Step 11: self-test. Proves the scorer and the independent validator refuse bad runs.

Generates a mock run in a temp folder, confirms both checkers accept it (in
mock-test mode), then applies corruptions and confirms the checkers refuse each:
  1 unknown target substituted        4 an AI value altered (raw unchanged)
  2 an entire repeat removed          5 mock scored without --allow-mock
  3 a second returned model           6 resume with different settings
  7 scoring key edited after it was frozen (scorer only; the key is not the validator's job)
  8 analysis plan edited after it was frozen (v7)
  9 comparator predictions edited after they were frozen (v7)
Also runs the cluster-bootstrap regression test (v7) and scores the clean mock
run WITH the frozen comparator, so every primary and key secondary contrast runs.
v8 adds: the primary population drops the Southeast; the inference guard says
"descriptive only" for the 13-cluster pilot and lifts (Q2 at both bounds) when a
properly re-frozen plan lowers the minimum; the frozen comparator predictions
rebuild exactly from comparator_training.csv.
v9 adds: a blank analysis-unit ID and prompts that differ from the frozen
manifest are refused; the guard unit tests pass; the ceiling diagnostic is
written and IDW never flags a day whose neighbors all read below 35.5.
v10 adds: the recovery matrix adds up; a scorer edited after the freeze refuses.
v11 adds: the generator refuses an unapproved confirmatory plan and settings that
differ from the plan; the scorer refuses confirmatory scoring without the
comparator; design weights scale-invariant; false-alarm bounds bracket the
complete-case rate; the per-unit table is written.
Run it after any code change. No AI calls; mock output never leaves the temp folder.

Usage: python 11_selftest.py   (run inside the pilot folder)
"""
import json
import os
import shutil
import subprocess
import sys
import time
import tempfile

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
gen = os.path.join(tmp, "gen.csv")


def run(args):
    env = os.environ.copy()
    if "--allow-mock" in args:
        env["HTE_TEST_BOOTSTRAP_DRAWS"] = "100"
    started = time.time()
    print(f"RUN START: {' '.join(args[:3])} test_draws={env.get('HTE_TEST_BOOTSTRAP_DRAWS', 'default')}", flush=True)
    result = subprocess.run([sys.executable, "-I", *args], cwd=HERE, capture_output=True, text=True, env=env)
    print(f"RUN END: {' '.join(args[:3])} rc={result.returncode} seconds={time.time() - started:.1f}", flush=True)
    return result


def score(path, mock=True, key="scoring_key.csv", plan=None, comp="comparator_predictions.csv", em=None):
    plan = plan or MOCK_PLAN
    em = em or MOCK_EM
    return run(["10_score.py", key, path, "prompts.jsonl", os.path.join(tmp, "s.csv"), "--plan", plan,
                "--comparator", comp, "--eval-manifest", em] + (["--allow-mock"] if mock else []))


def validate(path, mock=True):
    return run(["validate_v5.py", ".", "--run", path] + (["--allow-mock"] if mock else []))


def variant(name, edit):
    p = os.path.join(tmp, f"{name}.csv")
    g = pd.read_csv(gen)
    edit(g)
    g.to_csv(p, index=False)
    shutil.copy(gen + ".manifest.json", p + ".manifest.json")
    return p


r = run(["09_generate.py", "prompts.jsonl", "pilot_inputs.csv", gen, "--provider", "mock", "--model", "mock"])
assert r.returncode == 0, r.stderr

# A mock-only plan/manifest pair lets the self-test exercise the scorer without weakening
# the real engineering plan, which is pinned to Anthropic Claude Opus 5.5.
mock_plan = json.load(open(os.path.join(HERE, "analysis_plan.json")))
mock_plan["generation"].update({
    "provider": "mock", "model": "mock", "api_version": "not_applicable",
    "model_training_cutoff": "not_applicable"
})
MOCK_PLAN = os.path.join(tmp, "mock_analysis_plan.json")
json.dump(mock_plan, open(MOCK_PLAN, "w"), indent=2)
mock_em = json.load(open(os.path.join(HERE, "evaluation_manifest.json")))
mock_em["analysis_plan_sha256"] = __import__("hashlib").sha256(open(MOCK_PLAN, "rb").read()).hexdigest()
MOCK_EM = os.path.join(tmp, "mock_evaluation_manifest.json")
json.dump(mock_em, open(MOCK_EM, "w"), indent=2)

results = []
ok_s, ok_v = score(gen), validate(gen)
results.append(("clean mock run is accepted (scored with the frozen comparator)",
                ok_s.returncode == 0 and ok_v.returncode == 0 and "PRIMARY VERDICT:" in ok_s.stdout
                and "exploratory (unequal information): arm_b - ctx_reg" in ok_s.stdout))
results.append(("scorer direction rule is explicitly descriptive, not a significance test",
                "not a significance test" in json.load(open(os.path.join(HERE, "analysis_plan.json")))
                .get("inference", {}).get("direction_rule", "")
                and "repeat-consistent descriptive direction" in open(os.path.join(HERE, "10_score.py")).read()))
results.append(("false-alarm price shows family weighting and missing-answer scenarios",
                "family-weighted missing-answer ranges" in ok_s.stdout and
                "design-weighted answered-case scorecard rates" in ok_s.stdout))
plan_now = json.load(open(os.path.join(HERE, "analysis_plan.json")))
results.append(("frozen plan records POC aggregation, identifier masking and EPA method-map hash",
                "median across POCs" in plan_now.get("reference_aggregation", "") and
                "identifier-masked" in plan_now.get("identifier_masking", "") and
                len(plan_now.get("reference_method_audit", {}).get("method_map_sha256", "")) == 64))
if ok_s.returncode != 0:
    print(ok_s.stdout[-800:], ok_s.stderr[-800:])
sc = pd.read_csv(os.path.join(tmp, "s.csv"))
pv = sc[(sc.population == "primary") & (sc.comparison == "idw") & (sc.metric == "coverage")]
results.append(("primary population drops the Southeast; 'all regions' view kept",
                "primary population ['West']" in ok_s.stdout and len(pv) == 1
                and sc.population.nunique() == 3))
results.append(("inference guard: 13-cluster pilot is DESCRIPTIVE ONLY", "DESCRIPTIVE ONLY" in ok_s.stdout))


def swap_target(g):
    g.loc[0, "target_id"] = "P999"


def drop_repeat(g):
    g.drop(g.index[g["repeat"] == 3], inplace=True)


def second_model(g):
    g.loc[5, "returned_model"] = "other-model"


def alter_value(g):
    g.loc[7, "ai_pm25_ug_m3"] = g.loc[7, "ai_pm25_ug_m3"] + 50


for name, edit in [("unknown target", swap_target), ("repeat removed", drop_repeat),
                   ("second returned model", second_model), ("value altered", alter_value)]:
    p = variant(name.replace(" ", "_"), edit)
    results.append((f"{name}: scorer refuses", score(p).returncode != 0))
    results.append((f"{name}: validator refuses", validate(p).returncode != 0))
results.append(("mock without --allow-mock: scorer refuses", score(gen, mock=False).returncode != 0))
results.append(("mock without --allow-mock: validator refuses", validate(gen, mock=False).returncode != 0))
r = run(["09_generate.py", "prompts.jsonl", "pilot_inputs.csv", gen, "--provider", "mock", "--model", "mock",
         "--temperature", "0.2"])
results.append(("resume with different settings: generator refuses", r.returncode != 0))

k = pd.read_csv(os.path.join(HERE, "scoring_key.csv"))
k.loc[0, "truth_pm25"] += 1
k.to_csv(os.path.join(tmp, "edited_key.csv"), index=False)
results.append(("scoring key edited after freeze: scorer refuses",
                score(gen, key=os.path.join(tmp, "edited_key.csv")).returncode != 0))

pl = json.load(open(os.path.join(HERE, "analysis_plan.json")))
pl["equivalence_margin"] = 0.25
json.dump(pl, open(os.path.join(tmp, "edited_plan.json"), "w"), indent=2)
results.append(("analysis plan edited after freeze: scorer refuses",
                score(gen, plan=os.path.join(tmp, "edited_plan.json")).returncode != 0))
c = pd.read_csv(os.path.join(HERE, "comparator_predictions.csv"))
c.loc[0, "ctx_reg"] += 10
c.to_csv(os.path.join(tmp, "edited_comp.csv"), index=False)
results.append(("comparator predictions edited after freeze: scorer refuses",
                score(gen, comp=os.path.join(tmp, "edited_comp.csv")).returncode != 0))
results.append(("cluster-bootstrap regression test passes",
                run([os.path.join("tests", "test_cluster_bootstrap.py")]).returncode == 0))

results.append(("Q1/Q2 inference and bootstrap-t helper tests pass",
                run([os.path.join("tests", "test_inference_guard.py")]).returncode == 0))
k = pd.read_csv(os.path.join(HERE, "scoring_key.csv"))
k.loc[0, "cluster"] = ""
kp = os.path.join(tmp, "blank_unit_key.csv")
k.to_csv(kp, index=False)
em2 = json.load(open(MOCK_EM))
em2["scoring_key_sha256"] = __import__("hashlib").sha256(open(kp, "rb").read()).hexdigest()
emp2 = os.path.join(tmp, "em_blank_unit.json")
json.dump(em2, open(emp2, "w"), indent=2)
bu = score(gen, key=kp, em=emp2)
results.append(("blank analysis-unit ID: scorer refuses", bu.returncode != 0 and "analysis unit" in (bu.stdout + bu.stderr)))
em3 = json.load(open(MOCK_EM))
em3["prompts_sha256"] = "0" * 64
emp3 = os.path.join(tmp, "em_bad_prompts.json")
json.dump(em3, open(emp3, "w"), indent=2)
bp = score(gen, em=emp3)
results.append(("prompts differ from the frozen manifest: scorer refuses", bp.returncode != 0 and "prompts" in (bp.stdout + bp.stderr)))
cl = pd.read_csv(os.path.join(tmp, "s_ceiling.csv")) if os.path.exists(os.path.join(tmp, "s_ceiling.csv")) else None
results.append(("ceiling diagnostic written; IDW never flags an all-neighbors-below day",
                cl is not None and int(cl[(cl.method == "idw") & cl.stratum.str.startswith("all neighbors")].flagged_usg.sum()) == 0))
rc = pd.read_csv(os.path.join(tmp, "s_recovery.csv")) if os.path.exists(os.path.join(tmp, "s_recovery.csv")) else None
results.append(("recovery matrix written; its cells plus unavailable answers add up to every smoke-supported USG+ day",
                rc is not None and len(rc) > 0 and bool((rc[["both_detect", "method_recovers", "method_loses",
                                                           "both_miss", "unavailable_on_smoke_usg"]].sum(axis=1)
                                                         == rc.smoke_usg_days).all())))
alt = os.path.join(tmp, "alt")
os.makedirs(alt, exist_ok=True)
for f_ in ("bootstrap_lib.py", "protocol_lib.py", "validate_v5.py", "design_config.json", "aggregate_lib.py"):  # v12: frozen companions
    shutil.copy(os.path.join(HERE, f_), alt)
open(os.path.join(alt, "10_score.py"), "w").write(open(os.path.join(HERE, "10_score.py")).read() + "\n# edited\n")
ms = run([os.path.join(alt, "10_score.py"), "scoring_key.csv", gen, "prompts.jsonl", os.path.join(tmp, "s2.csv"),
          "--comparator", "comparator_predictions.csv", "--allow-mock"])
results.append(("scorer edited after the freeze: it refuses to score", ms.returncode != 0
                and "changed since the plan was frozen" in (ms.stdout + ms.stderr)))
results.append(("comparator sensitivity is labeled model-selection validation, not an independent test",
                "MODEL-SELECTION validation, not an unbiased test" in
                open(os.path.join(HERE, "14_comparator_sensitivity.py")).read()))


generator_source = open(os.path.join(HERE, "09_generate.py")).read()
results.append(("generator has a fail-closed confirmatory approval and model-snapshot gate",
                "if CONFIRM:" in generator_source and "if a.provider == \"mock\":" in generator_source
                and "differs from the frozen plan" in generator_source
                and "status is not 'approved'" in generator_source))
results.append(("constant design weights leave the known-frame estimate unchanged",
                run([os.path.join("tests", "test_v14_lib.py")]).returncode == 0))
rcv = pd.read_csv(os.path.join(tmp, "s_recovery.csv"))
results.append(("false-alarm bounds bracket the complete-case rate; per-unit table written",
                bool(((rcv.false_alarm_rate_lower <= rcv.false_alarm_rate_complete_case + 1e-12)
                      & (rcv.false_alarm_rate_complete_case <= rcv.false_alarm_rate_upper + 1e-12)).all())
                and os.path.exists(os.path.join(tmp, "s_units.csv"))))

shutil.rmtree(tmp)
for name, passed in results:
    print(("PASS  " if passed else "FAIL  ") + name)
print(f"\n{sum(p for _, p in results)}/{len(results)} checks passed")
sys.exit(0 if all(p for _, p in results) else 1)
