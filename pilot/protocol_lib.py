"""One frozen design configuration and the approval-record checks, shared by every stage. v12.

Why (ChatGPT v11 audit): the neighbor radius lived in four files (context_lib,
06_pilot_sample, validate_v5, the registry builder), so changing it in one place
silently left the others on the old rule; and the approval gate only read the
status line. Every stage now reads design_config.json through load_config(),
the freeze step records its SHA-256, and the generator and scorer refuse a
config that changed after the freeze.

parse_approval() reads the table in PROTOCOL_APPROVAL.md. check_approval()
fails closed: the status must be "approved", every row needs a frozen value and
a dated entry (YYYY-MM-DD) from BOTH partners, and rows that name a file hash or
a setting must match the files and settings actually being frozen.
"""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "design_config.json")
DATE = re.compile(r"\b20\d\d-[01]\d-[0-3]\d\b")
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")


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
        for who in ("abhinav", "pratyush"):
            if not DATE.search(r[who]):
                probs.append(f"row '{r['item'][:50]}' lacks a dated entry (YYYY-MM-DD) from {who.title()}")
    for prefix, needle in (expect or {}).items():
        hit = [r for r in rows if r["item"].startswith(prefix)]
        if not hit:
            probs.append(f"approval table has no row starting '{prefix}'")
        elif needle is not None and str(needle) not in hit[0]["frozen"]:
            probs.append(f"approval row '{prefix}' must contain {needle} (what is being frozen)")
    return probs
