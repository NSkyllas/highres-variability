# Session 7 · What transfers from the Netherlands to Switzerland?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Illustrated report](../reports/highres_report_session7_v1_2026-12-20.pdf) · [Selection protocol](session-7-protocol.md) · [Results](../results/session-7/)

**Use CHELSA for the local mean with more confidence than for the size of interannual fluctuations.** This is a station study of 1990–2019. At 19 Swiss stations between 500 and 999 m, the average absolute error in annual temperature falls from 3.03 °C with bilinear ERA5 to 0.60 °C with CHELSA. Yet the corresponding errors in interannual SD are 0.094 and 0.188 °C. Both questions matter when the biological response depends on departures from a local baseline.

## What changes with terrain?

The table shows station-weighted mean absolute error. Each cell gives CHELSA / bilinear ERA5. The observation is the station on the same complete years. Temperature is 2 m air temperature. All bands are based on station height.

| Group | Sites | Annual mean °C | Annual rain mm | Wettest day mm | Date of GDD250, days |
|---|---:|---:|---:|---:|---:|
| Netherlands | 29 | 0.21 / 0.21 | 59.7 / 90.4 | 10.8 / 11.9 | 2.2 / 2.2 |
| Swiss below 500 m | 31 | 0.74 / 1.86 | 138.2 / 400.5 | 19.3 / 16.7 | 6.8 / 16.8 |
| Swiss 500–999 m | 19 | 0.60 / 3.03 | 121.1 / 428.6 | 18.9 / 15.5 | 5.1 / 26.5 |
| Swiss ≥1,000 m, exploratory | 36 | 0.97 / 3.49 | 308.3 / 447.1 | 18.1 / 21.3 | 6.1 / 28.3 |

Only 33 high sites qualify for GDD250. We accumulate daily mean temperature above 5 °C from 1 January. Timing is conditional on a crossing in all compared series. Non-crossings are missing. That distinction also applies to last frost and growing-season dates.

- **Local temperature.** At 500–999 m the paired reduction in error is 2.43 °C (joint 95% resampling interval 1.06–4.03). Nearest native ERA5 has 3.06 °C error. Across 86 sites the Spearman correlation of improvement with absolute coarse-cell height mismatch is 0.80. Four of five spatial folds show positive average gains. These are associations among selected sites.
- **Spatial averaging.** At the same stations the advantage declines to 1.44, 0.48 and 0.14 °C over 5, 10 and 25 km. We average nine daily samples on a 3 × 3 square spanning each width, then compute annual statistics. Averaging blends valleys with surrounding slopes. The reference remains a point.
- **Variability.** At 500–999 m the average annual temperature SD is 0.608 °C observed, 0.752 CHELSA and 0.658 ERA5. Detrending reduces CHELSA’s signed SD error from +0.145 to +0.077 °C. The ERA5 advantage in absolute SD error is sensitive to resampling, with a 95% interval barely excluding zero (0.0003–0.243 °C). The observed annual rain CV averages 15.6%, with CHELSA 1.7 percentage points lower.
- **Rain extremes.** In that band the advantage for annual rain is 307 mm (189–431), while wettest-day error increases by 3.45 mm (1.12–5.94). The wettest day averages 58.9 mm observed and CHELSA bias is −17.7 mm. Observed interannual SD of that maximum is 16.5 mm, versus 10.2 and 9.8 mm. Both products compress the extremes.
- **Biological timing.** For 14 days from 15 April, CHELSA misses 71 of 313 observed frost events and raises 74 false alarms in 569 station-years. Among its 253 frost-free predictions, 28.1% contain frost. For the Netherlands the comparable figure is 233/629 (37.0%). This narrower Dutch eligibility rule differs from Session 5. Air frost alone does not establish tissue damage or fitness costs.
- **Sequences.** The observed longest spring run with Tmin ≥0 °C, mean >5 °C and rain <1 mm averages 10.7 days at 500–999 m. CHELSA shortens it by 3.0 days. Its last-frost error is 10.9 days. Test the ecological meaning of each threshold before using these as decision rules.

## What the station network can support

Use the [Session 6](session-6.md) station identifiers and eligibility rules. No sites were removed on product performance. The 25 km horizontal and 250 m vertical coverage check uses a 2 km equal-area sample of land and the active station network each year. Removing all stations in each sample’s own [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) level-6 catchment reduces national coverage from 60.4% to 18.9% and 500–999 m coverage from 82.9% to 20.6%. Ten catchments intersect the sample. This tests redundancy of observational support. No climate model was refitted. Do not extrapolate these scores to all Alpine terrain. HydroBASINS source is Lehner and Grill (2013), Hydrological Processes 27, 2171–2186.

The station audit flags 25 daily means outside the reported extrema and one reversed pair at DEM on 24 November 2007. Both reversed extrema are excluded. Other reported measurements are retained. The [MeteoSwiss homogeneous archive](https://opendatadocs.meteoswiss.ch/c-climate-data/c1-climate-stations_homogeneous) matches 27 sites. Its daily adjustments derive from smoothed monthly corrections. The median station mean absolute adjustment is 0.079 °C. At the five matched middle-band sites, annual error changes from 0.55 to 0.62 °C for CHELSA and 2.05 to 2.00 °C for ERA5. Adjustment steps screen for inhomogeneity. The station catalogue does not resolve every move or instrument change. Never assign a cause to a step from these data alone.

The [official Swiss grids](https://opendatadocs.meteoswiss.ch/c-climate-data/c3-ground-based-climate-data) use station observations. We extract TabsD, TminD, TmaxD and RhiresD at nearest LV95 centres as a reference sensitivity. With those grids as the reference at 500–999 m, annual temperature errors are 0.71 °C for CHELSA and 2.80 °C for ERA5. Errors in interannual SD are 0.166 and 0.072 °C. Wettest-day errors are 16.22 and 13.28 mm. All three rankings persist. Because gauges contribute to these grids, agreement cannot establish independent skill. [CHELSA v2.1](https://www.chelsa-climate.org/models/chelsa) uses GPCC precipitation correction. The overlap with individual gauges is unresolved, so precipitation gains cannot be attributed solely to downscaling.

Swiss precipitation runs from 06 to 06 UTC. Matching that clock reduces ERA5 daily MAE at 500–999 m from 2.92 to 2.49 mm, against 2.54 mm for CHELSA. Wettest-day error falls to 14.57 mm. On station days averaging ≤0 °C the corresponding daily errors are 1.29, 1.06 and 1.11 mm. Cold days are a proxy only. We have no direct gauge undercatch correction or snow-phase classification.

## How to read the files

- [Scores](../results/session-7/scores.csv) include annual, MAM, JJA, SON, December–February and April–September summaries. Each metric requires at least 20 matching complete years. The first winter lacks December 1989. Means, signed bias, absolute error, Pearson correlation, sample SD and residual SD after a linear trend are station averages. Correlation omits constant series. For core measures repeat after dropping 2007, dropping 1991/2002/2007, and retaining sites with all 30 original four-variable years. The middle-band temperature gain stays between 2.39 and 2.43 °C.
- [Spread](../results/session-7/spread.csv) compares absolute station-level SD errors. [Stations](../results/session-7/stations.csv) uses suffix 0 for CHELSA and 1 for ERA5 on model fields. Shared observed columns end in 0. Positive gain means lower CHELSA error. Use 1,000 paired draws of circular three-year runs and whole 50 km EPSG:3035 blocks for core intervals. Blank intervals indicate unbootstrapped secondary measures. These are descriptive intervals across many correlated tests.
- [Events](../results/session-7/events.csv) pools station-years. Fixed starts are 35, 45 and 55 days from 1 March. Cue windows begin at station or product GDD250 when the date lies in March–May. The own-cue comparison changes the target dates and eligible sample. [Sensitivity](../results/session-7/sensitivity.csv) gives first and second MAE in the order named, with gain equal to second minus first. Reference and stencil rows compare CHELSA then ERA5. [Daily rainfall](../results/session-7/rain_clock.csv) separates cold days.
- [Site terrain](../results/session-7/sites.csv) uses GLO-90 surface elevations sampled every 200 m in 1, 5, 10 and 25 km circles. TPI is centre minus neighbourhood mean. Slope and downslope aspect use 100 m offsets. Height mismatches compare sampled pixel or quarter-degree means to station height. These approximate terrain support and do not recover actual model orography. [Terrain correlations](../results/session-7/terrain.csv) are exploratory, including cosine of aspect and absolute height mismatches. [Folds](../results/session-7/folds.csv) group whole blocks. [Coverage](../results/session-7/coverage.csv), [basin assignments](../results/session-7/basins.csv) and [station audit](../results/session-7/history.csv) record the checks.

## ERA5 boundaries and reproducibility

Use [Copernicus ERA5](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) hourly 2 m temperatures and total precipitation on the native 0.25° grid. Daily means use 00–23 UTC and sums use intervals ending 01–24 UTC. Aggregate first, then interpolate bilinearly at the centre of the CHELSA pixel containing each station. Nearest-cell comparisons use station coordinates. Regridding supplies no new weather information.

**Extrema remain provisional.** Swiss ERA5 Tmin and Tmax use the minimum and maximum of 24 hourly analysis readings. The Dutch primary series uses hourly forecast interval extrema. The exact Swiss forecast archive was unavailable during the main run. The [Dutch comparison](../results/session-7/bridge.csv) shows why the distinction matters. Changing to hourly readings raises frost-count error from 12.65 to 14.96 days and lowers hottest-day error from 2.45 to 1.91 °C. Avoid interpreting cross-country differences in ERA5 extremum skill as terrain effects. Temperature means, GDD and rain do not use the substitute. Direct CHELSA versus station frost counts remain informative.

Run from the repository root with the pinned environment, the Dutch Session 4 and 5 caches, Session 6 observations and a configured private CDS account. Keep raw data outside Git under HIGHRES_DATA or ~/data/highres. Run one stage at a time with a user systemd memory limit, including the report. The example uses a 768 MiB hard limit, a 512 MiB soft limit and 64 MiB swap limit. Check at least 2 GiB available memory before each stage.

```bash
set -e
for step in archive era reference terrain basins panel scores spread checks bridge report
do
  python -c 'from src.highres_variability.memory import wait_for_ram; wait_for_ram(2048)'
  systemd-run --user --pipe --wait --collect --working-directory="$PWD" \
    -p MemoryHigh=512M -p MemoryMax=768M -p MemorySwapMax=64M \
    --setenv=HIGHRES_DATA="${HIGHRES_DATA:-$HOME/data/highres}" \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 \
    "$(command -v python)" -m "src.highres_variability.swiss_$step"
done
```

The [Swiss forecast benchmark](../results/session-7/forecast.csv) completed in about 28 minutes for 2007. Across 364 days at 500–999 m, forecast interval Tmin and Tmax averaged 1.28 and 0.57 °C lower than extrema of hourly analyses. Daily station MAE increased from 3.40 to 4.13 °C for Tmin and from 3.89 to 4.45 °C for Tmax. The direction held in all three elevation bands. These pooled station-day comparisons change both the underlying series and the sampling method. Do not apply a constant correction across years.

The optional Swiss forecast check uses cdsapi 0.7.7 and eccodes 2.50.1. Run the swiss_forecast module after the main workflow to retrieve calendar 2007 and check 364 complete midnight-to-midnight days. The final day needs the following midnight. This benchmark alone cannot replace the three-decade series.

## Next sessions

1. **Session 8 · Product sensitivity and uncertainty.** Close the Swiss ERA5 interval-extrema gap first. Use the same sites, dates and temporal definitions across daily products. Separate WorldClim and other climatologies into a normals-only comparison. Report product disagreement alongside station error, shared inputs and block uncertainty.
2. **Session 9 · Ecological consequences.** Choose an independent observed biological event and define the cost of a timing error before fitting. Compare fixed calendars, thermal cues and weather windows on the same evaluable cases. Preserve false-safe and false-alarm counts.
3. **Session 10 · Transfer and release.** Lock the selected metrics and evaluate untouched years and catchments with demonstrably adequate station support. Publish the reproducible workflow, uncertainty layers and explicit coverage masks. Leave unsupported terrain outside the claimed domain.
