# Session 12 · Which years stand out?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Six-page report](../reports/highres_report_session12_v1_2026-12-21.pdf) · [Indicator definitions](../results/session-12/indicators.csv) · [New map bands](../results/session-12/catalogue.csv) · [Station validation](../results/session-12/validation.csv) · [Local data checksums](../results/session-12/manifest.csv)

**CHELSA identifies unusually warm years more reliably than years with exceptionally heavy one-day precipitation.** The magnitude of exposure and the dates of the highest exposures answer different questions. We assessed both over 1990–2019 using existing products, without fitting or correcting any climate fields.

## How well does CHELSA capture the upper tail?

P90 is the empirical 90th percentile across years at each site. Bias averages the product minus the observation. Overlap measures how often the same years occupy the upper decile. Each site has equal weight.

| Annual indicator | Dutch P90 bias | Swiss P90 bias | Dutch overlap | Swiss overlap |
|---|---:|---:|---:|---:|
| Mean temperature | +0.13 °C | +0.23 °C | 91% | 65% |
| Frost days | −10.6 days | +16.7 days | 87% | 40% |
| Highest maximum | −1.86 °C | −1.67 °C | 75% | 68% |
| Total precipitation | +48 mm | +153 mm | 65% | 70% |
| Wettest day | −15.6 mm | −18.4 mm | 40% | 38% |
| Longest dry spell | −5.2 days | −5.4 days | 61% | 51% |

These rows use 26 KNMI and 86 MeteoSwiss locations. Dutch frost counts illustrate the distinction. CHELSA often identifies high-frost years while underestimating how many frost days they contain. Swiss annual temperature SD averages 0.608 °C at stations and 0.735 °C in CHELSA. Removing a local linear trend reduces the respective residual SDs to 0.539 and 0.587 °C. Both climate change and fluctuations contribute to historical exposure.

### How much does product choice matter?

| Mean absolute error in P90 of annual longest dry spell, days | Netherlands | Switzerland |
|---|---:|---:|
| CHELSA | 5.33 | 5.84 |
| ERA5 | 6.55 | 8.12 |
| ERA5-Land | 6.60 | 7.96 |
| AgERA5 | 6.48 | 7.93 |
| E-OBS | 2.32 | 3.45 |

At Swiss stations the mean reduction in absolute error relative to ERA5 is 2.28 days (95% interval 0.65–3.96). The Dutch estimate is 1.22 days (−0.94 to 5.75). For the wettest day the intervals include zero in both countries. Swiss frost P90 improves by 31.8 days (21.7–43.0), yet CHELSA retains 21.7 days of mean absolute error. Shared inputs, potential station reuse in gridded observations, point versus grid support and daily reporting boundaries limit attribution. Product range describes disagreement. It cannot establish independent uncertainty or identify the cause of bias.

A year with a spell of at least 14 days below 1 mm/day occurred in 94.6% of Dutch and 94.3% of Swiss station years on average. CHELSA underestimates these frequencies by 7.1 and 22.7 percentage points. Individual spells are a separate Session 13 question.

### Similar averages and different tails

For [Dutch](../results/session-12/NLD-pairs.csv) and [Swiss](../results/session-12/CHE-pairs.csv) pixels we reused [Session 10](session-10.md) pairs separated by at least 25 km and matched within 0.2 °C and 25 mm in annual means. For each metric both cells require all 30 years. Absolute P90 differences in frost counts have medians of 6.9 days across 4,985 Dutch pairs and 5.7 days across 4,880 Swiss pairs. Their respective 90th percentiles are 31.9 and 15.9 days.

The exploratory [observed pairs](../results/session-12/station-pairs.csv) use wider tolerances of 0.5 °C and 50 mm, no distance cutoff and at least 20 shared years. Match on observed temperature and precipitation over their common years, then restrict each indicator to available paired years. Columns give second minus first. Median absolute frost P90 differences are 9.5 days across 138 Dutch pairs and 8.3 across 85 Swiss pairs. Stations recur and matching differs from the pixel sample. Session 15 will test whether mapped differences hold at the same observed pairs.

## Reading the data

The local folder `~/data/highres/s12` contains the following files. The ZIP bundle was deleted on 22 December 2026 to save space. Rebuild it with `twelve_bundle`. Keep source-derived data local pending licence review.

- Each country’s `exposure.nc` holds 207 CHELSA Daily v2.1 variables with dimensions year × latitude × longitude, a land mask, calendar coverage and monthly counts of inverted extrema and means outside the extrema. All four daily fields were complete on 66,509 Dutch and 69,408 Swiss cells. Off-mask values are missing. Every annual series was read back and checked against its calculation cache.
- `stations.nc` holds station × product × year values for 115 locations and six series, daily support counts by input and window, location metadata and yearly flag counts. Link to [Session 8](session-8.md) by station ID, product and date. Land means ERA5-Land and EOBS means E-OBS. Only CHELSA has full native maps. All products use the existing extraction at station locations.
- Each country has 18 new GeoTIFFs with 1,899 bands in total. The [original catalogue](../results/session-10/catalogue.csv) covers the 1,212 baseline bands bundled alongside them. Use the corresponding catalogue and one-based band numbers. Both sets use EPSG 4326 and −9999 for missing data. The [Dutch](../results/session-12/NLD-audit.csv) and [Swiss](../results/session-12/CHE-audit.csv) checks compare every baseline band including missing masks, with absolute tolerance 0.00001 plus relative tolerance 0.000002. Largest absolute difference was below 0.000016. New bands were checked for names, coverage and off-mask values.
- Windows are annual, DJF labelled by January, MAM, JJA, SON, April–September and individual months. DJF 1990 is unavailable and has zero supported days. Leap days count. Use complete windows and the [Session 10 definitions](session-10.md). Timing is relative to 1 March. Undefined dates stay missing. A spell cannot cross its calculation window.
- Linear empirical quantiles use position (n−1)p. Span is maximum minus minimum. Sample SD uses n−1, residual SD n−2, trend is per decade and precipitation CV is 100 SD/mean for positive means. Counts and denominators remain available below 20 years. Other map summaries require 20. Thresholds are inclusive at the indicator level and listed in the new catalogue. Binary dry14 and any_frost values are 100 for yes and 0 for no. Their means encode percentages. One year changes a complete-record frequency by 3.33 percentage points. Zero counts cannot exclude risk. These tails are historical summaries, with no return-level extrapolation.

## Validation and sensitivity

Require 20 common valid years across all six series separately for each indicator and location. Conditional dates require shared occurrence. In the validation table, years sums site-years, annual_mae averages within-site absolute discrepancies over years before averaging sites, obs gives mean station summaries, bias gives signed differences, mae gives absolute differences and spread gives the average five-product range. Use rho for mean Spearman correlation. For each end of the ranking, select the ceiling of n/10 years and assign fractional membership to cutoff ties. Sum products of paired membership weights and divide by selection size. Constant series are excluded from ranks and overlap. For coldest nights use the lower tail to identify severe cold.

[Intervals](../results/session-12/intervals.csv) use 1,000 paired draws of circular three-year blocks and approximately 50 km spatial blocks for nine annual metrics. Gain equals ERA5 absolute error minus CHELSA absolute error. Eligible sites are fixed before resampling. [Sensitivity](../results/session-12/sensitivity.csv) varies minimum coverage, halves the period (10 years required), and excludes 2007 or all inversion years across either mask (1991, 2002, 2007). These checks change year and sometimes site membership. They do not isolate effects of individual dates. With 30 complete years, wettest-day overlap remains low at 44% across 12 Dutch and 39% across 59 Swiss sites. Original daily values and [flags](../results/session-10/flagged-dates.csv) remain intact.

## Reproduction

Use the Session 10 packed daily grids, original atlas, station-years array and Session 8 daily caches. Run from the repository root in the project environment. Use a fresh output directory when changing the inputs. The build reuses completed chunks. Run each module under the project memory limits, one job at a time on constrained hosts.

```bash
python -m src.highres_variability.twelve_export stations
for c in NLD CHE
do
  python -m src.highres_variability.twelve "$c"
  python -m src.highres_variability.twelve_export "$c"
  python -m src.highres_variability.twelve_grids "$c"
  python -m src.highres_variability.twelve_grids "$c" verify
done
python -m src.highres_variability.twelve_scores
python -m src.highres_variability.twelve_report
python -m src.highres_variability.twelve_bundle
python -m pytest -q
```
