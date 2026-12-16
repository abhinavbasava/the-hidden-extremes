"""Synthetic-only V2 fixture preparation. Never use with real review judgments."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from datetime import datetime, timezone

import pandas as pd


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(fx, episodes):
    """Construct complete synthetic review fields and actual Node locks."""
    fx, episodes = Path(fx), Path(episodes)
    bundle = fx / "v2_bundle"
    bundle.mkdir()
    shutil.copyfile(fx / "review_blank.csv", bundle / "roster.csv")
    blank = pd.read_csv(bundle / "roster.csv", dtype=str, keep_default_na=False)
    assert len(blank) == 27 and set(blank.region) == {"West"}, "unexpected legacy synthetic fixture"
    today = datetime.now(timezone.utc).date().isoformat()
    for who, initials in (("A", "AB"), ("B", "PS")):
        rows = []
        for r in blank.to_dict("records"):
            e = r["episode_id"]
            decision = {"E026": "exclude" if who == "A" else "keep",
                        "E027": "merge_with:E003"}.get(e, "keep")
            x = {k: r[k] for k in ("episode_id", "region", "states", "start", "end")}
            x.update(research_query="synthetic fixture only", independent_decision=decision,
                     reason=f"fixture reviewer {who}: {decision}", surface_smoke_evidence="yes",
                     alternative_sources_checked="synthetic fixture", proposed_family="" if decision == "exclude" else "R_" + ("E003" if e == "E027" else e),
                     review_date=today, initials=initials, boundary_request="none",
                     boundary_request_details="", family_link_basis="synthetic family",
                     family_uncertainty="fixture", evidence_status="supported",
                     prior_outcome_exposure_disclosed="synthetic", ai_assistance_disclosed="synthetic",
                     search_log="synthetic", competing_source_assessment="fixture", measurement_quality_notes="fixture")
            for k in ("ground_start_support", "ground_middle_support", "ground_end_support",
                      "geographic_edge_support", "transport_support"):
                x[k] = "supported"
            for j, kind in ((1, "surface"), (2, "transport")):
                for k, v in dict(url=f"https://example.org/{who}/fixture/{j}", title="synthetic",
                                 evidence_chain=f"{who}-chain-{j}", access_date=today, locator="synthetic",
                                 evidence_type=kind, date_and_location_match="synthetic",
                                 observation_scope="synthetic").items():
                    x[f"source_{j}_{k}"] = v
            rows.append(x)
        review = bundle / f"review_{who}.csv"
        pd.DataFrame(rows).to_csv(review, index=False)
        subprocess.run(["node", str(episodes / "review_packet/reduced_disclosure_v2/review_gate_cli.mjs"),
                        "lock", str(bundle / "roster.csv"), str(review), who, str(bundle / f"lock_{who}.json")],
                       check=True, timeout=30, capture_output=True, text=True)
    return bundle


def resolve(fx, bundle):
    """Resolve synthetic E026 only after actual merge, preserve raw merge output."""
    fx, bundle = Path(fx), Path(bundle)
    raw = pd.read_csv(fx / "merged.csv", dtype=str, keep_default_na=False)
    a = pd.read_csv(bundle / "review_A.csv", dtype=str, keep_default_na=False).set_index("episode_id")
    b = pd.read_csv(bundle / "review_B.csv", dtype=str, keep_default_na=False).set_index("episode_id")
    today = datetime.now(timezone.utc).date().isoformat()
    final = []
    for i, r in raw.iterrows():
        e = r.episode_id
        decision = "exclude" if e == "E026" else r.decision
        if not decision:
            raise ValueError("unexpected unresolved synthetic decision")
        family = "" if decision == "exclude" else a.loc[e, "proposed_family"]
        reason = "Synthetic family resolution: E026 excluded; E027 merges into E003; otherwise agreed"
        raw.loc[i, "decision"] = decision
        raw.loc[i, "resolved_note"] = today + " " + reason
        if family:
            raw.loc[i, "family_id"] = family
        final.append(dict(episode_id=e, final_decision=decision, final_family=family,
                          resolution_reason=reason, resolution_date=today,
                          reviewer_A_initials=a.loc[e, "initials"], reviewer_B_initials=b.loc[e, "initials"],
                          boundary_resolution="none"))
    raw.to_csv(fx / "review.csv", index=False)
    pd.DataFrame(final).to_csv(bundle / "resolution.csv", index=False)
    return raw


def pin(fx, bundle, merged):
    """Synthetic fixture only: production pins must come from independent custody."""
    fx, bundle, merged = Path(fx), Path(bundle), Path(merged)
    names = ("roster.csv", "review_A.csv", "review_B.csv", "lock_A.json", "lock_B.json", "resolution.csv")
    hashes = {n: sha(bundle / n) for n in names}
    hashes.update({"merged.csv": sha(merged), "candidates.csv": sha(fx / "candidates.csv")})
    trust = bundle / "trust.json"
    trust.write_text(json.dumps({"version": 1, "sha256": hashes}, indent=2) + "\n", encoding="utf-8")
    return ["--review-bundle", str(bundle), "--review-trust-sha256", sha(trust)]
