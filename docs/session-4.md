# Session 4 · Does downscaling improve ecological exposure estimates?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

[Report](../reports/highres_report_session4_v1_2026-12-22.pdf) · [Interim report](../reports/highres_report_session4-interim_v1_2026-12-20.pdf) · [Results and maps](../results/session-4/) · [Balanced scale tests](../results/session-4/balanced.csv) · [Official KNMI sample](../results/session-4/knmi-panel-1990-1994.csv)

**Complete since 22 December 2026.** Stations are the main reference. The official KNMI maps, with 43,828 daily files, are a second check. No protocol was written before this session, so its results are exploratory. Interpretations are proposed until the maintainer has discussed them.

## Official KNMI maps

**How often CHELSA is closer than bilinear ERA5, 1990–2019** ([all measures](../results/session-4/check-2016.csv)).

| Yearly measure | Share of cells | Average error, CHELSA / ERA5 |
|---|---|---|
| Rain | 98% | 29.2 / 60.8 mm |
| Wettest five days | 96% | 10.5 / 14.1 mm |
| Wettest day | 83% | 9.5 / 10.6 mm |
| Frost-free period | 74% | 29.9 / 31.4 days |
| Days of at least 25 °C | 74% | 7.7 / 8.0 days |
| Longest dry spell | 66% | 3.6 / 3.9 days |
| Average temperature | 39% | 0.17 / 0.16 °C |
| Frost days | 36% | 10.8 / 10.6 days |

For the coldest night CHELSA is closer nowhere, because of a faulty night in March 2007 ([Session 2](session-2.md)). At stations its error falls from 4.30 to 2.86 °C without that year, against 2.87 °C for ERA5. On the maps, CHELSA is then closer in 61% of cells.

**What an observed 1 km grid changes by itself** ([all measures](../results/session-17/dutch-gridding.csv)). At the same 25 stations and years, without 2016, the map minus the station is a rough guide to the effect of gridding.

| Yearly average | Station | KNMI map | CHELSA | Share of CHELSA's error also in the map |
|---|---|---|---|---|
| Rain (mm) | 804 | 856 | 855 | 103% |
| Days with at least 1 mm | 130.3 | 136.7 | 163.0 | 20% |
| Dry spells of 14 days or more | 2.83 | 2.67 | 1.91 | 17% |
| Longest dry spell (days) | 21.6 | 21.4 | 18.8 | 8% |
| Wettest day (mm) | 36.1 | 35.5 | 26.4 | 6% |
| Days of at least 25 °C | 26.9 | 25.9 | 17.2 | 10% |

The temperature maps are made from these same stations, so they stay close to them. The effect between stations is probably larger. The rain map uses other gauges and another rain day, so its extra 52 mm is not gridding alone. Its cause was not tested, and CHELSA may be adjusted to some of the same gauges.

**Checks.** One year recalculated from the raw files at 29 stations agrees within one day for warm and frost days and 5 mm for rain ([table](../results/session-4/check-raw.csv)). Leaving out 2016 hardly changes the comparison.

## What changes an ecological interpretation?

A study of spring growth might use the interval between the last spring air frost and the first autumn air frost to estimate the time available for development. Both products extend this interval by about a month relative to stations. The smaller of two errors can still change the ecological conclusion.

- Across 25 stations the median bias in frost-free duration was +31.3 days in CHELSA and +33.4 days in bilinear ERA5. The corresponding median correlations over years were 0.40 and 0.38. CHELSA’s median bias remained +31.1 days when omitting 2007 (24 eligible stations). Last frost was about 15 days early in CHELSA.
- Mean temperature showed little separation. The station-average reduction in annual mean absolute error was +0.001 °C with a joint 95% interval of −0.009 to +0.011 °C. For GDD5 it was −0.26 °C days (−3.28 to +2.64). Across spring, summer, autumn, winter and April–September, all GDD5 intervals included zero.
- For precipitation, median station RMSE fell from 89.64 to 69.24 mm per year. Median absolute error in interannual SD fell from 13.53 to 8.17 mm, and in detrended SD from 11.95 to 8.22 mm. The median absolute CV error fell from 2.22 to 1.77 percentage points.
- The average annual precipitation MAE reduction over 29 stations was 30.66 mm (12.69–50.57). Wettest five-day totals improved by 3.23 mm (2.08–4.36). For longest dry spell the estimated gain was 0.36 days (−0.21 to +1.00). The difference of median errors and the mean of paired differences answer different questions.
- In the [balanced comparison](../results/session-4/balanced.csv), 27 precipitation stations had adequate support at every scale. The mean gain was 25.38 mm at the containing pixel, 24.84 mm at 1 km, 25.26 mm at 5 km and 17.94 mm at 25 km. Intervals overlap substantially. Two other stations had no land-pixel centre in their 1 km square. No optimum resolution follows from these results. [Session 3](session-3.md) shows that the products also miss much of the variation between nearby gauges.

All are climate diagnostics. No plant performance or animal response was observed here.

## Three different observation comparisons

1. **Point measurements.** KNMI [automatic stations](https://www.knmi.nl/nederland-nu/klimatologie/daggegevens) supply all four weather variables. Native ERA5 is the nearest quarter-degree grid point at the station. Bilinear ERA5 and CHELSA use the containing CHELSA land pixel. Selection requires 20 complete matched years per metric, location and analysis. We retain the minimum in the sensitivity run, which can change the station set. Full station results are in the four `stations-*.csv` files.
2. **Official KNMI products.** We retrieved all four products for 20 dates, the 15th of January, April, July and October in 1990–1994. Across these dates, daily spatial MAE for CHELSA versus bilinear ERA5 was 0.364 vs 0.358 °C for mean temperature, 1.252 vs 1.240 °C for minima, 0.896 vs 0.902 °C for maxima and 1.486 vs 1.687 mm for rain. Nearest and bilinear sampling of the Dutch grid gave similar results. This small systematic sample only checks the workflow. See also the [1 July 2015 mean-temperature example](../results/session-4/pilot.csv) and [geographic associations](../results/session-4/geography.csv).
3. **Exploratory daily station interpolation.** Before the full archive arrived we built a separate surface from KNMI automatic temperatures and [manual precipitation gauges](https://www.knmi.nl/nederland-nu/klimatologie/monv/reeksen). For each year and variable take up to 12 nearest sites with data that year within 110 km. Weight by inverse squared distance floored at 0.1 km and renormalise over daily available readings. This calculation differs from KNMI’s temperature block interpolation and precipitation kriging. It shares station inputs, smooths extremes and can displace threshold dates. Files prefixed `idw-` and the interim maps refer exclusively to this exploratory surface. They cannot establish accuracy at unsampled locations. Relative to this surface CHELSA reduced annual MAE at 38.4% of cells for mean temperature and 98.6% for precipitation. Treat these fractions as sensitive to reference construction.

## Methods and uncertainty

The [data catalogue](session-3-extension.md) links KNMI Tg1 v5, Tn1 v2, Tx1 v2 and Rd1 v5. Credit KNMI under CC BY 4.0. All coordinates transform into Dutch RD New (EPSG:28992) before interpolation. Sample predictions at CHELSA centres. The official sample uses nearest (order 0) and bilinear (order 1) interpolation. Manual and Rd1 precipitation days start at 08 UTC. We shift the manual end date back one day and take the first date in the Rd1 filename. ERA5 uses midnight UTC and CHELSA published dates. Mixing windows can affect extremes and dry spells. See the [earlier alignment tests](session-3.md).

Use [Session 3 definitions](session-3-extension.md) for all historical variables. GDD5 sums daily mean temperature above 5 °C after subtracting the threshold, with zero contribution from cooler days. Frost-free duration counts days strictly between the last subzero minimum in January–June and first in July–December. Require both events and a complete record. Missing dates are censored and excluded, never replaced with year boundaries. Last frost is recorded relative to 1 March. Threshold dates and duration are annual only.

Winter uses previous December and current January–February, yielding 29 winters. MAM, JJA, SON and April–September each have 30 seasons. Window boundaries break spells. Omitting calendar 2007 removes winters ending in 2007 and 2008. SD uses n−1 degrees of freedom, linear-trend residual SD uses n−2. CV is 100 SD / mean for precipitation totals. Correlation is Pearson’s r and is undefined for constant series.

For a statistic S, added value is |S(ERA5) − S(reference)| − |S(CHELSA) − S(reference)|. Positive favours CHELSA. For MAE take the average of paired absolute-error differences over years within each site, then average sites equally. Resample three-year circular blocks on the 30-year calendar, retaining matched observations, with 1,000 draws. Joint intervals additionally resample occupied 50 km RD squares with replacement. These exploratory percentile intervals describe sampling variation. They exclude reference construction uncertainty and have no multiplicity correction.

Aggregate annual or seasonal metrics after computing them daily. Group centres by RD squares aligned to coordinate zero and weight by cosine of latitude. Values at width 0 refer to the original pixel. The station curves hold years and sites fixed across all widths. The supplementary `scale-*.csv` tables use available sites per scale and include the unchanged nearest-native baseline. Each model row repeats the same paired CHELSA versus bilinear gain. Grid spatial SD describes dispersion across long-term cell means. Temporal SD describes year-to-year variation within cells. Neither the scale curves nor the interpolation create new local observations.

The annual added-value GeoTIFF bands give gains for mean, SD, residual SD and MAE, then paired years and, for precipitation totals, CV. Require 20 paired years. The 2015 sample instead holds KNMI, CHELSA, bilinear ERA5 and the daily absolute-error gain. Geographic correlations use Spearman ranks against sampled [surface elevation](../results/session-3/grid/README.md), coastline distance, elevation SD in a 5 × 9 pixel window and distance to the nearest inventory site. Inventory distances do not account for daily outages. The July example uses the station locations recorded in the file. Interpret spatial associations descriptively.

## Reproduction and completion

With Sessions 1–3 cached, run the following modules from the project root.

```sh
python -m src.highres_variability.exposure
python -m src.highres_variability.scale
python -m src.highres_variability.balanced
python -m src.highres_variability.station_surface
python -m src.highres_variability.added_value idw
python -m src.highres_variability.session_four_report idw
python -m src.highres_variability.session_four_check
python -m src.highres_variability.seventeen_reference
python -m src.highres_variability.session_four_report knmi
```

The [download module](../src/highres_variability/knmi_grids.py) accepts KNMI_API_KEY. It starts with quarterly dates then fills remaining days. The [registered Open Data API](https://developer.dataplatform.knmi.nl/open-data-api) allows 1,000 requests per hour. The complete baseline requires 43,828 files. Each download checks the date, grid spacing, shape and presence of predictions before atomic replacement. Raw files and credentials stay outside Git. The installed user service `highres-knmi-archive` uses an encrypted systemd credential and resumes after restart. [Its completion routine](../src/highres_variability/finish_four.py) checks the expected archive, processes complete years, generates separate `knmi-` comparisons and produces the official report locally. Publication follows review. The quarterly diagnostic can be reproduced with `python -m src.highres_variability.knmi_panel` once the first 80 files are present.

## Extension to mountainous regions

Use a foothill-to-Alpine transect as the next design candidate. Select regions by station coverage before inspecting product skill. Require matched records spanning valley floors, slopes and ridges, including pairs in the same ERA5 cell. Compare sites at similar elevations across contrasting relief, then sites within a watershed at different elevations. Record station elevation and grid elevation separately. Hold out entire watersheds, test winter inversions and seasonal snow influences, and retain the Netherlands as a low-relief comparison. Prioritise frost timing, GDD5 and wettest five-day precipitation before adding metrics. No mountain-region results are claimed here.

## Archive recovery and memory limits

On 20 December 2026 the Tg1 request for 15 January 2018 returned HTTP 404. The dataset version and filename revision can differ. The KNMI catalogue contained revision 0006 for that interval. The downloader now caches paginated file listings, prefers the original revision when available and otherwise selects the highest listed revision for the exact product and start/end timestamps. It refreshes the listing on a 404 and preserves the actual filename. A missing interval still blocks completion. All 43,828 intervals matched the catalogue. This check establishes availability only. NetCDF validation follows each download.

The user service starts throttling at 1 GiB, caps memory at 1.5 GiB and limits swap to 128 MiB. Before each new transfer it waits for 1 GiB of available host RAM. Before gridding a year or comparing a metric it waits for 2 GiB. It checks again every 30 seconds. Monitor with `systemctl --user show highres-knmi-archive -p MemoryCurrent -p MemoryPeak -p NRestarts`. These limits apply to this service only.
