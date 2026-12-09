"""Substantive kappa excludes scope-only rows; exact merge targets remain visible."""
import os
import subprocess
import sys

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT = os.path.join(ROOT, "episodes", "09_merge_reviews.py")


def test_scope_exclusions_are_separate_from_west_kappa_and_merge_targets(tmp_path):
    sheet = pd.DataFrame([
        {"episode_id": "E001", "region": "West", "family_id": "F001"},
        {"episode_id": "E002", "region": "West", "family_id": "F002"},
        {"episode_id": "E003", "region": "Southeast", "family_id": "F003"},
    ])
    sheet_path = tmp_path / "review_sheet.csv"
    sheet.to_csv(sheet_path, index=False)
    decisions = {"E001": "keep", "E002": "merge_with:E001", "E003": "exclude"}
    for who, initials in (("A", "AB"), ("B", "PT")):
        rows = []
        for eid, decision in decisions.items():
            scope = eid == "E003"
            rows.append({
                "episode_id": eid, "independent_decision": decision, "reason": f"reviewer {who} reason",
                "source_1_url": "https://epa.gov/air/episode-a" if not scope else "",
                "source_2_url": "https://state.gov/air/episode-b" if not scope else "",
                "surface_smoke_evidence": "unclear" if scope else "yes",
                "alternative_sources_checked": "none found", "review_date": "2026-11-30", "initials": initials,
                "proposed_family": "",
            })
        pd.DataFrame(rows).to_csv(tmp_path / f"reviewer_{who}.csv", index=False)
    out = tmp_path / "merged.csv"
    subprocess.run([sys.executable, SCRIPT, str(sheet_path), str(tmp_path / "reviewer_A.csv"),
                    str(tmp_path / "reviewer_B.csv"), str(out)], check=True, cwd=tmp_path)
    agreement = pd.read_csv(tmp_path / "merged_agreement.csv")
    confusion = pd.read_csv(tmp_path / "merged_agreement_confusion.csv")
    decision = agreement[agreement.item == "decision category (keep / exclude / merge)"].iloc[0]
    scope = agreement[agreement.item == "scope decisions (expected both exclude)"].iloc[0]
    merge = agreement[agreement.item == "merge target agreement among both reviewers choosing merge"].iloc[0]
    assert decision.population == "West substantive candidates" and decision.episodes == 2
    assert scope.population == "non-West scope exclusions" and scope.episodes == 1 and scope.exact_agreement == 1
    assert merge.episodes == 1 and merge.exact_agreement == 1
    assert confusion[confusion.population == "West substantive candidates"].query("item.str.startswith('decision category')", engine="python")["count"].sum() == 2
