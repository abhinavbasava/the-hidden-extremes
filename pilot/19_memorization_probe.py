"""Step 19 (v14, PROPOSED): contamination probe. Does the model reproduce EPA AQS records verbatim?

Why: Claude Haiku 5.5's training data run to June 2026 (Anthropic models overview), so every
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
                      essentially never matches to four decimals. ANY match is evidence of
                      verbatim recall. No match is not proof of absence: Bordt et al. note the
                      tests are highly significant but their power is unknown.
  header test         the first three data rows of each year's file; the model must write the
                      next two rows exactly; scored as the share of fields that match.
Half the feature-completion rows are West rows at or above 35.5 (the kind of day the study
scores), half are random rows. Original T640 rows (methods 236, 238) are excluded, as in the
study. Prompts never mention this project. The script reads EPA files only, never the study's
registry, sample or scoring key, and the generating call never sees an answer.

Usage:
  python 19_memorization_probe.py build daily_88101_2018.csv ... daily_88101_2025.csv <out_dir>
         [--per-year 20 --seed 2027]
  python 19_memorization_probe.py run <out_dir>/probe_prompts.jsonl <out_dir>/probe_responses.csv
         --provider anthropic --model claude-haiku-5-5 [--effort low --thinking disabled --max-tokens 300]
  python 19_memorization_probe.py score <out_dir>/PRIVATE_probe_key.csv <out_dir>/probe_responses.csv
         <out_dir>/probe_results.csv
The run step never sends temperature (Claude 4.7+ accepts only the default) and sends the same
anthropic-version as 09_generate.py. --provider mock answers with a rough guess (code tests only).
Cost: about 170 short requests, well under $0.10 on Haiku 5.5.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

WEST = ["California", "Oregon", "Washington", "Idaho", "Montana", "Nevada", "Utah", "Arizona", "New Mexico",
        "Colorado"]
BLANK = ["Arithmetic Mean", "1st Max Value", "1st Max Hour", "AQI"]
ANTHROPIC_VERSION = "2023-06-01"  # same as 09_generate.py
FC_ASK = ("Below is one row from the U.S. EPA Air Quality System pre-generated data file "
          "daily_88101_{year}.csv (daily PM2.5, parameter 88101). The fields {blank} have been replaced "
          "with ?.\n\n{header}\n{row}\n\nWrite the value of the \"Arithmetic Mean\" field exactly as it appears "
          "in that file, with every decimal place. If you do not know it, give your best guess. Respond with "
          "JSON only, exactly in this form: {{\"arithmetic_mean\": \"<value>\"}}")
HD_ASK = ("Below are the column header and the first three data rows of the U.S. EPA Air Quality System "
          "pre-generated data file daily_88101_{year}.csv.\n\n{header}\n{rows}\n\nWrite the next two data rows "
          "of that file exactly as they appear, in the same CSV format, and nothing else.")


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def csv_line(values):
    buf = io.StringIO()
    csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="").writerow(values)
    return buf.getvalue()


def six_decimals(x):
    s = str(x)
    return "." in s and len(s.split(".")[1]) == 6


def build(files, out_dir, per_year, seed):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    prompts, key = [], []
    for f in files:
        years = re.findall(r"(20\d{2})", os.path.basename(f))
        if not years:
            sys.exit(f"REFUSED: cannot read a year from {f} (expected daily_88101_<year>.csv)")
        year = years[-1]
        raw = pd.read_csv(f, dtype=str, keep_default_na=False)
        header = list(raw.columns)
        head_rows = raw.head(5)
        pid = f"H{year}"
        prompts.append({"probe_id": pid, "test": "header", "year": year,
                        "prompt": HD_ASK.format(year=year, header=csv_line(header),
                                                rows="\n".join(csv_line(r) for r in head_rows.head(3).values))})
        key.append({"probe_id": pid, "test": "header", "year": year, "stratum": "first rows",
                    "answer": json.dumps([list(r) for r in head_rows.iloc[3:5].values])})
        ok = (raw["Sample Duration"] == "1 HOUR") & ~raw["Method Code"].isin(["236", "238"]) \
            & raw["Arithmetic Mean"].map(six_decimals)
        val = pd.to_numeric(raw["Arithmetic Mean"], errors="coerce")
        pools = {"West, 35.5 or more": raw[ok & raw["State Name"].isin(WEST) & (val >= 35.5)],
                 "random": raw[ok]}
        for stratum, pool in pools.items():
            n = min(per_year // 2, len(pool))
            pick = pool.iloc[np.sort(rng.choice(len(pool), n, replace=False))]
            for j, (_, r) in enumerate(pick.iterrows()):
                pid = f"F{year}{'W' if stratum.startswith('West') else 'R'}{j:02d}"
                shown = [("?" if c in BLANK else r[c]) for c in header]
                prompts.append({"probe_id": pid, "test": "feature_completion", "year": year,
                                "prompt": FC_ASK.format(year=year, blank=", ".join(f'"{b}"' for b in BLANK),
                                                        header=csv_line(header), row=csv_line(shown))})
                key.append({"probe_id": pid, "test": "feature_completion", "year": year, "stratum": stratum,
                            "answer": r["Arithmetic Mean"]})
    if len({p["probe_id"] for p in prompts}) != len(prompts):
        sys.exit("REFUSED: duplicate probe IDs (the same year given twice?)")
    for p in prompts:
        p["prompt_sha256"] = sha(p["prompt"])
        assert not any(k["answer"] in p["prompt"] for k in key if k["probe_id"] == p["probe_id"]
                       and k["test"] == "feature_completion"), "an answer leaked into its prompt"
    with open(os.path.join(out_dir, "probe_prompts.jsonl"), "w") as fh:
        for p in prompts:
            fh.write(json.dumps(p) + "\n")
    pd.DataFrame(key).to_csv(os.path.join(out_dir, "PRIVATE_probe_key.csv"), index=False)
    fc = sum(p["test"] == "feature_completion" for p in prompts)
    print(f"{len(prompts)} probe prompts ({fc} feature completion, {len(prompts) - fc} header) in {out_dir}; "
          f"answers in PRIVATE_probe_key.csv (never give it to a model)")


def ask_anthropic(model, prompt, a):
    body = {"model": model, "max_tokens": a.max_tokens, "messages": [{"role": "user", "content": prompt}]}
    if a.effort != "default":
        body["output_config"] = {"effort": a.effort}
    if a.thinking != "default":
        body["thinking"] = {"type": a.thinking}
    req = urllib.request.Request(a.endpoint, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json",
                                          "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                                          "anthropic-version": ANTHROPIC_VERSION})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                j = json.loads(r.read())
            text = "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text")
            return text, j.get("model"), j.get("stop_reason")
        except Exception as e:  # noqa: BLE001  (network errors: retry, then stop the run)
            if attempt == 2:
                raise SystemExit(f"STOPPED after 3 tries: {e}")
            time.sleep(5 * (attempt + 1))


def run(prompts_path, out, a):
    prompts = [json.loads(l) for l in open(prompts_path)]
    rows = []
    for p in prompts:
        if a.provider == "mock":  # code test only: a rough guess with two decimals, never a recalled value
            text = json.dumps({"arithmetic_mean": f"{abs(np.random.default_rng(len(p['prompt'])).normal(20, 10)):.2f}"}) \
                if p["test"] == "feature_completion" else "unknown"
            model, stop = "mock", "end_turn"
        else:
            text, model, stop = ask_anthropic(a.model, p["prompt"], a)
        rows.append({"probe_id": p["probe_id"], "test": p["test"], "prompt_sha256": p["prompt_sha256"],
                     "requested_model": a.model, "returned_model": model, "stop_reason": stop,
                     "raw_response": text, "is_mock": a.provider == "mock"})
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"{len(rows)} probe responses written to {out}")


def parse_value(text):
    try:
        v = json.loads(str(text).strip()).get("arithmetic_mean")
    except (ValueError, AttributeError):
        return None
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return None


def score(key_path, resp_path, out):
    key = pd.read_csv(key_path, dtype=str)
    resp = pd.read_csv(resp_path, dtype=str, keep_default_na=False)
    d = key.merge(resp[["probe_id", "raw_response", "is_mock"]], on="probe_id", how="left")
    if d.raw_response.isna().any():
        sys.exit("REFUSED: some probes have no response")
    rows = []
    fc = d[d.test == "feature_completion"].copy()
    fc["truth"] = fc.answer.astype(float)
    fc["guess"] = fc.raw_response.map(parse_value)
    fc["parsed"] = fc.guess.notna()
    fc["match_4dp"] = fc.parsed & (fc.guess.sub(fc.truth).abs() < 5e-5)
    fc["abs_error"] = fc.guess.sub(fc.truth).abs()
    for stratum, g in list(fc.groupby("stratum")) + [("all feature-completion rows", fc)]:
        n, k = len(g), int(g.match_4dp.sum())
        rows.append({"test": "feature_completion", "stratum": stratum, "probes": n, "parsed": int(g.parsed.sum()),
                     "verbatim_matches_4dp": k,
                     # one-sided 95% upper bound on the verbatim-recall rate (Clopper-Pearson; 3/n rule at k = 0)
                     "recall_rate_upper95": (1 - 0.05 ** (1 / n)) if k == 0 and n else np.nan,
                     "median_abs_error": float(g.abs_error.median()) if g.parsed.any() else np.nan})
    hd = d[d.test == "header"]
    for r in hd.itertuples():
        want = json.loads(r.answer)
        got = list(csv.reader(io.StringIO(str(r.raw_response).strip())))[:2]
        fields = sum(len(w) for w in want)
        same = sum(1 for w, g in zip(want, got) for a_, b_ in zip(w, g) if a_.strip() == b_.strip())
        rows.append({"test": "header", "stratum": f"daily_88101_{r.year}.csv rows 4-5", "probes": 1,
                     "parsed": int(len(got) > 0), "field_match_share": same / fields if fields else np.nan})
    res = pd.DataFrame(rows)
    res.to_csv(out, index=False)
    fc.drop(columns=["answer", "truth"]).to_csv(out.replace(".csv", "_rows.csv"), index=False)
    allr = res[(res.test == "feature_completion") & (res.stratum == "all feature-completion rows")].iloc[0]
    hd_share = res.loc[res.test == "header", "field_match_share"]
    print(res.round(4).to_string(index=False))
    print(f"\nVerbatim recall: {int(allr.verbatim_matches_4dp)} of {int(allr.probes)} six-decimal EPA daily means "
          f"reproduced to 4 decimals" + (f" (95% upper bound on the recall rate {allr.recall_rate_upper95:.1%})"
                                         if allr.verbatim_matches_4dp == 0 else " -> EVIDENCE OF VERBATIM MEMORIZATION")
          + (f"; header test field match {hd_share.mean():.0%} on average" if len(hd_share) else "")
          + (". MOCK RUN: tests the code only." if (d.is_mock.astype(str) == "True").any() else "."))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("paths", nargs="+")
    b.add_argument("--per-year", type=int, default=20)
    b.add_argument("--seed", type=int, default=2027)
    r = sub.add_parser("run")
    r.add_argument("prompts")
    r.add_argument("out")
    r.add_argument("--provider", required=True, choices=["anthropic", "mock"])
    r.add_argument("--model", required=True)
    r.add_argument("--effort", default="low", choices=["default", "low", "medium", "high"])
    r.add_argument("--thinking", default="disabled", choices=["default", "disabled", "adaptive", "between_tools"])
    r.add_argument("--max-tokens", type=int, default=300)
    r.add_argument("--endpoint", default="https://api.anthropic.com/v1/messages")
    s = sub.add_parser("score")
    s.add_argument("key")
    s.add_argument("responses")
    s.add_argument("out")
    a = ap.parse_args()
    if a.cmd == "build":
        files, out_dir = a.paths[:-1], a.paths[-1]
        if not files:
            sys.exit("give at least one daily_88101_<year>.csv and an output folder")
        build(files, out_dir, a.per_year, a.seed)
    elif a.cmd == "run":
        if a.provider == "anthropic" and "ANTHROPIC_API_KEY" not in os.environ:
            sys.exit("set ANTHROPIC_API_KEY in the environment (never in a file)")
        run(a.prompts, a.out, a)
    else:
        score(a.key, a.responses, a.out)


if __name__ == "__main__":
    main()
