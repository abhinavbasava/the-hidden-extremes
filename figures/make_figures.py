"""Regenerate the portfolio figures from files in this repository. v11.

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

Usage (from the repo root): python figures/make_figures.py <registry_dir>
  <registry_dir> = output folder of episodes/06_build_registry.py (only its
  exclusion_ledger.csv is read; no reference values leave that folder).
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "figures")
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"  # reference palette slots 1 and 2; validated together (light)
USG = 35.5
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})
ledger = []


def note(fig, item, value, source):
    ledger.append({"figure": fig, "item": item, "value": value, "source": source})


# ---------- Figure 2: the hidden-extreme limitation (2018-2020) ----------
src = "pilot/comparator_training.csv"
tr = pd.read_csv(os.path.join(ROOT, src))
s = tr[tr.smoke_usg].copy()
s["max_nb"] = np.expm1(s.log_max_nb)
s["idw_flag"] = s.idw >= USG
hidden = s.max_nb < USG
fig, ax = plt.subplots(figsize=(7.2, 5.4), dpi=200)
ax.axvspan(1, USG, color="#fdf1ea", zorder=0)
for flag, col, mk, lab in ((True, BLUE, "o", "IDW flagged the day"), (False, ORANGE, "X", "IDW missed the day")):
    m = s.idw_flag == flag
    ax.scatter(s.max_nb[m], s.truth[m], s=16 if flag else 22, c=col, marker=mk, linewidths=0.4,
               edgecolors="white", alpha=0.75 if flag else 0.9, zorder=2 if flag else 3, label=lab)
ax.axvline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.axhline(USG, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=1)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(1, float(s.max_nb.max()) * 1.15)
ax.set_ylim(30, float(s.truth.max()) * 1.15)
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
n_h, n_hm = int(hidden.sum()), int((hidden & ~s.idw_flag).sum())
n_o, n_om = int((~hidden).sum()), int((~hidden & ~s.idw_flag).sum())
ax.text(0.02, 0.97, f"Hidden extremes: every neighbor below 35.5\nIDW missed {n_hm} of {n_h}",
        transform=ax.transAxes, color=TXT, fontsize=9.5, va="top", weight="bold")
ax.text(0.98, 0.97, f"A neighbor at or above 35.5\nIDW missed {n_om:,} of {n_o:,}", transform=ax.transAxes,
        color=TXT, fontsize=9.5, va="top", ha="right", zorder=5,
        bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": GRID, "alpha": 0.92})
ax.text(1.1, 37, "35.5 µg/m³: Unhealthy for Sensitive Groups", color=TXT2, fontsize=8)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.86), frameon=False, fontsize=9)
fig.suptitle("A weighted average cannot exceed its highest input", x=0.06, ha="left", fontsize=13,
             color=TXT, weight="bold")
ax.set_title(f"Smoke-supported USG+ site-days, 2018-2020 (n = {len(s):,}). Development data, not AI results.",
             loc="left", fontsize=9, color=TXT2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig2_hidden_extremes.png"))
plt.close(fig)
for item, v in (("smoke-supported USG+ site-days", len(s)), ("hidden extremes (all neighbors below 35.5)", n_h),
                ("hidden extremes IDW missed", n_hm), ("days with a neighbor at or above 35.5", n_o),
                ("of those, IDW missed", n_om)):
    note("fig2", item, v, src)

# ---------- Figure 1b: the screen removes the very cases the project studies ----------
reg_dir = sys.argv[1] if len(sys.argv) > 1 else None
if reg_dir and os.path.exists(os.path.join(reg_dir, "exclusion_ledger.csv")):
    led = pd.read_csv(os.path.join(reg_dir, "exclusion_ledger.csv"))
    kept = led[led.kept_by_screen]
    small = led[led.why_excluded == "group has 1-2 high sites"]
    groups = [("Kept by the screen\n(3+ high sites, strong plume)", kept), ("Dropped: groups with\n1-2 high sites", small)]
    fig, ax = plt.subplots(figsize=(8.2, 3.4), dpi=200)
    for i, (lab, g) in enumerate(groups):
        k, n = int(g.ceiling_days_with_enough_neighbors.sum()), int(g.with_enough_neighbors.sum())
        share = k / n
        ax.barh(i, share, height=0.5, color=ORANGE if i else BLUE, zorder=2)
        ax.text(share + 0.015, i, f"{share:.0%}  ({k:,} of {n:,})", va="center", color=TXT, fontsize=10)
        note("fig1b", f"{lab.replace(chr(10), ' ')}: hidden extremes / target-eligible high days", f"{k}/{n}",
             os.path.relpath(os.path.join(reg_dir, "exclusion_ledger.csv"), ROOT))
    ax.set_yticks([0, 1], [g[0] for g in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(True, axis="x", color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.suptitle("The three-site screen drops mostly hidden extremes", x=0.03, y=0.97, ha="left", fontsize=13,
                 color=TXT, weight="bold")
    ax.set_xlabel("Share of target-eligible smoky high days that are hidden extremes", color=TXT2)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    fig.text(0.03, 0.865, "West, Medium/Heavy plume, 2021-2025. Automated screen, BEFORE human review.",
             fontsize=9, color=TXT2)
    fig.savefig(os.path.join(OUT, "fig1b_screen_removes.png"))
    plt.close(fig)
pd.DataFrame(ledger).to_csv(os.path.join(OUT, "figure_ledger.csv"), index=False)
print(pd.DataFrame(ledger).to_string(index=False))
