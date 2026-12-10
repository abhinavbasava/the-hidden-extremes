"""Prepare and score a development-only Claude Opus 5.5 effort calibration.

The builder reads only pilot_inputs.csv and prompts.jsonl. It selects every
Western target (region == West), uses arm_b only, partitions the 40 targets
into four randomized blocks of ten, and randomizes the four effort levels
within each block. This creates 4 blocks x 4 efforts x 10 targets x 3 repeats
= 480 API requests. The scoring key is read only by the separate score command.
No confirmatory data or outputs are used, and this script never changes the
frozen analysis_plan.json.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from aggregate_lib import repeat_estimate
from model_config import (
    ANTHROPIC_API_VERSION,
    OPUS_55_MODEL_ID,
    OPUS_55_MIN_MAX_TOKENS,
)

EFFORTS = ("medium", "high", "xhigh", "max")
N_WEST_TARGETS = 40
BLOCK_SIZE = 10
REPEATS = 3
THRESHOLD = 35.5
INPUT_RATE_PER_MTOK = 4.0
OUTPUT_RATE_PER_MTOK = 20.0


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def build(inputs_path, prompts_path, out_dir, seed=20261210):
    inputs_path = Path(inputs_path).resolve()
    prompts_path = Path(prompts_path).resolve()
    out_dir = Path(out_dir)
    if not out_dir.is_absolute():
        out_dir = (HERE / out_dir).resolve()
    if out_dir.exists() and any(out_dir.iterdir()):
        raise SystemExit(f"REFUSED: output directory is not empty: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)

    inputs = pd.read_csv(inputs_path, dtype={"target_id": str, "site": str})
    if "region" not in inputs or "target_id" not in inputs:
        raise SystemExit("REFUSED: pilot_inputs.csv must contain target_id and region")
    west = inputs[inputs.region.astype(str).str.casefold() == "west"].copy()
    if len(west) != N_WEST_TARGETS or west.target_id.duplicated().any():
        raise SystemExit(
            f"REFUSED: expected exactly {N_WEST_TARGETS} unique Western targets; found {len(west)}"
        )
    target_ids = set(west.target_id.astype(str))

    prompts = [json.loads(line) for line in open(prompts_path, encoding="utf-8") if line.strip()]
    arm_b = [p for p in prompts
             if p.get("generation_condition") == "arm_b" and str(p.get("target_id")) in target_ids]
    if len(arm_b) != N_WEST_TARGETS or len({p["target_id"] for p in arm_b}) != N_WEST_TARGETS:
        raise SystemExit("REFUSED: expected exactly one arm_b prompt for each Western target")
    for p in arm_b:
        if hashlib.sha256(p["prompt"].encode()).hexdigest() != p["prompt_sha256"]:
            raise SystemExit(f"REFUSED: prompt hash mismatch for {p['target_id']}")
    if set(str(p["target_id"]) for p in arm_b) != target_ids:
        raise SystemExit("REFUSED: arm_b prompts do not cover exactly the Western input targets")

    rng = np.random.default_rng(seed)
    shuffled = [str(x) for x in rng.permutation(sorted(target_ids))]
    blocks = [shuffled[i:i + BLOCK_SIZE] for i in range(0, len(shuffled), BLOCK_SIZE)]
    if len(blocks) != 4 or any(len(block) != BLOCK_SIZE for block in blocks):
        raise SystemExit("REFUSED: the calibration requires four blocks of ten targets")

    schedule = []
    command_lines = [
        "# Claude Opus 5.5 development-only effort calibration",
        "",
        "Run these commands from the pilot/ directory in the exact order shown.",
        "Each block contains all four effort levels in a randomized order to reduce",
        "confounding from provider/service drift. Do not regroup the commands by effort.",
        "",
        "This is a 2020 development-only calibration, not a confirmatory result and not",
        "the competition dataset. Do not edit the source pilot_inputs.csv or prompts.jsonl.",
        "",
    ]
    source_input_sha = sha_file(inputs_path)
    source_prompts_sha = sha_file(prompts_path)

    for block_i, block_ids in enumerate(blocks, start=1):
        block_name = f"block_{block_i:02d}"
        effort_order = [str(x) for x in rng.permutation(list(EFFORTS))]
        block_inputs = west[west.target_id.astype(str).isin(block_ids)].copy()
        block_inputs["target_id"] = block_inputs.target_id.astype(str)
        block_prompts = sorted(
            [p for p in arm_b if str(p["target_id"]) in set(block_ids)],
            key=lambda p: str(p["target_id"]),
        )
        if len(block_inputs) != BLOCK_SIZE or len(block_prompts) != BLOCK_SIZE:
            raise SystemExit(f"REFUSED: incomplete target block {block_name}")

        for order_i, effort in enumerate(effort_order, start=1):
            run_dir = out_dir / block_name / f"effort_{effort}"
            run_dir.mkdir(parents=True, exist_ok=True)
            input_file = run_dir / "pilot_inputs.csv"
            prompt_file = run_dir / "prompts.jsonl"
            plan_file = run_dir / "analysis_plan.json"
            eval_file = run_dir / "evaluation_manifest.json"
            block_inputs.to_csv(input_file, index=False)
            write_jsonl(prompt_file, block_prompts)

            plan = {
                "mode": "engineering_pilot",
                "repeats": REPEATS,
                "generation": {},
                "purpose": "Opus 5.5 effort calibration; development-only; not confirmatory",
                "source_inputs_sha256": source_input_sha,
                "source_prompts_sha256": source_prompts_sha,
                "schedule_seed": seed,
                "block": block_i,
                "effort": effort,
            }
            plan_file.write_text(json.dumps(plan, indent=2), encoding="utf-8")
            eval_manifest = {
                "kind": "engineering_calibration",
                "inputs_sha256": sha_file(input_file),
                "prompts_sha256": sha_file(prompt_file),
                "analysis_plan_sha256": sha_file(plan_file),
                "n_targets": BLOCK_SIZE,
                "n_prompts": BLOCK_SIZE,
                "source_inputs_sha256": source_input_sha,
                "source_prompts_sha256": source_prompts_sha,
                "schedule_seed": seed,
                "block": block_i,
                "effort": effort,
            }
            eval_file.write_text(json.dumps(eval_manifest, indent=2), encoding="utf-8")

            order_seed = int(seed + block_i * 100 + order_i)
            max_tokens = OPUS_55_MIN_MAX_TOKENS[effort]
            rel_run = run_dir.relative_to(out_dir)
            run_rel = f"{out_dir.name}/{rel_run.as_posix()}"
            cmd = (
                f"python 09_generate.py {run_rel}/prompts.jsonl {run_rel}/pilot_inputs.csv "
                f"{run_rel}/generations.csv --provider anthropic --model {OPUS_55_MODEL_ID} "
                f"--repeats {REPEATS} --temperature omit --max_tokens {max_tokens} "
                f"--effort {effort} --thinking adaptive --order-seed {order_seed} "
                f"--api-version {ANTHROPIC_API_VERSION} --max-attempts 3 "
                f"--plan {run_rel}/analysis_plan.json --eval-manifest {run_rel}/evaluation_manifest.json"
            )
            schedule.append({
                "block": block_i,
                "order_in_block": order_i,
                "effort": effort,
                "n_targets": BLOCK_SIZE,
                "n_prompts": BLOCK_SIZE,
                "repeats": REPEATS,
                "planned_requests": BLOCK_SIZE * REPEATS,
                "max_tokens": max_tokens,
                "order_seed": order_seed,
                "target_ids_json": json.dumps(block_ids),
                "run_dir": rel_run.as_posix(),
                "command": cmd,
            })
            command_lines.extend([
                f"## {block_name}, order {order_i}: {effort}",
                "",
                f"Planned requests: {BLOCK_SIZE * REPEATS}; max_tokens: {max_tokens}; seed: {order_seed}.",
                "",
                "SHELL COMMAND:",
                cmd,
                "",
            ])

    schedule_df = pd.DataFrame(schedule).sort_values(["block", "order_in_block"])
    schedule_df.to_csv(out_dir / "schedule.csv", index=False)
    (out_dir / "RUN_COMMANDS.md").write_text("\n".join(command_lines), encoding="utf-8")
    (out_dir / "CALIBRATION_NOT_FOR_SUBMISSION.md").write_text(
        "# Development-only Opus 5.5 calibration\n\n"
        "**Not confirmatory evidence and not the competition dataset.** The builder "
        "used only Western rows from pilot_inputs.csv and the arm_b prompts; it did "
        "not read scoring_key.csv. The scoring key is used only after generations are "
        "complete by the score command.\n\n"
        f"- Model: {OPUS_55_MODEL_ID}\n"
        f"- API version: {ANTHROPIC_API_VERSION}\n"
        "- Training cutoff: June 2026\n"
        f"- Targets: {N_WEST_TARGETS} Western 2020 engineering targets\n"
        f"- Design: 4 blocks x 4 efforts x {BLOCK_SIZE} targets x {REPEATS} repeats\n"
        f"- Planned API requests: {4 * len(EFFORTS) * BLOCK_SIZE * REPEATS}\n"
        "- Conditions: arm_b only\n"
        "- Efforts: medium, high, xhigh, max\n"
        "- No confirmatory outcomes or 2021-2025 data are used.\n",
        encoding="utf-8",
    )
    print(
        f"BUILT {len(schedule_df)} calibration runs; "
        f"{4 * len(EFFORTS) * BLOCK_SIZE * REPEATS} API requests planned; "
        "NO API CALLS MADE."
    )
    print(f"Schedule: {out_dir / 'schedule.csv'}")
    print(f"Commands: {out_dir / 'RUN_COMMANDS.md'}")


def score(calibration_dir, scoring_key_path, out_path):
    root = Path(calibration_dir).resolve()
    scoring_key_path = Path(scoring_key_path).resolve()
    out_path = Path(out_path).resolve()
    schedule = pd.read_csv(root / "schedule.csv")
    key = pd.read_csv(scoring_key_path, dtype={"target_id": str})
    west_key = key[key.stratum.astype(str).str.startswith("west_")].copy()
    if len(west_key) != N_WEST_TARGETS or west_key.target_id.duplicated().any():
        raise SystemExit(f"REFUSED: expected {N_WEST_TARGETS} unique West scoring-key targets")
    west_key["high"] = pd.to_numeric(west_key.truth_pm25, errors="raise") >= THRESHOLD
    n_high, n_low = int(west_key.high.sum()), int((~west_key.high).sum())
    if (n_high, n_low) != (20, 20):
        raise SystemExit(f"REFUSED: expected 20 high and 20 low Western targets; found {n_high}/{n_low}")
    truth = west_key.set_index("target_id").truth_pm25.astype(float).to_dict()
    expected_targets = set(truth)

    if len(schedule) != 16 or set(schedule.effort) != set(EFFORTS):
        raise SystemExit("REFUSED: expected a complete 16-run, four-effort calibration schedule")
    if set(schedule.block.astype(int)) != {1, 2, 3, 4}:
        raise SystemExit("REFUSED: expected four calibration blocks")

    current_model_config_sha = sha_file(HERE / "model_config.py")
    current_generator_sha = sha_file(HERE / "09_generate.py")
    current_retry_sha = sha_file(HERE / "retry_policy.py")
    results = []

    for effort in EFFORTS:
        frames = []
        for row in schedule[schedule.effort == effort].itertuples(index=False):
            run_dir = root / row.run_dir
            output = run_dir / "generations.csv"
            manifest_path = Path(str(output) + ".manifest.json")
            if not output.exists() or not manifest_path.exists():
                raise SystemExit(f"REFUSED: missing completed run or manifest: {output}")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            expected = {
                "provider": "anthropic",
                "model": OPUS_55_MODEL_ID,
                "api_version": ANTHROPIC_API_VERSION,
                "temperature": "omit",
                "effort": effort,
                "thinking": "adaptive",
                "max_tokens": int(row.max_tokens),
                "repeats": REPEATS,
                "is_mock": False,
                "transport": "live_https",
                "model_config_sha256": current_model_config_sha,
                "script_sha256": current_generator_sha,
                "retry_policy_sha256": current_retry_sha,
            }
            bad = {k: (manifest.get(k), v) for k, v in expected.items() if manifest.get(k) != v}
            if bad:
                raise SystemExit(f"REFUSED: run manifest mismatch for {output}: {bad}")
            if manifest.get("prompts_sha256") != sha_file(run_dir / "prompts.jsonl"):
                raise SystemExit(f"REFUSED: prompt hash mismatch for {output}")
            if manifest.get("inputs_sha256") != sha_file(run_dir / "pilot_inputs.csv"):
                raise SystemExit(f"REFUSED: input hash mismatch for {output}")

            g = pd.read_csv(output, keep_default_na=False)
            target_ids = set(json.loads(row.target_ids_json))
            expected_keys = {(t, "arm_b", r) for t in target_ids for r in range(1, REPEATS + 1)}
            actual_keys = set(zip(
                g.target_id.astype(str),
                g.generation_condition.astype(str),
                pd.to_numeric(g["repeat"], errors="raise").astype(int),
            ))
            if len(g) != len(expected_keys) or actual_keys != expected_keys:
                raise SystemExit(f"REFUSED: incomplete or duplicated generation grid in {output}")
            if g.returned_model.astype(str).nunique() != 1 or not (g.returned_model.astype(str) == OPUS_55_MODEL_ID).all():
                raise SystemExit(f"REFUSED: returned model mismatch in {output}")
            for col, value in [
                ("effort", effort),
                ("thinking", "adaptive"),
                ("api_version", ANTHROPIC_API_VERSION),
                ("model_config_sha256", current_model_config_sha),
            ]:
                if col not in g or not (g[col].astype(str) == str(value)).all():
                    raise SystemExit(f"REFUSED: row-level {col} mismatch in {output}")
            frames.append(g)

        combined = pd.concat(frames, ignore_index=True)
        if set(combined.target_id.astype(str)) != expected_targets:
            raise SystemExit(f"REFUSED: {effort} does not cover all 40 Western targets")
        if combined.duplicated(["target_id", "generation_condition", "repeat"]).any():
            raise SystemExit(f"REFUSED: duplicate target-condition-repeat in {effort}")

        parse_ok = combined.parse_ok.astype(str).str.lower().isin(["true", "1"])
        parse_rate = float(parse_ok.mean())
        stop_rate = float((combined.stop_reason.astype(str) == "max_tokens").mean())
        input_tokens = pd.to_numeric(combined.input_tokens, errors="coerce").fillna(0)
        output_tokens = pd.to_numeric(combined.output_tokens, errors="coerce").fillna(0)
        cost = (float(input_tokens.sum()) * INPUT_RATE_PER_MTOK
                + float(output_tokens.sum()) * OUTPUT_RATE_PER_MTOK) / 1_000_000

        estimates = {}
        repeat_sds = []
        for target_id, group in combined.groupby(combined.target_id.astype(str)):
            vals = pd.to_numeric(
                group.loc[group.parse_ok.astype(str).str.lower().isin(["true", "1"]),
                          "ai_pm25_ug_m3"],
                errors="coerce",
            ).dropna().tolist()
            estimates[target_id] = repeat_estimate(vals)
            if len(vals) >= 2:
                repeat_sds.append(float(np.std(vals, ddof=1)))

        eval_rows = []
        for target_id in sorted(expected_targets):
            estimate = estimates.get(target_id, np.nan)
            true = truth[target_id]
            eval_rows.append({
                "target_id": target_id,
                "truth": true,
                "estimate": estimate,
                "high": true >= THRESHOLD,
                "answered": bool(np.isfinite(estimate)),
                "miss": bool(true >= THRESHOLD and (not np.isfinite(estimate) or estimate < THRESHOLD)),
                "false_alarm": bool(true < THRESHOLD and np.isfinite(estimate) and estimate >= THRESHOLD),
            })
        ev = pd.DataFrame(eval_rows)
        answered = ev[ev.answered]
        mae = float((answered.estimate - answered.truth).abs().mean()) if len(answered) else np.nan
        rmse = float(np.sqrt(((answered.estimate - answered.truth) ** 2).mean())) if len(answered) else np.nan
        miss_rate = float(ev.loc[ev.high, "miss"].mean())
        false_alarm_rate = float(ev.loc[~ev.high, "false_alarm"].mean())
        balanced_error = (miss_rate + false_alarm_rate) / 2
        coverage = float(ev.answered.mean())
        high_coverage = float(ev.loc[ev.high, "answered"].mean())
        low_coverage = float(ev.loc[~ev.high, "answered"].mean())
        eligible = parse_rate >= 0.95 and stop_rate < 0.01 and coverage >= 0.95
        results.append({
            "effort": effort,
            "max_tokens": int(schedule[schedule.effort == effort].max_tokens.iloc[0]),
            "n_targets": len(ev),
            "n_high": n_high,
            "n_low": n_low,
            "n_responses": len(combined),
            "parse_rate": parse_rate,
            "max_tokens_stop_rate": stop_rate,
            "coverage": coverage,
            "high_coverage": high_coverage,
            "low_coverage": low_coverage,
            "miss_rate": miss_rate,
            "false_alarm_rate": false_alarm_rate,
            "balanced_error_rate": balanced_error,
            "mae_answered_only": mae,
            "rmse_answered_only": rmse,
            "median_repeat_sd": float(np.median(repeat_sds)) if repeat_sds else np.nan,
            "input_tokens": int(input_tokens.sum()),
            "output_tokens": int(output_tokens.sum()),
            "estimated_cost_usd": cost,
            "eligible": eligible,
        })

    result = pd.DataFrame(results)
    effort_order = {e: i for i, e in enumerate(EFFORTS)}
    result["_effort_order"] = result.effort.map(effort_order)
    eligible = result[result.eligible].sort_values(
        ["balanced_error_rate", "mae_answered_only", "median_repeat_sd", "_effort_order"],
        na_position="last",
    )
    recommendation = str(eligible.iloc[0].effort) if len(eligible) else None
    result["recommended"] = result.effort == recommendation if recommendation else False
    result = result.sort_values("_effort_order").drop(columns=["_effort_order"])
    result.to_csv(out_path, index=False)

    summary_path = out_path.with_suffix(".md")
    lines = [
        "# Opus 5.5 effort calibration results",
        "",
        "**Development-only. Not confirmatory evidence and not the competition dataset.**",
        "",
        f"- Model: {OPUS_55_MODEL_ID}",
        f"- API version: {ANTHROPIC_API_VERSION}",
        f"- Western targets: {N_WEST_TARGETS} (20 high, 20 low at {THRESHOLD} µg/m³)",
        "- Conditions: arm_b only; three independent repeats per target and effort",
        f"- Efforts: {', '.join(EFFORTS)}",
        "- Selection rule: among settings with parse rate >=95%, max_tokens stop rate <1%, and coverage >=95%, minimize balanced error rate; tie-break by answered-case MAE, median repeat SD, then lower effort.",
        f"- Recommendation: **{recommendation or 'none; no effort met the quality gates'}**. Both partners must review the result and approve a new protocol freeze.",
        "",
        result.to_string(index=False),
        "",
        "MAE and RMSE use answered predictions only; missingness is separately reported and high-day missing answers count as misses. No p-values or confirmatory inference are produced.",
    ]
    summary_path.write_text("\n".join(lines), encoding="utf-8")
    print(result.to_string(index=False))
    print(f"\nRecommendation: {recommendation or 'none'}")
    print(f"CSV: {out_path}")
    print(f"Summary: {summary_path}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("inputs")
    b.add_argument("prompts")
    b.add_argument("out_dir")
    b.add_argument("--seed", type=int, default=20261210)
    s = sub.add_parser("score")
    s.add_argument("calibration_dir")
    s.add_argument("scoring_key")
    s.add_argument("out")
    args = ap.parse_args()
    if args.cmd == "build":
        build(args.inputs, args.prompts, args.out_dir, args.seed)
    else:
        score(args.calibration_dir, args.scoring_key, args.out)


if __name__ == "__main__":
    main()
