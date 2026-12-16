"""Step 13: write the analysis plan and freeze it (with the comparator predictions,
the prompts and the raw EPA archive hashes) BEFORE any AI generation. v11.

v18.2: the plan fixes provider, exact model snapshot, API version, temperature,
max tokens, repeats, order seed, total HTTP attempts, retry-policy version/hash,
generator hash and the hash of PROTOCOL_APPROVAL.md; --mode confirmatory
refuses unless every setting is fixed and the record says "approved". Q2 is a
descriptive sensitivity only; Q1 carries a stated assumption and a tipping
point (16_rare_effect_stress.py); ceiling recovery is a key secondary;
episode-level sensitivity intervals cluster on families.

PRIMARY POPULATION (defined once, here; 10_score.py enforces it from the plan):
Western states, adjudicated wildfire-smoke episodes, ALL months; May-October
and July-October as pre-specified season sensitivities. PROPOSED, for the team
to confirm by Dec 15. Why no calendar window in v9: on 2018-2020 West
smoke-supported USG+ days, November (238, the 2018 Camp Fire) outnumbers July
(78), and the one confirmatory candidate outside May-October (E029, Jan 7-10,
2025, California) matches the dates of the Los Angeles fires. Adjudication, not
a calendar, should decide whether smoke is wildfire smoke. The pilot plan sets
no eligibility column (the 2020 pilot has no adjudicated episodes); the
confirmatory plan sets eligibility_column = "adjudicated_wildfire".

INFERENCE (v10): the estimand is the mean over analysis units of the
within-unit paired miss-rate difference (equal unit weight). Unit: region x
date in the pilot; adjudicated smoke-event family in the confirmatory study,
with episode and site-day weighting as sensitivity estimands.
  Q1 (does AI miss more?): the 95% unit t interval excludes 0 AND the exact
     sign-flip test gives p < 0.05. Worst simulated false-positive rate with no
     true difference: 4.0%.
  Q2 (is the gap within 5 / 9 points?): the 98% studentized bootstrap interval
     sits inside the bound. v9 used a 90% interval; v10's simulation, with the
     scenario calibrated so the true gap sits exactly at the bound, showed that
     rule falsely claiming equivalence in up to 18% of runs when AI misses on
     the same days as IDW. The 98% bootstrap-t holds 2.4-3.2%, and it can
     rarely succeed with 22-23 families (about 3% at 5 points, 17% at 9 points
     with no true difference). We freeze the rule that holds its error rate and
     say so in advance.
  The published 95% interval is the unit t interval. Its simulated coverage of
  the realized difference ranges from 0.79 (AI and IDW failing on the same
  days, days clustered in blocks of 5) to 1.00; it is labeled "nominal 95%".
  Coverage of a population of possible smoke families falls to 0.74 (all
  months; 0.68 May-October) when the effect is rare and large, so the
  confirmatory claim is about these events, not smoke events in general.
The guard also needs 5+ units where AI and IDW differ and nonzero spread.

EQUIVALENCE (v8, after the ChatGPT v7 audit): Q2 is reported at TWO pre-declared
bounds, +/-5 and +/-9 percentage points, and neither is a safety claim. v9 fixes
both as constants: changing the season does not re-derive them (the instrument
rate is reported for each window as context only).
  9 points: a fixed tolerance, chosen before any AI output and not derived
     from data. History: v7-v8 tied it to an 8.9% instrument rate; v9 found
     that a third of those "pairs" were raw and corrected streams of one
     Teledyne T640X and reported 12.6%; the ChatGPT v9 audit then showed the
     same raw streams (method codes 236/238) were still in the data, and v10
     drops them before pairing. v10 rates (2018-2020, second monitor below 35.5
     when the first reads USG+): 11.6% West July-October, 8.3% of those on
     smoke-supported days, 8.1% West all months smoke-supported, and 21.5% when
     each region x date counts equally. The measured rate moves from 8% to 22%
     with the subset and the weighting, so it cannot justify any one bound, and
     v10 withdraws the v9 sentence "9 is stricter than measured instrument
     disagreement" (false for the smoke-supported subsets).
     Instrument disagreement is a conditional rate between instruments. It is
     NOT the same quantity as an acceptable gap between two estimation
     methods' miss rates, so v8 dropped the v7 wording "within measurement noise".
  5 points: a stricter bound, about a 30% relative increase on IDW's historical
     site-day miss rate (16.7%).
The AI-to-IDW ratio of miss rates is reported beside every difference, so a gap
of 8 points on a base of 17% (a 47% relative increase) is visible as such.
EPA uses collocated monitors to measure precision (40 CFR Part 58, Appendix A),
not to set tolerances between algorithms. Our pairs are any two FRM/FEM POCs at
one site; most mix technologies (filter vs continuous), and we do NOT claim they
are the designated QA collocated pairs. Same-method and mixed-method pairs are
reported separately.

INFERENCE GUARD (v8, extended in v9): Q1 and Q2 are stated only if at least 20
units contribute smoke-supported USG+ days, at least 5 of them show any AI-IDW
difference, fewer than 5% of bootstrap draws are empty and the spread is
nonzero; otherwise the scorer prints "descriptive only".
Percentile cluster bootstraps under-cover with few clusters (Cameron and Miller,
2015). The 2020 pilot has 31 region x date clusters but few smoke-supported
USG+ days, so treat its verdict as an engineering check. v10 confirmatory
candidates (West, eligible before adjudication): all months 52 episodes in 23
families (15 with 10+ site-days); May-October 51 in 22; July-October 46 in 17.
At 17 families the July-October sensitivity is below the 20-unit guard, so it
can only be descriptive.

Computation (pre-2021 data only, the same QC as 01_site_days.py): every site-day
with 2+ POCs; for each ordered pair (A, B), among days A >= 35.5, the share B <
35.5. Also cluster-weighted (each region x date counts equally), because the
confirmatory analysis weights episodes equally.

Change log: Nov 25 draft margin 14 points (all regions), switched to 9 (primary
population) before any AI output; v8 adds the 5-point bound, removes the
measurement-noise claim, records monitor methods, adds the inference guard and
raw-archive hashes. No AI output existed at any of these changes.

Outputs: collocated_disagreement.csv, raw_sources_manifest.csv, analysis_plan.json,
and evaluation_manifest.json (now freezing the scoring key, the plan, the
comparator predictions and the raw-source manifest).

Usage: python 13_freeze_plan.py daily_88101_2018.csv daily_88101_2019.csv daily_88101_2020.csv
           --comparator comparator_predictions.csv [--eval-manifest evaluation_manifest.json]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("daily", nargs="*")
ap.add_argument("--comparator", default=None)
ap.add_argument("--eval-manifest", default="evaluation_manifest.json")
ap.add_argument("--prompts", default="prompts.jsonl")
ap.add_argument("--simulation", default="inference_simulation.csv")
ap.add_argument("--hms-cache", default=None, help="folder of hms_smoke<YYYYMMDD>.zip files for the smoke-supported subset")
ap.add_argument("--stress", default="rare_effect_stress.csv")
# v11: generation settings the generator and scorer enforce. Leave unset for the engineering pilot;
# a confirmatory freeze refuses unless every one is fixed and PROTOCOL_APPROVAL.md says "approved".
ap.add_argument("--mode", choices=["engineering_pilot", "confirmatory"], default="engineering_pilot")
ap.add_argument("--provider", choices=["anthropic", "openai"], default=None)
ap.add_argument("--model", default=None,
                help="exact pinned model ID; Claude 4.6+ dateless IDs are pinned snapshots, not moving aliases")
ap.add_argument("--temperature", type=lambda s: "omit" if str(s).lower() == "omit" else float(s), default=None,
                help='a number, or "omit" for models that take no temperature (Claude 4.6 generation and later)')
def _max_tokens(v):
    """v18.3: an integer cap, or "unfrozen" (engineering calibration only: effort-specific caps are measured
    before approval and frozen in the confirmatory plan)."""
    if str(v).lower() == "unfrozen":
        return None
    return int(v)


ap.add_argument("--max-tokens", type=_max_tokens, default=None,
                help="integer output cap, or 'unfrozen' for the engineering plan during effort calibration")
ap.add_argument("--effort", default=None, choices=["default", "low", "medium", "high", "xhigh", "max"],
                help="v13: Anthropic output_config.effort, or default (not sent)")
ap.add_argument("--frame-estimator", default="known_frame_idw", choices=["known_frame_idw", "paired"],
                help="v14: estimator behind the FRAME RESULT (PROPOSED: known_frame_idw)")
ap.add_argument("--thinking", default=None, choices=["default", "disabled", "adaptive", "between_tools"],
                help="v13: Anthropic thinking mode, or default (not sent)")
ap.add_argument("--order-seed", type=int, default=None)
ap.add_argument("--api-version", default=None, help="Anthropic API version header; freeze explicitly for confirmatory runs")
ap.add_argument("--max-attempts", type=int, default=None, help="total HTTP attempts per request, including the first attempt")
ap.add_argument("--approval", default=os.path.join("..", "PROTOCOL_APPROVAL.md"))
ap.add_argument("--sample-manifest", default=None, help="confirmatory: PRIVATE_manifest.json from the sampler")
ap.add_argument("--detector", default=None,
                help="v12 PROPOSED: detector_predictions.csv from 17_detection_benchmark.py (secondary, flags only)")
ap.add_argument("--population", choices=["primary", "supplement"], default="primary",
                help="v12: supplement = the localized-extremes roster, frozen and scored separately, descriptive only")
ap.add_argument("--reuse-collocated", action="store_true",
                help="reuse collocated_disagreement.csv instead of rereading the 2018-2020 archives (recorded)")
ap.add_argument("--refresh-code-hashes-only", action="store_true",
                help="engineering-only: refresh runtime code hashes in evaluation_manifest.json without changing analysis_plan.json or scientific inputs")
a = ap.parse_args()

if a.refresh_code_hashes_only:
    # This is a technical integrity refresh, NOT a new scientific freeze. It is allowed
    # only for the unapproved engineering plan; confirmatory plans require the full
    # approval-bound freeze below.
    plan_path = "analysis_plan.json"
    manifest_path = a.eval_manifest
    if not os.path.exists(plan_path) or not os.path.exists(manifest_path):
        sys.exit("REFUSED: engineering code-hash refresh needs analysis_plan.json and evaluation_manifest.json")
    plan = json.load(open(plan_path))
    if plan.get("mode") != "engineering_pilot":
        sys.exit("REFUSED: code-hash-only refresh is limited to engineering_pilot; confirmatory mode requires the full approved freeze")
    em = json.load(open(manifest_path))

    def _file_sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    # Refuse to bless changed scientific inputs or a changed plan. Those require the
    # full protocol/freeze workflow and, in confirmatory mode, both partners' approval.
    immutable = {
        "scoring_key_sha256": "scoring_key.csv",
        "inputs_sha256": "pilot_inputs.csv",
        "prompts_sha256": a.prompts,
        "analysis_plan_sha256": plan_path,
        "comparator_predictions_sha256": "comparator_predictions.csv",
        "raw_sources_manifest_sha256": "raw_sources_manifest.csv",
    }
    for field, file_path in immutable.items():
        if not os.path.exists(file_path) or em.get(field) != _file_sha(file_path):
            sys.exit(f"REFUSED: {file_path} is missing or {field} no longer matches; use the full freeze workflow")

    code_files = {
        "scorer_sha256": "10_score.py",
        "bootstrap_lib_sha256": "bootstrap_lib.py",
        "protocol_lib_sha256": "protocol_lib.py",
        "validator_sha256": "validate_v5.py",
        "aggregate_lib_sha256": "aggregate_lib.py",
        "generator_sha256": "09_generate.py",
        "retry_policy_sha256": "retry_policy.py",
        "memorization_probe_sha256": "19_memorization_probe.py",
    }
    changed = {}
    for field, file_path in code_files.items():
        if not os.path.exists(file_path):
            sys.exit(f"REFUSED: runtime code file missing: {file_path}")
        value = _file_sha(file_path)
        if em.get(field) != value:
            changed[field] = {"previous": em.get(field), "current": value}
    if not changed:
        print("CODE HASHES ALREADY CURRENT: evaluation manifest and scientific plan unchanged.")
        sys.exit(0)
    em.update({field: item["current"] for field, item in changed.items()})
    em["code_hash_refresh"] = {
        "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "scope": "engineering runtime code hashes only; scientific inputs, analysis plan, hypotheses and protocol approval unchanged",
        "updated_fields": sorted(changed),
    }
    json.dump(em, open(manifest_path, "w"), indent=2)
    print("ENGINEERING CODE-HASH REFRESH ONLY; analysis_plan.json and scientific inputs were not changed.")
    for field, item in changed.items():
        print(f"  {field}: {item['previous']} -> {item['current']}")
    sys.exit(0)

if not a.daily:
    ap.error("daily input CSVs are required unless --refresh-code-hashes-only is used")
if not a.comparator:
    ap.error("--comparator is required unless --refresh-code-hashes-only is used")
INFERENCE_FRAME_EST = a.frame_estimator  # v14
from protocol_lib import check_approval, config_sha, load_config, parse_approval  # noqa: E402
from protocol_lib import sha as psha  # noqa: E402
from retry_policy import RETRY_POLICY_VERSION, DEFAULT_MAX_ATTEMPTS  # noqa: E402
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "episodes")))
from aqs_method_lib import EPA_METHODS_SNAPSHOT, load_method_classes, validate_method_codes  # noqa: E402
METHOD_CLASSES = load_method_classes()
CFG = load_config()


def pinned_model(provider, model):
    """v13: Anthropic model IDs from the 4.6 generation on are pinned snapshots without a date
    (docs: Model IDs and versioning); earlier dateless names are aliases that move. OpenAI dated
    snapshots end in -YYYY-MM-DD."""
    m = str(model or "")
    if re.search(r"(latest|preview)$", m):
        return False
    if provider == "anthropic":
        if re.search(r"-20\d{6}$", m):
            return True
        v = re.search(r"claude-[a-z]+-(\d+)(?:-(\d+))?$", m)
        return bool(v) and (int(v.group(1)), int(v.group(2) or 0)) >= (4, 6)
    if provider == "openai":
        return bool(re.search(r"-20\d\d-\d\d-\d\d$", m))
    return False
DEFAULT_ANTHROPIC_API_VERSION = "2026-10-21"
API_VERSION = (a.api_version or DEFAULT_ANTHROPIC_API_VERSION) if a.provider == "anthropic" else "not_applicable"
MAX_ATTEMPTS = a.max_attempts if a.max_attempts is not None else DEFAULT_MAX_ATTEMPTS
if isinstance(MAX_ATTEMPTS, bool) or not isinstance(MAX_ATTEMPTS, int) or not 1 <= MAX_ATTEMPTS <= 10:
    sys.exit("REFUSED: --max-attempts must be an integer from 1 through 10")
if a.api_version is not None and a.provider != "anthropic":
    sys.exit("REFUSED: --api-version applies only to the Anthropic provider")
if a.provider == "anthropic":
    try:
        dt.date.fromisoformat(API_VERSION)
        if not re.fullmatch(r"20\d{2}-\d{2}-\d{2}", API_VERSION):
            raise ValueError(API_VERSION)
    except ValueError:
        sys.exit(f"REFUSED: invalid Anthropic API version {API_VERSION!r}; use YYYY-MM-DD")
    if API_VERSION >= "2026-10-21" and a.temperature != "omit":
        sys.exit("REFUSED: Anthropic API version 2026-10-21 and later remove temperature; use --temperature omit")
    if a.model == "claude-haiku-5-5" and a.temperature != "omit":
        sys.exit("REFUSED: Claude Haiku 5.5 requires temperature to be omitted")
    if a.model == "claude-haiku-5-5" and a.thinking == "disabled" and a.effort in ("xhigh", "max"):
        sys.exit("REFUSED: Claude Haiku 5.5 does not support disabled thinking with xhigh or max effort")
RETRY_POLICY_SHA256 = psha("retry_policy.py")
USG, BOUNDS, MIN_UNITS, MIN_DISCORDANT, MAX_EMPTY_DRAWS = 35.5, [5, 9], 20, 5, 0.05
approval_status = parse_approval(a.approval)[0] if os.path.exists(a.approval) else "not approved"
SAMPLE = None
if a.mode == "confirmatory":
    missing = [k for k in ("provider", "model", "temperature", "max_tokens", "order_seed", "effort", "thinking", "max_attempts")
               if getattr(a, k) is None]
    if a.provider == "anthropic" and a.api_version is None:
        missing.append("api_version")
    if missing:
        sys.exit(f"REFUSED: a confirmatory freeze needs every generation setting; missing {missing}")
    if not pinned_model(a.provider, a.model):
        sys.exit(f"REFUSED: {a.model!r} is an alias, not a pinned model ID. Anthropic: dateless IDs are pinned "
                 "only from the 4.6 generation on (claude-haiku-5-5 is pinned; claude-haiku-4-5 is an alias of "
                 "claude-haiku-4-5-20251001). OpenAI: use a dated snapshot")
    if not a.sample_manifest or not os.path.exists(a.sample_manifest):
        sys.exit("REFUSED: a confirmatory freeze needs --sample-manifest (the sampler's PRIVATE_manifest.json)")
    SAMPLE = json.load(open(a.sample_manifest))
    if "SIZING" in str(SAMPLE.get("label", "")).upper():
        sys.exit("REFUSED: that sample is a pre-adjudication sizing run")
    # v12: signed rows, each dated by both partners, bound to the files and settings being frozen
    probs = check_approval(a.approval, expect={
        "Design configuration": config_sha(), "Prompts": psha(a.prompts), "Comparator predictions": psha(a.comparator),
        "Generation": [
            f"{a.provider} {a.model}",
            f"API version {API_VERSION}",
            f"temperature {'omitted' if a.temperature == 'omit' else a.temperature}",
            f"effort {a.effort}",
            f"thinking {a.thinking}",
            f"max tokens {a.max_tokens}",
            "3 repeats",
            f"order seed {a.order_seed}",
            f"max attempts {MAX_ATTEMPTS}",
            f"retry policy {RETRY_POLICY_VERSION}",
        ],
        "Episode list": SAMPLE.get("registry_sha256"),
        "Sampling design": f"seed {SAMPLE.get('seed')}",
        # v14: the open-high cap ("all" = census of every eligible high site-day) is part of the design
        **({"Primary contrast and metric": "known-frame"} if INFERENCE_FRAME_EST == "known_frame_idw" else {}),
        "Secondary detection benchmark": psha(a.detector) if a.detector else "drop",
        "Neighbor radius decision": f"{CFG['neighbor_max_km']:g} km"})
    if probs:
        sys.exit("REFUSED: PROTOCOL_APPROVAL.md does not approve exactly what is being frozen:\n  " + "\n  ".join(probs))
    # v12: every refusal happens BEFORE analysis_plan.json or the manifest is written, so a refused
    # freeze leaves the previous files untouched
    em = json.load(open(a.eval_manifest))
    # v12: the inputs must come from the confirmatory bridge (07_context.py on a PRIVATE_ sample) and be
    # built under the same design_config.json that is being frozen.
    if em.get("kind") != "confirmatory":
        sys.exit("REFUSED: the evaluation manifest was not built from a confirmatory sample (07_context.py)")
    if em.get("design_config_sha256") != config_sha():
        sys.exit("REFUSED: the inputs were built under a different design_config.json; rebuild them")
    # v12 chain: approved registry hash -> sample manifest (registry, sample hashes) -> inputs and key
    if not SAMPLE.get("sample_sha256") or em.get("targets_sha256") != SAMPLE["sample_sha256"]:
        sys.exit("REFUSED: the inputs were not built from the sample this manifest describes")
    if SAMPLE.get("design_config_sha256") != config_sha():
        sys.exit("REFUSED: the sample was drawn under a different design_config.json")
    if em.get("population", "primary") != a.population or SAMPLE.get("population", "primary") != a.population:
        sys.exit(f"REFUSED: --population {a.population} differs from the sample's or the inputs' population")
    _cm = os.path.join(os.path.dirname(os.path.abspath(a.comparator)), "comparator_model.json")
    if not os.path.exists(_cm) or json.load(open(_cm)).get("design_config_sha256") != config_sha():
        sys.exit("REFUSED: rebuild the comparator (12_contextual_comparator.py) under the current design_config.json")
    if a.detector:
        _dm = os.path.join(os.path.dirname(os.path.abspath(a.detector)), "detector_model.json")
        if not os.path.exists(_dm) or json.load(open(_dm)).get("design_config_sha256") != config_sha():
            sys.exit("REFUSED: rebuild the detector (17_detection_benchmark.py) under the current design_config.json")
PRIMARY = {"regions": ["West"], "months": list(range(1, 13)), "eligibility_column": None,
           "confirmatory_eligibility_column": "adjudicated_wildfire",
           "season_sensitivities": {"May-October": [5, 6, 7, 8, 9, 10], "July-October": [7, 8, 9, 10]},
           "status": "PROPOSED: confirm or change by Dec 15"}
INFERENCE = {"analysis_unit": "cluster", "confirmatory_unit": "family_id",
             "estimand": "mean over units of the within-unit paired miss-rate difference (arm_b minus IDW)",
             "primary_method": "unit_t",
             "q1_rule": ("detectable only if the primary interval excludes 0 AND the sign-flip randomization "
                         "test over units gives p < 0.05 (v10; a t test alone can pass with very few nonzero "
                         "units). The sign-flip p is exact by full enumeration for 20 or fewer nonzero units and "
                         "Monte Carlo (200,000 flips, observed pattern counted) above that"),
             "q2_method": "bootstrap_t", "q2_interval_level": 0.98,
             "q2_basis": ("15_inference_simulation.py, v10: with the true gap exactly AT a bound and AI missing on "
                          "the same days as IDW plus a few more, a 90% t interval falsely showed equivalence in up "
                          "to 17.6% of runs (5 points) and 18.6% (9 points). Of nine method x level rules, only the "
                          "98% studentized bootstrap kept both at or below 5% (2.4% and 3.2%). Cost: with no true "
                          "difference it shows equivalence in about 3% of runs at 5 points and 17% at 9 points, "
                          "so a 'not shown' Q2 is the expected outcome and is not evidence of a gap"),
             "q1_basis": ("15_inference_simulation.py, v10: worst false-positive rate of the Q1 rule with no true "
                          "difference 4.0% (t interval plus sign-flip)"),
             "q1_assumption": ("v12: the 5% error rate assumes family differences are not dominated by rare, "
                               "extreme families the sample can miss. These differences lie in [-1, 1], so "
                               "distribution-free intervals exist (Hoeffding 1963; Romano and Wolf 2000; "
                               "Waudby-Smith and Ramdas 2024; they still assume independent families, v13 wording) and the scorer prints the conservative Hoeffding "
                               "interval beside the t interval; Bahadur and Savage (1956) concerns unbounded "
                               "variables only (v12 correction of the v11 text). 16_rare_effect_stress.py v12 "
                               "(real weights and IDW outcomes of the 200 km sizing sample, 22 families, "
                               "families resampled) found, for mean-zero mixtures: false claims 3-14% when the "
                               "rare effect is independent of risk or proportional to it; 31% when a large "
                               "benefit sits only in the families IDW never catches (every one of those false "
                               "claims says AI misses MORE); false claims that AI misses FEWER days at most 5.8%; "
                               "symmetric control 0.9-4.1%. Reported with every Q1 claim: the per-family dot "
                               "plot, the leave-one-out range, the tipping point and the Hoeffding interval"),
             "q1_tipping_point": ("number of unseen units at the most extreme possible difference (-1 or +1), "
                                  "and at the most extreme observed opposite-sign difference, that would put 0 "
                                  "back in the 95% interval; printed with the verdict"),
             "q2_role": ("v11: DESCRIPTIVE SENSITIVITY ONLY, never a headline or confirmatory claim. v12 stress "
                         "test: with the true mean exactly at a bound, false equivalence 0.2-5.3% across effect "
                         "structures; +/-9-point means carried by 10% of families are reachable only when the "
                         "effect is concentrated where it has the most room. With no true difference the rule "
                         "shows equivalence only 2.8% (5 pts) / 17.3% (9 pts) of the time"),
             "distribution_free_reference": ("v12 (key renamed v15; it was 'assumption_free_reference'): Hoeffding's 95% half-width for a mean of n independent values "
                                           "in [-1, 1] is 2 x sqrt(log(40) / (2n)): +/-0.579 for 22 families, "
                                           "+/-0.659 for 17. It is valid for every bounded distribution and "
                                           "conservative (sufficient, not necessary: betting intervals are "
                                           "narrower). The scorer reports it with the primary estimate so the "
                                           "price of the t interval's assumption is visible"),
             "q1_tipping_point_scope": ("v12: the tipping point re-runs the t interval only, not the sign-flip "
                                        "test or the guard, and it is an illustration, not a bound on unseen "
                                        "events"),
             "sensitivity_methods": ["percentile_bootstrap", "bootstrap-t (15_inference_simulation.py)"],
             "sensitivity_estimands": ["episode_id, equal weight", "site-day pooled"],
             "sensitivity_units": ["episode_id"],
             "sensitivity_units_interval": ("v11: mean over episodes; interval clustered on the confirmatory "
                                            "unit (family), t on families - 1 df, because episodes in one "
                                            "family share a smoke event"),
             "guard": {"min_units": MIN_UNITS, "min_discordant_units": MIN_DISCORDANT,
                       "max_share_empty_bootstrap_draws": MAX_EMPTY_DRAWS},
             "influence": "leave-one-unit-out; FRAGILE flag if dropping one unit changes Q1 or Q2",
             "basis": "15_inference_simulation.py coverage study; Cameron and Miller (2015); MacKinnon, Nielsen and Webb (2023)"}
# v12: a frozen radius wider than 150 km gets a 150 km common-target sensitivity (ChatGPT v11 audit)
INFERENCE["radius_sensitivity_km"] = 150 if CFG["neighbor_max_km"] > 150 else None
INFERENCE["radius_sensitivity_role"] = ("common-support subset of the frozen-radius run (targets with >= 3 neighbors "
                                        "within 150 km); both methods keep the inputs they saw; not a 150 km "
                                        "re-estimation, which would need new AI requests")
# v13 (ChatGPT v12 audit, adopted as a PROPOSAL for the team's approval row "Primary interpretation")
INFERENCE["primary_interpretation"] = "finite_frame"
INFERENCE["primary_interpretation_text"] = (
    "PROPOSED v13, wording corrected v15: the primary claim describes the reviewed historical frame: the "
    "family-weighted difference in smoke-supported 35.5-threshold-high site-day miss rates (arm_b minus IDW) across these families, "
    "with a conservative design-based sampling bound (bootstrap_lib.frame_hoeffding_halfwidth: SRSWOR within cells, valid "
    "whatever the values). With the v14 known-frame estimator the sampled outcome lies in [0, 1] (about "
    "±4.65 points at 200 km and cap 15 on the pre-review sizing frame (illustrative only; current config remains "
    "150 km until both partners decide); ±2.62 at open-high cap 30; no "
    "high-day design-sampling component under a census of highs); measurement, episode-adjudication, generation, "
    "selection and external-generalization uncertainties remain. The paired estimator's outcome lies in [-1, 1] "
    "(about ±9.3 points). It conditions on these families and on fixed potential AI answers under the "
    "frozen generation settings. The primary site-day estimate is the median of three repeats when at least "
    "two parse; a site-day with fewer than two valid repeats is unavailable. The three single-repeat estimates "
    "are reported separately as a generation-stability diagnostic. "
    "Equal family weighting means each reviewed event counts once; it does not by itself justify "
    "generalizing to future fires. The Q1 t and sign-flip rule becomes a generalization "
    "diagnostic: 16_rare_effect_stress.py shows false claims up to 31% when effects are concentrated, so it never "
    "carries a 5% guarantee. Reported beside both: the Taylor finite-frame interval (approximate; zero-spread "
    "cells counted), the per-family table and the share of site-days whose arm_b repeats straddle 35.5")
# v14 (ChatGPT v13 audit, PROPOSED for the approval row "Primary contrast and metric"): the known-frame
# estimator. 06_build_registry.py computes IDW for every frame site-day, so the frame IDW miss rate is exact;
# only the AI miss rate is estimated from the sample. Same estimand, a sampled outcome in [0, 1] instead of
# [-1, 1], so the conservative bound halves (about ±4.65 points at 200 km and cap 15; ±2.62 at open-high cap
# 30; zero sampling error under a census of highs). The paired estimator stays as the supporting analysis.
INFERENCE["frame_estimator"] = INFERENCE_FRAME_EST
INFERENCE["frame_estimator_text"] = (
    "PROPOSED v14: known_frame_idw = design-weighted arm_b miss rate minus the exact frame IDW miss rate "
    "(cell_idw_miss_rate from 07_sample_confirmatory.py, the same rounded IDW the scoring key holds). v15: if any "
    "cell's frame count disagrees with the sampled IDW calls, or a census cell does not reproduce its frame "
    "rate, the scorer STOPS; only with --accept-estimator-deviation does it report the paired estimator, "
    "labeled PROTOCOL DEVIATION in the verdict and the inference table (v14 fell back automatically, which "
    "let an unapproved estimator carry the primary result; ChatGPT v14 audit). The bound covers the design-based "
    "high-day sampling component only, conditional on selected reference values and realized outputs. Measurement, "
    "episode-adjudication, generation, selection and external-generalization uncertainties remain. The primary "
    "site-day output is the median of three repeats when at least two parse; single-repeat estimates and the repeat "
    "straddle share describe generation variability; generalization to other fires is the Q1 diagnostic.")
# v15 (ChatGPT v14 audit and Claude's instrument check), PROPOSED for the team's approval
INFERENCE["truth_instrument_sensitivity"] = (
    "PROPOSED v16.1, descriptive: classify target and every selected neighbor by EPA 88101 method code, not "
    "Method Name substring. Report target-class counts and a sensitivity that reselects both target reference "
    "and neighbors after excluding POC-days containing T640/T640X methods. The 0.75/0.60/0.50 T640-only "
    "multipliers are illustrative stress scenarios, not validated corrections. A full AI comparison under a "
    "changed neighbor network would require regenerated inputs, prompts and outputs; the audit's frame summary "
    "therefore does not claim an AI sensitivity result")
INFERENCE["memorization_probe_consequence"] = (
    "PROPOSED v15: 19_memorization_probe.py runs before generation with the frozen model settings. If it finds "
    "verbatim recall (main-group matches above the permutation null), the poster says so, the named arms' "
    "identifier effect is labeled 'may reflect recall', and the masked arm_b contrast is shown beside the "
    "primary contrast. An INCONCLUSIVE probe or a failed Iris positive control is reported as such")
# v16 (Gemini audit), PROPOSED for the "Integrity rules" approval row
INFERENCE["direction_rule"] = (
    "PROPOSED v16.1: the finite-frame bound covers the design-based high-day sampling component conditional on "
    "the selected reference values and realized outputs. State only a repeat-consistent descriptive direction "
    "when the bound excludes zero and all three single-repeat estimates have that sign. This is not a significance "
    "test, a practical-effect threshold or a winner declaration. Measurement, episode-adjudication, generation, "
    "selection and external-generalization uncertainties remain; a census of highs removes only the high-day "
    "design-sampling component. Unparsed high-day repeats count as misses; the manifest requires the full repeat grid")
INFERENCE["false_alarm_price"] = (
    "PROPOSED v16.1: pair the family-weighted primary miss result with family-weighted answered-case false-alarm "
    "rates on the same smoke-supported below-threshold site-days. Also report family-weighted missing-answer "
    "scenarios (all missing low answers quiet vs all alarms) and design-weighted answered-case scorecard rates. "
    "SEDI is design-weighted and conditional on answered low days; report low-day coverage and the two missingness "
    "scenarios separately. SEDI/missingness scenarios are descriptive, not another hypothesis test")
INFERENCE["reference_aggregation"] = (
    "The study-defined site-day reference is the median of retained POC-level 24-hour averages: median within each "
    "site/date/POC, then median across POCs. It is not claimed to be EPA's official combined site data record or "
    "NAAQS design-value input. POC is an AQS parameter-occurrence code; POC 1 does not identify the primary "
    "monitor. Before confirmatory generation, report maximum-POC and non-T640 sensitivities and, if authoritative "
    "date-ranged AQS primary-monitor periods are obtained, an Appendix N-inspired primary-POC/collocated-fallback "
    "sensitivity. Do not use lowest POC or a current-only primary flag as a historical proxy")
INFERENCE["comparator_information_limit"] = (
    "The contextual regression receives circularly encoded wind direction but compresses the individual neighbor "
    "values and bearings supplied to arm_b. arm_b minus ctx_reg must not be "
    "described as a fair model-class comparison. The shared-input comparison is arm_n_masked minus IDW")
INFERENCE["threshold_rule"] = (
    "35.5 ug/m3 is the 24-hour PM2.5 AQI breakpoint associated with the start of the USG band. Because the study "
    "reference is a median across POC-level site-day summaries, call outcomes 35.5-threshold-high site-days, not "
    "official EPA AQI-category days. EPA's AQI rules (40 CFR 58 App. G) truncate PM2.5 to one decimal before "
    "comparing; on the 0.1 grid that equals comparing the raw value. The sampler refuses any IDW in [35.4995, "
    "35.5), where 3-decimal rounding would disagree; none exists in the 2018-2025 data")
# v12 (ChatGPT v11 audit): confirmatory mode must switch the ACTIVE unit and eligibility column the
# scorer reads; v11 only stored them under separate "confirmatory_" keys, so they never took effect.
if a.mode == "confirmatory":
    PRIMARY["eligibility_column"] = PRIMARY["confirmatory_eligibility_column"]
    INFERENCE["analysis_unit"] = INFERENCE["confirmatory_unit"]
PRIMARY["years"] = CFG["confirmatory_years"] if a.mode == "confirmatory" else CFG["engineering_years"]
STATES = {"California": "West", "Oregon": "West", "Washington": "West", "Idaho": "West", "Montana": "West",
          "Nevada": "West", "Utah": "West", "Arizona": "West", "New Mexico": "West", "Colorado": "West",
          "North Carolina": "Southeast", "Virginia": "Southeast", "South Carolina": "Southeast",
          "Tennessee": "Southeast", "Georgia": "Southeast"}
cols = ["State Code", "County Code", "Site Num", "POC", "Sample Duration", "Date Local", "Event Type",
        "Observation Percent", "Arithmetic Mean", "State Name", "Method Code", "Method Name", "Latitude", "Longitude"]
EXCLUDED_METHODS = {236, 238}  # original T640/T640X streams; same rule as 01_site_days.py (v10)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


if not a.reuse_collocated:
    # ---------- raw archive provenance ----------
    raw = []
    for path in a.daily:
        year = os.path.basename(path).split("_")[-1][:4]
        assert int(year) <= 2020, "pre-2021 only"
        url = f"https://aqs.epa.gov/aqsweb/airdata/daily_88101_{year}.zip"
        zp = path[:-4] + ".zip"
        if os.path.exists(zp):
            raw.append({"file": os.path.basename(zp), "url": url, "sha256": sha(zp), "role": "archive as downloaded"})
        raw.append({"file": os.path.basename(path), "url": f"extracted from {url}", "sha256": sha(path),
                    "role": "extracted CSV read by 01_site_days.py and 13_freeze_plan.py"})
    pd.DataFrame(raw).to_csv("raw_sources_manifest.csv", index=False)

    # ---------- collocated FRM/FEM pairs ----------
    frames = []
    for path in a.daily:
        d = pd.read_csv(path, usecols=cols, low_memory=False)
        d = d[d["State Name"].isin(STATES)]
        d = d[d["Sample Duration"].isin(["24 HOUR", "24-HR BLK AVG"])]
        d = d[d["Event Type"].fillna("None") != "Excluded"]
        d = d[d["Observation Percent"] >= 75]
        method_codes = pd.to_numeric(d["Method Code"], errors="coerce")
        if method_codes.isna().any():
            sys.exit(f"{path}: retained rows have missing/non-numeric AQS Method Code")
        try:
            validate_method_codes(method_codes, METHOD_CLASSES)
        except ValueError as exc:
            sys.exit(f"{path}: {exc}")
        d["Method Code"] = method_codes.astype(int)
        d = d[~d["Method Code"].isin(EXCLUDED_METHODS)]
        d["site"] = (d["State Code"].astype(str).str.zfill(2) + "-" + d["County Code"].astype(str).str.zfill(3)
                     + "-" + d["Site Num"].astype(str).str.zfill(4))
        frames.append(d.groupby(["site", "Date Local", "POC"]).agg(
            pm=("Arithmetic Mean", "median"), state=("State Name", "first"), method=("Method Code", "first"),
            method_class=("Method Code", lambda x: METHOD_CLASSES[int(x.iloc[0])]),
            lat=("Latitude", "first"), lon=("Longitude", "first")).reset_index())
    p = pd.concat(frames)
    p["n"] = p.groupby(["site", "Date Local"]).POC.transform("nunique")
    p = p[p.n >= 2]
    pairs = p.merge(p.drop(columns=["lat", "lon"]), on=["site", "Date Local"], suffixes=("_a", "_b"))
    pairs = pairs[pairs.POC_a != pairs.POC_b]
    # Raw T640/T640X codes 236/238 are excluded before pairing. Keep an explicit
    # code-pair guard rather than inferring instrument identity from Method Name text.
    raw_corrected_pairs = {(236, 736), (736, 236), (238, 738), (738, 238)}
    pairs["same_instrument_streams"] = [((int(x), int(y)) in raw_corrected_pairs)
                                         for x, y in zip(pairs.method_a, pairs.method_b)]

    pairs["region"] = pairs.state_a.map(STATES)
    pairs["month"] = pd.to_datetime(pairs["Date Local"]).dt.month
    pairs["median_pair"] = (pairs.pm_a + pairs.pm_b) / 2
    pairs["same_method"] = pairs.method_a == pairs.method_b
    pairs["cluster"] = pairs.region + "|" + pairs["Date Local"]
    streams = pairs[pairs.same_instrument_streams & (pairs.pm_a >= USG)]
    assert streams.empty, "236/238 rows survived; the v10 exclusion should leave no raw-vs-corrected pairs"
    pairs = pairs[~pairs.same_instrument_streams]
    base = pairs[pairs.pm_a >= USG].copy()
    base["smoke"] = False
    if a.hms_cache:  # v10: smoke-supported subset (Medium/Heavy HMS plume over the site that day)
        import geopandas as gpd
        import zipfile
        RANKS = {"Light": 1, "Medium": 2, "Heavy": 3}
        for date, g in base.groupby("Date Local"):
            zp = os.path.join(a.hms_cache, f"hms_smoke{date.replace('-', '')}.zip")
            if not os.path.exists(zp):
                continue
            with zipfile.ZipFile(zp) as z:
                shp = [n for n in z.namelist() if n.endswith(".shp")][0]
            hm = gpd.read_file(f"zip://{zp}!{shp}")
            hm = (hm.set_crs(4326) if hm.crs is None else hm).to_crs(4326)
            hm = hm.assign(rank=[RANKS.get(str(v).strip().title(), 1) for v in hm["Density"]])[["rank", "geometry"]]
            pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(g.lon, g.lat), crs=4326, index=g.index)
            j = gpd.sjoin(pts, hm, predicate="within", how="left").groupby(level=0)["rank"].max()
            base.loc[j.index, "smoke"] = j.fillna(0) >= 2
    prim = base[base.region.isin(PRIMARY["regions"]) & base.month.isin([7, 8, 9, 10])]  # instrument context window


    def summary(name, d, weighting="ordered pair"):
        miss = (d.pm_b < USG).astype(float)
        rate = float(miss.groupby(d.cluster).mean().mean()) if weighting == "cluster" else float(miss.mean())
        return {"subset": name, "weighting": weighting, "ordered_pairs_A_usg": len(d),
                "site_days": d[["site", "Date Local"]].drop_duplicates().shape[0], "clusters": d.cluster.nunique(),
                "B_misses": int(miss.sum()), "instrument_miss_rate": rate}


    rows = [summary("all collocated USG+ (A >= 35.5)", base),
            summary("West, July-October (bound context)", prim),
            summary("West, July-October, each region x date counts equally", prim, "cluster"),
            summary("West, July-October, same method code (closest to QA precision pairs)", prim[prim.same_method]),
            summary("West, July-October, different method codes", prim[~prim.same_method]),
            summary("West, May-October", base[(base.region == "West") & base.month.between(5, 10)]),
            summary("West, all months", base[base.region == "West"]),
            summary("Southeast", base[base.region == "Southeast"]),
            summary("West, July-October, smoke-supported (Medium/Heavy HMS over the site)", prim[prim.smoke]),
            summary("West, all months, smoke-supported", base[(base.region == "West") & base.smoke]),
            summary("pair median 35.5-55.4 (near the line)", base[base.median_pair.between(USG, 55.4)])]
    dis = pd.DataFrame(rows)
    dis.to_csv("collocated_disagreement.csv", index=False)
    print(dis.round(4).to_string(index=False))
    mix = prim.groupby(["method_name_a", "method_name_b"]).size().sort_values(ascending=False).head(5)
    print("\nMost common method pairs in the primary population:\n" + mix.to_string())
else:
    dis = pd.read_csv("collocated_disagreement.csv")  # reused as-is; recorded in the plan
    print("Reusing collocated_disagreement.csv and raw_sources_manifest.csv (--reuse-collocated)")
rate = float(dis.iloc[1].instrument_miss_rate)
bounds = BOUNDS
print(f"\nSame-site FRM/FEM POC-series discordance (West, July-October) {rate:.4f}; not a verified QA-collocation rate; Q2 bounds fixed at {bounds} points")

plan = {
    "thresholds": {"usg": 35.5, "unhealthy": 55.5},
    "primary_population": PRIMARY,
    "inference": INFERENCE,
    "ceiling_diagnostic": ("exploratory, input-known: misses and false alarms split by whether every neighbor "
                           "reads below 35.5 (IDW cannot flag those days) or at least one reads at or above it"),
    "threshold_rounding": ("raw daily means compared with 35.5; EPA's one-decimal truncation cannot change this "
                           "call, because trunc(x) >= 35.5 exactly when x >= 35.5"),
    "reference_aggregation": ("the study-defined site-day reference is the median of retained POC-level 24-hour "
                              "averages: median within site/date/POC, then median across POCs. It is not claimed to be "
                              "EPA's official combined site data record or NAAQS design-value input. POC is an AQS "
                              "parameter-occurrence code; POC 1 does not identify the primary monitor. Before "
                              "confirmatory generation, report maximum-POC and non-T640 sensitivities and, if "
                              "authoritative date-ranged AQS Primary Monitor Periods are obtained, an Appendix N-inspired "
                              "primary-POC/collocated-fallback sensitivity. Do not use lowest POC or current-only flags "
                              "as historical proxies"),
    "identifier_masking": ("arm_n_masked and arm_b_masked omit explicit place, region, month and date identifiers; "
                           "they are identifier-masked, not guaranteed unidentifiable, because contextual values may still "
                           "permit event or location inference"),
    "primary": {"contrast": "arm_b - idw", "metric": "miss_usg_smoke",
                "hypothesis": "directional: AI misses more",
                "difference_test": "two-sided 95% unit t interval excludes 0 and sign-flip p < 0.05 (see inference.q1_rule)",
                "equivalence_test": (f"DESCRIPTIVE SENSITIVITY ONLY (inference.q2_role): whether the 98% studentized "
                                     f"(bootstrap-t) unit interval sits inside +/-bound, for each of {bounds} points. "
                                     "No error-rate guarantee: rare extreme families can defeat it"),
                "also_reported": "ratio of miss rates (condition / IDW)"},
    "key_secondary": [{"contrast": "arm_n_masked - idw", "why": "same neighbor values and distances are supplied to both methods; shared-input comparison"},
                      {"contrast": "ceiling recovery, every arm",
                       "definition": ("smoke-supported 35.5-threshold-high study-defined site-days whose eligible neighbors ALL read below 35.5: "
                                      "share each method flags (unit-weighted, missing answers count as misses), "
                                      "with the false-alarm rate on smoke-supported below-line days in the same "
                                      "stratum (bounds: missing answers counted as quiet, then as alarms), "
                                      "the units contributing, and unavailable counts"),
                       "why": ("IDW cannot flag these days by construction; the denominator and miss count are "
                               "recomputed for the frozen radius and adjudicated frame. The question is whether AI "
                               "can, and at what false-alarm cost (v11, after the ChatGPT v10 audit)"),
                       "inference": "descriptive with denominators and unit counts; no hypothesis test"}],
    "multiplicity": ("one confirmatory test (the primary contrast, Q1). Key secondaries are reported with "
                     "unadjusted intervals labeled as such; Q2 and everything exploratory make no claims"),
    "exploratory": ["arm_a - idw", "environment effect", "identifier effect", "INTERACTION", "ctx_reg - idw",
                    "arm_b - ctx_reg (unequal information: regression compresses individual neighbor values and bearings)",
                    "failure analysis", "compression slope", "all secondary metrics",
                    "everything in the all-regions-and-months view"],
    "equivalence_margins": [b / 100 for b in bounds],
    "equivalence_margin_basis": {
        "5": "stricter bound: about a 29% relative increase on IDW's historical site-day miss rate (17.0%, v10 rebuild)",
        "9": ("pre-declared tolerance, fixed before any AI output and not derived from data. Instrument "
              f"disagreement is context only: West July-October {rate:.4f}, smoke-supported subsets "
              f"{float(dis.iloc[8].instrument_miss_rate):.4f} (July-October) and "
              f"{float(dis.iloc[9].instrument_miss_rate):.4f} (all months), cluster-weighted "
              f"{float(dis.iloc[2].instrument_miss_rate):.4f}. No safety or measurement-noise claim")},
    "weighting": "equal weight per unit (pilot: region x date; confirmatory: adjudicated smoke-event family)",
    "bootstrap": {"draws": 2000, "seed": 2026, "resample": "units with replacement, each draw relabeled",
                  "role": "sensitivity interval and the empty-draw/zero-spread guard; not the primary interval"},
    "mode": a.mode,
    "population": a.population,
    "population_role": ("primary: the only population with a Q1 verdict" if a.population == "primary" else
                        "SUPPLEMENT (v12): localized extremes the three-site screen drops; descriptive only, "
                        "never pooled with the primary, no Q1 or Q2 verdict"),
    "design_config": CFG, "design_config_sha256": config_sha(),
    "design_notes": {  # v12 wording the team uses in the portfolio (ChatGPT v11 audit)
        "radius": ("the neighbor radius sets which monitors a method may use; if 200 km, this is a sparse-network "
                   "stress design, not an optimal interpolation distance (pilot/radius_validation.csv)"),
        "footprint": ("the footprint (150 km of a same-day episode high) sets which below-line days enter; those "
                      "days are a conditional comparison set near an event, not ordinary clean days, and the "
                      "false-alarm rates depend on it (episodes/footprint_sensitivity.csv)"),
        "outcome": "total measured PM2.5 under smoke-supported conditions, not wildfire-attributed PM2.5"},
    "sample": SAMPLE,
    "collocated_table": "reused from file" if a.reuse_collocated else "recomputed from the 2018-2020 archives",
    "repeats": 3,
    "generation": {"provider": a.provider, "model": a.model, "temperature": a.temperature,
                   "max_tokens": a.max_tokens, "order_seed": a.order_seed, "repeats": 3,
                   "effort": a.effort, "thinking": a.thinking,
                   "api_version": API_VERSION if a.provider else None, "max_attempts": MAX_ATTEMPTS,
                   "retry_policy_version": RETRY_POLICY_VERSION,
                   "retry_policy_sha256": RETRY_POLICY_SHA256,
                   "model_training_cutoff": "2026-06" if a.model == "claude-opus-5-5" else "not_applicable",
                   # v18.3: the Dec 11 decisions, previously hand-edited into analysis_plan.json, now generated here
                   "settings_note": ("Claude Opus 5.5 selected as the primary Anthropic model (claude-opus-5-5, pinned "
                                     "dateless model ID). Training-data cutoff: June 2026. Adaptive thinking is always "
                                     "on; temperature is omitted; API version 2026-10-21. Intended primary effort is "
                                     "max with a 65,536-token starting cap. Medium/high/xhigh/max development sweep is "
                                     "sensitivity and operational calibration only, not effort selection: all 2020 "
                                     "development targets predate the model cutoff and may have appeared in training "
                                     "data. The 20-request effort smoke and 170-case memorization probe precede the "
                                     "3,000-request sensitivity sweep. No confirmatory generation is authorized by "
                                     "this engineering plan."),
                   "generator_sha256": sha("09_generate.py"), "design_config_sha256": config_sha(),
                   "tools": "none (no browsing, retrieval or code execution)",
                   "retry_policy": {"version": RETRY_POLICY_VERSION,
                                    "max_attempts": MAX_ATTEMPTS,
                                    "retry_when": "x-should-retry=true; otherwise connection errors, timeouts, HTTP 408, 409, 429 and 5xx",
                                    "do_not_retry_when": "x-should-retry=false; otherwise HTTP errors not in the retry set",
                                    "retry_after": "honor Retry-After seconds or HTTP date",
                                    "fallback_backoff_seconds": [0.5, 1, 2, 4, 8]},
                    "returned_model_policy": "all live Anthropic requests: returned model must equal the requested pinned model ID; any mismatch stops engineering calibration and confirmatory runs",
                    "status": "FIXED" if a.mode == "confirmatory" else "ENGINEERING ONLY: not approved for confirmatory generation"},
    "approval": {"status": approval_status, "record": "PROTOCOL_APPROVAL.md (dated, both partners)",
                 "record_sha256": sha(a.approval) if os.path.exists(a.approval) else None,
                 "note": "a hash proves a file did not change; only the dated approval record shows who agreed"},
    "availability": "a target x condition counts only if >= 2 of 3 repeats parse; value = median",
    "missing_values": "unavailable on a 35.5-threshold-high study-defined site-day = miss; on a below-threshold day reported separately",
    "out_of_range_policy": ("v12: any finite JSON number >= 0 is the model's answer and is kept as given; "
                            "values above 1,000 ug/m3 are counted and listed by the scorer, never edited; "
                            "strings, booleans, negatives and prose do not parse (unavailable)"),
    "negative_readings": "EPA values kept as measured (may be slightly negative); AI values must be >= 0 to parse",
    "validation_language": "the 2018-2020 comparator results are model-selection validation, not an independent test",
}
# v16.1: freeze the reference-aggregation/method-code audit inputs in the plan.
plan["memorization_probe"] = {
    "script_sha256": sha("19_memorization_probe.py"),
    "training_data_cutoff": "2026-06" if a.model == "claude-opus-5-5" else "not_applicable",
    "status": "REQUIRED BEFORE CONFIRMATORY GENERATION; no probe result recorded",
}
plan["reference_method_audit"] = {
    "epa_method_table_source": "https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html",
    "epa_method_table_snapshot": EPA_METHODS_SNAPSHOT,
    "method_map_path": "../episodes/aqs_88101_method_classes.csv",
    "method_map_sha256": sha("../episodes/aqs_88101_method_classes.csv"),
    "classifier_sha256": sha("../episodes/aqs_method_lib.py"),
    "aggregation_library_sha256": sha("../episodes/reference_lib.py"),
    "site_day_builder_sha256": sha("../episodes/01_site_days.py"),
    "pilot_site_day_builder_sha256": sha("01_site_days.py"),
    "target_neighbor_audit_sha256": sha("21_truth_instrument_audit.py"),
    "aggregation_sensitivity_script_sha256": sha("../episodes/10_reference_sensitivity.py"),
    "aggregation_sensitivity_library_sha256": sha("../episodes/primary_monitor_lib.py"),
    "primary_monitor_periods_template_sha256": sha("../episodes/primary_monitor_periods_TEMPLATE.csv"),
    "coverage_status": ("dated current EPA 88101 method list; all historical method codes in the project's raw "
                        "2018-2025 15-state archives must be enumerated at run time; unknown codes stop the audit. "
                        "The optional Appendix N-inspired primary-POC sensitivity requires authoritative, "
                        "date-ranged primary-monitor periods for every site-date")}
here = os.path.dirname(os.path.abspath(a.comparator))
cm = os.path.join(here, "comparator_model.json")
if os.path.exists(cm):
    m = json.load(open(cm))
    from comparator_lib import FEATURES as COMPARATOR_FEATURES, FEATURE_SCHEMA_VERSION
    train_path = os.path.join(here, "comparator_training.csv")
    if m.get("feature_schema_version") != FEATURE_SCHEMA_VERSION:
        sys.exit("REFUSED: comparator_model.json predates the current feature schema; rebuild comparator training, "
                 "model and predictions with 12_contextual_comparator.py before freezing.")
    if not os.path.exists(train_path):
        sys.exit("REFUSED: comparator_training.csv is missing; rebuild the comparator before freezing.")
    train_columns = set(pd.read_csv(train_path, nrows=0).columns)
    missing_comparator_features = sorted(set(COMPARATOR_FEATURES) - train_columns)
    if missing_comparator_features:
        sys.exit("REFUSED: comparator_training.csv predates the current feature schema; missing "
                 f"{missing_comparator_features}. Rebuild the comparator before freezing.")
    if m.get("features") != ["intercept"] + COMPARATOR_FEATURES:
        sys.exit("REFUSED: comparator_model.json feature list does not match the current comparator feature schema.")
    plan["comparator"] = {"selected_variant": m["selected_variant"], "selection_rule": m["selection_rule"],
                          "lowest_mae_variant": m.get("lowest_mae_variant"),
                          "final_train_years": m["final_train_years"], "validation_years": m["validation_years"],
                          "feature_schema_version": FEATURE_SCHEMA_VERSION,
                          "feature_schema": m.get("features", []),
                          "model_sha256": sha(cm),
                          "training_sha256": sha(train_path),
                          "predictions_sha256": sha(os.path.join(here, "comparator_predictions.csv")),
                          "all_variant_predictions_sha256": sha(os.path.join(here, "comparator_predictions_all_variants.csv")),
                          "comparator_lib_sha256": sha(os.path.join(here, "comparator_lib.py")),
                          "comparator_builder_sha256": sha(os.path.join(here, "12_contextual_comparator.py")),
                          "context_builder_sha256": sha(os.path.join(here, "context_lib.py")),
                          "disclosure": ("unweighted fit on a sample enriched for USG+ and smoky days: deliberate; it "
                                         "shifts estimates upward, trading calibration for detection. This comparator "
                                         "uses the same circularly encoded wind-direction category as arm_b but lacks "
                                         "individual neighbor bearings and values. arm_b minus ctx_reg remains "
                                         "exploratory only, not a fair model-class test")}
    sens = os.path.join(here, "comparator_sensitivity.csv")
    if os.path.exists(sens):
        plan["comparator"]["sensitivity_sha256"] = sha(sens)
comp_cfg = None
if os.path.exists(cm):
    comp_cfg = json.load(open(cm)).get("design_config_sha256")
    plan.setdefault("comparator", {})["design_config_sha256"] = comp_cfg or (
        "not stamped (built before v12 with 10-150 km and 3 neighbors, the same rule as design_config.json v12)")
if a.detector:
    dm = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.detector)), "detector_model.json")))
    plan["secondary_detection_benchmark"] = {
        "method": "class-balanced logistic regression on the comparator features (17_detection_benchmark.py)",
        "settings": dm["settings"], "threshold": dm["threshold"], "training": dm["training"],
        "role": ("secondary, flags only: recovery matrix and ceiling table, never the primary contrast; "
                 "post hoc origin disclosed (proposed after an exploratory run, fixed before AI output)"),
        "status": dm["status"], "predictions_sha256": sha(a.detector)}
if os.path.exists(a.simulation):
    plan["inference"]["simulation_sha256"] = sha(a.simulation)
if os.path.exists(a.stress):
    plan["inference"]["rare_effect_stress_sha256"] = sha(a.stress)
json.dump(plan, open("analysis_plan.json", "w"), indent=2)
em = json.load(open(a.eval_manifest))
if a.detector:
    em["detector_predictions_sha256"] = sha(a.detector)
else:
    em.pop("detector_predictions_sha256", None)
em.update({"design_config_frozen_sha256": config_sha(),
           "protocol_lib_sha256": sha("protocol_lib.py"), "validator_sha256": sha("validate_v5.py"),
           "approval_sha256": sha(a.approval) if os.path.exists(a.approval) else None,
           "sample_manifest_sha256": sha(a.sample_manifest) if a.sample_manifest else None,
           "analysis_plan_sha256": sha("analysis_plan.json"), "comparator_predictions_sha256": sha(a.comparator),
           "scorer_sha256": sha("10_score.py"), "bootstrap_lib_sha256": sha("bootstrap_lib.py"),
           "aggregate_lib_sha256": sha("aggregate_lib.py"),
           "generator_sha256": sha("09_generate.py"),
           "retry_policy_sha256": sha("retry_policy.py"),
           "memorization_probe_sha256": sha("19_memorization_probe.py"),
           "raw_sources_manifest_sha256": sha("raw_sources_manifest.csv"), "prompts_sha256": sha(a.prompts),
           "plan_frozen_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
json.dump(em, open(a.eval_manifest, "w"), indent=2)
print("analysis_plan.json written; the evaluation manifest freezes the key, plan, comparator predictions and raw sources.")
