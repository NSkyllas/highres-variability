# Research roadmap

**How reliably can high-resolution climate data represent the conditions, exposures and opportunities that constrain ecological processes?**

The [distribution framework](distribution-framework.md) defines three complementary views of the same daily record. The [research practice](research-practice.md) and [thesis notes](thesis-notes.md) explain how we choose ecological questions, variables and statistics.

**Current position · Sessions 1–3 complete.** See the [daily grid comparison and KNMI catalogue](session-3-extension.md). [Session 4](session-4.md) has completed the station and exploratory grid analyses. The full official KNMI comparison is pending. [Session 5](session-5.md) completes the Dutch station tests of daily sequences. [Session 6](session-6.md) screens Alpine networks. Review the Swiss foothills before accepting a new region. The sessions below specify research deliverables. Later analyses depend on what the earlier tests establish.

## Phase A · Establish reliability

### 1. Netherlands baseline · Complete

The [January benchmark](log.md), [development atlas](../results/2017-2019/atlas.png) and synthetic tests led to a 1990–2019 baseline of 43,828 daily variable grids across 66,509 Dutch land cells. Peak memory was not logged in the initial benchmark. The [51 maps](variables.md) describe annual and seasonal exposure. [Matched means, resampling and last frost](results.md) introduce questions about variability and event timing. See the [Session 1 report](../reports/session-1.pdf).

### 2. ERA5 attribution and quality control · Complete

The [initial ERA5 comparison](era5-results.md) expanded to all four fields for 1990–2019 using [Copernicus](copernicus.md) and [Earth Data Hub](earthhub.md). The [matched analysis and audit](session-2.md) compare nine annual quantities against KNMI and examine precision, day boundaries and suspect temperature grids. See the [Session 2 report](../reports/session-2.pdf).

Preserve the original maps, flags and sensitivity results together. The cause of the 2007 anomalies and exact CHELSA production history remain unresolved. Differences from ERA5 include corrections, sampling and timing as well as downscaling.

### 3. Spatial validation and effective resolution · Complete

**Can CHELSA recover observed differences between nearby sites that share an ERA5 cell?**

1. Inventory land stations, histories, coordinates and common complete years by metric. Define ERA5 cell membership explicitly and report pair distances, coastal setting, unique stations and independent coarse cells.
2. Publish a feasibility table and map before estimating skill. If too few independent pairs qualify, identify a denser network or second region and state which spatial claims the Dutch network cannot support.
3. For each eligible pair and common year, compare the observed difference with each product’s difference. A shared nearest ERA5 point implies a zero contrast. Bilinear sampling can introduce a gradient, so show both baselines.
4. Start with mean temperature, frost counts, last frost, annual precipitation and dry spells. Test contrast magnitude, sign, year-to-year agreement and the effect of flagged dates. Resample common years together and account for reused stations and cells.
5. Report which spatial separations and metrics the observations support. Carry that evidence into the three distribution studies. A small pixel size alone cannot establish local accuracy.

The [spatial validation](session-3.md) and [illustrated report](../reports/session-3.pdf) cover 375 rain-gauge pairs in 81 shared ERA5 cells. Annual precipitation contrasts improved over bilinear ERA5, while dry-spell contrasts were less accurate than a zero-difference estimate. No eligible temperature pair shared a cell. Use the [12-site panel](../results/session-3/pilot.csv) for the next study.

**Possible paper 1.** Does downscaling improve estimates of climate variability, extremes and event timing?

## Phase B · Develop three climate distributions

Use a common [station pilot and validation design](distribution-framework.md#first-experiment) before national production. The annual and event work already has a baseline. Each session extends it with a distinct statistical question.

### 4. Weather climatology · Next

Estimate [seasonal daily distributions](distribution-framework.md#type-i-weather-climatology) of temperature and precipitation. Compare 15-, 31- and 61-day windows, separate precipitation occurrence from intensity, and evaluate daily anomalies, dependence and held-out threshold probabilities. Deliver seasonal curves with sample counts, uncertainty and station diagnostics.

### 5. Exposure climatology · Planned

Preserve [annual and seasonal values](distribution-framework.md#type-ii-exposure-climatology) in a multidimensional dataset. Publish empirical distributions, physical-unit summaries, raw and detrended variability, paired uncertainty and comparisons of locations with similar means. Reconcile results with the original maps and explain exclusions.

### 6. Event climatology · Planned

Build an [event catalogue](distribution-framework.md#type-iii-event-climatology) for frost and precipitation. Test occurrence, timing, duration, intensity, frequency, waiting time, persistence and sequence. Deliver both event records and seasonal summaries. Assess distributional and chronological agreement separately.

**Possible paper 2.** A validated distribution-based climate product for ecology, subject to the uncertainty and transferability checks below.

## Phase C · Test uncertainty and transferability

### 7. Product sensitivity · Planned

Follow the [dataset shortlist](comparison-datasets.md) and [downscaling review](downscaled-products.md). Compare KNMI grids, EMO-1, E-OBS and CERRA where daily coverage permits. Use gauge-adjusted radar for rainfall over its shorter overlap. Restrict WorldClim historical monthly weather and TerraClimate to quantities recoverable at monthly resolution.

Test whether product choice changes site rankings, exposure classifications or ecological conclusions. Compare common spatial support and native grids. Report sampling, observational, product, methodological and spatial uncertainty separately. Shared inputs limit independence.

### 8. Geographical expansion · Planned

Choose a second region with contrasting terrain, station support and a defensible ecological question. Consider northern Europe or the Arctic to connect with the thesis. Repeat the spatial and distribution checks, measure transfer costs, memory and storage, and document where methods fail before considering wider European coverage.

## Phase D · Apply the framework to an ecological process

### 9. Joint exposure and opportunity windows · Planned

Co-design one application with an ecologist. Compare [climatic opportunity windows](distribution-framework.md#climatic-opportunity-windows) with total suitable days and season length. Test fixed and moving seasons, timing flexibility, interruptions and the probability of completing a required interval. Validate the biological transition independently. Keep evidence of exposure distinct from demographic consequences.

**Possible paper 3.** How climate variability and interruptions alter ecological opportunities. All publication ideas require a literature review and a sufficiently informative validation design.

## Release and longer-term work

For each release include definitions, annual values or event records where permitted, quality flags, coverage, provenance, uncertainty, station diagnostics, versioned code and reproducible exports. Check licences and attribution before distributing derived data. Keep raw climate arrays outside Git. Retain GeoTIFFs for mapped summaries and evaluate NetCDF or Zarr for multidimensional series.

- **Climate change projections.** Compare historical, detrended, evolving and projected distributions. Report shifts in physical units and relative to historical local SD.
- **Weather generator.** Test synthetic sequences against all three observed distributions, cross-variable dependence and persistence on held-out records.
- **Ecological climate explorer.** After validation, let users select sites, periods and thresholds, inspect reliability and download results with uncertainty and flags.

## Dutch pilot reference

### Study design

Start with the European Netherlands to preserve a 30-year sample while keeping downloads and local processing manageable. Extract a bounding box on the native grid, then mask to Dutch land and document the coastline and island treatment.

Use the [CHELSA daily v2.1 catalogue](https://www.chelsa-climate.org/datasets/chelsa_daily) for variable definitions and the [daily archive](https://zhc-c.s3.cloud.switch.ch/chelsainput/chelsa-daily.html) for file discovery.

| Input | Daily quantity | Analysis unit |
| --- | --- | --- |
| `tas` | Mean near-surface air temperature | °C |
| `tasmin` | Minimum near-surface air temperature | °C |
| `tasmax` | Maximum near-surface air temperature | °C |
| `pr` | GPCC bias-corrected precipitation, including snow water equivalent | mm/day |

Use air temperature at approximately 2 m. Keep uncorrected `prec` out of the series. The initial archive inventory found daily filenames for all four variables in 1990–2019 and no files under the 2020 `pr` prefix. Recheck coverage before extending the baseline.

### Calculation rules

Calculate each annual statistic at each pixel before summarizing across years. Use the sample standard deviation across valid years. Express the precipitation coefficient of variation as 100 times the standard deviation divided by the mean annual total. Flag a zero denominator as undefined. Avoid a Celsius temperature coefficient of variation because its value depends on the temperature scale’s arbitrary zero.

For the first maps, count days with `tasmin < 0 °C` and find the longest run of days with `pr < 1 mm/day` within each calendar year. Split runs at 1 January for this annual measure. Preserve continuity across processing chunks. Missing values cannot establish a dry day or a frost-free day.

Start with complete years for each metric and retain the valid-year count. Before mapping, document the minimum number of valid years, how incomplete records affect comparisons, and how to handle near-zero precipitation means. Record decisions affecting results in `docs/decisions.md`.

Report raw variability alongside a detrended sensitivity analysis. Fit a linear trend against calendar year at each pixel and calculate residual standard deviation with two fitted parameters. Keep the trend estimate so users can distinguish long-term change from year-to-year fluctuations.

### Validation design

Match [KNMI daily observations](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/data-ophalen-vanuit-een-script) to their containing grid cells over common valid dates. Check station moves, observation windows, trace precipitation and quality flags. Test the documented 06 UTC boundary against alternatives using the [observed alignment and quality flags](session-2.md). Document any mismatch that cannot be reconciled.

Compare daily distributions and tails, annual means and totals, interannual spread, frost frequency, heavy rainfall and dry-spell duration. Report bias and absolute errors in physical units, agreement in annual anomalies and uncertainty across years. Examine coastal and inland stations separately. Discuss point-to-grid differences and possible overlap between station observations and source data.

### Candidate extensions

| Family | Measures to evaluate |
| --- | --- |
| Interannual spread | Interquartile ranges and standard deviations for calendar months, seasons, growing seasons and user-defined biological windows |
| Temperature extremes | Coldest night, warm days, cold nights, ice days, summer days, tropical nights, diurnal range and warm or cold spell duration |
| Precipitation extremes | Maximum one- and five-day totals, wet spells, wet-day intensity and frequency, counts above fixed thresholds and precipitation on very wet days |
| Within-season variability | Standard deviation and lag-one autocorrelation of daily anomalies, mean absolute successive differences, precipitation concentration and dry-spell distributions |
| Ecological timing and compound events | Growing degree days, growing season length, first and last frost, frost-free period, false springs and simultaneous heat and drought |

Use established ETCCDI definitions where applicable. Specify percentile reference periods, calendar windows, leap-day treatment and spell boundaries before implementation. For daily temperature anomalies, subtract a smoothed day-of-year climatology to separate weather fluctuations from the seasonal cycle.

## After Session 9

[The fixed climatology benchmark](session-9.md) captures much of the observed annual temperature improvement in Switzerland. Retain it as the minimum comparator. Test precipitation occurrence and intensity separately on held-out station blocks and years. Evaluate dry spells, wet-day amounts, extremes and synchrony jointly when comparing existing products. Keep independent station coverage a prerequisite for expanding regions.

## Session 10 scope and progress

[The native-grid atlas](session-10.md) covers the Netherlands and Switzerland for 1990–2019, with matched-location analysis, station validation and a regional screening set. The project analyses, calculates and validates existing climate data. The earlier proposal to develop or improve downscaling is retired. Future work can test reproducibility, independent observational coverage and how conclusions change across products, time windows and regions. Public release still requires review of data rights, attribution, documentation and quality flags.
