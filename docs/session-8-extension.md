# Session 8 extension · What does downscaling add?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Illustrated report](../reports/highres_report_session8-extension_v1_2026-12-21.pdf) · [Scores](../results/extension-8/scores.csv) · [Paired comparisons](../results/extension-8/parents.csv) · [All outputs](../results/extension-8/)

**The products reproduce local averages more reliably than local differences in year-to-year temperature fluctuations.** The strongest test asks whether sites less than 25 km apart depart from their usual conditions differently in the same year. It also distinguishes adding spatial detail from adding useful local information.

## What changed after downscaling?

At the 19 Swiss stations at 500–999 m, annual temperature midpoint MAE fell by 3.11 °C for CHELSA relative to ERA5, 2.21 °C for TerraClimate relative to ERA5 and 1.68 °C for WorldClim relative to CRU. All three paired 95% intervals excluded zero. The corresponding improvements in interannual SD error were −0.097, −0.033 and +0.002 °C. All three intervals included zero. These data do not establish which individual downscaling step caused the differences.

| Product at 500–999 m | Annual midpoint MAE °C | Midpoint SD error °C | Annual precipitation MAE mm | Precipitation SD error mm | Wettest decile of years recovered |
|---|---:|---:|---:|---:|---:|
| CHELSA | 0.66 | 0.164 | 121 | 13.1 | 72% |
| ERA5 | 3.77 | 0.067 | 429 | 22.0 | 61% |
| WorldClim | 0.92 | 0.071 | 148 | 41.3 | 60% |
| TerraClimate | 1.56 | 0.101 | 215 | 22.0 | 61% |

WorldClim’s average temperature SD almost exactly matched observations here (0.615 versus 0.613 °C). Its site-level absolute SD error was 0.071 °C and it recovered only 53% of the warmest decile of years. Errors can cancel across sites, and the magnitude of variation says little about its timing.

In the Netherlands, WorldClim had the smallest annual precipitation MAE (52 mm across 28 matched stations) and the largest SD error (21.8 mm). CHELSA’s corresponding errors were 58 mm and 8.4 mm. The result depends on the statistic selected.

## How local is the signal?

- **Temperature.** For 104 [Swiss station pairs](../results/extension-8/local.csv), the median skill relative to assigning both sites the same anomaly was −0.62 for CHELSA, −0.05 for ERA5, −0.13 for WorldClim and −0.07 for TerraClimate. CHELSA produced substantial year-to-year differences in exposure between neighbouring sites, but the median correlation between modelled and observed pair contrasts was only 0.013.
- **Precipitation.** CHELSA beat that baseline for 66 of 102 Swiss pairs. Median skill was +0.067. The other products ranged from −0.014 to +0.005. Only four Dutch pairs qualified for each variable, too few for a national inference.
- **Continuous grids.** The median range across products in temperature SD was 0.080 °C in [Switzerland](../results/extension-8/CHE-mid.tif) and 0.021 °C in the [Netherlands](../results/extension-8/NLD-mid.tif). For precipitation SD it was [50.5 mm](../results/extension-8/CHE-prec.tif) and [20.3 mm](../results/extension-8/NLD-prec.tif). All 2,769 candidate Swiss cells and 2,605 of 2,654 Dutch cells had complete coverage. Variability maps alone cannot validate local detail.

## Checks and boundaries

- **Temperature definitions.** At Swiss middle elevations, median annual midpoint minus measured mean was +0.22 °C for stations and −0.61 °C for CHELSA. Keep the original Session 8 mean-temperature results separate. Rounding monthly CHELSA extrema changed the median annual SD by +0.003 °C here.
- **Archive sensitivity.** Removing 1991, 2002 and 2007 together following the [Dutch quality audit](session-2.md) reduced CHELSA midpoint SD error from 0.031 to 0.019 °C at [25 fixed sites](../results/extension-8/audit.csv). ERA5 changed from 0.024 to 0.019 °C. Small differences are sensitive to year selection.
- **Normals.** At the 19 middle-elevation sites, median temperature differences from E-OBS were +1.33 °C for 30-second WorldClim and +0.78 °C for 2.5-minute WorldClim (1970–2000). ClimateEU gave +0.79 °C (1971–2000). These are [cross-grid differences](../results/extension-8/normals.csv) using equally weighted monthly temperatures and summed precipitation, with each product matched to its own complete E-OBS period. They do not measure error against independent observations.
- **Daily pilot.** At those same sites, January 1990 CERRA daily mean temperature MAE was 1.86 °C versus 1.83 °C for CHELSA. EMO-1 minimum and maximum MAEs were 2.09 and 1.53 °C versus 2.80 and 2.62 °C for CHELSA. EMO-1 precipitation MAE was 0.19 mm using the accumulation start date and 1.44 mm using the next morning’s 06 UTC date. The [daily table](../results/extension-8/daily.csv) uses at least 25 matched days. Shift 1 pairs the same EMO-1 records with the following day of the other series. Shared gauges and observation windows matter. One month cannot establish long-term skill.

## Which products add local information?

Spatial resolution alone says little about the origin of local climate variation. A fine grid can reproduce a persistent valley-to-ridge difference while assigning both sites nearly identical annual anomalies.

| Source | How it gets its detail | What we tested |
|---|---|---|
| [CHELSA Daily](https://www.chelsa-climate.org/datasets/chelsa_daily) | Terrain-aware downscaling driven by ERA5 | Daily data aggregated to monthly metrics and annual maps |
| [WorldClim historical](https://www.worldclim.org/data/monthlywth.html) | [CRU TS 4.09](https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.09/) monthly changes applied to WorldClim climatology | 2.5 arc-minutes, 1990–2019, with original CRU as a separate comparator |
| [TerraClimate v1.1](https://www.climatologylab.org/terraclimate.html) | ERA5 anomalies, CHELSA climatology and CRU-based corrections | 2 arc-minutes in the retrieved files, 1990–2019 |
| [WorldClim normals](https://www.worldclim.org/data/worldclim21.html) and [ClimateEU](https://sites.ualberta.ca/~ahamann/data/climateeu.html) | Station-based climatology with spatial predictors or local adjustment | 30 arc-seconds and 1 km respectively, long-term averages only |
| [EMO-1](https://data.jrc.ec.europa.eu/dataset/0bd84be4-cec8-4180-97a6-8b3adaac4d26) | European gridded observations | January 1990 daily minima, maxima and precipitation |
| [CERRA](https://cds.climate.copernicus.eu/datasets/reanalysis-cerra-single-levels) | Regional atmospheric model with ERA5 boundaries and observation assimilation | January 1990 mean temperature from eight three-hourly analyses per UTC day |
| [MSWX](https://www.gloh2o.org/mswx/) | Bias-corrected and downscaled weather fields | Provider access request required. No request submitted and no score assigned. |

[Session 8](session-8.md) covers daily CHELSA-W5E5, AgERA5, ERA5-Land, E-OBS and CHIRPS. Use those daily tests for frost, wet-day extremes and event timing. Monthly minima and maxima here mean the monthly averages of daily minima and maxima.

## Methods and interpretation

- **Station panel.** Start with 86 Swiss and 29 Dutch locations. For each of 11 metrics require at least 20 calendar years complete across the station and all four products in 1990–2019. Match separately for each pair in the source comparison. Average site statistics with equal weights. Swiss bands use station heights below 500 m, 500–999 m and at least 1,000 m.
- **Calendar.** Average Tmin and Tmax to give a midpoint throughout, including at the station. Weight months by calendar days for annual and March–May temperatures. Sum precipitation. Take the warmest, coldest and wettest monthly values within each year. Missing days invalidate a month. The [controls](../results/extension-8/controls.csv) compare measured means with midpoints and test rounding CHELSA monthly extrema to whole degrees, as in the retrieved WorldClim temperature rasters.
- **Metrics.** The [site table](../results/extension-8/sites.csv) includes annual-value MAE, signed bias, RMSE, sample SD, linear trend per decade, detrended SD with two fitted parameters, precipitation CV in percent, Pearson and Spearman correlations, and upper and lower decile overlap with fractional ties. SD error is the absolute product–station SD difference at each site. Positive gains mean lower error than the reference. In the main scores the reference is CHELSA. In the parent table it is bilinear ERA5 or nearest CRU. Intervals use 1,000 paired draws of circular three-year and 50 km spatial blocks.
- **Local variation.** For [pairs within 25 km](../results/extension-8/neighbours.csv) in the same country, subtract one station from the other and remove each series’ mean difference over common years. Skill equals one minus the squared-error sum divided by the observed squared-anomaly sum. Zero corresponds to identical anomalies, one to perfect reconstruction. Negative values mean a fixed climatological difference predicted the local contrast better. Shared sites and measurement noise limit inference.
- **Maps.** On each WorldClim 2.5 arc-minute land cell, average a centred 5 × 5 CHELSA block each year and sample the nearest TerraClimate centre. CHELSA boundaries differ by about 0.00014° from nominal alignment. This is approximate spatial matching. Country membership and lake exclusion use cell centres. Require all inputs for all 30 years. [GeoTIFF summaries](../results/extension-8/maps.csv) are cell quantiles without area weighting. Each TIFF has 24 named bands for three product estimates, their range and two signed differences across four statistics. NoData is −9999. The [site spread](../results/extension-8/spread.csv) includes ERA5 as a fourth product.
- **Limits.** Inputs share stations and forcing. The paired comparisons include effects of grid support, sampling, bias adjustment and day conventions. They cannot isolate an algorithm or establish independent predictive accuracy. The range measures sensitivity to the selected products. It has no probability interpretation.

## Reproduction

Use the repository environment and existing Sessions 1–8 caches, including the Dutch and Swiss daily windows, E-OBS series, country masks, station panel and corrected ERA5 forecast extrema. A configured CDS account is required for CERRA. Run each module separately with a memory limit. The extension used a 512 MiB soft limit, 768 MiB hard limit, 64 MiB swap ceiling and one BLAS thread per job. Allow about 20 GB for downloaded and derived cache files plus temporary extraction space.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for step in archive crop parent daily grid checks scores local maps audit report
do
  systemd-run --user --pipe --wait --collect --working-directory="$PWD" \
    -p MemoryHigh=512M -p MemoryMax=768M -p MemorySwapMax=64M \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 --setenv=HIGHRES_DATA="${HIGHRES_DATA:-$HOME/data/highres}" \
    "$(command -v python)" -m "src.highres_variability.extension_$step" || exit 1
done
```

The archive and crop stages use separate ZIP and regional caches. The daily stage reads EMO-1 chunks by HTTP range. Only derived summaries, maps and the report are tracked. For data credits see the source links above and [Session 8](session-8.md). CERRA includes modified Copernicus Climate Change Service information. Neither the European Commission nor ECMWF is responsible for use of these results.
