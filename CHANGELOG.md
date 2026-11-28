# Changelog

Each version replaces the previous one on `main`; tags keep every version.
Details live in `pilot/README.md` ("Changes from ...").

- **v10 (Nov 28, 2026), after the ChatGPT v9 audit.** EPA source data
  rebuilt without the original T640/T640X streams (method 236/238), one vote
  per instrument, QC count files; every dependent file rerun (pilot 39 of 50
  targets new, comparator, episodes 56 eligible / 27 families, plan). Q1 now
  needs the exact sign-flip test as well as the t interval. Q2 now uses a 98%
  studentized bootstrap: the corrected simulation (calibrated so the true gap
  sits at the bound) showed the v9 90% t rule falsely claiming equivalence in
  up to 18% of runs. Recovery matrix, self-hash and approval gate in the
  scorer; `PROTOCOL_APPROVAL.md`; instrument table with smoke-supported
  subsets; the v9 claim that 9 points is stricter than instrument
  disagreement withdrawn. Self-test 26/26.
- **v9 (Nov 26, 2026), after the ChatGPT v8 audit.** Instrument table
  corrected (raw and corrected T640X streams are one instrument: 12.6%, not
  8.9%); unit t interval chosen by a coverage simulation; scorer bound to the
  frozen plan (unit, method, guard, eligibility), full-precision verdicts,
  blank-unit and prompt/input hash refusals, discordance and zero-spread
  guard, leave-one-unit-out flag; IDW ceiling diagnostic; primary population
  proposal revised to West, adjudicated wildfire smoke, any month; repo-root
  files added.
- **v8 (Nov 26).** Primary population enforced; Q2 at 5 and 9 points;
  inference guard; comparator sensitivity script; raw EPA hashes.
- **v7 (Nov 25).** Bootstrap multiplicity fix; reworked comparator;
  analysis plan frozen.
- v3-v6: earlier pilot builds (superseded).
