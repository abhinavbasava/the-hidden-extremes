"""v18: one parser and one repeat rule, shared by the scorer (10_score.py) and the theme-dataset
exporter (22_ai_dataset_summary.py), so the submitted AI dataset reproduces the analysis exactly.

Frozen rule (analysis plan, v9 onward): a target x condition estimate is AVAILABLE only when at least
two of the repeats parse to a finite, non-negative JSON number; its value is the MEDIAN of the valid
repeats (median of two = their mean). Zero or one valid repeat = unavailable (NaN).
"""
import json
import math
import re

import numpy as np

MIN_VALID_REPEATS = 2


def reparse(text):
    """The model's answer as a float, or None: a JSON object with a numeric pm25_ug_m3 >= 0."""
    try:
        v = json.loads(re.search(r"\{.*\}", str(text), re.S).group(0))["pm25_ug_m3"]
        if isinstance(v, bool) or not isinstance(v, (int, float)):  # v12: a JSON number, not true or "35"
            return None
        v = float(v)
        return v if math.isfinite(v) and v >= 0 else None
    except Exception:
        return None


def repeat_estimate(values):
    """Official site-day estimate from one target x condition's repeat answers (None/NaN = invalid)."""
    v = [float(x) for x in values if x is not None and np.isfinite(float(x))]
    return float(np.median(v)) if len(v) >= MIN_VALID_REPEATS else np.nan
