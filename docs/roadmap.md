# Research and implementation roadmap

The [first eight maps](../README.md#the-first-eight-maps) will test whether Dutch sites with similar mean climates differ in year-to-year exposure to frost and dry spells. A second question is how well CHELSA reproduces the differences observed at weather stations.

## Study design

Start with the European Netherlands to preserve a 30-year sample while keeping downloads and local processing manageable. Extract a bounding box on the native grid, then mask to Dutch land and document the coastline and island treatment.

Use the [CHELSA daily v2.1 catalogue](https://www.chelsa-climate.org/datasets/chelsa_daily) for variable definitions and the [daily archive](https://zhc-c.s3.cloud.switch.ch/chelsainput/chelsa-daily.html) for file discovery.

| Input | Daily quantity | Analysis unit |
| --- | --- | --- |
| `tas` | Mean near-surface air temperature | °C |
| `tasmin` | Minimum near-surface air temperature | °C |
| `tasmax` | Maximum near-surface air temperature | °C |
| `pr` | GPCC bias-corrected precipitation, including snow water equivalent | mm/day |

Use air temperature at approximately 2 m. Keep uncorrected `prec` out of the series. The initial archive inventory found daily filenames for all four variables in 1990–2019 and no files under the 2020 `pr` prefix. Recheck availability and raster contents before analysis.

## Milestones

- [x] **1. Benchmark one month.** [January benchmark](log.md) and full-raster crop comparison. Peak memory was not logged during the original run.
- [x] **2. Build the 2017–2019 pilot.** [Development atlas](../results/2017-2019/atlas.png) and resumable extraction.
- [x] **3. Implement and test the eight metrics.** Synthetic tests cover thresholds, missing days, year boundaries, trends and leap years.
- [x] **4. Process 1990–2019.** All 43,828 variable-days and 66,509 land cells contributed to the [published summaries](../results/1990-2019/summary.csv).
- [x] **5. Validate against KNMI.** [Station results](results.md) include temporal and spatial agreement, coastal groupings and an hourly timing check.
- [x] **5a. Investigate forcing bias.** [Matched ERA5 and CHELSA observations](era5-results.md) cover 20 years for minimum temperature and three years for other fields. Exact production provenance remains open.
- [x] **5b. Check robustness.** [Matched means and year-block sensitivity](results.md#similar-means-different-exposure).
- [ ] **5c. Compare products.** Follow the [dataset shortlist and uncertainty protocol](comparison-datasets.md). This is a proposed study.
- [ ] **6. Add ecological indicators.** Prioritize extensions using validation results and a review of existing climate products. Document each new definition and test it before release.
- [ ] **7. Evaluate European coverage.** Benchmark a second region with contrasting terrain and climate. Reassess transfer costs, storage and validation coverage before a continental run.
- [ ] **8. Prepare a release.** Publish reproducible methods, variable definitions, quality flags, validation results and versioned outputs after checking source licences and attribution requirements.

## Calculation rules

Calculate each annual statistic at each pixel before summarizing across years. Use the sample standard deviation across valid years. Express the precipitation coefficient of variation as 100 times the standard deviation divided by the mean annual total. Flag a zero denominator as undefined. Avoid a Celsius temperature coefficient of variation because its value depends on the temperature scale’s arbitrary zero.

For the first maps, count days with `tasmin < 0 °C` and find the longest run of days with `pr < 1 mm/day` within each calendar year. Split runs at 1 January for this annual measure. Preserve continuity across processing chunks. Missing values cannot establish a dry day or a frost-free day.

Start with complete years for each metric and retain the valid-year count. Before mapping, document the minimum number of valid years, how incomplete records affect comparisons, and how to handle near-zero precipitation means. Record decisions affecting results in `docs/decisions.md`.

Report raw variability alongside a detrended sensitivity analysis. Fit a linear trend against calendar year at each pixel and calculate residual standard deviation with two fitted parameters. Keep the trend estimate so users can distinguish long-term change from year-to-year fluctuations.

## Validation design

Match [KNMI daily observations](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/data-ophalen-vanuit-een-script) to their containing grid cells over common valid dates. Check station moves, observation windows, trace precipitation and quality flags. CHELSA temperature extrema use a 06:00 UTC day boundary. Document any mismatch that cannot be reconciled.

Compare daily distributions and tails, annual means and totals, interannual spread, frost frequency, heavy rainfall and dry-spell duration. Report bias and absolute errors in physical units, agreement in annual anomalies and uncertainty across years. Examine coastal and inland stations separately. Discuss point-to-grid differences and possible overlap between station observations and source data.

## Candidate extensions

| Family | Measures to evaluate |
| --- | --- |
| Interannual spread | Interquartile ranges and standard deviations for calendar months, seasons, growing seasons and user-defined biological windows |
| Temperature extremes | Coldest night, warm days, cold nights, ice days, summer days, tropical nights, diurnal range and warm or cold spell duration |
| Precipitation extremes | Maximum one- and five-day totals, wet spells, wet-day intensity and frequency, counts above fixed thresholds and precipitation on very wet days |
| Within-season variability | Standard deviation and lag-one autocorrelation of daily anomalies, mean absolute successive differences, precipitation concentration and dry-spell distributions |
| Ecological timing and compound events | Growing degree days, growing season length, first and last frost, frost-free period, false springs and simultaneous heat and drought |

Use established ETCCDI definitions where applicable. Specify percentile reference periods, calendar windows, leap-day treatment and spell boundaries before implementation. For daily temperature anomalies, subtract a smoothed day-of-year climatology to separate weather fluctuations from the seasonal cycle.

## Proposed implementation

Build a Python package under `src/highres_variability/` with separate acquisition, preprocessing, metrics, validation and export modules. Keep region and period choices in configuration files. Use notebooks for exploration and figures, with reusable computations in the package.

Evaluate Rasterio/GDAL for windowed reads, Xarray and Dask for chunked processing, Zarr for intermediate storage, and GeoPandas for boundaries. Check Xclim definitions against the planned indices and use NumPy or SciPy for custom calculations. Test with pytest.

Keep climate arrays outside Git. Export individual GeoTIFFs and a multidimensional dataset with units, reference period, grid, input versions, coverage, thresholds and processing provenance.

## Session 2

First find a faster way to retrieve ERA5. The NCAR OPeNDAP endpoint
repeatedly returned HTTP 429. Keep bulk retrieval paused until a route
has been evaluated. Benchmark [Copernicus hourly fields](era5.md#why-ncar-and-when-to-use-copernicus)
against a cached interval spanning a day boundary. Compare transfer time,
grid coordinates, validity times and numerical values. Preserve source
metadata. After confirming equivalence, fill 2007–2016 for minima and
1990–2016 for the other fields, audit coverage, and rerun the comparisons
in a separate folder so the Session 1 evidence remains reproducible.

## Session 2 outcome

[Earth Data Hub](earthhub.md) supplied the complete temperature extremes. Keep the NCAR cache for precision checks. Investigate the 2007 day boundary and compare precipitation sources before combining any rainfall series.

## Session 2 complete · next study

The [matched station analysis and temperature audit](session-2.md) and
[illustrated report](../reports/session-2.pdf) close the Netherlands ERA5
comparison. The 2007 processing cause is unresolved. Preserve the source
grids and test sensitivity to suspect dates in follow-up work.

Session 3 should assess which Dutch station pairs share an ERA5 cell and
have sufficient common years to test observed local contrasts. Determine
whether the network can support a spatial claim before expanding coverage.
