# Superseded v15 target-only instrument audit outputs

These CSVs are preserved as historical development artifacts only. They used the v15 Method Name/name-substring
classification and audited target site-days, not the selected neighbor network. They are not valid v16.1 results
and must not be used for final robustness claims. Re-run `pilot/21_truth_instrument_audit.py` on every raw
2018-2025 AQS 88101 archive and a rebuilt private registry using the v16.1 EPA method-code map; the script stops
on unknown historical method codes. The 0.5 multiplier is an illustrative stress scenario, not a correction.
