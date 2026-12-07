# Independent review packet (v13)

ChatGPT built these two files in its v12 audit (Nov 29, 2026). Claude checked
them against `episodes/review_sheet.csv`: same 56 episode IDs, same order, no
decision filled in, and the two files are identical before anyone starts.

| File | Who fills it |
|---|---|
| `primary_reviewer_A.csv` | Abhinav, alone |
| `primary_reviewer_B.csv` | Pratyush, alone |

## Rules

1. Each partner reviews all 56 candidates. Do not split them 28 and 28.
2. Do not open the other partner's file, and do not look at any AI output,
   until both files are finished.
3. Per row, fill: `independent_decision` (`keep`, `exclude` or
   `merge_with:E0NN`), `reason` (your own words), `source_1_url`,
   `source_2_url` (two distinct links you actually read for every West keep/merge), `surface_smoke_evidence`
   (`yes`, `no` or `unclear`), `alternative_sources_checked` (dust,
   prescribed fire, fireworks, industry, a faulty monitor), `proposed_family`
   (blank unless you think the family is wrong; say why in `reason`),
   `review_date` (YYYY-MM-DD) and `initials`.
4. `surface_smoke_evidence = yes` means ground monitors rose and fell with
   the plume at the peak, the start, the end and the far edges of the
   episode. A news story about one city does not confirm a seven-state family.
5. Lack of evidence is not evidence of absence. Mark `unclear` rather than
   guess. An episode can be kept only when BOTH partners answer `yes`.
6. Never change a decision after seeing AI results.

## What the leads are and are not

Seven rows carry a `source_lead`. They are starting points for a search,
not adjudications.

- Three of the seven leads (E007, E011, E021) point to **Southeast**
  episodes. The packet has four Southeast rows in all (`region` column). The
  registry builder keeps West episodes only, so none of the four enters the
  primary study. Both partners must mark these four `exclude`,
  `surface_smoke_evidence = unclear`, and write "outside the West primary
  population (not adjudicated)". These scope-only rows are reported separately
  and excluded from substantive Cohen's kappa; do not cite them as smoke findings.
- E001's lead is NOAA's national August 2021 summary: regional context only.
  It says nothing about individual monitors or the September dates.
- E028 (January 2025, Los Angeles) has the strongest lead: Schollaert et al.
  2025 (*Environ. Sci. Technol. Lett.*) plus the South Coast AQMD response page.

## Look-alikes to rule out (v16, after the Gemini audit)

Mark `surface_smoke_evidence = no` or `unclear`, and say why in `reason`, when the high readings fit one of these
better than smoke:
- **Winter inversion without a fire.** November-February readings that build over calm days in a valley, with no
  active fire upwind on the incident record. Plumes overhead do not make it smoke at the surface.
- **Dust.** High winds, a collocated PM10 reading several times the PM2.5 reading (dust is mostly coarse
  particles), or a dust advisory. Check the site's PM10 on AirData if it has one.
- **Fireworks or local burning.** July 4-5, New Year's Day, or one monitor spiking alone for a few hours.
- **One instrument only.** If the high reading comes from a single optical monitor (Teledyne T640/T640X) and a
  collocated filter or beta monitor disagrees, note it (see `portfolio/CASE_STUDY_VALIDATION.md`).

## Evidence tools and their limits (checked by Claude, Nov 29)

- EPA exceptional-events tools: the HYSPLIT trajectory layer covers
  2023-2025 only, so 2021-2022 episodes need other evidence.
- EPA PM2.5 tiering tool: a flagged record is a lead, not proof of smoke.
- EPA EMBER: modeled, not observed, and its published runs cover ozone
  (2021-2025). Do not cite it as PM2.5 evidence.
- Liu et al. (2024, *IJWF* 33(10), doi:10.1071/WF23148, "Is the smoke aloft?"): an
  overhead plume does not prove surface smoke, which is why rule 4 asks for ground
  readings. The same study found that HMS best matches surface smoke in the Pacific
  and Mountain regions when only Medium and Heavy plumes count, the rule this project
  uses.
- Optional extra surface evidence (v14): corrected PurpleAir sensor data on the
  AirNow Fire and Smoke Map. EPA's correction (Barkjohn et al. 2022) extends to
  extreme smoke. Sensors are not regulatory monitors: use them to confirm that
  smoke reached the ground, never as a reference value.

## After both files are done

```
cd episodes
python 09_merge_reviews.py review_sheet.csv review_packet/primary_reviewer_A.csv \
       review_packet/primary_reviewer_B.csv merged_review_sheet.csv
```

The merge refuses a missing row, a blank reason, an impossible date, the same
initials in both files, a non-West scope row not marked exclude/unclear, or a
West keep/merge without two distinct valid source URLs from each reviewer. It
writes `merged_review_sheet_disagreements.csv`, `<out>_agreement.csv` and
`<out>_agreement_confusion.csv`. Kappa is computed on West substantive rows
only; exact merge-target agreement is separate. Settle each disagreement
in writing: fill `decision` and a dated `resolved_note`. `06_build_registry.py`
rechecks both reviewers' two source URLs and `ground_consistent = yes` before
accepting a West keep/merge. URL validity does not prove source independence
or accuracy; each partner must read and judge the evidence.

The supplement (83 candidates, `supplement_review_sheet.csv`) follows the same
rules, but only if the team adopts it before the freeze.

## Status (Dec 7, 2026)

`primary_reviewer_A.csv` and `primary_reviewer_B.csv` are identical blank templates, as designed: each
partner fills only their own file, without opening the other until both are complete. Rows reviewed: 0 of 56
in each file. The four Southeast rows are scope exclusions and stay out of the substantive kappa.
