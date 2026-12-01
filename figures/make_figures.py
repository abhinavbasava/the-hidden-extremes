"""Regenerate the portfolio figures from files in this repository. v13 (headlines and vector export: v15).

Every number drawn on a figure is also written to figure_ledger.csv with the
file it came from, so a judge (or a partner) can check any figure against code.
No figure here shows AI results: there are none yet.

  fig2_hidden_extremes.png   2018-2020 development data (model-selection evidence):
                             measured PM2.5 against the highest neighbor reading
                             on smoke-supported USG+ site-days, marked by whether
                             IDW flagged the day.
  fig1b_screen_removes.png   2021-2025 automated screen, BEFORE human review:
                             share of target-eligible smoky high days that are
                             hidden extremes, kept episodes vs. groups the
                             three-site rule drops.

Usage (from the repo root):
  python figures/make_figures.py <registry_dir> [--out DIR] [--dev-rows CSV --radius KM]
  <registry_dir> = output folder of episodes/06_build_registry.py (only its
  exclusion_ledger.csv is read; no reference values leave that folder).
  --dev-rows/--radius (v13, ChatGPT v12 audit: regenerate both figures for the radius
  decision) draw figure 2 from pilot/radius_rows_smoke_usg.csv, written by
  pilot/18_radius_validation.py --rows, at the given radius, instead of from the
  comparator training table (which exists only for the frozen radius).
  Example, the 200 km set: python figures/make_figures.py episodes/sizing_200km
      --out figures/radius_200km --dev-rows pilot/radius_rows_smoke_usg.csv --radius 200
"""
import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("registry_dir", nargs="?", default=None)
ap.add_argument("--out", default=os.path.join(ROOT, "figures"))
ap.add_argument("--dev-rows", default=None)
ap.add_argument("--radius", type=float, default=None)
ap.add_argument("--contingency", default=None,
                help="v14: <scores>_contingency.csv from 10_score.py; draws the performance diagram (real runs only)")
args = ap.parse_args()
OUT = args.out
os.makedirs(OUT, exist_ok=True)
CFG_KM = json.load(open(os.path.join(ROOT, "pilot", "design_config.json")))["neighbor_max_km"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"  # reference palette slots 1 and 2; validated together (light)
USG = 35.5
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})
ledger = []


def note(fig, item, value, source):
    ledger.append({"figure": fig, "item": item, "value": value, "source": source})


# ---------- Figure 2: the hidden-extreme limitation (2018-2020) ----------
# v12 (ChatGPT v11 audit): headline names the method, the two miss rates lead, labels sit outside the
# dense region, USG+ is explained in plain words, and the development-data label is prominent.
if args.dev_rows:  # v13: any radius, from 18_radius_validation.py --rows (2018-2020 only)
    R = args.radius
    src = os.path.relpath(os.path.abspath(args.dev_rows), ROOT)
    rr = pd.read_csv(args.dev_rows)
    s = rr[rr[f"n_{R:g}"] >= 3].copy()
    s["max_nb"], s["idw"] = s[f"max_{R:g}"], s[f"idw_{R:g}"]
    RADIUS_TXT = f"Neighbors: 3-5 within 10-{R:g} km (from 18_radius_validation.py)."
else:
    R = CFG_KM
    src = "pilot/comparator_training.csv"
    tr = pd.read_csv(os.path.join(ROOT, src))
    s = tr[tr.smoke_usg].copy()
    s["max_nb"] = np.expm1(s.log_max_nb)
    RADIUS_TXT = f"Neighbors: 10-{R:g} km rule (regenerate after the radius decision)."
s["idw_flag"] = s.idw >= USG
hidden = s.max_nb < USG
n_h, n_hm = int(hidden.sum()), int((hidden & ~s.idw_flag).sum())
n_o, n_om = int((~hidden).sum()), int((~hidden & ~s.idw_flag).sum())
fig = plt.figure(figsize=(8.2, 7.2), dpi=200)
gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 4.2], width_ratios=[1, 1, 0.8], hspace=0.12, wspace=0.10,
                      left=0.11, right=0.97, top=0.80, bottom=0.09)
for j, (big, line1, line2, col) in enumerate((
        (f"{n_hm / n_h:.0%}", "IDW miss rate when every", f"neighbor reads below 35.5\n({n_hm} of {n_h} site-days)", ORANGE),
        (f"{n_om / n_o:.1%}", "IDW miss rate when at least", f"one neighbor reads 35.5 or more\n({n_om:,} of {n_o:,} site-days)", BLUE))):
    tx = fig.add_subplot(gs[0, j])
    tx.axis("off")
    tx.add_patch(plt.Rectangle((0, 0.08), 0.012, 0.84, color=col, transform=tx.transAxes, clip_on=False))
    tx.text(0.05, 0.70, big, fontsize=24, weight="bold", color=TXT, va="center", transform=tx.transAxes)
    tx.text(0.05, 0.02, f"{line1}\n{line2}", fontsize=7.8, color=TXT2, va="bottom", transform=tx.transAxes)
# v14 (ChatGPT v13 audit): a miniature of the ceiling, so the constraint reads before the scatter does.
# Illustrative numbers (labeled), not data: a weighted average never exceeds its largest input.
mx = fig.add_subplot(gs[0, 2])
vals_, cols_ = [22, 28, 31], [BLUE, BLUE, BLUE]
mx.bar([0, 1, 2], vals_, color=cols_, width=0.6)
mx.bar([3.3], [27.4], color="#9a9a9a", width=0.6)
mx.scatter([4.5], [48], marker="X", s=40, color=ORANGE, zorder=3)
mx.axhline(USG, color=TXT2, lw=0.8, ls=(0, (4, 3)))
mx.set_xticks([1, 3.3, 4.5], ["neighbors", "IDW", "truth"], fontsize=6.6)
mx.set_yticks([])
mx.set_ylim(0, 55)
for sp in ("top", "right", "left"):
    mx.spines[sp].set_visible(False)
mx.set_title("Illustration: IDW stays\nbelow its highest input", fontsize=6.8, color=TXT2, pad=2)
mx.text(-0.4, USG + 1.5, "35.5", fontsize=6, color=TXT2)
ax = fig.add_subplot(gs[1, :])
ax.axvspan(1, USG, color="#fdf1ea", zorder=0)
for flag, col, mk, lab in ((True, BLUE, "o", "IDW flagged the site-day (estimate 35.5 or more)"),
                           (False, ORANGE, "X", "IDW missed the site-day (estimate below 35.5)")):
    m = s.idw_flag == flag
    ax.scatter(s.max_nb[m], s.truth[m], s=9 if flag else 20, c=col, marker=mk, linewidths=0.3,
               edgecolors="white", alpha=0.55 if flag else 0.9, zorder=2 if flag else 3, label=lab)
ax.axvline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.axhline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(1, float(s.max_nb.max()) * 1.15)
ax.set_ylim(30, float(s.truth.max()) * 1.25)  # v15: less empty space (ChatGPT v14 audit)
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter  # noqa: E402
for axis, ticks in ((ax.xaxis, [1, 3, 10, 35.5, 100, 300, 1000]), (ax.yaxis, [35.5, 50, 100, 200, 500, 1000])):
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_formatter(NullFormatter())
ax.set_xlabel("Highest reading among the 3-5 neighboring monitors (µg/m³, log scale)")
ax.set_ylabel("Measured PM2.5 at the withheld site (µg/m³, log scale)")
ax.grid(True, which="major", color=GRID, lw=0.6)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.text(1.12, float(s.truth.max()) * 1.18, "Shaded: every neighbor below 35.5.\nIDW cannot reach the line here.",
        color=TXT, fontsize=8.5, va="top")
# v15: one verified case, chosen because two different instruments agree (filter FRM 71.5 and beta
# attenuation 68.6 µg/m³) and the closest neighbor is only 23 km away. The largest hidden extreme
# (Mammoth Lakes, 295.2) rests on a T640X alone, whose collocated filter read about half on smoky days
# (pilot/21_truth_instrument_audit.py), so it is not the poster case.
case = (s[(s.site.astype(str) == "49-049-5010") & (s.date.astype(str) == "2018-09-14")]
        if {"site", "date"} <= set(s.columns) else s.iloc[0:0])
if len(case):
    cx, cy = float(case.max_nb.iloc[0]), float(case.truth.iloc[0])
    ax.annotate("Spanish Fork, Utah, Sep 14, 2018\nfilter 71.5 and beta monitor 68.6 µg/m³;\n5 neighbors (23-76 km) "
                "all 9.6 or less", (cx, cy), xytext=(1.12, 135), fontsize=7.4, color=TXT, va="center",
                arrowprops={"arrowstyle": "-", "color": TXT2, "lw": 0.8}, zorder=5)
    ax.scatter([cx], [cy], s=60, facecolors="none", edgecolors=TXT, linewidths=1.0, zorder=4)
    note("fig2", "annotated case: 49-049-5010 2018-09-14 truth / highest neighbor", f"{cy:g} / {cx:g}", src)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.86), frameon=True, framealpha=0.95, edgecolor=GRID, fontsize=7.4,
          markerscale=0.9)
n_miss = n_hm + n_om
# v15 (ChatGPT v14 audit): lead with the empirical finding; the 100% follows from IDW's construction
fig.suptitle(f"Hidden extremes are {n_hm / n_miss:.1%} of all IDW misses: inverse-distance\nweighting cannot exceed "
             "the highest neighboring reading", x=0.03, y=0.955, ha="left", fontsize=12.2, color=TXT,
             weight="bold", va="top")
fig.text(0.03, 0.885, f"{n_hm} of {n_miss} misses on smoky site-days with a daily mean of 35.5 µg/m³ or more "
         f"(\"Unhealthy for Sensitive Groups\" or worse),\n2018-2020, n = {len(s):,}. " + RADIUS_TXT
         + " A hidden extreme: every neighbor reads below 35.5.", fontsize=8.0, color=TXT2, va="top")
fig.text(0.03, 0.012, f"Source: EPA AQS daily PM2.5 (88101), NOAA HMS smoke polygons; {src}. "
         "Figure built by figures/make_figures.py (v15).", fontsize=7, color=TXT2)
fig.text(0.03, 0.985, "DEVELOPMENT DATA 2018-2020 · NOT AI RESULTS", ha="left", va="top", fontsize=8.5, weight="bold",
         color="white", bbox={"boxstyle": "round,pad=0.35", "fc": TXT, "ec": TXT})
for ext in ("png", "pdf", "svg"):  # v15: vector copies for the printed poster
    fig.savefig(os.path.join(OUT, f"fig2_hidden_extremes.{ext}"))
plt.close(fig)
note("fig2", "neighbor radius (km)", R, src)
for item, v in (("smoke-supported USG+ site-days", len(s)), ("hidden extremes (all neighbors below 35.5)", n_h),
                ("hidden extremes IDW missed", n_hm), ("IDW miss rate, hidden extremes", round(n_hm / n_h, 4)),
                ("days with a neighbor at or above 35.5", n_o), ("of those, IDW missed", n_om),
                ("IDW miss rate, a neighbor at USG+", round(n_om / n_o, 4)),
                ("all IDW misses", n_hm + n_om), ("share of IDW misses that are hidden extremes",
                                                   round(n_hm / (n_hm + n_om), 4))):
    note("fig2", item, v, src)

# ---------- Figure 1b: the screen removes the very cases the project studies ----------
# v12 (ChatGPT v11 audit): the headline states a share, not "most hidden extremes"; the partial-plume
# exclusion is its own bar; the configuration and the pre-review status are on the figure.
reg_dir = args.registry_dir
if reg_dir and os.path.exists(os.path.join(reg_dir, "exclusion_ledger.csv")):
    led = pd.read_csv(os.path.join(reg_dir, "exclusion_ledger.csv"))
    man_p = os.path.join(reg_dir, "registry_manifest.json")
    radius = pd.read_json(man_p, typ="series")["neighbor_km"][1] if os.path.exists(man_p) else "?"
    groups = [("Regional events retained\n(3+ high sites, strong plume)", led[led.kept_by_screen], BLUE),
              ("Small groups excluded\n(1-2 high sites)", led[led.why_excluded == "group has 1-2 high sites"], ORANGE),
              ("Partial plume evidence excluded\n(plume over < 50% of highs)",
               led[led.why_excluded.astype(str).str.startswith("plume share")], "#9a9a9a")]
    # v15 (ChatGPT v14 audit): the strongest message was in the footer; three numbers now lead
    k_e = int(groups[0][1].with_enough_neighbors.sum())
    k_c = int(groups[0][1].ceiling_days_with_enough_neighbors.sum())
    x_e = int(sum(int(g.with_enough_neighbors.sum()) for _, g, _ in groups[1:]))
    x_c = int(sum(int(g.ceiling_days_with_enough_neighbors.sum()) for _, g, _ in groups[1:]))
    tiles = ((f"{x_e / (x_e + k_e):.1%}", f"of eligible high site-days\nare excluded ({x_e} of {x_e + k_e:,})", "#9a9a9a"),
             (f"{x_c / (x_c + k_c):.1%}", f"of hidden extremes\nare excluded ({x_c} of {x_c + k_c})", ORANGE),
             (f"{(x_c / x_e) / (k_c / k_e):.1f}×", f"hidden-extreme prevalence, excluded vs\nretained groups ({x_c / x_e:.1%} vs {k_c / k_e:.1%})", TXT))
    fig = plt.figure(figsize=(8.4, 5.6), dpi=200)
    gs1 = fig.add_gridspec(2, 3, height_ratios=[1.0, 2.2], hspace=0.35, wspace=0.12, left=0.30, right=0.97,
                           top=0.80, bottom=0.17)
    for j, (big, cap, col) in enumerate(tiles):
        tx = fig.add_axes([0.03 + j * 0.32, 0.62, 0.30, 0.17])
        tx.axis("off")
        tx.add_patch(plt.Rectangle((0, 0.08), 0.012, 0.84, color=col, transform=tx.transAxes, clip_on=False))
        tx.text(0.05, 0.66, big, fontsize=22, weight="bold", color=TXT, va="center", transform=tx.transAxes)
        tx.text(0.05, 0.04, cap, fontsize=8, color=TXT2, va="bottom", transform=tx.transAxes)
    note("fig1b", "excluded share of eligible high site-days", f"{x_e}/{x_e + k_e}",
         os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    note("fig1b", "prevalence ratio excluded / retained", round((x_c / x_e) / (k_c / k_e), 2),
         os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    ax = fig.add_subplot(gs1[1, :])
    for i, (lab, g, col) in enumerate(groups):
        k, n = int(g.ceiling_days_with_enough_neighbors.sum()), int(g.with_enough_neighbors.sum())
        share = k / n if n else np.nan
        ax.barh(i, share, height=0.52, color=col, zorder=2)
        ax.text(share + 0.015, i, f"{share:.1%}   {k:,} of {n:,}" + ("   (small n)" if n < 30 else ""),
                va="center", color=TXT, fontsize=10, weight="bold" if i < 2 else "normal")
        note("fig1b", f"{lab.replace(chr(10), ' ')}: hidden extremes / target-eligible high days", f"{k}/{n}",
             os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    ax.set_yticks(range(len(groups)), [g[0] for g in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(True, axis="x", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.suptitle("Regional screening excludes a disproportionate share of hidden extremes", x=0.03, y=0.975,
                 ha="left", fontsize=13, color=TXT, weight="bold")
    ax.set_xlabel("Share of eligible smoky site-days at 35.5 µg/m³ or more that are hidden extremes "
                  "(every neighbor below 35.5)", color=TXT2, fontsize=8.2, loc="right")
    tot_h = sum(int(g.ceiling_days_with_enough_neighbors.sum()) for _, g, _ in groups)
    exc_h = tot_h - int(groups[0][1].ceiling_days_with_enough_neighbors.sum())
    fig.text(0.03, 0.905, f"West, Medium/Heavy plume, 2021-2025. {radius:g} km screening configuration. "
             "Automated candidates, BEFORE human review.", fontsize=8.6, color=TXT2)
    # v14 (ChatGPT v13 audit): say why the screen exists, so it reads as a trade-off, not a mistake
    fig.text(0.03, 0.845, "Why screen: three or more high monitors under one plume make a coherent smoke event more "
             "credible. The cost: extremes seen\nat only one or two monitors drop out. Small groups have fewer high "
             "neighbors by construction, so this is a selection effect, not a cause.", fontsize=7.6,
             color=TXT2, style="italic")
    fig.text(0.03, 0.015, "Source: EPA AQS daily PM2.5 (88101), NOAA HMS smoke polygons; exclusion ledger from "
             "episodes/06_build_registry.py. Figure built by figures/make_figures.py (v15).", fontsize=7, color=TXT2)
    note("fig1b", "hidden extremes in excluded groups / all three groups", f"{exc_h}/{tot_h}",
         os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    for ext in ("png", "pdf", "svg"):
        fig.savefig(os.path.join(OUT, f"fig1b_screen_removes.{ext}"))
    plt.close(fig)
# ---------- v14: performance diagram (Roebber 2009), the chart NOAA uses for PM2.5 forecast skill ----------
# x = success ratio (1 - false alarm ratio), y = probability of detection; curves = critical success index,
# dashed rays = frequency bias. Points come only from a scorer output, so it is never drawn from mock data
# unless the scorer was run on mock data (then the file carries no real result and the title says so).
if args.contingency:
    cont = pd.read_csv(args.contingency)
    mock = "mock" in os.path.basename(args.contingency).lower()
    fig, ax = plt.subplots(figsize=(6.4, 6.0), dpi=200)
    sr_, pod_ = np.meshgrid(np.linspace(0.01, 1, 200), np.linspace(0.01, 1, 200))
    csi_ = 1 / (1 / sr_ + 1 / pod_ - 1)
    cs = ax.contour(sr_, pod_, csi_, levels=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9], colors=GRID,
                    linewidths=0.8)
    ax.clabel(cs, fmt="CSI %.1f", fontsize=6.5)
    for b in (0.5, 1, 2, 4):
        xs = np.linspace(0.01, 1, 50)
        ax.plot(xs, np.clip(b * xs, 0, 1), color=GRID, lw=0.7, ls=(0, (3, 3)))
        ax.text(min(1, 1 / b) * 0.98, min(1, b) * 0.98, f"bias {b:g}", fontsize=6, color=TXT2, ha="right", va="top")
    marks = {"idw": ("s", ORANGE), "arm_b": ("o", BLUE), "arm_n_masked": ("D", BLUE), "arm_b_masked": ("^", BLUE),
             "arm_n": ("v", BLUE), "arm_a": ("P", "#9a9a9a"), "ctx_reg": ("X", TXT2)}
    for r in cont.itertuples():
        if not (np.isfinite(r.success_ratio) and np.isfinite(r.POD)):
            continue
        mk, col = marks.get(r.method, ("*", TXT2))
        ax.scatter(r.success_ratio, r.POD, marker=mk, s=60, color=col, edgecolors="white", zorder=3)
        ax.annotate(r.method.split(" ")[0], (r.success_ratio, r.POD), textcoords="offset points", xytext=(6, 4),
                    fontsize=7.5, color=TXT)
        note("perf", f"{r.method}: POD / success ratio / CSI", f"{r.POD:.3f} / {r.success_ratio:.3f} / {r.CSI:.3f}",
             os.path.relpath(os.path.abspath(args.contingency), ROOT))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Success ratio (share of USG+ flags that were right)")
    ax.set_ylabel("Probability of detection (share of USG+ days flagged)")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.suptitle(("MOCK RUN: code test, not AI results\n" if mock else "") +
                 "Detection vs false alarms for smoke-supported USG+ days", x=0.03, ha="left", fontsize=11.5,
                 weight="bold", color=TXT)
    fig.text(0.03, 0.01, "Design-weighted, pooled site-days (frame totals). Up and right is better. Roebber (2009) "
             "performance diagram.", fontsize=7, color=TXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.savefig(os.path.join(OUT, "fig_performance_diagram.png"))
    plt.close(fig)
pd.DataFrame(ledger).to_csv(os.path.join(OUT, "figure_ledger.csv"), index=False)
print(pd.DataFrame(ledger).to_string(index=False))
