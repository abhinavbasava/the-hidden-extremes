"""One frozen design configuration and the approval-record checks, shared by every stage. v12.

Why (ChatGPT v11 audit): the neighbor radius lived in four files (context_lib,
06_pilot_sample, validate_v5, the registry builder), so changing it in one place
silently left the others on the old rule; and the approval gate only read the
status line. Every stage now reads design_config.json through load_config(),
the freeze step records its SHA-256, and the generator and scorer refuse a
config that changed after the freeze.

parse_approval() reads the table in PROTOCOL_APPROVAL.md. check_approval()
fails closed: the status must be "approved"; every row in REQUIRED_ROWS must
appear exactly once (v13); every row needs a frozen value and, from BOTH
partners, a real calendar date (not in the future) followed by initials, with
different initials (v13); and rows that name a file hash or a setting must match
the files and settings actually being frozen. A date and initials record
agreement inside the team's workflow; they are not authentication.
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "design_config.json")
DATE = re.compile(r"\b20\d\d-[01]\d-[0-3]\d\b")
SIGNED = re.compile(r"\b(20\d\d-\d\d-\d\d)\s*,?\s*([A-Za-z]{2,4})\b")
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
# v13 (ChatGPT v12 audit): the approval table must hold every one of these rows, once each
REQUIRED_ROWS = ["Design configuration", "Primary interpretation", "Primary population", "Analysis unit and weighting",
                 "Primary contrast and metric", "Q1 rule", "Q2", "Key secondary", "Guard", "Episode list",
                 "Localized-extremes supplement", "Sampling design", "Generation", "Budget", "Prompts",
                 "Comparator predictions", "Missing-output policy", "Secondary detection benchmark",
                 "Neighbor radius decision",
                 # v15 (ChatGPT v14 audit): decided before any AI output, so no one decides after seeing results
                 "Integrity rules"]


def signed(cell, today=None):
    """v13: a real calendar date, not in the future, followed by initials. Returns (ok, initials or reason)."""
    import datetime as _dt
    m = SIGNED.search(cell or "")
    if not m:
        return False, "needs 'YYYY-MM-DD INITIALS'"
    try:
        d = _dt.date.fromisoformat(m.group(1))
    except ValueError:
        return False, f"{m.group(1)} is not a real calendar date"
    if d > (today or _dt.date.today()):
        return False, f"{m.group(1)} is in the future"
    return True, m.group(2).upper()


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_config(path=CONFIG_PATH):
    c = json.load(open(path))
    need = ["neighbor_min_km", "neighbor_max_km", "neighbors_k", "min_neighbors", "footprint_km",
            "weather_max_km", "weather_min_hours", "usg_threshold", "confirmatory_years"]
    missing = [k for k in need if k not in c]
    if missing:
        raise ValueError(f"design_config.json lacks {missing}")
    if not (0 < c["neighbor_min_km"] < c["neighbor_max_km"]) or not (1 <= c["min_neighbors"] <= c["neighbors_k"]):
        raise ValueError("design_config.json has an impossible neighbor rule")
    return c


def config_sha(path=CONFIG_PATH):
    return sha(path)


def parse_approval(path):
    text = open(path).read()
    m = re.search(r"\*\*Status:\*\*\s*([^\n(]+)", text)
    status = m.group(1).strip().lower() if m else "unreadable"
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and line.strip().startswith("|") and not set(cells[0]) <= set("-: ") \
                and cells[0] != "Item":
            rows.append({"item": cells[0], "frozen": cells[1], "abhinav": cells[2], "pratyush": cells[3]})
    return status, rows


def check_approval(path, expect=None):
    """expect: {item prefix: required substring of the frozen value}. Returns a list of problems."""
    if not os.path.exists(path):
        return [f"{path} not found"]
    status, rows = parse_approval(path)
    probs = []
    if status != "approved":
        probs.append(f"approval status is {status!r}, not 'approved'")
    if not rows:
        probs.append("approval table not found")
    for r in rows:
        if not r["frozen"]:
            probs.append(f"row '{r['item'][:50]}' has no frozen value")
        inits = {}
        for who in ("abhinav", "pratyush"):
            ok, val = signed(r[who])
            if not ok:
                probs.append(f"row '{r['item'][:50]}': {who.title()} entry {val}")
            else:
                inits[who] = val
        if len(inits) == 2 and inits["abhinav"] == inits["pratyush"]:
            probs.append(f"row '{r['item'][:50]}': both entries carry the same initials")
    for prefix in REQUIRED_ROWS:  # v13: the complete roster, once each
        n = sum(r["item"].startswith(prefix) for r in rows)
        if n != 1:
            probs.append(f"approval table has {n} rows starting '{prefix}' (needs exactly 1)")
    for prefix, needle in (expect or {}).items():
        hit = [r for r in rows if r["item"].startswith(prefix)]
        if not hit:
            probs.append(f"approval table has no row starting '{prefix}'")
        elif needle is not None:
            needles = list(needle) if isinstance(needle, (list, tuple, set)) else [needle]
            for required in needles:
                if str(required) not in hit[0]["frozen"]:
                    probs.append(f"approval row '{prefix}' must contain {required} (what is being frozen)")
    return probs
