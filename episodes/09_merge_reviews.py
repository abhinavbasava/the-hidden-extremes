"""Merge two blind episode reviews; report substantive agreement before resolution (v16.1).

Each partner completes their own CSV without seeing the other's decisions or AI
outputs. For a West keep/merge decision, EACH reviewer must provide two distinct
HTTP(S) sources actually read. The script validates URL structure/distinctness,
not the independence or factual quality of the sources.

The four non-West candidates are primary-scope exclusions, not smoke adjudications:
both reviewers must mark exclude and surface_smoke_evidence=unclear. They are
reported separately and excluded from the substantive Western Cohen's kappa.

Outputs: merged review sheet, disagreements, agreement summary and confusion
matrix. Category-level kappa collapses merge targets to "merge"; exact merge
family/episode target agreement is separately reported.
"""
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
# Keep imports reliable both when executed as a script and when loaded by pytest/importlib.
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from review_lib import canonical_http_url  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "pilot"))
from protocol_lib import signed  # noqa: E402

VALID = re.compile(r"^(keep|exclude|merge_with:e\d{3})$", re.I)
GC = {"yes", "no", "unclear"}
REQUIRED = {"episode_id", "independent_decision", "reason", "source_1_url", "source_2_url",
            "surface_smoke_evidence", "alternative_sources_checked", "review_date", "initials"}


def norm(x):
    return "" if pd.isna(x) else str(x).strip()


def normalized_url(value):
    return canonical_http_url(norm(value))


def load(path, who):
    r = pd.read_csv(path, dtype=str).fillna("")
    probs = []
    missing = REQUIRED - set(r.columns)
    if missing:
        probs.append(f"{who}: missing required columns {sorted(missing)}")
        return r.set_index("episode_id") if "episode_id" in r else r, probs, set()
    if r.episode_id.duplicated().any():
        probs.append(f"{who}: duplicate episode IDs")
    inits = set()
    for x in r.itertuples():
        d = norm(x.independent_decision).lower()
        if not VALID.match(d):
            probs.append(f"{who} {x.episode_id}: decision {x.independent_decision!r} is not keep, exclude or merge_with:<id>")
        if not norm(x.reason):
            probs.append(f"{who} {x.episode_id}: reason is blank")
        if norm(x.surface_smoke_evidence).lower() not in GC:
            probs.append(f"{who} {x.episode_id}: surface_smoke_evidence must be yes, no or unclear")
        if not norm(x.alternative_sources_checked):
            probs.append(f"{who} {x.episode_id}: alternative_sources_checked is blank")
        ok, val = signed(f"{norm(x.review_date)} {norm(x.initials)}")
        if not ok:
            probs.append(f"{who} {x.episode_id}: review_date and initials: {val}")
        else:
            inits.add(val)
    return r.set_index("episode_id"), probs, inits


def cohen_kappa(a, b):
    """Return (kappa, observed agreement, chance agreement); NaN if chance agreement is 1."""
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return ((po - pe) / (1 - pe) if pe < 1 else float("nan")), po, pe


def decision_class(d):
    d = norm(d).lower()
    return "merge" if d.startswith("merge_with:") else d


def scope_errors(episode_id, region, decision_a, decision_b, smoke_a, smoke_b):
    """Non-West rows are scope exclusions, never substantive smoke adjudications."""
    if norm(region).lower() == "west":
        return []
    problems = []
    if norm(decision_a).lower() != "exclude" or norm(decision_b).lower() != "exclude":
        problems.append(f"{episode_id}: non-West primary-scope candidate must be exclude in both independent reviews")
    if norm(smoke_a).lower() != "unclear" or norm(smoke_b).lower() != "unclear":
        problems.append(f"{episode_id}: non-West scope exclusion must be surface_smoke_evidence=unclear in both reviews")
    return problems


def source_urls(row):
    return [norm(row.get(c, "")) for c in ("source_1_url", "source_2_url") if norm(row.get(c, ""))]


def confusion_rows(item, population, a, b):
    pairs = pd.DataFrame({"reviewer_A": list(a), "reviewer_B": list(b)})
    return [{"item": item, "population": population, "reviewer_A": x, "reviewer_B": y, "count": int(n)}
            for (x, y), n in pairs.value_counts(dropna=False).items()]


def main():
    if len(sys.argv) != 5:
        raise SystemExit("usage: 09_merge_reviews.py review_sheet.csv reviewer_A.csv reviewer_B.csv merged_review_sheet.csv")
    sheet_p, a_p, b_p, out = sys.argv[1:5]
    sheet = pd.read_csv(sheet_p, dtype=str).fillna("")
    if not {"episode_id", "region", "family_id"} <= set(sheet.columns):
        raise SystemExit("REFUSED: official review sheet must include episode_id, region and family_id")
    if sheet.episode_id.duplicated().any():
        raise SystemExit("REFUSED: official review sheet has duplicate episode IDs")
    A, pa, ia = load(a_p, "reviewer A")
    B, pb, ib = load(b_p, "reviewer B")
    probs = pa + pb
    roster = set(sheet.episode_id)
    for who, R in (("reviewer A", A), ("reviewer B", B)):
        if set(R.index) != roster:
            probs.append(f"{who}: roster differs from the official sheet (missing {sorted(roster - set(R.index))[:5]}, "
                         f"unexpected {sorted(set(R.index) - roster)[:5]})")
    if ia & ib:
        probs.append(f"the two files share initials {sorted(ia & ib)}: each partner fills their own file")
    # Refuse malformed rosters before indexing duplicate/missing IDs.
    if probs:
        sys.exit("REFUSED:\n  " + "\n  ".join(probs[:60]))
    region = sheet.set_index("episode_id").region.map(lambda x: norm(x).lower())
    for e in sorted(roster & set(A.index) & set(B.index)):
        a, b = A.loc[e], B.loc[e]
        da, db = norm(a.independent_decision).lower(), norm(b.independent_decision).lower()
        ga, gb = norm(a.surface_smoke_evidence).lower(), norm(b.surface_smoke_evidence).lower()
        probs.extend(scope_errors(e, region.get(e), da, db, ga, gb))
        for who, row, decision in (("reviewer A", a, da), ("reviewer B", b, db)):
            if region.get(e) == "west" and (decision == "keep" or decision.startswith("merge_with:")):
                urls = source_urls(row)
                valid = [normalized_url(u) for u in urls]
                if len(valid) < 2 or None in valid or len(set(valid)) < 2:
                    probs.append(f"{who} {e}: a West keep/merge needs two distinct, valid source_1_url/source_2_url links")
    if probs:
        sys.exit("REFUSED:\n  " + "\n  ".join(probs[:60]) + (f"\n  ... and {len(probs) - 60} more" if len(probs) > 60 else ""))

    dis = []
    for i, r in sheet.iterrows():
        e = r.episode_id
        a, b = A.loc[e], B.loc[e]
        da, db = norm(a.independent_decision).lower(), norm(b.independent_decision).lower()
        da = da.replace("merge_with:e", "merge_with:E")
        db = db.replace("merge_with:e", "merge_with:E")
        agree = da == db
        urls_a, urls_b = source_urls(a), source_urls(b)
        urls = list(dict.fromkeys(urls_a + urls_b))
        ga, gb = norm(a.surface_smoke_evidence).lower(), norm(b.surface_smoke_evidence).lower()
        gc = "yes" if ga == gb == "yes" else ("no" if "no" in (ga, gb) else "unclear")
        fam = r.family_id
        pfa, pfb = norm(a.get("proposed_family", "")), norm(b.get("proposed_family", ""))
        note = ""
        if pfa and pfa == pfb and pfa != fam:
            note = f"family: both reviewers proposed {pfa} (was {fam})"
            fam = pfa
        sheet.loc[i, ["reviewer_A", "reviewer_B", "agreement", "decision", "decision_reason", "source_urls",
                      "reviewer_A_source_urls", "reviewer_B_source_urls", "ground_consistent",
                      "reviewer_A_signed", "reviewer_B_signed", "family_id"]] = [
            da, db, "yes" if agree else "no", da if agree else "",
            f"A: {norm(a.reason)} | B: {norm(b.reason)}" + (f" | {note}" if note else ""), " ".join(urls),
            " ".join(urls_a), " ".join(urls_b), gc,
            f"{norm(a.review_date)} {norm(a.initials)}", f"{norm(b.review_date)} {norm(b.initials)}", fam]
        if not agree or ga != gb or ((pfa or pfb) and pfa != pfb):
            dis.append({"episode_id": e, "reviewer_A": da, "reviewer_B": db, "ground_A": ga, "ground_B": gb,
                        "proposed_family_A": pfa, "proposed_family_B": pfb,
                        "to_do": "settle together; write decision and a dated resolved_note in the merged sheet"})

    sheet.to_csv(out, index=False)
    dp = out.replace(".csv", "_disagreements.csv")
    pd.DataFrame(dis, columns=["episode_id", "reviewer_A", "reviewer_B", "ground_A", "ground_B", "proposed_family_A",
                               "proposed_family_B", "to_do"]).to_csv(dp, index=False)
    kept = (sheet.decision == "keep").sum()
    print(f"{len(sheet)} episodes merged: {int((sheet.agreement == 'yes').sum())} agreed ({kept} keep), "
          f"{len(dis)} to settle in {dp}. Kept episodes need two sources per reviewer and ground_consistent=yes.")

    # Kappa is calculated on the 52 Western substantive candidates only. The four
    # Southeast scope rows are reported separately, not allowed to inflate kappa.
    west_ids = [e for e in sheet.episode_id if region.get(e) == "west"]
    scope_ids = [e for e in sheet.episode_id if region.get(e) != "west"]
    A_dec = [decision_class(A.loc[e].independent_decision) for e in west_ids]
    B_dec = [decision_class(B.loc[e].independent_decision) for e in west_ids]
    A_gc = [norm(A.loc[e].surface_smoke_evidence).lower() for e in west_ids]
    B_gc = [norm(B.loc[e].surface_smoke_evidence).lower() for e in west_ids]
    rows = []
    confusion = []
    for item, fa, fb in (("decision category (keep / exclude / merge)", A_dec, B_dec),
                         ("surface smoke evidence (yes / no / unclear)", A_gc, B_gc)):
        k, po, pe = cohen_kappa(fa, fb)
        rows.append({"item": item, "population": "West substantive candidates", "episodes": len(fa),
                     "observed_agreement": po, "chance_agreement": pe, "cohen_kappa": k,
                     "exact_agreement": np.nan, "note": "merge targets collapsed to category 'merge'"})
        confusion.extend(confusion_rows(item, "West substantive candidates", fa, fb))

    exact_dec_a = [norm(A.loc[e].independent_decision).lower() for e in west_ids]
    exact_dec_b = [norm(B.loc[e].independent_decision).lower() for e in west_ids]
    exact_po = (sum(x == y for x, y in zip(exact_dec_a, exact_dec_b)) / len(west_ids)) if west_ids else float("nan")
    rows.append({"item": "exact decision agreement (including merge target)", "population": "West substantive candidates",
                 "episodes": len(west_ids), "observed_agreement": exact_po, "chance_agreement": np.nan,
                 "cohen_kappa": np.nan, "exact_agreement": exact_po,
                 "note": "raw exact agreement; merge_with:E001 and merge_with:E002 count as different"})
    confusion.extend(confusion_rows("exact decision (including merge target)", "West substantive candidates",
                                    exact_dec_a, exact_dec_b))

    both_merge = [(x, y) for x, y in zip(exact_dec_a, exact_dec_b)
                  if x.startswith("merge_with:") and y.startswith("merge_with:")]
    merge_target_agreement = (sum(x == y for x, y in both_merge) / len(both_merge)) if both_merge else float("nan")
    rows.append({"item": "merge target agreement among both reviewers choosing merge", "population": "West substantive candidates",
                 "episodes": len(both_merge), "observed_agreement": merge_target_agreement, "chance_agreement": np.nan,
                 "cohen_kappa": np.nan, "exact_agreement": merge_target_agreement,
                 "note": "denominator includes only rows where both reviewers chose merge"})

    scope_a = [norm(A.loc[e].independent_decision).lower() for e in scope_ids]
    scope_b = [norm(B.loc[e].independent_decision).lower() for e in scope_ids]
    scope_po = (sum(x == y for x, y in zip(scope_a, scope_b)) / len(scope_ids)) if scope_ids else float("nan")
    rows.append({"item": "scope decisions (expected both exclude)", "population": "non-West scope exclusions",
                 "episodes": len(scope_ids), "observed_agreement": scope_po, "chance_agreement": np.nan,
                 "cohen_kappa": np.nan, "exact_agreement": scope_po,
                 "note": "scope check only; not a substantive smoke-adjudication reliability estimate"})
    confusion.extend(confusion_rows("scope decision", "non-West scope exclusions", scope_a, scope_b))
    pd.DataFrame(rows).to_csv(out.replace(".csv", "_agreement.csv"), index=False)
    pd.DataFrame(confusion, columns=["item", "population", "reviewer_A", "reviewer_B", "count"]).to_csv(
        out.replace(".csv", "_agreement_confusion.csv"), index=False)
    print(f"  substantive Western candidates: {len(west_ids)}; scope-only exclusions: {len(scope_ids)}")
    for row in rows[:2]:
        print(f"  {row['item']}: observed agreement {row['observed_agreement']:.0%}, Cohen's kappa {row['cohen_kappa']:.2f}")
    print(f"  exact merge-target agreement where both chose merge: {merge_target_agreement if both_merge else 'n/a'}")


if __name__ == "__main__":
    main()
