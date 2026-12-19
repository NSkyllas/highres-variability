# Which climate products should we compare?

*Catalogue and methods review, 20 December 2026. No candidate data files were downloaded for this review. Availability refers to published coverage. Confirm file completeness, versions and reuse terms before acquisition.*

For WorldClim historical weather, ClimateEU and other downscaled products, see the [downscaling comparison](downscaled-products.md).

Start with **KNMI national grids, EMO-1 and E-OBS** alongside CHELSA. Add **KNMI gauge-adjusted radar** for heavy rain and **CERRA** for a regional modelling comparison. The first three cover the Dutch 1990–2019 baseline and differ in how they create fields between observing stations. The radar provides a finer view of storm footprints over a shorter period.

The main question is whether choosing a climate product changes which sites appear most exposed. For example, would the same locations fall in the top tenth for frost variability or persistent drought? The answer can differ by metric even when agreement in mean climate is strong.

## Shortlist

| Product and access | Coverage relevant to this study | What to compare | Dependence and limitations |
| --- | --- | --- | --- |
| KNMI [Tg1](https://dataplatform.knmi.nl/dataset/tg1-5), [Tn1](https://dataplatform.knmi.nl/dataset/tn1-2), [Tx1](https://dataplatform.knmi.nl/dataset/tx1-2), [Rd1](https://dataplatform.knmi.nl/dataset/rd1-5) | Netherlands, daily temperature from 1961 and precipitation from 1951. [EDR access](https://developer.dataplatform.knmi.nl/edr-api) | All eight maps. Start with coastal frost counts and wet-day frequency. Read actual grid spacing and CRS from each file. | Built from KNMI observations. The temperature interpolation uses a 20 km block. A fine output grid can conceal smoothing. Rd1 measures 08–08 UTC and assigns the interval to the preceding date. |
| [EMO-1, JRC catalogue](https://data.jrc.ec.europa.eu/dataset/0bd84be4-cec8-4180-97a6-8b3adaac4d26) and [methods preprint](https://essd.copernicus.org/preprints/essd-2025-723/) | Europe, 1 arc-minute (about 1.5 km), 1990–2024 in the study | Closest European match in grid spacing and period. Daily minima, maxima and precipitation. Combine four complete six-hour mean temperatures for daily mean. | Station interpolation also uses virtual stations from regional grids and ERA5-Land. Check their Dutch contribution. [EMO-5](https://essd.copernicus.org/articles/14/3249/2022/) is a 5 km fallback covering 1990–2019. Count the two versions as one family. |
| [E-OBS](https://www.ecad.eu/download/ensembles/download.php) | European land, daily since 1950, 0.1° and 0.25° | TG, TN, TX and RR. Use 0.1° for comparison and request the 20 members for interpolation uncertainty. | Uses European stations including Dutch observations. Published spread is the 95th minus 5th percentile. The full ensemble may require a request. Verify temporal coherence before using member sequences for spells. |
| [KNMI climatological radar–gauge rainfall](https://dataplatform.knmi.nl/dataset/rad-nl25-rac-mfbs-em-5min-2-0) | Netherlands, 1 km, five minutes, archive starts 31 December 2007 | Use 2008–2019 for Rx1day, Rx5day, threshold crossings and dry spells. Aggregate to matched UTC windows. | Radar resolves storm structure and uses both KNMI gauge networks for calibration. Check mask completeness and radar changes. Missing scans cannot count as dry. |
| [CERRA](https://cds.climate.copernicus.eu/datasets/reanalysis-cerra-single-levels) and [CERRA-EDA](https://climate.copernicus.eu/copernicus-regional-reanalysis-europe-cerra) | Europe, 5.5 km deterministic and 11 km ensemble, baseline covered from 1984 | Test regional atmospheric modelling near coastlines. Reconstruct daily values from analysis and forecast intervals. Explore the ten-member ensemble for fields it contains. | ERA5 supplies lateral boundaries. Check step lengths and accumulated variables. Ensemble spread measures uncertainty represented by that system. |

## Secondary comparisons

| Product | Value for this project | Restriction |
| --- | --- | --- |
| [ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land) | Hourly from 1950, 9 km native, 0.1° distribution. Tests land-surface processing under ERA5 forcing. | Shares ERA5 inputs. Hourly snapshots can miss short temperature extremes. |
| [AgERA5](https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators) | Daily 0.1° fields from 1979. Useful for growing degree days and alternative bias adjustment. | ERA5-derived. Check the local-day convention before comparing frost events. |
| [CHELSA-W5E5](https://www.chelsa-climate.org/datasets/chelsaw5e5) and [methods](https://essd.copernicus.org/articles/15/2445/2023/) | Global, approximately 1 km daily, 1979–2016. Recalculate both products over 1990–2016 to probe forcing sensitivity. | Shared CHELSA approach and ERA5 ancestry. Differences can include changes in processing. |
| [HYPER-P](https://essd.copernicus.org/articles/17/5221/2025/) | Europe–Mediterranean, daily 1 km precipitation, 2007–2022. Use 2008–2019 alongside radar. | Uses CHELSA information during downscaling. Evaluate as a blended product with shared inputs. |

[WorldClim 2.1 normals](https://worldclim.org/data/worldclim21.html) and
[TerraClimate](https://www.climatologylab.org/TerraClimate.html) are useful
for other questions. Monthly means and totals cannot recover the order of
wet and dry days or the annual count of nights below freezing. Keep them
outside the daily spell analysis. Include their time-varying series in the monthly and annual analysis.

## Comparison protocol

1. **Freeze the inputs.** Record dataset version, DOI, release date, fields, units, grid, station sources, corrections and temporal convention. Use 2017–2019 to check ingestion, then the common 1990–2019 baseline. Compare radar products in a separate 2008–2019 experiment and recompute every comparator for that same period.
2. **Match time.** Use paired valid dates and a common land mask. From subdaily data construct midnight and alternate windows following the [ERA5 timing experiment](era5.md). Where daily totals cannot be shifted, label the mismatch and report sensitivity of five-day versus one-day maxima. Never redistribute a daily total uniformly across hours.
3. **Match spatial support.** Retain native-grid station extracts. Compare fine products on a common projected grid no finer than their coarsest input. Repeat across the wider set on the E-OBS 0.1° grid, with ERA5 included separately at 0.25°. Use area-weighted daily means for temperature and conservative area averaging for precipitation depth. Record land fraction and flag cells with mixed land and sea.
4. **Preserve the order of operations.** For regional exposure aggregate the daily fields first and then compute each index. For local exposure calculate each native cell’s index first and then summarize across the region. A frost event in one cell can disappear when nearby temperatures are averaged. Report these as different quantities.
5. **Compare ecological decisions.** For each of the eight indices plus Rx1day and Rx5day, map pairwise differences, rank correlations, top-decile membership and the overlap of top-decile areas. Report disagreement separately by coast distance and by season. Use paired station-year errors where observations are available and disclose overlap with training or calibration observations.

## What uncertainty can we estimate?

| Quantity | Proposed estimate | Meaning |
| --- | --- | --- |
| Sensitivity to product choice | For each cell report product count, median, minimum, maximum and individual departures. Add IQR when enough products are available. Repeat excluding each related product family. | Describes the spread of the chosen methods. Shared forcing and station data can suppress this spread. It has no nominal confidence level. |
| Interpolation uncertainty | Compute each nonlinear index within each suitable E-OBS member and summarize its distribution. If only daily spread is available, retain it as a daily diagnostic. | Conditional on E-OBS observations and interpolation. A daily percentile width cannot be propagated directly to a run length or annual maximum. |
| Sampling uncertainty | Resample paired years in moving blocks, using identical sampled years for all products and cells. Begin with 2,000 replicates and 3-year blocks. Compare 1-, 3- and 5-year blocks. Report percentile intervals for differences in SD, CV, mean exposure and ranks. | Estimates finite-record sensitivity under the chosen dependence assumptions. Preserve daily order inside each year. Resample detrended residuals when estimating uncertainty about variability around a trend. |
| Station-reference uncertainty | Report errors by station, spatially blocked summaries and sensitivity to leaving out coastal regions. Seek withheld stations or genuinely separate networks before claiming independent validation. | Measures representativeness and geographic sensitivity. A comparison to an input station can be optimistic. |

For a first release, keep **three maps per metric** together — the central
estimate, the between-product range and the paired sampling interval width.
Include product count and valid-year coverage as quality layers. Never pool
ensemble members as if each were a separate climate product. Keep raw ERA5
as a forcing diagnostic and report whether removing all ERA5-related
products changes the conclusion. Avoid a single combined uncertainty score
until dependence and calibration can be demonstrated.
