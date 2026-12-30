# Iteration 2, layer 1 protocol · The core set, before scoring

Committed on 29 December 2026, before any core score is calculated. Layer 1 of [iteration 2](roadmap.md) recalculates the [core set](core-set.md) on one common basis. Many related numbers are already known from Sessions 1–17, especially Session 17's errors in average temperature, rain, frost days, the wettest day and the longest dry spell. Predictions that rest on known numbers are marked. Changes after scoring are listed at the end.

## Question

For each of the seven core metrics and two local limits, how well does each product reproduce the four summaries across years (mean, SD, trend, change between half-periods) at stations, and what do the CHELSA maps show?

## Data

- **Stations.** The reference networks of Sessions 16–17: the Netherlands, Switzerland, central-eastern Germany and Mediterranean France. Period 1990–2019. Swiss temperature without 2016 ([why](without-2016.md)). A year must be complete at the station and in every daily product scored. A station needs at least 20 complete years. A region needs at least 20 stations and 8 blocks of 50 km.
- **Mean temperature.** French stations have no daily mean, so mean temperature is the midpoint of minimum and maximum, for stations and products alike, as in Session 17. CHELSA `tas` against the midpoint is reported once as a check.
- **Daily products.** CHELSA, ERA5, ERA5-Land, AgERA5 and E-OBS at the station cells used before. MERRA-2 and JRA-3Q without and with the fixed height correction of Session 17.
- **Monthly products.** TerraClimate v1.1 and WorldClim historical weather, scored only on mean temperature and total rain.
- **Maps.** CHELSA maps of the seven metrics, their four summaries and the two limits, for every region whose CHELSA daily grids are in the cache. They are calculated on the maintainer's ThinkPad, where the grids are, and only results come here.

## Measures

The seven annual metrics, the two local limits and the four summaries of the [core set](core-set.md), without change. Rain uses the CV of annual totals beside the SD.

**Monthly diagnostic.** For each calendar month, the mean error of minimum and maximum temperature and of rain totals at stations. Layer 2 uses it to tell inherited bioclimatic errors from new ones. It carries no labels.

## Scoring

Product minus station at each station, then the median and the mean absolute value over stations in each region, with 95% intervals from 2,000 resamples of 50 km blocks.

| Summary | Error | Scale for the label |
|---|---|---|
| Mean | Product minus station | ÷ the station's SD across years |
| SD across years | Ratio, product to station | Good within 0.8–1.25 |
| Trend per decade | Product minus station, and sign agreement | Error × 3 decades ÷ station SD |
| Change between half-periods | Product minus station, already in SD units | As it is |
| Local limit | Product minus station | ÷ the station's SD of the annual metric it bounds (TXx for the hot-day limit, Rx1day for the heavy-rain limit); since 30 December 2026, ÷ the limit's own SD between years (see changes after scoring) |

Labels as in Session 17: small up to 0.5, moderate up to 1, large above 1. The simple alternative for the mean is the average of stations in other blocks of the region, as in Session 17. Trends from 30 years are uncertain at a single station, so trend scores are about whether products follow the stations, not about whether trends are real.

**Gridding.** E-OBS is scored separately at stations it uses and at stations more than 5 km from any E-OBS station ([match](../results/iteration-2/eobs-stations-summary.csv)), in Switzerland and France, within height bands (below 500 m, 500–1,000 m, from 1,000 m) with at least five stations each. In the Netherlands and Germany E-OBS is reported but not interpreted, because it contains almost all our stations.

## Predictions

| # | Prediction | Why | It holds if |
|---|---|---|---|
| C1 | The mean of the temperature metrics is right in flat regions and wrong in Switzerland. **Partly known** (Session 17, mean temperature) | Height and valley cold air | CHELSA's mean error is small for mean temperature, TXx and TNn in the Netherlands and Germany, and large for at least two of them in Switzerland |
| C2 | Year-to-year variation is right for temperature, outside Switzerland | ERA5 assimilates observations, so the weather of each year is right even where the level is not | CHELSA's SD ratio is within 0.8–1.25 for mean temperature, TXx and TNn in the Netherlands, Germany and France |
| C3 | Products follow temperature trends, not rain trends | Temperature trends are large-scale; rain trends are local and noisy | CHELSA agrees in sign with the station trend at ≥80% of stations for mean temperature, and at <70% for total rain, in each region |
| C4 | The change between half-periods is right for mean temperature | It is a large-scale signal | CHELSA's error in the change is small (≤0.5 SD) at the median station in every region |
| C5 | The wettest day and the longest dry spell are too low in every region. **Known** (Sessions 16–17) | Grid cells average rain over area and days | CHELSA's mean error is negative for both in every region |
| C6 | Products set the local limits too low. **Partly known** for the hot-day limit (Session 17: 24.6 against 26.1 °C in the Netherlands) | Grid cells have narrower distributions than stations | The hot-day and heavy-rain limits of CHELSA and ERA5 are below the station's at the median station in every region |
| C7 | CHELSA does not improve on ERA5 for the counts and spells | Its daily weather is ERA5's | For frost days and the longest dry spell, CHELSA's mean absolute error is within 10% of ERA5's or larger, in each region |
| C8 | E-OBS is worse away from its own stations | Interpolation error grows with distance from stations | In Switzerland and France, E-OBS's mean absolute error at stations it does not use is at least 1.5 times that at stations it uses, for mean temperature and the wettest day, in at least two of three height bands |

A failed prediction is shown as prominently as a confirmed one.

## Outputs

- One table per region: metric × summary × product, with errors, labels and intervals.
- The monthly diagnostic table.
- CHELSA maps of the core set, from the ThinkPad.
- Real data for the two summary figures, and a gridding column for the cascade.

## Changes after scoring

- **30 December 2026, while drawing Figure 2. Each limit scaled by its own SD between years.** After the precipitation limit became the 95th percentile of all April–September days (about 11 mm at the median station), the wettest day's SD (12–40 mm) no longer fitted it: a Swiss shortfall of 3 mm (16%) scored 0.2 and French errors 0.0. Each limit is now computed within each year at the station, and its error divided by the SD of those yearly values. CHELSA's scaled errors become 0.36–0.92 for the precipitation limit and 1.12–1.58 for the hot-day limit. A new choice after seeing results, agreed by the maintainer ([feedback log](feedback/highres_report_iteration2_v1.md), I18).

- **After the feedback round, 30 December 2026. Interaction check.** The explaining verdicts stay as scored over the original measures and summaries (I3); the winter and height check of the precipitation bias is exploratory (I4); the labels small, moderate and large stay as a scale without verdicts, and the correlation gets no labels (I7). Limit maps are left out of version 2 (I5). [Feedback log](feedback/highres_report_iteration2_v1.md).

- **After reading the report, 30 December 2026. How the error is measured and what it adds.** The error stays product minus station ÷ the station's SD between years, summarised as the mean absolute value over stations beside the signed median; its reasons are now written down (decisions of 30 December). Three additions: physical units beside every scaled error; for the mean, the error also ÷ the SD of station averages across the region; and the Pearson correlation of annual values, product with station, as a scored summary (median over stations, same block intervals), as Session 17 had under "Years". No RMSE. Needs calculation after the round ([feedback point 8](feedback/highres_report_iteration2_v1.md)).

- **After reading the report, 30 December 2026. Three summaries.** The change between halves is the measure of change; the trend per decade becomes a sensitivity check. Both measured the same change, and their errors moved together. Nothing is recalculated ([feedback point 3](feedback/highres_report_iteration2_v1.md)).

- **After reading the report, 30 December 2026. A strict core of six measures.** Frost days, the hot-day limit and the heavy-rain limit move to layer 3 as exposure metrics, and the longest dry spell is counted as the dry extreme of precipitation. Frost days followed the coldest night in every region (CHELSA error 0.62/0.56, 1.65/1.36, 0.39/0.35, 1.22/1.17), so it added little to the core. Nothing is recalculated; the numbers stay in the report, under layer 3. Predictions are no longer scored for this layer ([feedback point 2](feedback/highres_report_iteration2_v1.md), decisions of 30 December).

- **Post hoc, 29 December 2026. Years with known CHELSA faults are left out of temperature.** The first run gave CHELSA a coldest night near −25 °C in 2007 at almost every station, and a French SD ratio of 2.3 for the coldest night. A scan of all products and days found the eight published CHELSA temperature grids of early 2007 already described in [Session 2](session-2.md) (minimum on 9 March; maximum on 6 and 10 January, 20 February, 3, 9 and 10 March), 17–45 °C too cold in all four regions, and nothing comparable in other products. The protocol had handled only the 2016 height-adjustment fault in Switzerland. Temperature metrics now leave out 2007 in every region, and 2002 and 2016 in Switzerland, the two years of the height-adjustment fault ([Synthesis A](synthesis-a.md)), for all sources alike. Rain keeps all years. The change affects mainly the coldest night and frost days. It turned C2 from failed to holding (French SD ratio of the coldest night 2.27 → 1.00); the other predictions kept their outcome.
