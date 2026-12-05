"""Shared model code for the contextual comparator.

This is a secondary conventional regression, not a fully information-matched
comparator for arm_b. It receives the same eight-point weather wind-direction
category as arm_b, encoded as circular sine/cosine features. It still does not
receive individual neighbor bearings or values; these are compressed to IDW,
maximum-neighbor and nearest-distance summaries. Therefore arm_b - ctx_reg
remains exploratory and must not be called a fair model-class comparison.

12_contextual_comparator.py (builds rows, validates, writes frozen predictions)
and 14_comparator_sensitivity.py (re-checks selection and reproduces the frozen
predictions from comparator_training.csv) both import this file.
"""
import numpy as np

# Same mapping as context_lib.NAMES, copied so this file (and 14) runs without the
# geospatial stack; 12_contextual_comparator.py asserts the two stay identical.
NAMES = {0: "none", 1: "Light", 2: "Medium", 3: "Heavy"}

USG, SEED, MIN_SMOKE = 35.5, 2026, 30
DENS = {v: k for k, v in NAMES.items()}
# Wind direction is supplied to arm_b as one of eight compass categories.
# Encode it circularly so north is adjacent to northwest and northeast.
# The comparator remains feature-compressed: it does not receive individual
# neighbor bearings or values.
COMPASS_DEG = {"N": 0, "NE": 45, "E": 90, "SE": 135,
               "S": 180, "SW": 225, "W": 270, "NW": 315}
FEATURE_SCHEMA_VERSION = "wind_direction_parity_v1"
FEATURES = ["log_idw", "log_max_nb", "log_near_km", "plume_light", "plume_medium", "plume_heavy",
            "plume_unavailable", "temp_mean_f", "dewpoint_f", "wind_mean_kt",
            "wind_dir_sin", "wind_dir_cos", "wind_dir_missing", "precip_in",
            "precip_missing", "weather_missing", "month_sin", "month_cos", "west"]
WX = ["temp_mean_f", "dewpoint_f", "wind_mean_kt"]
VARIANTS = [(w, b) for w in ("unweighted", "ipw") for b in ("median", "smearing")]


def raw_features(nbs, idw, dens, wx, date, region):
    m = int(date[5:7])
    f = {"log_idw": np.log1p(max(idw, 0)), "log_max_nb": np.log1p(max(max(n["pm25"] for n in nbs), 0)),
         "log_near_km": np.log(min(n["km"] for n in nbs)),
         "plume_light": int(dens == 1), "plume_medium": int(dens == 2), "plume_heavy": int(dens == 3),
         "plume_unavailable": int(dens is None), "weather_missing": int(wx is None),
         "month_sin": np.sin(2 * np.pi * m / 12), "month_cos": np.cos(2 * np.pi * m / 12),
         "west": int(region == "West")}
    for k in WX:
        f[k] = (wx or {}).get(k)
    # Match the categorical wind-direction information supplied to arm_b.
    # ContextBuilder uses an eight-point compass rose. Unavailable or
    # calm/variable directions are encoded as zeros plus an explicit flag.
    direction = (wx or {}).get("wind_dir_vector_mean")
    degrees = COMPASS_DEG.get(str(direction).strip().upper()) if direction is not None else None
    if degrees is None:
        f["wind_dir_sin"], f["wind_dir_cos"], f["wind_dir_missing"] = 0.0, 0.0, 1
    else:
        theta = np.radians(degrees)
        f["wind_dir_sin"], f["wind_dir_cos"], f["wind_dir_missing"] = float(np.sin(theta)), float(np.cos(theta)), 0
    p = (wx or {}).get("precip_in")
    f["precip_in"], f["precip_missing"] = (0.0, 1) if p is None else (p, 0)
    return f


def design(df, means):
    X = df[FEATURES].copy()
    for k in WX:
        X[k] = X[k].fillna(means[k])
    return np.column_stack([np.ones(len(X)), X.values.astype(float)])


def fit(df, weighting):
    w = df.ipw.values if weighting == "ipw" else np.ones(len(df))
    means = {k: float(np.average(df[k].dropna(), weights=w[df[k].notna().values])) for k in WX}
    X, y = design(df, means), np.log1p(np.clip(df.truth.values, 0, None))
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    smear = float(np.average(np.exp(y - X @ beta), weights=w))
    return {"beta": beta.tolist(), "smear": smear, "means": means, "weighting": weighting}


def predict(model, df, back):
    xb = design(df, model["means"]) @ np.array(model["beta"])
    factor = model["smear"] if back == "smearing" else 1.0
    return np.maximum(np.exp(xb) * factor - 1, 0)


def scores(d, pred):
    t, w = d.truth.values, d.ipw.values
    usg, low, smoke, sb = t >= USG, t < USG, d.smoke_usg.values, d.smoke_below.values
    err = pred - t
    miss = float(np.mean(pred[smoke] < USG)) if smoke.any() else np.nan
    fa_s = float(np.average(pred[sb] >= USG, weights=w[sb])) if sb.any() else np.nan
    return {"n": len(d), "n_usg": int(usg.sum()), "n_smoke_usg": int(smoke.sum()),
            "smoke_misses": int((pred[smoke] < USG).sum()), "usg_misses": int((pred[usg] < USG).sum()),
            "n_smoke_below": int(sb.sum()), "smoke_false_alarms": int((pred[sb] >= USG).sum()),
            "false_alarm_smoke": fa_s, "balanced_error": (miss + fa_s) / 2,
            "false_alarm_all_ipw": float(np.average(pred[low] >= USG, weights=w[low])) if low.any() else np.nan,
            "miss_usg_smoke": miss,
            "mae_sample": float(np.mean(np.abs(err))),
            "mae_population_ipw": float(np.average(np.abs(err), weights=w)),
            "mean_signed_error_usg": float(np.mean(err[usg])) if usg.any() else np.nan,
            "smoke_too_few": bool(smoke.sum() < MIN_SMOKE)}
