# Session 11 · Type I weather distributions

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Six-page report](../reports/highres_report_session11_v1_2026-12-21.pdf) · [Variable catalogue](../results/session-11/catalogue.csv) · [Historical errors](../results/session-11/historical.csv) · [Held-out scores](../results/session-11/heldout.csv) · [File checksums](../results/session-11/manifest.csv)

**Frost probability can differ substantially between sites with almost identical average minimum temperatures. Even a product that estimates the regional seasonal cycle well can miss those local contrasts.** This is a climate diagnostic. We evaluated existing products without adjusting them or developing a downscaling method.

## What averages conceal

For each calendar date, pool weather from 15 days before through 15 days after that date across 1990–2019. At Swiss stations NAP and SMM, daily minimum temperatures around 15 April averaged 1.01 and 1.04 °C. Yet 44.6% and 33.5% of nights fell below freezing. Each station contributed 930 nights. This is the largest observed April frost gap in the Swiss matched sample, selected for illustration.

We compared within-country stations at least 25 km apart whose observed mean daily minima differed by at most 0.3 °C in the same window. We required 20 or more shared years, each with at least 28 paired dates. Across 191 Swiss pairs the median absolute frost gap was 2.37 percentage points. CHELSA’s median absolute error in the signed gap was 5.71 points. Across 67 Dutch pairs the corresponding numbers were 1.83 and 1.94 points. Stations recur across pairs. This exploratory [four-date comparison](../results/session-11/matched-sites.csv) concerns one weather distribution. Session 15 covers matched climate averages across the full distribution framework.

## Seasonal probabilities and their uncertainty

Values below are averages at matched stations, with equal station weights. The intervals describe uncertainty in the paired CHELSA minus observed difference, in percentage points.

| Window centre and event | Country | Stations | Observed | CHELSA | Difference (95% interval) |
|---|---|---:|---:|---:|---:|
| 15 April, Tmin <0 °C | Netherlands | 26 | 12.0% | 5.6% | −6.4 (−7.3 to −5.5) |
| 15 April, Tmin <0 °C | Switzerland | 86 | 31.0% | 38.3% | +7.3 (+6.3 to +8.3) |
| 15 July, precipitation ≥1 mm | Netherlands | 26 | 34.8% | 48.5% | +13.7 (+12.0 to +15.4) |
| 15 July, precipitation ≥1 mm | Switzerland | 86 | 37.1% | 59.6% | +22.5 (+21.2 to +23.8) |

[Probability intervals](../results/session-11/probability-intervals.csv) use 1,000 circular three-year block resamples. Each draw uses the same years for all products and stations. We keep eligible sites fixed. Intervals quantify year sampling at this network and do not capture station representativeness, measurement errors, shared inputs or climatic nonstationarity. [Quantile intervals](../results/session-11/tail-intervals.csv) cover the 5th and 95th percentiles at Bern and De Bilt on four dates for stations, CHELSA and ERA5. The precipitation quantiles here are conditional on wet days. The report’s shaded temperature band describes the central 90% of historical weather, a different quantity.

### Rain frequency, intensity and persistence

Averaged over the annual calendar, CHELSA gives 50.0% wet days versus 33.9% observed in Switzerland and 44.7% versus 35.5% in the Netherlands. Mean wet-day amounts are 7.2 versus 9.6 mm and 4.9 versus 6.0 mm respectively. The Swiss bias in occurrence falls from +30.1 points at 0.1 mm to +16.1 at 1 mm and +11.4 at 2 mm. Swiss days exceeding 30 mm occur on 1.20% of CHELSA days versus 1.84% observed. In summer the mean probability of a dry day after a dry day is 58% in CHELSA and 71% observed in Switzerland. After a wet day it is 28% versus 47%.

### Within and between years

For each complete season, weight years equally and days within years equally. Split population variance into the average within-year variance and variance of seasonal means. The table stores square roots, so square the terms before adding. Repeat after subtracting a fixed 31-day seasonal cycle estimated from 1990–2009. Removing that cycle changes within-season spread and leaves between-year differences in complete seasonal means unchanged. At Swiss stations the mean spring within-year SD of daily mean temperature falls from 4.82 to 3.43 °C on anomalies. Between-year SD of spring means is 0.91 °C.

[Variation and persistence](../results/session-11/variation.csv) also gives the linear change in seasonal means per decade, detrended residual SD with two fitted parameters, lag-one anomaly correlation, mean absolute daily change and dry-day transitions. Precipitation uses daily mm. Require ≥20 complete seasons and a complete training cycle. Winter links December to the following January–February. Transitions stay within a season.

## Which products perform well?

- **Frost.** For Swiss calendar-day frost probabilities, CHELSA had the smallest historical mean absolute error across the five grids at 6.47 points, followed by E-OBS at 8.08 and ERA5 at 15.17. In the Netherlands E-OBS gave 0.33 versus CHELSA’s 3.09 points. Shared station inputs can favour E-OBS.
- **Precipitation.** E-OBS had the smallest historical wet-day probability errors in both countries, 4.72 points in Switzerland and 4.26 in the Netherlands. CHELSA wet-day 95th percentile MAE was 8.48 and 3.52 mm. The station-to-grid difference in spatial support is particularly important for rainfall.
- **Window width.** CHELSA’s annual Swiss frost Brier score was 0.1134, 0.1127 and 0.1115 for 15, 31 and 61 days. Spring coverage of its nominal central 90% minimum-temperature interval increased from 76.5% to 80.0% to 87.3%. Wider windows pool more of the seasonal transition. We retain the planned 31-day reference and supply all widths. A wider interval can increase coverage without improving calendar specificity.
- **Spatial check.** The reserved sites do not support a universal ranking. At four Swiss sites E-OBS had a lower frost Brier score than CHELSA (0.0957 versus 0.1020), reversing their order across all Swiss sites. Five Dutch sites qualified. The station-history reference uses earlier measurements. No station values or missingness entered the separate [reserved-site product estimates](../results/session-11/reserved-sites.csv). Provider assimilation or interpolation can still include the stations.
- **Chronology.** [Same-day checks](../results/session-11/chronology.csv) compare actual 2010–2019 product values with matched station dates, requiring at least 70% coverage. In the Netherlands CHELSA missed 3,641 of 12,580 observed frost station-days and reported 643 false alarms. Probabilities alone cannot establish event timing.

## How to read the data

Four local NetCDF files contain empirical curves for mean, minimum and maximum air temperature and total precipitation including snow water equivalent. Dimensions are station, width, product and month_day. Coordinates retain station IDs, country, elevation, spatial fold and location. Station means direct observations, Land means ERA5-Land and EOBS means E-OBS. See [Session 8](session-8.md) for extraction, observing windows and ERA5 forecast extrema. Products and observations share dates for each variable. The 115-site index includes unsupported locations. Never interpret a missing probability as zero.

- Use the 365-day month-day calendar. Omit 29 February and wrap pooled windows at New Year within each year. Maximum raw counts are 450, 930 and 1,830. Consecutive calendar estimates overlap. For each variable retain years with at least 90% of the window present on matched dates. Require at least 20 contributing years for interpretation. Raw files retain counts and estimates below this threshold so users can inspect support. Wet-day summaries also require ≥30 wet observations from ≥10 years across products for comparisons.
- Fields include counts, mean, sample SD, IQR, seven linearly interpolated empirical percentiles and the number equal to the sample median. Probability fields use percentages. Temperature thresholds are strictly below 0, strictly above 5, 10, 15 and 25, and at least 30 °C. Wet thresholds are inclusive at 0.1, 1 and 2 mm. Heavy thresholds are strictly above 10, 20 and 30 mm. Trace is the recorded positive amount below 1 mm, expressed as a percentage of days. Wet intensity uses ≥1 mm. All intensity and wet percentile fields are conditional.
- [Station errors](../results/session-11/historical-sites.csv) average over at least 300 supported calendar dates per station and metric. [Time-split scores](../results/session-11/heldout-sites.csv) estimate distributions with at least 12 qualifying years in 1990–2009. Test against observations in 2010–2019 on days shared across all three widths and products. Require at least seven test years with ≥80% of target dates. These scores group December, January and February by calendar year. Primary events are mean >10 °C, minimum <0 °C, maximum >25 °C and rain ≥1 mm. Brier score is mean squared probability error on a 0–1 scale. Lower is better. The central interval includes its endpoints. Quantile losses use the 5th and 95th percentiles of all daily values, including dry days. Evaluate probabilities within an event type. These are historical calendar estimates rather than weather forecasts.
- The pre-existing spatial block fold 0 is reported separately. The dedicated reserved-site check reconstructs 31-day training probabilities from product-only data. Other scores use paired coverage. No model was fitted to spatial observations or tuned on the reserved group. The observations may have appeared in earlier project analyses.
- [Flag checks](../results/session-11/flag-sensitivity.csv) omit countrywide dates with any Session 10 inversion and the Dutch Session 2 flagged dates, applying exclusions to all series for both extrema. In affected windows the maximum absolute individual-site change across the three checked series in frost probability was 1.79 points in Switzerland and 1.51 in the Netherlands. One Dutch site lost eligibility in some windows. This tests probability sensitivity, not the reliability of extreme magnitudes. No source observations were modified.
- Eight native CHELSA GeoTIFFs cover 15 January, April, July and October in both countries. Each uses 930 observations per cell. Bands give frost probability, Tmin 5th percentile, wet-day probability, wet-day 95th percentile and wet-day count. The fourth band requires ≥30 wet days. WGS84, 30 arc-seconds, NoData −9999. [Swiss map summaries](../results/session-11/CHE-maps.csv) · [Dutch map summaries](../results/session-11/NLD-maps.csv)

## Reproduction and session review

Use the repository environment and existing Session 8 panels and Session 10 packed daily pixels. The cache and local ZIP are under ~/data/highres/s11. Use a fresh cache when changing definitions.

```bash
run_eleven() {
  systemd-run --user --pipe --wait --collect --working-directory="$PWD" \
    -p MemoryHigh=512M -p MemoryMax=768M -p MemorySwapMax=64M \
    --setenv=OPENBLAS_NUM_THREADS=1 --setenv=OMP_NUM_THREADS=1 \
    --setenv=HIGHRES_DATA="${HIGHRES_DATA:-$HOME/data/highres}" \
    "$(command -v python)" -m "src.highres_variability.$1" "${@:2}"
}
for v in tas tasmin tasmax pr; do run_eleven eleven "$v" || exit 1; done
for step in export scores variation spatial uncertainty maps report bundle
do
  run_eleven "eleven_$step" || exit 1
done
```

The [official roadmap](roadmap.md) puts Type II exposure distributions next. Retain the daily series for annual and seasonal aggregation. The full official KNMI grid comparison from Session 4 remains open. On 21 December 2026 the background archive had all four series continuously through 1 April 2001 plus later pilot dates. Session 11 used KNMI station measurements. It did not use an incomplete gridded archive as validation truth.
