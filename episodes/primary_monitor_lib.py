"""Date-ranged designated-primary POC selection for an Appendix N-inspired sensitivity.

This is NOT an EPA-certified combined site data record. The input must contain
both date-ranged NAAQS primary-monitor periods and explicitly documented
collocation relationships. POC order and same-site presence are never treated
as proof of primary or collocated status.
"""
from __future__ import annotations

import re
import numpy as np
import pandas as pd

REQUIRED_PERIOD_COLUMNS = {
    "site", "parameter_code", "primary_poc", "collocated_pocs",
    "begin_date", "end_date", "primary_source", "collocation_source",
}


def _poc_list(value, primary_poc: int) -> list[int]:
    raw = str(value or "").strip()
    if not raw:
        return []
    parts = [x.strip() for x in re.split(r"[;,|]", raw) if x.strip()]
    out = []
    for item in parts:
        if not re.fullmatch(r"\d{1,2}", item):
            raise ValueError(f"collocated_pocs must be semicolon-separated one/two-digit POCs, got {item!r}")
        poc = int(item)
        if poc < 1 or poc > 99:
            raise ValueError(f"collocated POC must be between 1 and 99, got {poc}")
        out.append(poc)
    if len(out) != len(set(out)):
        raise ValueError("collocated_pocs contains duplicate POC values")
    if primary_poc in out:
        raise ValueError("primary_poc cannot also appear in collocated_pocs")
    return sorted(out)


def load_primary_periods(path: str) -> pd.DataFrame:
    """Load dated AQS primary periods plus explicit collocation evidence.

    `primary_source` should identify the AQS Primary Monitor Periods record or
    approved annual network plan. `collocation_source` should identify the AQS
    QA-collocation/site metadata or other authoritative record used to establish
    the listed collocated POCs. A blank collocated list means no documented
    collocated POCs are available for fallback.
    """
    p = pd.read_csv(path, dtype=str).fillna("")
    missing = REQUIRED_PERIOD_COLUMNS - set(p.columns)
    if missing:
        raise ValueError(f"primary-period file missing columns: {sorted(missing)}")
    p = p.copy()
    p["site"] = p.site.astype(str).str.strip()
    if p.site.eq("").any() or not p.site.str.fullmatch(r"\d{2}-\d{3}-\d{4}").all():
        raise ValueError("site must use zero-padded AQS format SS-CCC-NNNN")
    raw_begin = p.begin_date.astype(str).str.strip()
    raw_end = p.end_date.astype(str).str.strip()
    if not raw_begin.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        raise ValueError("begin_date must use YYYY-MM-DD")
    if raw_end.ne("").any() and not raw_end[raw_end.ne("")].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        raise ValueError("non-empty end_date must use YYYY-MM-DD")
    p["parameter_code"] = pd.to_numeric(p.parameter_code, errors="coerce")
    p["primary_poc"] = pd.to_numeric(p.primary_poc, errors="coerce")
    if p[["parameter_code", "primary_poc"]].isna().any().any():
        raise ValueError("primary-period parameter_code and primary_poc must be numeric")
    if not p.parameter_code.eq(88101).all():
        raise ValueError("primary-period file must contain only PM2.5 parameter 88101")
    if (p.primary_poc % 1 != 0).any() or (p.primary_poc <= 0).any() or (p.primary_poc > 99).any():
        raise ValueError("primary_poc must be a positive one- or two-digit integer; do not infer it from POC ordering")
    p["begin_date"] = pd.to_datetime(raw_begin, format="%Y-%m-%d", errors="coerce")
    p["end_date"] = pd.to_datetime(raw_end.replace("", pd.NA), format="%Y-%m-%d", errors="coerce")
    if p.begin_date.isna().any() or (raw_end.ne("") & p.end_date.isna()).any():
        raise ValueError("primary-monitor period contains an invalid date")
    if (p.end_date.notna() & (p.end_date < p.begin_date)).any():
        raise ValueError("primary-period end_date precedes begin_date")
    p["primary_poc"] = p.primary_poc.astype(int)
    p["parameter_code"] = p.parameter_code.astype(int)
    p["collocated_pocs_parsed"] = [
        _poc_list(v, int(primary)) for v, primary in zip(p.collocated_pocs, p.primary_poc)
    ]
    if p.primary_source.astype(str).str.strip().eq("").any():
        raise ValueError("every period needs a primary_source reference")
    has_collocated = p.collocated_pocs.astype(str).str.strip().ne("")
    if (has_collocated & p.collocation_source.astype(str).str.strip().eq("")).any():
        raise ValueError("a non-empty collocated_pocs list needs a collocation_source reference")
    p = p.sort_values(["site", "begin_date", "end_date"], na_position="last").reset_index(drop=True)
    # End dates are inclusive. Adjacent periods must not overlap on a calendar day.
    for site, g in p.groupby("site", sort=False):
        prior_end = None
        for row in g.itertuples():
            if prior_end is not None and (pd.isna(prior_end) or row.begin_date <= prior_end):
                raise ValueError(f"overlapping primary-monitor periods for site {site}")
            prior_end = row.end_date
    return p


def appendix_n_like_values(poc_days: pd.DataFrame, primary_periods: pd.DataFrame) -> pd.DataFrame:
    """Apply designated primary POC, then average only explicitly collocated POCs.

    `poc_days` contains one valid retained daily value per site/date/POC and
    columns: site, date, POC, v. A missing primary value is augmented only by
    POCs explicitly listed as collocated in the active dated period. If none of
    those collocated POCs has a valid daily value, the site-day remains missing.
    It is never filled from an arbitrary other POC at the same AQS site.
    """
    required = {"site", "date", "POC", "v"}
    missing = required - set(poc_days.columns)
    if missing:
        raise ValueError(f"POC-day data missing columns: {sorted(missing)}")
    d = poc_days.copy()
    d["site"] = d.site.astype(str).str.strip()
    d["date"] = pd.to_datetime(d.date, errors="coerce")
    d["POC"] = pd.to_numeric(d.POC, errors="coerce")
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    if d[["date", "POC", "v"]].isna().any().any():
        raise ValueError("POC-day site/date/POC/value fields must be complete and numeric")
    if (d.POC % 1 != 0).any() or (d.POC <= 0).any() or (d.POC > 99).any():
        raise ValueError("POC must be a positive one- or two-digit integer")
    if d.site.eq("").any():
        raise ValueError("POC-day site IDs cannot be blank")
    if d.duplicated(["site", "date", "POC"]).any():
        raise ValueError("POC-day input must have one row per site/date/POC")
    required_periods = REQUIRED_PERIOD_COLUMNS | {"collocated_pocs_parsed"}
    if required_periods - set(primary_periods.columns):
        raise ValueError("primary_periods must be loaded with load_primary_periods()")
    if len(primary_periods) and (not primary_periods.parameter_code.eq(88101).all()):
        raise ValueError("primary periods must contain only parameter 88101")
    if len(primary_periods) and (not pd.api.types.is_datetime64_any_dtype(primary_periods.begin_date) or
                                 not pd.api.types.is_datetime64_any_dtype(primary_periods.end_date)):
        raise ValueError("primary_periods must be loaded with load_primary_periods()")

    rows = []
    for (site, date), g in d.groupby(["site", "date"], sort=False):
        active = primary_periods[(primary_periods.site.astype(str) == site) &
                                 (primary_periods.begin_date <= date) &
                                 (primary_periods.end_date.isna() | (primary_periods.end_date >= date))]
        if len(active) != 1:
            raise ValueError(f"site {site} on {date.date()} has {len(active)} active designated-primary periods; refusing to infer")
        period = active.iloc[0]
        primary_poc = int(period.primary_poc)
        collocated_pocs = list(period.collocated_pocs_parsed)
        primary_rows = g[g.POC.astype(int) == primary_poc]
        fallback = g[g.POC.astype(int).isin(collocated_pocs)]
        if len(primary_rows):
            value = float(primary_rows.iloc[0].v)
            fallback_n = 0
            fallback_ids = ""
            rule = "primary POC value"
        elif len(fallback):
            value = float(fallback.v.mean())
            fallback_n = int(len(fallback))
            fallback_ids = ";".join(map(str, sorted(fallback.POC.astype(int).tolist())))
            rule = "mean of available explicitly collocated POC-day values because primary missing"
        else:
            value = float("nan")
            fallback_n = 0
            fallback_ids = ""
            rule = "missing: no valid primary or explicitly collocated POC-day value"
        rows.append({"site": site, "date": date.strftime("%Y-%m-%d"),
                     "truth_primary_appendix_n_like": value, "designated_primary_poc": primary_poc,
                     "collocated_pocs": ";".join(map(str, collocated_pocs)),
                     "primary_selection_source": period.primary_source,
                     "collocation_source": period.collocation_source,
                     "daily_value_rule": rule, "n_collocated_fallback_pocs": fallback_n,
                     "fallback_poc_ids": fallback_ids, "n_available_pocs": int(g.POC.nunique())})
    return pd.DataFrame(rows)


def appendix_n_candidate_poc_days(poc_days: pd.DataFrame, primary_periods: pd.DataFrame) -> pd.DataFrame:
    """Return only observed primary or explicitly collocated POC-days.

    Other POCs at the same site are not part of the Appendix N candidate set
    merely because they share an AQS site ID. Every site-date must have exactly
    one active primary-period record.
    """
    required = {"site", "date", "POC", "v", "method_types"}
    missing = required - set(poc_days.columns)
    if missing:
        raise ValueError(f"POC-day data missing columns: {sorted(missing)}")
    d = poc_days.copy()
    d["site"] = d.site.astype(str).str.strip()
    d["date"] = pd.to_datetime(d.date, errors="coerce")
    d["POC"] = pd.to_numeric(d.POC, errors="coerce")
    if d[["date", "POC"]].isna().any().any():
        raise ValueError("candidate POC-day site/date/POC fields must be complete")
    rows = []
    for (site, date), g in d.groupby(["site", "date"], sort=False):
        active = primary_periods[(primary_periods.site.astype(str) == site) &
                                 (primary_periods.begin_date <= date) &
                                 (primary_periods.end_date.isna() | (primary_periods.end_date >= date))]
        if len(active) != 1:
            raise ValueError(f"site {site} on {date.date()} has {len(active)} active designated-primary periods; refusing to infer")
        period = active.iloc[0]
        candidate_pocs = {int(period.primary_poc), *map(int, period.collocated_pocs_parsed)}
        rows.append(g[g.POC.astype(int).isin(candidate_pocs)])
    return pd.concat(rows, ignore_index=True) if rows else d.iloc[0:0].copy()


def require_naaqs_suitable_poc_days(poc_days: pd.DataFrame, primary_periods: pd.DataFrame) -> None:
    """Require only observed primary/collocated candidate POC-days to be FRM/FEM/ARM.

    Unrelated POCs at the same site are not subjected to this Appendix N gate.
    This method-type gate is necessary but does not certify every regulatory
    suitability, completeness, exceptional-event, or network-plan requirement.
    """
    candidates = appendix_n_candidate_poc_days(poc_days, primary_periods)
    allowed = {"FRM", "FEM", "ARM"}
    bad = []
    for row in candidates.itertuples():
        types = {x.strip().upper() for x in str(row.method_types).split("+") if x.strip()}
        if not types or not types.issubset(allowed):
            bad.append((row.site, row.date, row.POC, sorted(types)))
    if bad:
        raise ValueError(f"Appendix N-inspired sensitivity requires suitable FRM/FEM/ARM primary/collocated POC-days; found unsuitable/unknown method types: {bad[:10]}")


# ---------- v17: vectorized equivalents (same rules, same output columns) ----------
# The loop versions above filter the whole period table once per site-day, which takes hours on
# 2021-2025. These versions join each POC-day to its site's periods once. Unit tests check that they
# return exactly what the loop versions return on the same input.

def active_periods(poc_days: pd.DataFrame, primary_periods: pd.DataFrame) -> pd.DataFrame:
    """One row per site/date with its single active period, plus n_active (0, 1 or more)."""
    sd = poc_days[["site", "date"]].drop_duplicates().copy()
    sd["site"] = sd.site.astype(str).str.strip()
    sd["date"] = pd.to_datetime(sd.date)
    p = primary_periods.copy()
    p["site"] = p.site.astype(str)
    m = sd.merge(p, on="site", how="left")
    act = m.begin_date.notna() & (m.begin_date <= m.date) & (m.end_date.isna() | (m.end_date >= m.date))
    m = m[act]
    n = m.groupby(["site", "date"]).size().rename("n_active")
    sd = sd.merge(n, on=["site", "date"], how="left").fillna({"n_active": 0})
    one = m.merge(sd[sd.n_active == 1][["site", "date"]], on=["site", "date"])
    return sd.merge(one, on=["site", "date"], how="left")


def appendix_n_like_values_fast(poc_days: pd.DataFrame, primary_periods: pd.DataFrame,
                                allow_partial: bool = False) -> pd.DataFrame:
    """Vectorized appendix_n_like_values. allow_partial=False keeps the strict rule (every site-date
    needs exactly one active period); True drops uncovered site-dates and the caller reports them."""
    d = poc_days[["site", "date", "POC", "v"]].copy()
    d["site"] = d.site.astype(str).str.strip()
    d["date"] = pd.to_datetime(d.date)
    d["POC"] = pd.to_numeric(d.POC).astype(int)
    if d.duplicated(["site", "date", "POC"]).any():
        raise ValueError("POC-day input must have one row per site/date/POC")
    ap_ = active_periods(d, primary_periods)
    bad = ap_[ap_.n_active != 1]
    if len(bad) and not allow_partial:
        r = bad.iloc[0]
        raise ValueError(f"site {r.site} on {r.date.date()} has {int(r.n_active)} active designated-primary periods; "
                         "refusing to infer")
    ap_ = ap_[ap_.n_active == 1]
    x = d.merge(ap_[["site", "date", "primary_poc", "collocated_pocs_parsed", "primary_source", "collocation_source"]],
                on=["site", "date"])
    x["primary_poc"] = x.primary_poc.astype(int)
    is_prim = x.POC == x.primary_poc
    is_col = [p in c for p, c in zip(x.POC, x.collocated_pocs_parsed)]
    x["is_col"] = is_col
    prim = x[is_prim].groupby(["site", "date"]).v.first().rename("pv")
    col = x[x.is_col].groupby(["site", "date"]).agg(cv=("v", "mean"), cn=("v", "size"),
                                                     cids=("POC", lambda s: ";".join(map(str, sorted(s)))))
    navail = x.groupby(["site", "date"]).POC.nunique().rename("n_available_pocs")
    base = ap_.set_index(["site", "date"])[["primary_poc", "collocated_pocs_parsed", "primary_source",
                                             "collocation_source"]]
    o = base.join(prim).join(col).join(navail).reset_index()
    has_p, has_c = o.pv.notna(), o.cv.notna()
    o["truth_primary_appendix_n_like"] = o.pv.where(has_p, o.cv.where(has_c))
    o["designated_primary_poc"] = o.primary_poc.astype(int)
    o["collocated_pocs"] = o.collocated_pocs_parsed.map(lambda c: ";".join(map(str, c)))
    o["primary_selection_source"] = o.primary_source
    o["daily_value_rule"] = np.where(has_p, "primary POC value",
                                     np.where(has_c, "mean of available explicitly collocated POC-day values because primary missing",
                                              "missing: no valid primary or explicitly collocated POC-day value"))
    o["n_collocated_fallback_pocs"] = np.where(~has_p & has_c, o.cn.fillna(0), 0).astype(int)
    o["fallback_poc_ids"] = np.where(~has_p & has_c, o.cids.fillna(""), "")
    o["n_available_pocs"] = o.n_available_pocs.fillna(0).astype(int)
    o["date"] = o.date.dt.strftime("%Y-%m-%d")
    cols = ["site", "date", "truth_primary_appendix_n_like", "designated_primary_poc", "collocated_pocs",
            "primary_selection_source", "collocation_source", "daily_value_rule", "n_collocated_fallback_pocs",
            "fallback_poc_ids", "n_available_pocs"]
    return o[cols].reset_index(drop=True)


def require_naaqs_suitable_poc_days_fast(poc_days: pd.DataFrame, primary_periods: pd.DataFrame,
                                         allow_partial: bool = False) -> None:
    """Vectorized require_naaqs_suitable_poc_days over covered site-dates."""
    d = poc_days.copy()
    d["site"] = d.site.astype(str).str.strip()
    d["date"] = pd.to_datetime(d.date)
    d["POC"] = pd.to_numeric(d.POC).astype(int)
    ap_ = active_periods(d, primary_periods)
    if (ap_.n_active != 1).any() and not allow_partial:
        raise ValueError("every site-date needs exactly one active designated-primary period")
    x = d.merge(ap_[ap_.n_active == 1][["site", "date", "primary_poc", "collocated_pocs_parsed"]], on=["site", "date"])
    cand = (x.POC == x.primary_poc.astype(int)) | pd.Series([p in c for p, c in zip(x.POC, x.collocated_pocs_parsed)],
                                                            index=x.index)
    x = x[cand]
    if "method_types" not in x:
        raise ValueError("POC-day input lacks method_types")
    ok = x.method_types.astype(str).map(lambda s: bool({t.strip().upper() for t in s.split("+") if t.strip()})
                                        and {t.strip().upper() for t in s.split("+") if t.strip()} <= {"FRM", "FEM", "ARM"})
    if not ok.all():
        bad = x.loc[~ok, ["site", "date", "POC", "method_types"]].head(10).values.tolist()
        raise ValueError(f"Appendix N-inspired sensitivity requires suitable FRM/FEM/ARM primary/collocated POC-days; found: {bad}")
