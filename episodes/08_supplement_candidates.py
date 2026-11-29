"""Step 8 (PROPOSED v12): candidates for a SEPARATE, descriptive "localized extremes" supplement.

Why (ChatGPT v11 audit, reproduced): the three-site screen drops West groups with
1-2 high sites, and 58 of their 76 target-eligible high days (76%) are hidden
extremes, against 141 of 1,419 (10%) in the episodes it keeps (150 km rule). The
study's title is about exactly those days. The fix is a second population with
its own review, sampling and analysis, reported beside the primary result and
NEVER pooled with it (pooling to cross the 20-family guard would change the
question after seeing the counts).

Roster: West candidates rejected by the screen for having 1-2 high sites whose
smoke evidence is strong (Medium/Heavy plume over at least half of their high
site-days). Partial-plume rejects stay out: their smoke evidence is weaker.
Families: the step-4 rule (centers within 800 km, date ranges within 3 days),
IDs prefixed S so they can never collide with primary families.

Review is harder here: one monitor reading high can come from a local source
(dust, construction, residential burning, an industrial upset, a monitor fault).
Reviewers keep a candidate only with independent evidence of wildfire smoke at
that place and time (an incident or perimeter upwind, an agency smoke advisory,
the monitor's hourly trace rising and falling with the plume).

Pipeline (the same code as the primary, labeled):
  python 08_supplement_candidates.py candidate_smoke_episodes_v2.csv supplement_candidates.csv
  python 05_review_sheet.py supplement_candidates.csv supplement_review_sheet.csv
  python 06_build_registry.py <site_days> supplement_candidates.csv site_days_episode.csv.gz \
         supplement_review_sheet.csv <hms_cache> <out_dir> --population supplement [--automated]
  then 07_sample_confirmatory.py, ../pilot/07_context.py and a separate freeze (--population supplement):
  the scorer labels every number SUPPLEMENT and prints no Q1 or Q2 verdict.
"""
import sys

import numpy as np
import pandas as pd

GAP_KM, GAP_DAYS = 800, 3
ep = pd.read_csv(sys.argv[1])
s = ep[(ep.region == "West") & ~ep.eligible & (ep.n_sites <= 2) & (ep.smoke_evidence == "strong")].copy()
s = s.sort_values(["start", "episode_id"]).reset_index(drop=True)
st, en = pd.to_datetime(s.start), pd.to_datetime(s.end)


def km(a, b, c, d):
    p = np.pi / 180
    x = np.sin((c - a) * p / 2) ** 2 + np.cos(a * p) * np.cos(c * p) * np.sin((d - b) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(x))


par = list(range(len(s)))


def find(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


for i in range(len(s)):
    for j in range(i + 1, len(s)):
        gap = max((st[j] - en[i]).days, (st[i] - en[j]).days, 0)
        if gap <= GAP_DAYS and km(s.center_lat[i], s.center_lon[i], s.center_lat[j], s.center_lon[j]) <= GAP_KM:
            par[find(i)] = find(j)
roots = [find(i) for i in range(len(s))]
order = {r: k for k, r in enumerate(dict.fromkeys(roots), 1)}
s["family_id"] = [f"S{order[r]:02d}" for r in roots]
s["screen_eligible"] = s.eligible
s["eligible"] = True  # eligible for the SUPPLEMENT roster; the primary screen rejected every one
s["population"] = "supplement"
s.to_csv(sys.argv[2], index=False)
print(f"{len(s)} supplement candidates in {s.family_id.nunique()} families "
      f"({int((s.n_sites == 1).sum())} single-site, {int((s.n_sites == 2).sum())} two-site); "
      f"{int(s.n_site_days.sum())} high site-days before the footprint and neighbor rules")
