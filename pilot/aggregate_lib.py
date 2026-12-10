"""v18: one parser and one repeat rule, shared by the scorer (10_score.py) and the theme-dataset
exporter (22_ai_dataset_summary.py), so the submitted AI dataset reproduces the analysis exactly.

Frozen rule (analysis plan, v9 onward): a target x condition estimate is AVAILABLE only when at least
two of the repeats parse to a finite, non-negative JSON number; its value is the MEDIAN of the valid
repeats (median of two = their mean). Zero or one valid repeat = unavailable (NaN).
"""
import hashlib
import json
import math
import os
import re

import numpy as np

MIN_VALID_REPEATS = 2


def reparse(text):
    """The model's answer as a float, or None: a JSON object with a numeric pm25_ug_m3 >= 0."""
    try:
        v = json.loads(re.search(r"\{.*\}", str(text), re.S).group(0))["pm25_ug_m3"]
        if isinstance(v, bool) or not isinstance(v, (int, float)):  # v12: a JSON number, not true or "35"
            return None
        v = float(v)
        return v if math.isfinite(v) and v >= 0 else None
    except Exception:
        return None


def repeat_estimate(values):
    """Official site-day estimate from one target x condition's repeat answers (None/NaN = invalid)."""
    v = [float(x) for x in values if x is not None and np.isfinite(float(x))]
    return float(np.median(v)) if len(v) >= MIN_VALID_REPEATS else np.nan


# ---------- v18.1 (consolidated Dec 7 audit): one frozen-plan check for scorer and exporter ----------
SYNTHETIC_ID_PREFIXES = ("fixture_",)
LIVE_TRANSPORT = "live_https"


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def plan_repeats(plan):
    return plan.get("repeats") or (plan.get("generation") or {}).get("repeats")


FROZEN_GENERATION_KEYS = ("provider", "model", "temperature", "max_tokens", "order_seed", "effort", "thinking", "api_version", "max_attempts", "retry_policy_version", "retry_policy_sha256", "model_config_sha256")


def frozen_run_problems(plan, man, approval_path=None, require_approved_confirmatory=False):
    """Validate every generation setting against the frozen plan.

    This is shared by the scorer and exporter. A confirmatory plan must freeze every
    generation setting and the generator hash; the run manifest is never its own authority.
    """
    p = []
    gen = plan.get("generation") or {}
    confirmatory = plan.get("mode") == "confirmatory"
    pr = plan_repeats(plan)
    if pr is None or isinstance(pr, bool) or not isinstance(pr, int) or pr < 1:
        p.append("the frozen plan states no valid repeat count")
    elif man.get("repeats") != pr:
        p.append(f"run used {man.get('repeats')} repeats; the frozen plan requires {pr}")

    for key in FROZEN_GENERATION_KEYS:
        expected = gen.get(key)
        if expected is None:
            if confirmatory:
                p.append(f"confirmatory plan does not freeze generation.{key}")
        elif man.get(key) != expected:
            p.append(f"run {key} {man.get(key)!r} differs from the frozen plan's {expected!r}")

    generator_sha = gen.get("generator_sha256")
    if generator_sha is None:
        if confirmatory:
            p.append("confirmatory plan does not freeze generation.generator_sha256")
    elif man.get("script_sha256") != generator_sha:
        p.append("run generator script_sha256 differs from the frozen plan's generator_sha256")

    retry_sha = gen.get("retry_policy_sha256")
    if retry_sha is not None:
        retry_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retry_policy.py")
        if not os.path.exists(retry_path) or _sha(retry_path) != retry_sha:
            p.append("local retry_policy.py differs from the retry policy frozen in the analysis plan")

    model_config_sha = gen.get("model_config_sha256")
    if model_config_sha is None:
        if confirmatory:
            p.append("confirmatory plan does not freeze generation.model_config_sha256")
    else:
        model_config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_config.py")
        if not os.path.exists(model_config_path) or _sha(model_config_path) != model_config_sha:
            p.append("local model_config.py differs from the model configuration frozen in the analysis plan")

    if require_approved_confirmatory:
        if not confirmatory:
            p.append(f"plan mode is {plan.get('mode')!r}; a competition export needs the approved confirmatory plan")
        appr = plan.get("approval") or {}
        if appr.get("status") != "approved":
            p.append("plan approval status is not 'approved' (PROTOCOL_APPROVAL.md, dated by both partners)")
        if not approval_path or not os.path.exists(approval_path) or appr.get("record_sha256") != _sha(approval_path):
            p.append("approval record missing or changed since the freeze")
    return p

def provenance_problems(g):
    """Reasons generation rows cannot be research data: mock provider, synthetic or patched transport,
    fixture request IDs, or no transport record (rows generated before v18.1)."""
    p = []
    if "is_mock" in g and g.is_mock.astype(str).str.lower().isin(["true", "1"]).any():
        p.append("mock rows present")
    if "transport" not in g:
        p.append("rows carry no transport provenance (generated before v18.1)")
    elif (g.transport.astype(str) != LIVE_TRANSPORT).any():
        p.append(f"rows came through a non-live transport: {sorted(set(g.transport.astype(str)) - {LIVE_TRANSPORT})}")
    if "request_id" in g and g.request_id.astype(str).str.startswith(SYNTHETIC_ID_PREFIXES).any():
        p.append("synthetic fixture request IDs present")
    return p
