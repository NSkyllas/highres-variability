# Session 9 · What does daily downscaling add beyond the local climatology?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Illustrated report](../reports/highres_report_session9_v1_2026-12-21.pdf) · [Station maps](../results/session-9/added-value.png) · [Scores](../results/session-9/scores.csv) · [All tables](../results/session-9/)

**For annual temperature, a fixed monthly adjustment to ERA5 captured most of CHELSA’s improvement at the Swiss stations. For annual precipitation, daily CHELSA added measurable value in all three Swiss elevation bands.** Daily rainfall was still too widespread, too frequent and too weak at middle elevations. The choice of climate statistic matters as much as the grid spacing.

## What did we compare?

For each station and calendar month we calculated the 1990–1999 difference between CHELSA and bilinear ERA5 temperature averages, separately for mean, minimum and maximum. We added that fixed offset to each ERA5 day in 2000–2019. For precipitation we multiplied by the ratio of the two training means. This benchmark uses CHELSA’s local climatology and preserves ERA5 timing. It uses no station measurements for calibration. It cannot be used to claim independent validation of CHELSA’s own training, and separate temperature offsets need not preserve physical ordering.

We compared direct observations, nearest native ERA5 for annual means and totals, bilinear ERA5, the fixed correction and daily CHELSA. We used the [Session 8](session-8.md) station panels and forecast-interval extrema. The ERA5 fields are parent comparators. Differences also reflect grid support, daily windows, precipitation adjustments and archive versions. We cannot assign every discrepancy to one algorithm. [Session 8 extension](session-8-extension.md) covers WorldClim and TerraClimate on monthly support.

### Swiss stations at 500–999 m

Mean absolute error across 19 stations, each weighted equally. SD error is the absolute difference in interannual SD at each station, averaged across stations.

| Measure | Nearest ERA5 | Bilinear ERA5 | Fixed | CHELSA |
|---|---:|---:|---:|---:|
| Annual temperature (°C) | 3.01 | 2.97 | 0.58 | 0.64 |
| Temperature SD (°C) | 0.065 | 0.065 | 0.065 | 0.187 |
| Annual precipitation (mm) | 392 | 437 | 150 | 123 |
| Precipitation SD (mm) | 16.5 | 17.5 | 35.3 | 11.2 |

- **Annual temperature.** CHELSA’s gain over the fixed method was −0.062 °C (95% interval −0.203 to +0.001). For SD it was −0.122 °C (−0.312 to +0.003). Both intervals include zero. Temperature gains over bilinear ERA5 were largest where coarse elevation differed substantially from station height.
- **Timing and extremes.** The date of 250 degree-days above 5 °C had errors of 5.14 days with the fixed method and 5.19 with CHELSA. The annual coldest night favoured the fixed method by 0.45 °C. For the wettest day CHELSA improved on the fixed method by 1.34 mm but lost to bilinear ERA5 by 4.14 mm. These are exploratory comparisons across many metrics.
- **Annual precipitation.** CHELSA reduced annual error by 27.5 mm (15.9–41.0) and SD error by 24.1 mm (7.1–37.7) relative to the fixed baseline. Annual error also fell by 30.6 mm below 500 m and 32.8 mm at 1,000 m or above. The corresponding Dutch gain was 6.2 mm (−11.1 to +18.7). Dutch annual temperature error differed by less than 0.001 °C.
- **Sensitivity.** Training on 1995–1999 instead gave a 22.0 mm precipitation gain at middle elevations. Excluding 2007 from evaluation gave 26.9 mm. With nine-point Swiss sampling across 5, 10 and 25 km footprints, annual precipitation gains stayed positive, but the SD gain changed sign at 10 and 25 km. The map shows only stations because accurate local error needs a reference. [Support and period checks](../results/session-9/sensitivity.csv) · [Terrain and elevation mismatch](../results/session-9/elevation.csv)

## Which component differs?

For 1990–2019 we used common complete 365-day years, dropping leap days for decomposition and synchrony only. We calculated the local mean, a centred 31-day circular smooth of the day-of-year climatology, the annual departure from the mean and the residual after subtracting all three. This reconstructs the series exactly. Smoothed components need not be orthogonal, so their variances need not add. For precipitation the decomposition uses mm per day, with separate frequency and conditional intensity at ≥1 mm.

At Swiss middle elevations, mean station temperature SD across years was 0.605 °C and CHELSA gave 0.752 °C. Within-year residual SD averaged 3.51 °C in both, yet the site-level absolute error averaged 0.32 °C. Rain occurred on 35.1% of days at stations and 51.1% in CHELSA. Average wet-day amounts were 9.40 and 6.75 mm respectively. [Component table](../results/session-9/components.csv)

## How far does the same weather extend?

We compared CHELSA, ERA5, ERA5-Land, AgERA5 and E-OBS against the two station networks. For each within-country pair, require at least 20 shared complete years across all series. Correlate daily departures from the smoothed seasonal cycle, retaining interannual changes, and separately annual temperature means or precipitation totals. Also calculate the SD of the pair difference and RMSE of its centred anomalies. Group approximate distances into half-open 0–10, 10–25, 25–50, 50–100 and 100–200 km classes.

Across 332 Swiss pairs at 25–50 km, median daily precipitation correlation was 0.740 observed, 0.927 CHELSA, 0.930 ERA5, 0.914 ERA5-Land, 0.911 AgERA5 and 0.871 E-OBS. The SD of daily differences was 5.28 mm observed and 2.76 mm in CHELSA. A large part of the excess synchrony was already present in ERA5. The shared input limits attribution.

At the same distance, annual temperature correlations were lower when stations differed by at least 500 m and their mean terrain SD within 5 km was at least 200 m (median 0.873 versus 0.962 below both cutoffs). These groups differ in several ways. Pairs share stations and the very shortest distance bins are sparse, especially in the Netherlands. Treat curves and terrain strata as descriptive. [Synchrony](../results/session-9/synchrony.csv) · [Terrain](../results/session-9/terrain.csv) · [Pairs](../results/session-9/pairs.csv)

## Additional daily products

[January and July comparisons](../results/session-9/windows.csv) cover 1990, 2000 and 2010, a total of 186 dates. Each month requires at least 25 matched days in each of the three years. Station-months have equal weight. This seasonal sample cannot support a long-term variability ranking.

- [CERRA](https://cds.climate.copernicus.eu/datasets/reanalysis-cerra-single-levels) is a regional atmospheric reanalysis. We averaged eight three-hourly analyses per UTC day. At the 19 middle-elevation stations, January and July temperature MAEs were 1.83 and 1.95 °C versus 1.58 and 0.87 °C for CHELSA. CERRA includes modified Copernicus Climate Change Service information. Neither the European Commission nor ECMWF is responsible for use of these results.
- [EMO-1](https://data.jrc.ec.europa.eu/dataset/0bd84be4-cec8-4180-97a6-8b3adaac4d26) supplies observation-based minimum and maximum temperatures and precipitation. Rainfall MAEs were 0.25 and 0.83 mm versus 1.06 and 3.64 mm for CHELSA. We assigned precipitation to its accumulation start date following the Session 8 timing check. Possible gauge reuse makes this a consistency check.
- [MSWX](https://www.gloh2o.org/mswx/) requires an approved provider request. No personal details were submitted. It remains untested.

## Uncertainty and reproduction

The [26-metric evaluation](../results/session-9/sites.csv) requires at least 15 matched years of 20 for each station and metric. It uses the established annual and seasonal reductions, including detrended SD, annual rain CV, frost, hot days, spells, growing degree days and timing. Spring anomaly metrics reuse the leave-year-out 31-day seasonal baseline over the full archive. They are retrospective diagnostics. In scores, positive gain means comparator error minus CHELSA error. Intervals use 1,000 paired draws of circular three-year blocks and whole 50 km spatial blocks, recomputing sample SD on each draw. Intervals are pointwise. Shared observations and forcing make the products dependent.

Use the repository environment and Sessions 1–8 caches, including the January 1990 pilot. Configure CDS locally. Each command below runs in a separate memory-limited job. The archive commands request EMO-1 chunks and CERRA monthly GRIB files. Raw data stay outside Git.

```bash
run_nine() {
  systemd-run --user --pipe --wait --collect --working-directory="$PWD" \
    -p MemoryHigh=512M -p MemoryMax=768M -p MemorySwapMax=64M \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 \
    --setenv=HIGHRES_DATA="${HIGHRES_DATA:-$HOME/data/highres}" \
    "$(command -v python)" -m "src.highres_variability.$1" "${@:2}"
}
run_nine nine_archive emo && run_nine nine_archive cerra &&
run_nine nine && run_nine nine_sync && run_nine nine_checks && run_nine nine_report
```

**Next research decision.** Use the fixed monthly correction as a benchmark for temperature. For rainfall, test whether modelling wet-day occurrence and intensity separately improves both local exposure and cross-site synchrony on withheld stations and years. Preserve observed dry spells and spatial dependence as explicit evaluation criteria.
