"""v16 (Gemini audit): Cohen's kappa in 09_merge_reviews.py, checked against a hand calculation."""
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("merge", os.path.join(HERE, "..", "09_merge_reviews.py"))
merge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(merge)


def test_kappa_hand_example():
    # 10 episodes: A keeps 6, B keeps 5; they agree on 4 keeps and 3 excludes
    a = ["keep"] * 6 + ["exclude"] * 4
    b = ["keep"] * 4 + ["exclude"] * 2 + ["keep"] + ["exclude"] * 3
    k, po, pe = merge.cohen_kappa(a, b)
    assert math.isclose(po, 0.7) and math.isclose(pe, 0.6 * 0.5 + 0.4 * 0.5)
    assert math.isclose(k, (0.7 - 0.5) / 0.5)


def test_kappa_perfect_and_degenerate():
    assert merge.cohen_kappa(["keep", "exclude"], ["keep", "exclude"])[0] == 1.0
    assert math.isnan(merge.cohen_kappa(["keep", "keep"], ["keep", "keep"])[0])  # chance agreement is 1
    assert merge.decision_class("merge_with:E007") == "merge"
    assert merge.normalized_url("https://EPA.gov/air/1/") == "https://epa.gov/air/1"
    assert merge.normalized_url("https://epa.gov/air/1?utm_source=mail#top") == "https://epa.gov/air/1"
    assert merge.normalized_url("https://epa.gov/air/1?b=2&a=1") == "https://epa.gov/air/1?a=1&b=2"
    assert merge.normalized_url("ftp://epa.gov/file") is None
    assert merge.scope_errors("E007", "Southeast", "exclude", "exclude", "unclear", "unclear") == []
    assert len(merge.scope_errors("E007", "Southeast", "keep", "exclude", "yes", "unclear")) == 2
    assert merge.scope_errors("E001", "West", "keep", "exclude", "yes", "unclear") == []


def test_shared_source_url_canonicalizer_rejects_tracking_duplicates():
    from review_lib import canonical_http_url
    assert canonical_http_url("https://EPA.gov:443/air//1/?utm_source=x#top") == "https://epa.gov/air/1"
    assert canonical_http_url("https://epa.gov/air/1?b=2&a=1") == "https://epa.gov/air/1?a=1&b=2"
    assert canonical_http_url("javascript:alert(1)") is None
    assert canonical_http_url("https://user:pass@example.gov/source") is None
