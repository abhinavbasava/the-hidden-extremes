# Authoritative primary-monitor and collocation input for the POC sensitivity

`10_reference_sensitivity.py --primary-periods <file.csv>` accepts a normalized, date-ranged metadata file. The template is `primary_monitor_periods_TEMPLATE.csv`.

Required columns:

- `site`: AQS site ID `SS-CCC-NNNN` (zero-padded)
- `parameter_code`: `88101` for PM2.5 local conditions
- `primary_poc`: the POC designated primary for NAAQS purposes during the period
- `collocated_pocs`: semicolon-separated POCs explicitly documented as collocated with that primary during the same period; blank means none documented
- `begin_date`: inclusive `YYYY-MM-DD`
- `end_date`: inclusive `YYYY-MM-DD`; blank means open-ended
- `primary_source`: reference to the AQS Primary Monitor Periods record or approved annual network plan supporting the primary designation
- `collocation_source`: reference to AQS QA-collocation/site metadata or another authoritative record supporting the listed collocated POCs; required when `collocated_pocs` is non-empty

**Do not infer primary status from the lowest POC, POC 1, a current-only monitor flag, or the POC roster observed on a particular day.** EPA defines POC as an identifier that distinguishes monitor series. AQS `Primary Indicator` in the monitor profile is set for a NAAQS primary **or QA primary** monitor, so it is not a historical, date-ranged substitute for the NAAQS Primary Monitor Periods record.

The sensitivity applies the designated primary POC when it has a valid retained daily value. If it does not, the script averages only valid POC-day values explicitly listed as collocated for that active period. It never borrows from an arbitrary other POC at the same site. If neither the primary nor a documented collocated POC has a valid value that day, the sensitivity remains missing and reports the coverage loss. The code requires FRM/FEM/ARM method types for the candidate POC-day data. This method-type check is necessary but does not independently certify all regulatory suitability, completeness, exceptional-event, or network-plan requirements.

The primary-monitor period and collocation relationships must be authoritative and date-valid. Do not populate this file from memory or infer collocation solely because two POCs share an AQS site ID. Where the source does not establish a collocated relationship, leave `collocated_pocs` blank. The script requires exactly one active primary period for every site/date; gaps or overlaps stop the analysis.

**Interpretation boundary:** this is an Appendix N-inspired sensitivity on the project's filtered POC-day inputs, not an EPA-certified combined site data record or NAAQS design-value calculation. It does not reproduce all regulatory data handling, completeness, exceptional-event, and certification rules. The primary study reference remains the prespecified median of retained POC-day medians unless the team approves a protocol change before any confirmatory AI output.

Official references:

- [EPA AQS Data Dictionary: POC and Primary Monitor POC](https://aqs.epa.gov/aqsweb/documents/AQS_Data_Dictionary.html)
- [EPA AQS Primary Monitor Period transaction](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Primary%20Monitor%20Period.html)
- [EPA AQS API documentation: monitor profile Primary Indicator](https://aqs.epa.gov/aqsweb/documents/ramltohtml.html)
- [40 CFR Part 50, Appendix N](https://www.govinfo.gov/content/pkg/CFR-2025-title40-vol2/xhtml/CFR-2025-title40-vol2-part50-appN.html)

## Dec 15 proposed correction to current-flag sensitivity
The AirData current-flag helper is a historical extrapolation, not an authoritative dated source. It now leaves collocation fields blank rather than inferring eligibility from same-site POC presence. Run only with `--partial-primary-coverage`; the sensitivity refuses a labeled approximation without that option, or a labeled approximation carrying inferred collocation. This separate branch change requires full regression review. See `../research-audits/DEC15_MEASUREMENT_ACCEPTANCE_AUDIT.md`.
