"""Step 9: send every prompt to the AI model and log everything.

Reads only prompts.jsonl and pilot_inputs.csv. It never sees truth.

Each prompt goes in its own fresh request (no chat history). Every response is
saved raw, then parsed. A response that does not parse stays in the file with
parse_ok = False and is never silently retried: a model that fails to answer is
itself a result. A request that gets NO response after 3 network tries stops
the run so it can be resumed later; nothing fake is written for it.

Run manifest: the first run writes <out>.manifest.json (provider, model,
settings, SHA-256 of the prompts file, the inputs file and this script). A resumed run must
match it exactly, or the script refuses. Mock and real rows can never mix.

Per record it logs: requested and returned model, provider request ID, stop
reason, input/output tokens, number of attempts, full prompt SHA-256 and UTC
timestamp. API keys come from environment variables and are never written.

Providers:
  anthropic  needs ANTHROPIC_API_KEY
  openai     needs OPENAI_API_KEY
  mock       NO AI. Returns neighbor IDW plus noise to test the code. Rows carry
             is_mock = True and 10_score.py refuses them unless --allow-mock.

Frozen-plan binding (v11, after the ChatGPT v10 audit). With --plan (default
analysis_plan.json beside this script) the generator checks, BEFORE any request:
  - prompts and inputs match the frozen evaluation manifest
  - every generation setting the plan fixes (provider, model, temperature,
    max_tokens, repeats, order_seed, and in v13 effort and thinking) matches this command
  - v13: only text blocks count as the answer; thinking blocks are ignored, and
    stop_reason is kept so the validator can refuse runs cut off by max_tokens
  - confirmatory mode only: the plan fixes every setting, this script's SHA-256
    matches the plan, PROTOCOL_APPROVAL.md says "approved" and still has the
    hash the plan froze, the provider is not mock, and every response's
    returned model equals the requested snapshot (the run stops on a mismatch)
Approval at scoring alone came too late: a confirmatory run could be spent
before anyone noticed it was unapproved.

Usage: python 09_generate.py prompts.jsonl pilot_inputs.csv generations.csv
           --provider anthropic --model <exact model id> --repeats 3 [--temperature 1.0]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("prompts")
ap.add_argument("inputs")
ap.add_argument("out")
ap.add_argument("--provider", required=True, choices=["anthropic", "openai", "mock"])
ap.add_argument("--model", required=True)
ap.add_argument("--repeats", type=int, default=3)
def temp_arg(s):
    return "omit" if str(s).lower() == "omit" else float(s)


# v13: current Claude models (4.6 generation and later, e.g. claude-haiku-5-5) take no temperature and think
# adaptively by default; thinking counts toward max_tokens. "omit" leaves temperature out of the request.
ap.add_argument("--temperature", type=temp_arg, default=1.0, help='a number, or "omit" when the model requires it')
ap.add_argument("--max_tokens", type=int, default=200)
ap.add_argument("--effort", default="default", choices=["default", "low", "medium", "high", "xhigh", "max"],
                help="Anthropic output_config.effort; default = the model's own default (not sent)")
ap.add_argument("--thinking", default="default", choices=["default", "disabled", "adaptive", "between_tools"],
                help="Anthropic thinking mode; default = not sent. Haiku 5.5 accepts disabled at effort high or "
                     "below; Sonnet 5.5 and Opus 5.5 reject disabled and take between_tools instead (v13)")
ap.add_argument("--order-seed", type=int, default=2026)
HERE = os.path.dirname(os.path.abspath(__file__))
ap.add_argument("--plan", default=os.path.join(HERE, "analysis_plan.json"))
ap.add_argument("--eval-manifest", default=os.path.join(HERE, "evaluation_manifest.json"))
ap.add_argument("--approval", default=os.path.join(HERE, "..", "PROTOCOL_APPROVAL.md"))
a = ap.parse_args()


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ---------- v11: refuse a run the frozen plan does not allow, before any request ----------
plan = json.load(open(a.plan)) if os.path.exists(a.plan) else {}
CONFIRM = plan.get("mode") == "confirmatory"
refuse = []
if CONFIRM or os.path.exists(a.eval_manifest):
    em = json.load(open(a.eval_manifest)) if os.path.exists(a.eval_manifest) else {}
    for f, k in ((a.prompts, "prompts_sha256"), (a.inputs, "inputs_sha256")):
        if em.get(k) != sha_file(f):
            refuse.append(f"{os.path.basename(f)} does not match the frozen evaluation manifest ({k})")
    if os.path.exists(a.plan) and em.get("analysis_plan_sha256") not in (None, sha_file(a.plan)):
        refuse.append("analysis plan changed since the evaluation manifest froze it")
GEN = plan.get("generation", {})
for key, val in (("provider", a.provider), ("model", a.model), ("temperature", a.temperature),
                 ("max_tokens", a.max_tokens), ("repeats", a.repeats), ("order_seed", a.order_seed),
                 ("effort", a.effort), ("thinking", a.thinking)):
    want = GEN.get(key, plan.get(key) if key == "repeats" else None)
    if want is not None and want != val:
        refuse.append(f"--{key.replace('_', '-')} {val!r} differs from the frozen plan ({want!r})")
    if CONFIRM and want is None:
        refuse.append(f"confirmatory plan does not fix generation.{key}")
_cfg = os.path.join(HERE, "design_config.json")
if os.path.exists(a.eval_manifest):
    _em = json.load(open(a.eval_manifest))
    for _k in ("design_config_sha256", "design_config_frozen_sha256"):
        if _em.get(_k) and (not os.path.exists(_cfg) or _em[_k] != sha_file(_cfg)):
            refuse.append(f"design_config.json changed since {_k} was recorded (v12)")
    if CONFIRM and not _em.get("design_config_sha256"):
        refuse.append("confirmatory inputs carry no design_config_sha256 (rebuild with 07_context.py)")
if CONFIRM:  # v12: the ACTIVE unit and filter must be the confirmatory ones (ChatGPT v11 audit)
    if plan.get("inference", {}).get("analysis_unit") != "family_id" or \
            plan.get("primary_population", {}).get("eligibility_column") != "adjudicated_wildfire":
        refuse.append("confirmatory plan does not activate family_id and adjudicated_wildfire")
    if not os.path.exists(a.eval_manifest) or json.load(open(a.eval_manifest)).get("kind") != "confirmatory":
        refuse.append("inputs were not built from a confirmatory sample (07_context.py)")
if CONFIRM:
    if a.provider == "mock":
        refuse.append("mock provider in a confirmatory run")
    if GEN.get("generator_sha256") != sha_file(__file__):
        refuse.append("this generator script differs from the one the plan froze")
    ap_rec = plan.get("approval", {})
    if ap_rec.get("status") != "approved":
        refuse.append("PROTOCOL_APPROVAL.md status is not 'approved' in the frozen plan")
    if not os.path.exists(a.approval) or ap_rec.get("record_sha256") != sha_file(a.approval):
        refuse.append("PROTOCOL_APPROVAL.md missing or edited since the plan froze it")
if refuse:
    sys.exit("REFUSED before any request:\n  " + "\n  ".join(refuse))


# v13: the Anthropic API version is fixed in code (so the frozen generator hash fixes it too) and recorded.
# 2023-06-01 accepts output_config.effort and thinking; API version 2026-10-21 rejects temperature, top_p and
# top_k outright, so this generator omits them whenever the plan says "omit".
ANTHROPIC_VERSION = "2023-06-01"
# v18.1: transport provenance. "live_https" only when the provider is real and urllib's own urlopen is in place;
# a patched urlopen (tests/e2e/fake_provider.py) or an explicit HIDDEN_EXTREMES_TRANSPORT label marks the rows
# as synthetic, and the competition export refuses them.
import urllib.request as _urlreq  # noqa: E402
TRANSPORT_LABEL = ("mock" if a.provider == "mock"
                   else os.environ.get("HIDDEN_EXTREMES_TRANSPORT")
                   or ("live_https" if getattr(_urlreq.urlopen, "__module__", "") == "urllib.request"
                       else "patched_transport"))
manifest = {"provider": a.provider, "model": a.model, "temperature": a.temperature,
            "max_tokens": a.max_tokens, "repeats": a.repeats, "order_seed": a.order_seed,
            "effort": a.effort, "thinking": a.thinking,
            "api_version": ANTHROPIC_VERSION if a.provider == "anthropic" else None,
            "prompts_sha256": sha_file(a.prompts), "inputs_sha256": sha_file(a.inputs),
            "script_sha256": sha_file(__file__),
            "is_mock": a.provider == "mock", "transport": TRANSPORT_LABEL}
mpath = a.out + ".manifest.json"
if os.path.exists(a.out) and not os.path.exists(mpath):
    sys.exit(f"REFUSED: {a.out} exists with no manifest. Start a new output file.")
if os.path.exists(mpath):
    old = json.load(open(mpath))
    diff = {k: (old.get(k), v) for k, v in manifest.items()
            if old.get(k, {"effort": "default", "thinking": "default", "api_version": v}.get(k)) != v}
    if diff:
        sys.exit(f"REFUSED: settings differ from the existing run: {diff}. Use a new output file.")
else:
    json.dump({**manifest, "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")},
              open(mpath, "w"), indent=2)


def post(url, headers, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), {**headers, "content-type": "application/json"})
    for attempt in range(1, 4):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=120).read()), attempt
        except Exception as e:
            err = e
            time.sleep(5 * attempt)
    sys.exit(f"STOPPED: no response after 3 tries ({err}). Rerun the same command to resume.")


def call(prompt, inp, rng):
    if a.provider == "anthropic":
        body = {"model": a.model, "max_tokens": a.max_tokens, "messages": [{"role": "user", "content": prompt}]}
        if a.temperature != "omit":
            body["temperature"] = a.temperature
        if a.effort != "default":
            body["output_config"] = {"effort": a.effort}
        if a.thinking != "default":
            body["thinking"] = {"type": a.thinking}
        r, n = post("https://api.anthropic.com/v1/messages",
                    {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": ANTHROPIC_VERSION},
                    body)
        return {"raw_response": "".join(b.get("text", "") for b in r.get("content", []) if b.get("type", "text") == "text"),
                "returned_model": r.get("model"), "request_id": r.get("id"), "stop_reason": r.get("stop_reason"),
                "input_tokens": r.get("usage", {}).get("input_tokens"),
                "output_tokens": r.get("usage", {}).get("output_tokens"), "attempts": n}
    if a.provider == "openai":
        r, n = post("https://api.openai.com/v1/chat/completions",
                    {"authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                    {"model": a.model, "max_completion_tokens": a.max_tokens,
                     **({} if a.temperature == "omit" else {"temperature": a.temperature}),
                     "messages": [{"role": "user", "content": prompt}]})
        ch = r["choices"][0]
        return {"raw_response": ch["message"].get("content") or "", "returned_model": r.get("model"),
                "request_id": r.get("id"), "stop_reason": ch.get("finish_reason"),
                "input_tokens": r.get("usage", {}).get("prompt_tokens"),
                "output_tokens": r.get("usage", {}).get("completion_tokens"), "attempts": n}
    # mock: arm_a gets a flat guess; the other arms follow the neighbor IDW from the inputs
    nb = json.loads(inp.context_json)["neighbors"]
    d, v = np.array([n["km"] for n in nb]), np.array([n["pm25"] for n in nb])
    base = 12.0 if "Information available" not in prompt else float(np.sum(v / d ** 2) / np.sum(1 / d ** 2))
    return {"raw_response": json.dumps({"pm25_ug_m3": round(base * float(rng.lognormal(0, 0.35)), 1)}),
            "returned_model": "mock", "request_id": None, "stop_reason": "mock",
            "input_tokens": None, "output_tokens": None, "attempts": 1}


def parse(text):
    try:
        v = json.loads(re.search(r"\{.*\}", text, re.S).group(0))["pm25_ug_m3"]
        if isinstance(v, bool) or not isinstance(v, (int, float)):  # v12: a JSON number, not true or "35"
            return None, False
        v = float(v)
        return (v, True) if np.isfinite(v) and v >= 0 else (None, False)
    except Exception:
        return None, False


inputs = pd.read_csv(a.inputs).set_index("target_id")
prompts = [json.loads(line) for line in open(a.prompts)]
rng = np.random.default_rng(7)
done = set()
if os.path.exists(a.out):
    prev = pd.read_csv(a.out)
    done = set(zip(prev.target_id, prev.generation_condition, prev["repeat"]))

buf = []


def flush():
    global buf
    if buf:
        pd.DataFrame(buf).to_csv(a.out, mode="a", header=not os.path.exists(a.out), index=False)
        buf = []


# Randomized request order (fixed by --order-seed, recorded in the manifest), so
# conditions and repeats are interleaved over the run and any drift in the
# provider's service during the run cannot line up with one condition.
jobs = [(rep, p) for rep in range(1, a.repeats + 1) for p in prompts]
order = np.random.default_rng(a.order_seed).permutation(len(jobs))
try:
    for pos, idx in enumerate(order):
        rep, p = jobs[idx]
        if (p["target_id"], p["generation_condition"], rep) in done:
            continue
        inp = inputs.loc[p["target_id"]]
        res = call(p["prompt"], inp, rng)
        if CONFIRM and str(res["returned_model"]) != a.model:
            flush()
            sys.exit(f"STOPPED: provider returned model {res['returned_model']!r}, not the frozen snapshot "
                     f"{a.model!r}. Nothing was written for this request.")
        v, ok = parse(res["raw_response"])
        buf.append({"record_id": f"{p['target_id']}_{p['generation_condition']}_r{rep}",
                    "target_id": p["target_id"], "site": inp.site, "site_name": inp.site_name,
                    "state": inp.state, "region": inp.region, "lat": inp.lat, "lon": inp.lon,
                    "date": inp.date, "generation_condition": p["generation_condition"], "repeat": rep,
                    "request_index": pos,
                    "ai_pm25_ug_m3": v, "parse_ok": ok, **res,
                    "provider": a.provider, "requested_model": a.model, "temperature": a.temperature,
                    "max_tokens": a.max_tokens, "effort": a.effort, "thinking": a.thinking,
                    "prompt_sha256": p["prompt_sha256"],
                    "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "is_mock": a.provider == "mock", "transport": TRANSPORT_LABEL})
        if len(buf) >= 25:
            flush()
finally:
    flush()

g = pd.read_csv(a.out)
print(len(g), "records |", int((~g.parse_ok).sum()), "failed to parse |",
      "returned models:", g.returned_model.value_counts().to_dict())
