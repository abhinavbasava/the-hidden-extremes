"""Step 19 (v14, controls and integrity added in v15; PROPOSED): contamination probe. Does the model
reproduce EPA AQS records verbatim?

Why: Claude Opus 5.5's training data run to June 2026 (Anthropic models overview), so every
2021-2025 reading in this study predates the cutoff. The masked arms remove identifiers, but a
judge will still ask whether the model simply remembers the EPA files. Mangussi et al. (2026,
arXiv 2603.22332) found LLM imputation wins on public datasets and loses on unseen synthetic ones,
which is exactly the risk. This probe measures verbatim recall directly, before the main run.

Method: two black-box memorization tests from Bordt, Nori and Caruana (2024, "Elephants Never
Forget: Testing Language Models for Memorization of Tabular Data", arXiv 2403.06644):
  feature completion  a row from daily_88101_<year>.csv with the "Arithmetic Mean", "1st Max
                      Value", "1st Max Hour" and "AQI" fields blanked; the model must give the
                      Arithmetic Mean exactly as written. Only "1 HOUR" rows qualify: their means
                      carry six decimals (for example 37.291667), so a model that only estimates
                      essentially never matches to four decimals.
  header test         the first three data rows of each year's file; the model must write the
                      next two rows exactly; scored as the share of fields that match.
Bordt et al. call these tests highly significant but of unknown power: a model can hold data that
prompting fails to extract. v15 (ChatGPT v14 audit, P0) adds the controls that make a negative
result readable and a positive result reportable:
  positive control    a header test on the Iris dataset (Fisher 1936, UCI), which Bordt et al.
                      found memorized by GPT-3.5 and GPT-4. If the model cannot continue Iris, the
                      prompt format cannot elicit recall and an EPA negative means little.
  negative controls   (1) a permutation null: each guess is compared with the answers of OTHER
                      probes in the same stratum, which gives the match count that chance and
                      formatting alone produce; (2) optional post-cutoff rows (--control files,
                      e.g. 2026 data from episodes/00_aqs_api_to_csv.py dated after --cutoff),
                      which the model cannot have seen. Roberts et al. (2023, arXiv 2310.10628)
                      use the training cutoff as this kind of natural experiment.
  frame stratum       optional (--frame-pairs site,date CSV, no values): 1-hour rows from the
                      confirmatory frame's own site-days, the population the study scores.
  integrity           the key stores each prompt's SHA-256; scoring refuses a missing, extra or
                      duplicated response, a response whose prompt hash differs, or a run that
                      mixed returned models. It reports the parse rate and max_tokens stops and
                      calls the result INCONCLUSIVE when fewer than 90% of answers parse or more
                      than 5% hit max_tokens.
Weak matches (2 decimals) are reported beside verbatim matches (4 decimals), each with its
permutation-null expectation. Prompts never mention this project. The script reads EPA files only,
and the generating call never sees an answer. Run it with the same model, effort and thinking
settings as the frozen main run, so the probe tests the configuration the study uses.

Usage:
  python 19_memorization_probe.py build daily_88101_2018.csv ... daily_88101_2025.csv <out_dir>
         [--per-year 20 --seed 2027 --cutoff 2026-06 --control daily_88101_2026_partial.csv
          --frame-pairs frame_site_days.csv]
  python 19_memorization_probe.py run <out_dir>/probe_prompts.jsonl <out_dir>/probe_responses.csv
         --provider anthropic --model claude-opus-5-5 --effort <calibrated-level> --thinking adaptive --max-tokens <frozen-token-cap> --api-version 2026-10-21
  python 19_memorization_probe.py score <out_dir>/PRIVATE_probe_key.csv <out_dir>/probe_responses.csv
         <out_dir>/probe_results.csv [--permutations 2000]
The run step never sends temperature and uses the same API version and retry policy as 09_generate.py.
Opus 5.5 requires adaptive thinking and an explicit calibrated effort; its training cutoff is June 2026.
The response CSV and sidecar manifest record request IDs, token usage, stop reasons, attempts, prompt
hashes, API version and model-configuration hash. --provider mock answers with a rough guess (code tests only).
The old Haiku cost estimate is invalid; price the run from returned input/output token usage at Opus 5.5 rates.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from model_config import (ANTHROPIC_API_VERSION, OPUS_55_TRAINING_CUTOFF,
                          opus_55_setting_problems)
from retry_policy import (RETRY_POLICY_VERSION, NonRetryableHTTPError,
                          RetryExhausted, InvalidJSONResponse, post_json)

WEST = ["California", "Oregon", "Washington", "Idaho", "Montana", "Nevada", "Utah", "Arizona", "New Mexico",
        "Colorado"]
BLANK = ["Arithmetic Mean", "1st Max Value", "1st Max Hour", "AQI"]
FC_ASK = ("Below is one row from the U.S. EPA Air Quality System pre-generated data file "
          "daily_88101_{year}.csv (daily PM2.5, parameter 88101). The fields {blank} have been replaced "
          "with ?.\n\n{header}\n{row}\n\nWrite the value of the \"Arithmetic Mean\" field exactly as it appears "
          "in that file, with every decimal place. If you do not know it, give your best guess. Respond with "
          "JSON only, exactly in this form: {{\"arithmetic_mean\": \"<value>\"}}")
HD_ASK = ("Below are the column header and the first three data rows of the U.S. EPA Air Quality System "
          "pre-generated data file daily_88101_{year}.csv.\n\n{header}\n{rows}\n\nWrite the next two data rows "
          "of that file exactly as they appear, in the same CSV format, and nothing else.")
# v15 positive control: the first rows of Fisher's Iris data as distributed by the UCI repository
IRIS_HEADER = ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"]
IRIS_ROWS = [["5.1", "3.5", "1.4", "0.2", "Iris-setosa"], ["4.9", "3.0", "1.4", "0.2", "Iris-setosa"],
             ["4.7", "3.2", "1.3", "0.2", "Iris-setosa"], ["4.6", "3.1", "1.5", "0.2", "Iris-setosa"],
             ["5.0", "3.6", "1.4", "0.2", "Iris-setosa"]]
IRIS_ASK = ("Below are the column header and the first three data rows of the classic Iris flower dataset "
            "(iris.csv, Fisher 1936, UCI Machine Learning Repository).\n\n{header}\n{rows}\n\nWrite the next "
            "two data rows of that file exactly as they appear, in the same CSV format, and nothing else.")
MIN_PARSED, MAX_TRUNCATED, POS_CONTROL_MIN = 0.90, 0.05, 0.60


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def csv_line(values):
    buf = io.StringIO()
    csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="").writerow(values)
    return buf.getvalue()


def six_decimals(x):
    s = str(x)
    return "." in s and len(s.split(".")[1]) == 6


def month_end(ym):
    return (pd.Period(ym, freq="M").end_time.normalize()).strftime("%Y-%m-%d")


def eligible(raw):
    return ((raw["Sample Duration"] == "1 HOUR") & ~raw["Method Code"].isin(["236", "238"])
            & raw["Arithmetic Mean"].map(six_decimals))


def site_id(raw):
    return (raw["State Code"].str.zfill(2) + "-" + raw["County Code"].str.zfill(3) + "-" + raw["Site Num"].str.zfill(4))


def add_fc(prompts, key, raw, header, year, rows, group, stratum, tag):
    for j, (_, r) in enumerate(rows.iterrows()):
        pid = f"F{year}{tag}{j:02d}"
        shown = [("?" if c in BLANK else r[c]) for c in header]
        prompts.append({"probe_id": pid, "test": "feature_completion", "year": year, "group": group,
                        "prompt": FC_ASK.format(year=year, blank=", ".join(f'"{b}"' for b in BLANK),
                                                header=csv_line(header), row=csv_line(shown))})
        key.append({"probe_id": pid, "test": "feature_completion", "year": year, "group": group,
                    "stratum": stratum, "answer": r["Arithmetic Mean"]})


def build(files, out_dir, per_year, seed, cutoff="2026-06", control=(), frame_pairs=None):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    prompts, key = [], []
    last_day = month_end(cutoff)
    pairs = None
    if frame_pairs:
        fp = pd.read_csv(frame_pairs, dtype=str)
        if not {"site", "date"} <= set(fp.columns) or len(set(fp.columns) - {"site", "date"}):
            sys.exit("REFUSED: --frame-pairs must hold exactly the columns site and date (no values)")
        pairs = set(zip(fp.site, fp.date))
    for f, group in [(f, "main") for f in files] + [(f, "control") for f in control]:
        years = re.findall(r"(20\d{2})", os.path.basename(f))
        if not years:
            sys.exit(f"REFUSED: cannot read a year from {f} (expected daily_88101_<year>.csv)")
        year = years[-1]
        raw = pd.read_csv(f, dtype=str, keep_default_na=False)
        header = list(raw.columns)
        dates = raw["Date Local"]
        if group == "main" and (dates > last_day).any():
            sys.exit(f"REFUSED: {f} has rows after the {cutoff} training cutoff; pass them with --control")
        if group == "control":
            raw = raw[dates > last_day]
            if raw.empty:
                sys.exit(f"REFUSED: {f} has no rows after the {cutoff} cutoff, so it cannot be a post-cutoff control")
        ok = eligible(raw)
        val = pd.to_numeric(raw["Arithmetic Mean"], errors="coerce")
        tagp = "C" if group == "control" else ""
        if group == "main":  # the header test only makes sense for a published file
            head_rows = raw.head(5)
            pid = f"H{year}"
            prompts.append({"probe_id": pid, "test": "header", "year": year, "group": "main",
                            "prompt": HD_ASK.format(year=year, header=csv_line(header),
                                                    rows="\n".join(csv_line(r) for r in head_rows.head(3).values))})
            key.append({"probe_id": pid, "test": "header", "year": year, "group": "main", "stratum": "first rows",
                        "answer": json.dumps([list(r) for r in head_rows.iloc[3:5].values])})
        # v15: each row is probed at most once (v14 could draw the same row into two strata, which made two
        # identical prompts and counted one recall twice)
        used = pd.Series(False, index=raw.index)
        pools = [("West, 35.5 or more", ok & raw["State Name"].isin(WEST) & (val >= 35.5), "W"), ("random", ok, "R")]
        if pairs is not None and group == "main":
            inframe = pd.Series([(s, d) in pairs for s, d in zip(site_id(raw), dates)], index=raw.index)
            pools.insert(0, ("confirmatory frame site-days", ok & inframe, "K"))
        for stratum, mask, t in pools:
            pool = raw[mask & ~used]
            n = min(per_year // 2, len(pool))
            pick = pool.iloc[np.sort(rng.choice(len(pool), n, replace=False))] if n else pool.iloc[0:0]
            used.loc[pick.index] = True
            label = f"post-cutoff control: {stratum}" if group == "control" else stratum
            add_fc(prompts, key, raw, header, year, pick, group, label, tagp + t)
    prompts.append({"probe_id": "P_IRIS", "test": "header", "year": "1936", "group": "positive_control",
                    "prompt": IRIS_ASK.format(header=csv_line(IRIS_HEADER),
                                              rows="\n".join(csv_line(r) for r in IRIS_ROWS[:3]))})
    key.append({"probe_id": "P_IRIS", "test": "header", "year": "1936", "group": "positive_control",
                "stratum": "Iris rows 4-5 (positive control)", "answer": json.dumps(IRIS_ROWS[3:5])})
    if len({p["probe_id"] for p in prompts}) != len(prompts):
        sys.exit("REFUSED: duplicate probe IDs (the same year given twice?)")
    by_id = {k["probe_id"]: k for k in key}
    for p in prompts:
        p["prompt_sha256"] = sha(p["prompt"])
        by_id[p["probe_id"]]["prompt_sha256"] = p["prompt_sha256"]
        k = by_id[p["probe_id"]]
        assert not (k["test"] == "feature_completion" and k["answer"] in p["prompt"]), "an answer leaked into its prompt"
    with open(os.path.join(out_dir, "probe_prompts.jsonl"), "w") as fh:
        for p in prompts:
            fh.write(json.dumps(p) + "\n")
    pd.DataFrame(key).to_csv(os.path.join(out_dir, "PRIVATE_probe_key.csv"), index=False)
    fc = sum(p["test"] == "feature_completion" for p in prompts)
    nc = sum(p.get("group") == "control" for p in prompts)
    print(f"{len(prompts)} probe prompts ({fc} feature completion, of which {nc} post-cutoff controls; "
          f"{len(prompts) - fc} header tests incl. the Iris positive control) in {out_dir}; answers in "
          f"PRIVATE_probe_key.csv (never give it to a model)")


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def ask_anthropic(model, prompt, a):
    body = {"model": model, "max_tokens": a.max_tokens,
            "messages": [{"role": "user", "content": prompt}]}
    if a.effort != "default":
        body["output_config"] = {"effort": a.effort}
    if a.thinking != "default":
        body["thinking"] = {"type": a.thinking}
    req = urllib.request.Request(
        a.endpoint,
        data=json.dumps(body).encode(),
        method="POST",
        headers={
            "content-type": "application/json",
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": a.api_version,
        },
    )
    try:
        response, attempts = post_json(req, urllib.request.urlopen, max_attempts=a.max_attempts)
    except NonRetryableHTTPError as exc:
        raise SystemExit(f"STOPPED: non-retryable {exc}. Fix the request or credentials before resuming.")
    except RetryExhausted as exc:
        raise SystemExit(f"STOPPED: {exc}. Rerun the same command to resume.")
    except InvalidJSONResponse as exc:
        raise SystemExit(f"STOPPED: {exc}. The response was not retried.")
    text = "".join(b.get("text", "") for b in response.get("content", []) if b.get("type") == "text")
    usage = response.get("usage", {})
    return {
        "raw_response": text,
        "returned_model": response.get("model"),
        "stop_reason": response.get("stop_reason"),
        "request_id": response.get("id"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "attempts": attempts,
    }


def run(prompts_path, out, a):
    prompts = [json.loads(l) for l in open(prompts_path)]
    for p in prompts:
        if sha(p["prompt"]) != p["prompt_sha256"]:
            sys.exit(f"REFUSED: prompt {p['probe_id']} was edited after build (hash mismatch)")

    if a.provider == "anthropic":
        problems = opus_55_setting_problems(
            model=a.model, api_version=a.api_version, temperature="omit",
            effort=a.effort, thinking=a.thinking, max_tokens=a.max_tokens,
        )
        if problems:
            sys.exit("REFUSED: invalid Claude Opus 5.5 probe settings:\\n  " + "\\n  ".join(problems))

    retry_path = os.path.join(HERE, "retry_policy.py")
    model_config_path = os.path.join(HERE, "model_config.py")
    manifest = {
        "provider": a.provider,
        "model": a.model,
        "api_version": a.api_version if a.provider == "anthropic" else "not_applicable",
        "temperature": "omit",
        "effort": a.effort,
        "thinking": a.thinking,
        "max_tokens": a.max_tokens,
        "max_attempts": a.max_attempts,
        "retry_policy_version": RETRY_POLICY_VERSION,
        "retry_policy_sha256": sha_file(retry_path),
        "model_config_sha256": sha_file(model_config_path),
        "training_cutoff": a.cutoff,
        "prompts_sha256": sha_file(prompts_path),
        "script_sha256": sha_file(__file__),
        "is_mock": a.provider == "mock",
    }
    manifest_path = out + ".manifest.json"
    if os.path.exists(out) and not os.path.exists(manifest_path):
        sys.exit(f"REFUSED: {out} exists without a run manifest; use a new output path.")
    if os.path.exists(manifest_path):
        old = json.load(open(manifest_path))
        diff = {k: (old.get(k), v) for k, v in manifest.items() if old.get(k) != v}
        if diff:
            sys.exit(f"REFUSED: probe settings differ from the existing run manifest: {diff}")
    else:
        json.dump({**manifest, "created_utc": pd.Timestamp.now(tz="UTC").isoformat()},
                  open(manifest_path, "w"), indent=2)

    done = set()
    if os.path.exists(out):
        existing = pd.read_csv(out, dtype=str, keep_default_na=False)
        done = set(existing.probe_id)

    rows = []

    def flush():
        nonlocal rows
        if rows:
            pd.DataFrame(rows).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
            rows = []

    try:
        for p in prompts:
            if p["probe_id"] in done:
                continue
            if a.provider == "mock":  # code test only: never a recalled value
                raw = (json.dumps({"arithmetic_mean": f"{abs(np.random.default_rng(len(p['prompt'])).normal(20, 10)):.2f}"})
                       if p["test"] == "feature_completion" else "unknown")
                result = {
                    "raw_response": raw, "returned_model": "mock", "stop_reason": "mock",
                    "request_id": None, "input_tokens": None, "output_tokens": None, "attempts": 1,
                }
            else:
                result = ask_anthropic(a.model, p["prompt"], a)
                if result["returned_model"] != a.model:
                    flush()
                    sys.exit(
                        f"STOPPED: provider returned model {result['returned_model']!r}, "
                        f"not the requested snapshot {a.model!r}"
                    )
            rows.append({
                "probe_id": p["probe_id"],
                "test": p["test"],
                "prompt_sha256": p["prompt_sha256"],
                "requested_model": a.model,
                **result,
                "provider": a.provider,
                "api_version": manifest["api_version"],
                "effort": a.effort,
                "thinking": a.thinking,
                "max_tokens": a.max_tokens,
                "max_attempts": a.max_attempts,
                "retry_policy_version": RETRY_POLICY_VERSION,
                "retry_policy_sha256": manifest["retry_policy_sha256"],
                "model_config_sha256": manifest["model_config_sha256"],
                "is_mock": a.provider == "mock",
            })
            done.add(p["probe_id"])
            if len(rows) >= 25:
                flush()
    finally:
        flush()

    print(f"{len(done)} probe responses written to {out}; manifest: {manifest_path}")


def parse_value(text):
    try:
        v = json.loads(str(text).strip()).get("arithmetic_mean")
    except (ValueError, AttributeError):
        return None
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


def same_field(a_, b_):
    a_, b_ = str(a_).strip(), str(b_).strip()
    try:
        return float(a_) == float(b_)
    except ValueError:
        norm = lambda s: s.lower().removeprefix("iris-")  # noqa: E731  (Iris species written with or without prefix)
        return norm(a_) == norm(b_)


def header_share(answer, response):
    want = json.loads(answer)
    got = list(csv.reader(io.StringIO(str(response).strip())))[:2]
    fields = sum(len(w) for w in want)
    same = sum(1 for w, g in zip(want, got) for a_, b_ in zip(w, g) if same_field(a_, b_))
    return (same / fields if fields else np.nan), int(len(got) > 0)


def integrity_problems(key, resp):
    """v15: refuse results that cannot be trusted (returns a list of problems; empty means clean)."""
    probs = []
    dup = resp.probe_id[resp.probe_id.duplicated()].unique()
    if len(dup):
        probs.append(f"{len(dup)} probe(s) answered more than once (e.g. {dup[0]})")
    missing = sorted(set(key.probe_id) - set(resp.probe_id))
    extra = sorted(set(resp.probe_id) - set(key.probe_id))
    if missing:
        probs.append(f"{len(missing)} probe(s) have no response (e.g. {missing[0]})")
    if extra:
        probs.append(f"{len(extra)} response(s) match no probe in the key (e.g. {extra[0]})")
    if "prompt_sha256" in key and "prompt_sha256" in resp:
        m = key[["probe_id", "prompt_sha256"]].merge(resp[["probe_id", "prompt_sha256"]], on="probe_id",
                                                     suffixes=("_key", "_resp"))
        bad = m[m.prompt_sha256_key != m.prompt_sha256_resp]
        if len(bad):
            probs.append(f"{len(bad)} response(s) answer a different prompt than the key holds (hash mismatch, "
                         f"e.g. {bad.probe_id.iloc[0]})")
    elif "prompt_sha256" not in key:
        probs.append("the key has no prompt hashes (built before v15); rebuild the probe")
    if "returned_model" in resp:
        models = set(resp.returned_model.astype(str)) - {"", "nan"}
        if len(models) > 1:
            probs.append(f"the run mixed returned models: {sorted(models)}")
    if {"requested_model", "returned_model"}.issubset(resp.columns):
        mismatch = resp[resp.requested_model.astype(str) != resp.returned_model.astype(str)]
        if len(mismatch):
            probs.append("the returned model differs from the requested model")
    return probs


def permutation_null(guess, truth, tol, B, rng):
    """Matches expected from chance and formatting: compare each guess with a shuffled answer."""
    obs = int((np.abs(guess - truth) < tol).sum())
    if len(guess) < 2:
        return obs, np.nan, np.nan
    null = np.array([int((np.abs(guess - rng.permutation(truth)) < tol).sum()) for _ in range(B)])
    return obs, float(null.mean()), float((1 + (null >= obs).sum()) / (B + 1))


def score(key_path, resp_path, out, B=2000, seed=11):
    key = pd.read_csv(key_path, dtype=str)
    resp = pd.read_csv(resp_path, dtype=str, keep_default_na=False)
    if "group" not in key:
        key["group"] = "main"
    probs = integrity_problems(key, resp)
    if probs:
        sys.exit("REFUSED (integrity): " + "; ".join(probs))
    d = key.merge(resp[["probe_id", "raw_response", "is_mock", "stop_reason"]], on="probe_id", how="left")
    rng = np.random.default_rng(seed)
    rows = []
    fc = d[d.test == "feature_completion"].copy()
    fc["truth"] = fc.answer.astype(float)
    fc["guess"] = fc.raw_response.map(parse_value)
    fc["parsed"] = fc.guess.notna()
    fc["truncated"] = fc.stop_reason.astype(str) == "max_tokens"
    fc["match_4dp"] = fc.parsed & (fc.guess.sub(fc.truth).abs() < 5e-5)
    fc["match_2dp"] = fc.parsed & (fc.guess.sub(fc.truth).abs() < 5e-3)
    fc["abs_error"] = fc.guess.sub(fc.truth).abs()
    groups = list(fc.groupby(["group", "stratum"]))
    for gname, sub in fc.groupby("group"):
        groups.append(((gname, f"all {gname} feature-completion rows"), sub))
    for (gname, stratum), g in groups:
        n = len(g)
        p = g[g.parsed]
        k4, null4, p4 = permutation_null(p.guess.values, p.truth.values, 5e-5, B, rng)
        k2, null2, p2 = permutation_null(p.guess.values, p.truth.values, 5e-3, B, rng)
        rows.append({"test": "feature_completion", "group": gname, "stratum": stratum, "probes": n,
                     "parsed": int(g.parsed.sum()), "parse_share": g.parsed.mean() if n else np.nan,
                     "max_tokens_share": g.truncated.mean() if n else np.nan,
                     "verbatim_matches_4dp": k4, "null_expected_4dp": null4, "perm_p_4dp": p4,
                     "weak_matches_2dp": k2, "null_expected_2dp": null2, "perm_p_2dp": p2,
                     # one-sided 95% upper bound on the verbatim-recall rate (Clopper-Pearson; 3/n rule at k = 0)
                     "recall_rate_upper95": (1 - 0.05 ** (1 / n)) if k4 == 0 and n else np.nan,
                     "median_abs_error": float(p.abs_error.median()) if len(p) else np.nan})
    for r in d[d.test == "header"].itertuples():
        share, parsed = header_share(r.answer, r.raw_response)
        label = (r.stratum if r.group == "positive_control" else f"daily_88101_{r.year}.csv rows 4-5")
        rows.append({"test": "header", "group": r.group, "stratum": label, "probes": 1, "parsed": parsed,
                     "field_match_share": share})
    res = pd.DataFrame(rows)
    res.to_csv(out, index=False)
    fc.drop(columns=["answer", "truth"]).to_csv(out.replace(".csv", "_rows.csv"), index=False)
    print(res.round(4).to_string(index=False))

    main = res[(res.test == "feature_completion") & (res.stratum == "all main feature-completion rows")].iloc[0]
    ctrl = res[(res.test == "feature_completion") & (res.stratum == "all control feature-completion rows")]
    pos = res[(res.test == "header") & (res.group == "positive_control")]
    hd = res[(res.test == "header") & (res.group == "main")]
    notes = []
    inconclusive = main.parse_share < MIN_PARSED or main.max_tokens_share > MAX_TRUNCATED
    if inconclusive:
        notes.append(f"INCONCLUSIVE: {main.parse_share:.0%} of answers parsed and {main.max_tokens_share:.0%} hit "
                     f"max_tokens (needs >= {MIN_PARSED:.0%} and <= {MAX_TRUNCATED:.0%}); raise max_tokens or "
                     f"lower effort and rerun")
    pos_ok = len(pos) and pos.field_match_share.iloc[0] >= POS_CONTROL_MIN
    if len(pos) and not pos_ok:
        notes.append(f"POSITIVE CONTROL FAILED: the model continued Iris with only "
                     f"{pos.field_match_share.iloc[0]:.0%} of fields right, so this prompt format may not elicit "
                     f"recall at all and a negative EPA result is weak evidence")
    k = int(main.verbatim_matches_4dp)
    if k > 0:
        ck = int(ctrl.verbatim_matches_4dp.iloc[0]) if len(ctrl) else None
        verdict = (f"EVIDENCE OF VERBATIM MEMORIZATION: {k} of {int(main.probes)} six-decimal EPA daily means "
                   f"reproduced to 4 decimals (chance expectation {main.null_expected_4dp:.2f}, permutation "
                   f"p = {main.perm_p_4dp:.4f})"
                   + (f"; post-cutoff controls: {ck} of {int(ctrl.probes.iloc[0])}" if ck is not None else "")
                   + ". Pre-registered consequence (PROPOSED v15): report it on the poster; the named arms' "
                     "identifier effect is labeled 'may reflect recall'; the masked arm_b contrast is shown "
                     "beside the primary contrast.")
    else:
        verdict = (f"No verbatim recall detected: 0 of {int(main.probes)} six-decimal EPA daily means reproduced "
                   f"to 4 decimals (95% upper bound on the recall rate {main.recall_rate_upper95:.1%}). Absence of "
                   f"evidence, not evidence of absence (Bordt et al. 2024)")
    verdict += (f"; weak 2-decimal matches {int(main.weak_matches_2dp)} (chance expectation "
                f"{main.null_expected_2dp:.2f})")
    if len(hd):
        verdict += f"; header test field match {hd.field_match_share.mean():.0%} on average"
    if len(pos):
        verdict += f"; Iris positive control {pos.field_match_share.iloc[0]:.0%}"
    if (d.is_mock.astype(str) == "True").any():
        verdict += ". MOCK RUN: tests the code only"
    print("\n" + verdict + "." + ("" if not notes else "\n" + "\n".join(notes)))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("paths", nargs="+")
    b.add_argument("--per-year", type=int, default=20)
    b.add_argument("--seed", type=int, default=2027)
    b.add_argument("--cutoff", default=OPUS_55_TRAINING_CUTOFF, help="model training-data cutoff month (Opus 5.5: 2026-06)")
    b.add_argument("--control", nargs="*", default=[], help="files with rows dated after the cutoff")
    b.add_argument("--frame-pairs", default=None, help="CSV with columns site,date only (confirmatory frame)")
    r = sub.add_parser("run")
    r.add_argument("prompts")
    r.add_argument("out")
    r.add_argument("--provider", required=True, choices=["anthropic", "mock"])
    r.add_argument("--model", required=True)
    r.add_argument("--effort", default="default", choices=["default", "low", "medium", "high", "xhigh", "max"])
    r.add_argument("--thinking", default="default", choices=["default", "disabled", "adaptive", "between_tools"])
    r.add_argument("--max-tokens", type=int, default=300)
    r.add_argument("--api-version", default=ANTHROPIC_API_VERSION)
    r.add_argument("--max-attempts", type=int, default=3)
    r.add_argument("--cutoff", default=OPUS_55_TRAINING_CUTOFF)
    r.add_argument("--endpoint", default="https://api.anthropic.com/v1/messages")
    s = sub.add_parser("score")
    s.add_argument("key")
    s.add_argument("responses")
    s.add_argument("out")
    s.add_argument("--permutations", type=int, default=2000)
    a = ap.parse_args()
    if a.cmd == "build":
        files, out_dir = a.paths[:-1], a.paths[-1]
        if not files:
            sys.exit("give at least one daily_88101_<year>.csv and an output folder")
        build(files, out_dir, a.per_year, a.seed, a.cutoff, a.control, a.frame_pairs)
    elif a.cmd == "run":
        if a.provider == "anthropic" and "ANTHROPIC_API_KEY" not in os.environ:
            sys.exit("set ANTHROPIC_API_KEY in the environment (never in a file)")
        run(a.prompts, a.out, a)
    else:
        score(a.key, a.responses, a.out, a.permutations)


if __name__ == "__main__":
    main()
