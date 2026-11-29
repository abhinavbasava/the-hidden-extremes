"""Step 9 (v13): merge the two partners' independent reviews into the official review sheet.

Each partner fills their own copy of review_packet/primary_reviewer_A.csv or
primary_reviewer_B.csv, alone, without seeing the other's decisions or any AI
output. This script then writes the sheet 06_build_registry.py reads.

Reviewer file fields used (the rest are notes for the reviewer):
  episode_id
  independent_decision         keep | exclude | merge_with:<episode id>
  reason                       one line, in the reviewer's own words
  source_1_url, source_2_url   http(s) links actually read
  surface_smoke_evidence       yes | no | unclear: did ground monitors rise and
                               fall with the plume at the event's peak, start, end
                               and far edges, not just one city?
  alternative_sources_checked  what else could explain the readings (dust,
                               prescribed fire, fireworks, industry, a faulty monitor)
  proposed_family              blank, or a different family ID with the reason in `reason`
  review_date, initials        YYYY-MM-DD and the reviewer's initials

Merged sheet, per episode:
  reviewer_A, reviewer_B       each partner's decision
  agreement                    yes when the two decisions match
  decision                     the shared decision when they agree; BLANK when they
                               disagree (06 refuses the sheet until both settle it
                               in writing: fill `decision` and a dated `resolved_note`)
  decision_reason              "A: <reason> | B: <reason>"
  source_urls                  every link either partner gave
  ground_consistent            yes only if BOTH answered yes; no if either answered
                               no; otherwise unclear (06 refuses keep or merge
                               unless it is yes)
  reviewer_A_signed, reviewer_B_signed   "YYYY-MM-DD INITIALS"
  family_id                    unchanged unless both proposed the same new family

Refuses: a roster that differs from the official sheet, a blank or invalid
decision, a missing or impossible date, missing initials, the same initials in
both files. Writes <out>_disagreements.csv listing every episode to settle.

Usage: python 09_merge_reviews.py review_sheet.csv reviewer_A.csv reviewer_B.csv merged_review_sheet.csv
"""
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pilot"))
from protocol_lib import signed  # noqa: E402

VALID = re.compile(r"^(keep|exclude|merge_with:e\d{3})$")
GC = {"yes", "no", "unclear"}


def norm(x):
    return "" if pd.isna(x) else str(x).strip()


def load(path, who):
    r = pd.read_csv(path, dtype=str).fillna("")
    probs = []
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
        ok, val = signed(f"{norm(x.review_date)} {norm(x.initials)}")
        if not ok:
            probs.append(f"{who} {x.episode_id}: review_date and initials: {val}")
        else:
            inits.add(val)
    return r.set_index("episode_id"), probs, inits


def main():
    sheet_p, a_p, b_p, out = sys.argv[1:5]
    sheet = pd.read_csv(sheet_p, dtype=str).fillna("")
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
    if probs:
        sys.exit("REFUSED:\n  " + "\n  ".join(probs[:40]) + (f"\n  ... and {len(probs) - 40} more" if len(probs) > 40 else ""))
    dis = []
    for i, r in sheet.iterrows():
        e = r.episode_id
        a, b = A.loc[e], B.loc[e]
        da, db = norm(a.independent_decision).lower(), norm(b.independent_decision).lower()
        da = da.replace("merge_with:e", "merge_with:E")
        db = db.replace("merge_with:e", "merge_with:E")
        agree = da == db
        urls = []
        for R in (a, b):
            for c in ("source_1_url", "source_2_url"):
                for u in re.split(r"[\s,;|]+", norm(R.get(c, ""))):
                    if u and u not in urls:
                        urls.append(u)
        ga, gb = norm(a.surface_smoke_evidence).lower(), norm(b.surface_smoke_evidence).lower()
        gc = "yes" if ga == gb == "yes" else ("no" if "no" in (ga, gb) else "unclear")
        fam = r.family_id
        pfa, pfb = norm(a.get("proposed_family", "")), norm(b.get("proposed_family", ""))
        note = ""
        if pfa and pfa == pfb and pfa != fam:
            note = f"family: both reviewers proposed {pfa} (was {fam})"
            fam = pfa
        sheet.loc[i, ["reviewer_A", "reviewer_B", "agreement", "decision", "decision_reason", "source_urls",
                      "ground_consistent", "reviewer_A_signed", "reviewer_B_signed", "family_id"]] = [
            da, db, "yes" if agree else "no", da if agree else "",
            f"A: {norm(a.reason)} | B: {norm(b.reason)}" + (f" | {note}" if note else ""), " ".join(urls), gc,
            f"{norm(a.review_date)} {norm(a.initials)}", f"{norm(b.review_date)} {norm(b.initials)}", fam]
        if not agree or (pfa or pfb) and pfa != pfb:
            dis.append({"episode_id": e, "reviewer_A": da, "reviewer_B": db, "ground_A": ga, "ground_B": gb,
                        "proposed_family_A": pfa, "proposed_family_B": pfb,
                        "to_do": "settle together; write decision and a dated resolved_note in the merged sheet"})
    sheet.to_csv(out, index=False)
    dp = out.replace(".csv", "_disagreements.csv")
    pd.DataFrame(dis, columns=["episode_id", "reviewer_A", "reviewer_B", "ground_A", "ground_B", "proposed_family_A",
                               "proposed_family_B", "to_do"]).to_csv(dp, index=False)
    kept = (sheet.decision == "keep").sum()
    print(f"{len(sheet)} episodes merged: {int((sheet.agreement == 'yes').sum())} agreed ({kept} keep), "
          f"{len(dis)} to settle in {dp}. Kept episodes also need ground_consistent = yes (both reviewers).")


if __name__ == "__main__":
    main()
