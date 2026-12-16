# v19 design prototype: portfolio and poster (Dec 16, 2026)

**Status:** design prototype. Every number comes from 2018-2020 development data through
`src/make_design_figures.py` (`figures/figure_numbers.csv`). No AI output appears anywhere. Confirmatory
panels are drawn as hatched reserved frames and must stay empty until scoring. Text marked "Draft text ·
students rewrite" is a starting point only: TSA requires the students' own words.

## Files

| File | What it is |
|---|---|
| `build/Hidden_Extremes_Portfolio_v19_design_prototype.pdf` | 7 Letter pages: cover, contents, introduction, data dictionary, methods, development results, reserved confirmatory results |
| `build/Hidden_Extremes_Poster_v19_design_prototype.pdf` | One-page 20 x 11.25 in (16:9) poster for a laptop or tablet screen |
| `src/portfolio.html`, `src/poster.html`, `src/base.css` | Editable sources |
| `src/make_design_figures.py` | Figures A-C from `pilot/comparator_training.csv` and the restored site-day table |
| `src/render.py` | HTML to PDF with headless Chrome |
| `src/fonts/` | Source Serif 4, Inter, IBM Plex Mono with their SIL OFL licenses |
| `src/us-states.json` | State outlines (PublicaMundi MappingAPI, US Census-derived) |

Rebuild:

```
python design/v19/src/make_design_figures.py --site-days <site_days_2018_2020.csv.gz>
python design/v19/src/make_design_figures.py --site-days <...> --suffix _poster --font-scale 1.35
python design/v19/src/render.py
```

## Why this direction (v19.1)

The verified benchmark artifacts (2026 national Top-24 tourism portfolio, 2026 and 2025 Washington first
place) are word-processor documents on the TSA blue template with default fonts, default charts and
text-heavy three-column posters. v19.1 follows newsroom and journal graphics practice instead:

- Headlines state a finding in plain words; section labels are sentence case, black, unnumbered.
- Charts carry direct labels on the data ("Missed by IDW", "Flagged by IDW") in place of legends.
- One accent color, used only for hidden extremes.
- v19.1 removed what read as template output in v19: letterspaced capital kickers, "01 ·" numbering,
  oversized orange statistics, stamp boxes, hatched placeholders, an italic deck and a four-row impact grid.
- Text follows the stop-slop rules: active voice, no adverbs, no slogans, numbers with denominators.

Portfolio running heads show the planned page numbers; the draft skips the Purpose page, so the PDF's
physical page count runs one behind from Methods on.

## Checks done

- Fonts embedded (`pdffonts`); poster 1 page; portfolio 7 pages, Letter.
- Every page rendered and inspected for overflow and overlap; three layout fixes made.
- Numbers match `figures/fig2_hidden_extremes.png` (2,339 site-days, 120 hidden extremes, 397 misses).
- No team names, school or GitHub account appear (anonymity); the repository URL was removed from the
  poster for that reason.

## Open items

- Choose the official TSA poster template or this layout; the guide makes the template optional.
- Replace reserved frames with confirmatory figures after scoring; rewrite all draft text.
- Recheck any case-study inset against the method-code audit (`portfolio/POSTER_BLUEPRINT.md`).
  The largest hidden extreme, 295.2 ug/m3 (Mammoth Lakes, Oct 23, 2020), rests on a T640X whose collocated
  filter read much lower on smoky days; do not use it as the hero case.
