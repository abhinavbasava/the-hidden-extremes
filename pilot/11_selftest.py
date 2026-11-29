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
import tempfile

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
gen = os.path.join(tmp, "gen.csv")


def run(args):
    return subprocess.run([sys.executable, "-I", *args], cwd=HERE, capture_output=True, text=True)


def score(path, mock=True, key="scoring_key.csv", plan="analysis_plan.json", comp="comparator_predictions.csv",
          em="evaluation_manifest.json"):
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
results = []
ok_s, ok_v = score(gen), validate(gen)
results.append(("clean mock run is accepted (scored with the frozen comparator)",
                ok_s.returncode == 0 and ok_v.returncode == 0 and "PRIMARY VERDICT:" in ok_s.stdout
                and "KEY arm_b - ctx_reg" in ok_s.stdout))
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

pl = json.load(open(os.path.join(HERE, "analysis_plan.json")))
pl["inference"]["guard"]["min_units"] = 5
pl["inference"]["guard"]["min_discordant_units"] = 1
lowp = os.path.join(tmp, "low_min_plan.json")
json.dump(pl, open(lowp, "w"), indent=2)
em = json.load(open(os.path.join(HERE, "evaluation_manifest.json")))
em["analysis_plan_sha256"] = __import__("hashlib").sha256(open(lowp, "rb").read()).hexdigest()
emp = os.path.join(tmp, "em_low_min.json")
json.dump(em, open(emp, "w"), indent=2)
g = score(gen, plan=lowp, em=emp)
results.append(("guard lifts under a re-frozen plan: Q1 and Q2 at both bounds, t method",
                g.returncode == 0 and "Q1 difference" in g.stdout and "+/-5 points" in g.stdout
                and "+/-9 points" in g.stdout and "method: unit_t" in g.stdout))
if g.returncode != 0 or "Q1 difference" not in g.stdout:
    print(g.stdout[-1500:], g.stderr[-800:])
k = pd.read_csv(os.path.join(HERE, "scoring_key.csv"))
k.loc[0, "cluster"] = ""
kp = os.path.join(tmp, "blank_unit_key.csv")
k.to_csv(kp, index=False)
em2 = json.load(open(os.path.join(HERE, "evaluation_manifest.json")))
em2["scoring_key_sha256"] = __import__("hashlib").sha256(open(kp, "rb").read()).hexdigest()
emp2 = os.path.join(tmp, "em_blank_unit.json")
json.dump(em2, open(emp2, "w"), indent=2)
bu = score(gen, key=kp, em=emp2)
results.append(("blank analysis-unit ID: scorer refuses", bu.returncode != 0 and "analysis unit" in (bu.stdout + bu.stderr)))
em3 = json.load(open(os.path.join(HERE, "evaluation_manifest.json")))
em3["prompts_sha256"] = "0" * 64
emp3 = os.path.join(tmp, "em_bad_prompts.json")
json.dump(em3, open(emp3, "w"), indent=2)
bp = score(gen, em=emp3)
results.append(("prompts differ from the frozen manifest: scorer refuses", bp.returncode != 0 and "prompts" in (bp.stdout + bp.stderr)))
results.append(("inference-guard unit tests pass", run([os.path.join("tests", "test_inference_guard.py")]).returncode == 0))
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
for f_ in ("bootstrap_lib.py", "protocol_lib.py", "validate_v5.py", "design_config.json"):  # v12: frozen companions
    shutil.copy(os.path.join(HERE, f_), alt)
open(os.path.join(alt, "10_score.py"), "w").write(open(os.path.join(HERE, "10_score.py")).read() + "\n# edited\n")
ms = run([os.path.join(alt, "10_score.py"), "scoring_key.csv", gen, "prompts.jsonl", os.path.join(tmp, "s2.csv"),
          "--comparator", "comparator_predictions.csv", "--allow-mock"])
results.append(("scorer edited after the freeze: it refuses to score", ms.returncode != 0
                and "changed since the plan was frozen" in (ms.stdout + ms.stderr)))
results.append(("frozen comparator predictions rebuild from comparator_training.csv",
                run(["14_comparator_sensitivity.py", "comparator_training.csv", "pilot_inputs.csv",
                     "--out", os.path.join(tmp, "sens.csv")]).returncode == 0))


def refrozen(edit, name):
    """Copy the plan, apply edit, and re-hash it into a copy of the evaluation manifest."""
    pl_ = json.load(open(os.path.join(HERE, "analysis_plan.json")))
    edit(pl_)
    pp = os.path.join(tmp, f"{name}_plan.json")
    json.dump(pl_, open(pp, "w"), indent=2)
    em_ = json.load(open(os.path.join(HERE, "evaluation_manifest.json")))
    em_["analysis_plan_sha256"] = __import__("hashlib").sha256(open(pp, "rb").read()).hexdigest()
    ep_ = os.path.join(tmp, f"{name}_em.json")
    json.dump(em_, open(ep_, "w"), indent=2)
    return pp, ep_


def confirm(pl_):
    pl_["mode"] = "confirmatory"
    pl_["generation"].update({"provider": "anthropic", "model": "claude-test-20260101", "temperature": 1.0,
                              "max_tokens": 200, "order_seed": 2026})


pp, ep_ = refrozen(confirm, "confirm")
g1 = run(["09_generate.py", "prompts.jsonl", "pilot_inputs.csv", os.path.join(tmp, "c1.csv"), "--provider", "mock",
          "--model", "mock", "--plan", pp, "--eval-manifest", ep_])
results.append(("generator refuses an unapproved confirmatory plan before any request",
                g1.returncode != 0 and "not 'approved'" in (g1.stdout + g1.stderr)
                and not os.path.exists(os.path.join(tmp, "c1.csv"))))
pp2, ep2 = refrozen(lambda p_: p_["generation"].update({"model": "claude-test-20260101"}), "fixed_model")
g2 = run(["09_generate.py", "prompts.jsonl", "pilot_inputs.csv", os.path.join(tmp, "c2.csv"), "--provider", "mock",
          "--model", "mock", "--plan", pp2, "--eval-manifest", ep2])
results.append(("generator refuses a model the frozen plan does not name",
                g2.returncode != 0 and "differs from the frozen plan" in (g2.stdout + g2.stderr)))


def approved(pl_):
    confirm(pl_)
    pl_["approval"]["status"] = "approved"


pp3, ep3 = refrozen(approved, "approved")
nc = run(["10_score.py", "scoring_key.csv", gen, "prompts.jsonl", os.path.join(tmp, "s3.csv"), "--plan", pp3,
          "--eval-manifest", ep3, "--allow-mock"])
results.append(("scorer refuses confirmatory scoring without the comparator",
                nc.returncode != 0 and "requires --comparator" in (nc.stdout + nc.stderr)))
kw = pd.read_csv(os.path.join(HERE, "scoring_key.csv")).assign(design_weight=2.0)
kwp = os.path.join(tmp, "weighted_key.csv")
kw.to_csv(kwp, index=False)
emw = json.load(open(emp))  # the low-minimum plan, so the guard lifts and the estimate prints
emw["scoring_key_sha256"] = __import__("hashlib").sha256(open(kwp, "rb").read()).hexdigest()
empw = os.path.join(tmp, "em_weighted.json")
json.dump(emw, open(empw, "w"), indent=2)
gw = score(gen, key=kwp, plan=lowp, em=empw)
est = lambda out: [ln for ln in out.splitlines() if ln.startswith("Primary estimand")]  # noqa: E731
results.append(("constant design weights leave the primary estimate unchanged",
                gw.returncode == 0 and est(gw.stdout) and est(gw.stdout)[0].split(" over ")[0]
                == est(g.stdout)[0].split(" over ")[0]))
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
