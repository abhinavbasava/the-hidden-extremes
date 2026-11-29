"""Regenerate the portfolio figures from files in this repository. v13.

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
fig = plt.figure(figsize=(7.6, 7.0), dpi=200)
gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 4.2], hspace=0.08, wspace=0.08,
                      left=0.11, right=0.97, top=0.83, bottom=0.09)
for j, (big, line1, line2, col) in enumerate((
        (f"{n_hm / n_h:.0%}", "IDW miss rate when every neighbor", f"reads below USG+  ({n_hm} of {n_h} site-days)", ORANGE),
        (f"{n_om / n_o:.1%}", "IDW miss rate when at least one", f"neighbor reads USG+  ({n_om:,} of {n_o:,} site-days)", BLUE))):
    tx = fig.add_subplot(gs[0, j])
    tx.axis("off")
    tx.add_patch(plt.Rectangle((0, 0.08), 0.012, 0.84, color=col, transform=tx.transAxes, clip_on=False))
    tx.text(0.05, 0.55, big, fontsize=26, weight="bold", color=TXT, va="center", transform=tx.transAxes)
    tx.text(0.05, 0.12, f"{line1}\n{line2}", fontsize=8.6, color=TXT2, va="bottom", transform=tx.transAxes)
ax = fig.add_subplot(gs[1, :])
ax.axvspan(1, USG, color="#fdf1ea", zorder=0)
for flag, col, mk, lab in ((True, BLUE, "o", "IDW flagged the site-day (estimate at USG+ or above)"),
                           (False, ORANGE, "X", "IDW missed the site-day (estimate below USG+)")):
    m = s.idw_flag == flag
    ax.scatter(s.max_nb[m], s.truth[m], s=9 if flag else 20, c=col, marker=mk, linewidths=0.3,
               edgecolors="white", alpha=0.55 if flag else 0.9, zorder=2 if flag else 3, label=lab)
ax.axvline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.axhline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(1, float(s.max_nb.max()) * 1.15)
ax.set_ylim(30, float(s.truth.max()) * 1.6)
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
ax.text(1.12, float(s.truth.max()) * 1.35, "Shaded: every neighbor below USG+.\nIDW cannot reach the line here.",
        color=TXT, fontsize=8.5, va="top")
ax.legend(loc="upper right", frameon=True, framealpha=0.95, edgecolor=GRID, fontsize=8.2)
fig.suptitle("IDW cannot exceed the highest neighboring reading", x=0.03, y=0.945, ha="left", fontsize=14,
             color=TXT, weight="bold")
fig.text(0.03, 0.895, f"Smoke-supported USG+ site-days, 2018-2020 (n = {len(s):,}). USG+ = a daily mean of 35.5 µg/m³ "
         "or more: \"Unhealthy for\nSensitive Groups\" or worse. " + RADIUS_TXT, fontsize=8.6, color=TXT2, va="top")
fig.text(0.03, 0.012, f"Source: EPA AQS daily PM2.5 (88101), NOAA HMS smoke polygons; {src}. "
         "Figure built by figures/make_figures.py (v13).", fontsize=7, color=TXT2)
fig.text(0.03, 0.985, "DEVELOPMENT DATA 2018-2020 · NOT AI RESULTS", ha="left", va="top", fontsize=8.5, weight="bold",
         color="white", bbox={"boxstyle": "round,pad=0.35", "fc": TXT, "ec": TXT})
fig.savefig(os.path.join(OUT, "fig2_hidden_extremes.png"))
plt.close(fig)
note("fig2", "neighbor radius (km)", R, src)
for item, v in (("smoke-supported USG+ site-days", len(s)), ("hidden extremes (all neighbors below 35.5)", n_h),
                ("hidden extremes IDW missed", n_hm), ("IDW miss rate, hidden extremes", round(n_hm / n_h, 4)),
                ("days with a neighbor at or above 35.5", n_o), ("of those, IDW missed", n_om),
                ("IDW miss rate, a neighbor at USG+", round(n_om / n_o, 4))):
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
    fig, ax = plt.subplots(figsize=(8.4, 3.9), dpi=200)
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
    fig.suptitle("Hidden extremes are disproportionately excluded by regional screening", x=0.03, y=0.97,
                 ha="left", fontsize=13, color=TXT, weight="bold")
    ax.set_xlabel("Share of target-eligible smoky USG+ site-days that are hidden extremes "
                  "(every neighbor below USG+)", color=TXT2, fontsize=8.4, loc="right")
    fig.tight_layout(rect=(0, 0.07, 1, 0.86))
    tot_h = sum(int(g.ceiling_days_with_enough_neighbors.sum()) for _, g, _ in groups)
    exc_h = tot_h - int(groups[0][1].ceiling_days_with_enough_neighbors.sum())
    fig.text(0.03, 0.865, f"West, Medium/Heavy plume, 2021-2025. {radius:g} km screening configuration. "
             "Automated candidates, BEFORE human review.", fontsize=9, color=TXT2)
    kept_txt = "most are kept, but" if exc_h / tot_h < 0.5 else "most are excluded, and"
    fig.text(0.03, 0.015, f"Across the three groups, {exc_h} of {tot_h} hidden extremes ({exc_h / tot_h:.1%}) sit in excluded "
             f"groups: {kept_txt} excluded groups are far richer in them.\nSource: EPA AQS, NOAA HMS; "
             "exclusion ledger from episodes/06_build_registry.py.", fontsize=7.6, color=TXT2)
    note("fig1b", "hidden extremes in excluded groups / all three groups", f"{exc_h}/{tot_h}",
         os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    fig.savefig(os.path.join(OUT, "fig1b_screen_removes.png"))
    plt.close(fig)
pd.DataFrame(ledger).to_csv(os.path.join(OUT, "figure_ledger.csv"), index=False)
print(pd.DataFrame(ledger).to_string(index=False))
