"""v19 design figures (development data 2018-2020 only; no AI output).

Reads pilot/comparator_training.csv (smoke-supported site-days, 150 km neighbor rule) and the restored
site-day table for monitor coordinates. Writes SVG + PNG figures and figure_numbers.csv so every number
printed on the poster or portfolio traces to this script.

    python design/v19/src/make_design_figures.py --site-days <site_days_2018_2020.csv.gz>
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "..", "figures")
for f in os.listdir(os.path.join(HERE, "fonts")):
    if f.endswith((".otf", ".ttf")):
        font_manager.fontManager.addfont(os.path.join(HERE, "fonts", f))

INK, INK2, RULE, PAPER = "#1c1b19", "#5f5d58", "#d9d6cf", "#ffffff"
EXTREME, OTHER, LAND = "#b5440f", "#7d8791", "#efece6"
USG = 35.5
plt.rcParams.update({
    "font.family": "Inter", "font.size": 8.5, "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": RULE, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "svg.fonttype": "none", "figure.dpi": 100,
})

ap = argparse.ArgumentParser()
ap.add_argument("--site-days", required=True)
ap.add_argument("--suffix", default="")
ap.add_argument("--font-scale", type=float, default=1.0)
a = ap.parse_args()
plt.rcParams["font.size"] = 8.5 * a.font_scale

tr = pd.read_csv(os.path.join(ROOT, "pilot", "comparator_training.csv"))
s = tr[tr.smoke_usg].copy()
s["max_nb"] = np.expm1(s.log_max_nb)
s["near_km"] = np.exp(s.log_near_km)  # comparator_lib: log(km), not log1p
s["idw_flag"] = s.idw >= USG
s["hidden"] = s.max_nb < USG
coords = (pd.read_csv(a.site_days, usecols=["site", "lat", "lon", "state", "site_name"])
          .drop_duplicates("site").set_index("site"))
s = s.join(coords, on="site")
nums = {}
nums["smoke_usg_site_days"] = len(s)
nums["hidden_extreme_site_days"] = int(s.hidden.sum())
nums["hidden_extremes_idw_missed"] = int((s.hidden & ~s.idw_flag).sum())
nums["other_site_days"] = int((~s.hidden).sum())
nums["other_idw_missed"] = int((~s.hidden & ~s.idw_flag).sum())
nums["all_idw_missed"] = int((~s.idw_flag).sum())
nums["hidden_share_of_misses"] = round(nums["hidden_extremes_idw_missed"] / nums["all_idw_missed"], 4)
nums["sites_with_hidden_extreme"] = int(s[s.hidden].site.nunique())
nums["sites_in_frame"] = int(s.site.nunique())
nums["states_with_hidden_extreme"] = int(s[s.hidden].state.nunique())
nums["max_hidden_truth"] = float(s[s.hidden].truth.max())


def save(fig, name):
    name = name + a.suffix
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=300 if ext == "png" else None,
                    bbox_inches="tight", pad_inches=0.02, facecolor=PAPER)
    plt.close(fig)


# ---------- Figure A: where hidden extremes happened (map) ----------
geo = json.load(open(os.path.join(HERE, "us-states.json")))
WEST = {"Washington", "Oregon", "California", "Idaho", "Nevada", "Montana", "Wyoming", "Utah", "Colorado",
        "Arizona", "New Mexico"}
fig, ax = plt.subplots(figsize=(5.2, 5.6))
for ft in geo["features"]:
    if ft["properties"]["name"] not in WEST:
        continue
    g = ft["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        x, y = zip(*poly[0])
        ax.fill(x, y, color=LAND, ec="#ffffff", lw=0.8, zorder=1)
w = s[s.region == "West"]
allsites = w.drop_duplicates("site")
ax.scatter(allsites.lon, allsites.lat, s=5, c=OTHER, alpha=0.55, lw=0, zorder=2)
hx = w[w.hidden].groupby("site").agg(n=("date", "size"), lat=("lat", "first"), lon=("lon", "first"))
ax.scatter(hx.lon, hx.lat, s=12 + 14 * hx.n, facecolor=EXTREME, edgecolor="white", lw=0.6, alpha=0.9, zorder=3)
nums["west_sites_shown"] = int(len(allsites))
nums["west_hidden_sites_shown"] = int(len(hx))
nums["west_hidden_site_days_shown"] = int(hx.n.sum())
for n in (1, 3, 6):
    ax.scatter([], [], s=12 + 14 * n, facecolor=EXTREME, edgecolor="white", label=f"{n} hidden-extreme day" + ("s" if n > 1 else ""))
ax.scatter([], [], s=5, c=OTHER, label="Other monitors in the frame")
ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.93), frameon=False, fontsize=7.5 * a.font_scale, handletextpad=0.4, labelspacing=0.9)
ax.set_aspect(1 / np.cos(np.radians(40)))
ax.set_xlim(-125, -102.5)
ax.set_ylim(31, 49.2)
ax.axis("off")
nums["california_hidden_site_days"] = int(w[w.hidden & (w.state == "California")].shape[0])
save_leg = ax.get_legend()
fig.savefig(os.path.join(OUT, "fig_a_map_hidden_extremes" + a.suffix + ".svg"), bbox_inches="tight", pad_inches=0.02)
fig.savefig(os.path.join(OUT, "fig_a_map_hidden_extremes" + a.suffix + ".png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
save_leg.remove()
save(fig, "fig_a_map_nolegend")

# ---------- Figure B: the IDW ceiling ----------
fig, ax = plt.subplots(figsize=(5.6, 4.2))
ax.axvspan(0.5, USG, color="#f6e7dd", lw=0, zorder=0)
for flag, col, mk, sz, lab in ((True, OTHER, "o", 7, "IDW estimate 35.5 or more (flagged)"),
                               (False, EXTREME, "x", 14, "IDW estimate below 35.5 (missed)")):
    m = s.idw_flag == flag
    ax.scatter(s.max_nb[m], s.truth[m], s=sz, c=col, marker=mk, lw=0.7 if mk == "x" else 0, alpha=0.75 if flag else 0.9,
               zorder=2, label=lab)
ax.set_xscale("log"); ax.set_yscale("log")
ax.axvline(USG, color=INK2, lw=0.6, ls=(0, (3, 3)))
ax.axhline(USG, color=INK2, lw=0.6, ls=(0, (3, 3)))
ticks = [3, 10, 35.5, 100, 300]
ax.set_xticks(ticks); ax.set_xticklabels(["3", "10", "35.5", "100", "300"])
ax.set_yticks([35.5, 50, 100, 200, 500]); ax.set_yticklabels(["35.5", "50", "100", "200", "500"])
ax.minorticks_off()
ax.set_xlim(1.5, float(s.max_nb.max()) * 1.1)
ax.set_ylim(33, float(s.truth.max()) * 1.1)
ax.set_xlabel("Highest reading among the 3-5 neighboring monitors (µg/m³)")
ax.set_ylabel("Measured PM2.5 at the withheld monitor (µg/m³)")
ax.text(1.75, float(s.truth.max()) * 0.95, "All neighbors below 35.5,\nso IDW stays below 35.5",
        fontsize=7.8 * a.font_scale, color=EXTREME, va="top", fontweight="medium")
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
ax.text(260, 900, "Flagged by IDW", fontsize=7.6 * a.font_scale, color=OTHER, ha="center", fontweight="medium")
ax.text(1.75, 42, "Missed by IDW", fontsize=7.6 * a.font_scale, color=EXTREME, ha="left", fontweight="medium")
save(fig, "fig_b_idw_ceiling")

# ---------- Figure C: IDW miss rate by nearest-neighbor distance ----------
bands = [(10, 25), (25, 50), (50, 151)]
rows = []
for lo, hi in bands:
    m = (s.near_km >= lo) & (s.near_km < hi)
    n = int(m.sum())
    miss = float((~s.idw_flag[m]).mean()) if n else np.nan
    p = miss
    se = np.sqrt(p * (1 - p) / n) if n else np.nan  # site-days are not independent: descriptive only
    rows.append({"band": f"{lo}-{hi if hi < 151 else 115} km", "n": n, "miss": miss,
                 "lo": max(0, p - 1.96 * se), "hi": min(1, p + 1.96 * se),
                 "hidden_share": float(s.hidden[m].mean()) if n else np.nan})
bd = pd.DataFrame(rows)
bd.to_csv(os.path.join(OUT, "fig_c_distance_bands.csv"), index=False)
fig, ax = plt.subplots(figsize=(5.0, 1.75))
y = np.arange(len(bd))[::-1]
ax.hlines(y, bd.lo * 100, bd.hi * 100, color=OTHER, lw=1.4)
ax.scatter(bd.miss * 100, y, s=26, c=INK, zorder=3)
for yi, r in zip(y, bd.itertuples()):
    ax.text(r.hi * 100 + 1.2, yi, f"{r.miss*100:.1f}%  (n = {r.n:,})", va="center", fontsize=7.6 * a.font_scale, color=INK2)
ax.set_yticks(y); ax.set_yticklabels(bd.band)
ax.set_xlim(0, 45)
ax.set_xlabel("IDW miss rate on smoke-supported site-days at 35.5 µg/m³ or more (%)")
for sp in ("top", "right", "left"):
    ax.spines[sp].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_ylim(-0.6, len(bd) - 0.2)
ax.text(-0.02, 1.02, "Nearest neighbor", transform=ax.transAxes, ha="right", fontsize=7.4 * a.font_scale, color=INK2, va="bottom")
save(fig, "fig_c_miss_by_distance")

pd.Series(nums).to_csv(os.path.join(OUT, "figure_numbers.csv"), header=["value"])
print(pd.Series(nums).to_string())
print(bd.round(4).to_string(index=False))
