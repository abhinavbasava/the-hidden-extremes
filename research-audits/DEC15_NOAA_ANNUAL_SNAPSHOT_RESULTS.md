# NOAA annual snapshot acceptance, Dec 15 2026 ET

Actual acquisition run 49701698642 completed success. Artifact 16954139943, 31,628,755 bytes: https://github.com/abhinavbasava/the-hidden-extremes/actions/runs/49701698642/artifacts/16954139943 . All five official annual bundles retrieved, bounded ZIP inventory/CRC checks passed. Source https://satepsanone.nesdis.noaa.gov/pub/FIRE/web/HMS/Smoke_Polygons/Shapefile/Annual_Bundles/ . New snapshot only; not original daily-file pin parity. Each annual bundle is one .shp/.shx/.dbf/.prj, not daily members. Original daily-file workflow unchanged; no candidate IDs, site-day outcomes, scoring key, reviewer decisions, or AI outputs accessed.

## Actual local schema audit
Downloaded exact artifact, verified SHA256 of each member against acquisition manifest, opened each annual ZIP using GeoPandas, parsed Start/End with %Y%j %H%M and UTC, inspected geometry and density. All files EPSG:4326, Satellite/Start/End/Density/geometry, all Polygon. No missing or unparseable start/end, reversed times, empty geometries, unrecognized density. Counts are polygon records, not independent fires or exposures.

| Year | Records | Light | Medium | Heavy | Cross UTC date | Zero duration | Invalid geometry | Distinct UTC start dates in year |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2021|27445|17979|5360|4106|4548|7059|1|365|
|2022|21768|13987|5295|2486|4329|2230|3|365|
|2023|20191|11871|5284|3036|4097|1349|3|364|
|2024|12527|8486|3008|1033|2894|941|4|366|
|2025|24238|15237|5997|3004|3176|188|7|365|
|Total|106169|67560|24944|13665|19044|11767|18|1825|

35 records have End outside bundle year (8 in 2022, 27 in 2025). All starts within bundle year. 17.94% cross UTC dates, 11.08% zero-duration (instantaneous image observations possible); do not discard all zero-duration records or treat polygon start/end as actual smoke residence. One fewer distinct UTC start date than calendar days in 2023; annual absence of starts does not establish a missing daily archive or no smoke. 18 invalid polygons: do not silently repair or delete without recording affected spatial intersections and prospective sensitivity. No real site overlay or annual/daily equivalence tested. Annual file timestamp cannot establish original daily-file membership for rollover observations.

Original SHA256 pins for new snapshot:
2021 f5526f3fe703d0d9f2c90139d46c9560b85b66a76b18bee667d754ec476cebaa
2022 9861aa1f003e4b2b45f414a7320e26352562c044ed82ee853b1a588381618869
2023 82ba53f45cc426845936c0a56b3cef4a6d7fc66fc76e5ec0648351a5911a799c
2024 8da3b235756f34a0492598e1ba578b6f5fb4fd6d59289df74f7ba8bd9d3e1a0b
2025 ef24aa9f38382a47c732c601ba6dbfbb61b8860b124ad13a295ef1a4b0155ab7

## Scientific implications and next actions
- NOAA official daily smoke product documentation https://www.ospo.noaa.gov/products/land/hms.html ; Liu HMS processing July 2026 correction https://github.com/tianjialiu/HMS-Smoke notes next-UTC-date timestamps relative to file date. A fixed local-standard 24h interval and image time are distinct from archive filename. Use half-open LST interval and include instantaneous observations at their timestamp in a prospective development-only sensitivity. Do not treat image coverage duration as surface residence.
- Registry 06 manifest binds site-days, candidate, episode map, reviews, output and review pins, but not the HMS archive bytes used in constructing its footprints. Context 07 writes source manifest for actual context files; need independently preserve exact consumed daily archive hash and date, cross-check shared source hashes across registry and context, before approving registry and sample. Original daily source bytes remain needed. Annual snapshot is useful as independent alternative evidence/temporal diagnostic, not silent replacement.
- Weather source: NOAA NCEI official service-change announcement https://www.nesdis.noaa.gov/news/service-location-change-integrated-surface-data-global-hourly directs ISD/ISD-Lite users to NODD; existing Context uses S3 annual files, station-history source at NCEI. Confirm exact current host and station-history bytes. Station selection requires coverage of full calendar year; this can omit stations active for the actual target date. Current weather completeness gate is >=18 temperature hours, not >=18 hours for every predictor; wind and precipitation availability must be separately reported. Year-end UTC spillover and local-standard offset must be checked. Do not change frozen weather logic without development-only sensitivity and partner approval. See NOAA ISD documentation https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database .
- Actual human training/adjudication remains the critical path. No model requests, no reviewed population or approved protocol. No new national podium artifacts. Preserve snapshot artifact before retention expiry; no raw archive added to Git. User can download artifact now. Main unchanged.
