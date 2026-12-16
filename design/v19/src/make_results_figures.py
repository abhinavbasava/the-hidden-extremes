"""Confirmatory result figures and numbers, built only from the scorer's output files.

    python design/v19/src/make_results_figures.py --scores SCORES.csv     # real run
    python design/v19/src/make_results_figures.py --scores pilot/scores_mock.csv --demo

Inputs are the files that pilot/10_score.py writes: SCORES.csv and SCORES_calibration.csv.
Every number comes from them; nothing is typed in. A file with "mock" in its name is refused unless --demo,
and demo output goes to figures/demo/ with a watermark, which build_portfolio.py will not use.
Writes figures/fig_conf_*.svg|png and figures/results_numbers.json.
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
for f in os.listdir(os.path.join(HERE, "fonts")):
    if f.endswith((".otf", ".ttf")):
        font_manager.fontManager.addfont(os.path.join(HERE, "fonts", f))

ap = argparse.ArgumentParser()
ap.add_argument("--scores", required=True)
ap.add_argument("--calibration", default=None, help="default: SCORES with _calibration.csv")
ap.add_argument("--demo", action="store_true")
a = ap.parse_args()

is_mock = "mock" in os.path.basename(a.scores).lower()
if is_mock and not a.demo:
    sys.exit("REFUSED: a mock scores file is layout-test only; rerun with --demo (output is watermarked).")
if a.demo and not is_mock:
    sys.exit("REFUSED: --demo is for mock files; real scores are never watermarked as demo.")
OUT = os.path.join(HERE, "..", "figures", "demo" if a.demo else "")
os.makedirs(OUT, exist_ok=True)
cal_path = a.calibration or a.scores.replace(".csv", "_calibration.csv")

INK, INK2, RULE, ACC, GRAY = "#1c1b19", "#5f5d58", "#d9d6cf", "#b5440f", "#7d8791"
plt.rcParams.update({"font.family": "Inter", "font.size": 9, "axes.edgecolor": RULE, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "svg.fonttype": "none"})

S = pd.read_csv(a.scores)
NAMES = {"arm_b": "AI (arm_b)", "idw": "IDW", "ctx_reg": "Contextual regression"}


def get(comp, metric):
    r = S[(S.comparison == comp) & (S.metric == metric)]
    if r.empty:
        sys.exit(f"MISSING in {a.scores}: {comp} / {metric}")
    r = r.iloc[0]
    return float(r.estimate), float(r.ci95_low), float(r.ci95_high)


def mark(fig):
    if a.demo:
        fig.text(0.5, 0.5, "DEMO LAYOUT TEST\nNOT RESULTS", ha="center", va="center", fontsize=34,
                 color=ACC, alpha=0.25, rotation=25)


def save(fig, name):
    mark(fig)
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=300 if ext == "png" else None,
                    bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


nums = {"source": os.path.basename(a.scores), "demo": a.demo}
# Figure 3: miss rate and false-alarm rate, three methods, 95% intervals as in the scorer file.
# A short version is saved for the poster.
for suffix, height in (("", 2.5), ("_poster", 1.7)):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, height), sharey=True)
    for ax, metric, title in ((axs[0], "miss_usg_smoke", "Missed high days (lower is better)"),
                              (axs[1], "false_alarm", "False alarms on low days (lower is better)")):
        for i, m in enumerate(NAMES):
            est, lo, hi = get(m, metric)
            nums[f"{m}.{metric}"] = [est, lo, hi]
            c = ACC if m == "arm_b" else GRAY
            ax.plot([lo, hi], [i, i], color=c, lw=2)
            ax.plot([est], [i], "o", color=c, ms=7)
            ax.text(hi + 0.01, i, f"{est:.1%}", va="center", color=INK, fontsize=9)
        ax.set_title(title, loc="left", color=INK, fontsize=9.5)
        ax.set_xlim(-0.025, max(0.2, ax.get_xlim()[1] * 1.15))
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.set_yticks(range(len(NAMES)), [NAMES[m] for m in NAMES])
        ax.invert_yaxis()
        ax.grid(axis="x", color=RULE, lw=0.5)
    save(fig, "fig_conf_3_miss_false_alarm" + suffix)

# Figure 5: masked against unmasked (published-value recall check)
if {"arm_b_masked"} <= set(S.comparison):
    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    for i, m in enumerate(("arm_b", "arm_b_masked")):
        est, lo, hi = get(m, "miss_usg_smoke")
        nums[f"{m}.miss_usg_smoke"] = [est, lo, hi]
        c = ACC if m == "arm_b" else GRAY
        ax.plot([lo, hi], [i, i], color=c, lw=2)
        ax.plot([est], [i], "o", color=c, ms=7)
        ax.text(hi + 0.01, i, f"{est:.1%}", va="center", color=INK, fontsize=9)
    ax.set_yticks([0, 1], ["Unmasked", "Masked"])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_xlim(0, ax.get_xlim()[1] * 1.15)
    ax.grid(axis="x", color=RULE, lw=0.5)
    ax.set_title("Missed high days, masked vs unmasked", loc="left", color=INK, fontsize=9.5)
    save(fig, "fig_conf_5_masked")

# Figure 4: mean signed error by AQI category of the measured value
if os.path.exists(cal_path):
    C = pd.read_csv(cal_path)
    cats = list(dict.fromkeys(C.truth_aqi_category))
    fig, ax = plt.subplots(figsize=(3.6, 2.4))
    for m in NAMES:
        d = C[C.method == m].set_index("truth_aqi_category").reindex(cats)
        if d.empty or d.mean_signed_error.isna().all():
            continue
        ax.plot(range(len(cats)), d.mean_signed_error, "-o", ms=4, lw=1.5,
                color=ACC if m == "arm_b" else GRAY, alpha=1 if m == "arm_b" else 0.7)
        last = d.mean_signed_error.dropna()
        ax.text(len(cats) - 1 + 0.08, last.iloc[-1], NAMES[m], va="center", fontsize=8, color=INK)
        for k, v in d.mean_signed_error.items():
            nums[f"cal.{m}.{k}"] = None if pd.isna(v) else float(v)
    ax.axhline(0, color=INK2, lw=0.6)
    ax.set_xticks(range(len(cats)), cats, rotation=30, ha="right", fontsize=7.5)
    ax.set_ylabel("Mean error (estimate - measured), µg/m³")
    ax.set_xlim(-0.2, len(cats) + 0.9)
    ax.grid(axis="y", color=RULE, lw=0.5)
    save(fig, "fig_conf_4_calibration")
else:
    print("note: no calibration file; Figure 4 skipped:", cal_path)

# Headline from the scorer's own interval, never from the point estimate alone
est, lo, hi = get("PRIMARY arm_b - idw", "miss_usg_smoke")
nums["primary_arm_b_minus_idw_miss_usg_smoke"] = [est, lo, hi]
if hi < 0:
    verdict = "The AI missed fewer high days than IDW."
elif lo > 0:
    verdict = "The AI missed more high days than IDW."
else:
    verdict = "We did not detect a difference in missed high days between the AI and IDW."
nums["verdict_sentence"] = verdict
nums["note"] = ("Check this sentence against the verdict that pilot/10_score.py prints under the frozen plan. "
                "If they differ, the scorer's verdict wins.")
json.dump(nums, open(os.path.join(OUT, "results_numbers.json"), "w"), indent=1)
print("wrote", OUT, "|", verdict)
