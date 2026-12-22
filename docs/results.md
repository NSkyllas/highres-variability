# Netherlands climate exposure, 1990–2019

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session).

**Temperature quality warning.** The [Session 2 audit](session-2.md) identified suspect CHELSA grids in 2007 and minimum–maximum inversions in 1991 and 2002. The original maps remain unchanged. Check the flagged dates before using cold extremes.

**Annual mean temperature closely followed station observations, but CHELSA
counted about 12 fewer frost days per year at the median station.** Annual
precipitation was generally higher while the heaviest day was less intense.
The ecological interpretation depends on the metric.

![Eight maps of Dutch climate exposure](../results/1990-2019/atlas.png)

## What changes between sites?

The [grid summaries](../results/1990-2019/summary.csv) cover 66,509 land
cells. Values below are medians across grid cells. They give each cell
equal weight and do not estimate an area-weighted national average.

| Metric | Median | 5th–95th percentiles across cells |
| --- | ---: | ---: |
| Mean annual temperature | 10.51 °C | 9.89–10.97 |
| SD of annual mean temperature | 0.670 °C | 0.641–0.720 |
| Mean annual hottest day | 31.66 °C | 26.93–33.07 |
| SD of annual frost-day counts | 18.44 days | 14.55–20.24 |
| Mean annual precipitation | 857 mm | 777–922 |
| SD of annual precipitation | 125 mm | 101–140 |
| CV of annual precipitation | 14.50% | 12.54–15.42 |
| Mean longest annual dry spell | 18.47 days | 17.77–19.83 |
| SD of longest annual dry spell | 5.78 days | 4.67–7.76 |

The spatial rank correlation between annual rainfall and dry-spell SD
was only 0.06. Sites with similar precipitation totals can experience
different year-to-year variation in dry spells. Temperature SD was
strongly associated with mean temperature (ρ = −0.87). Including both
as predictors in a species model could introduce redundancy. These
are descriptive [spatial correlations](../results/1990-2019/correlation.png).
Adjacent cells share forcing, so pixel counts do not measure independent
replication.

## How well do the annual metrics agree with KNMI?

Each row summarizes [paired station records](../results/1990-2019/stations.csv).
The bias is the median station mean difference, CHELSA minus KNMI.
The correlation is the median within-station Pearson correlation across
years. SD ratios compare year-to-year spread. Each column has its own median.

| Annual metric | Stations | Bias | Correlation | SD ratio |
| --- | ---: | ---: | ---: | ---: |
| Mean temperature | 31 | +0.17 °C | 0.99 | 0.97 |
| Hottest day | 31 | −1.91 °C | 0.90 | 0.98 |
| Frost days | 31 | −11.93 days | 0.94 | 1.05 |
| Precipitation | 29 | +53.57 mm | 0.94 | 0.97 |
| Longest dry spell | 29 | −2.93 days | 0.75 | 0.88 |
| Wettest day | 29 | −9.04 mm | 0.49 | 0.58 |

A high correlation can coexist with a substantial bias. For example,
the count of frost days tracks colder and warmer years closely, yet
the estimated number of days below freezing can be too low for a
threshold-based ecological model. Wettest-day intensity and its
year-to-year spread warrant particular caution.

![Station climatologies and local differences](../results/1990-2019/stations.png)

[Spatial correlations across stations](../results/1990-2019/spatial.csv)
answer a different question. For example, the rank correlation of average
dry-spell length across stations is 0.66. Station records can cover
different subsets of the baseline. The [De Bilt time series](../results/1990-2019/de_bilt.png)
shows year-to-year agreement at a single site.

### Frost and the coast

For stations within approximately 20 km of the sea, the median frost-day
bias was −16.54 days (13 stations), compared with −10.61 inland (18).
The contrast persisted with [10 and 30 km boundaries](../results/1990-2019/coast.csv).
Distance uses Natural Earth shoreline segments with longitude scaled by
cosine of 52° N. This exploratory grouping does not isolate a causal
effect of the sea.

At the five stations in the [hourly check](../results/1990-2019/windows.csv),
moving the 24-hour window forward six hours changed average annual frost
counts by at most 1.44 days. At De Kooy the hourly windows averaged 31.0
and 31.9 frost days, compared with 10.5 in CHELSA. At Vlissingen CHELSA
counted more frost days than either hourly window. The day boundary alone
appears insufficient to explain these site differences. See the
[ERA5 comparison design](era5.md) for the next diagnostic.

## Sensitivity to definitions

- Removing a linear trend reduced the median temperature SD from 0.670 to
  0.625 °C. These statistics describe different aspects of exposure.
- Median seasonal temperature SD was 1.58 °C in winter and 0.79 °C in
  summer. Winter uses 29 complete December–February seasons.
- The median of mean annual longest dry spells was 15.1, 18.5 and 23.3
  days at [0.5, 1 and 2 mm thresholds](../results/1990-2019/sensitivity/summary.csv).
  Report the threshold alongside any ecological result.

## Limits

The comparisons use stations as point references for gridded estimates.
Station moves, differing day boundaries, unresolved local conditions and
possible overlap with upstream observations constrain interpretation.
The station series are unsuitable for attributing trends without further
homogeneity checks. The [methods](decisions.md) describe exclusions and
definitions. These results apply to the Dutch pilot and cannot establish
the skill of 1 km spatial contrasts across Europe.

## Similar means, different exposure

Among the 10,252 cells receiving 850 to under 860 mm per year, the central
90% of dry-spell SD values spanned **4.68–7.86 days**. Among 7,282 cells
with annual mean temperatures from 10.5 to under 10.6 °C, the equivalent
range for frost-day SD was **14.46–18.85 days**. These descriptive contrasts
address the original ecological question. [All bins](../results/1990-2019/matched_means.csv)
use fixed 10 mm or 0.1 °C boundaries and contain at least 500 cells.
Matching one mean does not control for location, land cover or other climate variables.

### How sensitive are these estimates to the years sampled?

For every hundredth land cell in raster order (666 cells), resample the
30 annual records 2,000 times using the same circular blocks of years
across locations. For three-year blocks, the median width of the central
95% of resampled values was **4.44 days for dry-spell SD** and **9.04 days
for frost-day SD**. These widths describe the sensitivity of individual
estimates to the years sampled. They do not measure error in CHELSA or
the uncertainty of differences between sites. Shared weather makes paired
contrasts essential before assigning confidence to a local ranking.

The [sensitivity table](../results/1990-2019/year_sensitivity.csv) also
reports one- and five-year blocks. Resampling the raw annual series treats
years as exchangeable in blocks and joins the end of the record to the
beginning. Long-term trends limit that assumption. Use these ranges as
sensitivity diagnostics rather than calibrated prediction intervals.

## Does getting the count right imply getting the date right?

**Across the same 30 stations and matched years, the median temporal correlation was 0.95 for January–June frost counts and 0.23 for the date of the final frost in that period.** The median station bias in date was −16.4 days and the median RMSE was 24.3 days. A single missed cold night can move the estimated final date by weeks while barely changing a count.

At De Bilt the final frost was 8.8 days early on average. At De Kooy it was 46.0 days early in years with a frost in both records. At Maastricht it was 2.4 days late. These contrasts concern air temperature at the station and in its grid cell. They cannot establish damage to plants or a safe date for breeding.

The [station table](../results/1990-2019/last_frost.csv) uses the last daily minimum strictly below 0 °C from January through June. Dates are offsets from 1 March of the same year, keeping spring calendar dates comparable across leap years. Require complete January–June observations in at least 20 years. Among 863 qualifying station-years at 31 stations, 11 had an observed frost and none in CHELSA. Keep them in the missed-year count. Restrict date and paired count correlations to years with frost in both sources and stations with at least 20 such years. The reported median correlations describe interannual agreement within a station.

This is a historical weather diagnostic. The last frost date is known only in hindsight. Evaluating a cue available to an organism in real time requires a different experiment.
