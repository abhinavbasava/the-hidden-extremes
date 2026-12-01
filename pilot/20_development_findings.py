"""Step 20 (v15): the development-data findings, computed from committed files only.

Why: ChatGPT's v14 audit recomputed several findings from our files (severity of hidden extremes, the
2020 imbalance, the common-target radius comparison, the 6.41x prevalence ratio, the strongest single
case, and the 2,339 vs 2,358 population difference). Claude reproduced every number. This script makes
them reproducible in one command, so the portfolio quotes a table, not a chat.

All of it is DEVELOPMENT evidence (2018-2020 archives and the 2021-2025 automated screen before human
review). None of it is an AI result.

Inputs (defaults are the committed files):
  pilot/radius_rows_smoke_usg.csv            West smoke-supported USG+ rows with 150 and 200 km neighbors
  episodes/sizing_200km/exclusion_ledger.csv the 2021-2025 screen: kept and excluded groups
  pilot/comparator_training.csv               the comparator's training rows (for the population check)
  pilot/pilot_targets.csv                     the engineering pilot's 50 targets
  pilot/truth_instrument_dev_classes.csv      optional, from 21_truth_instrument_audit.py
Writes pilot/development_findings.csv (one row per number, with its definition) and prints it.
"""
import argparse
import os

import numpy as np
import pandas as pd

USG = 35.5
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def findings(rows_path, ledger_path, training_path, pilot_path, radius=200):
    r = pd.read_csv(rows_path, dtype={"site": str})
    out = []

    def add(section, name, value, definition):
        out.append({"section": section, "finding": name, "value": value, "definition": definition})

    R = radius
    d = r[r[f"n_{R}"] >= 3].copy()
    d["year"] = d.date.astype(str).str[:4]
    hid = d[f"max_{R}"] < USG
    miss = d[f"idw_{R}"] < USG
    if (d.loc[hid, f"idw_{R}"] >= USG).any():
        raise SystemExit("REFUSED: IDW exceeded its highest neighbor; the radius rows are corrupt")
    add("ceiling", "eligible smoke-supported USG+ site-days", len(d), f">= 3 neighbors within {R} km, 2018-2020, West")
    add("ceiling", "hidden extremes", int(hid.sum()), "every neighbor below 35.5")
    add("ceiling", "IDW misses, all", int(miss.sum()), "IDW below 35.5")
    add("ceiling", "IDW misses that are hidden extremes", int((hid & miss).sum()), "IDW cannot exceed its highest input")
    add("ceiling", "hidden-extreme share of all IDW misses", round((hid & miss).sum() / miss.sum(), 4), "")
    add("ceiling", "IDW miss rate when some neighbor is at or above 35.5", round(miss[~hid].mean(), 4), "")
    for th in (40, 45, 50, 55.5, 75, 100):
        add("severity", f"hidden extremes with truth >= {th:g}", int((d.loc[hid, "truth"] >= th).sum()),
            "how far above the line the hidden extremes reach")
    add("severity", "median truth of hidden extremes", float(d.loc[hid, "truth"].median()), "µg/m³")
    for y, g in d.groupby("year"):
        add("years", f"{y}: eligible site-days", len(g), "")
        add("years", f"{y}: hidden extremes", int((g[f"max_{R}"] < USG).sum()), "")
    add("years", "share of eligible site-days from 2020", round((d.year == "2020").mean(), 4),
        "the development years are not balanced")
    top = d[hid].sort_values("truth", ascending=False).head(5)
    for i, t in enumerate(top.itertuples(), 1):
        add("cases", f"hidden extreme #{i}", f"{t.site} {t.date}: truth {t.truth:g}, IDW {getattr(t, f'idw_{R}'):.1f}, "
            f"highest neighbor {getattr(t, f'max_{R}'):g}, nearest {getattr(t, f'near_{R}'):g} km", "")
    sites_top2 = top.site.iloc[:2].tolist()
    add("cases", "the two largest hidden extremes share one monitor", str(len(set(sites_top2)) == 1),
        "site-days are not independent events")

    c = r[(r.n_150 >= 3) & (r.n_200 >= 3)]
    add("radius", "common targets (eligible at 150 and 200 km)", len(c), "")
    add("radius", "IDW misses on common targets, 150 km", int((c.idw_150 < USG).sum()), "")
    add("radius", "IDW misses on common targets, 200 km", int((c.idw_200 < USG).sum()), "")
    add("radius", "common targets detected at 150 km, missed at 200 km",
        int(((c.idw_150 >= USG) & (c.idw_200 < USG)).sum()), "")
    add("radius", "common targets missed at 150 km, detected at 200 km",
        int(((c.idw_150 < USG) & (c.idw_200 >= USG)).sum()), "")
    add("radius", "hidden extremes on common targets, 150 / 200 km",
        f"{int((c.max_150 < USG).sum())} / {int((c.max_200 < USG).sum())}", "")
    new = r[(r.n_150 < 3) & (r.n_200 >= 3)]
    add("radius", "site-days added by 200 km", len(new), "")
    add("radius", "median nearest-neighbor distance of added site-days (km)", float(new.near_200.median()),
        "200 km buys coverage of sparse places, not accuracy")

    led = pd.read_csv(ledger_path)
    kept = led[led.kept_by_screen.astype(str) == "True"]
    exc = led[led.kept_by_screen.astype(str) != "True"]
    k_e, k_c = kept.with_enough_neighbors.sum(), kept.ceiling_days_with_enough_neighbors.sum()
    x_e, x_c = exc.with_enough_neighbors.sum(), exc.ceiling_days_with_enough_neighbors.sum()
    add("screen", "excluded share of eligible high site-days", round(x_e / (x_e + k_e), 4), "2021-2025, before review")
    add("screen", "excluded share of hidden extremes", round(x_c / (x_c + k_c), 4), "")
    add("screen", "hidden-extreme prevalence, excluded groups", round(x_c / x_e, 4), f"{int(x_c)} of {int(x_e)}")
    add("screen", "hidden-extreme prevalence, kept groups", round(k_c / k_e, 4), f"{int(k_c)} of {int(k_e)}")
    add("screen", "prevalence ratio, excluded / kept", round((x_c / x_e) / (k_c / k_e), 2),
        "related by construction (small groups have fewer high neighbors); not a causal claim")

    t = pd.read_csv(training_path, dtype={"site": str})
    u = t[t.smoke_usg.astype(str) == "True"]
    pt = pd.read_csv(pilot_path, dtype={"site": str})
    r150 = r[r.n_150 >= 3]
    k_rad, k_tr = set(zip(r150.site, r150.date)), set(zip(u.site, u.date))
    pk = set(zip(pt.site, pt.date.astype(str)))
    add("populations", "comparator training: smoke-supported USG+ rows", len(u),
        f"West {int((u.region == 'West').sum())}, Southeast {int((u.region == 'Southeast').sum())}")
    add("populations", "radius rows at 150 km", len(r150), "West only")
    add("populations", "in the radius rows but not in training", len(k_rad - k_tr),
        f"{sum(k in pk for k in k_rad - k_tr)} of them are engineering-pilot targets, held out of training")
    add("populations", "in training but not in the radius rows", len(k_tr - k_rad),
        "; ".join(f"{s} {dt}" for s, dt in sorted(k_tr - k_rad)))
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=os.path.join(HERE, "radius_rows_smoke_usg.csv"))
    ap.add_argument("--ledger", default=os.path.join(ROOT, "episodes", "sizing_200km", "exclusion_ledger.csv"))
    ap.add_argument("--training", default=os.path.join(HERE, "comparator_training.csv"))
    ap.add_argument("--pilot", default=os.path.join(HERE, "pilot_targets.csv"))
    ap.add_argument("--out", default=os.path.join(HERE, "development_findings.csv"))
    a = ap.parse_args()
    f = findings(a.rows, a.ledger, a.training, a.pilot)
    f.to_csv(a.out, index=False)
    with pd.option_context("display.width", 200, "display.max_colwidth", 90):
        print(f[["section", "finding", "value"]].to_string(index=False))
    print(f"\n{len(f)} findings written to {a.out} (development evidence; not AI results)")


if __name__ == "__main__":
    main()
