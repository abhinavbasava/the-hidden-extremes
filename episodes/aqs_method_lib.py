"""Fail-closed PM2.5 AQS method-code classification.

The checked-in mapping is a dated snapshot of EPA's live criteria-method table.
Method Code, not a free-text Method Name substring, is the primary classifier.
Unknown codes stop the audit so the mapping can be reviewed and updated.
"""
from __future__ import annotations

import math
import os

import pandas as pd

EPA_METHODS_URL = "https://aqs.epa.gov/aqsweb/documents/codetables/methods_criteria.html"
EPA_METHODS_SNAPSHOT = "2026-12-01"
EPA_PARAMETER_CODE = 88101
ALLOWED_CLASSES = {"filter", "bam", "fdms", "t640", "optical_other"}
DEFAULT_MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aqs_88101_method_classes.csv")


def load_method_classes(path: str = DEFAULT_MAP) -> dict[int, str]:
    d = pd.read_csv(path, dtype={"method_code": str})
    required = {"parameter_code", "method_code", "instrument_class", "epa_analysis_description",
                "epa_method_type", "epa_source_url", "snapshot_date"}
    missing = required - set(d.columns)
    if missing:
        raise ValueError(f"method map is missing columns: {sorted(missing)}")
    params = pd.to_numeric(d.parameter_code, errors="coerce")
    if params.isna().any() or not params.eq(EPA_PARAMETER_CODE).all():
        raise ValueError(f"method map must contain only EPA parameter code {EPA_PARAMETER_CODE}")
    if set(d.snapshot_date.astype(str)) != {EPA_METHODS_SNAPSHOT}:
        raise ValueError(f"method map snapshot must be {EPA_METHODS_SNAPSHOT}")
    if set(d.epa_source_url.astype(str)) != {EPA_METHODS_URL}:
        raise ValueError("method map source URL does not match the official EPA criteria-method table")
    codes = pd.to_numeric(d.method_code, errors="coerce")
    if codes.isna().any() or (codes % 1 != 0).any():
        raise ValueError("method map contains a non-integer method code")
    if codes.duplicated().any():
        raise ValueError("method map contains duplicate method codes")
    unknown = set(d.instrument_class) - ALLOWED_CLASSES
    if unknown:
        raise ValueError(f"method map contains unsupported classes: {sorted(unknown)}")
    return {int(code): str(cls) for code, cls in zip(codes, d.instrument_class)}


def _parse_method_code(value) -> int:
    """Parse an integer AQS method code without truncating decimals or accepting booleans."""
    if isinstance(value, bool):
        raise ValueError(f"invalid or missing AQS Method Code: {value!r}")
    try:
        numeric = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"invalid or missing AQS Method Code: {value!r}") from None
    if not math.isfinite(numeric) or not numeric.is_integer():
        raise ValueError(f"invalid or non-integer AQS Method Code: {value!r}")
    return int(numeric)


def classify_method_code(code, method_classes: dict[int, str] | None = None) -> str:
    mapping = method_classes if method_classes is not None else load_method_classes()
    value = _parse_method_code(code)
    if value not in mapping:
        raise ValueError(f"unmapped AQS PM2.5 Method Code {value}; review against the current EPA table")
    return mapping[value]


def validate_method_codes(values, method_classes: dict[int, str] | None = None) -> None:
    mapping = method_classes if method_classes is not None else load_method_classes()
    seen = {_parse_method_code(value) for value in values}
    missing = sorted(seen - set(mapping))
    if missing:
        raise ValueError(f"unmapped AQS PM2.5 Method Code(s): {missing}; update the dated EPA method map before proceeding")


def load_method_types(path: str = DEFAULT_MAP) -> dict[int, str]:
    """Return EPA method types (FRM/FEM/etc.) from the same dated fail-closed map."""
    d = pd.read_csv(path, dtype={"method_code": str})
    required = {"parameter_code", "method_code", "epa_method_type", "snapshot_date", "epa_source_url"}
    missing = required - set(d.columns)
    if missing:
        raise ValueError(f"method map is missing columns: {sorted(missing)}")
    params = pd.to_numeric(d.parameter_code, errors="coerce")
    codes = pd.to_numeric(d.method_code, errors="coerce")
    if params.isna().any() or not params.eq(EPA_PARAMETER_CODE).all():
        raise ValueError(f"method map must contain only EPA parameter code {EPA_PARAMETER_CODE}")
    if codes.isna().any() or (codes % 1 != 0).any() or codes.duplicated().any():
        raise ValueError("method map contains invalid or duplicate method codes")
    if set(d.snapshot_date.astype(str)) != {EPA_METHODS_SNAPSHOT} or set(d.epa_source_url.astype(str)) != {EPA_METHODS_URL}:
        raise ValueError("method map snapshot/source does not match the frozen EPA table")
    return {int(code): str(method_type).strip().upper() for code, method_type in zip(codes, d.epa_method_type)}
