"""Shared review-source URL validation and canonicalization."""
from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def canonical_http_url(value: str) -> str | None:
    """Return a canonical HTTP(S) URL or None for malformed/non-web values.

    Tracking parameters and fragments are removed so URL variants of the same
    source cannot satisfy the two-distinct-sources requirement. Meaningful query
    parameters are retained and sorted.
    """
    u = str(value or "").strip()
    try:
        p = urlsplit(u)
        scheme = p.scheme.lower()
        host = (p.hostname or "").lower().rstrip(".")
        if scheme not in {"http", "https"} or not host or "." not in host or p.username or p.password:
            return None
        port = p.port
        netloc = host if port is None or (scheme, port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
        path = re.sub(r"/+", "/", p.path or "/").rstrip("/") or "/"
        tracking = {"fbclid", "gclid", "mc_cid", "mc_eid"}
        query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
                 if not k.lower().startswith("utm_") and k.lower() not in tracking]
        query.sort()
        return urlunsplit((scheme, netloc, path, urlencode(query, doseq=True), ""))
    except Exception:
        return None
