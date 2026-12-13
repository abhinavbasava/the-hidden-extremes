"""End-to-end synthetic confirmatory test. v12 release gate (ChatGPT v11 audit:
"a successful synthetic confirmatory run, beginning with a reviewed registry
and ending with a family-weighted result").

What it does, offline, in a temporary copy of the repository:
  1. builds a synthetic world: 13 Oregon monitors on a line 25 km apart plus one
     isolated monitor, 2018-2025 daily PM2.5, NOAA-HMS-style plume shapefiles,
     one weather station with ISD-Lite hourly files, candidate smoke episodes
     and their high site-days
  2. runs the REAL pipeline: 05 review sheet -> 06 registry (human review,
     including a merge and an exclusion) -> 07 sampler -> 07_context bridge
     -> 08 prompts -> 12 comparator -> 13 confirmatory freeze (signed approval
     rows) -> 09 generator (fake HTTP endpoint, tests/e2e/fake_provider.py)
     -> validator postflight -> 10 scorer
  3. recomputes the primary estimate from the raw files with its own code
     (strict parser, family-level design-weighted Hajek rates) and checks it
     against the scorer, then hand-checks one family
  4. runs the negative cases; each must be refused with the expected reason

Nothing here touches real EPA data or calls a model. Run from anywhere:
    python pilot/tests/e2e/e2e_confirmatory.py [--keep] [--fast]
`--fast` uses a 50-target/25-family synthetic subset, 100 bootstrap draws and a deterministic timezone stub;
production settings and the production scorer are unchanged. About 7 minutes for the full fixture.
"""
import argparse
import gzip
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
MODEL = "claude-fixture-5-5"  # v13: a dateless ID from the 4.6 generation on is a pinned snapshot
SEED = 11
CHECKS = []


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check(ok, what):
    CHECKS.append((bool(ok), what))
    print(("  PASS  " if ok else "  FAIL  ") + what, flush=True)
    return ok


def run(cmd, cwd, expect_ok=True, expect=(), label=None, env=None):
    e = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "ANTHROPIC_API_KEY": "fixture-not-a-key", **(env or {})}
    p = subprocess.run([sys.executable] + cmd, cwd=cwd, capture_output=True, text=True, env=e)
    out = p.stdout + p.stderr
    ok = (p.returncode == 0) == expect_ok and all(x in out for x in expect)
    check(ok, label or " ".join(cmd)[:110])
    if not ok:
        print("    ---- output ----\n    " + out[-3000:].replace("\n", "\n    "))
    return out


# ---------------------------------------------------------------- fixture
LAT0, LON0, STEP = 42.30, -121.50, 25.0
R = 6371.0


def build_fixture(fx):
    os.makedirs(os.path.join(fx, "cache"), exist_ok=True)
    dlat = STEP / (R * math.pi / 180)
    sites = [{"site": f"41-900-{i:04d}", "site_name": f"Fixture Line {chr(65 + i)}", "lat": LAT0 + i * dlat,
              "lon": LON0} for i in range(13)]
    dlon = math.degrees(2 * math.asin(math.sin(145 / (2 * R)) / math.cos(math.radians(LAT0))))
    sites.append({"site": "41-900-0099", "site_name": "Fixture Isolated", "lat": LAT0, "lon": LON0 + dlon})
    S = pd.DataFrame(sites).assign(state="Oregon", region="West", n_instruments=1)
    pats = [{0}, {0, 5, 6}, {3}, {2, 3, 9}]
    rng = np.random.default_rng(2027)

    def day(date, highs):
        v = rng.uniform(8, 30, len(S)).round(1)
        for i in highs:
            v[i] = round(float(rng.uniform(40, 110)), 1)
        return S.assign(date=date, pm25=v)

    # confirmatory years: 24 one-family episodes, plus a 2-day episode, a screen reject,
    # a review exclusion, a merge and an overlapping footprint
    conf = [f"{y}-{md}" for y in range(2021, 2026) for md in ("07-10", "07-28", "08-15", "09-03", "09-21")]
    ep_days, light_north = {}, set()
    for f in range(24):
        ep_days[f"E{f + 1:03d}"] = [(conf[f], pats[f % 4])]
        if f % 5 == 4:
            light_north.add(conf[f])
    ep_days["E001"].append(("2021-07-11", pats[0]))
    ep_days["E025"] = [(conf[24], {0, 5})]          # 2 high sites: the screen rejects it
    ep_days["E026"] = [("2025-09-22", {0})]          # eligible, excluded at review
    ep_days["E027"] = [("2021-08-16", {0})]          # eligible, merged into E003 at review
    ep_days["E028"] = [(conf[3], {11})]              # same day as E004: overlapping footprints
    frames, emap = {}, []
    for e, days in ep_days.items():
        for date, highs in days:
            if date not in frames:
                frames[date] = day(date, highs)
            else:  # second episode on a date: add its highs to the same day
                d = frames[date]
                for i in highs:
                    d.loc[i, "pm25"] = round(float(rng.uniform(40, 110)), 1)
            for i in highs:
                emap.append({"episode_id": e, "date": date, "i": i})
    sd = pd.concat(frames.values(), ignore_index=True)
    train = [f"{y}-{md}" for y in (2018, 2019, 2020)
             for md in ("06-15", "07-05", "07-20", "08-01", "08-12", "08-25", "09-05", "09-18", "10-02", "10-15")]
    tr = pd.concat([day(d, pats[k % 4]) for k, d in enumerate(train)], ignore_index=True)
    light_north |= {d for k, d in enumerate(train) if k % 5 == 4}
    cols = ["site", "date", "pm25", "n_instruments", "state", "site_name", "lat", "lon", "region"]
    sd[cols].to_csv(os.path.join(fx, "site_days_2021_2025.csv"), index=False)
    tr[cols].to_csv(os.path.join(fx, "site_days_2018_2020.csv"), index=False)

    # HMS: Medium south of 43.6 N; north of it Medium, or Light on the "light_north" dates
    tmp = os.path.join(fx, "_shp")
    for date in sorted(set(sd.date) | set(tr.date)):
        north = "Light" if date in light_north else "Medium"
        g = gpd.GeoDataFrame({"Density": ["Medium", north]},
                             geometry=[box(-123.5, 41.5, -118.5, 43.6), box(-123.5, 43.6, -118.5, 45.5)], crs=4326)
        os.makedirs(tmp, exist_ok=True)
        stem = f"hms_smoke{date.replace('-', '')}"
        g.to_file(os.path.join(tmp, stem + ".shp"))
        with zipfile.ZipFile(os.path.join(fx, "cache", stem + ".zip"), "w") as z:
            for ext in (".shp", ".shx", ".dbf", ".prj", ".cpg"):
                pth = os.path.join(tmp, stem + ext)
                if os.path.exists(pth):
                    z.write(pth, stem + ext)
        shutil.rmtree(tmp)
    dens = lambda date, lat: 2 if lat < 43.6 or date not in light_north else 1  # noqa: E731

    # one weather station, ISD-Lite hourly files for 2018-2025
    pd.DataFrame([{"USAF": "999001", "WBAN": "99999", "STATION NAME": "FIXTURE STATION", "CTRY": "US",
                   "STATE": "OR", "ICAO": "", "LAT": "+43.000", "LON": "-121.450", "ELEV(M)": "+1000.0",
                   "BEGIN": "20150101", "END": "20261231"}]).to_csv(os.path.join(fx, "isd-history.csv"),
                                                                     index=False, quoting=1)
    for y in range(2018, 2026):
        t = pd.date_range(f"{y}-01-01", f"{y}-12-31 23:00", freq="h")
        lines = [f"{x.year} {x.month:02d} {x.day:02d} {x.hour:02d} {int(150 + 80 * math.sin(2 * math.pi * x.hour / 24))}"
                 f" 60 10130 270 25 0 0 -9999" for x in t]
        with gzip.open(os.path.join(fx, "cache", f"isdlite_999001-99999-{y}.gz"), "wt") as fh:
            fh.write("\n".join(lines) + "\n")

    # candidate episodes (the screen's output) and the map of their high site-days
    em = pd.DataFrame(emap).merge(S.reset_index().rename(columns={"index": "i"}), on="i")
    em = em.merge(sd[["site", "date", "pm25"]], on=["site", "date"])
    em["hms_density"] = [dens(d, la) for d, la in zip(em.date, em.lat)]
    em["hms_note"] = ""
    em[["site", "date", "pm25", "n_instruments", "state", "site_name", "lat", "lon", "region", "hms_density",
        "hms_note", "episode_id"]].to_csv(os.path.join(fx, "site_days_episode.csv"), index=False)
    rows = []
    for e, g in em.groupby("episode_id"):
        n = g.site.nunique()
        fam = {"E027": "F27", "E028": "F28", "E025": "F25", "E026": "F26"}.get(e, f"F{int(e[1:]):02d}")
        pk = g.loc[g.pm25.idxmax()]
        rows.append({"episode_id": e, "start": g.date.min(), "end": g.date.max(), "days": g.date.nunique(),
                     "region": "West", "states": "Oregon", "n_sites": n, "n_site_days": len(g),
                     "peak_pm25": pk.pm25, "peak_site": pk.site_name, "peak_date": pk.date,
                     "share_med_heavy_plume": round(float((g.hms_density >= 2).mean()), 2), "share_any_plume": 1.0,
                     "center_lat": round(g.lat.mean(), 2), "center_lon": round(g.lon.mean(), 2),
                     "winter_flag": False, "holiday_flag": False, "smoke_evidence": "strong",
                     "single_site": n == 1, "long_merge": False, "near_other": 0,
                     "eligible": e != "E025", "needs_review": False, "family_id": fam})
    pd.DataFrame(rows).to_csv(os.path.join(fx, "candidates.csv"), index=False)
    return sd, tr


def fill_review(blank, out, mutate=None):
    rv = pd.read_csv(blank, dtype=str).fillna("")
    for i, r in rv.iterrows():
        e = r.episode_id
        dec = {"E026": "exclude", "E027": "merge_with:E003"}.get(e, "keep")
        a_, b_ = dec, dec
        if e == "E026":
            a_, b_ = "exclude", "keep"
        rv.loc[i, ["source_fires", "ground_consistent", "decision", "decision_reason", "reviewer_A", "reviewer_B",
                   "agreement"]] = ["fixture fire", "yes", dec, f"fixture: {dec}", a_, b_,
                                    "yes" if a_ == b_ else "no"]
        rv.loc[i, "source_urls"] = "" if dec == "exclude" else "https://example.org/fixture-incident-a https://example.net/fixture-incident-b"
        rv.loc[i, "reviewer_A_source_urls"] = "" if a_ == "exclude" else "https://example.org/fixture-incident-a https://example.net/fixture-incident-b"
        rv.loc[i, "reviewer_B_source_urls"] = "" if b_ == "exclude" else "https://example.org/fixture-incident-a https://example.net/fixture-incident-b"
        rv.loc[i, "resolved_note"] = "2026-11-28 fixture: no incident record, settled exclude" if a_ != b_ else ""
        rv.loc[i, ["reviewer_A_signed", "reviewer_B_signed"]] = ["2026-11-28 AB", "2026-11-28 PS"]
    if mutate:
        mutate(rv)
    rv.to_csv(out, index=False)


def fill_approval(path, values, status="approved"):
    t = open(path).read()
    t = re.sub(r"\*\*Status:\*\*[^\n]*", f"**Status:** {status} (synthetic fixture only)", t)
    out = []
    for line in t.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| ") and len(cells) == 4 and cells[0] not in ("Item",) and not set(cells[0]) <= set("-: "):
            v = next((val for pre, val in values.items() if cells[0].startswith(pre)), "as in analysis_plan.json")
            line = f"| {cells[0]} | {v} | 2026-11-28 AB | 2026-11-28 PS |"
        out.append(line)
    open(path, "w").write("\n".join(out) + "\n")


# ---------------------------------------------------------------- independent recomputation
def strict(text):
    try:
        v = json.loads(re.search(r"\{.*\}", str(text), re.S).group(0))["pm25_ug_m3"]
    except Exception:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
        return None
    return float(v)


def recompute(P):
    key = pd.read_csv(os.path.join(P, "scoring_key.csv"))
    inp = pd.read_csv(os.path.join(P, "pilot_inputs.csv"))
    gen = pd.read_csv(os.path.join(P, "gen_e2e.csv"))
    gen["v"] = gen.raw_response.map(strict)
    med = (gen.groupby(["target_id", "generation_condition"]).v
           .apply(lambda s: s.dropna().median() if s.notna().sum() >= 2 else np.nan).unstack())
    d = key.merge(inp[["target_id", "region"]], on="target_id").set_index("target_id").join(med)
    pm = d.adjudicated_wildfire & (d.region == "West") & (d.truth_pm25 >= 35.5) & d.hms_plume.isin(["Medium", "Heavy"])
    x = d[pm]
    miss_b = (~(x.arm_b >= 35.5)).astype(float)  # unavailable (NaN) counts as a miss on a high day
    miss_i = (~(x.baseline_idw >= 35.5)).astype(float)
    w = x.design_weight
    per = ((miss_b - miss_i) * w).groupby(x.family_id).sum() / w.groupby(x.family_id).sum()
    return per, x, gen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder")
    ap.add_argument("--fast", action="store_true", help="test-only: use 100 bootstrap draws and cap 1 in the temporary fixture")
    a = ap.parse_args()
    T = tempfile.mkdtemp(prefix="e2e_confirmatory_")
    print(f"working copy: {T}")
    P, E, FX = os.path.join(T, "pilot"), os.path.join(T, "episodes"), os.path.join(T, "fx")
    os.makedirs(os.path.join(P, "tests", "e2e"))
    os.makedirs(E)
    for f in os.listdir(os.path.join(ROOT, "pilot")):
        if f.endswith(".py") or f in ("design_config.json", "collocated_disagreement.csv", "raw_sources_manifest.csv",
                                      "inference_simulation.csv", "inference_simulation_q2_rule.csv", "analysis_plan.json",
                                      "rare_effect_stress.csv"):
            shutil.copy2(os.path.join(ROOT, "pilot", f), P)
    # Test-only stub: the execution image may not include timezonefinder. The synthetic fixture
    # contains only West sites, so a deterministic Pacific timezone is sufficient for this test.
    with open(os.path.join(P, "timezonefinder.py"), "w") as f:
        f.write("class TimezoneFinder:\n    def timezone_at(self, lng=None, lat=None):\n        return 'America/Los_Angeles'\n")
    if a.fast:
        scorer = os.path.join(P, "10_score.py")
        code = open(scorer).read()
        patched = code.replace('B, Q2_DRAWS = 2000, 4999', 'B, Q2_DRAWS = 100, 100')
        if patched == code:
            raise SystemExit("--fast patch could not find the production bootstrap defaults")
        open(scorer, "w").write(patched)
        print("TEST ONLY: temporary end-to-end copy uses 100 bootstrap draws and cap 1; production settings unchanged")
    shutil.copy2(os.path.join(ROOT, "pilot", "tests", "e2e", "fake_provider.py"), os.path.join(P, "tests", "e2e"))
    for f in os.listdir(os.path.join(ROOT, "episodes")):
        if f.endswith(".py") or f in ("aqs_88101_method_classes.csv", "primary_monitor_periods_TEMPLATE.csv"):
            shutil.copy2(os.path.join(ROOT, "episodes", f), E)
    shutil.copy2(os.path.join(ROOT, "PROTOCOL_APPROVAL.md"), T)
    APPROVAL = os.path.join(T, "PROTOCOL_APPROVAL.md")

    print("\n[1] synthetic fixture")
    sd, tr = build_fixture(FX)
    print(f"  {len(sd)} site-days 2021-2025, {len(tr)} site-days 2018-2020, "
          f"{len(os.listdir(os.path.join(FX, 'cache')))} cached HMS/ISD files")

    print("\n[2] review sheet and registry")
    reg_args = [os.path.join(FX, "site_days_2021_2025.csv"), os.path.join(FX, "candidates.csv"),
                os.path.join(FX, "site_days_episode.csv")]
    run(["05_review_sheet.py", os.path.join(FX, "candidates.csv"), os.path.join(FX, "review_blank.csv")], E,
        label="05 writes the blank review sheet")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review_blank.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_x")], E, expect_ok=False, expect=["review decisions are blank"],
        label="NEG 06 refuses a blank review without --automated")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review_blank.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_auto"), "--automated"], E, label="06 --automated writes a labeled sizing registry")

    def bad(rv):
        rv.loc[rv.episode_id == "E005", ["decision", "reviewer_A", "reviewer_B"]] = "include"  # the v11 word
        rv.loc[rv.episode_id == "E006", ["reviewer_B"]] = "exclude"  # agreement still says yes
    fill_review(os.path.join(FX, "review_blank.csv"), os.path.join(FX, "review_bad.csv"), bad)
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review_bad.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_x")], E, expect_ok=False,
        expect=["E005: decision 'include' is not keep", "E006: agreement says 'yes'"],
        label="NEG 06 refuses 'include' and an agreement that contradicts the two reviewers")
    def weak(rv):  # v13 gate: kept without consistent ground evidence, a non-link source, one person signing twice
        rv.loc[rv.episode_id == "E007", "ground_consistent"] = "no"
        rv.loc[rv.episode_id == "E008", "reviewer_A_source_urls"] = "not a URL"
        rv.loc[rv.episode_id == "E009", "reviewer_B_signed"] = "2026-11-28 AB"
        rv.loc[rv.episode_id == "E010", "reviewer_A_signed"] = "2026-02-31 AB"
    fill_review(os.path.join(FX, "review_blank.csv"), os.path.join(FX, "review_weak.csv"), weak)
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review_weak.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_x")], E, expect_ok=False,
        expect=["E007: kept or merged while ground_consistent is 'no'", "E008: reviewer_A_source_urls contains a non-http(s) or malformed URL",
                "E009: reviewer_A_signed and reviewer_B_signed carry the same initials",
                "E010: reviewer_A_signed 2026-02-31 is not a real calendar date"],
        label="NEG 06 refuses weak evidence, a non-link source, one initials twice and an impossible date")
    # v13: the real review path: two independent files, merged by 09_merge_reviews.py
    blank = pd.read_csv(os.path.join(FX, "review_blank.csv"), dtype=str)
    for who, ini in (("A", "AB"), ("B", "PS")):
        rows = []
        for e in blank.episode_id:
            dec = {"E026": "exclude" if who == "A" else "keep", "E027": "merge_with:E003"}.get(e, "keep")
            rows.append({"episode_id": e, "independent_decision": dec, "reason": f"fixture reviewer {who}: {dec}",
                         "source_1_url": f"https://example.org/fixture-{who}-incident-a",
                         "source_2_url": f"https://example.net/fixture-{who}-incident-b",
                         "surface_smoke_evidence": "yes", "alternative_sources_checked": "none found",
                         "proposed_family": "", "review_date": "2026-11-28", "initials": ini})
        pd.DataFrame(rows).to_csv(os.path.join(FX, f"reviewer_{who}.csv"), index=False)
    bad_b = pd.read_csv(os.path.join(FX, "reviewer_B.csv"), dtype=str)
    bad_b.loc[0, "review_date"] = "2026-13-01"
    bad_b.to_csv(os.path.join(FX, "reviewer_B_bad.csv"), index=False)
    run(["09_merge_reviews.py", os.path.join(FX, "review_blank.csv"), os.path.join(FX, "reviewer_A.csv"),
         os.path.join(FX, "reviewer_B_bad.csv"), os.path.join(FX, "merged_x.csv")], E, expect_ok=False,
        expect=["not a real calendar date"], label="NEG 09_merge_reviews refuses an impossible review date")
    run(["09_merge_reviews.py", os.path.join(FX, "review_blank.csv"), os.path.join(FX, "reviewer_A.csv"),
         os.path.join(FX, "reviewer_B.csv"), os.path.join(FX, "merged.csv")], E,
        expect=["1 to settle"], label="09_merge_reviews merges two independent reviews and lists the disagreement")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "merged.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_x")], E, expect_ok=False, expect=["E026: decision ''"],
        label="NEG 06 refuses the merged sheet until the disagreement is settled in writing")
    mg = pd.read_csv(os.path.join(FX, "merged.csv"), dtype=str).fillna("")
    mg.loc[mg.episode_id == "E026", ["decision", "resolved_note"]] = ["exclude",
                                                                      "2026-11-28 fixture: no incident record, settled exclude"]
    mg.to_csv(os.path.join(FX, "review.csv"), index=False)
    dis = pd.read_csv(os.path.join(FX, "merged_disagreements.csv"))
    check(list(dis.episode_id) == ["E026"], "merge lists exactly the one disagreement (E026)")
    agr = pd.read_csv(os.path.join(FX, "merged_agreement.csv"))  # v16 (Gemini audit): Cohen's kappa
    n_ep = len(mg)
    conf = pd.read_csv(os.path.join(FX, "merged_agreement_confusion.csv"))
    check(len(agr) == 5 and agr.episodes.iloc[0] == n_ep
          and abs(agr.observed_agreement.iloc[0] - (n_ep - 1) / n_ep) < 1e-9
          and agr.cohen_kappa.iloc[0] <= agr.observed_agreement.iloc[0]
          and conf[conf.item.str.startswith("decision category")]["count"].sum() == n_ep,
          f"merge reports substantive agreement before settling: decision agreement {agr.observed_agreement.iloc[0]:.2f}, "
          f"Cohen's kappa {agr.cohen_kappa.iloc[0]:.2f}, plus exact-target and confusion outputs")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg_x"), "--max-km", "200"], E, expect_ok=False, expect=["differ from pilot/design_config"],
        label="NEG 06 refuses a reviewed registry with a radius other than the config")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "reg")], E, label="06 builds the reviewed registry")
    reg = pd.read_csv(os.path.join(FX, "reg", "PRIVATE_registry.csv.gz"))
    man = json.load(open(os.path.join(FX, "reg", "registry_manifest.json")))
    neighbor_ids = json.loads(reg.iloc[0].neighbor_site_ids)
    neighbor_distances = json.loads(reg.iloc[0].neighbor_distances_km)
    check(len(neighbor_ids) == int(reg.iloc[0].n_neighbors) == len(neighbor_distances)
          and reg.iloc[0].site not in neighbor_ids,
          "private registry retains selected neighbor site IDs/distances for target-and-neighbor instrument audit")
    check(not reg.episode_id.isin(["E026", "E027", "E025"]).any(), "registry: excluded, merged-away and rejected IDs absent")
    m27 = reg[reg.date == "2021-08-16"]
    check(len(m27) and (m27.episode_id == "E003").all() and (m27.family_id == "F03").all(),
          "registry: E027 rows carry E003 and family F03 after the merge")
    check(man.get("merges") == {"E027": "E003"} and man["source"] == "human", "registry manifest records the merge")
    # v13 (ChatGPT v12 audit): a reviewed supplement must name the primary registry, and a site-day
    # already in the primary never enters the supplement
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "supp_x"), "--population", "supplement"], E, expect_ok=False, expect=["--exclude-registry"],
        label="NEG 06 refuses a reviewed supplement without --exclude-registry")
    os.makedirs(os.path.join(FX, "other_pop"), exist_ok=True)
    taken = reg[["site", "date"]].head(2)
    taken.to_csv(os.path.join(FX, "other_pop", "PRIVATE_registry.csv.gz"), index=False, compression="gzip")
    run(["06_build_registry.py", *reg_args, os.path.join(FX, "review.csv"), os.path.join(FX, "cache"),
         os.path.join(FX, "supp"), "--population", "supplement", "--exclude-registry", os.path.join(FX, "other_pop")],
        E, label="06 builds a supplement registry that excludes the other population's site-days")
    sup = pd.read_csv(os.path.join(FX, "supp", "PRIVATE_registry.csv.gz"))
    sman = json.load(open(os.path.join(FX, "supp", "registry_manifest.json")))
    clash = sup.merge(taken, on=["site", "date"]).shape[0]
    check(clash == 0 and sman["site_dates_removed_as_other_population"] == 2 and len(sup) == len(reg) - 2
          and (sup.population == "supplement").all() and sman["excluded_registry_sha256"],
          "supplement: the 2 site-days already in the other registry are dropped, logged and hash-bound")
    ex = pd.read_csv(os.path.join(FX, "reg", "registry_exclusions.csv")).set_index("step").rows
    check(ex.filter(like="two or more footprints").iloc[0] >= 1, "registry: overlapping footprints counted")
    iso = reg[reg.site == "41-900-0099"]
    check(len(iso) and (iso.n_neighbors < 3).all() and not iso.eligible_row.any(),
          "registry: the isolated monitor (2 neighbors) is in the footprint but not eligible")
    north_light = reg[(reg.lat >= 43.6) & (reg.hms_density == 1)]
    check(len(north_light) and not north_light.eligible_row.any(), "registry: Light-plume rows are not eligible")
    fam11 = reg[(reg.date == "2021-09-03") & (reg.site == "41-900-0011")]
    check(len(fam11) == 1 and fam11.episode_id.iloc[0] == "E028", "registry: overlap goes to the nearest episode high")

    print("\n[3] sampler")
    run(["07_sample_confirmatory.py", os.path.join(FX, "reg_auto"), os.path.join(FX, "samp_x"), "--cap", "3",
         "--seed", str(SEED)], E, expect_ok=False, expect=["AUTOMATED_PRE_ADJUDICATION"],
        label="NEG sampler refuses an automated registry without --sizing-only")
    run(["07_sample_confirmatory.py", os.path.join(FX, "reg_auto"), os.path.join(FX, "sizing"), "--cap", "3",
         "--seed", str(SEED), "--sizing-only"], E, label="sampler writes a SIZING sample")
    # v13 (ChatGPT v12 audit): a mixed-population registry is refused before any file is written
    os.makedirs(os.path.join(FX, "reg_mixed"), exist_ok=True)
    mixed = pd.read_csv(os.path.join(FX, "reg", "PRIVATE_registry.csv.gz"))
    mixed.loc[mixed.index[:3], "population"] = "supplement"
    mixed.to_csv(os.path.join(FX, "reg_mixed", "PRIVATE_registry.csv.gz"), index=False)
    run(["07_sample_confirmatory.py", os.path.join(FX, "reg_mixed"), os.path.join(FX, "samp_mixed"), "--cap", "2",
         "--seed", str(SEED)], E, expect_ok=False, expect=["mixes populations"],
        label="NEG sampler refuses a mixed-population registry")
    check(not os.path.exists(os.path.join(FX, "samp_mixed")), "the refused sampler wrote no output folder or file")
    if a.fast:
        # Keep all 25 families and both outcomes, but shrink the test-only frame to
        # 25 high + 25 low site-days. Five high and five low cells have N=2 so the
        # design-weight path is still exercised. The hidden-high census remains.
        rp = os.path.join(FX, "reg", "PRIVATE_registry.csv.gz")
        r = pd.read_csv(rp)
        high_double, low_double = [], []
        for fam, g in r.groupby("family_id", sort=True):
            if len(g[(g.high.astype(bool)) & (~g.ceiling.astype(bool))]) >= 2 and len(high_double) < 5:
                high_double.append(fam)
        for fam, g in r.groupby("family_id", sort=True):
            if fam not in high_double and len(g[(~g.high.astype(bool)) & (~g.ceiling.astype(bool))]) >= 2 and len(low_double) < 5:
                low_double.append(fam)
        picked = []
        for fam, g in r.groupby("family_id", sort=True):
            hi = g[g.high.astype(bool)]
            lo = g[(~g.high.astype(bool)) & g.hms_medium_heavy.astype(bool)]
            if hi.empty or lo.empty:
                raise SystemExit(f"--fast fixture cannot retain both outcomes for family {fam}")
            if fam in high_double:
                picked.extend(hi[~hi.ceiling.astype(bool)].sort_values(["site", "date"]).head(2).index.tolist())
            else:
                h = hi[hi.ceiling.astype(bool)]
                picked.append((h if not h.empty else hi).sort_values(["site", "date"]).index[0])
            l = lo[~lo.ceiling.astype(bool)]
            if l.empty:
                l = lo
            l = l.sort_values(["site", "date"])
            picked.append(l.index[0])
            if fam in low_double:
                picked.append(l.index[1])
        r = r.loc[picked].copy().sort_values(["family_id", "high", "ceiling", "site", "date"])
        if r.family_id.nunique() < 20 or r[r.high.astype(bool)].family_id.nunique() < 20:
            raise SystemExit("--fast fixture reduction fell below the 20-family guard")
        r.to_csv(rp, index=False, compression="gzip")
        mp = os.path.join(FX, "reg", "registry_manifest.json")
        rm = json.load(open(mp))
        rm["rows"] = len(r)
        rm["families"] = int(r.family_id.nunique())
        rm["private_registry_sha256"] = hashlib.sha256(open(rp, "rb").read()).hexdigest()
        rm["fast_e2e_subset"] = True
        json.dump(rm, open(mp, "w"), indent=2)
        print(f"  TEST ONLY: reduced registry to {len(r)} rows across {r.family_id.nunique()} families")
    sample_cap = "1" if a.fast else "2"
    run(["07_sample_confirmatory.py", os.path.join(FX, "reg"), os.path.join(FX, "sample"), "--cap", sample_cap,
         "--seed", str(SEED)], E, label="sampler writes the PRIVATE confirmatory sample")
    samp = pd.read_csv(os.path.join(FX, "sample", "PRIVATE_sample.csv"))
    check(samp[samp.high & samp.ceiling].design_weight.eq(1).all(), "sample: ceiling highs are a census (weight 1)")
    check((samp.design_weight > 1).any(), "sample: some strata are subsampled (weights above 1)")
    print(f"  {len(samp)} targets, {samp.family_id.nunique()} families, weights "
          f"{samp.design_weight.min():.2f}-{samp.design_weight.max():.2f}")

    print("\n[4] confirmatory inputs, prompts, comparator")
    ctx_args = [os.path.join(FX, "site_days_2021_2025.csv"), os.path.join(FX, "isd-history.csv"),
                os.path.join(FX, "cache")]
    tam = samp.copy()
    tam.loc[0, "idw"] += 1.0
    tam.to_csv(os.path.join(FX, "sample_tampered.csv"), index=False)
    run(["07_context.py", os.path.join(FX, "sample_tampered.csv"), *ctx_args, os.path.join(FX, "ctx_x")], P,
        expect_ok=False, expect=["neighbors differ from the registry"],
        label="NEG 07_context refuses a sample whose IDW no longer matches the registry")
    run(["07_context.py", os.path.join(FX, "sizing", "SIZING_sample.csv"), *ctx_args, os.path.join(FX, "ctx_x")], P,
        expect_ok=False, expect=["not adjudicated"], label="NEG 07_context refuses a SIZING sample")
    run(["07_context.py", os.path.join(FX, "sample", "PRIVATE_sample.csv"), *ctx_args, P], P,
        label="07_context builds confirmatory inputs, key and manifest")
    inp, key = pd.read_csv(os.path.join(P, "pilot_inputs.csv")), pd.read_csv(os.path.join(P, "scoring_key.csv"))
    em = json.load(open(os.path.join(P, "evaluation_manifest.json")))
    leak = {"truth_pm25", "family_id", "episode_id", "design_weight", "high", "ceiling", "adjudicated_wildfire",
            "stratum", "baseline_idw", "idw", "max_neighbor"} & set(inp.columns)
    check(not leak, f"inputs carry no truth, family, stratum or weight fields {sorted(leak) or ''}")
    check({"family_id", "design_weight", "adjudicated_wildfire", "episode_id"} <= set(key.columns),
          "scoring key carries family, episode, eligibility and design weight")
    check(em["kind"] == "confirmatory" and em["design_config_sha256"] == sha(os.path.join(P, "design_config.json")),
          "evaluation manifest: kind confirmatory, design-config hash recorded")
    run(["08_prompts.py", "pilot_inputs.csv", "prompts.jsonl"], P, label="08 writes prompts (masking asserts pass)")
    run(["12_contextual_comparator.py", os.path.join(FX, "site_days_2018_2020.csv"), os.path.join(FX, "isd-history.csv"),
         os.path.join(FX, "cache"), "pilot_inputs.csv", ".", "--years", "2018", "2019", "2020",
         "--final-train-years", "2018", "2019", "2020"], P, label="12 fits the comparator and stamps the config")
    run(["17_detection_benchmark.py", "comparator_training.csv", "pilot_inputs.csv", "."], P,
        label="17 fits the proposed detection benchmark and writes frozen flags")
    run(["validate_v5.py", ".", "--n-targets", str(len(samp)), "--years", "2021", "2022", "2023", "2024", "2025"], P,
        expect=["PREFLIGHT PASS"], label="validator preflight on the confirmatory inputs")

    print("\n[5] confirmatory freeze and approval")
    frz = ["13_freeze_plan.py", "unused_daily.csv", "--comparator", "comparator_predictions.csv", "--reuse-collocated",
           "--mode", "confirmatory", "--provider", "anthropic", "--model", MODEL, "--temperature", "omit",
           "--effort", "low", "--thinking", "disabled", "--max-tokens", "400", "--order-seed", "99",
           "--api-version", "2026-10-21", "--max-attempts", "3",
           "--approval", APPROVAL, "--detector", "detector_predictions.csv"]
    good_samp = ["--sample-manifest", os.path.join(FX, "sample", "PRIVATE_manifest.json")]
    missing_api = list(frz)
    del missing_api[missing_api.index("--api-version"):missing_api.index("--api-version") + 2]
    run(missing_api + good_samp, P, expect_ok=False, expect=["missing ['api_version']"],
        label="NEG 13 refuses confirmatory freeze without an explicit API version")
    missing_attempts = list(frz)
    del missing_attempts[missing_attempts.index("--max-attempts"):missing_attempts.index("--max-attempts") + 2]
    run(missing_attempts + good_samp, P, expect_ok=False, expect=["missing ['max_attempts']"],
        label="NEG 13 refuses confirmatory freeze without an explicit total-attempt limit")
    bad_temperature = list(frz)
    bad_temperature[bad_temperature.index("--temperature") + 1] = "1.0"
    run(bad_temperature + good_samp, P, expect_ok=False, expect=["remove temperature"],
        label="NEG 13 refuses a sampling parameter removed by the frozen Anthropic API version")
    run(frz + ["--sample-manifest", os.path.join(FX, "sizing", "SIZING_manifest.json")], P, expect_ok=False,
        expect=["pre-adjudication sizing run"], label="NEG 13 refuses a SIZING sample")
    run(frz + good_samp, P, expect_ok=False, expect=["not 'approved'", "needs 'YYYY-MM-DD INITIALS'"],
        label="NEG 13 refuses the unsigned approval record")
    alias = list(frz)
    alias[alias.index(MODEL)] = "claude-fixture-4-5"
    run(alias + good_samp, P, expect_ok=False, expect=["is an alias, not a pinned model ID"],
        label="NEG 13 refuses a pre-4.6 dateless model name (an alias that can move)")
    smf = json.load(open(os.path.join(FX, "sample", "PRIVATE_manifest.json")))
    vals = {"Design configuration": sha(os.path.join(P, "design_config.json")),
            "Prompts": "0" * 64,  # stale on purpose
            "Comparator predictions": sha(os.path.join(P, "comparator_predictions.csv")),
            "Generation": f"anthropic {MODEL}, API version 2026-10-21, max attempts 3, retry policy anthropic_http_retry_v1, "
                          f"temperature omitted, effort low, thinking disabled, max tokens 400, 3 repeats, order seed 99",
            "Primary interpretation": "finite frame, conservative frame bound; Q1 as a generalization diagnostic",
            "Primary contrast and metric": "arm_b minus IDW, smoke-supported USG+ miss rate; known-frame estimator",
            "Localized-extremes supplement": "defer",
            "Episode list": f"PRIVATE_registry.csv.gz {smf['registry_sha256']}",
            "Sampling design": f"four strata per family, cap 2, ceiling highs census, seed {SEED}",
            "Secondary detection benchmark": f"adopt; {sha(os.path.join(P, 'detector_predictions.csv'))}",
            "Neighbor radius decision": "150 km (no common-target sensitivity needed)"}
    fill_approval(APPROVAL, vals)
    run(frz + good_samp, P, expect_ok=False, expect=["approval row 'Prompts' must contain"],
        label="NEG 13 refuses an approval row whose hash differs from the file being frozen")
    vals["Prompts"] = sha(os.path.join(P, "prompts.jsonl"))
    fill_approval(APPROVAL, vals)
    good_text = open(APPROVAL).read()
    open(APPROVAL, "w").write(good_text.replace("API version 2026-10-21", "API version unspecified", 1))
    run(frz + good_samp, P, expect_ok=False, expect=["approval row 'Generation' must contain API version 2026-10-21"],
        label="NEG 13 refuses approval that omits the exact API version")
    open(APPROVAL, "w").write(good_text.replace("max attempts 3", "max attempts unspecified", 1))
    run(frz + good_samp, P, expect_ok=False, expect=["approval row 'Generation' must contain max attempts 3"],
        label="NEG 13 refuses approval that omits the total-attempt limit")
    open(APPROVAL, "w").write(good_text)
    open(APPROVAL, "w").write(good_text.replace("2026-11-28 PS |", "2026-02-31 PS |", 1))
    run(frz + good_samp, P, expect_ok=False, expect=["2026-02-31 is not a real calendar date"],
        label="NEG 13 refuses an approval row dated 2026-02-31")
    open(APPROVAL, "w").write(good_text.replace("known-frame estimator", "paired estimator"))
    run(frz + good_samp, P, expect_ok=False, expect=["approval row 'Primary contrast and metric' must contain known-frame"],
        label="NEG 13 refuses a known-frame freeze when the approval row names another estimator (v14)")
    open(APPROVAL, "w").write("\n".join(l for l in good_text.splitlines() if not l.startswith("| Budget")) + "\n")
    run(frz + good_samp, P, expect_ok=False, expect=["0 rows starting 'Budget' (needs exactly 1)"],
        label="NEG 13 refuses an approval table missing a required row")
    open(APPROVAL, "w").write(good_text)
    eng = os.path.join(FX, "engineering_manifest.json")
    shutil.copy2(os.path.join(ROOT, "pilot", "evaluation_manifest.json"), eng)
    before = sha(os.path.join(P, "analysis_plan.json")) if os.path.exists(os.path.join(P, "analysis_plan.json")) else None
    run(frz + good_samp + ["--eval-manifest", eng], P, expect_ok=False,
        expect=["not built from a confirmatory sample"], label="NEG 13 refuses engineering-pilot inputs in confirmatory mode")
    after = sha(os.path.join(P, "analysis_plan.json")) if os.path.exists(os.path.join(P, "analysis_plan.json")) else None
    check(before == after, "a refused freeze leaves analysis_plan.json untouched")
    run(frz + good_samp, P, label="13 confirmatory freeze succeeds with signed, matching rows")
    plan = json.load(open(os.path.join(P, "analysis_plan.json")))
    check(plan["mode"] == "confirmatory" and plan["inference"]["analysis_unit"] == "family_id"
          and plan["primary_population"]["eligibility_column"] == "adjudicated_wildfire"
          and plan["primary_population"]["years"] == [2021, 2022, 2023, 2024, 2025],
          "plan activates family_id, adjudicated_wildfire and 2021-2025")
    check(plan["generation"]["model"] == MODEL and plan["approval"]["record_sha256"] == sha(APPROVAL),
          "plan freezes the snapshot and the approval record hash")
    check(plan["generation"]["api_version"] == "2026-10-21" and plan["generation"]["max_attempts"] == 3
          and plan["generation"]["retry_policy_version"] == "anthropic_http_retry_v1"
          and len(plan["generation"]["retry_policy_sha256"]) == 64,
          "plan freezes the API version, total attempts, retry policy version and policy hash")
    check(plan["comparator"]["feature_schema_version"] == "wind_direction_parity_v1"
          and {"wind_dir_sin", "wind_dir_cos", "wind_dir_missing"} <= set(plan["comparator"]["feature_schema"]),
          "freeze binds the wind-direction-parity comparator feature schema")
    check(all(plan["comparator"].get(k) for k in
              ["model_sha256", "training_sha256", "predictions_sha256",
               "all_variant_predictions_sha256", "comparator_lib_sha256",
               "comparator_builder_sha256", "context_builder_sha256"]),
          "freeze binds comparator model, training, predictions and feature-building code hashes")

    print("\n[6] generation")
    gen_cmd = ["prompts.jsonl", "pilot_inputs.csv", "gen_e2e.csv", "--provider", "anthropic", "--model", MODEL,
               "--repeats", "3", "--temperature", "omit", "--effort", "low", "--thinking", "disabled",
               "--max_tokens", "400", "--order-seed", "99", "--api-version", "2026-10-21", "--max-attempts", "3"]
    wrong_api = list(gen_cmd)
    wrong_api[wrong_api.index("--api-version") + 1] = "2023-06-01"
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *wrong_api], P, expect_ok=False,
        expect=["differs from the frozen plan"], label="NEG 09 refuses a run using a different Anthropic API version")
    wrong_attempts = list(gen_cmd)
    wrong_attempts[wrong_attempts.index("--max-attempts") + 1] = "2"
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *wrong_attempts], P, expect_ok=False,
        expect=["differs from the frozen plan"], label="NEG 09 refuses a run with a different total-attempt limit")
    mock = list(gen_cmd)
    mock[mock.index("anthropic")] = "mock"
    run(["09_generate.py", *mock[:2], "gen_mock_x.csv", *mock[3:]], P, expect_ok=False,
        expect=["mock provider in a confirmatory run"], label="NEG 09 refuses the mock provider in confirmatory mode")
    run(["tests/e2e/fake_provider.py", "wrong_model", "09_generate.py", "prompts.jsonl", "pilot_inputs.csv",
         "gen_wrong_x.csv", *gen_cmd[3:]], P, expect_ok=False, expect=["not the requested pinned model"],
        label="NEG 09 stops when the provider returns a different model")
    good_approval = open(APPROVAL).read()
    open(APPROVAL, "a").write("\nedited after the freeze\n")
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *gen_cmd], P, expect_ok=False,
        expect=["edited since the plan froze it"], label="NEG 09 refuses an approval record edited after the freeze")
    open(APPROVAL, "w").write(good_approval)
    cfgp = os.path.join(P, "design_config.json")
    good_cfg = open(cfgp).read()
    open(cfgp, "w").write(good_cfg.replace('"neighbor_max_km": 150', '"neighbor_max_km": 200'))
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *gen_cmd], P, expect_ok=False,
        expect=["design_config.json changed"], label="NEG 09 refuses a design config changed after the inputs")
    open(cfgp, "w").write(good_cfg)
    for f in ("gen_wrong_x.csv", "gen_wrong_x.csv.manifest.json", "gen_e2e.csv", "gen_e2e.csv.manifest.json"):
        if os.path.exists(os.path.join(P, f)):
            os.remove(os.path.join(P, f))
    # force every identified answer for one census ceiling high to fail, so "unavailable" is exercised
    # and for one below-line day, so the false-alarm bounds must open up
    first = samp[samp.high & samp.ceiling & (samp.hms_density >= 2)].sort_values(["date", "site"]).iloc[0]
    low1 = samp[~samp.high & (samp.hms_density >= 2)].sort_values(["date", "site"]).iloc[0]
    pat = lambda r: re.escape(f'"{r.site_name}" in Oregon') + r"[^\n]*" + re.escape(f"on {r.date}.")  # noqa: E731
    fake_log = os.path.join(FX, "fake_provider_mismatch.log")
    fail_env = {"FAKE_FAIL_PATTERN": f"{pat(first)}|{pat(low1)}", "FAKE_LOG": fake_log,
                "FAKE_EXPECT": json.dumps({"no_temperature": True, "api_version": "2026-10-21", "max_attempts": 3,
                                           "output_config": {"effort": "low"},
                                           "thinking": {"type": "disabled"}, "max_tokens": 400}),
                "FAKE_HTTP_STATUS_SEQUENCE": "429,503"}
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *gen_cmd], P, label="09 runs the full grid",
        env=fail_env)
    g = pd.read_csv(os.path.join(P, "gen_e2e.csv"))
    check(len(g) == len(samp) * 5 * 3, f"generation grid complete ({len(g)} rows)")
    check(g.attempts.max() == 3 and int((g.attempts == 3).sum()) == 1
          and int((g.attempts == 1).sum()) == len(g) - 1,
          "v18.2 retries the two transient fixture errors and records actual attempts per row")
    check(not os.path.exists(fake_log), "every request omitted temperature and carried effort low, thinking disabled "
          "and max_tokens 400" + ("" if not os.path.exists(fake_log) else f": {open(fake_log).read()[:200]}"))
    check(not (pd.to_numeric(g.ai_pm25_ug_m3, errors="coerce") == 999).any(),
          "the number inside every thinking block was ignored (text blocks only)")
    junk = g.raw_response.str.contains('"41"|true|about 40', regex=True)
    check(junk.any() and (~g.parse_ok[junk]).all(), f"strict parser rejects {int(junk.sum())} string/true/prose answers")
    vcmd = ["validate_v5.py", ".", "--run", "gen_e2e.csv", "--n-targets", str(len(samp)), "--years", "2021", "2022",
            "2023", "2024", "2025"]
    # v18.3: the forced-unavailable targets push three identity arms above 1% parse failure. Under the
    # confirmatory plan the validator reports that and the frozen missing-value rules apply; under an
    # engineering plan the same run must fail the Dec 11 go/no-go gate.
    run(vcmd, P, expect=["POSTFLIGHT PASS", "CONFIRMATORY REPORT (not a refusal"],
        label="validator postflight on the run (confirmatory: go/no-go reported, not refused)")
    plan_p = os.path.join(P, "analysis_plan.json")
    plan_bytes = open(plan_p, "rb").read()
    eng = json.loads(plan_bytes)
    eng["mode"] = "engineering_pilot"
    open(plan_p, "w").write(json.dumps(eng, indent=2))
    run(vcmd, P, expect_ok=False, expect=["pilot go/no-go failed: parse failure >=1%"],
        label="NEG v18.3 the same run fails the go/no-go gate under an engineering plan")
    open(plan_p, "wb").write(plan_bytes)

    print("\n[7] scoring")
    sc = ["10_score.py", "scoring_key.csv", "gen_e2e.csv", "prompts.jsonl", "scores_e2e.csv", "--approval", APPROVAL]
    # The frozen plan binds the comparator model as well as its predictions.
    cmp_model_path = os.path.join(P, "comparator_model.json")
    cmp_model_original = open(cmp_model_path, "rb").read()
    open(cmp_model_path, "wb").write(cmp_model_original + b" ")
    run(sc + ["--detector", "detector_predictions.csv", "--comparator", "comparator_predictions.csv"],
        P, expect_ok=False, expect=["comparator model_sha256 missing or changed"],
        label="NEG 10 refuses a comparator model changed after freeze")
    open(cmp_model_path, "wb").write(cmp_model_original)
    run(sc + ["--detector", "detector_predictions.csv"], P, expect_ok=False, expect=["requires --comparator"],
        label="NEG 10 refuses confirmatory scoring without the comparator")
    run(sc + ["--comparator", "comparator_predictions.csv"], P, expect_ok=False, expect=["pass --detector"],
        label="NEG 10 refuses to drop a frozen detector benchmark")
    sc += ["--detector", "detector_predictions.csv"]
    run(sc + ["--comparator", "comparator_predictions.csv", "--allow-mock"], P, expect_ok=False,
        expect=["--allow-mock is refused"], label="NEG 10 refuses --allow-mock in confirmatory mode")
    out = run(sc + ["--comparator", "comparator_predictions.csv"], P, expect=["PRIMARY VERDICT: FRAME RESULT (primary"],
              label="10 scores the confirmatory run and leads with the frame result")
    s = pd.read_csv(os.path.join(P, "scores_e2e.csv"))
    est = s[(s.population == "primary") & (s.comparison == "PRIMARY arm_b - idw") & (s.metric == "miss_usg_smoke")]
    per, x, gen = recompute(P)
    mine = float(per.mean())
    check(len(est) == 1 and abs(est.estimate.iloc[0] - mine) < 6e-5,
          f"primary estimate: scorer {est.estimate.iloc[0]:.4f} = independent recomputation {mine:.4f} "
          f"({len(per)} families, {len(x)} smoke-supported USG+ site-days)")
    units = pd.read_csv(os.path.join(P, "scores_e2e_units.csv"))
    check(set(units.family_id.astype(str)) >= set(per.index.astype(str)), "units table lists every primary family")
    # hand check: the family with the most primary rows, written out
    # the family whose primary rows carry the largest design weight (most rows on ties), so weights matter
    fam = x.groupby("family_id").agg(w=("design_weight", "max"), n=("design_weight", "size")).sort_values(
        ["w", "n"], ascending=False).index[0]
    xf = x[x.family_id == fam]
    num_b = sum(w * (0 if (b == b and b >= 35.5) else 1) for w, b in zip(xf.design_weight, xf.arm_b))
    num_i = sum(w * (0 if i >= 35.5 else 1) for w, i in zip(xf.design_weight, xf.baseline_idw))
    W = float(xf.design_weight.sum())
    print(f"  hand check {fam}: {len(xf)} rows, weights {xf.design_weight.round(3).tolist()}; arm_b weighted misses "
          f"{num_b:.3f}/{W:.3f} = {num_b / W:.4f}; IDW {num_i:.3f}/{W:.3f} = {num_i / W:.4f}; "
          f"difference {(num_b - num_i) / W:.4f}")
    check(abs((num_b - num_i) / W - per[fam]) < 1e-12, f"hand check of {fam} matches the vectorised rate")
    # finite-frame design interval, recomputed as a stratified mean with known cell sizes
    inf = pd.read_csv(os.path.join(P, "scores_e2e_inference.csv")).iloc[0]
    yv = (~(x.arm_b >= 35.5)).astype(float) - (~(x.baseline_idw >= 35.5)).astype(float)
    var = 0.0
    for fam_, g in x.assign(y=yv).groupby("family_id"):
        Nf = g.groupby("stratum").N_cell.first().sum()
        for _, h in g.groupby("stratum"):
            N_, n_ = float(h.N_cell.iloc[0]), float(h.n_cell.iloc[0])
            if n_ < N_ and len(h) >= 2:
                var += (N_ / Nf) ** 2 * (1 - n_ / N_) * h.y.var(ddof=1) / n_
    half = 1.959963984540054 * math.sqrt(var) / len(per)
    check(half >= 0 and abs(inf.finite_frame_ci95_low - (mine - half)) < 1e-9
          and abs(inf.finite_frame_ci95_high - (mine + half)) < 1e-9,
          f"finite-frame design interval matches a hand stratified-variance formula (+/-{half:.4f}; zero width is "
          f"valid for a census/zero within-cell variance; t interval "
          f"+/-{(inf.t_ci95_high - inf.t_ci95_low) / 2:.4f}; Hoeffding +/-{(inf.hoeffding_ci95_high - inf.hoeffding_ci95_low) / 2:.4f})")
    # v13 conservative frame bound: sqrt(2 log 40 sum a^2 / n) over sampled cells, a = (N_h / N_family) / U
    s2 = 0.0
    for fam_, g_ in x.groupby("family_id"):
        cells_ = g_.groupby("stratum").agg(N=("N_cell", "first"), n=("n_cell", "first"))
        a_ = cells_.N / cells_.N.sum() / len(per)
        sm = cells_.n < cells_.N
        s2 += float(((a_[sm] ** 2) / cells_.n[sm]).sum())
    hw = math.sqrt(2 * math.log(40) * s2)
    # v15 (ChatGPT v14 audit): paired_frame_half_width names the PAIRED bound; frame_* fields describe the
    # estimator used (v14 exported the used bound beside the paired half-width)
    check(abs(inf.paired_frame_half_width - hw) < 1e-12 and bool(inf.paired_frame_exact_cells),
          f"paired conservative frame bound matches a hand formula (±{hw:.4f}; exact cells)")
    check(abs(inf.frame_bound_half_width - inf.known_frame_half_width) < 1e-12
          and abs(inf.frame_estimate - inf.known_frame_estimate) < 1e-12
          and abs((inf.frame_bound_high - inf.frame_bound_low) / 2 - inf.frame_bound_half_width) < 1e-9
          and not isinstance(inf.protocol_deviation, str),
          "v15 exports are consistent: frame_estimate, frame_bound and frame_bound_half_width all describe the "
          "estimator used (known-frame), and no protocol deviation is recorded")
    # v15 NEG: a broken frame count must stop the scorer, not swap in the paired estimator
    PK = P + "_kfbroken"
    shutil.rmtree(PK, ignore_errors=True)
    shutil.copytree(P, PK)
    kb = pd.read_csv(os.path.join(PK, "scoring_key.csv"))
    kb.loc[kb.stratum == "high_ceiling", "cell_idw_miss_rate"] = 0.0  # IDW misses every ceiling high, so 0 is impossible
    kb.to_csv(os.path.join(PK, "scoring_key.csv"), index=False)
    em2 = json.load(open(os.path.join(PK, "evaluation_manifest.json")))
    em2["scoring_key_sha256"] = hashlib.sha256(open(os.path.join(PK, "scoring_key.csv"), "rb").read()).hexdigest()
    json.dump(em2, open(os.path.join(PK, "evaluation_manifest.json"), "w"), indent=1)
    sc2 = ["10_score.py", "scoring_key.csv", "gen_e2e.csv", "prompts.jsonl", "scores_dev.csv", "--approval", APPROVAL,
           "--detector", "detector_predictions.csv", "--comparator", "comparator_predictions.csv"]
    run(sc2, PK, expect_ok=False, expect=["REFUSED: the approved primary estimator (known_frame_idw) failed"],
        label="NEG 10 stops when the approved known-frame estimator fails (no silent fallback)")
    # v15: the same run exercises --truth-classes (two primary site-days marked T640-only)
    inpk = pd.read_csv(os.path.join(PK, "pilot_inputs.csv"))
    t640_ids = list(x.index[:2])
    pd.DataFrame({"site": inpk.site, "date": inpk.date,
                  "classes": np.where(inpk.target_id.isin(t640_ids), "t640", "filter")}).to_csv(
        os.path.join(PK, "classes.csv"), index=False)
    pd.DataFrame({"site": inpk.site, "date": inpk.date, "classes": "filter", "truth_pm25": 1.0}).to_csv(
        os.path.join(PK, "classes_bad.csv"), index=False)
    run(sc2 + ["--accept-estimator-deviation", "--truth-classes", "classes_bad.csv"], PK, expect_ok=False,
        expect=["must carry instrument classes only"], label="NEG 10 refuses a truth-classes file that carries values")
    out2 = run(sc2 + ["--accept-estimator-deviation", "--truth-classes", "classes.csv"], PK, expect=["PROTOCOL DEVIATION"],
               label="10 with --accept-estimator-deviation reports the paired estimator, labeled PROTOCOL DEVIATION")
    i2 = pd.read_csv(os.path.join(PK, "scores_dev_inference.csv")).iloc[0]
    tcr = pd.read_csv(os.path.join(PK, "scores_dev_inference.csv"))
    tcr = tcr[tcr.population.astype(str).str.contains("truth-instrument sensitivity")]
    check(len(tcr) == 1 and "2 T640-only site-days dropped" in str(tcr.guard_reasons.iloc[0])
          and np.isfinite(tcr.estimate.iloc[0]),
          f"truth-instrument sensitivity row written ({tcr.guard_reasons.iloc[0] if len(tcr) else 'missing'})")
    check(i2.frame_estimator_used == "paired" and "PROTOCOL DEVIATION" in str(i2.protocol_deviation)
          and abs(i2.frame_bound_half_width - hw) < 1e-12 and "PROTOCOL DEVIATION" in out2,
          "deviation run exports frame_estimator_used = paired, the paired half-width and the deviation text")
    shutil.rmtree(PK, ignore_errors=True)
    # v14 known-frame estimator, recomputed from the FULL registry: every frame high site-day's IDW call
    regf = pd.read_csv(os.path.join(FX, "reg", "PRIVATE_registry.csv.gz"))
    fr = regf[regf.eligible_row.astype(bool) & (regf.region == "West") & regf.high.astype(bool)]
    idw_frame = (fr.idw.round(3) < 35.5).astype(float).groupby(fr.family_id).mean()
    mb = (~(x.arm_b >= 35.5)).astype(float)
    ai_rate = (mb * x.design_weight).groupby(x.family_id).sum() / x.design_weight.groupby(x.family_id).sum()
    kf_mine = float((ai_rate - idw_frame.reindex(ai_rate.index)).mean())
    check(inf.frame_estimator_used == "known_frame_idw" and abs(inf.known_frame_estimate - kf_mine) < 1e-9
          and abs(inf.known_frame_half_width - hw / 2) < 1e-12 and "known-frame estimator" in out,
          f"known-frame estimate {inf.known_frame_estimate:+.4f} = recomputation from the full registry {kf_mine:+.4f}; "
          f"its bound ±{inf.known_frame_half_width:.4f} is exactly half the paired bound ±{hw:.4f}; the verdict uses it")
    check(abs(inf.frame_bound_low - max(-1, kf_mine - hw / 2)) < 1e-9,
          "the printed frame bound is the known-frame bound around the known-frame estimate")
    reps_ = pd.Series(json.loads(inf.single_repeat_estimates)) if isinstance(inf.single_repeat_estimates, str) \
        else pd.Series(dtype=float)
    check(len(reps_) == 3 and np.isfinite(reps_).all(), f"single-repeat estimates reported (generation variability: "
          f"{', '.join(f'{v:+.3f}' for v in reps_)})")
    # v16.1: a direction is descriptive only and requires three repeat estimates to agree.
    stated = "repeat-consistent descriptive direction" in out
    fewer = "fewer misses for arm_b" in out
    agree_ = (reps_ < 0).all() if fewer else ((reps_ > 0).all() if stated else True)
    check((not stated or agree_) and ("direction NOT stated" in out) == (not stated and bool(
        (inf.frame_bound_high < 0 or inf.frame_bound_low > 0))),
          f"direction rule: {'repeat-consistent descriptive' if stated else 'not stated'}; single repeats agree = {bool(agree_)}")
    check("FALSE-ALARM PRICE" in out and "family-weighted missing-answer ranges" in out
          and "design-weighted answered-case scorecard rates" in out and np.isfinite(inf.false_alarm_smoke_arm_b)
          and np.isfinite(inf.false_alarm_smoke_idw),
          f"false-alarm price printed with the miss result (arm_b {inf.false_alarm_smoke_arm_b:.3f}, "
          f"IDW {inf.false_alarm_smoke_idw:.3f})")
    cont = pd.read_csv(os.path.join(P, "scores_e2e_contingency.csv")).set_index("method")
    h_, f_ = cont.loc["arm_b", "POD"], cont.loc["arm_b", "POFD"]
    sedi_ = ((np.log(f_) - np.log(h_) - np.log(1 - f_) + np.log(1 - h_)) / (np.log(f_) + np.log(h_) + np.log(1 - f_)
             + np.log(1 - h_))) if 0 < h_ < 1 and 0 < f_ < 1 else np.nan
    check("SEDI" in cont.columns and ((np.isnan(sedi_) and np.isnan(cont.loc["arm_b", "SEDI"]))
                                      or abs(cont.loc["arm_b", "SEDI"] - sedi_) < 1e-12)
          and cont.loc["arm_b", "POFD_if_missing_low_answers_quiet"] <= cont.loc["arm_b", "POFD"] + 1e-12
          and cont.loc["arm_b", "POFD"] <= cont.loc["arm_b", "POFD_if_missing_low_answers_alarm"] + 1e-12,
          f"SEDI matches Ferro-Stephenson; low-day missingness endpoints bracket answered-case POFD ({cont.loc['arm_b', 'SEDI']:.3f})")
    # v17: F1, the always-high reference row, and the descriptive strata file
    hb, mb, fb = (cont.loc["arm_b", k] for k in ("weighted_hits", "weighted_misses", "weighted_false_alarms"))
    ref = cont.loc["always_usg_reference"]
    check(abs(cont.loc["arm_b", "F1"] - 2 * hb / (2 * hb + mb + fb)) < 1e-12 and ref.POD == 1
          and ref.weighted_misses == 0 and ref.POFD == 1 and np.isnan(ref.SEDI) and "REFERENCE" in ref.note,
          f"v17: F1 = 2H/(2H+M+FA) and the always-high reference row has POD 1, POFD 1, SEDI undefined")
    st = pd.read_csv(os.path.join(P, "scores_e2e_strata.csv"))
    check(set(st.stratum_variable) == {"hms_plume", "nearest_neighbor_km"} and set(st.method) >= {"arm_b", "idw"}
          and st.miss_rate.dropna().between(0, 1).all() and st.false_alarm_rate.dropna().between(0, 1).all()
          and st.groupby(["stratum_variable", "method"]).smoke_usg_site_days.sum().max() <= int(x[x.truth_pm25 >= 35.5].shape[0]),
          f"v17: strata file has plume and distance bands for every method ({len(st)} rows)")
    # v18.3: extreme-value calibration by the reference's 2024 EPA AQI category, checked independently
    cal = pd.read_csv(os.path.join(P, "scores_e2e_calibration.csv"))
    shares = cal[["lower_category_share", "same_category_share", "higher_category_share"]]
    edges = [-np.inf, 9.1, 35.5, 55.5, 125.5, 225.5, np.inf]
    labs = ["Good <=9.0", "Moderate 9.1-35.4", "USG 35.5-55.4", "Unhealthy 55.5-125.4",
            "Very unhealthy 125.5-225.4", "Hazardous >=225.5"]
    keyc = pd.read_csv(os.path.join(P, "scoring_key.csv"))
    want = pd.cut(keyc.truth_pm25, edges, labels=labs, right=False).value_counts()
    got = cal[cal.method == "idw"].set_index("truth_aqi_category").n_site_days
    usg_idw = cal[(cal.method == "idw") & (cal.truth_aqi_category == "USG 35.5-55.4")]
    check(set(cal.method) >= {"arm_b", "idw"} and (shares.sum(axis=1).dropna().sub(1).abs() < 1e-9).all()
          and all(int(want[k]) == int(v) for k, v in got.items()) and int(got.sum()) == len(keyc)
          and (usg_idw.answered_share == 1).all(),
          f"v18.3: calibration table uses EPA 2024 AQI bins; counts match the key and category shares sum to 1 "
          f"({len(cal)} rows)")
    # v18/v18.1: synthetic fixture outputs can never become the competition dataset; as a stamped fixture
    # export they must still reproduce the scorer's per-target estimates exactly
    g_e2e = pd.read_csv(os.path.join(P, "gen_e2e.csv"))
    check(set(g_e2e.transport.astype(str)) == {"synthetic_fixture"} and g_e2e.request_id.astype(str).str.startswith("fixture_").all(),
          "v18.1: fake-provider rows carry transport=synthetic_fixture and fixture_ request IDs")
    run(["22_ai_dataset_summary.py", "gen_e2e.csv", "prompts.jsonl", "ai_dataset_neg.csv", "--pilot-dir", "."], P,
        expect_ok=False, expect=["REFUSED", "non-live transport"],
        label="NEG v18.1 competition export refuses synthetic-transport rows")
    run(["22_ai_dataset_summary.py", "gen_e2e.csv", "prompts.jsonl", "ai_dataset_neg.csv", "--pilot-dir", ".",
         "--engineering"], P, expect_ok=False, expect=["REFUSED"],
        label="NEG v18.1 engineering export refuses synthetic-transport rows")
    run(["22_ai_dataset_summary.py", "gen_e2e.csv", "prompts.jsonl", "ai_dataset_e2e.csv", "--pilot-dir", ".", "--fixture"],
        P, label="v18.1 fixture export (stamped, postflight passes)")
    ex = pd.read_csv(os.path.join(P, "ai_dataset_e2e.csv")).set_index("target_id")
    es = pd.read_csv(os.path.join(P, "scores_e2e_estimates.csv")).set_index("target_id")
    c5 = ["arm_a", "arm_n", "arm_n_masked", "arm_b", "arm_b_masked"]
    check(ex.index.is_unique and set(ex.index) == set(es.index)
          and set(ex.dataset_status) == {"SYNTHETIC_FIXTURE_NOT_FOR_SUBMISSION"}
          and np.allclose(ex[[f"{c}_estimate_ug_m3" for c in c5]].to_numpy(float), es.loc[ex.index, c5].to_numpy(float),
                          equal_nan=True),
          f"v18: exported dataset equals the scorer's estimates in all {len(ex) * 5} target x condition cells (stamped fixture)")
    inp_e2e = pd.read_csv(os.path.join(P, "pilot_inputs.csv"), dtype={"target_id": str, "site": str}).set_index("target_id")
    check((ex.site.astype(str) == inp_e2e.loc[ex.index.astype(str), "site"].astype(str).values).all(),
          "v18.1: exported site metadata comes from pilot_inputs.csv")
    cb = cont.loc["arm_b"]
    lm = cb.weighted_missing_smoke_low_days
    check(abs(cb.F1_if_missing_low_answers_quiet - cb.F1) < 1e-12
          and abs(cb.F1_if_missing_low_answers_alarm - 2 * hb / (2 * hb + mb + fb + lm)) < 1e-12
          and cb.success_ratio_if_missing_low_answers_alarm <= cb.success_ratio_if_missing_low_answers_quiet + 1e-12
          and 0 <= cb.high_answer_coverage <= 1,
          "v18: F1, success ratio, CSI and bias carry missing-low quiet/alarm scenarios")
    check(abs(cb.FAR_if_missing_low_answers_alarm - (fb + lm) / (hb + fb + lm)) < 1e-12
          and abs(cb.peirce_skill_if_missing_low_answers_alarm - (cb.POD - cb.POFD_if_missing_low_answers_alarm)) < 1e-12
          and abs(cb.FAR_if_missing_low_answers_quiet - cb.FAR) < 1e-12,
          "v18.1: FAR and Peirce skill carry missing-low quiet/alarm scenarios")
    check({"weighted_smoke_usg", "weighted_smoke_low", "high_answer_coverage", "low_answer_coverage"} <= set(st.columns),
          "v18: strata carry design-weighted denominators and answer coverage")
    required_strata = {"weighted_smoke_low_false_alarms", "weighted_missing_smoke_low",
                       "false_alarm_rate_answered_low",
                       "false_alarm_rate_if_missing_low_answers_quiet",
                       "false_alarm_rate_if_missing_low_answers_alarm"}
    strata_bounds_ok = required_strata <= set(st.columns)
    if strata_bounds_ok:
        for row in st.itertuples():
            total = float(row.weighted_smoke_low)
            missing = float(row.weighted_missing_smoke_low)
            false_alarms = float(row.weighted_smoke_low_false_alarms)
            if total <= 0:
                continue
            answered = total - missing
            expected_answered = false_alarms / answered if answered > 0 else np.nan
            expected_quiet = false_alarms / total
            expected_alarm = (false_alarms + missing) / total
            strata_bounds_ok = strata_bounds_ok and (
                np.isclose(row.false_alarm_rate_answered_low, expected_answered, equal_nan=True)
                and np.isclose(row.false_alarm_rate_if_missing_low_answers_quiet, expected_quiet, equal_nan=True)
                and np.isclose(row.false_alarm_rate_if_missing_low_answers_alarm, expected_alarm, equal_nan=True)
                and row.false_alarm_rate_if_missing_low_answers_quiet <=
                    row.false_alarm_rate_if_missing_low_answers_alarm + 1e-12
            )
    check(strata_bounds_ok,
          "v18.2: each descriptive stratum reports weighted answered-low FAR and both missing-low endpoints")
    ci = cont.loc["idw"]
    pod_i = float((x.design_weight * (x.baseline_idw >= 35.5)).sum() / x.design_weight.sum())
    check(ci.exceeds_max_neighbor_all == 0 and abs(ci.POD - pod_i) < 1e-12
          and cont.CSI.between(0, 1).all() and abs(ci.peirce_skill - (ci.POD - ci.POFD)) < 1e-12,
          f"verification table: IDW never exceeds its highest neighbor; IDW POD {ci.POD:.3f} = weighted recomputation; "
          f"CSI in [0, 1]; Peirce = POD - POFD")
    dd = os.path.join(FX, "dictionary.md")
    out_dd = run([os.path.join(ROOT, "portfolio", "make_data_dictionary.py"), "gen_e2e.csv", "scoring_key.csv",
                  "pilot_inputs.csv", dd], P, label="the data dictionary builds from the confirmatory files (v14)")
    check("not present" not in out_dd and "(not in this file)" not in open(dd).read(),
          "every dictionary field has a real example read from the confirmatory files")
    check(0 <= inf.arm_b_repeat_flag_unstable_share <= 1, f"repeat instability reported "
          f"({inf.arm_b_repeat_flag_unstable_share:.1%} of primary site-days straddle 35.5 across arm_b repeats)")
    rec = pd.read_csv(os.path.join(P, "scores_e2e_recovery.csv"))
    rb = rec[rec.method == "arm_b"].iloc[0] if "method" in rec else rec.iloc[0]
    cells = ["both_detect", "method_recovers", "method_loses", "both_miss", "unavailable_on_smoke_usg"]
    check(int(sum(rb[c] for c in cells)) == int(rb.smoke_usg_days) == len(x),
          f"recovery matrix: five cells add to the {len(x)} smoke-supported USG+ site-days")
    check(rb.unavailable_on_smoke_usg >= 1, "recovery matrix: the forced unavailable high day is its own category")
    lo, cc, hi = rb.false_alarm_rate_lower, rb.false_alarm_rate_complete_case, rb.false_alarm_rate_upper
    check(lo <= cc + 1e-12 and cc <= hi + 1e-12 and hi > lo, f"weighted false-alarm bounds bracket the complete-case rate "
          f"({lo:.3f} <= {cc:.3f} <= {hi:.3f})")
    check(rec.method.str.startswith("logit_detector").sum() == 1, "recovery matrix includes the detector (flags only)")
    # radius-sensitivity code path: a scratch copy whose plan asks for a 60 km common-target view
    P2 = os.path.join(T, "pilot_radius")
    shutil.copytree(P, P2)
    shutil.copy2(os.path.join(P, "tests", "e2e", "fake_provider.py"), os.path.join(P2, "tests", "e2e"))
    pl = json.load(open(os.path.join(P2, "analysis_plan.json")))
    pl["inference"]["radius_sensitivity_km"] = 60
    json.dump(pl, open(os.path.join(P2, "analysis_plan.json"), "w"), indent=2)
    em2 = json.load(open(os.path.join(P2, "evaluation_manifest.json")))
    em2["analysis_plan_sha256"] = sha(os.path.join(P2, "analysis_plan.json"))  # test-only re-freeze
    json.dump(em2, open(os.path.join(P2, "evaluation_manifest.json"), "w"), indent=2)
    run(sc + ["--comparator", "comparator_predictions.csv"], P2,
        label="10 runs the radius-sensitivity view (scratch copy, plan re-frozen for the test)")
    inf2 = pd.read_csv(os.path.join(P2, "scores_e2e_inference.csv"))
    rs = inf2[inf2.population.str.contains("within 60 km")]
    check(len(rs) == 1 and 0 < rs.units.iloc[0] < len(per), f"radius sensitivity row: {int(rs.units.iloc[0]) if len(rs) else 0} "
          f"of {len(per)} families keep a smoke-supported USG+ target with >= 3 neighbors within 60 km")
    print("\n" + "\n".join(line for line in out.splitlines() if line.startswith(("PRIMARY", "Q1", "Q2"))))

    print("\n[9] Opus 5.5 effort-specific engineering-pilot request contract")
    # Exercise all four calibration efforts with the real engineering plan and a
    # local fake provider. No live Anthropic requests are made by this test.
    DEV = os.path.join(T, "opus_dev")
    os.makedirs(os.path.join(DEV, "tests", "e2e"))
    for f in os.listdir(os.path.join(ROOT, "pilot")):
        if f.endswith(".py") or f in ("analysis_plan.json", "evaluation_manifest.json", "design_config.json",
                                      "pilot_inputs.csv", "prompts.jsonl"):
            shutil.copy2(os.path.join(ROOT, "pilot", f), DEV)
    shutil.copy2(os.path.join(ROOT, "pilot", "tests", "e2e", "fake_provider.py"),
                 os.path.join(DEV, "tests", "e2e", "fake_provider.py"))
    dev_plan_path = os.path.join(DEV, "analysis_plan.json")
    dev_plan = json.load(open(dev_plan_path))
    dev_plan["generation"]["repeats"] = 1
    dev_plan["generation"]["max_tokens"] = None
    dev_plan["generation"]["effort"] = None
    json.dump(dev_plan, open(dev_plan_path, "w"), indent=2)
    dev_inputs = pd.read_csv(os.path.join(DEV, "pilot_inputs.csv"))
    dev_target = str(dev_inputs.iloc[0].target_id)
    dev_inputs = dev_inputs[dev_inputs.target_id.astype(str) == dev_target]
    dev_inputs.to_csv(os.path.join(DEV, "opus_inputs.csv"), index=False)
    dev_prompts = [json.loads(line) for line in open(os.path.join(DEV, "prompts.jsonl"))
                   if str(json.loads(line).get("target_id")) == dev_target]
    check(len(dev_prompts) == 5, f"Opus fixture selects all five conditions for one development target ({len(dev_prompts)})")
    with open(os.path.join(DEV, "opus_prompts.jsonl"), "w") as f:
        for p in dev_prompts:
            f.write(json.dumps(p) + "\n")
    opus_eval = json.load(open(os.path.join(DEV, "evaluation_manifest.json")))
    opus_eval["prompts_sha256"] = sha(os.path.join(DEV, "opus_prompts.jsonl"))
    opus_eval["inputs_sha256"] = sha(os.path.join(DEV, "opus_inputs.csv"))
    opus_eval["analysis_plan_sha256"] = sha(dev_plan_path)
    json.dump(opus_eval, open(os.path.join(DEV, "opus_eval_manifest.json"), "w"), indent=2)
    for effort, cap in (("medium", 8192), ("high", 8192), ("xhigh", 65536), ("max", 65536)):
        out_name = f"opus_{effort}.csv"
        cmd = ["opus_prompts.jsonl", "opus_inputs.csv", out_name, "--provider", "anthropic",
               "--model", "claude-opus-5-5", "--repeats", "1", "--temperature", "omit",
               "--effort", effort, "--thinking", "adaptive", "--max_tokens", str(cap),
               "--order-seed", "2027", "--api-version", "2026-10-21", "--max-attempts", "3",
               "--plan", "analysis_plan.json", "--eval-manifest", "opus_eval_manifest.json"]
        fake_log = os.path.join(DEV, f"{effort}_request_mismatch.log")
        expected = {"no_temperature": True, "api_version": "2026-10-21", "max_attempts": 3,
                    "output_config": {"effort": effort}, "thinking": {"type": "adaptive"}, "max_tokens": cap}
        run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *cmd], DEV,
            label=f"09 sends valid Opus {effort} request with {cap} max_tokens",
            env={"FAKE_LOG": fake_log, "FAKE_EXPECT": json.dumps(expected)})
        check(not os.path.exists(fake_log), f"Opus {effort} request matches API version, effort, adaptive thinking, token cap and omitted temperature")
        rows = pd.read_csv(os.path.join(DEV, out_name))
        check(len(rows) == 5 and set(rows.returned_model) == {"claude-opus-5-5"}
              and set(rows.effort) == {effort} and set(rows.thinking) == {"adaptive"}
              and set(rows.max_tokens) == {cap} and set(rows.api_version) == {"2026-10-21"}
              and set(rows.model_training_cutoff) == {"2026-06"}
              and set(rows.transport) == {"synthetic_fixture"},
              f"Opus {effort} records five synthetic responses with exact model/configuration provenance")
    wrong_model_cmd = ["opus_prompts.jsonl", "opus_inputs.csv", "opus_wrong_model.csv", "--provider", "anthropic",
                       "--model", "claude-opus-5-5", "--repeats", "1", "--temperature", "omit",
                       "--effort", "high", "--thinking", "adaptive", "--max_tokens", "8192",
                       "--order-seed", "2027", "--api-version", "2026-10-21", "--max-attempts", "3",
                       "--plan", "analysis_plan.json", "--eval-manifest", "opus_eval_manifest.json"]
    run(["tests/e2e/fake_provider.py", "wrong_model", "09_generate.py", *wrong_model_cmd], DEV,
        expect_ok=False, expect=["not the requested pinned model"],
        label="NEG Opus generator stops on a substituted model during engineering calibration")
    bad_thinking_cmd = list(wrong_model_cmd)
    bad_thinking_cmd[bad_thinking_cmd.index("opus_wrong_model.csv")] = "opus_bad_thinking.csv"
    bad_thinking_cmd[bad_thinking_cmd.index("--thinking") + 1] = "disabled"
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *bad_thinking_cmd], DEV,
        expect_ok=False, expect=["requires adaptive thinking"],
        label="NEG Opus generator refuses disabled thinking before making a request")
    bad_cap_cmd = list(wrong_model_cmd)
    bad_cap_cmd[bad_cap_cmd.index("opus_wrong_model.csv")] = "opus_bad_cap.csv"
    bad_cap_cmd[bad_cap_cmd.index("--effort") + 1] = "xhigh"
    run(["tests/e2e/fake_provider.py", "ok", "09_generate.py", *bad_cap_cmd], DEV,
        expect_ok=False, expect=["require max_tokens >= 65,536"],
        label="NEG Opus generator refuses xhigh with an 8,192-token cap before making a request")

    n_fail = sum(not ok for ok, _ in CHECKS)
    print(f"\n{len(CHECKS) - n_fail}/{len(CHECKS)} end-to-end checks passed" + ("" if not n_fail else f"; {n_fail} FAILED"))
    if not a.keep and not n_fail:
        shutil.rmtree(T)
    else:
        print(f"kept {T}")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
