# Session 3 extension · Daily ERA5 on the CHELSA grid

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

[Illustrated report](../reports/highres_report_session3-extension_v1_2026-12-20.pdf) · [Pixel summaries](../results/session-3/grid/summary.csv) · [GeoTIFFs](../results/session-3/grid/layers) · [Station results](../results/session-3/grid/station_summary.csv) · [Pair results](../results/session-3/grid/pair_summary.csv)

## What changes at the same locations?

For 1990–2019 we compared CHELSA v2.1 with daily ERA5 at the centres of 66,509 Dutch land cells. Differences below are CHELSA minus ERA5. Each cell has equal weight. These are medians of local differences, so subtracting the two national medians can give a different result.

| Annual quantity | Difference in long-term mean | Difference in interannual SD |
|---|---:|---:|
| Mean air temperature | +0.001 °C | +0.001 °C |
| Coldest night | −0.703 °C | +1.203 °C |
| Coldest night excluding 2007 | −0.045 °C | +0.014 °C |
| Hottest day | +0.061 °C | +0.009 °C |
| Frost days | −0.23 days | −0.14 days |
| Days above 25 °C | +0.27 days | +0.06 days |
| Last frost through June | +0.97 days | −1.33 days |
| Annual precipitation | +5.72 mm | +7.64 mm |
| Wettest day | +1.53 mm | +0.62 mm |
| Wettest five days | +4.09 mm | +1.89 mm |
| Longest dry spell | +0.63 days | +0.78 days |

**Temperature.** The median absolute difference in long-term mean temperature was 0.018 °C. Higher terrain generally had cooler CHELSA estimates relative to ERA5. After subtracting each nearest ERA5 cell’s mean from both elevation and the temperature difference, the Spearman correlation was −0.71. The corresponding correlation with coast distance was +0.04. A strong spatial association can accompany small differences in degrees.

**Frost.** The [Session 2 checks](session-2.md) identified anomalous temperature fields including 9 March 2007. Omitting all of 2007 from both grids reduced the median shift in last frost to +0.10 days and its SD difference to approximately zero. Other flagged dates remain. Retain the published series and show the exclusion alongside it. Air frost alone cannot establish damage to plants or food availability.

**Rain.** The middle 90% of annual precipitation differences ranged from −89.75 to +53.08 mm. Within 20 km of the coast the median was −3.75 mm, farther inland +7.68 mm. Median CV increased by 0.845 percentage points. Neither this pattern nor the temperature associations isolate an algorithmic effect. Corrections, time windows, input differences and product errors also contribute.

## What do observations support?

At 29 automatic stations the median annual precipitation RMSE was 69.24 mm for CHELSA and 89.64 mm for interpolated ERA5 at pixel centres. At 31 stations mean temperature RMSE was 0.189 and 0.183 °C respectively. See [individual stations](../results/session-3/grid/stations.csv). Each station needs at least 20 matched years.

Across 375 same-cell manual gauge pairs, annual rainfall contrast RMSE was 62.83 mm for CHELSA, 69.75 mm for ERA5 at pixel centres and 69.76 mm for ERA5 at station coordinates. The gain against pixel-centre ERA5 was 6.92 mm (95% bootstrap interval 2.36–11.41 mm resampling years and ERA5 cells). The zero-contrast baseline scored 65.22 mm. Average interannual SD of contrasts was 53.64 mm observed, 17.56 mm in CHELSA and 9.82 mm in pixel-centre ERA5. Even the better product substantially understates how differently nearby sites experience wet and dry years.

For longest dry spell the corresponding CHELSA and pixel-centre errors were 4.45 and 4.38 days. The gain interval spans zero (−0.25 to +0.11 days). Only six gauge pairs are within 5 km. No eligible automatic pair shares a coarse cell. Evidence for rainfall at these separations cannot establish temperature skill or accuracy at 1 km.

We reused [Session 3 pair selection and weighting](session-3.md). Manual gauges cover 08–08 UTC assigned to the start date. Both bilinear ERA5 comparisons here use midnight UTC, while the original gauge analysis aligned ERA5 to 08 UTC. Nearest ERA5 gives zero difference for the same-cell gauges either way. CHELSA retains published dates. Automatic comparisons use shared available years, including both ERA5 sampling locations.

## Methods and files

After preparing the [Session 2 inputs](session-2.md) and [Session 3 network](session-3.md), run from the repository root in order.

```sh
python -m src.highres_variability.grid_daily
python -m src.highres_variability.grid_terrain
python -m src.highres_variability.grid_comparison
python -m src.highres_variability.grid_report
```

Aggregate ERA5 on the native 0.25° grid to UTC daily means, minima, maxima and precipitation totals, then bilinearly interpolate each day to CHELSA centres before counting thresholds or finding extremes. The 30 arc-second grid is approximately 0.93 km north–south and 0.57 km east–west at 52°N. Interpolation adds no independent weather observations. The local daily cache stores float32 values in row-major land-mask order. Annual calculations use the interpolated values before cache rounding.

Annual summaries require complete days. Dry days have less than 1 mm and spells and five-day windows stay within calendar years. For last frost use the final January–June minimum below 0 °C relative to 1 March. Years without frost in either series are omitted from both date estimates. Use at least 20 paired years per cell, sample SD and precipitation CV of 100 × SD / mean.

The 29 climate files contain three bands in order, CHELSA, interpolated ERA5 and their difference. An SD suffix denotes interannual SD. The sensitivity layers exclude 2007. Three companion files give last-frost support (both, CHELSA only, ERA5 only), [Copernicus GLO-90 surface elevation](../results/session-3/grid/README.md) sampled at the centre, and approximate Natural Earth coastline distance in kilometres. Surface elevation can include buildings and trees. Spatial correlations describe patterns among dependent cells.

## KNMI’s historical 1 km grids

KNMI provides all four daily fields for our baseline. The official catalogues describe the methods and coverage.

| Field | Dataset | First year | Method |
|---|---|---:|---|
| Mean temperature | [Tg1 v5](https://dataplatform.knmi.nl/dataset/tg1-5) | 1961 | Inverse distance weighting |
| Minimum temperature | [Tn1 v2](https://dataplatform.knmi.nl/dataset/tn1-2) | 1961 | Inverse distance weighting |
| Maximum temperature | [Tx1 v2](https://dataplatform.knmi.nl/dataset/tx1-2) | 1961 | Inverse distance weighting |
| Precipitation | [Rd1 v5](https://dataplatform.knmi.nl/dataset/rd1-5) | 1951 | Ordinary kriging after square-root transformation |

I verified the KNMI Tg1 NetCDF for 1 July 2015. The prediction surface has 350 rows and 300 columns, with 1,000 m spacing along both Dutch RD axes. It covers midnight to midnight UTC. Temperature interpolation uses a 20 km block, power 2 and a 110 km search radius. A station and its grid estimate may differ. Rd1 uses roughly 300 volunteer gauges with the 08 UTC reporting convention above. See [KNMI technical report 346](https://cdn.knmi.nl/knmi/pdf/bibliotheek/knmipubTR/TR346.pdf) for grid interpretation. The [crowd-enhanced product](https://dataplatform.knmi.nl/dataset/crowd-enhanced-gridded-observations-1km-2-0) starts in 2016 and cannot cover the full baseline.

The shared [KNMI API](https://developer.dataplatform.knmi.nl/open-data-api) returned HTTP 429 on further sample requests. Only Tg1 was inspected locally. No KNMI interpolated fields enter the reported scores. For a sensitivity analysis, transform CHELSA centres into RD New (EPSG:28992), compare daily predictions with matched time windows and masks, and repeat on the native KNMI grid to assess resampling effects. These fields share the station observations used above. Independent evaluation would require withheld observations or a separate network.
