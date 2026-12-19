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

- [ ] **1. Benchmark one month.** Read January 2017 for all four variables. Sampled global TIFFs support HTTP range requests and use 512 × 512 tiles. Test windowed reads against a full-file crop for a sample day. Record bytes transferred, elapsed time, peak memory and disk usage. Estimate the 30-year cost before scaling up.
- [ ] **2. Build the 2017–2019 pilot.** Inventory expected dates, persist source identifiers and make interrupted downloads resumable. Check grid alignment, masks, scale factors, offsets and units before conversion. Confirm that reruns reproduce the same subset. Test leap days separately.
- [ ] **3. Implement and test the eight metrics.** Verify results on hand-calculated series, including a constant climate, a linear trend, missing observations, threshold ties and dry spells crossing year or chunk boundaries. Inspect pilot maps for coastal artifacts and tile seams.
- [ ] **4. Process 1990–2019.** Check all 10,957 dates per variable. Save annual layers, coverage counts and baseline summaries. Compare sites with similar means and quantify how sensitive spatial contrasts are to detrending and missing years.
- [ ] **5. Validate against KNMI.** Report performance by metric and station. Identify which layers warrant ecological interpretation and which need revision.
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
