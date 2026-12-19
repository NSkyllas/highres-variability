# Downscaled climate products for ecological sensitivity analysis

*Literature and catalogue review, 20 December 2026. No candidate files acquired.*

**Start with WorldClim historical weather, ClimateEU and TerraClimate for the 1990–2019 comparison.** They can test whether the same places appear climatically variable across the products ecologists use. For frost and dry spells, run a separate daily comparison. The [broader inventory](comparison-datasets.md) covers station grids, regional reanalyses, radar and how to quantify uncertainty.

## WorldClim has several distinct products

| Product | What it contains | Role |
| --- | --- | --- |
| [WorldClim 2.1 historical normals](https://worldclim.org/data/worldclim21.html) | Monthly climatologies for 1970–2000, including 30 arc-second grids and bioclimatic layers | Compare the spatial pattern of typical conditions on an explicitly matched period. BIO4 and BIO15 describe seasonality across months. Neither measures the spread of annual conditions between years. |
| [WorldClim historical monthly weather](https://www.worldclim.org/data/monthlywth.html) | CRU TS 4.09 downscaled with WorldClim 2.1, 1950–2024. The finest time series is **2.5 arc-minutes**, five times the angular spacing of the finest normals. | First choice for a long-term comparison. Download the 1990s, 2000s and 2010s for monthly average minima, average maxima and precipitation totals. This gives nine archives for the Dutch baseline. |
| [WorldClim CMIP6](https://www.worldclim.org/data/cmip6/cmip6climate.html) | Downscaled climate-model projections | Useful for future scenarios. Exclude projections from historical station-year verification. |

**Which of the eight maps can WorldClim reproduce?** Mean annual precipitation and its interannual CV are directly comparable after matching grid support. Two temperature maps can be compared using a consistently defined midpoint proxy. The other four require daily data.

For each month compute the midpoint of average daily minimum and maximum air temperature. Weight monthly midpoints by calendar days to form annual values. Compute the identical midpoint series from CHELSA `tasmin` and `tasmax`, then compare annual means and interannual SD. Separately compare the CHELSA midpoint with CHELSA `tas` to quantify the approximation error. A monthly average of daily maxima cannot recover the hottest day. Monthly values also lose the sequence of frost days and dry spells.

## Other downscaled historical products

| Product | Coverage and method | Best use and caveat |
| --- | --- | --- |
| [ClimateEU v5.01a](https://sites.ualberta.ca/~ahamann/data/climateeu.html) · [methods](https://www.nature.com/articles/s41597-020-00763-0) | Europe. Software generates monthly and annual series for 1901–2020 using CRU TS 4.05 and local elevation adjustments. Includes 1 km projected grids and point queries. | Run at KNMI coordinates and elevations first. Compare monthly temperature and precipitation, then gridded variability. Treat modelled frost-free periods as derived estimates. Shares the CRU family with WorldClim weather. |
| [TerraClimate](https://www.climatologylab.org/TerraClimate.html) | Global monthly, approximately 4 km. The current v1.1 uses ERA5 anomalies and CHELSA climatology. Original v1.0 uses WorldClim climatology and CRU/JRA-55 inputs. Both cover 1990–2019. | Compare precipitation CV, temperature variability and water-balance predictors. Pin the version. An apparent agreement with CHELSA or WorldClim can reflect the baseline used for interpolation. |
| [ClimateDT](https://climatedt.org/climate-dt/) | A downscaling service using a 1 km grid and historical CRU TS from 1901 onward. | Useful for an elevation-aware point comparison. Check export and batch limits before planning complete Dutch rasters. Group with other CRU-derived estimates. |
| [AgERA5](https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators) | Global daily, 0.1°, from 1979. Empirical downscaling and bias adjustment using ERA5 and ECMWF high-resolution forecasts. | Priority daily comparison for temperature exposure and rainfall. Contrast against the same parent ERA5 series after aligning day boundaries. |
| [MSWX](https://www.gloh2o.org/mswx/) · [methods](https://journals.ametsoc.org/view/journals/bams/103/3/BAMS-D-21-0145.1.xml) | Global 0.1°, three-hourly, historical series from 1979. Bias correction and downscaling of meteorological fields. | Test another processing chain for temperature and precipitation. Use the historical stream. Verify daily extrema definitions before comparing counts, since three-hourly samples alone can miss extremes. |
| [CHIRTS-ERA5](https://www.chc.ucsb.edu/data/chirts-era5) | Daily maximum and minimum air temperature at 0.05°, 60° S–70° N. Satellite and station information constrains monthly temperatures and ERA5 supplies daily variability. | Compare frost counts and hottest days. Verify available years before fixing the common period. Daily anomalies share ERA5 information with CHELSA. |
| [CHIRPS v3](https://www.chc.ucsb.edu/data/chirps3) | Land precipitation at 0.05°, 60° S–60° N, from 1981. Version 3 covers the Netherlands. Daily `rnl` and `sat` use ERA5 and IMERG Late respectively to distribute five-day totals. | Particularly informative for dry spells. Compare the daily variants on their verified overlap while holding five-day totals fixed. A disagreement in dry spells then isolates sensitivity to daily allocation. Count both variants as one product family. |
| [CHELSAcerra-daily](https://www.chelsa-climate.org/datasets/chelsacerra-daily) | European downscaling of CERRA, 1985–2015. The catalogue lists daily mean air temperature. | Compare 1990–2015 mean temperature and SD under different forcing. Do not infer frost counts from daily means. |
| [CHELSA-W5E5](https://essd.copernicus.org/articles/15/2445/2023/) | Global 1 km daily, 1979–2016, W5E5 forcing with the CHELSA approach. | Repeat 1990–2016 with matched years. Useful for forcing sensitivity within the same downscaling family. |
| [Zhang et al. (2022)](https://essd.copernicus.org/articles/14/5637/2022/) | Daily 1 km near-surface air temperature minima and maxima, 2003–2020. Uses station measurements and satellite predictors. | A complementary reconstruction using a different method. Compare 2003–2019 frost counts and extremes. Check station overlap. The target variable is air temperature, distinct from satellite land-surface temperature. |

## Test the value of downscaling

1. **Match periods and variables.** Compare WorldClim, ClimateEU, TerraClimate and aggregated CHELSA for 1990–2019. Run a second daily analysis using AgERA5, MSWX and field-specific products. Keep shorter overlaps separate. Include the station-based benchmarks from the [uncertainty protocol](comparison-datasets.md).
2. **Compare each child with its parent.** Pair WorldClim historical weather with CRU TS 4.09, ClimateEU v5.01a with CRU TS 4.05, and CHELSA and AgERA5 with ERA5. Compare station errors, annual anomaly correlations and SD ratios on matched years. Version differences matter even within a parent family.
3. **Measure fine-scale information.** Within each coarse parent cell, subtract the parent-cell average from each fine cell’s annual series. Separate the persistent local offset from the year-specific residual. For precipitation also examine ratios where parent totals are sufficiently wet. Compare the residuals with paired station contrasts at similar elevations and different coast distances. Reject any claim of added local skill unless reference observations support it.
4. **Report dependence.** Present each product and also repeat summaries with one representative per forcing family. Show whether the ranking of high-exposure sites changes when all CRU-derived or all ERA5-derived products are removed. A family with many variants should not dominate the uncertainty estimate.

### Why fine grid spacing alone can mislead

If a temperature downscaling method simply adds a fixed local offset to every annual value, the temporal standard deviation is unchanged. Likewise, multiplying every annual precipitation total by a fixed positive local factor leaves its coefficient of variation unchanged. Monthly factors, nonlinear adjustments and changing lapse rates can alter annual variability. These are testable possibilities. The useful question is how much additional **year-to-year spatial variation** survives after removing the parent signal, and how much is supported by observations.
